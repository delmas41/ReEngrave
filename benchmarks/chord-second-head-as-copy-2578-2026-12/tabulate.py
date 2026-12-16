"""ROADMAP 2.578 -- classify each box that is refused as a duplicate / dropped as a mark-group member / kept and not written, against Sean's bar truth.
    python3 tabulate.py trace.json"""
import collections, json, sys
R = json.load(open(sys.argv[1]))
B = {b["subj"]: b for b in R["boxes"]}
T = R["truth"]
# a box is ONE head: it belongs to the truth note of its own staff and bar-neighbourhood, within a head's x of its centre, whose line/space is nearest the
# line/space the reader measured for the box (`pos`), no more than one step off; a second look at 1.5 steps is recorded as `near`
cells = collections.defaultdict(list)
for i, n in enumerate(T): cells[(n["plate"], n["page"], tuple(n["st"]))].append(i)
ASSIGN = {}
for b in R["boxes"]:
    if b["pos"] is None: ASSIGN[b["subj"]] = (None, None); continue
    u = b["u"]; cx = (b["box"][0] + b["box"][2]) / 2; bw = b["box"][2] - b["box"][0]
    best = None
    for i in cells.get((b["plate"], b["page"], tuple(b["key"][:2])), []):
        n = T[i]
        if abs(n["cell"] - b["key"][2]) > 1: continue
        if abs(n["x"] - cx) > 0.5 * bw + 0.8 * u: continue
        d = abs(n["pos"] - b["pos"])
        if best is None or (d, abs(n["x"] - cx)) < best[:2]: best = (d, abs(n["x"] - cx), i)
    ASSIGN[b["subj"]] = (best[2], best[0]) if best else (None, None)
def cls(b):
    i, d = ASSIGN[b["subj"]]
    if i is None: return "no_note", [], []
    n = T[i]
    if d > 1.0: return "no_note_near_step" if d <= 1.5 else "no_note", [], [n]
    if n["verdict"] == "unread": return "REAL_lost", [n], []
    if n["verdict"] == "right": return "copy_of_written", [n], []
    return "other(file has it wrong)", [n], []
GROUPS = [("notehead_is_a_duplicate_box", lambda b: b["fate"] == "refused" and b["why"] == "notehead_is_a_duplicate_box"),
          ("stacked_head_duplicate", lambda b: b["fate"] == "refused" and b["why"] == "stacked_head_duplicate"),
          ("mark_group_duplicate", lambda b: b["fate"] == "mark_group_dup"),
          ("kept_not_written(no reason)", lambda b: b["fate"] == "kept_not_written")]
out = {}
for gname, f in GROUPS:
    rows = [b for b in R["boxes"] if f(b)]
    c = collections.Counter(); names = collections.defaultdict(list)
    for b in rows:
        k, ns, ex = cls(b)
        hol = any(n["hollow"] for n in ns)
        key = (b["plate"], k)
        c[key] += 1
        if k == "REAL_lost" or (k == "other"): names[key].append("%s p%d %s %s box=%s %s sc=%.2f pos=%s" % (b["subj"], b["page"], "|".join("%s %s%s" % (n["where"], n["pitch"], "(hollow)" if n["hollow"] else "") for n in ns), b["cls"], b["box"], b["why"], b["conf"], b["pos"]))
    print("==", gname, len(rows))
    for k, n in sorted(c.items()): print("   ", k, n)
    for k, v in names.items():
        for s in v: print("      ", k[1], s)
    out[gname] = {"%s/%s" % k: n for k, n in c.items()}
json.dump(out, open(sys.argv[1] + ".tab.json", "w"), indent=1)
