"""2.568: re-adjudicate + re-export one saved GATHERED record (no gather), one arm; the flag is the env. usage: arm.py RECORD OUTPREFIX
Writes OUT.musicxml (traced: each note carries rg=glyph key), OUT.fates.json (glyph -> exporter fate), OUT.dur.json (final duration verdict
per glyph: outcome, reason, value, candidates), OUT.report.json."""
import sys, json, time, os
ROOT = '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-abf34729547cde430'
sys.path.insert(0, ROOT); os.chdir(ROOT)
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review.rerun import rebuild_gather, run_stages, _to_result
from tools.omr.staged import export as E
from tools.omr.staged import lane_report as LR
RECP, OUT = sys.argv[1:3]
t0 = time.time()
doc = load_record(RECP); rec = doc["record"]
log, _ = rebuild_gather(rec)
run_stages(log)
res = _to_result(log, doc, None)
box = {}
orig = E._place_notes
def tapped(*a, **k):
    o = orig(*a, **k); box["fates"] = k.get("fates"); return o
E._place_notes = tapped
try:
    with LR.traced_export():
        xml, report = E.to_musicxml(res)
finally:
    E._place_notes = orig
open(OUT + '.musicxml', 'w').write(xml)
json.dump(box.get("fates") or {}, open(OUT + '.fates.json', 'w'), default=str)
dur, sup = {}, set()
vs = [v for v in res["record"]["verdicts"] if v.get("quantity") == "duration" and str(v.get("subject", "")).startswith("glyph/")]
for v in vs:
    if v.get("supersedes"): sup.add(v["supersedes"])
for v in vs:
    if v["id"] in sup: continue
    ob = (v.get("detail") or {}).get("one_beam_count") or {}
    dur[v["subject"]] = {"outcome": v.get("outcome"), "reason": v.get("reason"), "decider": v.get("decider"), "value": v.get("value"),
                         "candidates": [c.get("value") for c in (v.get("candidates") or [])],
                         "stem_from_join": bool(ob.get("stem_from_join")),
                         "cannot_tell": [s.get("page_beam_cannot_tell") for s in (ob.get("stems") or []) if s.get("page_beam_cannot_tell")]}
json.dump(dur, open(OUT + '.dur.json', 'w'), default=str)
json.dump({k: report.get(k) for k in ("notes_not_written", "balance", "bars_written_red", "partial_bars")}, open(OUT + '.report.json', 'w'), default=str)
print("done", OUT, round(time.time() - t0), "s; <note", xml.count("<note"), flush=True)
