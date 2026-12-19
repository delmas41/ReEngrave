"""2.595 r7 item 2 (a): does a sign the file already carries separate the HIDDEN wrong arcs from the right ones?

    python3 r7_signs.py FILE.musicxml ITEMS.json[,ITEMS2.json ...] OUT.json

Every arc the file writes PLAIN (a slur or a tie with no colour and no dash), its two notes, and three signs read from the FILE:
  blue  -- either end's note is written GUESSED (blue #1F6FEB);
  sum   -- the bar of either end carries "does not add up";
  unread -- the bar of either end carries an unread mark (a red note, or red words naming an unread note/mark -- the arc's own unread words
            excluded) -- the voice is not on the words, so this is the bar, a wider net than "its own voice".
Rightness from count.py's items (his truth): an arc whose start (page, system, staff, cell, beat) and kind match an item; right = cls starting
"right"; wrong = HIDDEN extra / wrong notes / wrong kind (slur, matched as the written slur at the tie's start). Arcs matching no item are off
his bars (not counted). Prints, per sign and any sign, wrong-with-sign / wrong, right-with-sign / right."""
import json, sys, os, collections
sys.path.insert(0, os.getcwd())
import xml.etree.ElementTree as ET
from tools.omr.staged import bar_truth as BT

XML, ITEMS, OUT = sys.argv[1:4]
BLUE, RED = "#1F6FEB", "#D00000"
root = ET.fromstring(open(XML).read())
arcs = []
for part in root.findall("part"):
    div = None
    open_s, open_t = {}, {}
    for m in part.findall("measure"):
        d_ = m.find("attributes/divisions")
        if d_ is not None:
            div = int(d_.text)
        words = [(w.text or "") for w in m.iter("words") if (w.get("color") or "").upper() == RED]
        red_note = any((n.get("color") or "").upper() == RED for n in m.findall("note"))
        msum = any("does not add up" in w for w in words)
        munread = red_note or any(("unread" in w and not w.startswith("arc:")) for w in words)
        vt, last_on = {}, {}
        cell = None
        for el in m:
            if el.tag == "forward":
                v = el.findtext("voice") or "1"
                if div and el.findtext("duration"):
                    vt[v] = vt.get(v, 0.0) + float(el.findtext("duration")) / div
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
            note = dict(bar=m.get("number"), cell=tuple(c) if c else None, t=round(on, 3), blue=(el.get("color") or "").upper() == BLUE, sum=msum, unread=munread, rg=el.get("rg"), voice=v)
            for s in el.findall("notations/slur"):
                plain = not s.get("color") and s.get("line-type") not in ("dashed", "dotted")
                n_ = s.get("number") or "1"
                if s.get("type") == "start":
                    open_s[n_] = (note, plain)
                elif s.get("type") == "stop" and n_ in open_s:
                    a, pl = open_s.pop(n_)
                    arcs.append(dict(kind="slur", a=a, b=note, plain=pl and plain))
            for tt in el.findall("notations/tied"):
                plain = not tt.get("color") and tt.get("line-type") not in ("dashed", "dotted")
                key = (el.find("pitch").findtext("step") if el.find("pitch") is not None else "", el.findtext("pitch/octave"), v)
                if tt.get("type") == "start":
                    open_t[key] = (note, plain)
                elif tt.get("type") == "stop" and key in open_t:
                    a, pl = open_t.pop(key)
                    arcs.append(dict(kind="tie", a=a, b=note, plain=pl and plain))
            if not chord:
                last_on[v] = vt.get(v, 0.0)
                vt[v] = vt.get(v, 0.0) + q

import re
GOT = re.compile(r"slur bar (\S+) beat ([\d.]+) -> bar (\S+) beat ([\d.]+)")
def got_key(i, txt):
    g = GOT.match(txt or "")
    if not g:
        return None
    return ("slur", i["page"], i["system"], i["staff"], g.group(1), round(float(g.group(2)), 3), g.group(3), round(float(g.group(4)), 3))
lab = {}
for f in ITEMS.split(","):
    for i in json.load(open(f)):
        if i["kind"] not in ("slur", "tie"):
            continue
        cls = i.get("cls") or ""
        if cls.startswith("right"):
            if i["kind"] == "tie":
                lab.setdefault(("tie", i["page"], i["system"], i["staff"], i["cell"], round(i["t"], 3)), "right")
            else:
                k = got_key(i, i.get("got"))
                if k:
                    lab.setdefault(k, "right")
        elif i.get("how") == "HIDDEN" and cls in ("extra", "wrong notes", "wrong kind (slur)"):
            k = got_key(i, (i.get("got") or "").split(" (on another")[0]) if i["kind"] == "slur" else None
            if k is None:
                # a tie written as a slur: the slur the file writes from the tie's start note
                k = ("slurfrom", i["page"], i["system"], i["staff"], i["cell"], round(i["t"], 3))
            lab[k] = "wrong:" + i["where"] + ":" + cls
n = collections.Counter()
rows = []
for a in arcs:
    if not a["plain"] or a["a"]["cell"] is None:
        continue
    if a["kind"] == "tie":
        L = lab.get(("tie",) + a["a"]["cell"][:3] + (a["a"]["cell"][3], a["a"]["t"]))
    else:
        L = lab.get(("slur",) + a["a"]["cell"][:3] + (a["a"]["bar"], a["a"]["t"], a["b"]["bar"], a["b"]["t"])) \
            or lab.get(("slurfrom",) + a["a"]["cell"] + (a["a"]["t"],))
    if L is None:
        continue
    side = "right" if L == "right" else "wrong"
    sg = {s: bool(a["a"][s] or a["b"][s]) for s in ("blue", "sum", "unread")}
    sg["any"] = any(sg.values())
    n[(side, "all")] += 1
    for s, on in sg.items():
        if on:
            n[(side, s)] += 1
    rows.append(dict(kind=a["kind"], start=a["a"]["rg"], stop=a["b"]["rg"], label=L, signs=sg))
json.dump(dict(counts={"%s/%s" % k: v for k, v in n.items()}, rows=rows), open(OUT, "w"), indent=1)
for s in ("blue", "sum", "unread", "any"):
    print("%-7s wrong %d/%d   right %d/%d" % (s, n[("wrong", s)], n[("wrong", "all")], n[("right", s)], n[("right", "all")]))
for r in rows:
    if r["label"] != "right":
        print(r["label"], r["signs"])
