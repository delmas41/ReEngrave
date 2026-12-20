"""2.595 r5 item 2: the reach measured from the head's own INK, not its box centre.

    python3 r5_reach_ink.py PLATE PAGE FILE.musicxml PROBE.json RASTER.npy OUT.json

For every page-arc end on PAGE the binder named a head for (bound, or refused `end_far_beyond_head` with its candidate) -- the last binder call per run:
  * the end: the run's EXTENDED ink end (the tracer's end through the head, `rows[..].ends`), ink;
  * the head's ink: the black pixels of the page raster inside the head's box grown by a quarter space, less the rows a staff or ledger line runs
    straight through (black across the whole grown box and on past both sides) -- the box only says where to look;
  * `dist_sp`: the end to the NEAREST head-ink pixel, in the run's staff spaces; `across_sp`: how far the end stands left/right outside that ink's
    column (0 when the end is over or under the head's ink);
  * truth: stems.py's `right(head, start|stop)` on his judged bars.
Classes: bound-right, bound-wrong, refused-right (the refused candidate was his note), refused-wrong. Ends bound via a stem tip or by 2.338 ink are
left out (the cut-off is not asked of them), as in r4_reach."""
import json, sys, os, collections
import numpy as np
sys.path.insert(0, os.getcwd())
PL, PAGE_S, XML, PROBE, RASTER, OUT_JSON = sys.argv[1:7]
sys.argv = [sys.argv[0], PL, PAGE_S, XML, PROBE, "1.0"]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stems.py")).read().split("# stems per staff")[0])
PG = int(PAGE_S)
A = np.load(RASTER, mmap_mode="r")
row_of = {}
for k, rw in P["rows"].items():
    if rw.get("ordinal") is not None:
        row_of.setdefault((int(str(rw.get("subject", "page/-1")).split("/")[1]), rw["ordinal"]), rw)
last = {}
for c in P["calls"]:
    last[(c["ord"], tuple(c["ends"]["left"]))] = c

def head_ink(h, sp):
    g = 0.25 * sp
    x0, x1 = int(h["cx"] - h["w"] / 2 - g), int(h["cx"] + h["w"] / 2 + g) + 1
    y0, y1 = int(h["cy"] - h["h"] / 2 - g), int(h["cy"] + h["h"] / 2 + g) + 1
    x0, y0 = max(x0, 2), max(y0, 0)
    sub = np.asarray(A[y0:y1, x0:x1]).copy()
    if sub.size == 0:
        return None
    w = x1 - x0
    for r in range(sub.shape[0]):
        y = y0 + r
        if sub[r].all() and A[y, max(x0 - 2, 0)] and A[y, min(x1 + 1, A.shape[1] - 1)]:
            sub[r] = False
    ys, xs = np.nonzero(sub)
    if len(xs) == 0:
        return None
    return xs + x0, ys + y0

rows = []
for c in last.values():
    keys = [h["key"] for h in c["heads"] if not h["tip"]]
    if not keys or int(keys[0].split("/")[1]) != PG:
        continue
    rw = row_of.get((PG, c["ord"]))
    hx = {h["key"]: h for h in c["heads"] if not h["tip"]}
    sp = float(c["sp"])
    for s_, i_ in (("left", 0), ("right", 1)):
        e = (c.get("b") or {}).get(s_) or {}
        if e.get("via_stem_tip") or e.get("by_ink"):
            continue
        k = e.get("head") if e.get("head") else ((e.get("candidates") or [None])[0] if e.get("unbound") == "end_far_beyond_head" else None)
        if isinstance(k, list):
            k = k[0]
        if not isinstance(k, str) or k not in hx:
            continue
        ex, ey = (rw["ends"][i_][:2] if rw and rw.get("ends") else c["ends"][s_])
        ink = head_ink(hx[k], sp)
        if ink is None:
            continue
        xs, ys = ink
        d = float(np.min(np.hypot(xs - ex, ys - ey))) / sp
        across = (0.0 if xs.min() <= ex <= xs.max() else min(abs(ex - xs.min()), abs(ex - xs.max()))) / sp
        side = c.get("side")
        bc = ((ey - hx[k]["cy"]) if side == "below" else (hx[k]["cy"] - ey) if side == "above" else abs(ey - hx[k]["cy"])) / sp
        t = right(k, "start" if s_ == "left" else "stop")
        if t not in ("right", "wrong"):
            continue
        rows.append(dict(ord=c["ord"], end=s_, head=k, bound=bool(e.get("head")), truth=t, dist_sp=round(d, 2), across_sp=round(across, 2),
                         box_centre_beyond_sp=round(bc, 2), ext=[ex, ey]))
json.dump(rows, open(OUT_JSON, "w"), indent=0)
cls = collections.defaultdict(list)
for r in rows:
    cls[("bound" if r["bound"] else "refused") + "-" + r["truth"]].append(r)
for name in ("bound-right", "bound-wrong", "refused-right", "refused-wrong"):
    L = cls.get(name, [])
    ds = sorted(r["dist_sp"] for r in L)
    ac = sorted(r["across_sp"] for r in L)
    print("%s p%d %-13s n=%3d  dist %s  | across %s" % (PL, PG, name, len(L), ds, ac))
