"""2.528: re-decide ONE record's frozen GATHER rows twice (flag OFF, flag ON, same stages), export both traced, and diff the files by kind per page
with the lane report's own functions. usage: compare_arms.py REC [PAGES]   (flag name OMR_METER_CUT_SIGN set here)"""
import sys, os, collections
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
doc = load_record(sys.argv[1]); rec = doc["record"]
sym, red, summ = {}, {}, {}
for arm, val in (("off", "0"), ("on", "1")):
    os.environ["OMR_METER_CUT_SIGN"] = val
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    res = RR._to_result(log, doc, None)
    boxes = LR.glyph_boxes(res["record"]["observations"])
    with LR.traced_export():
        xml, rep = E.to_musicxml(res)
    sym[arm] = LR.parse_symbols(xml, boxes)
    red[arm] = rep.get("bars_written_red")
    summ[arm] = {"meter?": xml.count("meter?"), "time": xml.count("<time"), "blue_hosts": sum(1 for h in sym[arm]["hosts"] if h.get("blue")),
                 "hosts": len(sym[arm]["hosts"]), "red_bars": LR._count(red[arm]) if hasattr(LR, "_count") else red[arm]}
    print(arm, summ[arm], flush=True)
pages = sorted({h["page"] for a in sym for h in sym[a]["hosts"]}, key=lambda p: (p is None, p))
for p in pages:
    s = {a: dict(hosts=[h for h in sym[a]["hosts"] if h["page"] == p], loose=[x for x in sym[a]["loose"] if x.get("page") == p]) for a in sym}
    r = LR.diff_arms(s["off"], s["on"], 0.5)
    print(f"p{p}: hosts {r['hosts']}  {LR.format_counts(r['counts'])}")
    by = collections.Counter((c["kind"], c["side"], str(c.get("was")), str(c.get("value"))[:30]) for c in r["changes"])
    for k, n in by.most_common(12): print("    ", n, k)
s = {a: dict(hosts=[], loose=[x for x in sym[a]["loose"] if x.get("page") is None]) for a in sym}
r = LR.diff_arms(s["off"], s["on"], 0.5)
print("unplaced:", LR.format_counts(r["counts"]))
# --- the places: every lost rest / gained "does not add up" word, with the bar it sits in
import json
allch = []
for p in pages:
    s = {a: dict(hosts=[h for h in sym[a]["hosts"] if h["page"] == p], loose=[x for x in sym[a]["loose"] if x.get("page") == p]) for a in sym}
    for c in LR.diff_arms(s["off"], s["on"], 0.5)["changes"]:
        allch.append(dict(c, page=p))
json.dump(allch, open(sys.argv[2] if len(sys.argv) > 2 else "/dev/null", "w"), default=str, indent=0)
