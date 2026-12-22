"""2.608 r3 STEP 1 (d): dry run of the candidate rule on every matched end, outside the pipeline, with the pipeline's own witness.
order: (1) the tip on its note's ink (witness 'at', one note); (2) the tip has passed a note by no more than B spaces of paper beyond that note's own ink
(the note just passed, `ana2.json` d_past) -> that note; (3) out in the gap, or short of every note -> the first note ink the carried curve meets
(witness 'carry', one note, before any other arc); two notes or shared ink -> open.  usage: dry.py B [axis]   axis = d_past (spaces) | tP_e | tP_c"""
import json, sys
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a28684e9c3c2def71")
from collections import Counter
from tools.omr.staged import arc_open_end as AOE
OUT = "/private/tmp/claude-501/s/939606582134/scratchpad/l2608r3"
B = float(sys.argv[1]); AX = sys.argv[2] if len(sys.argv) > 2 else "d_past"
res = json.load(open(OUT + "/ana2.json"))


def verdict(keys, r):
    if not keys:
        return "open"
    return "right" if set(keys) & set(r["truth_keys"]) else "wrong"


def cand(r):
    w = r.get("wit") or {}
    at = w.get("at") or []
    if any(it[1] or it[2] == "shared" for it in at):
        it, ns = AOE._one(at)
        return ("at", None) if it is None else ("at", it[4])
    v = r.get(AX)
    if v is not None and r["P_minus_N"] is not None and r.get("P_keys") and v <= B:
        return ("passed", r["P_keys"])
    cs = w.get("carry") or []
    if not cs:
        return ("open", None)
    stop = w.get("carry_stop")
    if stop is not None and float(cs[0][0]) >= float(stop):
        return ("open", None)
    it, ns = AOE._one(cs)
    return ("carry", None if it is None else it[4])


def arm_head(x):
    return [x["head"]] if x and x.get("head") else None


tab = Counter()
lines = []
for r in res:
    off, on = r.get("off") or {}, r.get("on") or {}
    was_open = bool(off.get("unbound")) and not off.get("edge")
    how, keys = cand(r)
    me = verdict(keys, r)
    r2 = verdict(arm_head(on), r)
    o = verdict(arm_head(off), r)
    pop = "open-in-OFF" if was_open else "bound-in-OFF"
    tab[(r["plate"], r["kind"], pop, "r2:" + r2, "new:" + me)] += 1
    if was_open and (me != r2 or me == "wrong"):
        lines.append("%-7s p%-2s %-4s %-10s st%-2d %-7s %-5s | OFF open (%s) | r2 %-5s (%s) | new %-5s by %-6s | d_past %s tPc %s" % (
            r["plate"], r["page"], r["kind"], r["staff"], r["staff_i"], r["bars"], r["side"], off.get("unbound"), r2, on.get("open_end") or "-", me, how,
            "%.2f" % r["d_past"] if r.get("d_past") is not None else "-", "%.2f" % r["tP_c"] if r.get("tP_c") is not None else "-"))
    if not was_open and o == "right" and me == "wrong":
        tab[("ASKED OF A BOUND END", r["plate"], r["kind"], "right->wrong")] += 1
for k, v in sorted(tab.items()):
    print(k, v)
print()
print("\n".join(sorted(lines)))
