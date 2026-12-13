"""ROADMAP 2.464 -- one ADJUDICATE replay of the frozen sample's night record, flag-free, through lane_report.run_arm (the same
path the change report uses). Writes the plate's exported file and the red-bar reasons table, counted on the sample pages.
usage (from a repo root, either tree): python3 benchmarks/red-bar-reasons-2026-12/run.py PLATE WORKDIR [TAG]
Run it in this branch and in an origin/main checkout: the two `<plate>.off.musicxml` files must be identical (the counter writes
no byte); only this branch's `symbols.json` carries `red_bar_reasons`."""
import json, pathlib, sys
from tools.omr.staged import lane_report as LR

plate, work = sys.argv[1], pathlib.Path(sys.argv[2])
tag = sys.argv[3] if len(sys.argv) > 3 else "20261210-night"
pages = json.load(open(LR.SAMPLE_PATH))["plates"][plate]["pages"]
out = LR.run_arm(plate, "off", [], "adjudicate", tag, work, pages)
(work / (plate + ".reasons.json")).write_text(json.dumps(out.get("red_bar_reasons"), default=str))
r = out.get("red_bar_reasons")
print(plate, "red_bars(file, old line)", out["red_bars"], "| reasons:", None if r is None else {k: (r[k]["bars"], r[k]["by_reason"]) for k in r})
