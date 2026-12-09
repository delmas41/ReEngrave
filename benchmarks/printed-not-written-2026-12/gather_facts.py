"""ROADMAP 2.405 -- replay the 20261208-night GATHER rows of a few pages through ADJUDICATE..EXPORT (flags as in the
environment, i.e. OFF unless set) and write the 2.311 funnel `facts` (every glyph box, its class, the exporter's own fate,
its live verdicts). usage: gather_facts.py PLATE PAGES(comma, first = context page) OUT.facts.json [TAG]"""
import json
import sys
import time

sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR
from tools.omr.staged.review import rerun as RR

plate, pages, out = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], sys.argv[3]
tag = sys.argv[4] if len(sys.argv) > 4 else "20261208-night"
t0 = time.time()
d = LR.ensure_slices(plate, sorted(pages), tag)
rec = LR.load_slices(d)
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
tmp = out + ".record.json"
json.dump(result, open(tmp, "w"), default=str)
print("replayed %.0fs" % (time.time() - t0), flush=True)
sys.path.insert(0, "benchmarks/note-loss-funnel-2026-11")
import extract  # noqa: E402

extract.main(tmp, out)
print("done %.0fs" % (time.time() - t0))
