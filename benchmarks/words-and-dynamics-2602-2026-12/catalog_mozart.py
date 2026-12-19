"""2.602 r1: the catalog near-miss (catalog_probe.py, same catalog and 'close') on Mozart 40 Baerenreiter pp 0, 6, 7 -- no truth there: every
refused candidate that comes within reach is listed for a look at its crop. argv[1] = run_moz.pkl."""
import sys, pickle
src = open(__file__.replace("catalog_mozart.py", "catalog_probe.py")).read().split("# ---- truth per cell")[0]
sys.argv = [sys.argv[0], "/dev/null", sys.argv[1]]
exec(src.replace('W = pickle.load(open("/private/tmp/claude-501/s/939606582134/scratchpad/probe-W/run1.pkl", "rb"))', 'W = {}'))
R = pickle.load(open(sys.argv[2], "rb"))
n = dict(acc=0, ref=0, reach=0)
for (pl, pg), r in R.items():
    for c in r["rows"]:
        if c["accepted"]:
            n["acc"] += 1; print("ACCEPTED", pg, c["staff"], c["meas"], c["bbox"], repr(c["accepted"])); continue
        n["ref"] += 1
        hits = set()
        for s in c["seen"] or []:
            ph = read_phrase(s)
            if ph: hits |= ph
        if hits:
            n["reach"] += 1; print("REACHED ", pg, c["staff"], c["meas"], c["bbox"], sorted(hits), (c["seen"] or [])[:3])
print(n)
