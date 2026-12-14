"""2.477: re-export both gathered arms traced (every note stamped with its glyph key) and diff the files by kind, per page.
usage: confirm_export_diff.py DIR TAG"""
import sys, json, pathlib, collections
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
d, tag = pathlib.Path(sys.argv[1]), sys.argv[2]
sym, red = {}, {}
for a in ("off", "on"):
    res = load_record(str(d / f"{tag}.{a}.record.json"))
    if "record" not in res: res = {"record": res, "summary": {}}
    boxes = LR.glyph_boxes(res["record"]["observations"])
    with LR.traced_export():
        xml, rep = E.to_musicxml(res)
    sym[a] = LR.parse_symbols(xml, boxes)
    r = rep.get("bars_written_red") or {}
    red[a] = r.get("bars") if isinstance(r, dict) else r
    print(a, "red bars", LR._count(red[a]), "notes not written", rep.get("notes_not_written_total"),
          "blue", sum(1 for h in sym[a]["hosts"] if h.get("blue")))
pages = sorted({h["page"] for a in sym for h in sym[a]["hosts"]}, key=lambda p: (p is None, p))
for p in pages:
    s = {a: dict(hosts=[h for h in sym[a]["hosts"] if h["page"] == p], loose=[x for x in sym[a]["loose"] if x.get("page") == p]) for a in sym}
    rep = LR.diff_arms(s["off"], s["on"], 0.5)
    print(f"p{p}: hosts {rep['hosts']}  {LR.format_counts(rep['counts'])}")
    by = collections.Counter((c["kind"], c["side"], str(c.get("was")), str(c.get("value"))) for c in rep["changes"])
    for k, n in by.most_common(8): print("    ", n, k)
s = {a: dict(hosts=[], loose=[x for x in sym[a]["loose"] if x.get("page") is None]) for a in sym}
rep = LR.diff_arms(s["off"], s["on"], 0.5)
print("unplaced (directions/attributes):", LR.format_counts(rep["counts"]))
by = collections.Counter((c["kind"], c["side"], str(c.get("value"))[:40]) for c in rep["changes"])
for k, n in by.most_common(10): print("    ", n, k)
