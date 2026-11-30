# scratch (outside the tree): ONE-PAGE replay of saved GATHER rows through ADJUDICATE..EXPORT on a named tree.
#   python3 replay.py TREE_ROOT PLATE PAGE OUTDIR
# Same as lane_report.run_arm(mode="adjudicate") + counted_marks.tapped_export taps + logs of _bar_holds_out / _partial_bar_plan.
import sys, os, json, pathlib, re, time, shutil
tree, plate, page, outdir = sys.argv[1], sys.argv[2], int(sys.argv[3]), pathlib.Path(sys.argv[4])
sys.path.insert(0, tree)
S = pathlib.Path("/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-reengrave-manager-20261124-12f953/35f75218-68a4-4d67-aae9-7c7cdda49059/scratchpad/trace")
ctx = {"brahms": 0, "litolff": 1}[plate]
# the slice dir for this page: doc rows + context page + the page
sd = S / "slice1" / ("%s_%d" % (plate, page)) / plate
if not (sd / "stamp.ok").exists():
    sd.mkdir(parents=True, exist_ok=True)
    for kind in ("observations", "abstentions", "verdicts"):
        with open(sd / (kind + ".jsonl"), "w") as out:
            for key in ("doc", ctx, page):
                p = S / "pages" / plate / str(key) / (kind + ".jsonl")
                if p.exists():
                    with open(p) as fh:
                        shutil.copyfileobj(fh, out)
    (sd / "stamp.ok").write_text("ok")
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.staged.record import Q
from tools.omr.staged.judged import boxes_overlap
from tools.omr.staged.review import rerun as RR
rec = LR.load_slices(sd)
stored = LR._live(rec["verdicts"], ("duration", "rest_is_not_a_rest"))
boxes = LR.glyph_boxes(rec["observations"])
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
del log
vs = result["record"]["verdicts"]
live = {k: v for k, v in LR._live(vs, ("duration", "rest_is_not_a_rest")).items() if LR.page_of(k[0]) == page}
st = {k: v for k, v in stored.items() if LR.page_of(k[0]) == page}
same = sum(1 for k, v in st.items() if k in live and LR._brief(live[k]) == _b) if False else sum(1 for k, v in st.items() if k in live and LR._brief(live[k]) == LR._brief(v))
control = dict(stored=len(st), same=same)

calls = []
o_hold, o_plan, o_place = E._bar_holds_out, E._partial_bar_plan, E._place_notes
def ids(events):
    out = []
    for ev in events:
        if ev.get("kind") == "rest":
            out.append(("rest", ev.get("glyph") or (ev.get("rest") or {}).get("glyph"), ev.get("x_position"), ev.get("duration_beats")))
        else:
            out.append(("note", [h.get("glyph") for h in (ev.get("noteheads") or [])], ev.get("x_position"), ev.get("duration_beats")))
    return out
def hold(events, streams, divisions, meter):
    r = o_hold(events, streams, divisions, meter)
    if r is not None:
        calls.append({"fn": "_bar_holds_out", "events": ids(events), "two_voice": streams is not None,
                      "detail": json.loads(json.dumps(r, default=str))})
    return r
def plan(events, streams, divisions, meter, unplaced):
    r = o_plan(events, streams, divisions, meter, unplaced)
    calls.append({"fn": "_partial_bar_plan", "events": ids(events), "unplaced": [dict(u) for u in unplaced],
                  "ok": r.get("ok"), "why": r.get("why"), "written": ids(r.get("written", [])), "unwritten": ids(r.get("unwritten", [])),
                  "gap_units": r.get("gap_units"), "want_units": r.get("want_units")})
    return r
fates_box = {}
def place(*a, **k):
    out = o_place(*a, **k); fates_box["fates"] = k.get("fates"); return out
E._bar_holds_out, E._partial_bar_plan, E._place_notes = hold, plan, place
t0 = time.time()
with LR.traced_export():
    xml, report = E.to_musicxml(result)
E._bar_holds_out, E._partial_bar_plan, E._place_notes = o_hold, o_plan, o_place
fates = fates_box["fates"]
written, rests = [], []
for m in re.finditer(r'<note rg="([^"]*)"[^>]*>(.*?)</note>', xml, re.S):
    (rests if "<rest" in m.group(2) else written).append(m.group(1))
wset = set(written)
tiles = json.load(open(S / "tiles.json"))
out = {"plate": plate, "page": page, "tree": tree, "control": control, "seconds": round(time.time() - t0, 1), "tiles": [],
       "report_keys": {k: report.get(k) for k in ("notes_not_written_total",)}, "calls": calls}
wboxes = [boxes[k]["box"] for k in wset if k in boxes and boxes[k]["page"] == page]
for t in tiles:
    if t["plate"] != plate or t["page"] != page:
        continue
    g = t["glyph"]
    b = boxes.get(g)
    twin = bool(b) and any(boxes_overlap(b["box"], w)[0] for w in wboxes if w is not b["box"])
    insp = None
    if t["group"] == "no_pitch":
        Rr = E.Record(result)
        parts_ = g.split("/")
        staff_sub = "staff/%s/%s/%s" % (parts_[1], parts_[2], parts_[3])
        def brief(v):
            return None if v is None else dict({k: v.get(k) for k in ("outcome", "value", "reason", "decider") if k in v}, detail=str(v.get("detail"))[:300])
        insp = {"staff_sub": staff_sub,
                "pos_rows": [{"value": o.get("value"), "reader": o.get("reader"), "detail": str(o.get("detail"))[:200]} for o in Rr.obs(Q.NOTEHEAD_STAFF_POSITION, g)],
                "far": brief(Rr.verdict(Q.NOTEHEAD_POSITION, g)), "pitch": brief(Rr.verdict(Q.PITCH, g)),
                "clef": brief(Rr.verdict(Q.CLEF, staff_sub)), "owner": brief(Rr.verdict(Q.GLYPH_OWNER, g)),
                "abstentions": [(a.get("quantity"), a.get("reason"), str(a.get("detail"))[:160]) for a in Rr.abstentions if a.get("subject") == g]}
    out["tiles"].append({"sheet": t["sheet"], "tile": t["tile"], "glyph": g, "fate": fates.get(g), "rg_written": g in wset,
                         "twin_written": twin and g not in wset, "in_rests": g in set(rests), "inspect": insp})
outdir.mkdir(parents=True, exist_ok=True)
(outdir / ("%s_%d.json" % (plate, page))).write_text(json.dumps(out, default=str))
(outdir / ("%s_%d.musicxml" % (plate, page))).write_text(xml)
print(plate, page, "control", control, "tiles", len(out["tiles"]), "written_here", sum(1 for t in out["tiles"] if t["rg_written"] or t["twin_written"]), "s", out["seconds"])
