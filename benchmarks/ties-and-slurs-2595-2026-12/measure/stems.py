"""2.595 r1 C, IDEA 2 (the owner's, an idea): an arc anchored to its notes' STEMS in place of the heads.

    python3 stems.py PLATE PAGES FILE.musicxml PROBE.json [REACH_SP=1.0] [OUT.json]

For every arc END of every standing page-ink run on his pages: the head the binder bound (or none), and the STEM whose INK the end meets:
the stem boxes the binder's caller put in page pixels (`arc_claim.stem_tips` input: CV stems + detector stem boxes), the gap from the
end's last traced ink points (the end and up to 4 points inward) to the stem box, in staff spaces of the run; the nearest within REACH
(2.338 / 2.594's 1.0 space) answers, two within 0.25 space of each other -> "two stems". The heads ON that stem are those whose box
touches it (stem_tips' own rule). A note is RIGHT for an end when his bar truth has an arc end of that side at that note's bar and
beat (a slur start/stop; a tie start, or the next onset after a tie in his voice for a stop). Judged only where the bar is his.
NOTE: the stem box is a detector or CV box; "meets its ink" here is the gap to that box -- a box-edge proxy for the stem's ink (the
stem's box is one stroke wide, so the two differ by the box's padding only). Said so in the report."""
import json, sys, os, collections, math, re
sys.path.insert(0, os.getcwd())
import xml.etree.ElementTree as ET
from tools.omr.staged import bar_truth as BT
PL, PAGES, XML, PROBE = sys.argv[1], {int(x) for x in sys.argv[2].split(",")}, sys.argv[3], sys.argv[4]
REACH = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
OUT = sys.argv[6] if len(sys.argv) > 6 else None
P = json.load(open(PROBE))

# written notes by rg
note_of = {}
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
                note_of[el.get("rg")] = (c, round(on, 3), BT.pname(p.findtext("step"), int(p.findtext("octave")), int(float(p.findtext("alter") or 0))))
            if not chord:
                last_on[v] = vt.get(v, 0.0)
                vt[v] = vt.get(v, 0.0) + q

# his arc ends: (cell, t) -> {"start", "stop"}
T = BT.load_truth(PL)
ends = collections.defaultdict(set)
answered = set()
for (pl, pg), bars in T.items():
    if pg not in PAGES:
        continue
    by_staff = collections.defaultdict(dict)
    for b in bars:
        p = b["place"]
        by_staff[(pg, p["system"], p["staff"])][p["cell"]] = b
    for (pg_, sy, st), cells in by_staff.items():
        for ce, b in cells.items():
            cell = (pg_, sy, st, ce)
            if "marks" not in (b.get("kinds_complete") or []):
                continue
            answered.add(cell)
            try:
                vs = BT.parse_bar(b.get("events") or "")
            except Exception:
                continue
            for v in vs:
                t = 0.0
                for i, e in enumerate(v):
                    if e.get("tie"):
                        ends[cell + (round(t, 3),)].add("start")
                        nt = t + (e.get("dur_q") or 0.0)
                        if i + 1 < len(v):
                            ends[cell + (round(nt, 3),)].add("stop")
                        else:
                            ends[(pg_, sy, st, ce + 1, 0.0)].add("stop")
                    t += e.get("dur_q") or 0.0
            for tok, t in BT.parse_marks(b.get("marks") or ""):
                for nm in BT.canon([tok]):
                    if nm == "slur-start" and t is not None:
                        ends[cell + (round(t, 3),)].add("start")
                    elif nm == "slur-stop" and t is not None:
                        ends[cell + (round(t, 3),)].add("stop")

def right(key, want):
    n = note_of.get(key)
    if n is None:
        return None if key is None else "not in file"
    c, t, _p = n
    if c not in answered:
        return None
    return "right" if want in ends.get(c + (t,), ()) else "wrong"

# stems per staff (page/system/staff), deduplicated
stems = collections.defaultdict(dict)
heads_by_staff = collections.defaultdict(dict)
for s in P["stems"]:
    if not s["heads"]:
        continue
    m = re.match(r"glyph/(\d+)/(\d+)/(\d+)/", s["heads"][0]["key"])
    stf = tuple(int(x) for x in m.groups())
    for h in s["heads"]:
        heads_by_staff[stf][h["key"]] = h
    for b in s["stems"]:
        stems[stf][tuple(round(x, 1) for x in b)] = b

def on_stem(stf, b):
    x0, y0, x1, y1 = b
    scx = (x0 + x1) / 2.0
    return [h for h in heads_by_staff[stf].values() if abs(h["cx"] - scx) <= h["w"] and y0 - h["h"] / 2.0 <= h["cy"] <= y1 + h["h"] / 2.0]

def gap_box(px, py, b):
    x0, y0, x1, y1 = b
    dx = max(x0 - px, 0, px - x1); dy = max(y0 - py, 0, py - y1)
    return math.hypot(dx, dy)

runs_by = {}
for r in P["runs"]:
    runs_by[(r["page"], r.get("ordinal"), str(r.get("x_range")))] = r
res = []
cnt = collections.Counter()
for c in P["calls"]:
    keys = [h["key"] for h in c["heads"] if not h["tip"]]
    if not keys:
        continue
    m = re.match(r"glyph/(\d+)/(\d+)/(\d+)/", keys[0])
    pg = int(m.group(1))
    if pg not in PAGES:
        continue
    sp = c["sp"]
    for side in ("left", "right"):
        e = c["b"].get(side) or {}
        if e.get("edge"):
            continue
        want = "start" if side == "left" else "stop"
        ex, ey = c["ends"][side]
        tr = c["trace_l"][:4] if side == "left" else c["trace_r"][-4:]
        pts = [(ex, ey)] + [tuple(p) for p in tr]
        # staff of the end: the bound head's or the nearest head's
        hk = e.get("head")
        near = min((h for h in c["heads"] if not h["tip"]), key=lambda h: abs(h["cx"] - ex) + abs(h["cy"] - ey))
        stf = tuple(int(x) for x in re.match(r"glyph/(\d+)/(\d+)/(\d+)/", hk or near["key"]).groups())
        cand = sorted(((min(gap_box(px, py, b) for px, py in pts) / sp, b) for b in stems[stf].values()), key=lambda t: t[0])
        cand = [t for t in cand if t[0] <= REACH]
        stem = None
        two = False
        if cand:
            stem = cand[0][1]
            if len(cand) > 1 and cand[1][0] - cand[0][0] < 0.25 and abs((cand[1][1][0] + cand[1][1][2]) - (stem[0] + stem[2])) / 2.0 > 0.5 * sp:
                two = True
        sh = on_stem(stf, stem) if stem else []
        # the stem's note for this end: one head -> it; a chord -> the arc's side picks the outer member (an arc is OVER its notes)
        pick = None
        if len(sh) == 1:
            pick = sh[0]["key"]
        elif len(sh) > 1:
            side_ = c.get("side")
            pick = (min(sh, key=lambda h: h["cy"]) if side_ == "above" else max(sh, key=lambda h: h["cy"]) if side_ == "below" else None)
            pick = pick["key"] if pick else None
        hr = right(hk, want) if hk else None
        # the stem's EVENT is right if any head on it is at a right (cell, t)
        sev = None
        if sh:
            rs = [right(h["key"], want) for h in sh]
            sev = "right" if "right" in rs else ("wrong" if "wrong" in rs else ("not in file" if "not in file" in rs else None))
        row = dict(page=pg, ord=c["ord"], side=side, arc_side=c.get("side"), head=hk, head_state=("bound" if hk else "unbound:%s" % e.get("unbound")),
                   head_right=hr, stem=stem, stem_gap=(round(cand[0][0], 2) if cand else None), two_stems=two, stem_heads=[h["key"] for h in sh],
                   stem_event_right=sev, stem_pick=pick, stem_pick_right=(right(pick, want) if pick else None))
        res.append(row)
# one row per (page, ord, side): the binder may be called more than once per run (pieces); keep the last
last = {}
for r in res:
    last[(r["page"], r["ord"], r["side"], r["head"])] = r
rows = list(last.values())
def bucket(r):
    if r["stem"] is None:
        return "no stem within reach" + (" (head right)" if r["head_right"] == "right" else " (head wrong)" if r["head_right"] == "wrong" else " (no head)" if not r["head"] else " (head not judged)")
    if not r["stem_heads"]:
        return "stem with NO head on it" + (" (head right)" if r["head_right"] == "right" else " (no head)" if not r["head"] else "")
    if r["stem_event_right"] is None and r["head_right"] is None:
        return "not judged (bar not his)"
    h, s = r["head_right"], r["stem_event_right"]
    if h == "right" and s == "right":
        return "head and stem both right"
    if h != "right" and s == "right":
        return "ONLY THE STEM right (gain)" + (" [head unbound]" if not r["head"] else " [head wrong]")
    if h == "right" and s != "right":
        return "stem WRONG where head right (cost)"
    return "neither right"
B = collections.Counter(bucket(r) for r in rows)
print("%s pages %s reach %.2f sp: %d ends" % (PL, sorted(PAGES), REACH, len(rows)))
for k, v in sorted(B.items(), key=lambda kv: -kv[1]):
    print("  %-50s %d" % (k, v))
chord = [r for r in rows if len(r["stem_heads"]) > 1]
print("  ends at a stem shared by a chord: %d; the arc's side picks the right member's event %d, wrong %d, no side %d" % (
    len(chord), sum(1 for r in chord if r["stem_pick_right"] == "right"), sum(1 for r in chord if r["stem_pick_right"] == "wrong"),
    sum(1 for r in chord if r["stem_pick"] is None)))
print("  two stems within 0.25 sp of each other at the end: %d" % sum(1 for r in rows if r["two_stems"]))
if OUT:
    json.dump(rows, open(OUT, "w"), default=str)
