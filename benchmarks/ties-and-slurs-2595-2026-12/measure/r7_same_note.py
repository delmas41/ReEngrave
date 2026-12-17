"""2.595 r7 item 2 (b): the binder's "a head and its own stem tip: one note" waiver, measured on both sides.

    python3 r7_same_note.py PROBE.json READJ.record.json SIGNS.json OUT.json

`arc_claim._bind_end_by_rule` refuses an end where two columns of notes stand about equally near it ("two_columns_at_end"), unless the two columns
share a key (`same_note`: a head and its own stem tip are one note). Every written run end whose binding kept a NEGATIVE second margin is an end
that waiver decided (otherwise it would have refused). For each: recompute the end's columns from the probe's binder call (the same heads, ends and
spacing), and say whether the two columns together name ONE note (its head and its own stem tip: the waiver's own case) or a column also holds ANOTHER
note's head (a stem standing between two notes, claimed by both: two notes). Rightness of the arc from r7_signs' rows (his truth). Values:
the end is the tracer's ink end; the notes' places are their head boxes' centres and stem-tip boxes (box) -- the same the binder used."""
import json, sys, os, collections
sys.path.insert(0, os.getcwd())
from tools.omr.staged import arc_claim as AC
from tools.omr.staged.record_io import load_record
from tools.omr.staged.record import Q

PROBE, REC, SIGNS, OUT = sys.argv[1:5]
P = json.load(open(PROBE))
calls = collections.defaultdict(list)
for c in P["calls"]:
    calls[c["ord"]].append(c)
def call_of(ru):
    pg = str(ru.get("home") or "").split("/")[1:2]
    for c in calls.get(ru.get("ordinal"), ()):
        if any(h["key"].split("/")[1:2] == pg for h in c["heads"]):
            return c
    return None
res = load_record(REC)
rec = res.get("record", res)
lab = {}
for r in json.load(open(SIGNS))["rows"]:
    lab[(r["start"], r["stop"])] = r["label"]
rows = []
for v in rec["verdicts"]:
    if v["quantity"] != Q.PAGE_ARC_BINDING:
        continue
    for ru in (v.get("detail") or {}).get("runs") or ():
        for side in ("left", "right"):
            e = ru.get(side) or {}
            m = (e.get("second") or {}).get("margin_spaces")
            if not e.get("head") or m is None or float(m) >= 0:
                continue
            c = call_of(ru)
            kind = "?"
            if c is not None:
                ex, ey = c["ends"][side]
                hs = [dict(h, d=AC._to_head(h, ex, ey)) for h in c["heads"]]
                hs.sort(key=lambda h: h["d"])
                cols = sorted(AC._columns(hs[:12]), key=lambda cc: min(h["d"] for h in cc))
                if len(cols) > 1:
                    k0 = {h["key"] for h in cols[0]}; k1 = {h["key"] for h in cols[1]}
                    shared = k0 & k1
                    one_note = (k0 | k1) == shared          # both columns name the one note: its head and its own stem tip
                    kind = "one note (head + its own tip)" if one_note else "two notes (a stem claimed by both)"
                    kind += " / bound to the shared note" if e["head"] in shared else " / bound to ANOTHER note than the shared one"
            arc = (ru.get("start"), ru.get("stop"))
            L = lab.get(arc) or lab.get(arc[::-1]) or ("not written" if ru.get("status") != "written" else "off his bars")
            rows.append(dict(row=ru.get("row"), status=ru.get("status"), side=side, head=e["head"], margin=m, waiver=kind,
                             arc=arc, label=L))
n = collections.Counter((r["waiver"], "right" if r["label"] == "right" else ("wrong" if str(r["label"]).startswith("wrong") else r["label"])) for r in rows)
json.dump(dict(counts={"%s | %s" % k: v for k, v in n.items()}, rows=rows), open(OUT, "w"), indent=1)
for k, v in sorted(n.items()):
    print(v, k)
for r in rows:
    if r["waiver"].startswith("two"):
        print(r)
