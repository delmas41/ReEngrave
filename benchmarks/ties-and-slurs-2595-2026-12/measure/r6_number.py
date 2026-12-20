"""2.595 r6 item 2: the two sides of "within a stem's length" (`ink_ends_in_one_column`), on his judged pages.

    python3 r6_number.py PLATE PAGE FILE.musicxml PROBE.json RASTER.npy OUT.json

For every page-arc run end on PAGE (the run's EXTENDED ink end, ink) and every head of its staff whose INK column holds the end -- the head's
ink left-to-right edges (raster pixels in the head box grown a quarter space, staff-line rows removed; the box only says where to look), the
end standing between them or within one head-width of them -- and on the notes' side of the arc:
  * `along_sp`: the gap ALONG the stem (vertical) from the end to the nearest head-ink pixel, in the run's staff spaces;
  * truth from his SLUR marks only (`slur-start@t` / `slur-stop@t`): `right` when his slur has that end at that note's bar and beat, `wrong`
    when the bar is his and it has not.
Two sides: RIGHT = his note, in column; WRONG = for an end his slur places, the nearest in-column head that is NOT his note.
Page measures beside them, per staff: the median length of the staff's stem boxes the binder's caller holds (`P.stems`; a stem box is one
stroke wide, so its length is the stem's ink length to within the box's padding) and the staff height (4 spaces)."""
import json, sys, os, collections, statistics
import numpy as np
sys.path.insert(0, os.getcwd())
PL, PAGE_S, XML, PROBE, RASTER, OUT_JSON = sys.argv[1:7]
sys.argv = [sys.argv[0], PL, PAGE_S, XML, PROBE, "1.0"]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stems.py")).read().split("# stems per staff")[0])
PG = int(PAGE_S)
A = np.load(RASTER, mmap_mode="r")
# his SLUR ends only
slur = collections.defaultdict(set)
for (pl, pg), bars in T.items():
    if pg != PG:
        continue
    for b in bars:
        p = b["place"]
        if "marks" not in (b.get("kinds_complete") or []):
            continue
        for tok, t in BT.parse_marks(b.get("marks") or ""):
            for nm in BT.canon([tok]):
                if nm in ("slur-start", "slur-stop") and t is not None:
                    slur[(pg, p["system"], p["staff"], p["cell"], round(t, 3))].add(nm.split("-")[1])

def his(key, want):
    n = note_of.get(key)
    if n is None or n[0] not in answered:
        return None
    return "right" if want in slur.get(n[0] + (n[1],), ()) else "wrong"

def head_ink(h, sp):
    g = 0.25 * sp
    x0, x1 = max(int(h["cx"] - h["w"] / 2 - g), 2), int(h["cx"] + h["w"] / 2 + g) + 1
    y0, y1 = max(int(h["cy"] - h["h"] / 2 - g), 0), int(h["cy"] + h["h"] / 2 + g) + 1
    sub = np.asarray(A[y0:y1, x0:x1]).copy()
    for r in range(sub.shape[0]):
        y = y0 + r
        if sub[r].all() and A[y, max(x0 - 2, 0)] and A[y, min(x1 + 1, A.shape[1] - 1)]:
            sub[r] = False
    ys, xs = np.nonzero(sub)
    return None if len(xs) == 0 else (xs + x0, ys + y0)

stem_len = collections.defaultdict(list)
seen = set()
for s in P["stems"]:
    if not s["heads"]:
        continue
    st = tuple(s["heads"][0]["key"].split("/")[1:4])
    for b in s["stems"]:
        k = (st, tuple(round(v) for v in b))
        if k in seen:
            continue
        seen.add(k)
        stem_len[st].append((b[3] - b[1]) / float(s["sp"]))
row_of = {}
for k, rw in P["rows"].items():
    if rw.get("ordinal") is not None:
        row_of.setdefault((int(str(rw.get("subject", "page/-1")).split("/")[1]), rw["ordinal"]), rw)
last = {}
for c in P["calls"]:
    last[c["ord"]] = c
out = []
for o, c in last.items():
    keys = [h["key"] for h in c["heads"] if not h["tip"]]
    if not keys or int(keys[0].split("/")[1]) != PG or c.get("side") not in ("above", "below"):
        continue
    rw = row_of.get((PG, o))
    if not rw or not rw.get("ends"):
        continue
    sp = float(c["sp"])
    st = tuple(keys[0].split("/")[1:4])
    for s_, i_ in (("left", 0), ("right", 1)):
        want = "start" if s_ == "left" else "stop"
        ex, ey = rw["ends"][i_][:2]
        cands = []
        for h in c["heads"]:
            if h["tip"]:
                continue
            ink = head_ink(h, sp)
            if ink is None:
                continue
            xs, ys = ink
            w = xs.max() - xs.min() + 1
            if not (xs.min() - w <= ex <= xs.max() + w):
                continue
            if (c["side"] == "below" and ys.min() > ey) or (c["side"] == "above" and ys.max() < ey):
                continue            # the head is on the arc's far side
            along = float(np.min(np.abs(ys - ey))) / sp
            cands.append((along, h["key"], his(h["key"], want)))
        if not any(t == "right" for _, _, t in cands) and not any(his(k, want) == "right" for k in keys):
            continue                # not an end his slur places
        r_ = [a for a, k, t in cands if t == "right"]
        w_ = sorted(a for a, k, t in cands if t == "wrong")
        out.append(dict(ord=o, end=s_, right_along=min(r_) if r_ else None, wrong_along=w_[0] if w_ else None,
                        stem_median_sp=round(statistics.median(stem_len[st]), 2) if stem_len.get(st) else None))
json.dump(out, open(OUT_JSON, "w"), indent=0)
R = sorted(round(r["right_along"], 2) for r in out if r["right_along"] is not None)
W = sorted(round(r["wrong_along"], 2) for r in out if r["wrong_along"] is not None)
print(PL, PG, "right (his note in column):", len(R), R)
print(PL, PG, "wrong (nearest other note in column):", len(W), W)
