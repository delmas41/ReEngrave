"""L2631 STEP 0 (read-only): every notehead of his truth that stands beyond its OWN staff (by his pitch and the staff's clef), and
what today's written file has for it -- right, one place off, further off, unwritten. The scorer's own pairing of his note to
ours is used (score.new.pN.json, kind 'pitch', paired by place); each paired note is joined to the written host (box) by bar cell,
onset and written pitch. The staff's clef is read as the commonest (written pitch + box place) of the staff's IN-staff heads (ours;
a clef change inside a staff on one page is flagged). usage: s0.py fs|bra|nov"""
import json, sys, os, re, collections
from fractions import Fraction
S = "/private/tmp/claude-501/s/939606582134/scratchpad"; L = S + "/l2631"
R = os.path.expanduser("~/Desktop/ReEngrave-measure-raw-1223/report")
PL = sys.argv[1]
ST = "CDEFGAB"
if PL == "fs":
    PAGES = (1, 2, 3, 5, 7, 8, 9); SYM = R + "/truth/new/fs.whole.off.symbols.json"
    SCORE = lambda p: R + f"/truth/score.new.p{p}.json"
    PF = {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}
elif PL == "bra":
    PAGES = (1, 4); SYM = R + "/brahms/truth/new/whole.symbols.json"
    SCORE = lambda p: R + f"/brahms/truth/score.new.p{p}.json"
    PF = {1: "br014", 4: "br014"}
else:
    PAGES = (4, 5); SYM = S + "/l2624/r4/g/nov.off.symbols.json"; SCORE = None; PF = {4: "nov", 5: "nov"}

def dia_host(s):   # 'G6', 'B-15', 'F15'
    m = re.fullmatch(r"([A-G])(-?[12])?(\d)", s or "")
    return int(m.group(3)) * 7 + ST.index(m.group(1)) if m else None
def dia_score(s):  # 'Eb5', 'C#6', 'D6', 'Bbb4'
    m = re.fullmatch(r"([A-G])([#bnx]*)(-?\d)", s or "")
    return int(m.group(3)) * 7 + ST.index(m.group(1)) if m else None

pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
def staff_rec(p, sy, sf):
    return pf[PF[p]]["pages"][str(p)]["staves"].get(f"staff/{p}/{sy}/{sf}")
def box_pos(box, lines):
    """the box centre in steps below the top line (0 top line, 8 bottom line), lines taken straight -- used ONLY to name the
    staff's clef from in-staff heads and to flag a doubtful pairing; never as a witness of a far head's place"""
    sp = (lines[-1] - lines[0]) / 4.0
    return ((box[1] + box[3]) / 2.0 - lines[0]) / (sp / 2.0)

hosts = [h for h in json.load(open(SYM))["hosts"] if h["kind"] == "note" and h.get("rg") and h["page"] in PAGES]
# THE CLEF: the written file's own clef in force at each written note (our musicxml, by the note's glyph id); a truth note we did not
# write takes the clef of a written note in its bar, else on its staff. (Our clef; where it is wrong the pitch is wrong at any place.)
import xml.etree.ElementTree as ET
BASE = {"G": 32, "F": 24, "C": 28}
clef_rg = {}
for part in ET.parse(SYM.replace(".symbols.json", ".musicxml")).getroot().findall("part"):
    cur = None
    for m in part.findall("measure"):
        for el in m.iter():
            if el.tag == "clef" and el.findtext("sign") in BASE:
                cur = BASE[el.findtext("sign")] + 2 * (5 - int(el.findtext("line") or 0))
            elif el.tag == "note" and el.get("rg"):
                clef_rg[el.get("rg")] = cur
# clef per head: the last printed clef (detector box) on its staff to its left; a C clef's line read from where its box stands. The
# commonest (written pitch + box place) of the in-staff heads under the same clef is kept beside it as a check; where the two
# disagree the head is flagged and left out of the counts (ours).
CLEF_TOP = {"clefG": 38, "clefF": 26}
clefs = collections.defaultdict(list)
for k in PF.values():
    for p, v in pf[k]["pages"].items():
        if p == "document" or int(p) not in PAGES: continue
        for c in v["clefs"]:
            g = c["g"].split("/"); key = (int(g[1]), int(g[2]), int(g[3])); st = staff_rec(*key)
            if not st or not c["box"] or c["cls"] not in ("clefG", "clefF", "clefCAlto", "clefCTenor"): continue
            if c["cls"].startswith("clefC"):
                pos = box_pos(c["box"], st["staff_lines"]); top = 32 if abs(pos - 4) < abs(pos - 2) else 30
            else: top = CLEF_TOP[c["cls"]]
            xc = (c["box"][0] + c["box"][2]) / 2
            if all(abs(xc - x) > 40 for x, _ in clefs[key]): clefs[key].append((xc, top))
for v in clefs.values(): v.sort()
def seg(key, x):
    cs = clefs.get(key) or []
    if not cs: return None, None
    i = max([j for j, (xc, _) in enumerate(cs) if xc < x] or [0]); return i, cs[i][1]
cl = collections.defaultdict(collections.Counter)
for h in hosts:
    k = h["rg"].split("/"); p, sy, sf = int(k[1]), int(k[2]), int(k[3])
    st = staff_rec(p, sy, sf); d = dia_host(h["pitch"])
    if not st or d is None: continue
    pos = box_pos(h["box"], st["staff_lines"]); i, _ = seg((p, sy, sf), (h["box"][0] + h["box"][2]) / 2)
    if -0.6 <= pos <= 8.6 and abs(pos - round(pos)) < 0.3: cl[(p, sy, sf, i)][d + int(round(pos))] += 1
inst = collections.defaultdict(list)   # in-staff heads per staff: (x, D_top implied by our written pitch and the box)
for h in hosts:
    k = h["rg"].split("/"); p, sy, sf = int(k[1]), int(k[2]), int(k[3])
    st = staff_rec(p, sy, sf); d = dia_host(h["pitch"])
    if not st or d is None: continue
    pos = box_pos(h["box"], st["staff_lines"])
    if -0.6 <= pos <= 8.6 and abs(pos - round(pos)) < 0.3: inst[(p, sy, sf)].append(((h["box"][0] + h["box"][2]) / 2, d + int(round(pos))))
def clef_at_old(key, x):
    """the clef at x: the commonest top-line pitch implied by the 9 nearest in-staff heads of the same staff (ours: our written
    pitches there are right about 95% of the time); the detector's clef box to the left is kept beside it as a check"""
    i, top = seg(key, x)
    near = sorted(inst.get(key, []), key=lambda t: abs(t[0] - x))[:9]
    if len(near) < 3: return top, None
    c = collections.Counter(v for _, v in near); v, n = c.most_common(1)[0]
    return v, (top if n / len(near) >= 0.6 else "split")
clef = {}; clef_doubt = {}
by_staff = collections.defaultdict(list)
for h in hosts:
    k = h["rg"].split("/"); by_staff[(int(k[1]), int(k[2]), int(k[3]))].append(h)
def clef_of(p, sy, sf, ce, rg=None):
    if rg and clef_rg.get(rg) is not None: return clef_rg[rg], "note"
    hs = [h for h in by_staff.get((p, sy, sf), []) if clef_rg.get(h["rg"]) is not None]
    if not hs: return None, None
    h = min(hs, key=lambda h: abs(int(h["rg"].split("/")[4]) - ce))
    return clef_rg[h["rg"]], ("bar" if int(h["rg"].split("/")[4]) == ce else "staff")
by_cell = collections.defaultdict(list)
for h in hosts:
    k = h["rg"].split("/"); by_cell[(int(k[1]), int(k[2]), int(k[3]), int(k[4]))].append(h)

rows = []
if SCORE is None:   # third publisher: no truth -- every written head beyond its staff by OUR written pitch
    for h in hosts:
        k = h["rg"].split("/"); p, sy, sf = int(k[1]), int(k[2]), int(k[3]); st = staff_rec(p, sy, sf)
        top, mode = clef_of(p, sy, sf, int(k[4]), h["rg"])
        if not st or top is None: continue
        d = dia_host(h["pitch"]); pos = top - d
        if pos <= -2 or pos >= 10:
            rows.append(dict(page=p, sys=sy, staff=sf, cell=int(k[4]), rg=h["rg"], box=h["box"], type=h["type"], chord=h["chord"],
                             ours_pos=pos, ours=h["pitch"], side="above" if pos < 0 else "below", lab="nov", where=f"{h['part']} m{h['measure']}",
                             clef_used=top, clef_from=mode))
else:
    for p in PAGES:
        d = json.load(open(SCORE(p)))
        for it in d["items"]:
            if it["kind"] != "pitch": continue
            sy, sf, ce = it["system"], it["staff"], it["cell"]
            hd = dia_score(it["truth"])
            if hd is None: continue
            gd0 = dia_score(it["got"]) if it["got"] else None
            rg0 = None
            if gd0 is not None:
                cc = [h for h in by_cell.get((p, sy, sf, ce), []) if abs(float(Fraction(h["onset"])) - float(it["t"])) < 1e-6 and dia_host(h["pitch"]) == gd0]
                if cc: rg0 = cc[0]["rg"]
            top, mode = clef_of(p, sy, sf, ce, rg0)
            if top is None: continue
            hpos = top - hd
            if -1 < hpos < 9: continue
            cls = "first_space" if hpos in (-1, 9) else "ledger"
            gd = dia_score(it["got"]) if it["got"] else None
            if gd is None: lab = "unwritten"
            elif gd == hd: lab = "right"
            elif abs(gd - hd) == 1: lab = "one_off"
            else: lab = "further"
            r = dict(page=p, sys=sy, staff=sf, cell=ce, t=it["t"], his=it["truth"], got=it["got"], verdict=it["verdict"], flag=it["flag"],
                     his_pos=hpos, cls=cls, side="above" if hpos < 0 else "below", lab=lab, where=it["where"], loss=it.get("loss"),
                     clef_used=top, clef_from=mode)
            if gd is not None:
                cand = [h for h in by_cell.get((p, sy, sf, ce), []) if abs(float(Fraction(h["onset"])) - float(it["t"])) < 1e-6 and dia_host(h["pitch"]) == gd]
                r["n_hosts"] = len(cand)
                if cand:
                    st = staff_rec(p, sy, sf)
                    # twins: the host whose box stands nearest our written place
                    h = min(cand, key=lambda h: abs(box_pos(h["box"], st["staff_lines"]) - (top - gd)))
                    bp = box_pos(h["box"], st["staff_lines"])
                    r.update(rg=h["rg"], box=h["box"], type=h["type"], chord=h["chord"], blue=h.get("blue"), ours_pos=top - gd,
                             box_pos=round(bp, 2), pair_doubt=abs(bp - (top - gd)) > 1.25)
            rows.append(r)
json.dump(dict(rows=rows), open(f"{L}/cases.{PL}.json", "w"))
c = collections.Counter((r["cls"] if "cls" in r else "nov", r["lab"]) for r in rows); print(PL, len(rows), sorted(c.items()))
print("clef from:", collections.Counter(r.get("clef_from") for r in rows))
print("pair doubt:", sum(1 for r in rows if r.get("pair_doubt")), "no host:", sum(1 for r in rows if r.get("got") and not r.get("rg")))
