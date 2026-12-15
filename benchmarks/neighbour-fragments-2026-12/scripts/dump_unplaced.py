"""2.500 step 0: replay a saved slice (re-adjudicate), export traced, and dump every cell's unplaced list with the rows that say who owns each glyph.
usage: python3 -m ... dump_unplaced.py SLICE_DIR OUTDIR   (run from repo root, PYTHONPATH=.)"""
import sys, json, pathlib, time, pickle, collections
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.judged import _QUANTITIES as JQ_
D = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
cells = {}      # (page,sys,staff,cell) -> dict
calls = []
o_att = E._attach_unplaced
def att(rec, runs, fates):
    o_att(rec, runs, fates)
    for k, run in runs.items():
        for ci, cell in run.cells.items():
            if cell.unplaced:
                cells[k + "|%s" % ci] = dict(unplaced=[dict(u) for u in cell.unplaced], nev=len(getattr(cell, "events", []) or []))
E._attach_unplaced = att
o_pit = E._place_items_in_time
def pit(items, judged, divisions, unplaced, counters, family=None):
    r = o_pit(items, judged, divisions, unplaced, counters, family=family)
    if unplaced:
        calls.append(dict(subs=[u["sub"] for u in unplaced], placed=r is not None))
    return r
E._place_items_in_time = pit
t0 = time.time()
rec = LR.load_slices(D); rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec); RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
print("stages", round(time.time() - t0), flush=True)
with LR.traced_export():
    xml, report = E.to_musicxml(result)
(out / "export.musicxml").write_text(xml)
# the arm files lane_report.rescore reads (plate.arm.{musicxml,symbols.json,mini-record.json}), so the judged check can run on this arm
if len(sys.argv) > 3:
    plate, arm = sys.argv[3], sys.argv[4]
    obs = result["record"]["observations"]; boxes = LR.glyph_boxes(obs)
    sym = LR.parse_symbols(xml, boxes)
    glyph_obs = [o for o in obs if o.get("quantity") == "glyph_box"]
    vs = result["record"]["verdicts"]
    mini = {"observations": glyph_obs, "abstentions": [], "verdicts": [v for v in vs if v["quantity"] in JQ_]}
    stem = "%s.%s" % (plate, arm)
    (out / (stem + ".musicxml")).write_text(xml)
    (out / (stem + ".symbols.json")).write_text(json.dumps(dict(plate=plate, arm=arm, hosts=sym["hosts"], loose=sym["loose"]), default=str))
    (out / (stem + ".mini-record.json")).write_text(json.dumps(mini, default=str))
json.dump(report, open(out / "report.json", "w"), default=str)
json.dump(dict(cells=cells, calls=calls), open(out / "cells.json", "w"), default=str)
# the rows the owner test needs, for every unplaced glyph's subject and every staff of its page
need = set(); staffs = set()
for ck, c in cells.items():
    for u in c["unplaced"]:
        need.add(u["sub"]); p = u["sub"].split("/"); staffs.add("staff/%s/%s" % (p[1], p[2]))
rj = result["record"]
rows = collections.defaultdict(list); st = {}
for kind in ("observations", "verdicts", "abstentions"):
    for r in rj[kind]:
        s = r.get("subject")
        if s in need:
            rows[s].append(dict(r, _t=kind[0]))
        elif s and s.startswith("staff/") and r.get("quantity") in ("staff_lines", "staff_spacing", "staff_extent", "staff_skew"):
            st.setdefault(s, {})[r["quantity"]] = r["value"]
pickle.dump(dict(rows=dict(rows), staffs=st), open(out / "rows.pkl", "wb"))
print("cells with unplaced", len(cells), "calls", len(calls), "done", round(time.time() - t0), flush=True)
