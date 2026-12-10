"""ROADMAP 2.403 census: sample red bars (seed 20261208, 40 per plate) and cut a print crop per bar.
The crop is the print only; a white strip under it carries event numbers at each written event's x, and the caption
(under the strip) is our written sequence as text. usage: crops.py PLATE(litolff|brahms) [N=40] [SEED=20261208]"""
import json, pathlib, random, sys
sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFont
from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as L

plate = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 40; SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 20261208
P = L.PLATES[plate]; U = P["unit"]; PDF = str(L.LIB / P["pdf"])
D = L.LIB / "_shared-records/overnight-20261208-night/compare/rank"
bars = json.load(open(D / ("%s.tag-all.report.json" % plate)))["bars_written_red"]["bars_list"]
hosts = json.load(open(D / ("%s.tag-all.symbols.json" % plate)))["hosts"]
box = {h["rg"]: h for h in hosts}
# bars whose rows carry no glyph id are doubled-staff copies (Litolff: 21 of 248) -- no ink of their own to crop; not sampled
bars = [b for b in bars if any(r.get("glyph") in box for r in b["rows"])]
print(plate, "locatable red bars:", len(bars))
bymeas = {}
for h in hosts:
    bymeas.setdefault((h["page"], h["part"], str(h["measure"])), []).append(h)
rng = random.Random(SEED)
idx = sorted(rng.sample(range(len(bars)), N))
out = pathlib.Path("out/print/note-length-census") / plate; out.mkdir(parents=True, exist_ok=True)
font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 15)
cache = {}
key = []
sheets = []
for n, i in enumerate(idx):
    b = bars[i]; pg = b["page"]
    if pg not in cache:
        cache.clear(); cache[pg] = Image.fromarray(render_page(PDF, pg, dpi=600).rgb).convert("RGB")
    im = cache[pg]
    ev = [box[r["glyph"]] for r in b["rows"] if r["glyph"] in box]
    x0 = min(h["box"][0] for h in ev); x1 = max(h["box"][2] for h in ev)
    ys = [h["box"][1] for h in ev] + [h["box"][3] for h in ev]; cy = (min(ys) + max(ys)) / 2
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
    X0 = max(X0, x0 - 16 * U); X1 = min(X1, x1 + 14 * U)
    c = im.crop((int(X0), int(cy - half), int(X1), int(cy + half)))
    s = 2.6 if plate == "litolff" else 1.3
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    strip = Image.new("RGB", (c.width, 22), "white"); d = ImageDraw.Draw(strip)
    seq = []
    order = sorted(range(len(b["rows"])), key=lambda k: (box[b["rows"][k]["glyph"]]["cx"] if b["rows"][k]["glyph"] in box else 0))
    for e, k in enumerate(order, 1):
        r = b["rows"][k]; h = box.get(r["glyph"])
        if h:
            d.text(((h["cx"] - X0) * s - 4, 3), str(e), fill="black", font=font)
        dots = len((h or {}).get("sub", {}).get("dot", []))
        seq.append("%d:%s%s%s%s" % (e, r.get("type", "?"), "." * dots, "(rest)" if r.get("kind") == "rest" else " " + str(r.get("pitch")), "*" if r.get("status") == "GUESSED" else ""))
    cap1 = "#%02d %s p%d sys%d staff%d m%s want %sq counted %s %s" % (n, plate[:3], pg, b["system"], b["staff"], b["measure"], b["want_quarters"], b["counted_quarters"], "2VOICE" if b["two_voice"] else "")
    cap2 = " ".join(seq)
    cw = max(c.width, 1000)
    img = Image.new("RGB", (cw, c.height + 22 + 44), "white"); img.paste(c, (0, 0)); img.paste(strip, (0, c.height))
    dd = ImageDraw.Draw(img)
    dd.text((2, c.height + 24), cap1, fill="black", font=font)
    dd.text((2, c.height + 42), cap2[:140], fill=(0, 0, 150), font=font)
    f = "%s_%02d_p%02d_m%s.png" % (plate[:3], n, pg, b["measure"]); img.save(out / f)
    key.append(dict(n=n, file=f, page=pg, system=b["system"], staff=b["staff"], measure=b["measure"], part=b["part"], want=b["want_quarters"],
                    counted=b["counted_quarters"], two_voice=b["two_voice"], doubled=b["doubled_staff_copy"], seq=seq))
    sheets.append(img)
json.dump(key, open(out / "key.json", "w"), indent=1)
for k in range(0, len(sheets), 3):
    g = sheets[k:k + 3]; W = max(i.width for i in g); H = sum(i.height + 6 for i in g)
    sh = Image.new("RGB", (W, H), (200, 200, 200)); y = 0
    for i in g:
        sh.paste(i, (0, y)); y += i.height + 6
    sh.save(out / ("sheet_%02d.png" % (k // 3)))
print(plate, len(idx), "bars; seed", SEED, "->", out)
