"""2.547: crops from the PRINT for a seeded sample of heads the part-veto would refuse (for the lane's own eyes: boxes drawn, NOT for Sean).
usage: crops.py OUTDIR N_PER_PLATE SEED [plates]   reads scratchpad s0_*.json (`heads_veto_on_winner`, name-gated), streams the record for each head's page box
and the candidate staves' lines, renders the PDF page at 600 dpi (the dpi the record was gathered at)."""
import json, sys, random, os, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from PIL import Image, ImageDraw, ImageFont
from tools.omr.staged.judged import iter_array
from tools.omr import preprocessing as PP
R = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records")
E = "/Users/seanjohnson/Desktop/ReEngrave/library/editions/"
SC = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/2547")
PL = {"lit": ("beethoven5-litolff-mvt1-whole-20261213-night", "beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf"),
      "bra": ("brahms1-breitkopf-mvt1-whole-20261213-night", "brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"),
      "moz": ("mozart40-barenreiter-mvt1-whole-20261214-third", "mozart/symphony-40-in-g-minor-k550/mozart--symphony-40-in-g-minor-k550--barenreiter-neue-mozart-1957--imslp273434.pdf"),
      "tch": ("tchaikovsky4-jurgenson-mvt1-whole-20261215-fourth", "tchaikovsky/symphony-4-op36/tchaikovsky--symphony-4-op36--jurgenson--imslp377460.pdf")}
out, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
which = sys.argv[4].split(",") if len(sys.argv) > 4 else list(PL)
os.makedirs(out, exist_ok=True)
rnd = random.Random(seed)
F = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
k = 0
key = []
for t in which:
    rec, pdf = PL[t]
    r = json.load(open(SC / ("s0_%s.json" % t)))["range_veto"]
    pool = [x for x in r["heads_veto_on_winner"] if x["gate"] == "gated"]
    pick = rnd.sample(pool, min(n, len(pool)))
    want = {x["glyph"] for x in pick}
    staves = {c for x in pick for c in x["band_candidates"]}
    box, lines, sp = {}, {}, {}
    for o in iter_array(R / (rec + ".record.json"), "observations"):
        q = o.get("quantity")
        if q == "glyph_box" and o["subject"] in want:
            box[o["subject"]] = o
        elif q == "staff_lines" and o["subject"] in staves:
            lines[o["subject"]] = o["value"]
    imgs = {}
    for x in pick:
        g = x["glyph"]; b = box.get(g)
        if b is None:
            print("no box", g); continue
        bb = b["detail"]["bbox_page_px"]; page = int(g.split("/")[1])
        if page not in imgs:
            imgs[page] = Image.fromarray(PP.render_page(E + pdf, page, dpi=600).rgb)
        im = imgs[page]
        ys = [bb[1], bb[3]]
        for c in x["band_candidates"]:
            if lines.get(c):
                ys += [min(lines[c]), max(lines[c])]
        sp_ = (lines[x["band_candidates"][0]][-1] - lines[x["band_candidates"][0]][0]) / 4.0 if lines.get(x["band_candidates"][0]) else 30.0
        y0, y1 = int(min(ys) - 3 * sp_), int(max(ys) + 3 * sp_)
        x0, x1 = int(bb[0] - 14 * sp_), int(bb[2] + 14 * sp_)
        t_ = im.crop((x0, y0, x1, y1)).convert("RGB")
        S = max(1, min(3, int(1400 / max(1, t_.width))))
        t_ = t_.resize((t_.width * S, t_.height * S), Image.LANCZOS)
        d = ImageDraw.Draw(t_)
        d.rectangle(((bb[0] - x0) * S, (bb[1] - y0) * S, (bb[2] - x0) * S, (bb[3] - y0) * S), outline=(230, 0, 0), width=2)
        v = list(x["vetoed"].values())[0]
        lab = "#%d %s %s owner=%s part=%s midi=%s range=%s cands=%s" % (k, t, g, x["today_owner"].replace("staff/", ""), v["part"], v["midi"], v["range"], [c.replace("staff/", "") for c in x["band_candidates"]])
        T = Image.new("RGB", (max(t_.width, 1500), t_.height + 34), "white"); T.paste(t_, (0, 34))
        ImageDraw.Draw(T).text((3, 3), lab, fill=(0, 0, 0), font=F)
        T.save(os.path.join(out, "c%02d_%s.png" % (k, t)))
        key.append(dict(n=k, plate=t, glyph=g, owner=x["today_owner"], part=v["part"], midi=v["midi"], range=v["range"], cands=x["band_candidates"], position=v["position"]))
        k += 1
json.dump(key, open(os.path.join(out, "key.json"), "w"), indent=1)
print(k, "crops")
