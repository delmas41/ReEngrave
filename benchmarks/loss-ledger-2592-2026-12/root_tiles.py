"""ROADMAP 2.592 r2 -- sheets of the ROOT NOTES (the notes and rests other lost items hang on), print only, for Sean.
A written a step off (or further); B step right, accidental wrong, or written as a rest; C one note of a chord not written;
D a note (or rest) not written, alone. One staff per tile, its clef and key at the left, the bar plus a little of each neighbour,
every tile at one scale (a staff 90 px tall), one thin red box the size of the head's ink at the place the head is printed.
A caption under each tile, outside the print. KEY.txt gives the ledger's last stage and reason.
    python3 root_tiles.py ledger.json BASE OUT_DIR"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SCR = "/private/tmp/claude-501/s/939606582134/scratchpad/"
SHEETW, STAFFH = 2640, 90
SHEETS = [("A", "A-written-a-step-off", ("note one step off", "note two or more steps off")),
          ("B", "B-accidental-wrong-or-written-as-a-rest", ("note: accidental only", "note written as a rest")),
          ("C", "C-one-note-of-a-chord-not-written", ("chord member missing",)),
          ("D", "D-a-note-not-written-alone", ("note missing alone", "rest or value"))]
WIND = re.compile(r"flute|oboe|clarinet|bassoon|fag|piccolo", re.I)
BRASS = re.compile(r"horn|trumpet|trombone|tuba|timp", re.I)


def geometry(base):
    ext, cells = {}, {}
    for plate in ("litolff", "brahms"):
        d = json.load(open(os.path.join(base, plate + ".full.json")))
        for o in d["observations"]:
            q = o["quantity"]
            if q == "staff_extent":
                p = o["subject"].split("/")
                ext[(plate, int(p[1]), int(p[2]), int(p[3]))] = [float(v) for v in o["value"]]
            elif q == "staff_lines":
                p = o["subject"].split("/")
                ext[("lines", plate, int(p[1]), int(p[2]), int(p[3]))] = [float(v) for v in o["value"]]
            elif q == "cell_box":
                p = o["subject"].split("/")
                cells[(plate,) + tuple(int(v) for v in p[1:5])] = [float(v) for v in o["value"]]
        del d
    return ext, cells


def head_box(ink, cx, cy, u):
    """the head's own ink near (cx, cy): the run of ink columns at least 0.4 space tall in a head-high band, nearest the expected x,
    no wider than a head (1.4 spaces); its rows. None when no such ink."""
    y0, y1 = int(cy - 0.55 * u), int(cy + 0.55 * u) + 1
    x0, x1 = int(cx - 1.3 * u), int(cx + 1.3 * u) + 1
    band = ink[y0:y1, x0:x1]
    colh = band.sum(axis=0) >= 0.4 * u
    segs, a = [], None
    for i, v in enumerate(list(colh) + [False]):
        if v and a is None:
            a = i
        elif not v and a is not None:
            if i - a >= 0.5 * u:
                segs.append((a, i))
            a = None
    if not segs:
        return None
    rx = cx - x0
    a, b = min(segs, key=lambda s: 0 if s[0] <= rx <= s[1] else min(abs(s[0] - rx), abs(s[1] - rx)))
    if b - a > 1.4 * u:                      # two heads side by side, or a head and its neighbour: one head's width nearest x
        if abs(a - rx) <= abs(b - rx):
            b = a + int(1.4 * u)
        else:
            a = b - int(1.4 * u)
    sub = band[:, a:b]
    rows = np.nonzero(sub.sum(axis=1) >= 0.25 * (b - a))[0]
    if not len(rows):
        return None
    return [x0 + a, y0 + rows.min(), x0 + b, y0 + rows.max() + 1]


def features(r):
    pos = r.get("staff_pos")
    ledger = pos is not None and (pos < -1 or pos > 9)
    m = re.search(r"([A-G](?:bb|b|#|x|n)?-?\d+)", r.get("sub") or "")
    p = m.group(1) if m else ""
    tok = [t for t in (r.get("truth_bar") or "").split() if p and p in t.replace("n", "")]
    hollow = any(re.search(r"/(1|2)\b", t) for t in tok)
    second = any(c.startswith("notehead") for c in r.get("other_boxes") or [])
    sn = r.get("staff_name") or r["where"]
    fam = 0 if WIND.search(sn) else 1 if BRASS.search(sn) else 2
    return dict(ledger=ledger, hollow=hollow, second=second, fam=fam)


def tile(r, ext, cells, cache):
    k = (r["plate"], r["page"])
    if k not in cache:
        a = np.load(SCR + "rgb_%s_%d.npy" % k)
        g = a.mean(axis=2) if a.ndim == 3 else a
        cache[k] = (a, g < 140)
    a, ink = cache[k]
    u = r["u"]
    w = r["window"]
    cx, cy = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
    box = head_box(ink, cx, cy, u) if r["kind"] == "note" else None
    if box is None:            # a rest, or no head ink found: a head-sized box at the place
        box = [cx - 0.65 * u, cy - 0.5 * u, cx + 0.65 * u, cy + 0.5 * u] if r["kind"] == "note" else \
            [cx - 0.7 * u, w[1] + 1.3 * u, cx + 0.7 * u, w[3] - 1.3 * u]
    cb = cells.get((r["plate"], r["page"], r["system"], r["staff"], r["cell"]))
    e = ext.get((r["plate"], r["page"], r["system"], r["staff"]))
    # the staff's lines: the window of a rest spans the staff +-1.5 sp; of a note we take the staff from the cell
    top = cb[1] if cb else w[1] - 4 * u
    staff_top = (w[1] + 1.5 * u) if r["kind"] == "rest" else None
    Ls = ext.get(("lines", r["plate"], r["page"], r["system"], r["staff"]))
    st, sb = (Ls[0], Ls[-1]) if Ls else (cy - 2 * u, cy + 2 * u)
    y0 = int(max(0, min(box[1] - 2.5 * u, st - 4.0 * u)))
    y1 = int(min(a.shape[0], max(box[3] + 2.5 * u, sb + 4.0 * u)))
    bx0 = int(max(0, (cb[0] if cb else box[0] - 10 * u) - 3 * u))
    bx1 = int(min(a.shape[1], (cb[2] if cb else box[2] + 10 * u) + 3 * u))
    parts = []
    if e and bx0 > e[0] + 10 * u:
        parts.append(Image.fromarray(a[y0:y1, int(max(0, e[0] - 0.5 * u)):int(e[0] + 10 * u)].astype(np.uint8)).convert("RGB"))
    right = Image.fromarray(a[y0:y1, bx0:bx1].astype(np.uint8)).convert("RGB")
    ImageDraw.Draw(right).rectangle([box[0] - bx0 - 1, box[1] - y0 - 1, box[2] - bx0, box[3] - y0], outline=(220, 0, 0), width=2)
    parts.append(right)
    W = sum(p.width for p in parts) + 12 * (len(parts) - 1)
    im = Image.new("RGB", (W, y1 - y0), "white")
    x = 0
    for p in parts:
        im.paste(p, (x, 0))
        x += p.width + 12
    s = STAFFH / (4 * u)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    return im, [int(v) for v in box]


def caption(r):
    bar = r["where"].split(" bar ")
    got = r.get("got") or "nothing"
    printed = r.get("truth")
    if r["bt_kind"] == "value":
        printed = "%s, %s quarter(s) long" % (r["sub"].split()[-1], printed)
        got = "%s quarter(s) long" % got if r.get("got") else "nothing"
    return "%s bar %s -- printed: %s -- we wrote: %s" % (bar[0], bar[1] if len(bar) > 1 else "?", printed, got)


def main(path, base, outdir):
    L = json.load(open(path))["lost"]
    idx = {json.dumps([r["bt_kind"], r["page"], r["system"], r["staff"], r["cell"], r["sub"]]): r for r in L}
    roots = {}
    for r in L:
        if r.get("hangs_on"):
            k = json.dumps(r["hangs_on"])
            roots.setdefault(k, [idx[k], 0])[1] += 1
    ext, cells = geometry(base)
    cache = {}
    font = ImageFont.load_default()
    os.makedirs(outdir, exist_ok=True)
    key = ["ROADMAP 2.592 round 2 -- the ROOT notes: every note or rest that other lost items hang on (%d roots, %d items hang on them)."
           % (len(roots), sum(n for _, n in roots.values())),
           "Litolff p2, p3 (re-exported saved record) and Brahms p1 (re-adjudicated on main, the lanes' driver). PRINT ONLY. One thin red",
           "box per tile is OURS: the head's own ink found at the place his answer puts the note (or a head-sized box there when no head ink",
           "is found: marked 'place only'). The caption under each tile is outside the print. Per tile: the ledger's last stage and reason.", ""]
    for code, name, losses in SHEETS:
        rows = [(r, n) for r, n in roots.values() if r.get("loss") in losses]
        rows.sort(key=lambda rn: (rn[0]["plate"] != "litolff", features(rn[0])["fam"], not features(rn[0])["ledger"],
                                  not features(rn[0])["hollow"], not features(rn[0])["second"], rn[0]["page"], rn[0]["where"]))
        tiles = []
        key.append("=== %s.png -- %d roots" % (name, len(rows)))
        for i, (r, n) in enumerate(rows, 1):
            im, box = tile(r, ext, cells, cache)
            tiles.append((im, "%d. %s" % (i, caption(r))))
            f = features(r)
            key.append("%2d  %s p%d %s %s | %s | %d hang on it | last stage %s, %s: %s | %s%s%s | box %s" % (
                i, r["plate"], r["page"], r["where"], r["sub"], caption(r), n, r["last_stage"], r["reason"], r["why"][:110],
                "ledger lines " if f["ledger"] else "", "hollow " if f["hollow"] else "", "head beside it" if f["second"] else "", box))
        # flow the tiles into rows, at one scale, each with its caption under it
        pad, capH = 24, 22
        lines, cur, cw = [], [], 0
        for im, cap in tiles:
            tw = max(im.width, 8 * len(cap))
            if cur and cw + tw + pad > SHEETW - 2 * pad:
                lines.append(cur)
                cur, cw = [], 0
            cur.append((im, cap, tw))
            cw += tw + pad
        if cur:
            lines.append(cur)
        H = sum(max(im.height for im, _, _ in ln) + capH + pad for ln in lines) + pad
        sheet = Image.new("RGB", (SHEETW, H), "white")
        d = ImageDraw.Draw(sheet)
        y = pad
        for ln in lines:
            x = pad
            h = max(im.height for im, _, _ in ln)
            for im, cap, tw in ln:
                sheet.paste(im, (x, y))
                d.text((x, y + im.height + 4), cap, fill=(0, 0, 0), font=font)
                x += tw + pad
            y += h + capH + pad
        sheet.save(os.path.join(outdir, name + ".png"))
        key.append("")
    open(os.path.join(outdir, "KEY.txt"), "w").write("\n".join(key) + "\n")
    print("\n".join(key))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
