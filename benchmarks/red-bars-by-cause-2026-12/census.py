"""ROADMAP 2.457 -- census of every bar the export marks red, by the reason the export gave and the first stage where it went wrong.
Read-only: replays the frozen sample's night-record slices through ADJUDICATE..EXPORT exactly as lane_report.run_arm does (no flag set),
then dumps, per plate, the export's own bar lists and, per bar, the cell's glyph boxes with their verdict chain.
usage: python3 census.py PLATE OUTDIR [TAG]"""
import json, os, pathlib, sys, collections
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E

plate, outdir = sys.argv[1], pathlib.Path(sys.argv[2])
tag = sys.argv[3] if len(sys.argv) > 3 else "20261210-night"
outdir.mkdir(parents=True, exist_ok=True)
sample = json.load(open(LR.SAMPLE_PATH))["plates"][plate]
count_pages = set(sample["pages"])
from tools.omr.staged.review import rerun as RR
rec = LR.load_slices(LR.sample_slice_dir(plate, tag))
glyph_obs = [o for o in rec["observations"] if o.get("quantity") == "glyph_box"]
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
_FATES = {}
_orig_pn = E._place_notes
def _pn(rec, runs, *a, **kw):
    if kw.get("fates") is not None:
        _FATES.update({"_ref": kw["fates"]})
    return _orig_pn(rec, runs, *a, **kw)
E._place_notes = _pn
try:
    with LR.traced_export():
        xml, report = E.to_musicxml(result)
finally:
    E._place_notes = _orig_pn
FATES = _FATES.get("_ref", {})
r = result["record"]
verdicts = r["verdicts"]
abst = r.get("abstentions", [])
obs = r["observations"]

def cellkey(subject):
    p = (subject or "").split("/")
    if len(p) >= 5 and p[0] == "glyph":
        try:
            return (int(p[1]), int(p[2]), int(p[3]), int(p[4]))
        except ValueError:
            return None
    return None

by_cell = collections.defaultdict(lambda: {"obs": [], "ver": [], "abs": []})
for o in obs:
    k = cellkey(o.get("subject"))
    if k:
        by_cell[k]["obs"].append(o)
for v in verdicts:
    k = cellkey(v.get("subject"))
    if k:
        by_cell[k]["ver"].append(v)
for a in abst:
    k = cellkey(a.get("subject"))
    if k:
        by_cell[k]["abs"].append(a)

def bars(lst):
    return [b for b in (lst or []) if b.get("page") in count_pages]

out = dict(plate=plate, tag=tag, pages=sorted(count_pages),
           red=bars((report.get("bars_written_red") or {}).get("bars_list")),
           held_sum=bars((report.get("bars_held_out_sum") or {}).get("held")),
           partial=bars((report.get("partial_bars") or {}).get("bars")),
           unread_empty=bars((report.get("unread_empty_bars") or {}).get("list")),
           marked=bars((report.get("possibly_unread_mark") or {}).get("marked")))
(outdir / ("%s.census.json" % plate)).write_text(json.dumps(out, default=str))
cells = {}
for kind in ("red", "held_sum", "partial", "unread_empty"):
    for b in out[kind]:
        k = (b["page"], b["system"], b["staff"], b["cell"])
        if k not in cells:
            c = by_cell.get(k, {"obs": [], "ver": [], "abs": []})
            c = dict(c)
            c["fates"] = {sub: f for sub, f in FATES.items() if cellkey(sub) == k}
            cells["/".join(map(str, k))] = c
(outdir / ("%s.cells.json" % plate)).write_text(json.dumps(cells, default=str))
(outdir / ("%s.musicxml" % plate)).write_text(xml)
print(plate, {k: len(v) for k, v in out.items() if isinstance(v, list)}, "cells", len(cells))
