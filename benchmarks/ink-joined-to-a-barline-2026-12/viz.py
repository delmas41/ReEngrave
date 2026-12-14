"""ROADMAP 2.476: crop helpers (read only). panel(): raw ink grey, staff-line-erased ink black, the barline's claimed ink red."""
import numpy as np
from PIL import Image, ImageDraw


def panel(ink, er, mi, box, padl=60, padr=60, padv=40, scale=3, draw_box=None, boxes=(), colors=None):
    x0, y0, x1, y1 = [int(v) for v in box]
    X0, X1, Y0, Y1 = max(0, x0 - padl), x1 + padr, max(0, y0 - padv), y1 + padv
    a = np.full((Y1 - Y0, X1 - X0, 3), 255, np.uint8)
    a[ink[Y0:Y1, X0:X1]] = (170, 170, 170)
    a[er[Y0:Y1, X0:X1]] = (0, 0, 0)
    if mi is not None:
        a[mi[Y0:Y1, X0:X1] & ink[Y0:Y1, X0:X1]] = (220, 30, 30)
    im = Image.fromarray(a).resize((a.shape[1] * scale, a.shape[0] * scale), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for b, col in boxes:
        d.rectangle([(b[0] - X0) * scale, (b[1] - Y0) * scale, (b[2] - X0) * scale, (b[3] - Y0) * scale], outline=col, width=2)
    return im


def sheet(tiles, ncol=3, gap=8):
    rows = []
    for i in range(0, len(tiles), ncol):
        r = tiles[i:i + ncol]
        h = max(t.height for t in r)
        im = Image.new("RGB", (sum(t.width for t in r) + gap * len(r), h), (255, 255, 255)); x = 0
        for t in r:
            im.paste(t, (x, 0)); x += t.width + gap
        rows.append(im)
    H = sum(r.height + gap for r in rows); W = max(r.width for r in rows)
    s = Image.new("RGB", (W, H), (255, 255, 255)); y = 0
    for r in rows:
        s.paste(r, (0, y)); y += r.height + gap
    return s


def tile_from_page(im_rgb, lines, box, k=2.0, padl=10, padr=5, padv=3):
    """a print tile: ONE staff from the page image (the print itself, no ink recolouring), thin box at the mark (nothing else drawn).
    padl/padr/padv in staff spaces."""
    sp = (lines[-1] - lines[0]) / 4.0
    x0, y0, x1, y1 = box
    X0, X1 = max(0, int(x0 - padl * sp)), int(x1 + padr * sp)
    Y0, Y1 = max(0, int(min(lines[0], y0) - padv * sp)), int(max(lines[-1], y1) + padv * sp)
    a = im_rgb.crop((X0, Y0, X1, Y1)).copy()
    d = ImageDraw.Draw(a)
    d.rectangle([x0 - 2 - X0, y0 - 2 - Y0, x1 + 2 - X0, y1 + 2 - Y0], outline=(220, 30, 30), width=2)
    s = k * 24.0 / sp if sp < 24 else k * 0.9
    return a.resize((int(a.width * s), int(a.height * s)))
