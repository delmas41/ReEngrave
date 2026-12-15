"""2.538 measure: re-adjudicate (every stage) + re-export a saved record, one arm (flags from the environment).
usage: measure.py REC OUTDIR TAG   -> OUTDIR/TAG.spans.json, TAG.mvtN.musicxml, TAG.mvtN.report.json, TAG.mvtN.syms.json"""
import sys, os, json, pathlib
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import movements as MV
from tools.omr.staged import export as E
from tools.omr.staged import lane_report as LR
rec_path, out, tag = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]
doc = load_record(rec_path)
rec = doc["record"] if "record" in doc else doc
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
del log
spans = MV.spans_from_result(result)
(out / f"{tag}.spans.json").write_text(json.dumps(spans, default=str))
pieces = MV.split_result(result, spans) if spans else [(1, result)]
for n, sub in pieces:
    boxes = LR.glyph_boxes(sub["record"]["observations"])
    with LR.traced_export():
        xml, rep = E.to_musicxml(sub)
    (out / f"{tag}.mvt{n}.musicxml").write_text(xml)
    (out / f"{tag}.mvt{n}.report.json").write_text(json.dumps(rep, default=str))
    sym = LR.parse_symbols(xml, boxes)
    (out / f"{tag}.mvt{n}.syms.json").write_text(json.dumps(sym, default=str))
    print(tag, "movement", n, "xml bytes", len(xml), "report keys", len(rep), flush=True)
