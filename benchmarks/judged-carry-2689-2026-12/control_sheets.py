"""ROADMAP 2.689 control (scratch; read only): for 20 carried answers of different kinds, cut the POCKET tile (his page box on the
pocket render) and the FULL-SIZE crop at the carried place side by side, four to a sheet, and measure how alike the two inks are
(normalised correlation of the two crops brought to one scale). Then plant wrong mappings and show the same measure catches them.

  python3 control_sheets.py WORKTREE OUTDIR
"""
import json, random, sys, pathlib, collections
sys.path.insert(0, sys.argv[1])
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from tools.omr.preprocessing import render_page
from tools.omr.staged import plate_map as PM

WT = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
LIB = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67")
PDF = {"pocket": LIB / "beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "full": LIB / "beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf"}
SP = {"pocket": 15.75, "full": 30.75}
PAD_SP = 3.0
SIDE = 300          # display px of each crop
ORANGE = (255, 140, 0)

carried = json.loads((WT / "benchmarks/acceptance/judged-tiles-litolff-fullsize.json").read_text())["tiles"]
rng = random.Random(2689)
want = collections.OrderedDict([("duration", 6), ("not_a_note", 4), ("arc", 3), ("is_a_note", 3), ("rest", 2), ("other", 2)])
by = collections.defaultdict(list)
for t in carried:
    by[t["answer_kind"]].append(t)
pick = []
for k, n in want.items():
    pool = sorted(by[k], key=lambda t: (t["item"], t["tile"]))
    pick += rng.sample(pool, min(n, len(pool)))
pick = pick[:20]

_cache = {}


def page(which, n):
    if (which, n) not in _cache:
        if len(_cache) > 3:
            _cache.clear()
        _cache[(which, n)] = render_page(str(PDF[which]), n, dpi=600).binary
    return _cache[(which, n)]


def crop(which, n, box):
    b = page(which, n)
    pad = PAD_SP * SP[which]
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    half = max(x1 - x0, y1 - y0) / 2 + pad
    X0, Y0, X1, Y1 = int(cx - half), int(cy - half), int(cx + half), int(cy + half)
    H, W = b.shape[:2]
    canvas = np.zeros((Y1 - Y0, X1 - X0), np.uint8)
    sx0, sy0, sx1, sy1 = max(0, X0), max(0, Y0), min(W, X1), min(H, Y1)
    if sx1 > sx0 and sy1 > sy0:
        canvas[sy0 - Y0:sy1 - Y0, sx0 - X0:sx1 - X0] = b[sy0:sy1, sx0:sx1]
    ink = (canvas > 0).astype(np.float32) if canvas.max() <= 1 else (canvas > 127).astype(np.float32)
    # binary from render: ink = True/1? normalise so ink = 1
    if ink.mean() > 0.5:
        ink = 1 - ink
    rel = [(x0 - X0), (y0 - Y0), (x1 - X0), (y1 - Y0)]
    return ink, rel


def alike(a, b):
    a = cv2.resize(a, (96, 96), interpolation=cv2.INTER_AREA)
    b = cv2.resize(b, (96, 96), interpolation=cv2.INTER_AREA)
    a = cv2.GaussianBlur(a, (0, 0), 1.0)
    b = cv2.GaussianBlur(b, (0, 0), 1.0)
    a, b = a - a.mean(), b - b.mean()
    return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-9))


def to_img(ink, rel):
    h = ink.shape[0]
    im = Image.fromarray((255 - ink * 255).astype(np.uint8)).convert("RGB").resize((SIDE, SIDE), Image.LANCZOS)
    s = SIDE / h
    d = ImageDraw.Draw(im)
    d.rectangle([rel[0] * s - 2, rel[1] * s - 2, rel[2] * s + 2, rel[3] * s + 2], outline=ORANGE, width=2)
    return im


rows = []
for t in pick:
    cf = t["carried_from"]
    a, ra = crop("pocket", cf["page"], cf["page_box"])
    b, rb = crop("full", t["position"]["page"], t["position"]["page_box"])
    rows.append(dict(t=t, a=a, ra=ra, b=b, rb=rb, r=alike(a, b)))

# planted wrong mappings: (1) the index mistake -- the pocket box scaled by the page scale but on the SAME pdf page number;
# (2) the right page, the place one staff lower (a mapping off by one staff); (3) a neighbour page's map.
plants = []
for i, row in enumerate(rows[:6]):
    t = row["t"]
    cf = t["carried_from"]
    pm = PM.PlateMap.load(cf["page"])
    # (1) same page index
    _p, nb = pm.map_box(cf["page_box"])
    b1, _ = crop("full", cf["page"], nb) if cf["page"] <= 15 else (None, None)
    if b1 is not None:
        plants.append(dict(kind="same pdf page number (no N-1)", t=t, r=alike(row["a"], b1)))
    # (2) one staff lower: the staff gap on the full-size page ~ 10 spaces
    nb2 = [nb[0], nb[1] + 10.5 * SP["full"], nb[2], nb[3] + 10.5 * SP["full"]]
    b2, _ = crop("full", t["position"]["page"], nb2)
    plants.append(dict(kind="one staff lower", t=t, r=alike(row["a"], b2)))
    # (3) one bar to the right: about 8 spaces
    nb3 = [nb[0] + 8 * SP["full"], nb[1], nb[2] + 8 * SP["full"], nb[3]]
    b3, _ = crop("full", t["position"]["page"], nb3)
    plants.append(dict(kind="eight spaces to the right", t=t, r=alike(row["a"], b3)))

try:
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 15)
except Exception:
    font = ImageFont.load_default()
sheets = []
for s in range(0, len(rows), 4):
    part = rows[s:s + 4]
    H = len(part) * (SIDE + 56) + 40
    sheet = Image.new("RGB", (2 * SIDE + 60, H), "white")
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), "left: POCKET tile (imslp984073, his page box)   right: FULL-SIZE crop at the CARRIED place (imslp575951)", fill="black", font=font)
    y = 40
    for row in part:
        t = row["t"]
        cf = t["carried_from"]
        po = t["position"]
        d.text((10, y), "%s #%s  %s: %r   pocket p%d -> full p%d %d/%d/%d   alike r=%.2f" % (
            t["item"], t["tile"], t["answer_kind"], (t["answer"] or "")[:28], cf["page"], po["page"], po["system"], po["staff"], po["cell"], row["r"]),
            fill="black", font=font)
        sheet.paste(to_img(row["a"], row["ra"]), (10, y + 22))
        sheet.paste(to_img(row["b"], row["rb"]), (SIDE + 40, y + 22))
        y += SIDE + 56
    f = OUT / ("carried_%02d.png" % (s // 4 + 1))
    sheet.save(f)
    sheets.append(str(f))
summary = dict(sheets=sheets,
               carried=[dict(item=r["t"]["item"], tile=r["t"]["tile"], kind=r["t"]["answer_kind"], pocket_page=r["t"]["carried_from"]["page"],
                             full_page=r["t"]["position"]["page"], r=round(r["r"], 3)) for r in rows],
               planted=[dict(kind=p["kind"], item=p["t"]["item"], tile=p["t"]["tile"], r=round(p["r"], 3)) for p in plants])
(OUT / "control.json").write_text(json.dumps(summary, indent=1))
rs = [r["r"] for r in rows]
print("carried: n=%d  alike r min %.2f median %.2f" % (len(rs), min(rs), float(np.median(rs))))
for p in summary["planted"]:
    print("planted %-30s %s #%s r=%.2f" % (p["kind"], p["item"], p["tile"], p["r"]))
print("by kind:", collections.Counter(r["t"]["answer_kind"] for r in rows))
print("\n".join(sheets))
