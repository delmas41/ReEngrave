"""ROADMAP 2.379 step 0 -- pairs of page-arc runs (the PAGE arc reader, `page_arcs.gather_page_arcs`, STAGED GATHER) on one staff where one run's end
meets the other run's ink: candidates for ONE printed arc read as TWO runs. Reading only; every candidate is cropped for a look by eye (the count is
what the crops show, not this script's guess).

    python3 benchmarks/arc-unwitnessed-2026-11/r5_split_census.py PLATE PAGE BINDING_JSON OUTDIR

A pair (A, B): same staff, A's right end lies within MEET_SP of B's traced points (B passes through where A stops) or B's left end within MEET_SP of
A's traced points, and the two do not simply lie on top of each other (each has at least 2 sp of its own). For each: the nearest barline claim's
x to the meeting point (sp), and whether a word claim's rectangle is within 1 sp of it. Writes OUTDIR/<plate>_p<N>_<i>.png (the pair drawn, red = A,
blue = B) and prints one line each.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")
MEET_SP = 0.6
GAP_SP = 3.0
WIDE = bool(__import__("os").environ.get("R5_WIDE"))     # second pass: an end-to-start gap up to GAP_SP with a barline claim inside it


def _dist(p, pts):
    return float(np.min(np.hypot(pts[:, 0] - p[0], pts[:, 1] - p[1])))


def main(a):
    from PIL import Image, ImageDraw
    from tools.omr.staged import lane_report as LR
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from r5_crop import page_binary
    plate, page = a[0], int(a[1])
    runs = [r for r in json.loads(pathlib.Path(a[2]).read_text())["runs"] if r.get("value") in ("run", "seeded")]
    out = pathlib.Path(a[3])
    out.mkdir(parents=True, exist_ok=True)
    sp = 27.5 if plate == "brahms" else 15.75
    rec = LR.load_slices(SLICES / plate / ("p%d" % page))
    bars, words = [], []
    for r in rec["observations"]:
        d = r.get("detail") or {}
        if r.get("quantity") == "claimed_area" and d.get("unit") == "area" and isinstance(r.get("value"), list) and len(r["value"]) == 4:
            if d.get("owner") == "barline":
                bars.append([float(v) for v in r["value"]])
            elif d.get("owner") == "word":
                words.append([float(v) for v in r["value"]])
    b = page_binary(plate, page)
    P = {r["id"]: np.array(r["detail"]["points"], float) for r in runs}
    n = 0
    for A in runs:
        for B in runs:
            if A is B or list(A["detail"].get("staff") or []) != list(B["detail"].get("staff") or []):
                continue
            pa, pb = P[A["id"]], P[B["id"]]
            if pa[-1, 0] >= pb[-1, 0] or pa[0, 0] >= pb[0, 0]:
                continue
            ea, sb = pa[-1], pb[0]
            near = _dist(ea, pb) <= MEET_SP * sp or _dist(sb, pa) <= MEET_SP * sp or float(np.hypot(*(ea - sb))) <= MEET_SP * sp
            # a wider gap with a barline in it (the split the row names: A stops at the barline's ink, B starts on its far side)
            gap_bar = (0 < sb[0] - ea[0] <= GAP_SP * sp and abs(sb[1] - ea[1]) <= 0.5 * sp
                       and any(bx[0] - 2 <= sb[0] and bx[2] + 2 >= ea[0] and bx[1] - sp <= ea[1] <= bx[3] + sp for bx in bars))
            if WIDE and not near and not gap_bar:
                continue
            if not WIDE and not near:
                continue
            if WIDE and near:
                continue          # the wide pass lists only what the first pass did not
            own_a = float(np.sum(np.min(np.hypot(pa[:, None, 0] - pb[None, :, 0], pa[:, None, 1] - pb[None, :, 1]), axis=1) > 0.3 * sp))
            own_b = float(np.sum(np.min(np.hypot(pb[:, None, 0] - pa[None, :, 0], pb[:, None, 1] - pa[None, :, 1]), axis=1) > 0.3 * sp))
            if own_a < 3 or own_b < 3:
                continue
            mx, my = (ea + sb) / 2.0 if float(np.hypot(*(ea - sb))) <= MEET_SP * sp else (ea if _dist(ea, pb) <= MEET_SP * sp else sb)
            bar = [bx for bx in bars if bx[1] - sp <= my <= bx[3] + sp]
            bar_dx = min((min(abs(mx - bx[0]), abs(mx - bx[2])) if not (bx[0] <= mx <= bx[2]) else 0.0) for bx in bar) / sp if bar else None
            word = any(wx[0] - sp <= mx <= wx[2] + sp and wx[1] - sp <= my <= wx[3] + sp for wx in words)
            x0 = int(min(pa[:, 0].min(), pb[:, 0].min()) - 2 * sp)
            x1 = int(max(pa[:, 0].max(), pb[:, 0].max()) + 2 * sp)
            y0 = int(min(pa[:, 1].min(), pb[:, 1].min()) - 4 * sp)
            y1 = int(max(pa[:, 1].max(), pb[:, 1].max()) + 4 * sp)
            im = Image.fromarray(b[max(0, y0):y1, max(0, x0):x1]).convert("RGB")
            d = ImageDraw.Draw(im)
            for pts, c in ((pa, (230, 0, 0)), (pb, (0, 0, 230))):
                d.line([(p[0] - max(0, x0), p[1] - max(0, y0)) for p in pts], fill=c, width=2)
            f = out / ("%s%s_p%d_%02d.png" % ("wide_" if WIDE else "", plate, page, n))
            if im.width > 1400:
                im = im.resize((1400, int(im.height * 1400 / im.width)))
            im.save(f)
            print("%s p%d #%02d A %s B %s staff %s meet (%d,%d) barline_dx_sp %s word_near %s" % (
                plate, page, n, A["id"], B["id"], A["detail"].get("staff"), mx, my, None if bar_dx is None else round(bar_dx, 2), word))
            n += 1
    print("%s p%d pairs %d (runs %d)" % (plate, page, n, len(runs)))


if __name__ == "__main__":
    main(sys.argv[1:])
