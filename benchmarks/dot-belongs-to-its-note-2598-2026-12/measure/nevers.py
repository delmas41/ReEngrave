"""2.598: what each of the three nevers would stop and cost, on the dots Sean has judged.
Population (all measured from the ink, inkgeom.py; ids and sources in data/judged_dots.json):
  REAL: dots in the notes of his bar truth that main writes dotted right (match.py + geom_run.py), the one Clarinet bar 10 note whose dot is right but whose onset the voice-merge shifted, the six-bar tiles he called
        a dot (3,4,5,6), the 2.151 tiles 6 and 21 (2026-10-16, 'dot 2'/'dot 4', placed by glyph id on Brahms), and the unboxed lower dot of Horn bar 22 (his truth, missed today).
  NOT:  the six-bar tiles he called no dot (1,2), Litolff bar 50 (his truth: plain half; main writes a dotted half), 2.151 tile 11 (`part of an 8 rest`).
  python3 nevers.py X(dir with extracts and json) OUT.json"""
import json, sys, pathlib
from collections import defaultdict
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))
import pg, inkgeom, geom_run as G
from tools.omr.staged import lane_report as L
X = pathlib.Path(sys.argv[1])
EX = {k: G.load(X / (k + ".extract.json")) for k in ("brahms", "litolff", "brahms.p58", "litolff.p11")}

def claims_for(ex, page, box, extra_owner=("arc",)):
    d, boxes, byid, strokes, hink = ex; o = d["obs"]
    mine = [s for s in strokes if s["subject"] == "page/%d" % page and s["value"] == "blob" and box[0] - 2 <= (s["detail"]["bbox_page_px"][0] + s["detail"]["bbox_page_px"][2]) / 2 <= box[2] + 2
            and box[1] - 2 <= (s["detail"]["bbox_page_px"][1] + s["detail"]["bbox_page_px"][3]) / 2 <= box[3] + 2]
    ords = {s["detail"]["ordinal"] for s in mine}
    own = set()
    for r in o["claimed_area"]:
        if r["subject"].split("/")[1] != str(page): continue
        pso = {int(x[0] if isinstance(x, (list, tuple)) else x) for x in r["detail"].get("page_strokes") or ()}
        if pso & ords: own.add(r["detail"].get("owner"))
    return sorted(x for x in own if x)

def arc_dist_sp(ex, page, box, sp):
    """distance (staff spaces) from the mark's box to the nearest page stroke an ARC claim names (not a stroke inside the mark's own box)."""
    d, boxes, byid, strokes, hink = ex; o = d["obs"]
    arc = set()
    for r in o["claimed_area"]:
        if r["subject"].split("/")[1] == str(page) and r["detail"].get("owner") == "arc":
            arc |= {int(x[0] if isinstance(x, (list, tuple)) else x) for x in r["detail"].get("page_strokes") or ()}
    best = None
    for s in strokes:
        if s["subject"] != "page/%d" % page or s["detail"]["ordinal"] not in arc: continue
        b = s["detail"]["bbox_page_px"]
        dx = max(b[0] - box[2], box[0] - b[2], 0); dy = max(b[1] - box[3], box[1] - b[3], 0)
        dist = (dx * dx + dy * dy) ** 0.5 / sp
        if best is None or dist < best: best = dist
    return best

pop = []
def add(label, real, plate, ex, page, head, dbox, src, why):
    d, boxes, byid, strokes, hink = ex
    hbox = boxes[head]["detail"]["bbox_page_px"]
    sp = G.sp_near(strokes, page, (hbox[0] + hbox[2]) / 2, (hbox[1] + hbox[3]) / 2, L.PLATES[plate]["unit"])
    m = inkgeom.measure(pg.page(plate, page), hbox, dbox, sp, hink.get(head))
    pop.append(dict(label=label, real=real, plate=plate, page=page, head=head, box=dbox, src=src, why=why, sp=sp, ink=m, claims=claims_for(ex, page, dbox), arc_dist_sp=arc_dist_sp(ex, page, dbox, sp)))

# 1. bar truth, today's main
for plate in ("brahms", "litolff"):
    for r in json.load(open(X / (plate + ".geom.json"))):
        if r["cls"] == "false" and plate == "brahms": r["cls"] = "dotted_right"        # Clarinet bar 10: dotted half right, onset shifted by the merged voices
        if r["cls"] not in ("dotted_right", "false"): continue
        seen = set()
        for dd in r["dots"]:
            if dd["subject"] in seen: continue
            seen.add(dd["subject"])
            add("%s %s" % (plate, r["where"]), r["cls"] == "dotted_right", plate, EX[plate], r["page"], r["host"], dd["box"], dd["src"], "bar truth (his bars): truth dots %s, main writes %s" % (r["truth_dots"], r["written_dots"]))
# the lower dot of Horn bar 22 (E4, voice 2): unboxed ink blob stroke 5528, below the line
add("brahms Horn bar 22 lower dot (missed today)", True, "brahms", EX["brahms"], 1, "glyph/1/1/6/7/2", [5075, 5612, 5090, 5626], "ink blob (page stroke 5528), no detector box", "bar truth: dotted half; main writes it plain")
# 2. the six judged bars
for s in json.load(open(X / "six.json")):
    ex = EX["litolff.p11"] if s["plate"] == "litolff" else EX["brahms.p58"]
    add("tile %d %s" % (s["tile"], s["head"]), s["real"], s["plate"], ex, int(s["head"].split("/")[1]), s["head"], s["mark_box"], s["what"], "his six dot bars (2026-12-17)")
# 3. 2.151 tiles placed on Brahms
for t in json.load(open(X / "tiles151.json")):
    if "brahms" not in t["plates"]: continue
    b = t["brahms"]
    if t["tile"] in (6, 21, 11) and b["dots"]:
        dd = b["dots"][0]
        add("2.151 tile %d %s" % (t["tile"], t["glyph"]), t["tile"] != 11, "brahms", EX["brahms"], int(t["glyph"].split("/")[1]), t["glyph"], dd["box"], dd["src"], "2.151 tile (2026-10-16): %s" % t["sean"])
json.dump(pop, open(sys.argv[2], "w"), default=str)
for p in pop:
    i = p["ink"]
    print("%-5s %-44s gap %.2f sp %.2f hw dy %5.2f  %.2fx%.2f sp %3d px  claims %s arc-ink %s" % ("REAL" if p["real"] else "NOT", p["label"][:44], i.get("gap_sp", 9), i.get("gap_hw", 9), i.get("dy_sp", 9),
          i.get("dot_w_sp", 0), i.get("dot_h_sp", 0), i.get("dot_px", 0), p["claims"], None if p["arc_dist_sp"] is None else round(p["arc_dist_sp"], 2)))
