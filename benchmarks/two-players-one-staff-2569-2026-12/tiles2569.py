"""ROADMAP 2.569 -- the sheets for Sean, one group a sheet, from the PRINT (the page raster the pipeline read: the PDF at 600 dpi), one staff,
the whole bar with its neighbours' edges, the staff's own clef and key pasted at the left when the bar is far from them. Drawn: the READER'S
OWN boxes in the bar (the detector's notehead and rest boxes, as the night record holds them): GREEN thin = written to the file, ORANGE
thin = boxed but refused or held back (not written); a small RED tick above each mark of Sean's answer that is NOT written right (lost, wrong
beat, wrong length, or folded at a wrong length). A large tile number in the margin. The sheet's title line says whose boxes these are.
No arrows, no tables. KEY.txt beside the sheets (for the manager; never drawn).

    python3 tiles2569.py OUT_DIR"""
import collections
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lost-note-ledger-2563-2026-12"))
sys.path.insert(0, HERE)
import tiles as T  # noqa: E402  (lane 2.563's page index, raster and clef/key helpers, unchanged)
import groups as GR  # noqa: E402

SC = "/private/tmp/claude-501/s/939606582134/scratchpad/2569/"
FONT = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 64)
TFONT = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40)
GREEN, ORANGE, RED = (0, 150, 0), (240, 140, 0), (210, 0, 0)
TITLE = ("Boxes drawn are the READER'S OWN (the detector's notehead and rest boxes): green = written to the file, orange = boxed but refused or held back.\n"
         "Red tick = a note or rest of your answer that the file does not have right.\n%s")


def load():
    D = json.load(open(SC + "trace_rows.json"))
    G = {tuple(b["key"]): b for b in json.load(open(SC + "groups.json"))}
    TR = {"litolff": json.load(open(SC + "lit.trace.json")), "brahms": json.load(open(SC + "bra.trace.json"))}
    bars = collections.defaultdict(list)
    for r in D["rows"]:
        bars[(r["plate"], r["page"], r["system"], r["staff"], r["cell"])].append(r)
    return bars, G, TR


def written_glyphs(rs, bar):
    return {str(x) for x in (bar.get("written_rgs") or [])}


def tile(k, rs, TR, n, written):
    plate, page, sy, st, ce = k
    P = T.page_index(plate, page)
    stk = (sy, st)
    u = P.sp.get(stk, 16.0)
    L = P.lines[stk]
    cb = P.cells[(sy, st, ce)]
    xs = sorted(P.barx.get(stk, set()))
    cx = (cb[0] + cb[2]) / 2
    lb = [x for x in xs if x <= cb[0] + 0.5 * u]
    rb = [x for x in xs if x >= cb[2] - 0.5 * u]
    lx = lb[-1] if lb else cb[0]
    rx = rb[0] if rb else cb[2]
    x0, x1 = lx - 1.5 * u, rx + 1.5 * u
    y0, y1 = L[0] - 6.5 * u, L[-1] + 5.0 * u
    im = T.img(plate, page)
    ex = P.extent.get(stk)
    kend = T.clef_key_end(P, stk, u)
    pieces = []
    if ex and kend and x0 > kend + 1 * u:
        pieces.append(im.crop((int(ex[0] - 1.0 * u), int(y0), int(kend), int(y1))))
    else:
        x0 = min(x0, ex[0] - 1.0 * u) if ex else x0
    main = im.crop((int(x0), int(y0), int(x1), int(y1))).copy()
    d = ImageDraw.Draw(main)
    lw = max(2, int(round(0.08 * u)))
    pre = "glyph/%d/%d/%d/%d/" % k[1:]
    boxes = TR[plate]["boxes"]
    for g, b in boxes.items():
        if not g.startswith(pre):
            continue
        cls = b.get("cls") or ""
        if not (cls.startswith("notehead") or cls.startswith("rest")):
            continue
        bx = b["box"]
        col = GREEN if g in written else ORANGE
        d.rectangle([bx[0] - x0 - lw, bx[1] - y0 - lw, bx[2] - x0 + lw, bx[3] - y0 + lw], outline=col, width=lw)
    ticks = []
    for r in rs:
        if not GR.damage(r):
            continue
        bx = None
        if r.get("glyph") and r["glyph"] in boxes:
            bx = boxes[r["glyph"]]["box"]
        elif r.get("ink_box"):
            bx = r["ink_box"]
        if bx is None:
            continue
        tx = (bx[0] + bx[2]) / 2 - x0
        ty = max(4, min(bx[1] - y0, L[0] - y0) - 1.2 * u)
        ticks.append((r, tx))
        d.line([tx, ty, tx, ty + 0.9 * u], fill=RED, width=max(3, int(0.15 * u)))
    pieces.append(main)
    sep = int(0.6 * u)
    W = sum(p.width for p in pieces) + sep * (len(pieces) - 1)
    H = max(p.height for p in pieces)
    body = Image.new("RGB", (W, H), "white")
    x = 0
    for p in pieces:
        body.paste(p, (x, 0))
        x += p.width + sep
    s = 28.0 / u
    body = body.resize((max(1, int(body.width * s)), max(1, int(body.height * s))), Image.LANCZOS)
    Tt = Image.new("RGB", (body.width, body.height + 80), "white")
    Tt.paste(body, (0, 80))
    ImageDraw.Draw(Tt).text((6, 2), str(n), fill=(0, 0, 0), font=FONT)
    return Tt, ticks


def sheet(items, fn, out, title):
    tiles = [t for t, _ in items]
    cols = 3
    cw = min(1100, max(t.width for t in tiles))
    tiles = [t if t.width <= cw else t.resize((cw, int(t.height * cw / t.width)), Image.LANCZOS) for t in tiles]
    rows_h = [max(t.height for t in tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
    top = 170
    S = Image.new("RGB", (cols * (cw + 24) + 24, top + sum(rows_h) + 24 * (len(rows_h) + 1)), "white")
    ImageDraw.Draw(S).multiline_text((24, 12), TITLE % title, fill=(0, 0, 0), font=TFONT, spacing=8)
    y = top + 24
    for ri, i in enumerate(range(0, len(tiles), cols)):
        for j, t in enumerate(tiles[i:i + cols]):
            S.paste(t, (24 + j * (cw + 24), y))
            ImageDraw.Draw(S).rectangle([24 + j * (cw + 24) - 2, y - 2, 24 + j * (cw + 24) + t.width + 1, y + t.height + 1],
                                        outline=(180, 180, 180), width=2)
        y += rows_h[ri] + 24
    S.save(os.path.join(out, fn))


def main(out):
    os.makedirs(out, exist_ok=True)
    bars, G, TR = load()
    import players as PL
    sys.path.insert(0, os.path.join(HERE, "..", "wrong-beat-trace-2566-2026-12"))
    import bars as BW
    W = {"litolff": BW.read_file(BW.SRC["litolff"]["xml"]), "brahms": BW.read_file(BW.SRC["brahms"]["xml"])}
    L = json.load(open(os.path.join(HERE, "..", "lost-note-ledger-2563-2026-12", "ledger.json")))
    ink = {(r["plate"], r["page"], r["system"], r["staff"], r["cell"], float(r["onset"]), r["pitch"] if r["kind"] == "note" else "rest"): r.get("ink_box")
           for r in L["lost"]}
    for k, rs in bars.items():
        for r in rs:
            r["ink_box"] = ink.get(k + (float(r["t"]), r["what"]))

    def wr(k):
        wb = W[k[0]].get(k[1:])
        out_ = set()
        for v in (wb or {}).get("voices") or []:
            for e in v:
                out_.update(str(x) for x in (e.get("rg") or []) if x)
        return out_

    def gk(b):
        return b["group"][:3].strip()

    line_bars = [k for k, b in G.items() if b["line"] > 0]
    S = [
        ("sheet1.png", "two players on their own stems moving at different beats (or own stems, same beats): a line lost",
         [k for k in line_bars if gk(G[k]) in ("G1b", "G2")]),
        ("sheet2.png", "both players on one stem in the same rhythm (chords), or a unison: a line lost",
         [k for k in line_bars if gk(G[k]) in ("G3", "G4")]),
        ("sheet3.png", "one player rests the whole bar while the other plays: a line lost",
         [k for k in line_bars if gk(G[k]) == "G1a"]),
        ("sheet4.png", "the second player's head or rest never boxed, or its box refused, where two players share the staff",
         sorted({k for k, rs in bars.items() for r in rs if r["player"] == 2 and GR.dkind(r) == "gather"} - set(line_bars))),
        ("sheet5_right.png", "FOR CONTRAST: two players on one staff, every note and rest written right",
         [k for k, b in G.items() if b["line"] == 0 and b["gather"] == 0 and b["pitch"] == 0 and b["layout"] == 0
          and b["group"][:3] in ("G1b", "G2 ", "G1a", "G3 ")]),
    ]
    TB = {(b["plate"], b["page"], b["system"], b["staff"], b["cellno"]): b for b in json.load(open(SC + "trace_rows.json"))["bars"]}
    key = []
    import random
    for fn, title, ks in S:
        ks = sorted(set(ks))
        if len(ks) > 12:
            ks = sorted(random.Random(2569).sample(ks, 12))
        if not ks:
            continue
        items = []
        for i, k in enumerate(ks):
            t, ticks = tile(k, bars[k], TR, i + 1, wr(k))
            items.append((t, ticks))
        sheet(items, fn, out, title)
        key.append("== %s -- %s (%d bars shown)" % (fn, title, len(ks)))
        for i, k in enumerate(ks):
            b = G[k]
            rs = bars[k]
            lost = [r for r in rs if GR.damage(r)]
            ticked = {id(r) for r, _ in items[i][1]}
            key.append("  %2d  %s p%d %s bar %s (system %d staff %d cell %d) group %s" % (i + 1, k[0], k[1], b["name"], b["bar"], k[2], k[3], k[4], b["group"]))
            key.append("        truth:   %s" % TB[k]["truth"])
            key.append("        written: %s" % TB[k]["written"])
            key.append("        record:  %s | export: %s" % (b["rec"], b["export"]))
            for r in lost:
                key.append("        lost: player %d beat %g %s (%s) -> %s%s | first stage: %s%s" % (
                    r["player"], r["t"], r["what"], "bar" if r["q"] is None else "%g q" % r["q"], r["verdict"],
                    (" at beat %g" % r["wt"]) if r["verdict"] == "wrong beat" and r["wt"] is not None else "",
                    r.get("first") or "-", "" if id(r) in ticked else "  [no tick: no ink located]"))
    open(os.path.join(out, "KEY.txt"), "w").write("\n".join(key) + "\n")
    print("\n".join(x for x in key if x.startswith("==")))


if __name__ == "__main__":
    main(sys.argv[1])
