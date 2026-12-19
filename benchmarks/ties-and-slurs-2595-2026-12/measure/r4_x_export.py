import sys, os, json
sys.path.insert(0, os.getcwd())
from tools.omr.staged.record_io import load_record
from tools.omr.staged import export as E
res = load_record(sys.argv[1])
if "record" not in res: res = {"record": res, "summary": {}}
orig_e = E._edge_to_next_first_note
def wrap(c, ma, r, index, *a, **k):
    out = orig_e(c, ma, r, index, *a, **k)
    print("EDGE", c["curve"], c["head"], "->", [None if x is None else (x[2].get("glyph"), x[3].get("glyph")) for x in out])
    return out
E._edge_to_next_first_note = wrap
orig_j = E._across_system_spans
def wj(rec, part, measures, breaks, voice_of, edges, *a, **k):
    idx = {str(d.get("glyph")) for m in measures for d in (m["detections"] or ()) if d.get("category") == "notehead"}
    mine = [c for c in edges if c["head"] in idx]
    if mine: print("PART edges", [(c["curve"], c["side"], c["head"], c["x_end"]) for c in mine])
    return orig_j(rec, part, measures, breaks, voice_of, edges, *a, **k)
E._across_system_spans = wj
xml, report = E.to_musicxml(res)
w = report.get("written") or {}
print({k: v for k, v in w.items() if "edge_to" in k or "across" in k})
