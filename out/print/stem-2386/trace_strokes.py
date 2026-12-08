"""2.386 step 0 trace: around one head, the CELL strokes and the PAGE strokes, drawn over the print (our look, not a tile for Sean).
Left: page strokes (vertical red, horizontal green, curve magenta, blob blue, barline grey; owned/claimed dashed thin). Right: the print.
Prints every stroke near the head with kind, box, length, touches.
    python3 out/print/stem-2386/trace_strokes.py PLATE GLYPH OUT.png"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "out/print/note-length-2381"))
import probe as P  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.preprocessing import render_page  # noqa: E402

COL = {"vertical": (220, 0, 0), "horizontal": (0, 160, 0), "curve": (200, 0, 200), "blob": (0, 0, 230), "barline": (120, 120, 120)}


def main(plate, glyph, outp):
    pg = int(glyph.split("/")[1])
    d = P.cut(plate, pg)
    cellkey = "/".join(glyph.split("/")[:5]) + "/"
    head = None
    pstrokes, cstrokes = [], []
    for line in open(d / "observations.jsonl"):
        if '"page_stroke"' not in line and '"stroke"' not in line and glyph not in line:
            continue
        o = json.loads(line)
        q = o.get("quantity")
        if q == "glyph_box" and o.get("subject") == glyph:
            head = (o.get("detail") or {}).get("bbox_page_px")
        elif q == "page_stroke" and o.get("subject") == "page/%d" % pg:
            pstrokes.append(o)
        elif q == "stroke" and str(o.get("subject", "")).startswith(cellkey):
            cstrokes.append(o)
    u = LR.PLATES[plate]["unit"]
    x0, y0, x1, y1 = head
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    X0, Y0, X1, Y1 = cx - 7 * u, cy - 7 * u, cx + 7 * u, cy + 7 * u
    im = Image.fromarray(render_page(str(LR.LIB / LR.PLATES[plate]["pdf"]), pg, dpi=600).rgb).convert("RGB")
    sc = 420 / (X1 - X0)
    raw = im.crop((int(X0), int(Y0), int(X1), int(Y1))).resize((420, 420), Image.LANCZOS)
    lay = raw.copy().convert("L").point(lambda v: 255 - (255 - v) // 4).convert("RGB")
    dr = ImageDraw.Draw(lay)
    print("head", glyph, head)
    for o in pstrokes:
        dd = o["detail"]
        b = dd.get("bbox_page_px")
        if not b or b[2] < X0 or b[0] > X1 or b[3] < Y0 or b[1] > Y1:
            continue
        k = str(o["value"])
        dr.rectangle([(b[0] - X0) * sc, (b[1] - Y0) * sc, (b[2] - X0) * sc, (b[3] - Y0) * sc], outline=COL.get(k, (0, 0, 0)), width=2)
        dr.text(((b[0] - X0) * sc + 1, (b[1] - Y0) * sc + 1), str(dd["ordinal"]), fill=COL.get(k, (0, 0, 0)))
        print(" P%-5d %-10s box %s len %.2f thick %.2f touches %s" % (dd["ordinal"], k, [round(v) for v in b], dd.get("length_spaces") or 0,
                                                                       dd.get("thickness_spaces") or 0, dd.get("touches")))
    dr.rectangle([(x0 - X0) * sc, (y0 - Y0) * sc, (x1 - X0) * sc, (y1 - Y0) * sc], outline=(255, 140, 0), width=2)
    for o in cstrokes:
        dd = o["detail"]
        b = dd.get("bbox_page_px")
        if not b or b[2] < x0 - 3 * u or b[0] > x1 + 3 * u or b[3] < y0 - 6 * u or b[1] > y1 + 6 * u:
            continue
        print(" C%-7s %-10s box %s len %.2f cut %s link %s touches %s" % (o["subject"].split("/")[-1], o["value"], [round(v) for v in b],
                                                                      dd.get("length_spaces") or 0, dd.get("cut"), dd.get("page_stroke"), dd.get("touches")))
    sheet = Image.new("RGB", (850, 420), "white")
    sheet.paste(lay, (0, 0))
    sheet.paste(raw, (430, 0))
    sheet.save(outp)


if __name__ == "__main__":
    main(*sys.argv[1:4])
