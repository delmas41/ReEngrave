"""2.547 round 2: ONE arm of one saved record with only the named flags set. usage: arm1.py RECORD OUT FLAG[,FLAG...]  (short names: range,name,clef)
Writes OUT.musicxml and OUT.json (notes, rests, owner census, clef verdicts)."""
import sys, json, os, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review.rerun import rebuild_gather, run_stages, _to_result
from tools.omr.staged import export as EXPORT
RECP, OUT, ON = sys.argv[1], sys.argv[2], set(sys.argv[3].split(","))
F = dict(range="OMR_NOTEHEAD_OUT_OF_ITS_PARTS_RANGE_IS_HELD", name="OMR_NAMELESS_STAFF_TAKES_ITS_PARTS_NAME", clef="OMR_CLEF_OUTSIDE_ITS_INSTRUMENT_IS_HELD")
for k, f in F.items():
    os.environ[f] = "1" if k in ON else "0"
doc = load_record(RECP)
log, _ = rebuild_gather(doc["record"]); run_stages(log)
res = _to_result(log, doc, None)
xml, report = EXPORT.to_musicxml(res)
open(OUT + ".musicxml", "w").write(xml)
own = collections.Counter(); clf = {}
for v in res["record"]["verdicts"]:
    if v["quantity"] == "glyph_owner" and v["subject"].startswith("glyph/"):
        own["%s/%s" % (v.get("outcome"), v.get("reason"))] += 1
    elif v["quantity"] == "clef" and v["subject"].startswith("staff/"):
        clf[v["subject"]] = (v.get("outcome"), v.get("value"), v.get("reason"), v.get("decider"))
json.dump(dict(flags=sorted(ON), notes=xml.count("<note"), rests=xml.count("<rest"), owner=own, clef=clf), open(OUT + ".json", "w"))
print(sorted(ON), xml.count("<note"), xml.count("<rest"))
