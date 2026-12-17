import json, sys, collections
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594/r4"
for pl in ("litolff", "brahms"):
    F = json.load(open("%s/fate_%s.json" % (S, pl)))
    marks = {k: [tuple(x) for x in v] for k, v in F["marks"].items()}
    slurlog = collections.defaultdict(list); tielog = collections.defaultdict(list); down = collections.defaultdict(list)
    for l in F["log"]:
        if l[0] in ("slur", "slurseen"): slurlog[l[1]].append((l[0], l[2]))
        elif l[0] == "tie": tielog[tuple(l[1])].append(l[2])
        elif l[0] == "down": down[tuple(l[1])].append(l[2])
    tot = collections.Counter(); rows = []
    last = {}
    for r in F["runs"]: last[(r["page"], r.get("row"))] = r
    for r in last.values():
        if r.get("status") != "written": continue
        k, s, e = r.get("kind"), r.get("start"), r.get("stop")
        ms, me = marks.get(s, []), marks.get(e, [])
        if k == "slur":
            ok = ("slur", "start") in ms and ("slur", "stop") in me or (("slur", "stop") in ms and ("slur", "start") in me)
            why = [x for x in slurlog.get("page_arc/%s" % r["row"], []) if x[0] == "slur"]
            seen = [x[1] for x in slurlog.get("page_arc/%s" % r["row"], []) if x[0] == "slurseen"]
        else:
            ok = ("tied", "start") in ms and ("tied", "stop") in me
            why = tielog.get((s, e), [])
            seen = []
        dn = down.get((s, e), []) + down.get((e, s), [])
        if ok: fate = "in file"
        elif why and why[-1] not in (("slur", '"slur_spans_from_page_binding"'),): fate = str(why[-1][1] if isinstance(why[-1], (list, tuple)) else why[-1])
        elif dn: fate = "down:" + dn[-1]
        elif k == "slur" and seen and all(x != "in_written" for x in seen) and not any(x == "none" for x in seen[:0]): fate = "slur: no part holds both notes (%s)" % ",".join(sorted(set(seen)))
        elif s not in marks or e not in marks: fate = "%s: a note not in the file (%s%s)" % (k, "start " if s not in marks else "", "stop" if e not in marks else "")
        else: fate = "%s: both notes in file, arc absent (other: start %s stop %s)" % (k, ms, me)
        tot[(k, fate)] += 1
        rows.append((pl, r["page"], r["row"], k, s, e, fate))
    print("==", pl, sum(v for v in tot.values()))
    for (k, f), n in sorted(tot.items(), key=lambda x: -x[1]): print("   %-5s %3d  %s" % (k, n, f))
    json.dump(rows, open("%s/rows_%s.json" % (S, pl), "w"))
