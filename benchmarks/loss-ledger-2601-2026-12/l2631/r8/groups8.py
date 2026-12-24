"""ROADMAP 2.631 r8: the 41 + 1 lost far heads grouped by their first fork, each with one right twin (same page, same side, same kind,
same place in his truth, chord or single alike; same staff where one exists), and the specs for the two largest groups' sheets.
usage: groups8.py ROUTES.json OUTDIR"""
import json, sys, collections
R = json.load(open(sys.argv[1])); OUT = sys.argv[2]
NOT_LOSS = {("fs", 3, "Bassoon bar 90")}       # the print shows C4 (a ledger through the head), as our file writes


def group(x):
    rt = x["rt"]
    if rt == "geometry_only" and x["gpos"] in (-1, 9) and x["hpos"] in (-2, 10):
        return "A1 box says first space, head is on ledger 1: never counted"
    if rt.startswith("abstain") and x["hpos"] in (-1, 9) and x["gpos"] in (-2, 10):
        return "A2 box says ledger 1, head is in the first space: count refuses, box written"
    if rt.startswith("abstain"):
        return "B count refused (other reasons): box's middle written blue"
    if rt == "ledger:on:ink:rung_through_the_middle":
        return "C a 'line' found inside the head, the edge ledger counted as one between"
    if rt.startswith("ledger:") and ":ink:" not in rt:
        return "D counted from the box: the head's ink was not one head"
    if rt.startswith("ledger:"):
        return "E counted on the ink at the head's edge"
    return "Z other"


for x in R:
    x["grp"] = None if (x["pl"], x["page"], x["where"]) in NOT_LOSS else group(x)
lost = [x for x in R if x["lost"] and x["grp"]]
right = [x for x in R if not x["lost"]]


def twin(x):
    best = None
    for y in right:
        if y["pl"] != x["pl"] or y["page"] != x["page"] or y["side"] != x["side"] or y["kind"] != x["kind"]:
            continue
        s = 4 * (y["hpos"] == x["hpos"]) + 2 * (y["staff"] == x["staff"] and y["sys"] == x["sys"]) + 2 * (((y["nh"] or 1) >= 2) == ((x["nh"] or 1) >= 2)) \
            - abs(y["hpos"] - x["hpos"]) - 0.001 * abs(y["box"][0] - x["box"][0])
        if best is None or s > best[0]:
            best = (s, y)
    return best[1] if best else None


rows = []
for g in sorted({x["grp"] for x in lost}):
    L = [x for x in lost if x["grp"] == g]
    print("==", g, "lost", collections.Counter(x["pl"] for x in L))
    for x in L:
        t = twin(x)
        x["twin"] = None if t is None else dict(where=t["where"], rg=t["rg"], rt=t["rt"], hpos=t["hpos"])
        print("   %-3s p%d %-22s %-5s %-5s nh %s his %-4s box %3s led %4s w %-5s blue %-5s %-44s fin %s | twin %s (%s) %s" % (
            x["pl"], x["page"], x["where"], x["kind"][:5], x["side"], x["nh"], x["his"], x["gpos"], x["lpos"], x["wpitch"], x["blue"], x["rt"],
            x["fin"] if x["fin"] is not None else "silent", None if t is None else t["where"], None if t is None else t["his"], None if t is None else t["rt"]))
        rows.append((g, x, t))
# right heads down the same route, by group definition
print("== right heads down the same route (Litolff | Brahms)")
for g in sorted({x["grp"] for x in lost}):
    c = collections.Counter(y["pl"] for y in right if group(y) == g)
    print("   %-80s %4d | %4d" % (g, c["fs"], c["bra"]))
json.dump([[g, x, t] for g, x, t in rows], open(f"{OUT}/groups.json", "w"), default=str)
# sheets: the two largest groups, up to six each, lost left / twin right
size = collections.Counter(g[:1] for g, _, _ in rows)
for gl in [k for k, _ in size.most_common(2)]:
    spec = []
    for n, (g, x, t) in enumerate([r for r in rows if r[0][:1] == gl][:6], 1):
        if t is not None:
            spec.append([n, x["pl"], x, t["pl"], t])
    json.dump(spec, open(f"{OUT}/sheet_{gl}.json", "w"), default=str)
    print("sheet", gl, len(spec))
