"""ROADMAP 2.571 -- the sheets for Sean: the never-boxed marks, one group a sheet. Each tile: the PRINT at 600 dpi (the page render the
pipeline read), one staff, the bar whole, clef and key pasted at the left (2.563's tile frame, reused). Drawn, thin, at their recorded
size and place, the READER'S OWN boxes only:
    green  = a head or rest box the written file holds (the bar's written neighbours)
    orange = a detector or rescue head/rest box of that bar that was refused or held back (not written)
    blue   = the production detector's own box on the lost mark at the 0.05 floor (below the 0.25 line the pipeline uses), from the
             bar picture cut as the pipeline cuts it (det.json); none where it drew nothing mark-sized there
and one small red tick above the staff over the lost mark. KEY.txt beside the sheets (never drawn).

    python3 tiles2571.py OUT_DIR
"""
import json
import os
import pickle
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
L2563 = os.path.join(HERE, "..", "lost-note-ledger-2563-2026-12")
sys.path.insert(0, L2563)
sys.path.insert(0, HERE)
import c2571 as C  # noqa: E402
from ledger import PLATES, written  # noqa: E402
from tiles import page_index, img, clef_key_end, FONT  # noqa: E402

GREEN, ORANGE, BLUE, RED = (0, 150, 0), (235, 120, 0), (31, 111, 235), (210, 0, 0)
TFONT = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40)
GROUPS = json.load(open(os.path.join(HERE, "groups2571.json")))
_W, _R = {}, {}


def W_(plate):
    if plate not in _W:
        _W[plate] = written(PLATES[plate]["xml"])
        X = pickle.load(open(PLATES[plate]["x"], "rb"))
        _R[plate] = {o["subject"]: o.get("reader") for o in X["obs"]["glyph_box"]}
    return _W[plate], _R[plate]


def boxes_of_bar(r, det):
    P = page_index(r["plate"], r["page"])
    W, R = W_(r["plate"])
    cell = (r["system"], r["staff"], r["cell"])
    out = []
    for s, g in P.G.items():
        if tuple(g["key"]) != cell or g["cat"] not in ("notehead", "rest"):
            continue
        if s in W:
            out.append((s, g["cls"], g["box"], GREEN, "written", R.get(s)))
            continue
        ref = P.refused(s)
        own = P.live(s, "glyph_owner")
        if own and own["outcome"] == "decided" and str(own["value"]).strip("'") != "staff/%d/%d/%d" % (r["page"], r["system"], r["staff"]):
            continue      # a head of the next staff seen in this bar's cut and given to its own staff: that staff's mark
        out.append((s, g["cls"], g["box"], ORANGE, ("refused: %s" % ref["reason"]) if ref else "not written", R.get(s)))
    d = det.get(r["id"]) or {}
    b = d.get("best")
    if b and b["fam"] not in ("span",) and b["cover"] >= 0.5 and max(b["w_sp"], b["h_sp"]) <= 4.0:
        if b["conf"] < 0.25:
            out.append(("floor-0.05", b["cls"], b["box"], BLUE, "detector at 0.05: %s %.2f" % (b["cls"], b["conf"]), "detector@0.05"))
        else:   # a production box of another kind holding the mark, not written as it: held back
            out.append(("production", b["cls"], b["box"], ORANGE, "production %s %.2f holds it" % (b["cls"], b["conf"]), "detector"))
    return out


def tile(r, label, det):
    P = page_index(r["plate"], r["page"])
    st = (r["system"], r["staff"])
    u = P.sp.get(st, 16.0)
    L = P.lines[st]
    core = r["ink_box"]
    cb = P.cells[(r["system"], r["staff"], r["cell"])]
    xs = sorted(P.barx.get(st, set()))
    cx = (core[0] + core[2]) / 2
    lb = [x for x in xs if x <= cx - 0.2 * u]
    rb = [x for x in xs if x >= cx + 0.2 * u]
    lx = lb[-1] if lb else cb[0]
    rx = rb[0] if rb else cb[2]
    x0, x1 = lx - 1.5 * u, rx + 1.5 * u
    if x1 - x0 < 14 * u:
        c = (x0 + x1) / 2
        x0, x1 = c - 7 * u, c + 7 * u
    bars = boxes_of_bar(r, det)
    top_ink = min([core[1]] + [b[2][1] for b in bars])
    tick_y1 = min(L[0], top_ink) - 0.5 * u
    tick_y0 = tick_y1 - 1.2 * u
    y0 = min(L[0] - 3.5 * u, tick_y0 - 0.5 * u)
    y1 = max(L[-1] + 3.5 * u, core[3] + 1.5 * u, max([b[2][3] for b in bars] + [0]) + 0.5 * u)
    im = img(r["plate"], r["page"])
    ex = P.extent.get(st)
    kend = clef_key_end(P, st, u)
    pieces = []
    if ex and kend and x0 > kend + 1 * u:
        pieces.append(im.crop((int(ex[0] - 1.0 * u), int(y0), int(kend), int(y1))))
    else:
        x0 = min(x0, ex[0] - 1.0 * u) if ex else x0
    main = im.crop((int(x0), int(y0), int(x1), int(y1))).copy()
    d = ImageDraw.Draw(main)
    lw = max(1, int(round(0.08 * u)))
    for _s, _c, b, col, _w, _r in sorted(bars, key=lambda t: {GREEN: 0, ORANGE: 1, BLUE: 2}[t[3]]):
        d.rectangle([b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0], outline=col, width=lw)
    d.rectangle([cx - x0 - lw, tick_y0 - y0, cx - x0 + lw, tick_y1 - y0], fill=RED)
    pieces.append(main)
    sep = int(0.6 * u)
    Wd = sum(p.width for p in pieces) + sep * (len(pieces) - 1)
    H = max(p.height for p in pieces)
    body = Image.new("RGB", (Wd, H), "white")
    x = 0
    for p in pieces:
        body.paste(p, (x, 0))
        x += p.width + sep
    s = 28.0 / u
    body = body.resize((max(1, int(body.width * s)), max(1, int(body.height * s))), Image.LANCZOS)
    T = Image.new("RGB", (body.width, body.height + 80), "white")
    T.paste(body, (0, 80))
    ImageDraw.Draw(T).text((6, 2), label, fill=(0, 0, 0), font=FONT)
    return T, bars


def sheet(items, fn, title, out, det):
    tiles = []
    for r, label in items:
        T, _ = tile(r, label, det)
        tiles.append(T)
    cols = 3
    cw = min(1100, max(t.width for t in tiles))
    tiles = [t if t.width <= cw else t.resize((cw, int(t.height * cw / t.width)), Image.LANCZOS) for t in tiles]
    rows_h = [max(t.height for t in tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
    top = 200
    S = Image.new("RGB", (cols * (cw + 24) + 24, top + sum(rows_h) + 24 * (len(rows_h) + 1)), "white")
    dd = ImageDraw.Draw(S)
    for i, line in enumerate(title):
        dd.text((24, 12 + 44 * i), line, fill=(0, 0, 0), font=TFONT)
    y = top + 24
    for ri, i in enumerate(range(0, len(tiles), cols)):
        for j, t in enumerate(tiles[i:i + cols]):
            S.paste(t, (24 + j * (cw + 24), y))
            dd.rectangle([24 + j * (cw + 24) - 2, y - 2, 24 + j * (cw + 24) + t.width + 1, y + t.height + 1], outline=(180, 180, 180), width=2)
        y += rows_h[ri] + 24
    S.save(os.path.join(out, fn))


def main(out):
    os.makedirs(out, exist_ok=True)
    pop = {r["id"]: r for r in json.load(open(C.OUT / "pop.json"))}
    led = json.load(open(C.LEDGER))
    L = {r["id"]: r for r in led["lost"]}
    det = json.load(open(C.OUT / "det.json"))
    rsc = json.load(open(C.OUT / "rescue.json"))
    key = ["2.571 sheets: the notes and rests on his three pages that NO production detector box of their own kind holds.",
           "Every box drawn is the READER'S OWN, at its recorded size and place: green = written; orange = a head/rest box of that bar refused",
           "or held back; blue = the production detector's own box on the lost mark when re-run at a 0.05 floor on the same bar picture",
           "(the pipeline keeps only boxes at 0.25 and above). Red tick above the staff = the lost mark. Nothing else drawn.", ""]
    for gi, g in enumerate(GROUPS, 1):
        items = [(L[i], str(n + 1)) for n, i in enumerate(g["ids"])]
        fn = "sheet%d_%s.png" % (gi, g["slug"])
        title = ["Sheet %d: %s (%d marks)." % (gi, g["name"], len(items)),
                 "Boxes are the reader's own: green written, orange a box refused or held back (any kind on the lost mark),",
                 "blue the detector's own box when run at a 0.05 floor (below its 0.25 line).",
                 "Red tick above the staff: the note or rest his truth has that nothing wrote."]
        sheet(items, fn, title, out, det)
        key.append("=== %s  --  %s" % (fn, g["name"]))
        for r, label in items:
            p = pop[r["id"]]
            d = det.get(r["id"]) or {}
            b = d.get("best")
            saw = "%s%s" % (d.get("saw"), (" (%s %.2f, %.1fx%.1f sp)" % (b["cls"], b["conf"], b["w_sp"], b["h_sp"])) if b else "")
            key.append("%-3s %s p%d, %s, bar %s, beat %g | truth: %s (bar: %s) | written: nothing at its place%s" % (
                label, r["plate"], r["page"], r["staff_name"], r["bar"], r["onset"], r["pitch"] or "rest",
                r["truth_bar"], "" if not r.get("written_elsewhere") else " (its note written at another beat)"))
            key.append("     lost at: %s -- %s" % (r.get("last_alive"), (r.get("killer") or "")[:160]))
            key.append("     production boxes on its ink: %s" % ("; ".join("%s %.2f %s" % (o["cls"], o["conf"], ("refused " + o["refused"]) if o["refused"] else "")
                                                                   for o in p["over"] if o["reader"] == "detector" and o["fam"] != "span") or "none"))
            key.append("     detector at 0.05 on the same bar picture: %s; picture edges (sp) left %s right %s top %s bottom %s" % (
                saw, d["edges"]["left_sp"], d["edges"]["right_sp"], d["edges"]["top_sp"], d["edges"]["bottom_sp"]))
            o = rsc.get(r["id"]) or {}
            key.append("     second looks: %s" % o.get("searched", {}).get("empty_bar_search+lowconf", ""))
            for rd, v in (o.get("near") or {}).items():
                whys = sorted({x["why"] for x in v})
                key.append("        %s saw a candidate here (score %.2f) and refused: %s" % (rd, max(x["score"] for x in v), ", ".join(whys)))
            for k in o.get("kept") or []:
                if k["cover"] >= 0.5:
                    key.append("        kept a %s box here (%s %.2f), then %s" % (k["source"] or k["reader"], k["cls"], k["conf"],
                                                                          ("refused " + k["refused"]) if k["refused"] else "not written"))
            for k in o.get("unboxed") or []:
                key.append("        unboxed-rest reader filed its ink: %s" % k["verdict"])
        key.append("")
    open(os.path.join(out, "KEY.txt"), "w").write("\n".join(key) + "\n")
    print("\n".join(key))


if __name__ == "__main__":
    main(sys.argv[1])
