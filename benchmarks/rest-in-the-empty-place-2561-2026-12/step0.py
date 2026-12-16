"""ROADMAP 2.561 Step 0 -- at each short bar's empty place: what stands there on the print, and the first step that lost it.

    python3 step0.py EXTRACT.pkl CENSUS.json OUTDIR [--seed 2561] [--n 40]

READ-ONLY on the census extract (2.560's pickle of the 20261216-night Litolff record; the record itself is never opened).
For every census bar of group A (one line short) with an empty place at its start or end, and every group D bar with an empty
place at its start, it:
  * finds the place: from the bar's start to the first mark the bar keeps (front), or from the last kept mark's right edge
    to the bar's end (back) -- the census's own `sizes.py` rule (front > 2 spaces, back > 3 spaces);
  * re-runs the STAGED GATHER reader `gather.gather_unboxed_rest_ink` on a cell rebuilt from the 600 dpi page raster
    exactly as `measure_extractor._build_measure_cell` builds it (crop the page binary at the record's cell box, upscale
    NEAREST to the canonical staff span, erase the lines with `staff_line_removal.remove_staff_lines_from_cell`), with the
    record's own detector boxes for the cell -- so the clusters it files are the reader's, at this place;
  * matches each cluster in the place to the record's `unboxed_ink_is_a_rest` row for that cell (same width, height, step);
  * lists every detector box in the place with what became of it;
  * measures the ink in the place on the erased raster and on the page's own raster (lines kept), and the erased-raster
    piece(s) the place's ink belongs to (their size: merged with a beam/stem/barline shows as a piece far wider or taller
    than a rest);
  * writes a print-only crop (the staff's start with clef and key, then the bar; nothing drawn) per seeded bar to
    OUTDIR/print/ and a scratch look copy with the place boxed to OUTDIR/look/ (ours, never a tile).
Writes OUTDIR/step0.json.
"""
import json
import pathlib
import pickle
import random
import sys
import types

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.preprocessing import render_page  # noqa: E402
from tools.omr.staff_line_removal import remove_staff_lines_from_cell  # noqa: E402
from tools.omr.staged import gather as G  # noqa: E402
from tools.omr.measure_extractor import CANONICAL_STAFF_SPAN_PX, MAX_CELL_WIDTH_PX  # noqa: E402

LIB = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library")


def num(x):
    try:
        return float(x)
    except Exception:
        return x


def final(rows):
    sup = {r.get("supersedes") for r in rows if r.get("supersedes")}
    return {r["subject"]: r for r in rows if r["id"] not in sup}


class FakeLog:
    def __init__(self):
        self.obs, self.abst = [], []

    def observe(self, subject, q, value, **kw):
        self.obs.append((subject.to_key(), value, kw))

    def abstain(self, subject, q, **kw):
        self.abst.append((subject.to_key(), kw))


def build_cell(page_bin, cb, lines, page, sys_i, st_i, cell_i):
    x0, y0, x1, y1 = (int(round(v)) for v in cb)
    crop = page_bin[y0:y1, x0:x1]
    span = float(lines[-1] - lines[0])
    h, w = crop.shape
    scale = CANONICAL_STAFF_SPAN_PX / span
    if int(w * scale) > MAX_CELL_WIDTH_PX:
        scale = MAX_CELL_WIDTH_PX / w
    up = cv2.resize(crop, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_NEAREST)
    ys = [int(round((y - y0) * scale)) for y in lines]
    c = types.SimpleNamespace(page_index=page, system_index=sys_i, staff_index=0, measure_index=cell_i,
                              image=up, binary=up, image_no_staff=None, bbox_page_px=(x0, y0, x1, y1),
                              staff_line_ys_canonical=ys, upscale_factor=scale)
    remove_staff_lines_from_cell(c, in_place=True)
    return c


def main(pkl, census, outdir, seed=2561, n=40):
    D = pickle.load(open(pkl, "rb"))
    K = D["kept"]
    C = json.load(open(census))
    out = pathlib.Path(outdir)
    (out / "print").mkdir(parents=True, exist_ok=True)
    (out / "look").mkdir(parents=True, exist_ok=True)
    pdf = LIB / K["document_identity"][0]["detail"]["edition_path"]
    dur = final([r for r in K["duration"] if r["_k"] == "v"])
    nn = final(K["notehead_is_not_a_notehead"])
    rr = final(K["rest_is_not_a_rest"])
    ev = {r["subject"]: r for r in K["event"]}
    box = {r["subject"]: r for r in K["glyph_box"]}
    sp = {r["subject"]: float(r["value"]) for r in K["staff_spacing"]}
    lines = {r["subject"]: [float(x) for x in r["value"]] for r in K["staff_lines"]}
    extent = {r["subject"]: [float(x) for x in r["value"]] for r in K["staff_extent"]}
    unb = {}
    for r in K["unboxed_ink_is_a_rest"]:
        p = r["subject"].split("/")
        unb.setdefault("cell/" + "/".join(p[1:5]), []).append(r)
    unb = {k: list(final(v).values()) for k, v in unb.items()}
    boxes_by_cell = {}
    for s, r in box.items():
        p = s.split("/")
        if int(p[5]) < 100000:
            boxes_by_cell.setdefault("cell/" + "/".join(p[1:5]), []).append(s)

    def gs(cell, g):
        return "glyph/" + "/".join(cell.split("/")[1:]) + "/%d" % g

    def live(s, kind):
        ref = (rr.get(s) if kind == "rest" else nn.get(s)) or {}
        if ref.get("outcome") == "decided" and ref.get("value") is True:
            return False
        dd = dur.get(s)
        if dd and dd["outcome"] != "decided" and dd.get("reason") in ("owned_by_another_staff", "not_a_note_mark"):
            return False
        return True

    def bx(s):
        b = box.get(s)
        return [float(v) for v in b["detail"]["bbox_page_px"]] if b and "bbox_page_px" in b["detail"] else None

    def fate(s):
        cls = box[s]["value"][0]
        if cls.startswith("rest"):
            r = rr.get(s)
            if r and r["outcome"] == "decided" and r["value"] is True:
                return "refused as a rest: " + str(r.get("reason"))
        else:
            r = nn.get(s)
            if r and r["outcome"] == "decided" and r["value"] is True:
                return "refused: " + str(r.get("reason"))
        dd = dur.get(s)
        if dd:
            return "duration %s %s" % (dd["outcome"], (dd.get("value") or {}).get("beats") if dd["outcome"] == "decided" else dd.get("reason"))
        return "no duration row"

    # the population: A with a front or back place, D with a front place
    pop = []
    for b in C["bars"]:
        g = (b.get("group") or "")[:1]
        if g not in "AD" or not g:
            continue
        cell = b["cell"]
        tgt = b["target"]
        S = sp["staff/" + "/".join(cell.split("/")[1:4])]
        cb = [float(v) for v in b["cell_box"]]
        evs = (ev.get(cell) or {"value": {"events": []}})["value"]["events"]
        liveev = []
        for e in evs:
            k = "rest" if e["kind"] == "rest" else "note"
            L = [gs(cell, x) for x in e["glyphs"] if live(gs(cell, x), k) and bx(gs(cell, x))]
            if L:
                liveev.append((min(bx(s)[0] for s in L), max(bx(s)[2] for s in L), e["kind"], L))
        liveev.sort()
        sums = b.get("sums") or ([b["one_stream"]] if b.get("one_stream") is not None else [])
        short = sorted({round(tgt - s, 3) for s in sums if s is not None and s < tgt - 1e-6})
        if not short or not liveev:
            continue
        where = None
        if (liveev[0][0] - cb[0]) / S > 2.0:
            where = ("front", cb[0], liveev[0][0])
        elif g == "A" and (cb[2] - liveev[-1][1]) / S > 3.0:
            where = ("back", liveev[-1][1], cb[2])
        if not where:
            continue
        pop.append({"cell": cell, "group": g, "page": b["page"], "name": b["name"], "kind": b["kind"], "short": short,
                    "target": tgt, "where": where[0], "gap_x": [round(where[1], 1), round(where[2], 1)],
                    "cell_box": cb, "space_page_px": S})
    pop.sort(key=lambda r: [int(v) for v in r["cell"].split("/")[1:]])
    rng = random.Random(seed)
    seeded = {r["cell"] for r in rng.sample(pop, min(n, len(pop)))}
    for r in pop:
        r["seeded"] = r["cell"] in seeded
        r["truth_page"] = r["page"] in (2, 3)

    by_page = {}
    for r in pop:
        by_page.setdefault(r["page"], []).append(r)
    for page in sorted(by_page):
        P = render_page(str(pdf), page, dpi=600)
        rgb = P.rgb
        page_bin = P.binary
        for r in by_page[page]:
            cell = r["cell"]
            p = [int(v) for v in cell.split("/")[1:]]
            staff = "staff/%d/%d/%d" % (p[0], p[1], p[2])
            ln = lines[staff]
            S = r["space_page_px"]
            c = build_cell(page_bin, r["cell_box"], ln, p[0], p[1], p[2], p[3])
            dets = []
            for s in boxes_by_cell.get(cell, []):
                v = box[s]["value"]
                dets.append(types.SimpleNamespace(smufl_name=v[0], x_canonical=float(v[1]), y_canonical=float(v[2]),
                                                  width_canonical=float(v[3]), height_canonical=float(v[4]),
                                                  confidence=float(box[s].get("score") or 0), category=""))
            log = FakeLog()
            G.gather_unboxed_rest_ink(log, [c], {0: (p[1], p[2])}, {cell: dets})
            gx0, gx1 = r["gap_x"]
            # the place: the gap's x-range (a hair in from the barline), the staff +/- 0.5 space
            px0, px1 = gx0 + 0.3 * S, gx1 - 0.1 * S
            py0, py1 = ln[0] - 0.5 * S, ln[-1] + 0.5 * S
            r["place_px"] = [round(px0, 1), round(py0, 1), round(px1, 1), round(py1, 1)]
            # clusters the reader files in the place
            cl = []
            rows = unb.get(cell, [])
            for subj, val, kw in log.obs:
                bb = kw["bbox_page_px"]
                cx = (bb[0] + bb[2]) / 2
                if not (px0 <= cx <= px1):
                    continue
                # the record's row for the same cluster: the same subject (the reader numbers clusters in the order it
                # finds them), kept only where its own measures agree with the replica's (else nearest by measures)
                def dist(v):
                    d = v["detail"]
                    return abs(num(d.get("width_spaces")) - kw["width_spaces"]) + abs(num(d.get("height_spaces")) - kw["height_spaces"]) \
                        + 0.3 * abs(num(d.get("staff_step")) - kw["staff_step"])
                same = [v for v in rows if v["subject"] == subj]
                cand = same if same and dist(same[0]) < 0.3 else sorted(rows, key=dist)[:1]
                match = cand[0] if cand and dist(cand[0]) < 0.3 else None
                cl.append({"bbox_page_px": bb, "w": kw["width_spaces"], "h": kw["height_spaces"], "step": kw["staff_step"],
                           "max_col": kw["max_column_share"], "profile": kw["column_profile"], "mass_y": kw["mass_y"],
                           "coverage": kw["coverage"], "covered_by": kw["covered_by"], "n_pieces": kw["n_pieces"],
                           "record": (None if match is None else {"outcome": match["outcome"], "value": match["value"],
                                                                  "reason": match.get("reason"), "margin": num(match.get("margin")),
                                                                  "axis": (match.get("detail") or {}).get("margin_axis"),
                                                                  "match_dist": round(dist(match), 3), "same_subject": match["subject"] == subj})})
            r["clusters"] = cl
            r["record_rows_in_cell"] = len(rows)
            r["replica_rows_in_cell"] = len(log.obs)
            # detector boxes in the place
            bl = []
            for s in boxes_by_cell.get(cell, []):
                b = bx(s)
                if not b:
                    continue
                cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
                if px0 <= cx <= px1 and py0 - 2 * S <= cy <= py1 + 2 * S:
                    bl.append({"glyph": s, "class": box[s]["value"][0], "score": num(box[s].get("score")), "fate": fate(s),
                               "bbox_page_px": [round(v, 1) for v in b]})
            r["boxes"] = bl
            # ink in the place: erased raster (the reader's) and the page's own (lines kept), in square spaces
            up = c.upscale_factor
            cx0, cy0 = c.bbox_page_px[0], c.bbox_page_px[1]
            ex0, ex1 = int((px0 - cx0) * up), int((px1 - cx0) * up)
            ey0, ey1 = int((py0 - cy0) * up), int((py1 - cy0) * up)
            er = (c.image_no_staff[ey0:ey1, ex0:ex1] == 0)
            raw = (c.binary[ey0:ey1, ex0:ex1] == 0)
            Sc = S * up
            r["ink_erased_sp2"] = round(float(er.sum()) / (Sc * Sc), 3)
            r["ink_raw_sp2"] = round(float(raw.sum()) / (Sc * Sc), 3)
            # the erased-raster pieces that hold the place's ink
            ink = (c.image_no_staff == 0).astype(np.uint8)
            nlab, lab, stats, _ = cv2.connectedComponentsWithStats(ink, 8)
            ids = set(np.unique(lab[ey0:ey1, ex0:ex1])) - {0}
            pcs = []
            for i in ids:
                x, y, w, h, a = (int(v) for v in stats[i])
                inside = int((lab[ey0:ey1, ex0:ex1] == i).sum())
                if inside / (Sc * Sc) < 0.02:
                    continue
                ys = c.staff_line_ys_canonical
                step = (ys[-1] - (y + h / 2.0)) / (Sc / 2.0)
                alone = (G.UNBOXED_REST_WIDTH_SPACES[0] <= w / Sc <= G.UNBOXED_REST_WIDTH_SPACES[1]
                         and G.UNBOXED_REST_HEIGHT_SPACES[0] <= h / Sc <= G.UNBOXED_REST_HEIGHT_SPACES[1]
                         and G.UNBOXED_REST_STEP_RANGE[0] <= step <= G.UNBOXED_REST_STEP_RANGE[1])
                pcs.append({"w": round(w / Sc, 2), "h": round(h / Sc, 2), "area": round(a / (Sc * Sc), 3),
                            "step": round(step, 2), "alone_in_the_readers_window": bool(alone),
                            "in_place": round(inside / (Sc * Sc), 3),
                            "page_box": [round(cx0 + x / up, 1), round(cy0 + y / up, 1), round(cx0 + (x + w) / up, 1),
                                         round(cy0 + (y + h) / up, 1)]})
            pcs.sort(key=lambda q: -q["in_place"])
            r["pieces"] = pcs
            # crops: print only (staff start + bar, nothing drawn), and a scratch look with the place boxed
            if r["seeded"] or r["truth_page"]:
                y0, y1 = int(ln[0] - 5 * S), int(ln[-1] + 5 * S)
                ex = extent[staff]
                im = Image.fromarray(rgb).convert("RGB")
                left = im.crop((int(ex[0] - 1 * S), y0, int(ex[0] + 9 * S), y1))
                cb = r["cell_box"]
                bar = im.crop((int(cb[0] - 1.5 * S), y0, int(cb[2] + 1.5 * S), y1))
                gap = int(1.5 * S)
                sheet = Image.new("RGB", (left.width + gap + bar.width, left.height), (255, 255, 255))
                sheet.paste(left, (0, 0))
                sheet.paste(bar, (left.width + gap, 0))
                sheet = sheet.resize((sheet.width * 3, sheet.height * 3), Image.LANCZOS)
                name = "%s_%s_%d-%d-%d-%d.png" % (r["group"], r["where"], *p)
                sheet.save(out / "print" / name)
                r["crop"] = name
                lk = sheet.copy()
                d = ImageDraw.Draw(lk)
                ox = left.width + gap - (cb[0] - 1.5 * S)
                d.rectangle((3 * (ox + px0), 3 * (py0 - y0), 3 * (ox + px1), 3 * (py1 - y0)), outline=(0, 160, 255), width=2)
                lk.save(out / "look" / name)
        del P, rgb, page_bin
        print("page", page, "done", len(by_page[page]), flush=True)
    json.dump({"seed": seed, "n": n, "population": len(pop), "bars": pop}, open(out / "step0.json", "w"), indent=1, default=float)
    print("population", len(pop), "seeded", len(seeded), "truth pages", sum(r["truth_page"] for r in pop))


if __name__ == "__main__":
    a = sys.argv[1:]
    kw = {}
    for flag, name in (("--seed", "seed"), ("--n", "n")):
        if flag in a:
            i = a.index(flag)
            kw[name] = int(a[i + 1])
            del a[i:i + 2]
    main(a[0], a[1], a[2], **kw)
