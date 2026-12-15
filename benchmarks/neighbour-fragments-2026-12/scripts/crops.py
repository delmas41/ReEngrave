"""One tile per glyph: the page around the fragment, all staves it could belong to in view, a thin red box on the fragment and nothing else of ours.
usage: crops.py PLATE(brahms|litolff) OUTPNG DUMPDIR sub [sub ...]"""
import sys, pickle, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "benchmarks/neighbour-fragments-2026-12/scripts")
from classify import load, glyph_info, spans
S = "/private/tmp/claude-501/s/939606582134/scratchpad/"
def tile(plate, dump, sub, scale=1.0, hw=330):
    c, R = load(dump)
    p = sub.split("/"); page, sy, st = int(p[1]), int(p[2]), int(p[3])
    bb, cls, own, rs = glyph_info(sub, R)
    sp_ = spans(R["staffs"], page, sy); top, bot, sp = sp_[st]
    arr = np.load(S + "rgb_%s_%d.npy" % (plate, page), mmap_mode="r")
    cx = (bb[0] + bb[2]) / 2
    x0, x1 = int(cx - hw), int(cx + hw)
    ys = [v[0] for k, v in sp_.items() if abs(k - st) <= 1] + [v[1] for k, v in sp_.items() if abs(k - st) <= 1]
    # window: own staff +- 2 staves' worth around the fragment, but never taller than 1 own staff + the nearer neighbour
    cy = (bb[1] + bb[3]) / 2
    y0, y1 = int(min(top, cy) - 3 * sp), int(max(bot, cy) + 3 * sp)
    im = Image.fromarray(np.asarray(arr[max(0, y0):y1, max(0, x0):x1])).convert("RGB")
    d = ImageDraw.Draw(im)
    d.rectangle((bb[0] - x0 - 3, bb[1] - y0 - 3, bb[2] - x0 + 3, bb[3] - y0 + 3), outline=(230, 0, 0), width=2)
    # a thin tick at the left margin for each staff's top and bottom line y (so a staff is findable): grey, short
    for k, (t, b, _s) in sp_.items():
        for yy in (t, b):
            if y0 <= yy <= y1:
                d.line((0, yy - y0, 10, yy - y0), fill=(90, 90, 255), width=2)
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    return im
if __name__ == "__main__":
    plate, outp, dump = sys.argv[1:4]; subs = sys.argv[4:]
    ims = [tile(plate, dump, s, scale=0.6) for s in subs]
    cols = 2; rows = (len(ims) + 1) // 2
    W = max(i.width for i in ims); H = max(i.height for i in ims)
    sheet = Image.new("RGB", (W * cols, H * rows), "white")
    for n, im in enumerate(ims):
        sheet.paste(im, ((n % cols) * W, (n // cols) * H))
    sheet.save(outp); print(outp, sheet.size)
