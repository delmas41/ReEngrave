"""2.372 r3: plain zoom of the print (no boxes) around a page-pixel box. python3 r3_zoom.py OUT.png PAGE X0 Y0 X1 Y1 [SCALE]"""
import sys

sys.path.insert(0, ".")
from PIL import Image  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.preprocessing import render_page  # noqa: E402

out, page, x0, y0, x1, y1 = sys.argv[1], int(sys.argv[2]), *[int(float(v)) for v in sys.argv[3:7]]
sc = float(sys.argv[7]) if len(sys.argv) > 7 else 6
pdf = LR.LIB / LR.PLATES["brahms"]["pdf"]
im = Image.fromarray(render_page(str(pdf), page, dpi=600).rgb).convert("RGB").crop((x0, y0, x1, y1))
im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS).save(out)
print(out, im.size)
