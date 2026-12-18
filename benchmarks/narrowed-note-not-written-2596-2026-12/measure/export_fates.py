"""2.596 r1 (a measure, no pipeline change): export a re-adjudicated record again, traced, and keep what EXPORT did with every box --
`_place_notes`'s fate per glyph (written / duration_narrowed / chord_value_undecided / ...) and the three red-bar lists with each bar's
first-loss reason -- so a note his truth names can be followed to what the file did with it.

    python3 export_fates.py READJ_RECORD.json OUT.json

The fates are taken by wrapping `red_bar_reasons.refused_fates` (export calls it once with the whole fate map); nothing written changes:
the musicxml is byte-compared against the arm's own file when ARM_XML is given."""
import json, os, pathlib, sys

os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.omr.staged import export as E
from tools.omr.staged import lane_report as L
from tools.omr.staged import red_bar_reasons as RBR
from tools.omr.staged.record_io import load_record

src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
arm_xml = os.environ.get("ARM_XML")
res = load_record(str(src))
if "record" not in res:
    res = {"record": res, "summary": {}}
seen = {}
_orig = RBR.refused_fates


def _keep(fates):
    seen.update(fates)
    return _orig(fates)


E._RBR.refused_fates = _keep
with L.traced_export():
    xml, report = E.to_musicxml(res)
same = None
if arm_xml:
    same = pathlib.Path(arm_xml).read_text() == xml
# a compact extract of the record for the analysis (so the 0.5-1 GB record is loaded once): every verdict of the quantities a value
# decision reads, history kept (the narrowing's own row and any later collapse), the bulky provenance lists dropped
QS = {"duration", "pitch", "event", "meter", "glyph_owner", "head_stem", "notehead_is_not_a_notehead", "aug_dot", "voices"}
DROP = {"considered", "used", "correlated", "missing", "declined", "excluded", "basis"}
vs = [{k: x for k, x in v.items() if k not in DROP} for v in res["record"]["verdicts"] if v.get("quantity") in QS]
obs = [o for o in res["record"]["observations"] if o.get("quantity") == "glyph_box"]
pathlib.Path(str(out).replace(".json", ".extract.json")).write_text(json.dumps({"verdicts": vs, "glyph_boxes": obs}, default=str))
keep = {k: report.get(k) for k in ("partial_bars", "bars_written_red", "unread_empty_bars", "red_bar_reasons", "notes_not_written_total")}
out.write_text(json.dumps({"fates": {k: (v if v is not None else "written") for k, v in seen.items()}, "report": keep,
                           "xml_same_as_arm": same}, default=str))
print("fates %d, xml same as arm: %s" % (len(seen), same))
