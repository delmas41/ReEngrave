"""ROADMAP 2.554 (copy of 2.488's export_2488.py that accepts a bare record) -- traced export of one arm's gathered record (`lane_report.traced_export`), its symbols (hosts with
pitch / blue), red bars and notes not written, plus every line-start clef / key / meter verdict. TEST TOOLING.

    python3 export_2488.py RECORD.json STEM
"""
import json, sys
sys.path.insert(0, ".")
from tools.omr.staged import export as E, lane_report as LR
from tools.omr.staged.record_io import load_record

rec, stem = sys.argv[1], sys.argv[2]
result = load_record(rec)
if "record" not in result:   # a re-adjudicated record from `Log.to_json` is the record itself
    result = {"record": result}
obs = result["record"]["observations"]
boxes = LR.glyph_boxes(obs)
with LR.traced_export():
    xml, report = E.to_musicxml(result)
sym = LR.parse_symbols(xml, boxes)
open(stem + ".musicxml", "w").write(xml)
red = report.get("bars_written_red") or {}
vs = result["record"]["verdicts"]
heads = {}
for v in vs:
    q = v["quantity"]
    if q in ("clef", "key", "meter", "key_signature", "time_signature", "instrument", "staff_identity"):
        heads.setdefault(q, {})[v["subject"]] = [v["outcome"], v.get("value"), v.get("reason")]
out = dict(hosts=sym["hosts"], loose=sym["loose"], red_bars=LR._count(red.get("bars") if isinstance(red, dict) else red),
           red_bar_list=red.get("bars") if isinstance(red, dict) else red,
           notes_not_written=report.get("notes_not_written_total"), blue_marks=xml.count('color="%s"' % E.GUESS_COLOR),
           part_names=sym.get("part_names"), heads=heads, report_keys=sorted(report))
json.dump(out, open(stem + ".symbols.json", "w"), default=str)
print(stem, "hosts", len(sym["hosts"]), "red", out["red_bars"], "nnw", out["notes_not_written"], "blue", out["blue_marks"],
      {q: len(v) for q, v in heads.items()})
