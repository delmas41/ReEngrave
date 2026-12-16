"""ROADMAP 2.563 r2 part B: re-export ONE small saved page slice with the per-subject refusal log (`review.rerun.export_with_subjects`,
the exporter's own buckets, control: they sum to its totals) and say, per named glyph, whether it reached a bar's events
(`placed`), whether a refusal bucket took it, and whether the file holds it. usage: r2_export_trace.py SLICE OUT.json glyph..."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review.rerun import export_with_subjects
from tools.omr.staged import lane_report as L
src, out, glyphs = sys.argv[1], sys.argv[2], sys.argv[3:]
result = load_record(src)
if 'record' not in result:
    result = {'record': result, 'summary': {}}
with L.traced_export():
    xml, report, refusals, placed = export_with_subjects(result)
res = {}
for g in glyphs:
    res[g] = dict(refused=[r for s, r in refusals if s == g], placed=[c for s, c in placed if s == g], written=('rg="%s"' % g) in xml)
print(json.dumps(res, indent=1))
json.dump(res, open(out, 'w'))
