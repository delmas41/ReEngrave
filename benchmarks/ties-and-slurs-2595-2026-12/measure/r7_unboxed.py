"""2.595 r7 item 2 (c): the written page-ink runs no detector box witnesses, by how their ends were bound, against his truth.

    python3 r7_unboxed.py READJ.record.json SIGNS.json

Per written run: witnessed or not (`unwitnessed: no_detector_box`), and per end whether it was bound by reaching a stem's ink after the end stood far
beyond its head (`by_ink` "stem", `was` end_far_beyond_head). Rightness of the written arc from r7_signs' rows (his truth; ties and slurs).
Values: ends by ink (the tracer, the stem reach); notes by box."""
import json, sys, os, collections
sys.path.insert(0, os.getcwd())
from tools.omr.staged.record_io import load_record
from tools.omr.staged.record import Q
REC, SIGNS = sys.argv[1:3]
res = load_record(REC); rec = res.get("record", res)
lab = {(r["start"], r["stop"]): r["label"] for r in json.load(open(SIGNS))["rows"]}
n = collections.Counter(); seen = set(); ex = []
for v in rec["verdicts"]:
    if v["quantity"] != Q.PAGE_ARC_BINDING:
        continue
    for ru in (v.get("detail") or {}).get("runs") or ():
        if ru.get("status") != "written" or ru.get("row") in seen:
            continue
        seen.add(ru.get("row"))
        L = lab.get((ru.get("start"), ru.get("stop")))
        side = "off his bars" if L is None else ("right" if L == "right" else "wrong")
        unbox = ru.get("unwitnessed") == "no_detector_box" or not ru.get("witnesses")
        stems = sum(1 for s in ("left", "right") if (ru.get(s) or {}).get("reached") == "stem" and (ru.get(s) or {}).get("was") == "end_far_beyond_head")
        k = ("no box" if unbox else "boxed", "both ends reached a stem" if stems == 2 else ("one end" if stems == 1 else "no end"))
        n[k + (side,)] += 1
        if unbox:
            ex.append((ru.get("row"), k[1], side, L, ru.get("kind")))
for k, c in sorted(n.items()):
    print(c, k)
for e in ex:
    print(e)
