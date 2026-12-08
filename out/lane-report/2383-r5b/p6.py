import json, sys
W = "out/lane-report/2383-r5b/read/work/"
subs = sys.argv[1:]
for arm in ("off", "on"):
    d = json.load(open(W + "litolff.%s.mini-record.json" % arm))
    print("=====", arm)
    for sec in ("observations", "verdicts", "abstentions"):
        for r in d[sec]:
            s = r["subject"]
            if any(s == x for x in subs):
                r = dict(r)
                r.pop("considered", None); r.pop("correlated", None)
                print(sec[:3], json.dumps(r)[:900])
