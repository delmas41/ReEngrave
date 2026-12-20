"""likeness.py: for each head in classify.txt (and every bound head on the scored pages), what else's ink lies in its window."""
import sys, json, collections
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
S = "/private/tmp/claude-501/s/939606582134/scratchpad/"
r = load_record(S + "r11/wide-litolff/work/litolff.on.gathered.record.json"); r = r.get("record", r)
obs = r["observations"]
heads = {o["subject"]: o["detail"]["bbox_page_px"] for o in obs if o["quantity"] == "glyph_box" and o["value"][0].startswith("notehead")}
lines = {o["subject"]: o["value"] for o in obs if o["quantity"] == "staff_lines"}
arcbox = collections.defaultdict(list); trace = collections.defaultdict(list)
for o in obs:
    if o["quantity"] == "arc_box": arcbox[o["subject"].split("/")[1]].append(o["detail"]["bbox_page_px"])
    if o["quantity"] == "page_arc" and o["detail"].get("points"): trace[o["subject"].split("/")[1]].append(o["detail"]["points"])
def area(b): return max(0, b[2] - b[0]) * max(0, b[3] - b[1])
def inter(a, b): return area([max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])])
def feats(s):
    p = s.split("/"); b = heads[s]; L = lines.get("staff/%s/%s/%s" % tuple(p[1:4])); sp = (L[4] - L[0]) / 4 if L else 16
    f = []
    if b[3] - b[1] > 1.5 * sp: f.append("tall_box")
    for o, ob in heads.items():
        if o == s or o.split("/")[:4] != p[:4]: continue
        i = inter(b, ob)
        if not i: continue
        iou = i / (area(b) + area(ob) - i)
        if iou > 0.6: f.append("twin_box")
        elif i > 0.15 * area(b): f.append("other_head_in_window")
    e = 0.3 * sp; win = [b[0] - e, b[1] - e, b[2] + e, b[3] + e]
    if any(inter(win, a) for a in arcbox[p[1]]): f.append("arc_box_in_window")
    if any(win[0] <= x <= win[2] and win[1] <= y <= win[3] for pts in trace[p[1]] for x, y in pts): f.append("arc_trace_in_window")
    return sorted(set(f))
tab = collections.Counter(); rows = []
for l in open(S + "r12/classify.txt"):
    t = l.split()
    if len(t) < 3 or not any(x.startswith("glyph/") for x in t): continue
    s = [x for x in t if x.startswith("glyph/")][0]; f = feats(s)
    rows.append((t[0], t[1], s, f))
    for x in f or ["nothing_else"]: tab[(t[1], t[0], x)] += 1
for k, v in sorted(tab.items()): print(v, *k)
print()
import collections as C; U=C.Counter()
for x in rows:
    if x[1]=="reading": U[(x[0], "second box on the head" if ("twin_box" in x[3] or "other_head_in_window" in x[3]) else "no second box", "arc ink in window" if ("arc_trace_in_window" in x[3]) else "no arc ink")]+=1
print(U)
for x in []:
    if x[0] == "right->wrong": print(*x)
