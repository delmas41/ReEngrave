import sys, glob, os
from PIL import Image, ImageDraw
plate = sys.argv[1]; ids = [int(x) for x in sys.argv[2].split(",")]; out = sys.argv[3]
d = "/private/tmp/claude-501/s/939606582134/scratchpad/l2512/crops/" + plate
ims = []
for n in ids:
    im = Image.open("%s/c%02d.png" % (d, n)); s = 760 / im.width; im = im.resize((760, int(im.height * s)))
    lab = Image.new("RGB", (760, im.height + 22), "white"); lab.paste(im, (0, 22)); ImageDraw.Draw(lab).text((4, 4), "#%d" % n, fill=(0, 0, 0))
    ims.append(lab)
cols = 2; rows = (len(ims) + 1) // 2
H = [max(ims[r * 2 + c].height for c in range(cols) if r * 2 + c < len(ims)) for r in range(rows)]
sheet = Image.new("RGB", (cols * 770, sum(H) + 10 * rows), (200, 200, 200)); y = 0
for r in range(rows):
    for c in range(cols):
        if r * 2 + c < len(ims): sheet.paste(ims[r * 2 + c], (c * 770, y))
    y += H[r] + 10
sheet.save(out); print(sheet.size)
