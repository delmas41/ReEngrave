"""compare arms of page_run.py outputs: cmp.py TAG_PREFIX ARM [ARM...]   e.g. cmp.py f078.p8 one two both"""
import sys, json, collections, pathlib
O = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/lane-2697/runs")
pre, arms = sys.argv[1], sys.argv[2:]
A = json.load(open(O / (pre + ".unset.json")))
def key(i): return (i["page"], i["system"], i["staff"], i["cell"], i["kind"], i["sub"])
ia = collections.defaultdict(list)
for i in A["items"]: ia[key(i)].append(i)
tot = {}
for arm in arms:
    f = O / ("%s.%s.json" % (pre, arm))
    if not f.exists(): print(pre, arm, "MISSING"); continue
    B = json.load(open(f)); ib = collections.defaultdict(list)
    for i in B["items"]: ib[key(i)].append(i)
    reads, changes, invents, moved, uncovered = [], [], [], [], []
    for k in sorted(set(ia) | set(ib)):
        a, b = ia.get(k, []), ib.get(k, [])
        va, vb = [x["verdict"] for x in a], [x["verdict"] for x in b]
        ga, gb = [x.get("got") for x in a], [x.get("got") for x in b]
        if va == vb and ga == gb: continue
        line = "%s p%d s%d st%d c%d %-6s %-18s %s %s -> %s %s" % ((b or a)[0].get("where") or "", k[0], k[1], k[2], k[3], k[4], k[5], va, ga, vb, gb)
        if "right" in va and "right" not in vb: changes.append(line)
        elif "right" not in va and "right" in vb: reads.append(line)
        elif "wrong" in vb and "wrong" not in va:
            # an INVENT is something we now write that he says is not there; a note or tie that was hidden as unread and now shows wrong
            # with nothing written ("not tied") is an older miss UNCOVERED, counted apart
            (uncovered if all(str(g).startswith("not ") or g in ("", None) for g in gb) else invents).append(line)
        else: moved.append(line)
    hv = (B["verdicts"].get("held_chord_tie") or {}); bv = (B["verdicts"].get("page_arc_binding") or {})
    ents = [(e.get("rule") or "2.672", e.get("status")) for e in ((hv.get("detail") or {}).get("ties") or [])]
    runs = (bv.get("detail") or {}).get("runs") or []
    wrote = [r for r in runs if r.get("chord_pair_tie")]
    marks = collections.Counter(tuple(r["chord_partner"].get("fails") or ["PARTNER NAMED"]) for r in runs if r.get("chord_partner"))
    ref = collections.Counter((r.get("chord_pair") or {}).get("refused") for r in runs if r.get("chord_pair"))
    print("== %s arm %s: reads %d | changes right %d | invents %d | uncovered %d | other moved %d   (items %d; peak %s MB, %ss)" % (pre, arm, len(reads), len(changes), len(invents), len(uncovered), len(moved), len(B["items"]), B.get("peak_mb"), B.get("seconds")))
    print("   held entries:", dict(collections.Counter(ents)))
    print("   runs written a tie: %s; rule TWO refused pairs: %s" % (dict(collections.Counter(r["chord_pair_tie"].get("rule") for r in wrote)), dict(ref)))
    if marks: print("   rule ONE asked %d plain ties: %s" % (sum(marks.values()), marks.most_common(12)))
    for lab, L in (("READ", reads), ("CHANGES RIGHT", changes), ("INVENT", invents), ("UNCOVERED", uncovered), ("moved", moved)):
        for l in L: print("   %-13s %s" % (lab, l))
    if "-v" in sys.argv:
        for r in wrote: print("   WROTE", r.get("row"), r["start"], "->", r["stop"], {k: r["chord_pair_tie"].get(k) for k in ("which", "how", "places", "level_steps", "end_ink_spaces", "partner_status", "was")})
        for e in ((hv.get("detail") or {}).get("ties") or []):
            if e.get("rule") and e["rule"].startswith("chord_one"): print("   ONE", e.get("status"), e.get("fails"), e["witness"].get("start"), "->", e["witness"].get("stop"), "adds", e.get("start"), e.get("stop"))
