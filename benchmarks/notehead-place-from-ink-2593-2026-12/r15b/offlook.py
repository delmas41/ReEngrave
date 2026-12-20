import json, sys, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aea7238d9621edd56")
from tools.omr.staged.judged import iter_array
S = ["glyph/1/0/8/8/3", "glyph/11/0/3/16/1", "glyph/11/1/3/6/6", "glyph/16/0/1/10/2", "glyph/16/0/1/9/3"]
F = json.load(open("facts_litolff.json")); box = {}
for o in iter_array("/private/tmp/claude-501/s/939606582134/scratchpad/r13read/out/work/litolff.on.gathered.record.json", "observations"):
    if o["quantity"] == "glyph_box" and o.get("subject") in S: box[o["subject"]] = o["detail"]["bbox_page_px"]
tiles = []
for i, s in enumerate(S):
    p = int(s.split("/")[1]); a = np.load("bin/bin_litolff_%d.npy" % p); bb = box[s]; cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    sp = 15.75; t = a[int(cy - 5 * sp):int(cy + 5 * sp), int(cx - 6 * sp):int(cx + 6 * sp)]
    T = Image.fromarray(t).convert("RGB").resize((t.shape[1] * 3, t.shape[0] * 3), Image.NEAREST); d = ImageDraw.Draw(T)
    yy = 5 * sp * 3; xx = (bb[0] - (cx - 6 * sp)) * 3; d.line([(xx - 30, yy), (xx - 8, yy)], fill=(230, 0, 0), width=3)
    d.text((3, 3), "#%d %s %s" % (i, s, F[s]), fill=(230, 0, 0)); tiles.append(T)
W = sum(t.width for t in tiles) + 40; H = max(t.height for t in tiles); Sh = Image.new("RGB", (W, H), "grey"); x = 0
for t in tiles: Sh.paste(t, (x, 0)); x += t.width + 10
Sh.save("offlook.png"); print(Sh.size)
