"""2.595 r1 B: follow every tie and slur of the owner's that is not right (and every one written where he printed none) back into the record.

    python3 trace.py PLATE FILE.musicxml PROBE.json ITEMS_p*.json... > OUT.txt   (also OUT json: env TRACE_JSON)

For each item: the written note at his place (its glyph key, from the file's `rg`), the page-ink runs (`page_arc_binding`, standing verdicts)
whose left end is at that note or in that bar on that staff, each run's status / why / end states, and the detector arc boxes in the bar
(`tie`/`slur` glyph boxes) and whether any run's witnesses name them (traced) or not."""
import json, os, sys, collections, re
sys.path.insert(0, os.getcwd())
import xml.etree.ElementTree as ET
from tools.omr.staged import bar_truth as BT
PL, XML, PROBE = sys.argv[1:4]
ITEMS = sys.argv[4:]
P = json.load(open(PROBE))
root = ET.fromstring(open(XML).read())

# --- the written notes: (cell, t, pitch) -> rg, with tie/slur ends -------------------------------------------------------------
notes = collections.defaultdict(list)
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
            if el.tag != "note":
                continue
            v = el.findtext("voice") or "1"
            chord = el.find("chord") is not None
            r = el.find("rest")
            q = 0.0 if (r is not None and r.get("measure") == "yes") else (BT._type_q(el.findtext("type") or "", len(el.findall("dot"))) or 0.0)
            if el.get("print-object") == "no" and not chord:
                q = q or (float(el.findtext("duration")) / div if div and el.findtext("duration") else 0.0)
            on = last_on.get(v, vt.get(v, 0.0)) if (chord and v in last_on) else vt.get(v, 0.0)
            p = el.find("pitch")
            c = BT.cell_of_rg(el.get("rg"))
            if p is not None and c:
                pn = BT.pname(p.findtext("step"), int(p.findtext("octave")), int(float(p.findtext("alter") or 0)))
                notes[c].append(dict(t=round(on, 4), pitch=pn, rg=el.get("rg"), color=el.get("color"),
                                     tie=[t.get("type") for t in el.findall("tie")], slur=[s.get("type") for s in el.findall("notations/slur")],
                                     words=None))
            if not chord:
                last_on[v] = vt.get(v, 0.0)
                vt[v] = vt.get(v, 0.0) + q

def note_at(cell, t, pitch=None):
    c = [n for n in notes.get(cell, ()) if abs(n["t"] - t) < 1e-3 and (pitch is None or n["pitch"] == pitch)]
    return c

# --- runs, rows, boxes -------------------------------------------------------------------------------------------------------------
runs = P["runs"]
rows = P["rows"]
def keys_of(e):
    out = []
    if not isinstance(e, dict):
        return out
    if e.get("head"):
        out.append(e["head"])
    st = list(e.get("candidates") or [])
    while st:
        c = st.pop(0)
        if isinstance(c, list):
            st[0:0] = c
        elif isinstance(c, str) and c.startswith("glyph/"):
            out.append(c)
    return out
def cell_of(k):
    m = re.match(r"glyph/(\d+)/(\d+)/(\d+)/(\d+)/", k or "")
    return tuple(int(x) for x in m.groups()) if m else None
def state(e):
    if not isinstance(e, dict):
        return "?"
    if e.get("head"):
        extra = [k for k in ("at_its_stem", "by_ink", "lands_on", "chord_by_side", "ink_ends_on") if e.get(k)]
        return "bound" + ("(" + ",".join(extra) + ")" if extra else "")
    if e.get("edge"):
        return "edge"
    return "unbound:" + str(e.get("unbound"))
# glyph boxes: x span of each cell from the arc boxes + the binder's heads (page px)
cellx = collections.defaultdict(list)
for c in P["calls"]:
    for h in c["heads"]:
        if not h["tip"]:
            cc = cell_of(h["key"])
            if cc:
                cellx[cc].append(h["cx"])
for b in P["arcbox"]:
    cc = cell_of(b["key"])
    if cc and b.get("page_bbox"):
        cellx[cc].extend([b["page_bbox"][0], b["page_bbox"][2]])
witnessed = collections.Counter(w for r in runs for w in (r.get("witnesses") or ()))
boxes_by_cell = collections.defaultdict(list)
for b in P["arcbox"]:
    boxes_by_cell[cell_of(b["key"])].append(b)

def runs_from(cell, rg):
    """Runs whose LEFT end is at the note `rg`, or names a key of this cell, or (no key) stands in this cell's x span on this staff."""
    pg, sy, stf, ce = cell
    home = "staff/%d/%d/%d" % (pg, sy, stf)
    xs = cellx.get(cell) or []
    out = []
    for r in runs:
        if r.get("home") != home and not any(cell_of(k) and cell_of(k)[:3] == cell[:3] for k in keys_of(r.get("left"))):
            continue
        lk = keys_of(r.get("left"))
        how = None
        if rg and rg in lk:
            how = "at the note"
        elif any(cell_of(k) == cell for k in lk):
            how = "in the bar"
        else:
            row = rows.get(r.get("row")) or {}
            e = row.get("ends")
            if e and xs and min(xs) - 10 <= float(e[0][0]) <= max(xs) + 10:
                how = "x in the bar"
        if how:
            out.append((how, r))
    order = {"at the note": 0, "in the bar": 1, "x in the bar": 2}
    return sorted(out, key=lambda t: order[t[0]])

OUTJ = []
for f in ITEMS:
    for it in json.load(open(f)):
        if it["cls"].startswith("right"):
            continue
        cell = (it["page"], it["system"], it["staff"], it["cell"])
        pitch = it["sub"].split()[-1] if it["kind"] == "tie" else None
        if it["kind"] == "slur" and it["cls"] == "extra" and it.get("wends"):
            cell = tuple(it["wends"][0]["cell"]); t = it["wends"][0]["t"]; pitch = it["wends"][0].get("pitch")
        else:
            t = it["t"]
        ns = note_at(cell, t, pitch) or note_at(cell, t)
        rg = ns[0]["rg"] if ns else None
        rs = runs_from(cell, rg)
        bx = boxes_by_cell.get(cell, [])
        rec = dict(page=it["page"], where=it["where"], kind=it["kind"], cls=it["cls"], how=it["how"], sub=it["sub"], loss=it.get("loss"),
                   note=(ns[0] if ns else None),
                   runs=[dict(how=h, row=r.get("row"), status=r.get("status"), why=r.get("why"), kind=r.get("kind"), kind_unread=r.get("kind_unread"),
                              left=state(r.get("left")), right=state(r.get("right")), start=r.get("start"), stop=r.get("stop"),
                              wit=len(r.get("witnesses") or ())) for h, r in rs[:4]],
                   boxes=[dict(key=b["key"], cls=b["cls"], traced=witnessed[b["key"]] > 0, kind=P["arc_kind"].get(b["key"])) for b in bx])
        OUTJ.append(rec)
        print("%s p%d %-5s %-22s %-12s %-20s %-30s loss=%s" % (PL, it["page"], it["kind"], it["cls"][:22], it["how"], it["where"], it["sub"][:30], it.get("loss")))
        print("    note: %s" % (("%s %s tie=%s slur=%s %s" % (ns[0]["rg"], ns[0]["pitch"], ns[0]["tie"], ns[0]["slur"], ns[0]["color"] or "")) if ns else "NOT WRITTEN at %s" % t))
        for x in rec["runs"]:
            print("    run %-11s %s %-9s why=%-34s kind=%s%s L=%s R=%s" % (x["how"], x["row"], x["status"], str(x["why"])[:34], x["kind"], " KIND_UNREAD" if x["kind_unread"] else "", x["left"], x["right"]))
        if not rec["runs"]:
            print("    run: NONE starts here")
        print("    boxes in bar: %s" % (", ".join("%s%s%s" % (b["cls"], "" if b["traced"] else "(untraced)", ":" + str(b["kind"][1]) if b["kind"] else "") for b in rec["boxes"]) or "none"))
if os.environ.get("TRACE_JSON"):
    json.dump(OUTJ, open(os.environ["TRACE_JSON"], "w"), default=str)
