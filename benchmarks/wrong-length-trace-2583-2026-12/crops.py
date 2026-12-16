"""2.583 crop helpers: a bar's crop from the saved page raster (print only; nothing drawn)."""
import numpy as np, json, pathlib
from PIL import Image, ImageDraw, ImageFont
SC = pathlib.Path('/private/tmp/claude-501/s/939606582134/scratchpad')
_R = {}
def raster(plate, page):
    k = (plate, page)
    if k not in _R: _R[k] = np.load(SC / ('rgb_%s_%d.npy' % (plate, page)), mmap_mode='r')
    return _R[k]
def crop(plate, page, box, pad=(10, 40, 10, 10)):
    a = raster(plate, page); h, w = a.shape[:2]
    x0, y0, x1, y1 = box
    x0 = max(0, int(x0 - pad[0])); y0 = max(0, int(y0 - pad[1])); x1 = min(w, int(x1 + pad[2])); y1 = min(h, int(y1 + pad[3]))
    return Image.fromarray(np.array(a[y0:y1, x0:x1]))
def labelled(img, text, width=620):
    s = width / img.width; im = img.resize((width, max(1, int(img.height * s))), Image.LANCZOS)
    strip = Image.new('RGB', (width, 18), 'white'); ImageDraw.Draw(strip).text((2, 3), text, fill='black')
    out = Image.new('RGB', (width, strip.height + im.height + 4), 'white'); out.paste(strip, (0, 0)); out.paste(im, (0, strip.height)); return out
def stack(tiles, gap=6):
    w = max(t.width for t in tiles); h = sum(t.height for t in tiles) + gap * (len(tiles) - 1)
    out = Image.new('RGB', (w, h), 'white'); y = 0
    for t in tiles: out.paste(t, (0, y)); y += t.height + gap
    return out
