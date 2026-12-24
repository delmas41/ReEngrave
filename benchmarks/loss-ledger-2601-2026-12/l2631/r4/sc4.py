"""L2631 r4 scorer: the gate on the right heads, against round 3's final. usage: sc4.py fs|bra TAG"""
import json, sys, collections
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG = sys.argv[1], sys.argv[2]
rows = json.load(open(f"{L}/r4/run.{PL}.{TAG}.json"))
def v(f, r):
    if not f.get("ok"): return "cannot"
    return "agree" if f["q"] == r["q_his"] else "disagree"
R = [r for r in rows if r["lab"] == "right"]
print(PL, TAG, len(R), "r4:", dict(collections.Counter(v(r["f"], r) for r in R)), " r3:", dict(collections.Counter(v(r["f3"], r) for r in R)))
print(" moved r3->r4:", sorted(collections.Counter((v(r["f3"], r), v(r["f"], r)) for r in R if v(r["f3"], r) != v(r["f"], r)).items()))
def why(f):
    w = f.get("why", "")
    if w.startswith("witnesses_disagree:"): return w
    return w.split(":")[0] if not w.startswith("count_") else w
print(" cannot why:", collections.Counter(why(r["f"]) for r in R if v(r["f"], r) == "cannot").most_common())
print(" disagree:")
for r in R:
    if v(r["f"], r) == "disagree":
        f = r["f"]; print("   p%d %-22s %-6s his %s q%s vs his q%s n=%s how=%s" % (r["page"], r["where"], r["kind"], r["his"], f["q"], r["q_his"], f.get("n_heads"), f.get("how")))
for lab in ("one_off", "further"):
    S = [r for r in rows if r["lab"] == lab]
    if not S: continue
    hisq = sum(1 for r in S if r["f"].get("ok") and r["f"]["q"] == r["q_his"])
    ours = sum(1 for r in S if r["f"].get("ok") and r.get("q_ours") is not None and r["f"]["q"] == r["q_ours"])
    spk = sum(1 for r in S if r["f"].get("ok"))
    print(" LOST", lab, len(S), "speaks", spk, "at his", hisq, "at ours", ours, "elsewhere", spk - hisq - ours, "silent", len(S) - spk)
