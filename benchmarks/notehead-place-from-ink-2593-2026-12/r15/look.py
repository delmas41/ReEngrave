import pickle, numpy as np, sys
from PIL import Image, ImageDraw
sys.path.insert(0, "."); from wit import ink, O
R = pickle.load(open("ev.pkl", "rb"))
M = pickle.load(open("m_litolff.pkl", "rb"))
P = [x for x in R["litolff"]["pop"] if isinstance(x["his"], int) and x["his"] in x["cands"]]
first = ["glyph/4/0/4/11/7", "glyph/4/1/8/8/10", "glyph/10/1/8/1/1"]
wrong = [x["s"] for x in P if x["w"] != x["his"] and x["s"] not in first]
rightA = [x["s"] for x in P if x["w"] == x["his"] and x["kind"][0] == "A"]
pick = list(dict.fromkeys(first + wrong + rightA))[:20]
tiles = []
for s in pick:
    h = M["heads"][s]; I = ink("litolff", h["p"]); sp = h["sp"]
    x0, x1 = int(h["cx"] - 3 * sp), int(h["cx"] + 3 * sp); y0, y1 = int(h["cy"] - 4 * sp), int(h["cy"] + 4 * sp)
    a = (~I[y0:y1, x0:x1]).astype(np.uint8) * 255
    im = Image.fromarray(a).convert("RGB").resize(((x1 - x0) * 3, (y1 - y0) * 3), Image.NEAREST)
    d = ImageDraw.Draw(im); d.text((3, 3), s.replace("glyph/", ""), fill=(200, 0, 0))
    tiles.append(im)
W = max(t.width for t in tiles); H = max(t.height for t in tiles)
sheet = Image.new("RGB", (W * 5, H * 4), "white")
for i, t in enumerate(tiles): sheet.paste(t, ((i % 5) * W, (i // 5) * H))
sheet.save("look20.png"); print(pick, sheet.size)
