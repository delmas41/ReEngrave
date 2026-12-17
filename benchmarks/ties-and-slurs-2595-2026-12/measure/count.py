"""2.595 r1 A: the count of the owner's ties and slurs, from `bar_truth score --json` (the shared scorer) and the written file.

    python3 count.py FILE.musicxml SCORE.json [OUT_ITEMS.json]

Ties are counted per tie START in his bars (the scorer's `tie` items); slurs one per start-and-stop pair (the scorer's `slur` items).
Classes (the scorer's verdicts, split by what the file shows at that note):
  right            -- written, plain or blue
  wrong kind       -- a tie of his whose note is written at his pitch with no tie but with a slur starting on it (or a slur of his
                      not written whose start note carries a tie)
  tie missing      -- his note written at his pitch, no tie and no slur on it
  note lost        -- (ties) his note itself not written at his pitch (the scorer's `unread`): the arc cannot stand where its note does not
  wrong notes      -- (slurs) written with an end on another note or another beat
  not written      -- (slurs) nothing written for it ("his tie stacked on it": he printed a tie AND this slur from one note, the tie is written)
  extra            -- written where he printed none
Each not-right item is also split by what the file says: MARKED-ARC (a red word naming an arc in its bar), MARKED-OTHER (another red
mark in its bar), BLUE (written blue), HIDDEN (nothing marks it)."""
import json, sys, collections, os
sys.path.insert(0, os.getcwd())
from tools.omr.staged import bar_truth as BT
XML, SC = sys.argv[1], sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 else None
w = BT.read_written(open(XML).read())
d = json.load(open(SC))
def cellkey(i): return (i["page"], i["system"], i["staff"], i["cell"])
def slur_start_at(cell, t, pitch):
    b = w.bars.get(cell) or {}
    return any(e["type"] == "start" and abs(e["t"] - t) < 1e-3 and (pitch is None or e["pitch"] == pitch) for e in b.get("slur_ends", ()))
def tie_at(cell, t, pitch):
    b = w.bars.get(cell) or {}
    on = 0.0
    for v in b.get("voices", ()):
        on = 0.0
        for e in v:
            if abs(on - t) < 1e-3 and not e.get("rest"):
                for p in e.get("pitches", ()):
                    if (pitch is None or BT.pname(p["step"], p["octave"], p["alter"]) == pitch) and p.get("tie", e.get("tie")):
                        return True
            on += e.get("dur_q") or 0.0
    return False
def seen(i):
    if i["verdict"] == "right":
        return None
    if i.get("flag") == "blue" or i.get("seen") == "blue":
        return "BLUE"
    marks = i.get("bar_marks") or []
    if any(BT._names_an_arc(m) for m in marks):
        return "MARKED-ARC"
    if marks:
        return "MARKED-OTHER"
    return "HIDDEN"
rows = []
for i in d["items"]:
    if i["kind"] not in ("tie", "slur"):
        continue
    sub = i["sub"]
    if i["kind"] == "tie":
        pitch = sub.split()[-1]
        if i["verdict"] == "right":
            cls = "right (%s)" % i.get("flag")
        elif i["truth"] == "not tied":
            cls = "extra"
        elif i["verdict"] == "unread":
            cls = "note lost"
        elif slur_start_at(cellkey(i), i["t"], pitch):
            cls = "wrong kind (slur)"
        else:
            cls = "tie missing"
    else:
        if i["verdict"] == "right":
            cls = "right"
        elif i["truth"] == "none":
            cls = "extra"
        elif i["verdict"] == "unread":
            his_tie = any(j["kind"] == "tie" and j["truth"] == "tied" and cellkey(j) == cellkey(i) and abs(j["t"] - i["t"]) < 1e-3 for j in d["items"])
            cls = ("not written (his tie stacked on it)" if his_tie else "wrong kind (tie)") if tie_at(cellkey(i), i["t"], None) else "not written"
        else:
            cls = "wrong notes"
    rows.append(dict(i, cls=cls, how=seen(i)))
tab = collections.OrderedDict()
for r in rows:
    tab.setdefault((r["kind"], r["cls"]), collections.Counter())[r["how"] or "-"] += 1
for (k, c), cnt in sorted(tab.items()):
    print("%-5s %-20s %3d  %s" % (k, c, sum(cnt.values()), ", ".join("%s %d" % kv for kv in sorted(cnt.items()) if kv[0] != "-")))
if OUT:
    json.dump(rows, open(OUT, "w"), default=str)
