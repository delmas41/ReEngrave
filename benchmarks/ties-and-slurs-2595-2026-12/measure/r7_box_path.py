"""2.595 r7 item 2 (c, second half): the slurs the BOX path writes (a detector arc box's own page binding, `export._page_bound_slurs`), by what the
page-ink tracer did with the same ink, against his truth.

    python3 r7_box_path.py READJ.record.json SOURCE.json SIGNS.json

SOURCE: r7_source.py's dump (the arc reading's `slurs`). Per box-path slur curve: the page-ink runs whose witnesses include the box (none: the tracer
never traced that ink; all abstained/why; one written). Rightness from r7_signs' rows. Values: the witness list is box identity; the runs are ink."""
import json, sys, os, collections
sys.path.insert(0, os.getcwd())
from tools.omr.staged.record_io import load_record
from tools.omr.staged.record import Q
REC, SRC, SIGNS = sys.argv[1:4]
res = load_record(REC); rec = res.get("record", res)
lab = {(r["start"], r["stop"]): r["label"] for r in json.load(open(SIGNS))["rows"]}
by_box = collections.defaultdict(list)
seen = set()
for v in rec["verdicts"]:
    if v["quantity"] != Q.PAGE_ARC_BINDING:
        continue
    for ru in (v.get("detail") or {}).get("runs") or ():
        if ru.get("row") in seen:
            continue
        seen.add(ru.get("row"))
        for w in ru.get("witnesses") or ():
            by_box[str(w)].append(ru)
slurs = json.load(open(SRC))["slurs"]
n = collections.Counter()
for k, c in slurs.items():
    if k.startswith("page_arc/"):
        continue
    L = lab.get((c["start"], c["stop"]))
    side = "off his bars" if L is None else ("right" if L == "right" else "wrong")
    rs = by_box.get(k, [])
    if not rs:
        t = "no run traced this box's ink"
    elif any(r.get("status") == "written" for r in rs):
        t = "a written run witnesses it"
    else:
        t = "only open runs: " + "/".join(sorted({str(r.get("why")) for r in rs}))
    n[(t, side)] += 1
    if side == "wrong" or t.startswith("only"):
        print(side, k, c["start"], c["stop"], t, [r.get("row") for r in rs])
for kk, v in sorted(n.items()):
    print(v, kk)
