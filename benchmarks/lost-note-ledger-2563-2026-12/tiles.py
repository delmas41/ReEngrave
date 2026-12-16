"""ROADMAP 2.563 -- the sheets for Sean. Each tile: the PRINT at 600 dpi (the page raster the pipeline read is the PDF rendered at
600 dpi), one staff, the whole bar and a little of its neighbours, the staff's own clef and key pasted at the left when the bar is
far from them; ONE thin box just outside the lost mark's ink; a large tile number in the white margin above the print.
Nothing else of ours is drawn. 12 tiles a sheet, seeded; KEY.txt beside the sheets (for the manager, never drawn).

    python3 tiles.py LEDGER_DIR OUT_DIR"""
import collections
import json
import os
import pickle
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import feats  # noqa: E402
from ledger import PLATES, Page  # noqa: E402

SCR = "/private/tmp/claude-501/s/939606582134/scratchpad/"
SEED = 2563
FONT = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 64)
BOX = (200, 0, 0)            # one colour, the only thing drawn; "the boxed mark"
_P, _IMG = {}, {}


def page_index(plate, pg):
    if (plate, pg) not in _P:
        _P[(plate, pg)] = Page(pickle.load(open(PLATES[plate]["x"], "rb")), pg)
    return _P[(plate, pg)]


def img(plate, pg):
    if (plate, pg) not in _IMG:
        _IMG[(plate, pg)] = Image.fromarray(np.load(SCR + "rgb_%s_%d.npy" % (plate, pg))).convert("RGB")
    return _IMG[(plate, pg)]


def clef_key_end(P, st, u):
    """x where the staff's opening clef + key signature end (from the boxes of the system's first bar)"""
    xs = [g["box"][2] for g in P.G.values() if g["key"][:2] == st and g["key"][2] == 0
          and (g["cat"] == "clef" or g["cls"] in ("keyFlat", "keySharp", "keyNatural"))]
    ex = P.extent.get(st)
    if not ex:
        return None
    k = (max(xs) + 0.4 * u) if xs else ex[0] + 5 * u
    return min(max(k, ex[0] + 3.5 * u), ex[0] + 10 * u)


def tile(r, n):
    P = page_index(r["plate"], r["page"])
    st = (r["system"], r["staff"])
    u = P.sp.get(st, 16.0)
    L = P.lines[st]
    core = r["ink_box"]
    xs = sorted(P.barx.get(st, set()))
    cx = (core[0] + core[2]) / 2
    lb = [x for x in xs if x <= cx - 0.2 * u]
    rb = [x for x in xs if x >= cx + 0.2 * u]
    cb = P.cells[(r["system"], r["staff"], r["cell"])]
    lx = lb[-1] if lb else cb[0]
    rx = rb[0] if rb else cb[2]
    x0 = lx - 2.5 * u
    x1 = rx + 2.5 * u
    if x1 - x0 < 14 * u:
        c = (x0 + x1) / 2
        x0, x1 = c - 7 * u, c + 7 * u
    y0 = min(L[0] - 3.5 * u, core[1] - 1.5 * u)
    y1 = max(L[-1] + 3.5 * u, core[3] + 1.5 * u)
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
    lw = max(2, int(round(0.12 * u)))
    gap = max(2, int(round(0.15 * u)))
    bx = [core[0] - x0 - gap - lw, core[1] - y0 - gap - lw, core[2] - x0 + gap + lw, core[3] - y0 + gap + lw]
    d.rectangle(bx, outline=BOX, width=lw)
    pieces.append(main)
    sep = int(0.6 * u)
    W = sum(p.width for p in pieces) + sep * (len(pieces) - 1)
    H = max(p.height for p in pieces)
    body = Image.new("RGB", (W, H), "white")
    x = 0
    for i, p in enumerate(pieces):
        body.paste(p, (x, 0))
        x += p.width + sep
        if i < len(pieces) - 1:          # a thin grey gap says "pasted": the staff's own opening, then its bar
            ImageDraw.Draw(body).rectangle([x - sep, 0, x - 1, H], fill=(255, 255, 255))
    # scale so a staff space is 28 px on the sheet (Litolff and Brahms the same size to the eye)
    s = 28.0 / u
    body = body.resize((max(1, int(body.width * s)), max(1, int(body.height * s))), Image.LANCZOS)
    T = Image.new("RGB", (body.width, body.height + 80), "white")
    T.paste(body, (0, 80))
    ImageDraw.Draw(T).text((6, 2), str(n), fill=(0, 0, 0), font=FONT)
    return T


def sheet(rows, title_file, out_dir, sheet_no):
    tiles = [tile(r, i + 1) for i, r in enumerate(rows)]
    for i, t in enumerate(tiles):
        t.save(os.path.join(out_dir, "s%d_tile%02d.png" % (sheet_no, i + 1)))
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
    S.save(os.path.join(out_dir, title_file))


def pick(rows, n=12):
    rows = sorted(rows, key=lambda r: r["id"])
    if len(rows) > n:
        rows = random.Random(SEED).sample(rows, n)
    return sorted(rows, key=lambda r: (r["plate"], r["page"], r["system"], r["staff"], r["cell"], r["onset"]))


def main(ld, out):
    os.makedirs(out, exist_ok=True)
    D = json.load(open(os.path.join(ld, "ledger.json")))
    lost = [r for r in D["lost"] if r.get("ink_box")]
    alive = [r for r in lost if not r.get("written_elsewhere")]
    F = {r["id"]: (feats(r) or {}) for r in lost}
    A = "H123 ANY other box (any kind, any status) over its ink"
    B = "H6 two voices in the bar"
    groups = [
        ("another mark's box lies over its ink, one player", [r for r in alive if F[r["id"]].get(A) and not F[r["id"]].get(B)]),
        ("two voices in the bar", [r for r in alive if F[r["id"]].get(B)]),
        ("no other box over its ink, one voice", [r for r in alive if not F[r["id"]].get(A) and not F[r["id"]].get(B)]),
        ("in the file, but at another beat of its bar", [r for r in lost if r.get("written_elsewhere")]),
        ("kept to the end, dropped at export", [r for r in alive if r["last_alive"].startswith("INFER")]),
        ("no box drawn, its ink on the page", [r for r in alive if r["last_alive"].startswith("never")]),
        ("its box given to another staff", [r for r in alive if "gave it to" in r["killer"]]),
    ]
    key = []
    for i, (name, rows) in enumerate(groups):
        sel = pick(rows)
        if not sel:
            continue
        fn = "sheet%d.png" % (i + 1)
        sheet(sel, fn, out, i + 1)
        key.append("== %s  (group: %s; %d in the group, %d shown, seed %d)%s" % (fn, name, len(rows), len(sel), SEED,
                                                                                "  FIRST FOUR" if i < 4 else "  held back"))
        for j, r in enumerate(sel):
            key.append("  %2d  %s p%d %s (system %d staff %d cell %d) beat %g: truth %s%s  | ledger %s | died: %s | %s" % (
                j + 1, r["plate"], r["page"], r["where"], r["system"], r["staff"], r["cell"], r["onset"],
                r["pitch"] or "rest", (" value %g" % r["value_q"]) if r.get("value_q") else " (whole bar)", r["id"], r["last_alive"],
                r["killer"][:120]))
    open(os.path.join(out, "KEY.txt"), "w").write("\n".join(key) + "\n")
    print("\n".join(k for k in key if k.startswith("==")))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
