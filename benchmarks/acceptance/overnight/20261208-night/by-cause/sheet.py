"""Contact sheets of crops (for looking, not for Sean). usage: sheet.py CROPDIR GLOB OUT.png [per_sheet=8]"""
import glob, sys, pathlib
from PIL import Image, ImageDraw
d, pat, out = sys.argv[1:4]
n = int(sys.argv[4]) if len(sys.argv) > 4 else 8
fs = sorted(glob.glob(str(pathlib.Path(d) / pat)))
for s in range(0, len(fs), n):
    ch = fs[s:s + n]
    ims = [Image.open(f) for f in ch]
    w = max(i.width for i in ims); h = max(i.height for i in ims) + 14
    sh = Image.new("RGB", (w * 2, h * ((len(ims) + 1) // 2)), "white")
    for k, (f, i) in enumerate(zip(ch, ims)):
        x, y = (k % 2) * w, (k // 2) * h
        sh.paste(i, (x, y + 14))
        ImageDraw.Draw(sh).text((x + 2, y + 1), pathlib.Path(f).stem, fill=(0, 0, 160))
    o = pathlib.Path(out); o = o.with_name("%s-%d%s" % (o.stem, s // n + 1, o.suffix))
    sh.save(o); print(o)
