"""L2631: score a finder run. usage: score.py fs|bra TAG [lab]"""
import json, sys, collections
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG = sys.argv[1], sys.argv[2]; LAB = sys.argv[3] if len(sys.argv) > 3 else "right"
rows = json.load(open(f"{L}/r2/run.{PL}.{TAG}.json"))
def verdict(r):
    f = r["f"]
    if not f.get("ok"): return "cannot:" + f.get("why", "?")
    return "agree" if f["q"] == r["q_his"] else "disagree"
sel = [r for r in rows if r["lab"] == LAB]
c = collections.Counter(verdict(r).split(":")[0] for r in sel)
print(PL, TAG, LAB, len(sel), dict(c))
print(" cannot:", collections.Counter(verdict(r) for r in sel if verdict(r).startswith("cannot")).most_common())
for key in ("kind", "side", "chord", "cls"):
    cc = collections.defaultdict(collections.Counter)
    for r in sel: cc[r.get(key)][verdict(r).split(":")[0]] += 1
    print(" by", key, {k: dict(v) for k, v in cc.items()})
cc = collections.defaultdict(collections.Counter)
for r in sel: cc[min(r["q_his"] // 2, 3)][verdict(r).split(":")[0]] += 1
print(" by ledger lines (q//2)", {k: dict(v) for k, v in sorted(cc.items())})
dis = [r for r in sel if verdict(r) == "disagree"]
print(" disagree (finder q - his q):", collections.Counter(r["f"]["q"] - r["q_his"] for r in dis))
print(" disagree by how:", collections.Counter(r["f"]["how"] for r in dis))
