"""ROADMAP 2.379 step 0 -- contact sheet of census crops (reading only): python3 r5_sheet.py OUT_PNG CROP.png ..."""
import pathlib
import sys

from PIL import Image, ImageDraw

W, COLS = 420, 3
ims = []
for f in sys.argv[2:]:
    im = Image.open(f).convert("RGB")
    h = int(im.height * W / im.width)
    im = im.resize((W, min(h, 300)))
    ImageDraw.Draw(im).text((4, 2), pathlib.Path(f).stem.split("_")[-1], fill=(0, 140, 0))
    ims.append(im)
rows = (len(ims) + COLS - 1) // COLS
H = 300
sheet = Image.new("RGB", (COLS * (W + 6), rows * (H + 6)), "white")
for i, im in enumerate(ims):
    sheet.paste(im, ((i % COLS) * (W + 6), (i // COLS) * (H + 6)))
sheet.save(sys.argv[1])
