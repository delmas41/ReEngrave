"""ROADMAP 2.377 -- a ONE-page slice with the two GATHER changes applied to the saved rows, so the page can be re-adjudicated and exported
(`r3_page_run.py`) without a re-gather (micro test):

  * every hairpin the arms pass adds (`arms_probe.py` json) is filed as a CV `wedge_box` row exactly as `gather_wedge_boxes` files one;
  * every arc run the trace reads differently with the flags ON (`arc_replay.py` OFF/ON json) replaces the OFF run's row (points, ends,
    witnesses recomputed by the gather's own helpers).

NOT applied (owed): the hairpin's stroke claim (`gather_hairpin_claim`, `claimed_area` unit ink) -- it needs the cell stroke maps.

    python3 benchmarks/hairpin-claim-2026-12/patch_slice.py PLATE PAGE CANVAS_DIR ARMS_JSON OUT_SLICES_ROOT
"""
from __future__ import annotations

import json
import pathlib
import shutil
import sys

import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmarks" / "hairpin-claim-2026-12"))

from probe_p15 import SLICES  # noqa: E402
from tools.omr.staged import page_arcs as m  # noqa: E402


def runs_of(plate, page, cdir, rows, sp_page, on):
    import os
    stem = pathlib.Path(cdir) / ("%s-p%d" % (plate, page))
    canvas = cv2.imread(str(stem) + ".canvas.png", cv2.IMREAD_GRAYSCALE)
    raw = cv2.imread(str(stem) + ".raw.png", cv2.IMREAD_GRAYSCALE)
    pj = json.load(open(str(stem) + ".page.json"))
    if on:
        os.environ[m.HAIRPIN_INK_ENV] = "1"
    else:
        os.environ.pop(m.HAIRPIN_INK_ENV, None)
    boxes, areas, arc_boxes = m.inputs_from_rows(rows)
    boxes = m.unclaimed_header_boxes_dropped(boxes, areas)
    res = m.read_runs(canvas, float(pj["sp"]), [y for s in pj["staves"] for y in s["lines"]], boxes, areas, raw=raw, arc_boxes=arc_boxes)
    return res["runs"], arc_boxes


def main(plate, page, cdir, arms_json, out_root):
    src = SLICES / plate / ("p%d" % page)
    dst = pathlib.Path(out_root) / plate / ("p%d" % page)
    dst.mkdir(parents=True, exist_ok=True)
    for f in ("abstentions.jsonl", "verdicts.jsonl", "stamp.json"):
        shutil.copy(src / f, dst / f)
    obs = [json.loads(line) for line in open(src / "observations.jsonl")]
    rows = [(o["quantity"], o["subject"] if o["quantity"] == "glyph_box" else "", o.get("value"), o.get("detail") or {})
            for o in obs if o["quantity"] in ("glyph_box", "claimed_area")]
    arms = json.load(open(arms_json))
    # where a page staff sits (system, staff) and its bottom line / spacing: from the slice's own wedge_box or staff rows
    staff_key = {}
    for o in obs:
        d = o.get("detail") or {}
        if o["quantity"] == "wedge_box" and "page_staff_index" in d:
            p_, s_, st_ = o["subject"].split("/")[1:4]
            staff_key[int(d["page_staff_index"])] = (int(s_), int(st_), d["staff_bottom_line_page"], d["staff_spacing_px"])
    cell_x = {}
    for o in obs:
        if o["quantity"] == "glyph_box":
            b = (o.get("detail") or {}).get("bbox_page_px")
            if b:
                _, p_, s_, st_, c_, _g = o["subject"].split("/")
                cell_x.setdefault((int(s_), int(st_), int(c_)), []).append((b[0] + b[2]) / 2.0)
    n_id = max(int(o["id"].split(":")[1]) for o in obs) + 1
    added = []
    for k, h in enumerate(arms):
        key = staff_key.get(int(h["staff_index"]))
        if key is None:
            print("no staff key for page staff", h["staff_index"])
            continue
        si, sti, bottom, spacing = key
        xc = h["x"] + h["width"] / 2.0
        cands = [(c, abs(np.median(xs) - xc)) for (s_, st_, c), xs in cell_x.items() if s_ == si and st_ == sti and min(xs) <= xc <= max(xs)]
        cell = min(cands, key=lambda t: t[1])[0] if cands else min(((c, abs(np.median(xs) - xc)) for (s_, st_, c), xs in cell_x.items() if s_ == si and st_ == sti), key=lambda t: t[1])[0]
        yc = h["y"] + h["height"] / 2.0
        o = {"id": "obs:%06d" % n_id, "subject": "glyph/%d/%d/%d/%d/%d" % (page, si, sti, cell, 100090 + k), "quantity": "wedge_box", "value": h["kind"],
             "reader": "cv_hairpins", "frame": "page", "score": None,
             "detail": {"bbox_page_px": [float(h["x"]), float(h["y"]), float(h["x"] + h["width"]), float(h["y"] + h["height"])],
                        "x_center_page": xc, "y_center_page": yc, "staff_bottom_line_page": bottom, "staff_spacing_px": spacing,
                        "band_offset_spaces": (yc - bottom) / spacing, "open_spaces": h["open_spaces"], "outline_rms_spaces": h["outline_rms_spaces"],
                        "page_staff_index": int(h["staff_index"]), "reach": True, "lane_2_377_patch": "arms"}, "basis": []}
        n_id += 1
        added.append(o)
        rows.append(("claimed_area", "", [], {"owner": "hairpin", "unit": "ink", "bbox_page_px": o["detail"]["bbox_page_px"], "kind": h["kind"]}))
    sp_page = next(o["detail"]["space_page_px"] for o in obs if o["quantity"] == "page_arc" and o.get("value") == "run")
    on_runs, arc_boxes = runs_of(plate, page, cdir, rows, sp_page, on=True)
    by_run, _alone = m.witnesses_of(on_runs, arc_boxes, sp_page)
    old = [o for o in obs if o["quantity"] == "page_arc" and o.get("value") == "run"]
    old_boxes = {tuple(round(v, 1) for v in o["detail"]["bbox_page_px"]): o for o in old}
    new_by_box = {tuple(round(v, 1) for v in r["box"]): r for r in on_runs}
    gone = [b for b in old_boxes if b not in new_by_box]
    fresh = [b for b in new_by_box if b not in old_boxes]
    replace = {}
    for b in gone:
        o = old_boxes[b]
        best = max(fresh, key=lambda q: min(q[2], b[2]) - max(q[0], b[0]), default=None)
        if best is None or min(best[2], b[2]) - max(best[0], b[0]) <= 0:
            replace[o["id"]] = None
            print("run dropped", b)
            continue
        fresh.remove(best)
        r = new_by_box[best]
        d = dict(o["detail"])
        d.update(bbox_page_px=[round(v, 1) for v in r["box"]], points=m.thin_points(r["pts"], sp_page), width_spaces=r["width_sp"],
                 sagitta_spaces=r["sagitta_sp"], thickness_spaces=r["thick_sp"], ends=m.ends_of(r["pts"], sp_page), witnesses=by_run[r["id"]],
                 core_ends=r.get("core_ends"), lane_2_377_patch="run")
        replace[o["id"]] = dict(o, detail=d)
        print("run", b, "->", best)
    for b in fresh:
        print("run new with the flags ON (not added):", b)
    with open(dst / "observations.jsonl", "w") as fh:
        for o in obs:
            if o["id"] in replace:
                if replace[o["id"]] is None:
                    continue
                o = replace[o["id"]]
            fh.write(json.dumps(o) + "\n")
        for o in added:
            fh.write(json.dumps(o) + "\n")
    print("wedges added", len(added), "runs replaced", sum(1 for v in replace.values() if v), "->", dst)


if __name__ == "__main__":
    a = sys.argv
    main(a[1], int(a[2]), a[3], a[4], a[5])
