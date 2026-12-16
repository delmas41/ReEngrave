"""ROADMAP 2.563 r2 part A -- the same marks cut again, showing the READER'S OWN recorded boxes (Sean 2026-12-16 asked whether round
1's red boxes were the reader's; they were ours). Each tile: the PRINT at 600 dpi, one staff, the whole bar, clef and key pasted at the
left; EVERY recorded notehead or rest box of that staff's bar drawn thin at its true recorded size and place (`glyph_box`
bbox_page_px; the unboxed rest readers' own page boxes):
    green  = the box the file wrote a note or rest from
    orange = a detector box refused or dropped (not written)
    blue   = a rescue reader's box (stem-end head, low-confidence look, empty-bar rest search, rest-shape reader) not written
and ONE small red tick above the staff over the lost mark. Nothing else of ours. KEY.txt beside the sheets (never drawn).

    python3 r2_tiles.py OUT_DIR"""
import json, os, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import feats  # noqa: E402
from ledger import PLATES, written  # noqa: E402
from tiles import page_index, img, clef_key_end, pick, FONT  # noqa: E402
import pickle

GREEN, ORANGE, BLUE, RED = (0, 150, 0), (235, 120, 0), (31, 111, 235), (210, 0, 0)
RESCUE = {"yolo_rescue_stem_head", "yolo_rescue_lowconf"}
UNBOXED = {"empty_bar_rest_search"}   # the rest-shape reader's candidate windows are scores, not finds: left out
_W, _R = {}, {}


def W_(plate):
    if plate not in _W:
        _W[plate] = written(PLATES[plate]["xml"])
        X = pickle.load(open(PLATES[plate]["x"], "rb"))
        _R[plate] = {o["subject"]: o.get("reader") for o in X["obs"]["glyph_box"]}
    return _W[plate], _R[plate]


def boxes_of_bar(r):
    """every recorded head / rest box of the lost mark's own staff bar, with its colour and a short word for KEY"""
    P = page_index(r["plate"], r["page"])
    W, R = W_(r["plate"])
    cell = (r["system"], r["staff"], r["cell"])
    out = []
    for s, g in P.G.items():
        if tuple(g["key"]) != cell or g["cat"] not in ("notehead", "rest"):
            continue
        rd = R.get(s)
        if s in W:
            col, why = GREEN, "written"
        elif rd in RESCUE:
            col, why = BLUE, "rescue reader %s, not written" % rd
        else:
            ref = P.refused(s)
            own = P.live(s, "glyph_owner")
            if ref:
                why = "refused: %s" % ref["reason"]
            elif own and own["outcome"] == "decided" and str(own["value"]).strip("'") != "staff/%d/%d/%d" % (r["page"], r["system"], r["staff"]):
                # a head of the next staff seen in this bar's cut and given to its own staff is that staff's mark: not drawn,
                # unless it stands unread (an unread box still holds the bar it was found in)
                unread = (P.live(s, "notehead_is_not_a_notehead") or {}).get("reason") == "wide_box_unread"
                if not unread:
                    continue
                why = "given to %s, but left unread (wide_box_unread)" % str(own["value"]).strip("'")
            else:
                why = "not written"
            col = ORANGE
        out.append((s, g["cls"], g["box"], col, why, rd))
    for b in P.boxed:
        sub, rd, bx = b[0], b[1], b[2]
        if rd not in UNBOXED or str(b[3]) in ("False", "None"):
            continue
        k = sub.split("/")
        if tuple(int(v) for v in k[2:5]) != cell:
            continue
        col = GREEN if sub in W else BLUE
        out.append((sub, rd, [float(v) for v in bx], col, "written" if sub in W else "%s, not written" % rd, rd))
    return out


def tile(r, label):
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
    bars = boxes_of_bar(r)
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
    lw = max(1, int(round(0.09 * u)))
    for _s, _c, b, col, _w, _r in sorted(bars, key=lambda t: {GREEN: 0, BLUE: 1, ORANGE: 2}[t[3]]):
        d.rectangle([b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0], outline=col, width=lw)
    tx = r["x_est"] if r.get("x_est") is not None else cx
    d.rectangle([tx - x0 - lw, tick_y0 - y0, tx - x0 + lw, tick_y1 - y0], fill=RED)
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


def sheet(items, fn, out):
    tiles = []
    for r, label in items:
        T, _ = tile(r, label)
        T.save(os.path.join(out, "%s_tile_%s.png" % (fn[:-4], label.replace(".", "_"))))
        tiles.append(T)
    cols = 3
    cw = min(1100, max(t.width for t in tiles))
    tiles = [t if t.width <= cw else t.resize((cw, int(t.height * cw / t.width)), Image.LANCZOS) for t in tiles]
    rows_h = [max(t.height for t in tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
    S = Image.new("RGB", (cols * (cw + 24) + 24, sum(rows_h) + 24 * (len(rows_h) + 1)), "white")
    y = 24
    for ri, i in enumerate(range(0, len(tiles), cols)):
        for j, t in enumerate(tiles[i:i + cols]):
            S.paste(t, (24 + j * (cw + 24), y))
            ImageDraw.Draw(S).rectangle([24 + j * (cw + 24) - 2, y - 2, 24 + j * (cw + 24) + t.width + 1, y + t.height + 1],
                                        outline=(180, 180, 180), width=2)
        y += rows_h[ri] + 24
    S.save(os.path.join(out, fn))


def main(out):
    os.makedirs(out, exist_ok=True)
    D = json.load(open("ledger.json"))
    lost = [r for r in D["lost"] if r.get("ink_box")]
    alive = [r for r in lost if not r.get("written_elsewhere")]
    F = {r["id"]: (feats(r) or {}) for r in lost}
    A = "H123 ANY other box (any kind, any status) over its ink"
    B = "H6 two voices in the bar"
    g1 = [r for r in alive if F[r["id"]].get(A) and not F[r["id"]].get(B)]
    g3 = [r for r in alive if not F[r["id"]].get(A) and not F[r["id"]].get(B)]
    s3 = pick(g3)                                   # the twelve he saw, in his numbering
    rest3 = sorted([r for r in g3 if r["id"] not in {x["id"] for x in s3}], key=lambda r: r["id"])
    s1 = pick(g1)
    itemsA = [(r, str(i + 1)) for i, r in enumerate(s3)]
    itemsB = [(r, str(13 + i)) for i, r in enumerate(rest3)] + [(s1[i - 1], "S1-%d" % i) for i in (1, 2, 9)]
    sheet(itemsA, "r2_sheetA.png", out)
    sheet(itemsB, "r2_sheetB.png", out)
    key = ["r2_sheetA.png = his sheet 3, the same twelve marks, same numbers; r2_sheetB.png = sheet 3's group, the three he was not shown "
           "(13-15), and his sheet 1 tiles 1, 2, 9 (S1-1, S1-2, S1-9).",
           "Colours: green = the reader's box the file wrote; orange = a detector box refused or dropped; blue = a rescue reader's box not "
           "written (stem-end head, low-confidence look, empty-bar rest search); red tick above the staff = the lost mark. Every box is drawn at its recorded size and place.", ""]
    for r, label in itemsA + itemsB:
        _T, bars = tile(r, label)
        key.append("%-5s %s p%d %s beat %g: truth %s%s | ledger %s" % (label, r["plate"], r["page"], r["where"], r["onset"], r["pitch"] or "rest",
                                                                       (" value %g" % r["value_q"]) if r.get("value_q") else " (whole bar)", r["id"]))
        for s, c, b, col, why, rd in sorted(bars, key=lambda t: t[2][0]):
            key.append("        %-7s %-24s %-22s %4.0f..%4.0f x %4.0f..%4.0f  %s" % (
                {GREEN: "green", ORANGE: "orange", BLUE: "blue"}[col], s, c, b[0], b[2], b[1], b[3], why))
    open(os.path.join(out, "KEY_boxes.txt"), "w").write("\n".join(key) + "\n")
    print(len(itemsA), len(itemsB))


if __name__ == "__main__":
    main(sys.argv[1])
