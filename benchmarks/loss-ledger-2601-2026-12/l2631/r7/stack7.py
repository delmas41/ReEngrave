"""L2631 r7 SECOND JOB: which head of a stack the box means, by ink. The finder counts every head on the stem from its solid cores
and says which of them (from the staff outward) the box's head is ('how' = <mode>_<k>_of_<n>). Our written heads on that stem
(same bar, onset and side, a far place) are ordered from the staff outward the same way. Count the stems where the finder's own
order and our file's order name a different head for the box, and how the comparison moves if the finder's order is used.
usage: stack7.py fs|bra ROWS.json"""
import json, sys, re, collections
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, fn = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], PL]
sys.path.insert(0, f"{L}/r5"); sys.path.insert(0, f"{L}/r7")
import sc5, hisclef as HC, pair7 as P
rows = json.load(open(fn))
R = [r for r in rows if r.get("rg") and r["f"].get("ok") and re.match(r".*_(\d+)_of_(\d+)", r["f"].get("how") or "")]
hosts = [h for h in json.load(open(P.CFG[PL][0]))["hosts"] if h["kind"] == "note" and h.get("rg")]
by = collections.defaultdict(list)
for h in hosts:
    k = h["rg"].split("/"); by[(int(k[1]), int(k[2]), int(k[3]), int(k[4]), h["onset"])].append(h)
c = collections.Counter(); ex = []
for r in R:
    k, n = map(int, re.match(r".*_(\d+)_of_(\d+)", r["f"]["how"]).groups())
    if n < 2: c["one head on the stem"] += 1; continue
    h0 = next((h for hs in by.values() for h in hs if h["rg"] == r["rg"]), None)
    key = tuple(int(x) for x in r["rg"].split("/")[1:5]) + (h0["onset"],)
    sgn = 1 if r["side"] == "above" else -1
    # heads of ours on this stem: same onset, within a head's width in x of the box
    mates = [h for h in by[key] if abs(h["box"][0] - h0["box"][0]) < 1.0 * (r["m"].get("W") or 40)]
    mates.sort(key=lambda h: sgn * (P.dia_host(h["pitch"]) or 0))
    oi = mates.index(h0)
    # the finder's k counts heads from the staff outward among the heads beyond the staff only; ours counts every head on the stem
    if len(mates) == 1: c["ours writes one head, the finder counts %d" % n] += 1; ex.append((r, k, n, oi, len(mates))); continue
    if len(mates) != n: c["counts differ (finder %d, ours %d)" % (n, len(mates))] += 1; ex.append((r, k, n, oi, len(mates))); continue
    if oi == k: c["same head"] += 1
    else: c["a different head"] += 1; ex.append((r, k, n, oi, len(mates)))
print(PL, "stems the finder reads as two or more heads:", sum(v for kk, v in c.items() if kk != "one head on the stem"), dict(c))
for r, k, n, oi, nm in ex:
    print("   p%d %-20s %-4s lab %-8s finder: head %d of %d (q %s)  ours: head %d of %d written  his %s" % (r["page"], r["where"], r.get("got"), r["lab"], k, n, r["f"]["q"], oi, nm, r["his"]))
