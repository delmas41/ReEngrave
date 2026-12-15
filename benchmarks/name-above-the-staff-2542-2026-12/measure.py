"""2.542 measure: re-adjudicate (every stage) + re-export the saved Tchaikovsky record, one arm.
usage: measure.py REC OUTDIR TAG [INJECTED_NAMES.json]   (names = the lane's readings, INJECTED into the saved gather rows as
Q.MARGIN_LABEL observations: an INJECTION, not a gather; arm OFF passes no file)."""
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
if len(sys.argv) > 4:
    names = json.load(open(sys.argv[4]))
    n0 = 9000000
    for k, d in enumerate(names):
        rec["observations"].append({"id": f"obs:{n0 + k}", "subject": d["subject"], "quantity": "margin_label", "value": d["name"],
            "reader": d["reader"], "frame": "system_margin", "score": None,
            "detail": {"reader_confidence": d["confidence"], "reader_alias": d["alias"], "placement": "above_staff_left", "injected": True,
                       "rung": d["reader"], "bbox_page_px": d["box"]}, "basis": []})
    print("injected", len(names))
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
if os.environ.get("MEASURE_DUMP_STAFF"):          # r3: the verdicts of one system's staves, for the before/after of a single injected row
    pre = os.environ["MEASURE_DUMP_STAFF"]
    rows = [v for v in log.to_json()["verdicts"] if str(v.get("subject", "")).startswith(pre)]
    (out / f"{tag}.verdicts.json").write_text(json.dumps(rows, default=str))
result = {"record": log.to_json(), "summary": log.summary()}
del log
spans = MV.spans_from_result(result)
pieces = MV.split_result(result, spans) if spans else [(1, result)]
for n, sub in pieces:
    boxes = LR.glyph_boxes(sub["record"]["observations"])
    with LR.traced_export():
        xml, rep = E.to_musicxml(sub)
    (out / f"{tag}.mvt{n}.musicxml").write_text(xml)
    (out / f"{tag}.mvt{n}.report.json").write_text(json.dumps(rep, default=str))
    sym = LR.parse_symbols(xml, boxes)
    (out / f"{tag}.mvt{n}.syms.json").write_text(json.dumps(sym, default=str))
    print(tag, "movement", n, "xml bytes", len(xml), flush=True)
