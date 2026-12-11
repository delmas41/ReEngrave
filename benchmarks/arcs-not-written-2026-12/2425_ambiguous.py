"""2.425 scratch (read-only): every group of right-edge arc pieces `export._across_system_spans` refuses as ambiguous (more than one piece a side of
a system break that `pair_by_height` does not pair), with each piece's shape, end height and page place.
usage: 2425_ambiguous.py RECORD.json PAGES OUT.json   (PAGES like 0,4,5,8; the sample's counted pages plus the page after each)"""
import json, sys, time, collections
sys.path.insert(0, ".")
from tools.omr.staged import export as E
from tools.omr.staged import page_arc_bind as PB
from tools.omr.staged.judged import iter_array
from tools.omr.staged.lane_report import page_of
rp, pages, out = sys.argv[1], {int(x) for x in sys.argv[2].split(",")}, sys.argv[3]
res = {k: [it for it in iter_array(rp, k) if page_of(it.get("subject")) is None or page_of(it.get("subject")) in pages]
       for k in ("observations", "abstentions", "verdicts")}
res = {"record": res, "summary": {}}
rows = []
orig_pair = PB.pair_by_height
def spy(rights, lefts):
    pairs = orig_pair(rights, lefts)
    if len(rights) > 1 or len(lefts) > 1:
        rows.append(dict(rights=[{k: c.get(k) for k in ("head", "curve", "shape", "y_end_spaces", "x_end", "sp", "home")} for c in rights],
                         lefts=[{k: c.get(k) for k in ("head", "curve", "shape", "y_end_spaces", "x_end", "sp", "home")} for c in lefts],
                         pairs=pairs))
    return pairs
PB.pair_by_height = spy
xml, report = E.to_musicxml(res)
w = report.get("written") or {}
print({k: v for k, v in w.items() if "across" in k})
json.dump(rows, open(out, "w"), indent=1, default=str)
print(len(rows), "multi-piece groups;", sum(len(r["rights"]) - len(r["pairs"]) for r in rows), "rights unpaired")
