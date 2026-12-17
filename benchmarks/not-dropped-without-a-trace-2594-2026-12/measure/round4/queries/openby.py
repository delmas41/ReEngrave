"""open bindings by reason (written / per unbound reason / system edge), stem arm vs join arm, per page; and every joined run."""
import json, sys, collections
OUT = sys.argv[1]
for pl, pages in (("litolff", ("page/2", "page/3")), ("brahms", ("page/1",))):
    res = {}
    for arm in ("stem", "join"):
        R = json.load(open("%s/%s.%s.readj.record.json" % (OUT, pl, arm))); R = R.get("record", R)
        last = {}
        for v in R["verdicts"]:
            if v["quantity"] == "page_arc_binding" and v["subject"] in pages:
                last[v["subject"]] = v
        c = collections.Counter(); joined = []
        for pg, v in last.items():
            for r in v["detail"]["runs"]:
                if r.get("status") == "not_witnessed" and not r.get("witnesses"): continue
                c[(pg, "written")] += r.get("status") == "written"
                if r.get("status") == "abstained":
                    c[(pg, "abstained: " + str(r.get("why")))] += 1
                    for s in ("left", "right"):
                        u = (r.get(s) or {}).get("unbound")
                        if u == "continues_in_another_curve": c[(pg, "end continues in another curve")] += 1
                if r.get("joined"): joined.append((pg, r.get("ordinal"), [j["ordinal"] for j in r["joined"]], [j["crossing"]["kind"] for j in r["joined"]], [j["turn_deg"] for j in r["joined"]], r.get("status"), r.get("kind"), r.get("why"), r.get("start"), r.get("stop")))
        res[arm] = (c, joined)
    keys = sorted(set(res["stem"][0]) | set(res["join"][0]))
    for k in keys:
        a, b = res["stem"][0].get(k, 0), res["join"][0].get(k, 0)
        if a or b: print(pl, k[0], "%-44s stem %3d  join %3d%s" % (k[1], a, b, "  *" if a != b else ""))
    for j in res["join"][1]: print(pl, "JOINED", j)
