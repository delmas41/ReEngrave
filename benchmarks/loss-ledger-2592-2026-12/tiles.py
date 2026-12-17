"""ROADMAP 2.592 -- print sheets for Sean, one per biggest cross-kind likeness, 12 tiles each, kinds mixed. PRINT ONLY: each tile is
the staff's own start (clef and key) beside the bar, cut from the page raster the pipeline read; the only thing drawn is one thin
box at the lost mark (OURS: drawn by this lane, see KEY.txt for how), and the tile's number in the white margin above it.
    python3 tiles.py ledger.json BASE OUT_DIR"""
import collections
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SCR = "/private/tmp/claude-501/s/939606582134/scratchpad/"
SHEETS = [("T1", "1-two-marks-at-one-place"), ("T3", "2-arc-not-tied-to-its-notes"), ("T2", "3-time-of-the-bar"),
          ("T5", "4-read-then-held-by-a-rule")]
UNDER = ("dynamic", "word", "hairpin")


def extents(base):
    ext = {}
    for plate in ("litolff", "brahms"):
        d = json.load(open(os.path.join(base, plate + ".full.json")))
        for o in d["observations"]:
            if o["quantity"] == "staff_extent":
                p = o["subject"].split("/")
                ext[(plate, int(p[1]), int(p[2]), int(p[3]))] = [float(v) for v in o["value"]]
        del d
    return ext


def tight(ink, box):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    sub = ink[max(0, y0):y1, max(0, x0):x1]
    if sub.sum() == 0:
        return box
    ys, xs = np.nonzero(sub)
    return [max(0, x0) + xs.min() - 1, max(0, y0) + ys.min() - 1, max(0, x0) + xs.max() + 1, max(0, y0) + ys.max() + 1]


def mark_box(r, ink):
    """the box drawn round the lost mark: a note's head (the ink in a head-sized window at its staff position); otherwise the box of
    its own kind that our readers put there, else the ink inside the lane's search window."""
    u = r["u"]
    w = r["window"]
    if r["kind"] == "note":
        cx, cy = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
        return tight(ink, [cx - 0.75 * u, cy - 0.55 * u, cx + 0.75 * u, cy + 0.55 * u]), "head-sized window at its staff position, tightened to the ink"
    for b in r.get("own_boxes") or []:
        return b["box"], "the box our reader (%s) drew there" % b["cls"]
    for b in r.get("readers") or []:
        return b["box"], "the box our %s reader drew there" % b["q"]
    for a in r.get("arc_runs") or []:
        e = a["ends"]
        return [min(e[0][0], e[1][0]), min(e[0][1], e[1][1]) - 0.6 * u, max(e[0][0], e[1][0]), max(e[0][1], e[1][1]) + 0.6 * u], "our page-arc run's ends"
    return tight(ink, w), "the lane's search window, tightened to the ink in it"


def tile(r, ext, ink_cache):
    k = (r["plate"], r["page"])
    if k not in ink_cache:
        a = np.load(SCR + "rgb_%s_%d.npy" % k)
        ink_cache[k] = (a, (a.mean(axis=2) if a.ndim == 3 else a) < 140)
    a, ink = ink_cache[k]
    u = r["u"]
    e = ext.get((r["plate"], r["page"], r["system"], r["staff"]))
    w = r["window"]
    box, how = mark_box(r, ink)
    top = min(w[1], box[1]) - 4.5 * u
    bot = max(w[3], box[3]) + (6.5 if r["kind"] in UNDER else 4.5) * u
    lines_top = w[1]
    y0, y1 = int(max(0, top)), int(min(a.shape[0], bot))
    # the bar part: the mark with room either side
    bx0 = int(max(0, min(box[0], w[0]) - 9 * u))
    bx1 = int(min(a.shape[1], max(box[2], w[2]) + 9 * u))
    right = Image.fromarray(a[y0:y1, bx0:bx1].astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(right)
    d.rectangle([box[0] - bx0 - 2, box[1] - y0 - 2, box[2] - bx0 + 2, box[3] - y0 + 2], outline=(220, 0, 0), width=2)
    parts = []
    if e and bx0 > e[0] + 10 * u:
        cx0 = int(max(0, e[0] - 0.5 * u))
        left = Image.fromarray(a[y0:y1, cx0:int(e[0] + 10 * u)].astype(np.uint8)).convert("RGB")
        parts.append(left)
    parts.append(right)
    W = sum(p.width for p in parts) + 14 * (len(parts) - 1)
    im = Image.new("RGB", (W, y1 - y0), "white")
    x = 0
    for i, p in enumerate(parts):
        im.paste(p, (x, 0))
        x += p.width
        if i < len(parts) - 1:
            x += 14       # a white gap: the staff's start, then the bar
    return im, [round(v) for v in box], how


def placeable(r):
    """a tile only where our box can be put on the mark: a note's head; a mark with a box of its own kind on its staff; an arc run"""
    if r["kind"] == "note":
        return True
    if r.get("arc_runs") or r.get("own_boxes"):
        return True
    return bool(r.get("readers")) and r["kind"] not in ("hairpin",) and r["verdict"] != "wrong"


def pick(rows, n=12):
    """mix kinds (round robin over kinds, largest first), hidden first, one tile per bar"""
    byk = collections.defaultdict(list)
    alt = collections.Counter()
    for r in sorted([r for r in rows if placeable(r)], key=lambda r: (r.get("seen") != "hidden", r["where"].split(" bar")[-1], r["plate"])):
        byk[r["kind"]].append(r)
    order = sorted(byk, key=lambda k: -len(byk[k]))
    out, bars = [], set()
    while len(out) < n and any(byk.values()):
        for k in order:
            while byk[k]:
                r = byk[k].pop(0)
                key = (r["plate"], r["page"], r["where"])
                if key in bars:
                    continue
                bars.add(key)
                out.append(r)
                break
            if len(out) >= n:
                break
    return out


def main(path, base, outdir):
    d = json.load(open(path))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from analyze import theme
    rows = [r for r in d["lost"] if r["reason"] != "lost_with_its_note" and r.get("window")]
    for r in rows:
        r["theme"] = theme(r)
    ext = extents(base)
    cache = {}
    key = ["ROADMAP 2.592 -- print sheets of the one ledger (Litolff p2, p3; Brahms p1; today's main). PRINT ONLY.",
           "Each tile: the staff's own start (clef and key), a white gap, then the bar. ONE THIN RED BOX on each tile is OURS (this lane drew",
           "it to show where the lost or wrong mark is; how, per tile, below). Nothing else of ours is drawn. 'his answer' = his bar truth;",
           "'we wrote' = the written file ('' = nothing written). Hidden = nothing in our file marks that bar.", ""]
    font = ImageFont.load_default()
    for t, name in SHEETS:
        sel = pick([r for r in rows if r.get("theme") == t])
        tiles = []
        key.append("=== SHEET %s.png -- %s (%d in the group; %d tiles)" % (name, t, sum(1 for r in rows if r.get("theme") == t), len(sel)))
        for i, r in enumerate(sel, 1):
            im, box, how = tile(r, ext, cache)
            tiles.append(im)
            key.append("%2d  %s p%d %s, %s %s -- his answer: %s; we wrote: %s; %s. Box: %s %s. [%s / %s]" % (
                i, r["plate"].capitalize(), r["page"], r["where"], r["kind"], r["sub"], r.get("truth"), r.get("got") or "nothing",
                r.get("seen") or "", how, box, r["last_stage"], r["reason"]))
        # sheet: 2 columns, each tile scaled to the column width, its number in the white margin above it
        colw = 1300
        scaled = []
        for im in tiles:
            s = min(1.0, colw / im.width)
            scaled.append(im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS))
        rows_h = []
        for j in range(0, len(scaled), 2):
            rows_h.append(max(s.height for s in scaled[j:j + 2]) + 34)
        sheet = Image.new("RGB", (2 * colw + 40, sum(rows_h) + 20), "white")
        dr = ImageDraw.Draw(sheet)
        y = 10
        for j in range(0, len(scaled), 2):
            for c, s in enumerate(scaled[j:j + 2]):
                x = 10 + c * (colw + 20)
                dr.text((x, y + 4), "%d" % (j + c + 1), fill=(0, 0, 0), font=font)
                sheet.paste(s, (x, y + 30))
            y += rows_h[j // 2]
        os.makedirs(outdir, exist_ok=True)
        sheet.save(os.path.join(outdir, name + ".png"))
        key.append("")
    open(os.path.join(outdir, "KEY.txt"), "w").write("\n".join(key) + "\n")
    print("\n".join(key))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
