"""2.595 r2 (a): the falsifying probe for way 1, offline on the pipeline's own page binary (2.593's dumpraster: `page.binary`, 600 dpi).

    python3 r2_cross_probe.py PROBE_litolff.json PROBE_brahms.json RASTER_DIR OUT_PREFIX

For each named open end (a run's end the binder left unbound, or an edge piece's inner end), follow the run's OWN curve outward: a
quadratic fitted to the run's last 2 staff spaces of traced points (ink), walked column by column up to 3 spaces past the end. Each column
at the predicted height (+-0.35 space) is read from the raster: blank / CURVE (an ink run no taller than 0.45 space, not wholly inside a
staff-line band) / LINE (wholly inside a staff-line band: rows inked over 60% of a 12-space window around the end) / THICK (taller than
0.45 space: a stem, barline, head or beam). An end CONTINUES PAST A CROSSING where a LINE or THICK stretch no wider than 0.6 space comes
within the first space and at least 0.4 space of CURVE follows it with no blank wider than the crossing; INK GOES ON where 0.4 space of
CURVE follows the end with no crossing; else it STOPS (blank) or RUNS INTO a thick mark (a head, a stem) with no curve after."""
import json, sys, os, math
import numpy as np
from PIL import Image, ImageDraw
PL_P = {"litolff": sys.argv[1], "brahms": sys.argv[2]}
RD, OUTP = sys.argv[3], sys.argv[4]
# (plate, row, side, group, label)
ENDS = [
 ("litolff", "obs:064923", "left", "G1", "Fl46 lower tie"), ("litolff", "obs:064915", "left", "G1", "Hn44"),
 ("litolff", "obs:098917", "right", "G1", "Fl49"), ("litolff", "obs:098944", "right", "G1", "Fl50 a"), ("litolff", "obs:098942", "left", "G1", "Fl50 b"),
 ("litolff", "obs:098972", "right", "G1", "Fl52"), ("litolff", "obs:098973", "left", "G1", "Fl53 a"), ("litolff", "obs:098973", "right", "G1", "Fl53 b"),
 ("litolff", "obs:098939", "left", "G1", "Ob50"), ("litolff", "obs:098949", "right", "G1", "Ob50 b"), ("litolff", "obs:098930", "right", "G1", "Hn49 a"),
 ("litolff", "obs:098940", "left", "G1", "Hn49 b"), ("litolff", "obs:098918", "left", "G1", "Fag67"),
 ("litolff", "obs:064987", "right", "G1", "Fl48 edge"), ("litolff", "obs:064986", "right", "G1", "Cl48 edge"), ("litolff", "obs:064930", "right", "G1", "Hn48 edge a"),
 ("litolff", "obs:064985", "right", "G1", "Hn48 edge b"), ("litolff", "obs:064927", "right", "G1", "Ob48 edge"), ("litolff", "obs:064984", "right", "G1", "Ob48 edge b"),
 ("litolff", "obs:064921", "right", "G1", "Fl44"), ("litolff", "obs:064964", "left", "G1", "Fl44 b"),
 ("brahms", "obs:098036", "right", "G6", "Ob8 a"), ("brahms", "obs:098060", "left", "G6", "Ob8 b"), ("brahms", "obs:098117", "left", "G6", "Cl10"),
 ("brahms", "obs:098040", "right", "G6", "Hn8"),
]
P = {k: json.load(open(v)) for k, v in PL_P.items()}
res = []
crops = []
for pl, row, side, grp, lab in ENDS:
    rw = P[pl]["rows"].get(row)
    if not rw or not rw.get("points"):
        print("no row", pl, row); continue
    pg = int(rw["subject"].split("/")[1])
    ras = np.load(os.path.join(RD, "%s_%d.npy" % (pl, pg)), mmap_mode="r")
    H, W = ras.shape
    sp = float(rw["sp"])
    pts = sorted((float(x), float(y)) for x, y in rw["points"])
    ex, ey = pts[0] if side == "left" else pts[-1]
    sel = [p for p in pts if abs(p[0] - ex) <= 2.0 * sp]
    deg = 2 if len(sel) >= 4 and (max(p[0] for p in sel) - min(p[0] for p in sel)) > 0.8 * sp else 1
    coef = np.polyfit([p[0] for p in sel], [p[1] for p in sel], deg) if len(sel) >= 2 else [0, ey]
    step = -1 if side == "left" else 1
    # staff-line rows near the end
    x0w, x1w = int(max(0, ex - 6 * sp)), int(min(W, ex + 6 * sp))
    y0w, y1w = int(max(0, ey - 6 * sp)), int(min(H, ey + 6 * sp))
    frac = np.asarray(ras[y0w:y1w, x0w:x1w]).mean(axis=1)
    linerow = np.zeros(H, bool)
    linerow[y0w:y1w] = frac > 0.6
    bands = []
    yy = y0w
    while yy < y1w:
        if linerow[yy]:
            a = yy
            while yy < y1w and linerow[yy]:
                yy += 1
            bands.append((a, yy))
        yy += 1
    lt = float(np.median([b - a for a, b in bands])) if bands else 0.12 * sp
    seq = []
    for k in range(1, int(3 * sp) + 1):
        x = int(round(ex + step * k))
        if not (0 <= x < W):
            break
        py = float(np.polyval(coef, x))
        lo, hi = int(max(0, py - 0.35 * sp)), int(min(H, py + 0.35 * sp + 1))
        col = np.asarray(ras[:, x])
        ys = np.flatnonzero(col[lo:hi])
        if not len(ys):
            seq.append("."); continue
        yc = lo + ys[np.argmin(np.abs(lo + ys - py))]
        a = yc
        while a > 0 and col[a - 1]:
            a -= 1
        b = yc
        while b < H - 1 and col[b + 1]:
            b += 1
        L = b - a + 1
        inline = any(ba - 1 <= a and b <= bb for ba, bb in bands)
        seq.append("L" if inline else ("T" if L > 0.45 * sp else "c"))
    s = "".join(seq)
    one = int(sp)
    # classify
    cls = "STOPS"
    i = 0
    while i < len(s) and s[i] == "c":
        i += 1
    if i >= 0.4 * sp:
        cls = "INK GOES ON (no crossing)"
    else:
        j = i
        while j < len(s) and s[j] == ".":
            j += 1
        k = j
        while k < len(s) and s[k] in "LT":
            k += 1
        cross_w = k - j
        if j <= one and 0 < cross_w <= 0.6 * sp:
            m = k
            gap = 0
            while m < len(s) and s[m] == "." and gap <= max(cross_w, 2):
                m += 1; gap += 1
            n = m
            while n < len(s) and s[n] == "c":
                n += 1
            if n - m >= 0.4 * sp:
                cls = "CONTINUES PAST A CROSSING (%s)" % ("line" if "L" in s[j:k] and "T" not in s[j:k] else "stem/barline" if "T" in s[j:k] else "?")
            else:
                cls = "RUNS INTO A MARK, NO CURVE AFTER"
        elif cross_w > 0.6 * sp and j <= one:
            cls = "RUNS INTO A WIDE MARK (head/beam)"
    res.append(dict(plate=pl, page=pg, row=row, side=side, group=grp, label=lab, sp=round(sp, 1), line_thick=round(lt, 1), seq=s[: int(3 * sp)], cls=cls))
    print("%-8s %-14s %-5s %-38s %s" % (pl, lab, side, cls, s[: int(2.2 * sp)]))
    # crop
    X0, X1 = int(max(0, ex - 4 * sp)), int(min(W, ex + 4 * sp)); Y0, Y1 = int(max(0, ey - 3 * sp)), int(min(H, ey + 3 * sp))
    im = Image.fromarray(np.where(np.asarray(ras[Y0:Y1, X0:X1]), 0, 255).astype(np.uint8)).convert("RGB").resize(((X1 - X0) * 2, (Y1 - Y0) * 2))
    d = ImageDraw.Draw(im)
    d.line([((x - X0) * 2, (y - Y0) * 2) for x, y in pts if X0 <= x < X1], fill=(220, 0, 0), width=1)
    d.ellipse([(ex - X0) * 2 - 4, (ey - Y0) * 2 - 4, (ex - X0) * 2 + 4, (ey - Y0) * 2 + 4], outline=(0, 0, 255))
    d.text((2, 2), "%s %s %s: %s" % (pl, lab, side, cls[:30]), fill=(0, 120, 0))
    crops.append(im)
from collections import Counter
for g in ("G1", "G6"):
    print(g, dict(Counter(r["cls"] for r in res if r["group"] == g)))
json.dump(res, open(OUTP + ".json", "w"), indent=0)
for i in range(0, len(crops), 9):
    part = crops[i:i + 9]
    w = max(c.width for c in part); h = max(c.height for c in part)
    sheet = Image.new("RGB", (3 * w, ((len(part) + 2) // 3) * h), "white")
    for k, c in enumerate(part):
        sheet.paste(c, ((k % 3) * w, (k // 3) * h))
    sheet.save("%s_%d.png" % (OUTP, i // 9))
