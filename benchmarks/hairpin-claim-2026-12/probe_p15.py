"""ROADMAP 2.377 step 0 -- why was the Brahms p15 s1 staff4 hairpin (x ~4290-4470, y ~4956-4992) never read by the CV wedge reader?

Re-runs `hairpin_detection.detect_hairpins`' own passes (reach ON, as the gather runs it) on the master cell map's page, with the
detector boxes of the saved slice blanked as the gather blanks them, and for every band component that overlaps a window reports the
first test it fails. Also writes crops of what each pass sees there.

    python3 benchmarks/hairpin-claim-2026-12/probe_p15.py PLATE PAGE X0 Y0 X1 Y1 OUTDIR [SLICE_DIR]
"""
from __future__ import annotations

import json
import pathlib
import sys

import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.omr import hairpin_detection as H  # noqa: E402
from tools.omr.staged import cell_map  # noqa: E402
from tools.omr.staged.gather import _spacing  # noqa: E402

LIBP = "/Users/seanjohnson/Desktop/ReEngrave/library/"
PDF = {
    "litolff": LIBP + "editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
    "brahms": LIBP + "editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf",
}
SLICES = pathlib.Path(LIBP) / "_shared-records" / "lane-2.369-r3-slices"


def staff_rows(pws):
    rows = []
    for st in pws.staves:
        sp = _spacing(st)
        ys = [float(y) for y in st.line_ys]
        if sp and len(ys) >= 2:
            rows.append({"index": st.staff_index, "top": min(ys), "bottom": max(ys), "spacing": float(sp)})
    return rows


def det_boxes(obs: pathlib.Path, page: int):
    out = []
    for line in open(obs):
        o = json.loads(line)
        if o["quantity"] != "glyph_box" or int(o["subject"].split("/")[1]) != page:
            continue
        b = (o.get("detail") or {}).get("bbox_page_px")
        if b:
            out.append((b[0], b[1], b[2] - b[0], b[3] - b[1], o["value"][0]))
    return out


def first_failure(lab, stats, k, top, sp, full_lab, full_stats, reach, min_w):
    x, y, w, h, _a = stats[k]
    if not (min_w * sp <= w <= H.MAX_WIDTH_SPACES * sp):
        return "width %.2f sp" % (w / sp), None
    mask = ((lab[y:y + h, x:x + w] == k).astype(np.uint8)) * 255
    m = H.measure_component(mask, sp)
    if m is None:
        return "unmeasurable", None
    info = {k2: round(float(v), 3) for k2, v in m.items() if isinstance(v, (int, float))}
    info["kind"] = m.get("kind")
    if m["open_spaces"] < H.MIN_OPEN_SPACES:
        return "open", info
    if m["outline_rms_spaces"] > H.MAX_OUTLINE_RMS_SPACES:
        if not reach:
            return "outline", info
        r = H.robust_outline_rms(mask, sp)
        info["robust_rms"] = r
        if r is None or r > H.MAX_OUTLINE_RMS_SPACES:
            return "outline(robust)", info
    if reach and not H.converges(m):
        return "converge", info
    if reach:
        info["trend"] = round(H.extent_trend(mask), 3)
        if info["trend"] < H.REACH_MIN_EXTENT_TREND:
            return "trend", info
    if not H._is_isolated(full_lab, full_stats, x, top + y, w, h):
        return "isolated", info
    share = H.mouth_two_arms(mask, str(m["kind"]))
    info["two_arms"] = round(share, 3)
    if share < H.TWO_ARMS_MIN_SHARE:
        return "two_arms", info
    return "KEPT", info


def main(plate, page, win, out: pathlib.Path, slice_dir=None):
    (pws, _cells), = cell_map.load_prepared(PDF[plate], [page])
    ink = (pws.page.binary == 0).astype(np.uint8) * 255
    rows = staff_rows(pws)
    sps = sorted(r["spacing"] for r in rows)
    med = sps[len(sps) // 2]
    obs = pathlib.Path(slice_dir or (SLICES / plate / ("p%d" % page))) / "observations.jsonl"
    blanked = H.blank_point_detections(ink, det_boxes(obs, page), med)
    X0, Y0, X1, Y1 = win
    out.mkdir(parents=True, exist_ok=True)
    order = sorted(rows, key=lambda r: r["bottom"])
    for i, s in enumerate(order):
        top, bot = H._band_bounds(order, i)
        if bot < Y0 or top > Y1:
            continue
        print("staff", s["index"], "lines y %.0f-%.0f sp %.1f band %d-%d" % (s["top"], s["bottom"], s["spacing"], top, bot))
    r_search, r_iso = H.reach_inks(ink, blanked, rows)
    passes = [("pass0 plain", ink, blanked, False, H.MIN_WIDTH_SPACES),
              ("pass1 reach", r_iso, r_search, True, H.REACH_MIN_W_SP),
              ("pass2 straight", H.straight_runs(r_iso, med), H.straight_runs(r_search, med), True, H.REACH_LINE_MIN_W_SP)]
    for name, iso, search, reach, min_w in passes:
        _n, full_lab, full_stats, _c = cv2.connectedComponentsWithStats(iso, 8)
        for i, s in enumerate(order):
            sp = float(s["spacing"])
            top, bot = H._band_bounds(order, i)
            if bot < Y0 or top > Y1:
                continue
            band = search[top:bot, :]
            n, lab, stats, _c2 = cv2.connectedComponentsWithStats(band, 8)
            for k in range(1, n):
                x, y, w, h, a = stats[k]
                if x > X1 or x + w < X0 or top + y > Y1 or top + y + h < Y0 or w < 0.8 * sp:
                    continue
                why, info = first_failure(lab, stats, k, top, sp, full_lab, full_stats, reach, min_w)
                print(name, "staff", s["index"], "comp", [int(x), int(top + y), int(x + w), int(top + y + h)], "w %.2f sp" % (w / sp), "->", why, info)
        crop = search[Y0 - 40:Y1 + 40, X0 - 40:X1 + 40]
        cv2.imwrite(str(out / ("%s_p%d_%s.png" % (plate, page, name.replace(" ", "_")))), 255 - crop)


if __name__ == "__main__":
    a = sys.argv
    main(a[1], int(a[2]), tuple(int(v) for v in a[3:7]), pathlib.Path(a[7]), a[8] if len(a) > 8 else None)
