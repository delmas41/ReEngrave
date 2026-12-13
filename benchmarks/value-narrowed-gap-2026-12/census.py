"""ROADMAP 2.459 -- every note the export leaves with its value undecided (fate `duration_narrowed` / `chord_value_undecided`), on the
frozen sample, with the verdict chain on its glyph. Read-only: replays the night-record slices through ADJUDICATE..EXPORT exactly as
`lane_report.run_arm --from adjudicate` does (flags from the environment), then dumps per plate:
  OUT/<plate>.notes.json   one row per value-undecided note: fate, bar status (partial / red / plain), every verdict on its glyph
  OUT/<plate>.record.pkl   the replayed record (for follow-up look-ups without a second replay)
usage: python3 benchmarks/value-narrowed-gap-2026-12/census.py PLATE OUTDIR [TAG]"""
import json, os, pathlib, pickle, sys, collections
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.staged.review import rerun as RR

plate, outdir = sys.argv[1], pathlib.Path(sys.argv[2])
tag = sys.argv[3] if len(sys.argv) > 3 else "20261210-night"
outdir.mkdir(parents=True, exist_ok=True)
sample = json.load(open(LR.SAMPLE_PATH))["plates"][plate]
count_pages = set(sample["pages"])
rec = LR.load_slices(LR.sample_slice_dir(plate, tag))
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
del log
FATES = {}
_orig_pn = E._place_notes


def _pn(rec, runs, *a, **kw):
    if kw.get("fates") is not None:
        FATES["_ref"] = kw["fates"]
    return _orig_pn(rec, runs, *a, **kw)


E._place_notes = _pn
try:
    with LR.traced_export():
        xml, report = E.to_musicxml(result)
finally:
    E._place_notes = _orig_pn
fates = FATES.get("_ref", {})
r = result["record"]
with open(outdir / ("%s.record.pkl" % plate), "wb") as fh:
    pickle.dump(r, fh, protocol=pickle.HIGHEST_PROTOCOL)
(outdir / ("%s.musicxml" % plate)).write_text(xml)


def page_of(sub):
    p = (sub or "").split("/")
    try:
        return int(p[1])
    except (IndexError, ValueError):
        return None


def cell_of(sub):
    p = (sub or "").split("/")
    try:
        return "/".join(p[1:5]) if p[0] == "glyph" else None
    except IndexError:
        return None


VALUE = ("duration_narrowed", "chord_value_undecided", "duration_abstained")
want = {s: f for s, f in fates.items() if page_of(s) in count_pages and any(str(f).startswith(v) for v in VALUE)}
vers = collections.defaultdict(list)
for v in r["verdicts"]:
    if v.get("subject") in want:
        vers[v["subject"]].append({k: v.get(k) for k in ("quantity", "outcome", "value", "reason", "decider", "detail", "candidates")})
obs = collections.defaultdict(list)
for o in r["observations"]:
    if o.get("subject") in want:
        obs[o["subject"]].append({k: o.get(k) for k in ("quantity", "value", "detail")})
status = {}
for b in (report.get("partial_bars") or {}).get("bars") or []:
    status["%d/%d/%d/%d" % (b["page"], b["system"], b["staff"], b["cell"])] = (b.get("status"), b.get("why"))
for b in (report.get("bars_written_red") or {}).get("bars_list") or []:
    status.setdefault("%d/%d/%d/%d" % (b["page"], b["system"], b["staff"], b["cell"]), ("red_written", None))
rows = []
for s, f in sorted(want.items()):
    rows.append(dict(subject=s, fate=f, bar=status.get(cell_of(s), ("plain", None)), verdicts=vers.get(s, []), obs=obs.get(s, [])))
(outdir / ("%s.notes.json" % plate)).write_text(json.dumps(rows, default=str))
print(plate, "value-undecided notes on the sample pages:", len(rows),
      collections.Counter((x["fate"], x["bar"][0]) for x in rows).most_common())
