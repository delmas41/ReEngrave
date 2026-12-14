"""ROADMAP 2.488 step 0 -- one line start, every witness the clef reader measures there: the C bars in the header window (passed or why,
with their shape numbers), each clef-class box read as the header reads it, and the by-ink reader at the box. TEST TOOLING.

    python3 probe_2488.py SLICE.json PDF PAGE SYSTEM STAFF [--grid on --step0 STEP0.json]
"""
import json, sys
sys.path.insert(0, ".")
from tools.omr import measure_extractor as ME
from tools.omr.staged import clef_pagewide as CP
from types import SimpleNamespace as NS
sys.path.insert(0, "benchmarks/clef-at-line-start-third-publisher-2026-12")
import replay_2488 as RP


def probe(sl, pdf, page, si, li, grid="record", step0=None, crop=None):
    b = RP.page_binary(pdf, page)
    ink = CP._ink(b)
    lines = [float(v) for v in sl["staff_lines"][f"staff/{page}/{si}/{li}"]]
    sp = sum(y - x for x, y in zip(lines, lines[1:])) / 4.0
    cb = sl["cell_box"][f"cell/{page}/{si}/{li}/0"]
    x0, x1 = RP.on_cell0(step0, page)[si] if grid == "on" else (cb[0], cb[2])
    off = ME._cell_line_offset(NS(page=NS(binary=b)), NS(line_ys=[int(v) for v in lines], line_spacing_px=sp), int(x0), int(x1))
    head = [v + (off[0] if off else 0) for v in lines]
    xe = x0 + CP.HEADER_WINDOW_SPACES * sp
    print(f"staff/{page}/{si}/{li} sp={sp:.2f} cell0 x {x0:.0f}-{x1:.0f} header to {xe:.0f}; lines {[round(v) for v in lines]} head {[round(v) for v in head]}")
    for c in CP.c_bars(ink, head, sp, x0, xe):
        print("  C bar", {k: c.get(k) for k in ("x0", "x1", "bar_width_spaces", "bar_run_spaces", "thin_beside_spaces",
                                                 "thin_beside_edges_spaces", "bowl_fill_upper", "bowl_fill_lower", "bowl_asymmetry",
                                                 "g_shape", "g_tail_fill", "symmetry", "outside_middle", "passed", "why")})
    for bx in sl["clef_boxes"]:
        if bx["subject"].startswith(f"glyph/{page}/{si}/{li}/") and bx["box"] and bx["box"][0] < xe:
            pb = [float(v) for v in bx["box"]]
            ll = CP.local_lines(ink, head, sp, pb[0])
            n = bx["cls"]
            if n.startswith("clefG"):
                got = CP.read_g(ink, [pb[0], ll[0] - 2.5 * sp, pb[2], ll[4] + 2.5 * sp], ll, sp, box_witness=True, heads=[])
            elif n.startswith("clefF"):
                got = CP.read_mid_f(n, pb, ink, ll, sp)
            else:
                got = CP.read_box(n, pb, ink, ll, sp, header=True)
            print("  box", n, [round(v) for v in pb], {k: v for k, v in got.items() if k not in ("box",)})
            hi = CP.read_header_ink(ink, [pb[0] - 0.3 * sp, ll[0] - 2.5 * sp, pb[2] + 0.3 * sp, ll[4] + 2.5 * sp], ll, sp)
            print("    by-ink at the box:", {k: v for k, v in hi.items() if k not in ("box",)})
    if crop:
        import numpy as np, cv2
        y0, y1 = int(lines[0] - 3 * sp), int(lines[4] + 3 * sp)
        im = (255 - b[y0:y1, int(x0) - 20:int(xe) + 40].astype(np.uint8) * 255) if b.max() == 1 else b[y0:y1, int(x0) - 20:int(xe) + 40]
        im = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
        cv2.imwrite(crop, im)


if __name__ == "__main__":
    a = sys.argv[1:]
    grid = "on" if "--grid" in a and a[a.index("--grid") + 1] == "on" else "record"
    step0 = json.load(open(a[a.index("--step0") + 1])) if "--step0" in a else None
    crop = a[a.index("--crop") + 1] if "--crop" in a else None
    probe(json.load(open(a[0])), a[1], int(a[2]), int(a[3]), int(a[4]), grid, step0, crop)
