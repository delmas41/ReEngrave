"""ROADMAP 2.470 side measure (a): page runs whose binding still reads the arc's SIDE against staff ownership
(an end refused `head_on_the_arcs_far_side` / `nearer_note_on_another_staff`, or the run re-homed by
`page_arc_bind.far_side_ends` -> `owner_far_side`), and whether a truth arc lies under each on that run's staff.

    python3 side.py FACTS.json TRACE_ALL.json [TRACE_ALL.json ...]      (traces made with trace.py --all)
"""
import collections
import json
import sys

GUARDS = ("head_on_the_arcs_far_side", "nearer_note_on_another_staff")


def main():
    fa = json.load(open(sys.argv[1]))
    tr = [o for f in sys.argv[2:] for o in json.load(open(f))]
    pages = {o["trace"].get("page") for o in tr if isinstance(o["trace"], dict)}
    flagged = {}
    for v in fa["ver"]:
        if v["quantity"] != "page_arc_binding" or int(v["subject"].split("/")[1]) not in pages:
            continue
        for x in v["detail"]["runs"]:
            why = [g for g in GUARDS for e in ("left", "right") if (x.get(e) or {}).get("unbound") == g]
            if x.get("owner_far_side"):
                why.append("owner_far_side(%s)" % x["status"])
            if why:
                flagged[x["row"]] = dict(why=why, status=x["status"], home=x.get("home"))
    under = collections.defaultdict(list)
    for o in tr:
        t = o["trace"]
        if not isinstance(t, dict):
            continue
        for r in t.get("rows") or []:
            if r["row"] in flagged and (r["cover"] >= 0.5 or r["touches_end"]):
                same = r["staff"] == [t["system"], t["staff"]]
                under[r["row"]].append((o["group"], same))
    c = collections.Counter()
    for rid, f in flagged.items():
        u = under.get(rid, [])
        own = [g for g, s in u if s]
        tag = ("truth arc ON this staff: " + ",".join(sorted(set(own)))) if own else (
            "truth arc only on ANOTHER staff" if u else "no truth arc under it (or outside the judged bars)")
        for w in set(f["why"]):
            c[(w, tag)] += 1
    for k, n in sorted(c.items()):
        print("%3d  %-34s %s" % (n, k[0], k[1]))


if __name__ == "__main__":
    main()
