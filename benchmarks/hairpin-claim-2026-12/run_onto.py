"""ROADMAP 2.377 step 0 -- candidates only (every one is then LOOKED at on a crop): arc runs whose box overlaps a READ hairpin's box, with the
overlap in spaces. Reads the json `draw_page.py` wrote.

    python3 benchmarks/hairpin-claim-2026-12/run_onto.py LOOKDIR/brahms_p15.json [SPACE_PX]
"""
import json
import sys

d = json.load(open(sys.argv[1]))
sp = float(sys.argv[2]) if len(sys.argv) > 2 else 27.0
for w in d["wedges"]:
    for rid, r in d["runs"]:
        ox = min(w[2], r[2]) - max(w[0], r[0])
        oy = min(w[3], r[3]) - max(w[1], r[1])
        if ox > 0 and oy > 0:
            print("hairpin", [round(t) for t in w], "run", rid, [round(t) for t in r], "x-overlap %.1f sp" % (ox / sp))
