import json
from PIL import Image, ImageDraw
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594/r4/moz"
F = json.load(open(S + "/far.json")); P = json.load(open(S + "/probe_moz_stem.json"))
H = {}
for c in P["calls"]:
    for h in c["heads"]:
        if not h["tip"]: H[h["key"]] = h
imgs = {pg: Image.open(S + "/moz_p%d.png" % pg).convert("RGB") for pg in (1, 11)}
tiles = []
for f in F["far"]:
    if not f["bound"]: continue
    ex, ey = f["end"]; sp = f["sp"]; R = 6 * sp
    im = imgs[f["page"]].crop((int(ex - R), int(ey - R), int(ex + R), int(ey + R))).copy(); d = ImageDraw.Draw(im); ox, oy = ex - R, ey - R
    d.ellipse((ex - ox - 4, ey - oy - 4, ex - ox + 4, ey - oy + 4), outline=(255, 0, 0), width=2)
    h = H.get(f["key"])
    if h: d.rectangle((h["cx"] - h["w"] / 2 - ox, h["cy"] - h["h"] / 2 - oy, h["cx"] + h["w"] / 2 - ox, h["cy"] + h["h"] / 2 - oy), outline=(0, 120, 255), width=2)
    im = im.resize((300, 300)); ImageDraw.Draw(im).text((3, 3), "%d p%d o%s %s" % (len(tiles), f["page"], f["ord"], f["side"][0]), fill=(200, 0, 200))
    tiles.append(im)
for k in range(0, len(tiles), 20):
    sh = Image.new("RGB", (300 * 5, 300 * 4), "white")
    for j, im in enumerate(tiles[k:k + 20]): sh.paste(im, ((j % 5) * 300, (j // 5) * 300))
    sh.save(S + "/far_sheet_%d.png" % (k // 20))
print(len(tiles))
