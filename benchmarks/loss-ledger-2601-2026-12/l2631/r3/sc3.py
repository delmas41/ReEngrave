"""L2631 r3 scorer. usage: sc3.py fs|bra TAG [PREV_TAG]"""
import json, sys, collections
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG = sys.argv[1], sys.argv[2]
rows = json.load(open(f"{L}/r3/run.{PL}.{TAG}.json"))
def v(r):
    f = r["f"]
    if not f.get("ok"): return "cannot"
    return "agree" if f["q"] == r["q_his"] else "disagree"
R = [r for r in rows if r["lab"] == "right"]
print(PL, TAG, len(R), dict(collections.Counter(v(r) for r in R)))
print(" cannot why:", collections.Counter(r["f"].get("why", "").split(":")[0] + (":" + r["f"]["why"].split(":")[1] if r["f"].get("why", "").startswith("witnesses_disagree:") else "") for r in R if v(r) == "cannot").most_common())
# head count against his
cc = collections.Counter()
for r in R:
    f = r["f"]; hm = r.get("his_mass")
    if "n_heads" not in f or not hm: cc[(r["kind"], "no_count")] += 1; continue
    lo, hi = hm[1], hm[0]
    cc[(r["kind"], "agree" if lo <= f["n_heads"] <= hi else "disagree")] += 1
print(" head count vs his (agree = within his thirds-chain in the read rows):", dict(sorted(cc.items())))
dd = collections.Counter((r["kind"], r["f"].get("n_heads"), r["his_mass"][0] if r.get("his_mass") else None) for r in R if "n_heads" in r["f"])
print(" (kind, ours, his):", sorted(dd.items(), key=lambda t: -t[1])[:14])
print(" agree by anchor:", collections.Counter(r["f"].get("anchor") for r in R if v(r) == "agree"))
print(" disagree by anchor:", collections.Counter(r["f"].get("anchor", r["f"].get("how")) for r in R if v(r) == "disagree"))
print(" placed by thirds (head not the anchor's):", sum(1 for r in R if v(r) != "cannot" and r["f"].get("n_heads", 1) > 1),
      collections.Counter(v(r) for r in R if v(r) != "cannot" and r["f"].get("n_heads", 1) > 1))
if len(sys.argv) > 3:
    old = json.load(open(f"{L}/r3/run.{PL}.{sys.argv[3]}.json")) if not sys.argv[3].startswith("r2:") else json.load(open(f"{L}/r2/run.{PL}.{sys.argv[3][3:]}.json"))
    key = lambda r: (r["page"], r["sys"], r["staff"], r["cell"], r.get("his"), str(r.get("box")))
    O = {key(r): r for r in old}
    print(" moved:", collections.Counter((v(O[key(r)]), v(r)) for r in R if key(r) in O and v(O[key(r)]) != v(r)))
for lab in ("one_off", "further", "unwritten"):
    S = [r for r in rows if r["lab"] == lab]
    if not S: continue
    hisq = sum(1 for r in S if r["f"].get("ok") and r["f"]["q"] == r["q_his"])
    ours = sum(1 for r in S if r["f"].get("ok") and r.get("q_ours") is not None and r["f"]["q"] == r["q_ours"])
    spk = sum(1 for r in S if r["f"].get("ok"))
    print(" LOST", lab, len(S), "speaks", spk, "at his", hisq, "at ours", ours, "elsewhere", spk - hisq - ours, "silent", len(S) - spk)
