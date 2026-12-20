"""2.595 r4 group 1, THE EDGE: every arc his truth carries across a system break (and every edge piece the record traced), against the rule
"an arc that leaves a system's last note and runs off its edge ends at the first note of the same staff on the next system (the same voice / chord
member by height); same pitch = a tie, otherwise a slur".

    python3 r4_edge.py PLATE FILE.musicxml PROBE.json RASTER_DIR OUT.json

Sources, each value says where it is read from:
  his truth  bar_truth.load_truth: per staff (by its NAME: the instrument) the arcs that cross the break -- a tie on the last event of the system's last
             bar (ties complete), a slur started and not stopped before the system ends / stopped before any start on the next system (marks complete)
  the record the probe's standing PAGE_ARC_BINDING runs: edge pieces (`edge` right = leaving, left = arriving), the note each bound (box key)
  the file   the written notes (rg = box key -> page/system/staff/cell, onset, pitch, voice) and their tied/slur notations
  the ink    pickup ink on the arriving staff before its first note (the raster; staff-line rows out; a thin curved stroke wider than 1 space)
"""
import json, sys, os, collections, re
sys.path.insert(0, os.getcwd())
import xml.etree.ElementTree as ET
import numpy as np
from scipy import ndimage
from tools.omr.staged import bar_truth as BT
PL, XML, PROBE, RD, OUT = sys.argv[1:6]
P = json.load(open(PROBE))

# ---- the file: notes by part in reading order
root = ET.fromstring(open(XML).read())
notes = {}            # rg -> dict
part_notes = collections.defaultdict(list)
for pi, part in enumerate(root.findall("part")):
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
                nt = el.findall("notations/tied")
                sl = el.findall("notations/slur")
                n = dict(rg=el.get("rg"), cell=c, on=round(on, 3), voice=v, part=pi,
                         pitch=BT.pname(p.findtext("step"), int(p.findtext("octave")), int(float(p.findtext("alter") or 0))),
                         midi=(int(p.findtext("octave")) * 12 + "C D EF G A B".index(p.findtext("step")) + int(float(p.findtext("alter") or 0))),
                         tied=[t.get("type") for t in nt], slur=[(s.get("type"), s.get("line-type")) for s in sl], slur_n=[(s.get("type"), s.get("number") or "1", s.get("line-type")) for s in sl], seq=len(part_notes[pi]))
                notes[n["rg"]] = n
                part_notes[pi].append(n)
            if not chord:
                last_on[v] = vt.get(v, 0.0)
                vt[v] = vt.get(v, 0.0) + q
# today's arcs in the file, paired per part: a slur start to the next stop of its number; a tie start to the next note of its pitch with a tie stop
arc_from = {}
for pi, ns in part_notes.items():
    open_ = {}
    for n in ns:
        for typ, num, lt in n["slur_n"]:
            if typ == "stop" and num in open_:
                a = open_.pop(num)
                arc_from.setdefault(a["rg"], []).append(("slur" if lt != "dashed" else "dashed", n["rg"]))
        for typ, num, lt in n["slur_n"]:
            if typ == "start":
                open_[num] = n
        if "start" in n["tied"]:
            nxt = [m for m in ns[n["seq"] + 1:] if m["midi"] == n["midi"] and "stop" in m["tied"]]
            if nxt:
                arc_from.setdefault(n["rg"], []).append(("tie", nxt[0]["rg"]))
staff_part = {}
for n in notes.values():
    staff_part.setdefault(n["cell"][:3], collections.Counter())[n["part"]] += 1
staff_part = {k: c.most_common(1)[0][0] for k, c in staff_part.items()}
systems = sorted({k[:2] for k in staff_part})

def next_system(ps):
    i = systems.index(ps) if ps in systems else -1
    if i < 0 or i + 1 >= len(systems):
        return None
    nx = systems[i + 1]
    return nx if (nx[0] == ps[0] and nx[1] == ps[1] + 1) or (nx[0] == ps[0] + 1 and nx[1] == 0) else None

def staff_of_part_on(part, ps):
    ks = [k for k, p in staff_part.items() if p == part and k[:2] == ps]
    return ks

def first_notes(part, ps, voice=None):
    ns = [n for n in part_notes[part] if n["cell"][:2] == ps]
    if not ns:
        return []
    k = min((n["cell"][3], n["on"]) for n in ns)
    return [n for n in ns if (n["cell"][3], n["on"]) == k]

def last_notes(part, ps):
    ns = [n for n in part_notes[part] if n["cell"][:2] == ps]
    if not ns:
        return []
    k = max((n["cell"][3], n["on"]) for n in ns)
    return [n for n in ns if (n["cell"][3], n["on"]) == k]

def same_rank(note, group_from, group_to):
    """the chord member of `group_to` at the same rank by height as `note` in `group_from` (one note each: itself)."""
    if not group_to:
        return None
    a = sorted(group_from, key=lambda n: -n["midi"])
    b = sorted(group_to, key=lambda n: -n["midi"])
    if len(a) == len(b):
        return b[[x["rg"] for x in a].index(note["rg"])]
    if len(b) == 1:
        return b[0]
    # different sizes: the same pitch if there is one, else nearest by height
    same = [x for x in b if x["midi"] == note["midi"]]
    return same[0] if same else min(b, key=lambda x: abs(x["midi"] - note["midi"]))

# ---- his truth: arcs across each break, per staff name
T = BT.load_truth(PL)
tbars = {}
for (pl, pg), bars in T.items():
    for b in bars:
        p = b["place"]
        tbars[(pg, p["system"], p["staff"], p["cell"])] = b
names = {}
for k, b in tbars.items():
    names[k[:3]] = b["place"].get("staff_name")

def truth_cross(st):
    """his arcs leaving the end of staff `st` (page, system, staff): ties [(pitches)], open slurs count, judged flags."""
    cells = sorted(c for (a, b_, s_, c) in tbars if (a, b_, s_) == st)
    if not cells:
        return None
    lastb = tbars[st + (cells[-1],)]
    ties, judged_t = [], "ties" in (lastb.get("kinds_complete") or [])
    try:
        vs = BT.parse_bar(lastb.get("events") or "")
    except Exception:
        vs = []
    for v in vs:
        if v and not v[-1]["rest"]:
            e = v[-1]
            for p in e["pitches"]:
                if BT.ptied(p, e):
                    ties.append(BT.pname(p["step"], p["octave"], p["alter"]))
    opened, judged_s = 0, True
    lastst = None
    for c in cells:
        b = tbars[st + (c,)]
        if "marks" not in (b.get("kinds_complete") or []):
            judged_s = False
        for tok, t in sorted(BT.parse_marks(b.get("marks") or ""), key=lambda kv: (kv[1] is None, kv[1] or 0)):
            for nm in BT.canon([tok]):
                if nm == "slur-start":
                    opened += 1
                    lastst = (c, t)
                elif nm == "slur-stop" and opened:
                    opened -= 1
    return dict(ties=ties, judged_t=judged_t, slurs=opened, judged_s=judged_s, last_cell=cells[-1], slur_from=lastst if opened else None)

def truth_arrive(st):
    cells = sorted(c for (a, b_, s_, c) in tbars if (a, b_, s_) == st)
    if not cells:
        return None
    fb = tbars[st + (cells[0],)]
    stops, first_t = [], None
    opened = 0
    for c in cells:
        b = tbars[st + (c,)]
        for tok, t in sorted(BT.parse_marks(b.get("marks") or ""), key=lambda kv: (kv[1] is None, kv[1] or 0)):
            for nm in BT.canon([tok]):
                if nm == "slur-start":
                    opened += 1
                elif nm == "slur-stop":
                    if opened:
                        opened -= 1
                    else:
                        stops.append((c, t))
    try:
        vs = BT.parse_bar(fb.get("events") or "")
        firsts = [BT.pname(p["step"], p["octave"], p["alter"]) for v in vs if v and not v[0]["rest"] for p in v[0]["pitches"]]
    except Exception:
        firsts = []
    return dict(stops=stops, first_cell=cells[0], first_pitches=firsts, judged_s="marks" in (fb.get("kinds_complete") or []))

# ---- the record's edge pieces
heads_xy = {}
for s in P["stems"]:
    for h in s["heads"]:
        heads_xy[h["key"]] = (h["cx"], h["cy"], h["w"], h["h"])
for c in P["calls"]:
    for h in c["heads"]:
        if not h["tip"]:
            heads_xy.setdefault(h["key"], (h["cx"], h["cy"], h["w"], h["h"]))
edges = []
for r in P["runs"]:
    if r.get("why") != "system_edge" or not r.get("edge"):
        continue
    hk = r.get("edge_head")
    pc = tuple(int(v) for v in hk.split("/")[1:4]) if hk else None
    edges.append(dict(row=r["row"], side=r["edge"], head=hk, staff=pc, x_end=r.get("x_end"), sp=r.get("sp"), status=r["status"]))
# edge ends that named no note at the other end (both open): from the runs' own ends
open_edges = []
for r in P["runs"]:
    if r.get("why") == "system_edge" and not r.get("edge_head"):
        open_edges.append(dict(row=r["row"], left=r.get("left"), right=r.get("right"), home=r.get("home")))

# ---- pickup ink before a staff's first note (raster)
ras_cache = {}
def raster(pg):
    f = os.path.join(RD, "%s_%d.npy" % (PL, pg))
    if not os.path.exists(f):
        return None
    if pg not in ras_cache:
        ras_cache[pg] = np.load(f, mmap_mode="r")
    return ras_cache[pg]

def pickup_ink(first, sp):
    """a thin curved stroke wider than 1 space ending within 1.5 spaces before the first note's box, within 3 spaces of it in height (ink)."""
    xy = heads_xy.get(first["rg"])
    if xy is None:
        return "no head box"
    ras = raster(first["cell"][0])
    if ras is None:
        return "page not rastered"
    cx, cy, w, h = xy
    x1 = int(cx - w / 2 - 0.2 * sp); x0 = int(x1 - 5 * sp); y0 = int(cy - 3.5 * sp); y1 = int(cy + 3.5 * sp)
    win = np.asarray(ras[max(0, y0):y1, max(0, x0):x1]).astype(bool).copy()
    wide = np.asarray(ras[max(0, y0):y1, max(0, int(cx - 12 * sp)):int(cx + 12 * sp)]).mean(axis=1)
    win[wide > 0.5, :] = False
    lab, n = ndimage.label(win)
    best = None
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        comp = lab[sl] == i
        thick = comp.sum() / max(1, ww)
        if ww >= 1.0 * sp and 0.2 * sp <= hh <= 1.6 * sp and thick <= 0.35 * sp and (x1 - x0) - sl[1].stop <= 1.5 * sp + 0.2 * sp:
            best = dict(w_sp=round(ww / sp, 2), h_sp=round(hh / sp, 2), thick_sp=round(thick / sp, 2))
    return best

# ---- per break, per staff
rows = []
for ps in systems:
    nx = next_system(ps)
    staffs_a = sorted(k for k in staff_part if k[:2] == ps)
    for st in staffs_a:
        part = staff_part[st]
        nb = [k for k in staff_of_part_on(part, nx)] if nx else []
        tc = truth_cross(st)
        name = names.get(st)
        stb = None
        if nx:
            same_name = [k for k in names if k[:2] == nx and names[k] == name and name]
            stb = same_name[0] if same_name else (nb[0] if nb else None)
        ta = truth_arrive(stb) if stb else None
        lv = [e for e in edges if e["side"] == "right" and e["staff"] == st]
        ar = [e for e in edges if e["side"] == "left" and stb and e["staff"] == stb]
        lasts = last_notes(part, ps)
        firsts = first_notes(part, nx) if nx else []
        if not (lv or ar or (tc and (tc["ties"] or tc["slurs"]))):
            continue
        rec = dict(break_=[ps, nx], staff=st, name=name, staff_next=stb, truth_cross=tc, truth_arrive=ta,
                   last_notes=[(n["rg"], n["pitch"], n["voice"], n["tied"], n["slur"]) for n in lasts],
                   first_notes=[(n["rg"], n["pitch"], n["voice"], n["tied"], n["slur"]) for n in firsts],
                   leaving=[], arriving=[(e["row"], e["head"]) for e in ar])
        for e in lv:
            n = notes.get(e["head"])
            g = dict(row=e["row"], head=e["head"], in_file=n is not None)
            if n is not None:
                g["pitch"] = n["pitch"]
                g["is_last"] = n["rg"] in [x["rg"] for x in lasts]
                same_chord = [x for x in part_notes[part] if x["cell"] == n["cell"] and x["on"] == n["on"] and x["voice"] == n["voice"]]
                fv = [x for x in firsts if x["voice"] == n["voice"]] or firsts
                tgt = same_rank(n, same_chord, fv)
                if tgt is not None:
                    g["target"] = tgt["rg"]; g["target_pitch"] = tgt["pitch"]
                    g["rule_kind"] = "tie" if tgt["midi"] == n["midi"] else "slur"
                    g["pickup_piece"] = [a for a in rec["arriving"] if a[1] == tgt["rg"]]
                    g["pickup_piece_other"] = [a for a in rec["arriving"] if a[1] != tgt["rg"]]
                    g["pickup_ink"] = pickup_ink(tgt, e["sp"] or 15.0) if not g["pickup_piece"] else "traced"
                    # today's file
                    g["file_now"] = arc_from.get(n["rg"], [])
                    g["file_now_right"] = any(k == g["rule_kind"] and to == tgt["rg"] for k, to in g["file_now"])
                # his truth
                if tc:
                    tie_t = n["pitch"] in tc["ties"] and n["cell"][3] == tc["last_cell"]
                    slur_t = tc["slurs"] > 0
                    g["truth"] = ("tie" if tie_t else "slur" if slur_t else "tie at another pitch (note read wrong?)" if tc["ties"] else "none") if (tc["judged_t"] and tc["judged_s"]) else (
                        "tie" if tie_t else "slur?" if slur_t else "unjudged")
                    if tie_t and g.get("target_pitch"):
                        g["truth_target_ok"] = g["target_pitch"] == n["pitch"] and g["target_pitch"] in (ta or {}).get("first_pitches", [])
                    elif slur_t and ta:
                        g["truth_target_ok"] = bool([s for s in ta["stops"] if s[0] == ta["first_cell"] and (s[1] or 0) == 0])
                        g["truth_slur_stops"] = ta["stops"]
            rec["leaving"].append(g)
        rec["arriving_eval"] = []
        lv_heads = {g.get("target") for g in rec["leaving"]}
        for row_, hk in rec["arriving"]:
            n = notes.get(hk)
            a = dict(row=row_, head=hk, in_file=n is not None, has_leaving_partner=bool(lv))
            if n is not None and not lv and lasts:
                same_chord = [x for x in part_notes[n["part"]] if x["cell"] == n["cell"] and x["on"] == n["on"] and x["voice"] == n["voice"]]
                lv_ = [x for x in lasts if x["voice"] == n["voice"]] or lasts
                src = same_rank(n, same_chord, lv_)
                a.update(pitch=n["pitch"], source=src["rg"], source_pitch=src["pitch"], rule_kind="tie" if src["midi"] == n["midi"] else "slur",
                         file_now=arc_from.get(src["rg"], []), is_first=n["rg"] in [x["rg"] for x in firsts])
                if tc:
                    a["truth"] = ("tie" if (src["pitch"] in tc["ties"]) else "slur" if tc["slurs"] else "tie at another pitch" if tc["ties"] else "none")
                    a["truth_slur_from"] = tc["slur_from"]; a["source_cell_on"] = (src["cell"][3], src["on"])
                    a["truth_stops"] = (ta or {}).get("stops"); a["arrive_cell_on"] = (n["cell"][3], n["on"])
            rec["arriving_eval"].append(a)
        rows.append(rec)
json.dump(dict(rows=rows, open_edges=open_edges), open(OUT, "w"), indent=1, default=str)
for r in rows:
    print(r["break_"], r["staff"], r["name"], "->", r["staff_next"], "truth ties", r["truth_cross"] and r["truth_cross"]["ties"],
          "slurs", r["truth_cross"] and r["truth_cross"]["slurs"], "judged", r["truth_cross"] and (r["truth_cross"]["judged_t"], r["truth_cross"]["judged_s"]))
    print("    last", [(x[0], x[1], x[3], x[4]) for x in r["last_notes"]])
    print("    first", [(x[0], x[1], x[3], x[4]) for x in r["first_notes"]])
    print("    arriving pieces", r["arriving"])
    for a in r.get("arriving_eval", []):
        print("    ARRIVE", a)
    for g in r["leaving"]:
        print("    LEAVE", {k: g.get(k) for k in ("row", "head", "in_file", "pitch", "is_last", "target", "target_pitch", "rule_kind", "truth", "truth_target_ok", "pickup_piece", "pickup_ink", "file_now", "file_now_right")})
