import json, sys
from PIL import Image, ImageDraw
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594"
pl, states, pages, tag = sys.argv[1], sys.argv[2].split(","), [int(x) for x in sys.argv[3].split(",")], sys.argv[4]
P = json.load(open("%s/r3/probe_%s.json" % (S, pl)))
imgs = {pg: Image.open("%s/crops/%s_p%d.png" % (S, pl, pg)).convert("RGB") for pg in pages}
tiles = []; seen = set()
for c in P["calls"]:
    if not c["heads"]: continue
    pg = int(c["heads"][0]["key"].split("/")[1])
    if pg not in pages: continue
    for s in ("left", "right"):
        e = c["b"].get(s) or {}
        if e.get("unbound") not in states: continue
        k = (pg, c["ord"], s)
        if k in seen: continue
        seen.add(k)
        cands = []
        st = list(e.get("candidates") or [])
        while st:
            x = st.pop(0)
            if isinstance(x, list): st[0:0] = x
            elif isinstance(x, str): cands.append(x)
        ex, ey = c["ends"][s]; sp = c["sp"]
        R = 7 * sp
        im = imgs[pg].crop((int(ex - R), int(ey - R), int(ex + R), int(ey + R))).copy()
        d = ImageDraw.Draw(im); ox, oy = ex - R, ey - R
        for t in c["trace_l"] + c["trace_r"]:
            d.point((t[0] - ox, t[1] - oy), fill=(0, 170, 0))
        d.ellipse((ex - ox - 5, ey - oy - 5, ex - ox + 5, ey - oy + 5), outline=(255, 0, 0), width=2)
        for h in c["heads"]:
            if h["key"] in cands and not h["tip"]:
                d.rectangle((h["cx"] - h["w"] / 2 - ox, h["cy"] - h["h"] / 2 - oy, h["cx"] + h["w"] / 2 - ox, h["cy"] + h["h"] / 2 - oy), outline=(255, 120, 0), width=2)
                d.text((h["cx"] + h["w"] / 2 - ox + 2, h["cy"] - oy - 20), str(cands.index(h["key"])), fill=(0, 0, 255))
        im = im.resize((360, 360))
        ImageDraw.Draw(im).text((4, 4), "%d %s ord%s %s" % (len(tiles), s, c["ord"], cands[0] if cands else ""), fill=(200, 0, 200))
        tiles.append((im, (pg, c["ord"], s, cands)))
for i in range(0, len(tiles), 9):
    sh = Image.new("RGB", (360 * 3, 360 * 3), "white")
    for j, (im, _) in enumerate(tiles[i:i + 9]):
        sh.paste(im, ((j % 3) * 360, (j // 3) * 360))
    sh.save("%s/r3/crops/%s_%s_%d.png" % (S, tag, pl, i // 9))
json.dump([t[1] for t in tiles], open("%s/r3/crops/%s_%s.json" % (S, tag, pl), "w"))
print(len(tiles))
