"""ROADMAP 2.405 -- for each census case bar (key.json of 2.403), the glyph boxes the record holds inside the crop window,
with class, the exporter's own fate and the live verdicts that name a reason; and an overlay crop (box outlines, fate word)
so a mark on the print can be matched to its box by eye.
usage: window.py PLATE FACTS.json N[,N...]   (N = the census bar number in key.json)"""
import json
import pathlib
import sys

sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFont

from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as L

CENSUS = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a4a07315a85150ae3/out/print/note-length-census")
OUT = pathlib.Path(sys.argv[4] if len(sys.argv) > 4 else "out/print/printed-not-written")
plate, facts_path, ns = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
P = L.PLATES[plate]
U = P["unit"]
PDF = str(L.LIB / P["pdf"])
D = L.LIB / "_shared-records/overnight-20261208-night/compare/rank"
bars = json.load(open(D / ("%s.tag-all.report.json" % plate)))["bars_written_red"]["bars_list"]
hosts = json.load(open(D / ("%s.tag-all.symbols.json" % plate)))["hosts"]
box = {h["rg"]: h for h in hosts}
facts = json.load(open(facts_path))
G = facts["glyphs"]
key = json.load(open(CENSUS / plate / "key.json"))
bymeas = {}
for h in hosts:
    bymeas.setdefault((h["page"], h["part"], str(h["measure"])), []).append(h)
OUT.mkdir(parents=True, exist_ok=True)
font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 13)
cache = {}
for k in key:
    if k["n"] not in ns:
        continue
    cand = [b for b in bars if b["page"] == k["page"] and b["system"] == k["system"] and b["staff"] == k["staff"]
            and str(b["measure"]) == str(k["measure"]) and b["part"] == k["part"]]
    b = cand[0]
    pg = b["page"]
    ev = [box[r["glyph"]] for r in b["rows"] if r["glyph"] in box]
    x0 = min(h["box"][0] for h in ev)
    x1 = max(h["box"][2] for h in ev)
    ys = [h["box"][1] for h in ev] + [h["box"][3] for h in ev]
    cy = (min(ys) + max(ys)) / 2
    half = max((max(ys) - min(ys)) / 2 + 3 * U, 6 * U)
    m = int(b["measure"]) if str(b["measure"]).isdigit() else None

    def nb(mm, side):
        hs = bymeas.get((pg, b["part"], str(mm)), [])
        hs = [h for h in hs if abs((h["box"][1] + h["box"][3]) / 2 - cy) < 6 * U]
        if not hs:
            return None
        return max(h["box"][2] for h in hs) if side == "prev" else min(h["box"][0] for h in hs)
    p = nb(m - 1, "prev") if m else None
    q = nb(m + 1, "next") if m else None
    X0 = p - 0.5 * U if p and p < x0 else x0 - 8 * U
    X1 = q + 0.5 * U if q and q > x1 else x1 + 6 * U
    X0 = max(X0, x0 - 16 * U)
    X1 = min(X1, x1 + 14 * U)
    Y0, Y1 = cy - half, cy + half
    # the bar's OWN staff: the 'staff' box of its (page, system, staff) cell that sits under the written events' x range
    own = [g["box"] for sub, g in G.items() if g["cls"] == "staff" and sub.startswith("glyph/%d/%d/%d/" % (pg, b["system"], b["staff"]))
           and g["box"][0] < X1 and g["box"][2] > X0]
    if own:
        Y0 = min(Y0, min(o[1] for o in own) - 6 * U)
        Y1 = max(Y1, max(o[3] for o in own) + 6 * U)
    written = {r["glyph"] for r in b["rows"]}
    allw = {h["rg"] for h in hosts}
    print("\n== %s #%02d p%d sys%d staff%d m%s  window x %d-%d y %d-%d" % (plate, k["n"], pg, b["system"], b["staff"], b["measure"], X0, X1, Y0, Y1))
    inw = []
    for s, g in G.items():
        if g["page"] != pg:
            continue
        bx = g["box"]
        cx, cyy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
        if X0 <= cx <= X1 and Y0 <= cyy <= Y1:
            inw.append((cx, s, g))
    inw.sort()
    if pg not in cache:
        cache.clear()
        cache[pg] = Image.fromarray(render_page(PDF, pg, dpi=600).rgb).convert("RGB")
    sc = 2.6 if plate == "litolff" else 1.3
    c = cache[pg].crop((int(X0), int(Y0), int(X1), int(Y1))).resize((int((X1 - X0) * sc), int((Y1 - Y0) * sc)))
    d = ImageDraw.Draw(c)
    for i, (cx, s, g) in enumerate(inw):
        bx = g["box"]
        if g["cls"] in (None, "ledgerLine", "staffLine", "barline") or "arline" in str(g["cls"]):
            continue   # unclassed ink components and structure: not drawn, not listed
        tag = "W" if s in allw else "-"
        fate = g.get("fate")
        v = g.get("v") or {}
        vs = ";".join("%s=%s%s" % (q, x.get("outcome"), ("/" + str(x.get("reason"))) if x.get("reason") else "") for q, x in v.items())
        print("  [%d] %s %-14s cat=%s head=%s rest=%s fate=%s  x=%d y=%d w=%d h=%d  %s" % (
            i, tag, g["cls"], g.get("category"), g["head"], g["rest"], fate, cx, (bx[1] + bx[3]) / 2, bx[2] - bx[0], bx[3] - bx[1], vs[:260]))
        col = (0, 160, 0) if tag == "W" else (220, 0, 0)
        d.rectangle([(bx[0] - X0) * sc, (bx[1] - Y0) * sc, (bx[2] - X0) * sc, (bx[3] - Y0) * sc], outline=col, width=1)
        d.text(((bx[0] - X0) * sc, (bx[1] - Y0) * sc - 13), str(i), fill=col, font=font)
    c.save(OUT / ("%s_%02d.png" % (plate[:3], k["n"])))
