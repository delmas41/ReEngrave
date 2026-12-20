"""2.602 r2 D(iv) PROBE (no build): is a word between two staves the CLOSEST staff's? Sean 2026-12-19 (pesante): "When they are not crowded
they generally will belong to the staff they are closest to? Maybe?". Read-only, outside the pipeline.
Every READ word of Probe W's rerun (run1.pkl, the pipeline's own text reader on the nine truth pages) whose box lies in the gap between two
staves of one system. Measured on the 600-dpi raster (probe-F2 binaries), locally at the word's own columns, in the page's staff spaces:
  d_up / d_dn  -- white from the word's own ink to the upper staff's bottom line / the lower staff's top line (each line found locally:
                  the darkest row within half a space of where the staff model puts it, over the word's columns);
  i_up / i_dn  -- white from the word's ink to the NEAREST ink above / below in those columns (a note, beam, slur or the line itself).
CROWDED (OURS, proposed): another mark's ink stands between the word and its nearer staff (i_near < d_near - 0.25 sp), or the word is
within one space of both staves, or the gap between the two staves is under 4 spaces.
His staff: the one of the two (same bar, +-1) whose truth holds a word of the same first letters. argv[1] = out json."""
import sys, json, pickle, collections, re, unicodedata
import numpy as np
exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/r2602/h_moz.py').read().split("def dets_for")[0])
from tools.omr.staged import bar_truth as BT
W = pickle.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/probe-W/run1.pkl', 'rb'))
truth = BT.load_truth()
def fold(s):
    s = unicodedata.normalize("NFD", s or ""); s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", "", s.lower())
tw = {}
for (plate, page), bars in truth.items():
    for b in bars:
        pl = b["place"]
        ws = [k for k in BT.canon([x for x, _ in BT.parse_marks(b.get("marks") or "")]) if BT.mark_kind(k) in ("word", "dynamic")]
        tw[(plate, page, pl["system"], pl["staff"], pl["cell"])] = ws
def has(plate, page, s, st, c, text):
    f = fold(text)[:4]
    for dc in (0, -1, 1):
        for w in tw.get((plate, page, s, st, c + dc), []):
            g = fold(w)
            if f and g and (g.startswith(f) or f.startswith(g[:4])):
                return True
    return False
def local_line(B, y, x0, x1, sp):
    lo, hi = int(y - sp / 2), int(y + sp / 2) + 1
    rows = B[lo:hi, x0:x1].mean(axis=1)
    return lo + int(np.argmax(rows)) if rows.size else y
out = []
for (plate, page), r in W.items():
    B = np.load(f'/private/tmp/claude-501/s/939606582134/scratchpad/probe-F2/bin_{plate}_{page}.npy', mmap_mode='r')
    B = (np.asarray(B) > 0) if np.asarray(B).max() == 1 else (np.asarray(B) < 128)
    pws, cells, local = load(plate, page)
    staves = sorted(pws.staves, key=lambda s: s.line_ys[0])
    for c in r["rows"]:
        if not c["accepted"]:
            continue
        x0, y0, x1, y1 = c["bbox"]
        cy = (y0 + y1) / 2
        pair = None
        for a, b in zip(staves, staves[1:]):
            if a.system_index == b.system_index and a.line_ys[4] < cy < b.line_ys[0]:
                pair = (a, b)
        if pair is None:
            continue
        a, b = pair
        sp = (a.line_ys[4] - a.line_ys[0]) / 4.0
        ya = local_line(B, a.line_ys[4], x0, x1, sp); yb = local_line(B, b.line_ys[0], x0, x1, sp)
        box = B[max(ya + 2, y0):min(yb - 1, y1), x0:x1]
        rows = np.where(box.sum(axis=1) > 0)[0]
        if rows.size == 0:
            continue
        it, ib = max(ya + 2, y0) + rows[0], max(ya + 2, y0) + rows[-1]
        cols = np.where(B[it:ib + 1, x0:x1].any(axis=0))[0] + x0
        above = B[ya + 2:it, cols] if cols.size else B[ya + 2:it, x0:x1]
        below = B[ib + 1:yb - 1, cols] if cols.size else B[ib + 1:yb - 1, x0:x1]
        ar = np.where(above.any(axis=1))[0]; br = np.where(below.any(axis=1))[0]
        # nearest ink above: the last inked row above the word that is separated from it by white
        i_up = (it - (ya + 2 + ar[-1])) / sp if ar.size else (it - ya) / sp
        i_dn = ((ib + 1 + br[0]) - ib) / sp if br.size else (yb - ib) / sp
        d_up, d_dn = (it - ya) / sp, (yb - ib) / sp
        la, lb = local.get(a.staff_index), local.get(b.staff_index)
        hs = [has(plate, page, la[0], la[1], c["meas"], c["accepted"]), has(plate, page, lb[0], lb[1], c["meas"], c["accepted"])]
        his = "upper" if hs == [True, False] else ("lower" if hs == [False, True] else ("both" if all(hs) else "none"))
        ours = "upper" if c["staff"] == a.staff_index else ("lower" if c["staff"] == b.staff_index else "other")
        near = "upper" if d_up < d_dn else "lower"
        dn, inear = min(d_up, d_dn), (i_up if near == "upper" else i_dn)
        gap = (yb - ya) / sp
        crowd = []
        if inear < dn - 0.25: crowd.append("mark_between")
        if max(d_up, d_dn) < 1.0: crowd.append("near_both")
        if gap < 4.0: crowd.append("narrow_gap")
        out.append(dict(plate=plate, page=page, sys=la[0], upper=la[1], cell=c["meas"], text=c["accepted"], cat=c["cat"],
                        d_up=round(d_up, 2), d_dn=round(d_dn, 2), i_up=round(i_up, 2), i_dn=round(i_dn, 2), gap=round(gap, 2),
                        crowded=crowd, his=his, ours=ours, closest=near, sibling=c["sibling"]))
json.dump(out, open(sys.argv[1], "w"), indent=0)
T = collections.Counter()
for x in out:
    if x["his"] not in ("upper", "lower"):
        T[(x["plate"], "his:" + x["his"])] += 1
        continue
    T[(x["plate"], "crowded" if x["crowded"] else "clear", x["cat"], "closest " + ("RIGHT" if x["closest"] == x["his"] else "WRONG"),
       "today " + ("RIGHT" if x["ours"] == x["his"] else "WRONG"))] += 1
for k, v in sorted(T.items()):
    print(k, v)
