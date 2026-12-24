"""L2631: the finder's raw edge measures on RIGHT heads, split by his place -- both sides of each boundary. usage: feat.py fs|bra TAG"""
import json, sys, collections, re
import numpy as np
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG = sys.argv[1], sys.argv[2]
rows = [r for r in json.load(open(f"{L}/run.{PL}.{TAG}.json")) if r["lab"] == "right"]
def pct(v): return np.round(np.percentile(v, [2, 10, 25, 50, 75, 90, 98]), 2) if len(v) else []
# inner: gap (white between the last line and the head) when not touching; truth: head ON the next line (q even = 2(j+1)) or beyond
g = collections.defaultdict(list); t = collections.Counter()
for r in rows:
    f = r["f"]; hi = f.get("how_in") or ""
    m = re.match(r"(touches|clear_of)_line_(\d+)", hi)
    if not m:
        if f.get("gap_sp") is not None: g["toowide:" + ("on" if r["q_his"] % 2 == 0 else "space")].append(f["gap_sp"])
        continue
    j = int(m.group(2))
    if m.group(1) == "touches": t[("touches", "his_space_beyond_j" if r["q_his"] == 2 * j + 1 else ("his_on_j+1" if r["q_his"] == 2 * j + 2 else "other"))] += 1
    else: g["clear:" + ("his_on_j+1" if r["q_his"] == 2 * j + 2 else ("his_space_beyond_j+1" if r["q_his"] == 2 * j + 3 else "other"))].append(f["gap_sp"])
print(PL, "INNER touches:", dict(t))
for k, v in sorted(g.items()): print("  gap", k, len(v), pct(v))
o = collections.defaultdict(list)
for r in rows:
    f = r["f"]; ho = f.get("how_out") or ""
    if f.get("over_sp") is None: continue
    m = re.search(r"line_(\d+)", ho)
    lines = f.get("lines") or []
    # which line was last: recompute from how_out where it read, else from lines count
    jl = int(m.group(1)) if m else len(lines) - 1
    lab = "his_on_jl" if r["q_his"] == 2 * jl else ("his_space_beyond_jl" if r["q_his"] == 2 * jl + 1 else ("his_on_jl+1" if r["q_his"] == 2 * jl + 2 else "other"))
    o[(lab, "staff" if jl == 0 else "ledger", r["kind"])].append(f["over_sp"])
for k, v in sorted(o.items()): print("  over", k, len(v), pct(v))
