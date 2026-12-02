"""2.381 crops: one staff, the head boxed (orange, 7 px in the saved tile, inner edge on the reader's own head box = the detector glyph box).
    python3 out/print/note-length-2381/crop.py PLATE GLYPH X0 Y0 X1 Y1 OUT.png [scale]
Box in the record's page px (`bbox_page_px`, the 600 dpi render)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from PIL import Image, ImageDraw  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.preprocessing import render_page  # noqa: E402

_CACHE = {}


def crop(plate, glyph, box, out, scale=None, B=7, half_w=7, half_h=5):
    pg = int(glyph.split("/")[1])
    key = (plate, pg)
    if key not in _CACHE:
        _CACHE.clear()
        _CACHE[key] = Image.fromarray(render_page(str(LR.LIB / LR.PLATES[plate]["pdf"]), pg, dpi=600).rgb).convert("RGB")
    im = _CACHE[key]
    u = LR.PLATES[plate]["unit"]
    if scale is None:
        scale = 40.0 / u                       # one staff space = 40 px in the tile
    x0b, y0b, x1b, y1b = [float(v) for v in box]
    cx, cy = (x0b + x1b) / 2, (y0b + y1b) / 2
    x0, y0, x1, y1 = max(0, int(cx - half_w * u)), max(0, int(cy - half_h * u)), int(cx + half_w * u), int(cy + half_h * u)
    c = im.crop((x0, y0, x1, y1)).copy()
    c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
    bx = [(x0b - x0) * scale, (y0b - y0) * scale, (x1b - x0) * scale, (y1b - y0) * scale]
    ImageDraw.Draw(c).rectangle([round(bx[0]) - B, round(bx[1]) - B, round(bx[2]) + B - 1, round(bx[3]) + B - 1],
                                outline=(255, 140, 0), width=B)
    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    c.save(out)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    crop(a[0], a[1], [float(v) for v in a[2:6]], a[6], float(a[7]) if len(a) > 7 else None)
