"""2.595 r7 item 1: every HIDDEN wrong arc on his three pages, traced to the page-ink run (or box) that wrote it.

    python3 r7_list.py PLATE PAGES FILE.musicxml READJ.record.json ITEMS.json[,ITEMS2.json] OUT.json

For each item count.py files HIDDEN in a wrong class (slur extra / wrong notes; tie wrong kind (slur)): the written ends (`wends`:
cell, beat, pitch -> the written note's rg, the head's box key), then every standing PAGE_ARC_BINDING run whose bound left or right head
is that key, with its status, why, each end's binding (head, column, by which rule, distance) and its witnesses (the arc boxes it read).
An end with no run is a box-path arc (ARC_KIND verdict of the arc box whose anchors are those heads) -- listed with the arc boxes of that
staff and cell. Values: the note's place by its box (box identifies); the run's ends by ink (the tracer's ends)."""
import json, sys, os, collections
sys.path.insert(0, os.getcwd())
import xml.etree.ElementTree as ET
from tools.omr.staged import bar_truth as BT
from tools.omr.staged.record_io import load_record
from tools.omr.staged.record import Q

PL, PAGES_S, XML, REC, ITEMS, OUT = sys.argv[1:7]
WRONG = ("extra", "wrong notes", "wrong kind (slur)")
note_at, by_bar, arc_notes = {}, {}, {}
root = ET.fromstring(open(XML).read())
for part in root.findall("part"):
    div = None
    for m in part.findall("measure"):
        d_ = m.find("attributes/divisions")
        if d_ is not None:
            div = int(d_.text)
        vt, last_on = {}, {}
        for el in m:
            if el.tag == "forward":
                v = el.findtext("voice") or "1"
                if div and el.findtext("duration"):
                    vt[v] = vt.get(v, 0.0) + float(el.findtext("duration")) / div
                continue
            if el.tag == "backup":
                continue
            if el.tag != "note":
                continue
            v = el.findtext("voice") or "1"
            chord = el.find("chord") is not None
            r = el.find("rest")
            q = 0.0 if (r is not None and r.get("measure") == "yes") else (BT._type_q(el.findtext("type") or "", len(el.findall("dot"))) or 0.0)
            if el.get("print-object") == "no" and not chord:
                q = q or (float(el.findtext("duration")) / div if div and el.findtext("duration") else 0.0)
            on = last_on.get(v, vt.get(v, 0.0)) if (chord and v in last_on) else vt.get(v, 0.0)
            c = BT.cell_of_rg(el.get("rg"))
            p = el.find("pitch")
            if c and p is not None:
                nm = BT.pname(p.findtext("step"), int(p.findtext("octave")), int(float(p.findtext("alter") or 0)))
                col = el.get("color") or ""
                note_at.setdefault((tuple(c), round(on, 3), nm), []).append((el.get("rg"), col, v))
                by_bar.setdefault((tuple(c)[:3], m.get("number"), round(on, 3)), []).append((el.get("rg"), col, v))
                if el.find("notations/slur") is not None or el.find("notations/tied") is not None:
                    arc_notes.setdefault((tuple(c)[:3], m.get("number"), round(on, 3)), []).append((el.get("rg"), col, v))
            if not chord:
                last_on[v] = vt.get(v, 0.0)
                vt[v] = vt.get(v, 0.0) + q

res = load_record(REC)
rec = res["record"] if "record" in res else res
V = rec["verdicts"] if isinstance(rec, dict) else rec.verdicts
runs_by_head = collections.defaultdict(list)
for v in V:
    if v["quantity"] == Q.PAGE_ARC_BINDING:
        for r in (v.get("detail") or {}).get("runs") or ():
            for side in ("left", "right"):
                h = (r.get(side) or {}).get("head")
                if h:
                    runs_by_head[h].append((side, r))
kinds = {v["subject"]: (v["outcome"], v.get("value"), v.get("reason")) for v in V if v["quantity"] == Q.ARC_KIND}

items = []
for f in ITEMS.split(","):
    items += [i for i in json.load(open(f)) if i.get("how") == "HIDDEN" and i.get("cls") in WRONG]
out = []
for i in items:
    ends = []
    for w in i.get("wends") or ():
        ends.append(note_at.get((tuple(w["cell"]), round(w["t"], 3), w["pitch"]), []))
    if not ends:
        # no written ends on the item: the file's arc read off its own text (bar, beat), the arc-carrying notes there
        import re
        st = (i["page"], i["system"], i["staff"])
        g = re.match(r"slur bar (\S+) beat ([\d.]+) -> bar (\S+) beat ([\d.]+)", i.get("got") or "")
        if g:
            ends = [arc_notes.get((st, g.group(1), round(float(g.group(2)), 3)), []), arc_notes.get((st, g.group(3), round(float(g.group(4)), 3)), [])]
        else:
            bar = (i.get("where") or "").split(" bar ")[-1]
            ends = [arc_notes.get((st, bar, round(float(i.get("t") or 0), 3)), [])]
    keys = [[k for k, _, _ in e] for e in ends]
    runs = {}
    for e in keys:
        for k in e:
            for side, r in runs_by_head.get(k, ()):
                rid = r.get("row")
                runs.setdefault(rid, dict(row=rid, status=r.get("status"), why=r.get("why"), relation=r.get("relation"),
                                          x_range=r.get("x_range"), witnesses=r.get("witnesses"),
                                          left={kk: r.get("left", {}).get(kk) for kk in ("head", "column", "by_rule", "by_height", "distance_spaces", "where_ink_ends", "ink_ends_in_column", "unbound")} if r.get("left") else None,
                                          right={kk: r.get("right", {}).get(kk) for kk in ("head", "column", "by_rule", "by_height", "distance_spaces", "where_ink_ends", "ink_ends_in_column", "unbound")} if r.get("right") else None,
                                          kind_evidence=r.get("kind_evidence"), sides=[]))
                runs[rid]["sides"].append([side, k])
    for r in runs.values():
        r["witness_kinds"] = {w: kinds.get(w) for w in (r.get("witnesses") or ())}
    out.append(dict(item={k: i.get(k) for k in ("kind", "where", "cell", "system", "staff", "t", "truth", "got", "cls", "wends", "bar_marked", "flag")},
                    end_notes=ends, runs=list(runs.values())))
json.dump(out, open(OUT, "w"), indent=1, default=str)
for o in out:
    it = o["item"]
    print(it["where"], "|", it["cls"], "| file:", it["got"], "| his:", it["truth"])
    print("   ends:", [[(k, c or "plain", v) for k, c, v in e] for e in o["end_notes"]])
    for r in o["runs"]:
        print("   run", r["row"], r["status"], r["why"], r["relation"], "sides", r["sides"], "L", r["left"], "R", r["right"])
