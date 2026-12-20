"""2.595 r1 C, IDEA 1 (the owner's, an idea): an arc whose kind we cannot read is still SHOWN between its two notes, and tie-or-slur decided later.

    python3 idea1.py PLATE PAGES FILE.musicxml PROBE.json STEMS.json [OUT.json]

Over every standing page-ink run on his pages that is NOT written today (abstained), witnessed by a detector box or not:
  both ends at notes the file writes (kind unread)      -> drawable now between two written notes, kind undecided
  one end at a written note, the other end's ink meets a stem whose note the file writes (stems.py, 1.0 space) -> drawable with IDEA 2
  one end only / none / an edge piece
For the drawable ones: his truth's kind at those two notes (tie / slur / both printed / none), and what each LATER decider would say:
  PITCH   the two written pitches (same -> tie, else slur), as the file writes them today (plain or blue)
  STEP    the two heads' own local positions (the binder's `local_positions`, staff spaces, measured on the ink): equal step -> tie
  STACK   another arc (written or not) between the same two notes: of two, the nearer the heads is the tie (page-facts)"""
import json, sys, os, collections, re
sys.path.insert(0, os.getcwd())
import xml.etree.ElementTree as ET
from tools.omr.staged import bar_truth as BT
PL, PAGES, XML, PROBE, STEMS = sys.argv[1], {int(x) for x in sys.argv[2].split(",")}, sys.argv[3], sys.argv[4], sys.argv[5]
OUT = sys.argv[6] if len(sys.argv) > 6 else None
P = json.load(open(PROBE))
SR = json.load(open(STEMS))
stem_at = {(r["page"], r["ord"], r["side"]): r for r in SR}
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
                note_of[el.get("rg")] = dict(cell=c, t=round(on, 3), pitch=BT.pname(p.findtext("step"), int(p.findtext("octave")), int(float(p.findtext("alter") or 0))),
                                             blue=bool(el.get("color")), tie=[x.get("type") for x in el.findall("tie")],
                                             slur=[x.get("type") for x in el.findall("notations/slur")])
            if not chord:
                last_on[v] = vt.get(v, 0.0)
                vt[v] = vt.get(v, 0.0) + q
# his kinds at a start note: tie (with its pitch) / slur
T = BT.load_truth(PL)
his = collections.defaultdict(set)
answered = set()
for (pl, pg), bars in T.items():
    if pg not in PAGES:
        continue
    for b in bars:
        p = b["place"]
        cell = (pg, p["system"], p["staff"], p["cell"])
        if "marks" not in (b.get("kinds_complete") or []):
            continue
        answered.add(cell)
        try:
            vs = BT.parse_bar(b.get("events") or "")
        except Exception:
            continue
        for v in vs:
            t = 0.0
            for e in v:
                for pp in e.get("pitches") or ():
                    if pp.get("tie"):
                        his[cell + (round(t, 3),)].add("tie:" + BT.pname(pp["step"], pp["octave"], pp["alter"]))
                t += e.get("dur_q") or 0.0
        for tok, t in BT.parse_marks(b.get("marks") or ""):
            for nm in BT.canon([tok]):
                if nm == "slur-start" and t is not None:
                    his[cell + (round(t, 3),)].add("slur")
def his_kind(start_key):
    n = note_of.get(start_key)
    if n is None or n["cell"] not in answered:
        return None
    ks = his.get(n["cell"] + (n["t"],), set())
    tie = any(k == "tie:" + n["pitch"] for k in ks) or any(k.startswith("tie:") for k in ks)
    sl = "slur" in ks
    return "both" if tie and sl else "tie" if tie else "slur" if sl else "none"
calls_by = collections.defaultdict(list)
for c in P["calls"]:
    calls_by[c["ord"]].append(c)
out = []
for r in P["runs"]:
    pg = int(r["page"].split("/")[1])
    if pg not in PAGES or r.get("status") == "written":
        continue
    L, R = r.get("left") or {}, r.get("right") or {}
    lk = L.get("head") or r.get("start"); rk = R.get("head") or r.get("stop")
    if r.get("kind_unread") and r.get("start") and r.get("stop"):
        lk, rk = r["start"], r["stop"]
    lw, rw = lk in note_of, rk in note_of
    ext = {}
    for s_, k, w in (("left", lk, lw), ("right", rk, rw)):
        if not w:
            sr = stem_at.get((pg, r.get("ordinal"), s_))
            if sr and sr.get("stem_pick") in note_of:
                ext[s_] = sr["stem_pick"]
    if L.get("edge") or R.get("edge"):
        cat = "edge piece"
    elif lw and rw:
        cat = "both ends at written notes"
    elif (lw or "left" in ext) and (rw or "right" in ext):
        cat = "both, one by its stem (IDEA 2)"
    elif lw or rw:
        cat = "one end only"
    else:
        cat = "no end at a written note"
    a = lk if lw else ext.get("left"); b = rk if rw else ext.get("right")
    row = dict(page=pg, ord=r.get("ordinal"), row=r.get("row"), why=r.get("why"), witnessed=bool(r.get("witnesses")), cat=cat, start=a, stop=b)
    if a and b and cat.startswith("both"):
        na, nb = note_of[a], note_of[b]
        row["truth"] = his_kind(a)
        row["pitch_says"] = "tie" if na["pitch"] == nb["pitch"] else "slur"
        row["pitch_blue"] = na["blue"] or nb["blue"]
        lp = r.get("local_positions")
        row["step_says"] = (None if not lp else "tie" if abs(lp[0] - lp[1]) < 0.25 else "slur")
        row["local_dy"] = (round(abs(lp[0] - lp[1]) / 2.0, 3) if lp else None)
        row["file_has"] = ("tie" if "start" in na["tie"] else "") + ("slur" if "start" in na["slur"] else "")
    out.append(row)
C = collections.Counter((x["cat"], x["witnessed"]) for x in out)
print("%s pages %s: runs not written today %d" % (PL, sorted(PAGES), len(out)))
for k, v in sorted(C.items()):
    print("  %-36s witnessed=%-5s %d" % (k[0], k[1], v))
dr = [x for x in out if x["cat"].startswith("both")]
print("  drawable (both ends at written notes): %d; his truth there: %s" % (len(dr), dict(collections.Counter(x.get("truth") for x in dr))))
for dec in ("pitch_says", "step_says"):
    j = [x for x in dr if x.get("truth") in ("tie", "slur") and x.get(dec)]
    print("  %-10s settles %d of %d judged: right %d, wrong %d (blue pitch in %d)" % (dec.split("_")[0].upper(), len(j), sum(1 for x in dr if x.get("truth") in ("tie", "slur")),
          sum(1 for x in j if x[dec] == x["truth"]), sum(1 for x in j if x[dec] != x["truth"]), sum(1 for x in j if x.get("pitch_blue"))))
print("  file already writes an arc at the start note of a drawable one: %d" % sum(1 for x in dr if x.get("file_has")))
for x in dr:
    print("    p%d ord %s %-34s truth=%-5s pitch=%-4s%s step=%s dy=%s file=%s" % (x["page"], x["ord"], str(x["why"])[:34], x.get("truth"), x.get("pitch_says"), "(blue)" if x.get("pitch_blue") else "", x.get("step_says"), x.get("local_dy"), x.get("file_has")))
if OUT:
    json.dump(out, open(OUT, "w"), default=str)
