"""2.596 r1: on his three truth pages, every head whose length was NARROWED at some stage and that the file nevertheless WRITES today --
which rule settled it (the standing verdict's decider) and whether the written value is his (bar_truth item at the head's place:
same cell, same pitch letter+octave, a written note at that pitch whose value item is right/wrong).

    python3 already_written.py WORK > OUT.txt"""
import collections, json, pathlib, sys

W = pathlib.Path(sys.argv[1])
PAGES = {"litolff": (2, 3), "brahms": (1,)}
tot = collections.Counter()
for plate, pages in PAGES.items():
    J = json.loads((W / ("%s.fates.json" % plate)).read_text())
    X = json.loads((W / ("%s.fates.extract.json" % plate)).read_text())
    fates = J["fates"]
    sup = {v["supersedes"] for v in X["verdicts"] if v.get("supersedes")}
    hist = collections.defaultdict(list)
    for v in X["verdicts"]:
        if v["quantity"] in ("duration", "pitch"):
            hist[(v["quantity"], v["subject"])].append(v)
    def standing(k):
        vs = hist.get(k) or []
        live = [v for v in vs if v["id"] not in sup]
        return (live or vs or [None])[-1]
    for page in pages:
        items = json.loads((W / ("score_%s_%d.json" % (plate, page))).read_text())["items"]
        byplace = collections.defaultdict(list)
        for it in items:
            if it["kind"] == "value":
                byplace[(it["page"], it["system"], it["staff"], it["cell"])].append(it)
        for (q, sub), vs in sorted(hist.items()):
            if q != "duration" or int(sub.split("/")[1]) != page:
                continue
            if not any(v.get("outcome") in ("narrowed", "abstained") for v in vs):
                continue
            if fates.get(sub) not in ("written", "written_relocated"):
                continue
            st = standing(("duration", sub))
            pv = standing(("pitch", sub))
            p = sub.split("/")
            key = (page, int(p[2]), int(p[3]), int(p[4]))
            pn = str((pv or {}).get("value") or "")
            cand = [it for it in byplace.get(key, []) if it["got"] and it["truth"] and it["sub"].split()[-1][:1] == pn[:1]
                    and it["sub"].split()[-1][-1:] == pn[-1:]]
            verdict = ",".join(sorted({"%s/%s" % (it["verdict"], it.get("flag")) for it in cand})) or "no truth item at its pitch"
            row = (plate, page, sub, pn, st.get("outcome"), st.get("decider"), st.get("reason"),
                   (st.get("value") or {}).get("beats") if isinstance(st.get("value"), dict) else None, verdict)
            print("%s p%d %s %s standing=%s by %s (%s) beats=%s | truth: %s" % row)
            tot[(st.get("decider"), verdict)] += 1
print()
for k, n in tot.most_common():
    print(n, k)
