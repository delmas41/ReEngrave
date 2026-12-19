"""ledger346.py -- the heads no reading of whose ink fits (bound) on the six Litolff truth pages: does his truth score main's written step right?
Main's bar_truth (scratchpad/mainT) scores the wide read's flag-OFF file (this tree OFF = main's places); each bound head is matched to the
scored pitch item in its own cell whose written pitch (letter+octave) is the head's OFF pitch."""
import sys, json, re, collections
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/mainT")
from tools.omr.staged import bar_truth as BT
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a9032957f80b2958c")
S = "/private/tmp/claude-501/s/939606582134/scratchpad/"
W = S + "r11/wide-litolff/work/"
res = BT.score_file(open(W + "litolff.off.musicxml").read(), "litolff", pages=[2, 4, 6, 8, 9, 10])
items = [i for i in res["items"] if i["kind"] == "pitch"]
by_cell = collections.defaultdict(list)
for i in items: by_cell[(i["page"], i["system"], i["staff"], i["cell"])].append(i)
nat = lambda p: re.sub(r"(bb|b|#|x)(?=-?\d)", "", p or "")
from tools.omr.staged.record_io import load_record
def rec(p):
    r = load_record(p); return r.get("record", r)
on, off = rec(W + "litolff.on.gathered.record.json"), rec(W + "litolff.off.gathered.record.json")
offp = {v["subject"]: v["value"] for v in off["verdicts"] if v.get("quantity") == "pitch"}
c = collections.Counter()
for o in on["observations"]:
    if o["quantity"] != "notehead_staff_position_ink" or not (o.get("detail") or {}).get("head_place_bound"): continue
    p = o["subject"].split("/"); pg = int(p[1])
    if pg not in (2, 4, 6, 8, 9, 10): continue
    c["bound heads"] += 1
    cands = by_cell.get((pg, int(p[2]), int(p[3]), int(p[4])))
    if cands is None: c["not in an answered bar"] += 1; continue
    mp = offp.get(o["subject"])
    m = [i for i in cands if mp and nat(i["got"]) == nat(mp)]
    if not m: c["no match: " + ("no OFF pitch" if not mp else "OFF pitch not among the cell's scored notes")] += 1; continue
    c["scored " + ("right" if m[0]["verdict"] == "right" else "wrong" if m[0]["verdict"] == "wrong" else m[0]["verdict"])] += 1
print(dict(c)); print(collections.Counter(i["verdict"] for i in items))
