"""r15b: two witnesses the look added, outside the pipeline.
Wb  THE HEAD'S TOUCH (source: the head's own outline). A head in a space fills its space: its ink runs to the line above and the line
    below. A head on a line stops short of the lines either side of it: white paper is left between the head and the next line up
    and down. Never where the head's ink is fused with another mark (its outline taller than one head), never against a line that is not
    printed at the head (a ledger step with no ledger line: white only).
Ws  THE SECOND'S PARTNER (source: another note + the engraving convention, page-facts 'a second puts heads on BOTH sides', Sean
    2026-11-13 'Yes, always'): two heads on opposite sides of one stem, overlapping in height, are a second; the higher is right of the
    stem. Its partner read with one step plainly by the first look puts this head one step away. Never where the partner is itself
    unsure, never where the heads are not on opposite sides of a stem they share."""
import numpy as np
import wit as Wm
from wit import ink, posf, yof, O

TOUCH_PX = 1.0      # one-bit edge: the head's end within a pixel of the line's edge touches it
WHITE_SP = 0.12     # white this wide (in staff spaces) between the head's end and a line is paper
MAX_ONE_HEAD = 1.5  # a head's outline taller than this (sp) is fused with another mark

def _lines_ext(L):
    g = (L[4] - L[0]) / 4.0
    return [(k, L[0] + (k) * g if k < 0 or k > 4 else L[k]) for k in range(-6, 11)]

def _printed(I, y, x0, x1, sp, th):
    r = int(round(y)); xs = list(range(int(x0 - 0.9 * sp), int(x0 - 0.15 * sp))) + list(range(int(x1 + 0.15 * sp), int(x1 + 0.9 * sp)))
    xs = [x for x in xs if 0 <= x < I.shape[1]]
    if not xs: return False
    return any(I[r + d, xs].mean() > 0.5 for d in range(-th // 2 - 1, th // 2 + 2) if 0 <= r + d < I.shape[0])

def Wb(plate, h):
    if h["h"] > MAX_ONE_HEAD: return None, "fused"
    I = ink(plate, h["p"]); sp = h["sp"]; th = O.TH[plate]; L = h["L"]
    y0, y1 = float(h["y0"]), float(h["y1"])
    hw = h["w"] * sp; x0, x1 = h["cx"] - hw / 2, h["cx"] + hw / 2
    LS = _lines_ext(L)
    def side(y, up):
        # the nearest line whose band holds or lies beyond the head's end
        if up:
            cand = [(k, ly) for k, ly in LS if ly - th / 2 - TOUCH_PX <= y]
            k, ly = max(cand, key=lambda z: z[1]); edge = ly + th / 2; gap = y - edge
        else:
            cand = [(k, ly) for k, ly in LS if ly + th / 2 + TOUCH_PX >= y]
            k, ly = min(cand, key=lambda z: z[1]); edge = ly - th / 2; gap = edge - y
        printed = 0 <= k <= 4 or _printed(I, ly, x0, x1, sp, th)
        if gap <= TOUCH_PX and printed: return k, "touch"
        if gap >= WHITE_SP * sp: return k, "white"
        return k, None
    ka, va = side(y0 - 0.5, True); kb, vb = side(y1 + 0.5, False)
    if va == "touch" and vb == "touch" and kb == ka + 1: return 2 * ka + 1, "space"
    if va == "white" and vb == "white" and kb == ka + 2: return 2 * (ka + 1), "line"
    return None, (va, vb, ka, kb)

def first_step(d):
    """the first look's one plain step: one ink reading, agreeing with the box"""
    if "head_place_from_ink" not in d or "head_place_box_disagrees" in d: return None
    if len(set(int(v) for v in d.get("head_place_ink_steps", []) or [])) >= 2: return None
    return int(d["head_place_from_ink"])

def Ws(s, h, heads, inkd, cell_heads):
    sp = h["sp"]; best = None
    for t in cell_heads:
        if t == s: continue
        g = heads[t]
        dy = abs(g["cy"] - h["cy"]) / sp; dx = abs(g["cx"] - h["cx"]) / sp
        if not (0.25 <= dy <= 0.85 and 0.55 <= dx <= 1.6): continue
        shared = [x for x in h["stems"] if any(abs(x - y) <= 2 for y in g["stems"]) and min(h["cx"], g["cx"]) < x < max(h["cx"], g["cx"])]
        if not shared: continue
        ps = first_step(inkd.get(t, {}))
        if ps is None: return None
        # higher (smaller step) right of the stem; heads overlap in height so the partner is one step away
        sx = shared[0]
        if (h["cx"] > sx) != (h["cy"] < g["cy"]): return None    # higher on the LEFT: two voices, not a second
        st = ps - 1 if h["cx"] > sx else ps + 1
        if best is not None and best != st: return None
        best = st
    return best
