"""L2631 r2: the tables for the report. usage: tab.py fs|bra TAG"""
import json, sys, collections
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG = sys.argv[1], sys.argv[2]
new = json.load(open(f"{L}/r2/run.{PL}.{TAG}.json"))
old = json.load(open(f"{L}/run.{PL}.v9.json"))
key = lambda r: (r["page"], r["sys"], r["staff"], r["cell"], r.get("his"), str(r.get("box")))
O = {key(r): r for r in old}
def v(r):
    f = r["f"]
    if not f.get("ok"): return "cannot"
    if r.get("q_his") is None: return "speaks"
    return "agree" if f["q"] == r["q_his"] else "disagree"
R = [r for r in new if r["lab"] == "right"]
print("RIGHT", len(R), collections.Counter(v(r) for r in R))
for k in ("kind", "side", "chord"):
    cc = collections.defaultdict(collections.Counter)
    for r in R: cc[r.get(k)][v(r)] += 1
    print(" by", k, {a: dict(b) for a, b in cc.items()})
cc = collections.defaultdict(collections.Counter)
for r in R: cc[min(r["q_his"] // 2, 3)][v(r)] += 1
print(" by ledger lines", {a: dict(b) for a, b in sorted(cc.items())})
print(" cannot why", collections.Counter(r["f"].get("why") for r in R if v(r) == "cannot").most_common())
# round 1's distance-based cannot-tells, re-read by counting
for w in ("ladder_not_a_space_apart", "one_edge_only:far_edge_too_far_a_line_not_seen"):
    sel = [r for r in R if key(r) in O and O[key(r)]["f"].get("why") == w]
    print(" r1", w, len(sel), collections.Counter(v(r) for r in sel))
print(" r1->r2", collections.Counter((v(O[key(r)]) if key(r) in O else "?", v(r)) for r in R))
# the LOST heads (written one place off / further): does the finder speak?
for lab in ("one_off", "further"):
    S = [r for r in new if r["lab"] == lab]
    c = collections.Counter(v(r) for r in S)
    ours = sum(1 for r in S if r["f"].get("ok") and r.get("q_ours") is not None and r["f"]["q"] == r["q_ours"])
    print("LOST", lab, len(S), dict(c), "speaks at ours:", ours, "cannot why", collections.Counter(r["f"].get("why") for r in S if not r["f"].get("ok")).most_common(4))
