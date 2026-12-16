"""ROADMAP 2.554 step 0 -- one header, every witness measured, and the crop the reader measures. TEST TOOLING; files nothing.
   python3 probe.py SCORE PAGE SYSTEM STAFF [--crop out.png]     (SCORE: moz|tch|lit|brh)
STAGED GATHER readers on the page binary (render_page, 600 dpi), the record's staff lines and its sibling header reads."""
import json, sys, os
import numpy as np
sys.path.insert(0, ".")
from types import SimpleNamespace as NS
from tools.omr import measure_extractor as ME
from tools.omr.staged import clef_pagewide as CP
sys.path.insert(0, "benchmarks/clef-at-line-start-third-publisher-2026-12")
import replay_2488 as RP

SC = "/private/tmp/claude-501/s/939606582134/scratchpad/2554"
ED = "/Users/seanjohnson/Desktop/ReEngrave/library/editions/"
SCORES = {
 "tch": ("tchaikovsky4-jurgenson-mvt1-whole-20261215-fourth", ED + "tchaikovsky/symphony-4-op36/tchaikovsky--symphony-4-op36--jurgenson--imslp377460.pdf"),
 "moz": ("mozart40-barenreiter-mvt1-whole-20261214-third", None),
 "lit": ("beethoven5-litolff-mvt1-whole-20261213-night", None),
 "brh": ("brahms1-breitkopf-mvt1-whole-20261213-night", None),
}
PDF = json.load(open(SC + "/pdfs.json")) if os.path.exists(SC + "/pdfs.json") else {}
_SL = {}
def slice_of(k):
    if k not in _SL: _SL[k] = json.load(open(f"{SC}/{SCORES[k][0]}.slice.json"))
    return _SL[k]
def pdf_of(k): return PDF.get(k) or SCORES[k][1]

def header(k, page, si, li, b=None):
    sl = slice_of(k)
    if b is None: b = RP.page_binary(pdf_of(k), page)
    ink = CP._ink(b)
    lines = [float(v) for v in sl["staff_lines"][f"staff/{page}/{si}/{li}"]]
    sp = sum(y - x for x, y in zip(lines, lines[1:])) / 4.0
    cb = sl["cell_box"][f"cell/{page}/{si}/{li}/0"]
    off = ME._cell_line_offset(NS(page=NS(binary=b)), NS(line_ys=[int(v) for v in lines], line_spacing_px=sp), int(cb[0]), int(cb[2]))
    lines = [v + (off[0] if off else 0) for v in lines]
    sib = []
    for o in sl["clef_obs"]:
        d = o["detail"]; s = o["subject"]
        if d.get("source") == "clef_pagewide" and d.get("standing") == "READ" and d.get("cell") == 0 and d.get("change") is False \
           and isinstance(o["value"], list) and len(o["value"]) == 4 and s.startswith(f"staff/{page}/{si}/") and s != f"staff/{page}/{si}/{li}":
            sib.append(o["value"])
    if not sib:
        return None
    xa, xb = min(v[0] for v in sib) - 0.3 * sp, max(v[2] for v in sib) + 0.3 * sp
    ll = CP.local_lines(ink, lines, sp, xa)
    return dict(b=b, ink=ink, lines=ll, sp=sp, xa=xa, xb=xb, cb=cb, nsib=len(sib))

def probe(k, page, si, li, crop=None, quiet=False):
    h = header(k, page, si, li)
    if h is None: return None
    ink, ll, sp, xa, xb = h["ink"], h["lines"], h["sp"], h["xa"], h["xb"]
    place = [xa, ll[0] - 2.5 * sp, xb, ll[4] + 2.5 * sp]
    bl = CP.barline_left_of(ink, ll, sp, place[0] - 0.5 * sp, place[0] + 0.8 * sp)
    p2 = [float(bl + 1), place[1], place[2], place[3]] if bl is not None and bl + 1 < place[2] else place
    res = {"place": [round(v) for v in place], "place_after_barline": [round(v) for v in p2], "barline_x": bl, "sp": round(sp, 2)}
    cs = CP.c_bars(ink, ll, sp, p2[0], p2[2])
    res["c_bars"] = [{kk: c.get(kk) for kk in ("x0", "x1", "bar_width_spaces", "bar_run_spaces", "thin_beside_spaces", "thin_beside_edges_spaces",
                                                "bowl_fill_upper", "bowl_fill_lower", "bowl_asymmetry", "g_shape", "outside_middle", "passed", "why")} for c in cs]
    res["c_uprights"] = CP.c_uprights(ink, ll, sp, p2[0], p2[2])
    res["header"] = {kk: v for kk, v in CP.read_header_ink(ink, place, ll, sp).items() if kk in ("passed", "plain", "kind", "family", "why", "witness", "line", "candidates")}
    if crop:
        import cv2
        y0, y1 = int(ll[0] - 3 * sp), int(ll[4] + 3 * sp)
        x0, x1 = int(xa - 1.5 * sp), int(xb + 1.0 * sp)
        im = (255 - h["b"][y0:y1, x0:x1].astype(np.uint8) * 255) if h["b"].max() == 1 else h["b"][y0:y1, x0:x1].copy()
        im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
        im = cv2.resize(im, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)
        for xx in (p2[0], p2[2]):   # the window the reader measures (blue)
            cv2.line(im, (int((xx - x0) * 3), 0), (int((xx - x0) * 3), im.shape[0] - 1), (255, 0, 0), 1)
        cv2.imwrite(crop, im)
    if not quiet: print(json.dumps(res, default=str))
    return res

if __name__ == "__main__":
    a = sys.argv[1:]
    probe(a[0], int(a[1]), int(a[2]), int(a[3]), a[a.index("--crop") + 1] if "--crop" in a else None)
