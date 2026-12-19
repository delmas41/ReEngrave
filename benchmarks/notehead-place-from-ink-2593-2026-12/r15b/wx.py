"""Wx, WHITE NEXT TO THE LINE (source: the head's own outline, raw one-bit raster, no bridging): inside a staff space, at the head's
middle columns (stems set aside), how many rows of white paper lie between the head's ink and a line. A head in a space fills it: no white
at either of its lines. A head on a line fills the near part of the spaces either side and leaves white at their far lines."""
import numpy as np, sys
sys.path.insert(0, "../r15")
from wit import ink, yof, O

def white_at(plate, h, line_k_step, toward_step):
    """rows of white paper next to the line at step `line_k_step`, going into the space toward `toward_step` (median over the head's
    middle columns); None where the columns cannot be read"""
    I = ink(plate, h["p"]); sp = h["sp"]; th = O.TH[plate]
    yl = yof(h["L"], line_k_step); d = 1 if toward_step > line_k_step else -1
    hw = h["w"] * sp; xs = [int(round(x)) for x in np.arange(h["cx"] - 0.22 * hw, h["cx"] + 0.22 * hw + 1)]
    xs = [x for x in xs if all(abs(x - sx) > th for sx in h["stems"]) and 0 <= x < I.shape[1]]
    if len(xs) < 2: return None
    # leave the line: start at the first white-or-head row past the line's band, measured from the line centre
    out = []
    lim = int(round(0.9 * sp))
    for x in xs:
        col = I[:, x]; y = int(round(yl))
        k = 0
        while k < th + 2 and 0 <= y + d * k < len(col) and col[y + d * k]: k += 1     # through the line's own band
        if k >= th + 2: out.append(0); continue    # ink runs on from the line: no white here
        w = 0
        while w < lim and col[y + d * (k + w)] == False: w += 1
        out.append(w)
    return float(np.median(out)) / sp

def Wx(plate, h, cands):
    """two candidates a step apart, one a line e and one a space s: is there white in space s at its far line?"""
    if len(cands) != 2 or abs(cands[0] - cands[1]) != 1: return None
    e = [c for c in cands if c % 2 == 0][0]; s = [c for c in cands if c % 2][0]
    f = s + (s - e)                         # the far line of space s
    wf = white_at(plate, h, f, e)
    wn = white_at(plate, h, e, e - (s - e))   # past the near line, on the other side: a head on e shows there
    return (e, s, wf, wn)

WHITE_T = 0.12   # white paper: at least this share of a space (Litolff 2 px, Brahms 3.5 px)
INK_T = 0.06     # no white: under one Litolff pixel

def Wx_choose(plate, h, cands):
    r = Wx(plate, h, sorted(cands))
    if not r or r[2] is None or r[3] is None: return None
    e, s, wf, wn = r
    if wf >= WHITE_T and wn < INK_T: return e
    if wf < INK_T and wn >= WHITE_T: return s
    return None
