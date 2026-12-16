"""2.576: every far head on Litolff pp 2-3 the ledger reader READ, with the shared command's verdict on its written pitch (bar truth's own
pairing: item -> written host by place, written pitch, onset), corrected by Sean's direct answers (2.532 tiles). -> farpop.json"""
import json, re, collections
from fractions import Fraction
SC = "/private/tmp/claude-501/s/939606582134/scratchpad"
r = json.load(open(SC + "/2576/slim_lit.json"))
sym = json.load(open(SC + "/read3/on/litolff.on.symbols.json"))
box, lines, spc, far, geo = {}, {}, {}, {}, {}
for o in r["observations"]:
    q, s = o["quantity"], o["subject"]
    if q == "glyph_box": box[s] = o["detail"].get("bbox_page_px")
    elif q == "staff_lines": lines[s] = o["value"]
    elif q == "staff_spacing": spc[s] = o["value"]
    elif q == "far_head_ledger_position": far[s] = (o["value"], o["detail"].get("ledger_reason"))
    elif q == "notehead_staff_position": geo[s] = o["value"]
def hp(p):
    m = re.fullmatch(r"([A-G])(-?\d)(\d)", p)
    return m.group(1) + {-2: "bb", -1: "b", 0: "", 1: "#", 2: "x"}[int(m.group(2))] + m.group(3) if m else p
hosts = collections.defaultdict(list)
for h in sym["hosts"]:
    if h["kind"] == "note":
        p = h["rg"].split("/"); hosts[(int(p[1]), int(p[2]), int(p[3]), int(p[4]))].append(h)
STEP = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
def diat(p):
    m = re.fullmatch(r"([A-G])(bb|b|#|x|n)?(-?\d+)", p); return int(m.group(3)) * 7 + STEP[m.group(1)]
SEAN = {  # 2.532 answers (DECISIONS 2026-12-15): glyph -> his step relative to the written one (0 = file right)
    "glyph/2/0/0/1/1": 0, "glyph/2/0/2/1/10": -1, "glyph/2/0/8/15/0": -1, "glyph/2/1/0/11/9": +1, "glyph/3/0/0/2/4": +1,
    "glyph/3/0/0/4/8": +1, "glyph/3/0/0/5/6": +1, "glyph/3/0/0/6/2": +1}
out, seen = [], set()
for page in (2, 3):
    bt = json.load(open(SC + "/2576/bt_night_p%d.json" % page))
    for it in bt["items"]:
        if it["kind"] != "pitch" or it["verdict"] not in ("right", "wrong") or not it.get("got") or it["got"] == "a rest":
            continue
        key = (page, it["system"], it["staff"], it["cell"])
        cand = [h for h in hosts[key] if hp(h["pitch"]) == it["got"] and h["rg"] not in seen]
        if not cand: continue
        h = min(cand, key=lambda h: abs(float(Fraction(h["onset"])) - it["t"]))
        g = h["rg"]
        if g not in far: continue
        seen.add(g)
        d = diat(it["truth"]) - diat(it["got"]) if it["verdict"] == "wrong" else 0
        src = "bartruth"
        if g in SEAN:
            d, src = SEAN[g], "sean"
        if abs(d) > 1: continue           # accidental-only has d 0 already; two steps off: not this lane
        sk = "staff/%d/%d/%d" % key[:3]
        out.append(dict(glyph=g, where=it["where"], truth=it["truth"], got=it["got"], d=d, src=src, reader=far[g], geo=geo.get(g),
                        box=box[g], lines=lines[sk], sp=spc[sk]))
# Sean's tile 13 (Flutes 55 glyph/3/0/0/6/2) if bar truth paired elsewhere
for g, d in SEAN.items():
    if g not in seen and g in far:
        p = g.split("/"); sk = "staff/%s/%s/%s" % tuple(p[1:4])
        out.append(dict(glyph=g, where="(sean tile) " + g, truth=None, got=None, d=d, src="sean", reader=far[g], geo=geo.get(g), box=box[g], lines=lines[sk], sp=spc[sk]))
json.dump(out, open(SC + "/2576/w/farpop.json", "w"))
c = collections.Counter((o["d"], o["src"]) for o in out); print(len(out), c)
for o in out:
    if o["d"]: print(o["where"], o["truth"], o["got"], o["d"], o["src"], o["reader"])
