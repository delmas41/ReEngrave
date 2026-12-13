"""ROADMAP 2.459 -- a one-page probe: re-adjudicate one page of the night record (plus context pages) on this tree with the flags from the
environment, export traced, and dump every note's duration verdict chain + export fate on that page. Never a measure; a micro test.
usage: page_probe.py PLATE PAGE CONTEXT OUT.json [TAG]"""
import json, sys, collections
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.staged.review import rerun as RR

plate, page, ctx, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
tag = sys.argv[5] if len(sys.argv) > 5 else "20261210-night"
pages = sorted({page} | {int(x) for x in ctx.split(",") if x})
rec = LR.load_slices(LR.ensure_slices(plate, pages, tag))
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
F = {}
_o = E._place_notes


def _pn(rec, runs, *a, **kw):
    if kw.get("fates") is not None:
        F["f"] = kw["fates"]
    return _o(rec, runs, *a, **kw)


E._place_notes = _pn
with LR.traced_export():
    xml, report = E.to_musicxml(result)
E._place_notes = _o
fates = F.get("f", {})
dur = collections.defaultdict(list)
for v in result["record"]["verdicts"]:
    if v.get("quantity") == "duration" and v["subject"].startswith("glyph/%d/" % page):
        dur[v["subject"]].append({k: v.get(k) for k in ("decider", "outcome", "reason", "value", "candidates")})
partial = [b for b in (report.get("partial_bars") or {}).get("bars") or [] if b.get("page") == page]
red = [b for b in (report.get("bars_written_red") or {}).get("bars_list") or [] if b.get("page") == page]
json.dump(dict(fates={k: v for k, v in fates.items() if k.startswith("glyph/%d/" % page)}, duration=dur,
               partial=[(b["system"], b["staff"], b["cell"], b.get("status"), b.get("unread_glyphs")) for b in partial],
               red=[(b["system"], b["staff"], b["cell"]) for b in red], blue=xml.count('color="%s"' % E.GUESS_COLOR)),
          open(out, "w"), default=str)
c = collections.Counter(str(f) for f in fates.values() if True)
print(page, "partial", collections.Counter(b.get("status") for b in partial), "red", len(red), "blue", xml.count('color="%s"' % E.GUESS_COLOR),
      "narrowed", sum(1 for k, f in fates.items() if k.startswith("glyph/%d/" % page) and str(f) in ("duration_narrowed", "chord_value_undecided")))
