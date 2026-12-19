"""2.602 r2: re-run ADJUDICATE onward on a saved ON record's GATHER rows (no OCR, no detector) and export it traced, with the round-2 switches
ON. argv: IN.record.json OUT.musicxml"""
import sys, os
for e in ("OMR_KEEP_REFUSED_WORD_READINGS", "OMR_WORD_NEAR_MISS_CATALOG", "OMR_NO_WORD_OUTSIDE_SCORE_LANGUAGES", "OMR_NO_LONE_A",
          "OMR_BASSO_ON_THE_LOWEST_STAFF"):
    os.environ[e] = "1"
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import export as E
from tools.omr.staged.lane_report import traced_export
rec = load_record(sys.argv[1])
rec = rec.get("record", rec)
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
with traced_export():
    xml, rep = E.to_musicxml(result)
open(sys.argv[2], "w").write(xml)
n = 0
for v in result["record"]["verdicts"]:
    if v.get("quantity") == "direction":
        for g in ((v.get("detail") or {}).get("guessed_words") or []):
            if g.get("rule") == "near_miss_of_a_catalog_word":
                n += 1
                print(v["subject"], repr(g["text"]), repr(g.get("reading")))
print("catalog near-miss words written:", n)
