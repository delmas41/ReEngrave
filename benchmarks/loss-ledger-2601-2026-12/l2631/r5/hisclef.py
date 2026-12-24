"""L2631 r5 STEP 1 -- THE COMPARISON: his pitch is turned into a staff place under the clef that note is written in ON HIS PAGE,
note by note. Read-only.

The clef in force at one of his notes = the clef printed at the start of that staff on this system (the page's own clef, the one
his tiles showed him beside every bar: read here from the detector's leftmost clef on that staff, our written file's clef at the
staff's first written note kept beside it as a check), changed by HIS clef marks (clef-bass@t, clef-tenor@t, ...) in his bars of
that staff on this system, in bar order, a mark at beat t governing every note of that bar from beat t on and every later bar.
(Before round 5 the comparison used OUR written file's clef at the note paired to his -- Bassoon 281's two notes on one stem got two
clefs that way.)

usage: hisclef.py fs|bra|nov   -> writes r5/hisclef.{PL}.json  {key: top}  and prints what moves"""
import json, sys, os, re, collections
import xml.etree.ElementTree as ET
S = "/private/tmp/claude-501/s/939606582134/scratchpad"; L = S + "/l2631"
W = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ac4d93f281ff6c0d1"
R = os.path.expanduser("~/Desktop/ReEngrave-measure-raw-1223/report")
PL = sys.argv[1]
ST = "CDEFGAB"
TOP = {"bass": 26, "tenor": 30, "alto": 32, "treble": 38}
if PL == "fs":
    PAGES = (1, 2, 3, 5, 7, 8, 9); TRUTH = lambda p: f"{W}/data/hand-truth/bars/imslp984073/{p + 1}.json"
    PF = {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}
    SYM = R + "/truth/new/fs.whole.off.symbols.json"; SCORE = lambda p: R + f"/truth/score.new.p{p}.json"
else:
    PAGES = (1, 4); TRUTH = lambda p: f"{W}/data/hand-truth/bars/imslp317803/{p}.json"
    PF = {1: "br014", 4: "br014"}
    SYM = R + "/brahms/truth/new/whole.symbols.json"; SCORE = lambda p: R + f"/brahms/truth/score.new.p{p}.json"
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}


def staff_rec(p, sy, sf):
    return pf[PF[p]]["pages"][str(p)]["staves"].get(f"staff/{p}/{sy}/{sf}")


# the page's printed clef at the start of each staff (detector box, leftmost on the staff; a C clef's line by where it stands)
start_det = {}
for k in set(PF.values()):
    for p, v in pf[k]["pages"].items():
        if p == "document" or int(p) not in PAGES: continue
        for c in v["clefs"]:
            g = c["g"].split("/"); key = (int(g[1]), int(g[2]), int(g[3])); st = staff_rec(*key)
            if not st or not c["box"] or c["cls"] not in ("clefG", "clefF", "clefCAlto", "clefCTenor"): continue
            lines = st["staff_lines"]; sp = (lines[-1] - lines[0]) / 4.0
            if c["cls"].startswith("clefC"):
                pos = ((c["box"][1] + c["box"][3]) / 2.0 - lines[0]) / (sp / 2.0)
                top = 32 if abs(pos - 4) < abs(pos - 2) else 30
            else: top = 38 if c["cls"] == "clefG" else 26
            xc = (c["box"][0] + c["box"][2]) / 2
            if key not in start_det or xc < start_det[key][0]: start_det[key] = (xc, top)
# our written file's clef at each staff's first written note on the system (a check beside the page's)
BASE = {"G": 32, "F": 24, "C": 28}
hosts = [h for h in json.load(open(SYM))["hosts"] if h["kind"] == "note" and h.get("rg")]
first_rg = {}
for h in hosts:
    k = h["rg"].split("/"); key = (int(k[1]), int(k[2]), int(k[3])); ce = int(k[4])
    if key not in first_rg or (ce, h["box"][0]) < first_rg[key][0]: first_rg[key] = ((ce, h["box"][0]), h["rg"])
clef_rg = {}
for part in ET.parse(SYM.replace(".symbols.json", ".musicxml")).getroot().findall("part"):
    cur = None
    for m in part.findall("measure"):
        for el in m.iter():
            if el.tag == "clef" and el.findtext("sign") in BASE:
                cur = BASE[el.findtext("sign")] + 2 * (5 - int(el.findtext("line") or 0))
            elif el.tag == "note" and el.get("rg"):
                clef_rg[el.get("rg")] = cur
# his clef marks per staff on the system, in bar order
marks = collections.defaultdict(list)    # (p, sy, sf) -> [(cell, t, top)]
for p in PAGES:
    for b in json.load(open(TRUTH(p)))["bars"]:
        pl = b["place"]
        for name, t in re.findall(r"clef-(\w+)@([\d.]+)", b.get("marks") or ""):
            if name in TOP: marks[(p, pl["system"], pl["staff"])].append((pl["cell"], float(t), TOP[name]))
# full-size p1 (his pdf page 2): his answers there predate clef marks; the bar-truth FINDINGS records the printed changes on that
# page in words -- "Fag tenor clef at the END of bar 35, bass clef again at the end of 37" -- entered here as marks at the start of
# bars 36 and 38 (the print, read for his tiles; not a new reading of ours)
if PL == "fs":
    for b in json.load(open(TRUTH(1)))["bars"]:
        pl = b["place"]
        if pl["staff_name"].startswith("Bassoon") and pl["bar"] in ("36", "38"):
            marks[(1, pl["system"], pl["staff"])].append((pl["cell"], 0.0, 30 if pl["bar"] == "36" else 26))
for v in marks.values(): v.sort()


def his_top(p, sy, sf, ce, t):
    key = (p, sy, sf)
    # the staff's clef at the system start: our written file's clef at the staff's first written note (his pitches in the staff
    # are right under it -- 136 of 149 Litolff staves agree with the detector's clef box; the 10 that do not are the detector's
    # class read wrong, e.g. a viola's alto clef read as treble); the detector's box only where we wrote nothing on the staff
    top = clef_rg.get(first_rg[key][1]) if key in first_rg else None
    if top is None: top = start_det.get(key, (None, None))[1]
    for c, tt, tp in marks.get(key, []):
        if (c, tt) <= (ce, float(t) + 1e-9): top = tp
    return top


if __name__ == "__main__":
    chk = collections.Counter(); dis = []
    for key in sorted(set(start_det) | set(first_rg)):
        if key[0] not in PAGES: continue
        a = start_det.get(key, (None, None))[1]; b = clef_rg.get(first_rg[key][1]) if key in first_rg else None
        chk["agree" if a == b else ("page only" if b is None else ("ours only" if a is None else "DISAGREE"))] += 1
        if a is not None and b is not None and a != b: dis.append((key, a, b))
    print(PL, "system-start clef, page's vs our file's:", dict(chk), dis[:10])
    print(" his clef marks:", sum(len(v) for v in marks.values()), dict(marks))
    # every note of his truth beyond its staff under HIS clef, against the old (our-clef) list
    old = {(r["page"], r["sys"], r["staff"], r["cell"], r["t"], r["his"]): r for r in json.load(open(f"{L}/r4/run.{PL}.X.json"))}
    mv = collections.Counter(); new = []
    for r in old.values():
        tp = his_top(r["page"], r["sys"], r["staff"], r["cell"], r["t"])
        if tp != r["clef_used"]:
            mv[(r["lab"], r["clef_used"], tp)] += 1
            hd = int(re.fullmatch(r"([A-G])([#bnx]*)(-?\d)", r["his"]).group(3)) * 7 + ST.index(r["his"][0]); hp = tp - hd
            qn = (-hp if r["side"] == "above" else hp - 8) if (hp <= -1 or hp >= 9) else "in staff"
            f = r["f"]; print("  clef moves: p%d %-18s cell %d t %s %-4s %s clef %s -> %s  q_his %s -> %s  finder %s" % (r["page"], r["where"], r["cell"], r["t"], r["his"], r["lab"], r["clef_used"], tp, r["q_his"], qn, f.get("q") if f.get("ok") else f.get("why")), marks.get((r["page"], r["sys"], r["staff"])))
    allc = {(r["page"], r["sys"], r["staff"], r["cell"], r["t"], r["his"]) for r in json.load(open(f"{L}/cases.{PL}.json"))["rows"]}
    for p in PAGES:
        for it in json.load(open(SCORE(p)))["items"]:
            if it["kind"] != "pitch": continue
            m = re.fullmatch(r"([A-G])([#bnx]*)(-?\d)", it["truth"] or "")
            if not m: continue
            hd = int(m.group(3)) * 7 + ST.index(m.group(1))
            tp = his_top(p, it["system"], it["staff"], it["cell"], it["t"])
            if tp is None: continue
            hpos = tp - hd
            if -1 < hpos < 9: continue
            k = (p, it["system"], it["staff"], it["cell"], it["t"], it["truth"])
            if k not in allc: new.append((p, it["where"], it["truth"], it["verdict"], tp))
    print(" beyond the staff under his clef, not in the old list:", len(new))
    for x in new: print("   ", x)
