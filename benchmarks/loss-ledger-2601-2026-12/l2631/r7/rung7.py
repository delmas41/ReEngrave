"""L2631 r7 RULE C (count the ladder): a far head's place is the number of ledger strokes standing between it and its staff, and what
the last one does to the head. A ledger stroke is a thin stroke (no thicker than two of this staff's lines) at least as wide as this
page's head, in the head's columns; one hidden inside another head still shows its ends beyond that head (both ends thin, or one
end thin and the other at the stem). Counted from the staff outward, every stroke whose rows lie nearer the staff than the head's
own ink; the next stroke out runs THROUGH the head when it lies inside the head's solid core rows away from both edges -> the head
is on it; otherwise the head hangs in the space beyond the last stroke, touching it (no paper row between the stroke and the head's
ink). NEVER: a stroke at the head's edge that neither clearly runs through it nor clearly stops at it; paper between the last stroke
and the head (a far head always touches or holds a line: Sean 2026-09-29); a stroke the head's columns show only on one side with no
stem at the other.
usage: rung7.py fs|bra RUN.json OUT.json"""
import json, sys, os, collections
import numpy as np
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
sys.path.insert(0, f"{L}/r2")
from inklib import vrun
PL, fn, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
rows = json.load(open(fn))


def strokes(B, x0, x1, ya, yb, wmin, tmax, stemx):
    ya, yb = max(0, int(ya)), min(B.shape[0] - 1, int(yb)); x0, x1 = max(0, int(x0)), min(B.shape[1] - 1, int(x1))
    good = []
    for y in range(ya, yb + 1):
        row = B[y, x0:x1 + 1]; best = 0; bs = None; s = None
        for i, v in enumerate(row):
            if v and s is None: s = i
            if (not v or i == len(row) - 1) and s is not None:
                e = i if v else i - 1
                if e - s + 1 > best: best, bs = e - s + 1, (s, e)
                s = None
        if best < wmin: good.append(False); continue
        a, b = bs[0] + x0, bs[1] + x0
        ta, tb = vrun(B, y, a + 2)[0] <= tmax, vrun(B, y, b - 2)[0] <= tmax
        at_stem = lambda x: any(abs(x - s_) <= 4 for s_ in stemx)
        good.append((ta and tb) or (ta and at_stem(b)) or (tb and at_stem(a)))
    out = []; s = None
    for i, g in enumerate(good + [False]):
        if g and s is None: s = i
        if not g and s is not None: out.append((ya + s, ya + i - 1)); s = None
    return out


res = {}
for p in sorted(set(r["page"] for r in rows)):
    z = np.load(f"{L}/r3/ras/{PL}.p{p}.npz"); shp = tuple(z["shape"])
    B = np.unpackbits(z["bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
    for i, r in enumerate(rows):
        if r["page"] != p or not r.get("box") or not r.get("m") or "cores" not in r["m"]: continue
        m = r["m"]; st = pf[PF[p]]["pages"][str(p)]["staves"].get(f"staff/{p}/{r['sys']}/{r['staff']}")
        if not st or m.get("i0") is None: continue
        sp, H, W, lt = m["sp"], m["H"], m["W"], m["lt"]
        above = r["side"] == "above"
        c = m["cores"][m["i0"]]; D = m["D"]
        top, bot = c[0] - D / 2.0, c[1] + D / 2.0          # the head's ink rows: its solid core grown back by the wearing disk
        oL = st["staff_lines"][0] if above else st["staff_lines"][-1]
        # stem columns: a vertical run taller than two heads beside the head
        stemx = [x for x in range(int(m["hl"]) - 3, int(m["hr"]) + 4) if 0 <= x < B.shape[1] and any(vrun(B, int(y), x)[0] > 2 * H for y in (top, (top + bot) / 2, bot))]
        x0, x1 = m["hl"] - 0.6 * W, m["hr"] + 0.6 * W
        if above: S = strokes(B, x0, x1, bot + 1 - 0.0, oL - lt, 0.9 * W, 2 * lt + 1, stemx); S = sorted(S, key=lambda t: -t[0])  # staff outward
        else: S = strokes(B, x0, x1, oL + lt, top - 1, 0.9 * W, 2 * lt + 1, stemx); S = sorted(S)
        # strokes inside the head's own rows (through) -- the head's rows hold thick ink, so look at the stroke's ends beyond the head
        thr = strokes(B, x0, x1, top + 1, bot - 1, 1.05 * (m["hr"] - m["hl"]), 2 * lt + 1, stemx)
        h = bot - top
        mid = [t for t in thr if top + 0.25 * h <= (t[0] + t[1]) / 2.0 <= top + 0.75 * h]
        edge = [t for t in thr if t not in mid]
        k = len(S)
        if edge: res[i] = dict(q=None, why="C:stroke_at_the_heads_edge", k=k); continue
        if mid and len(mid) == 1:
            res[i] = dict(q=2 * (k + 1), why="C:through", k=k); continue
        if len(mid) > 1: res[i] = dict(q=None, why="C:two_strokes_in_the_head", k=k); continue
        # hangs beyond the last stroke (or the staff line): touching = no paper row between it and the head's ink, in the head's columns
        last = S[-1] if S else None
        ylast = (last[0] if above else last[1]) if last else (oL - lt / 2.0 if above else oL + lt / 2.0)
        ys = range(int(min(ylast, bot if above else top)), int(max(ylast, bot if above else top)) + 1)
        cols = [x for x in range(int(m["hl"]) + 2, int(m["hr"]) - 1) if x not in stemx]
        paper_row = any(not B[y, cols].any() for y in ys if cols) if cols else True
        if paper_row: res[i] = dict(q=None, why="C:paper_between_the_last_stroke_and_the_head", k=k); continue
        res[i] = dict(q=2 * k + 1, why="C:touch", k=k)
    del B, z
json.dump({str(k): v for k, v in res.items()}, open(OUT, "w"))
print(PL, len(res), collections.Counter(v["why"] for v in res.values()))
