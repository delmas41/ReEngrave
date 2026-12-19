"""2.602 r2 D(i) PROBE (no build): one `f` boxed twice. Can the INK say how many `f`s stand in a run of `f` boxes -- the run's ink width
against the page's own single `f` (the median ink width of runs his truth and our file both read as one `f`)? Read-only.
For every dynamic item on the nine truth pages whose truth and written text are both `f`, `ff` or `fff` (joined.json, round 1): the
union of the detector's `dynamicF` boxes at the written word (a box only says where to look), the ink inside it on the 600-dpi raster
(columns holding ink over at least a third of the letter height), its width / the page's single-f width -> letters by the ink.
Counted both ways: where our count was wrong (one letter boxed twice) and where it was right. argv[1] = joined.json"""
import sys, json, collections
import numpy as np
J = json.load(open(sys.argv[1]))
_B = {}
def binimg(plate, page):
    if (plate, page) not in _B:
        b = np.asarray(np.load(f'/private/tmp/claude-501/s/939606582134/scratchpad/probe-F2/bin_{plate}_{page}.npy', mmap_mode='r'))
        _B[(plate, page)] = (b > 0) if b.max() == 1 else (b < 128)
    return _B[(plate, page)]
def fonly(s):
    return isinstance(s, str) and s and set(s) == {"f"} and len(s) <= 3
rows = []
for it in J:
    if it["kind"] != "mark:dynamic" or not fonly(it.get("truth")) or not fonly(it.get("got")):
        continue
    ws = [w for d in (it["lean"].get("dynamic") or []) for w in ((d.get("detail") or {}).get("words") or []) if w.get("text") == it["got"]]
    if not ws:
        continue
    x0w = ws[0]["x_page"]
    fs = [d["bbox"] for d in it.get("det_dynamic") or [] if d["cls"] == "dynamicF"]
    seed = [b for b in fs if abs(b[0] - x0w) < 2]
    if not seed:
        continue
    y0, y1 = seed[0][1], seed[0][3]
    h = y1 - y0
    run = [b for b in fs if min(b[3], y1) - max(b[1], y0) > 0.5 * h and x0w - 2 <= b[0] <= x0w + 3 * h]
    X0, X1 = int(min(b[0] for b in run)), int(max(b[2] for b in run))
    B = binimg(it["plate"], it["page"])[int(y0):int(y1), X0:X1]
    cols = np.where(B.sum(axis=0) >= h / 3.0)[0]
    width = (cols[-1] - cols[0] + 1) if cols.size else 0
    rows.append(dict(plate=it["plate"], page=it["page"], truth=it["truth"], got=it["got"], width=int(width), h=round(h, 1), nbox=len(run)))
single = collections.defaultdict(list)
for r in rows:
    if r["truth"] == "f" and r["got"] == "f":
        single[r["plate"]].append(r["width"] / r["h"])
med = {p: float(np.median(v)) for p, v in single.items()}
T = collections.Counter()
for r in rows:
    ratio = (r["width"] / r["h"]) / med[r["plate"]]
    r["ratio"] = round(ratio, 2)
    T[(r["plate"], "truth " + r["truth"], "got " + r["got"], "ratio %.1f" % ratio)] += 1
print("single-f width/height median:", {k: round(v, 2) for k, v in med.items()}, {k: len(v) for k, v in single.items()})
for k, v in sorted(T.items()):
    print(k, v)
