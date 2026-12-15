"""2.547: one saved record, both arms, re-adjudicated through EXPORT (no gather). usage: arm.py RECORD OUTPREFIX
Writes OUT.{off,on}.musicxml and OUT.summary.json: per arm the glyph_owner and part_name verdict census, each glyph's owner outcome, the report's
notes_not_written, and the owner / part_name verdicts that DIFFER between the arms (by glyph / staff key)."""
import sys, json, time, collections, os, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review.rerun import rebuild_gather, run_stages, _to_result
from tools.omr.staged import export as EXPORT
RECP, OUT = sys.argv[1:3]
t0 = time.time()
doc = load_record(RECP)
rec = doc["record"]
summ = {}
arms = {}
for arm in ("off", "on"):
    for _f in ("OMR_NOTEHEAD_OUT_OF_ITS_PARTS_RANGE_IS_HELD", "OMR_NAMELESS_STAFF_TAKES_ITS_PARTS_NAME", "OMR_CLEF_OUTSIDE_ITS_INSTRUMENT_IS_HELD"):
        os.environ[_f] = "1" if arm == "on" else "0"
    log, _ = rebuild_gather(rec)
    run_stages(log)
    res = _to_result(log, doc, None)
    xml, report = EXPORT.to_musicxml(res)
    open("%s.%s.musicxml" % (OUT, arm), "w").write(xml)
    own, pn, clf = {}, {}, {}
    for v in res["record"]["verdicts"]:
        if v["quantity"] == "glyph_owner" and v["subject"].startswith("glyph/"):
            own[v["subject"]] = (v.get("outcome"), v.get("value"), v.get("reason"))
        elif v["quantity"] == "part_name" and v["subject"].startswith("staff/"):
            pn[v["subject"]] = (v.get("outcome"), v.get("value"), v.get("reason"))
    for v in res["record"]["verdicts"]:
        if v["quantity"] == "clef" and v["subject"].startswith("staff/"):
            clf[v["subject"]] = (v.get("outcome"), v.get("value"), v.get("reason"), v.get("decider"))   # last row of a subject = its standing one
    arms[arm] = dict(own=own, pn=pn, clef=clf)
    summ[arm] = dict(notes=xml.count("<note"), owner=dict(collections.Counter("%s/%s" % (o[0], o[2]) for o in own.values())),
                     part_name=len(pn), part_name_reasons=dict(collections.Counter(p[2] for p in pn.values())),
                     notes_not_written=report.get("notes_not_written"), held_out=report.get("held_out"), parts=len(report.get("parts") or []))
    print(arm, "done", round(time.time() - t0), "s", summ[arm]["notes"], file=sys.stderr)
    del log, res
a, b = arms["off"], arms["on"]
summ["owner_changed"] = {g: [a["own"].get(g), b["own"].get(g)] for g in set(a["own"]) | set(b["own"]) if a["own"].get(g) != b["own"].get(g)}
summ["part_name_changed"] = {g: [a["pn"].get(g), b["pn"].get(g)] for g in set(a["pn"]) | set(b["pn"]) if a["pn"].get(g) != b["pn"].get(g)}
summ["clef_changed"] = {g: [a["clef"].get(g), b["clef"].get(g)] for g in set(a["clef"]) | set(b["clef"]) if a["clef"].get(g) != b["clef"].get(g)}
json.dump(summ, open(OUT + ".summary.json", "w"), default=str, indent=1)
print("n owner changed", len(summ["owner_changed"]), "n part_name changed", len(summ["part_name_changed"]), file=sys.stderr)
