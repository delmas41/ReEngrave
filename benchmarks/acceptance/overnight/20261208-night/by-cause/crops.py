"""Crops of the print for the notes the 12-08 export lost / gained (glyph-bearing, not MOVEs).
One staff window, ONE thin orange box on the mark (its box in the file that wrote it), nothing else drawn.
usage: crops.py PLATE(lit|br) OUTDIR [SIDE=lost,gained] [CLASSES=GONE,REPLACED]"""
import json, pathlib, sys
sys.path.insert(0, ".")
from PIL import Image, ImageDraw
from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as L

pl, out = sys.argv[1], pathlib.Path(sys.argv[2])
sides = (sys.argv[3] if len(sys.argv) > 3 else "lost,gained").split(",")
classes = (sys.argv[4] if len(sys.argv) > 4 else "GONE,REPLACED").split(",")
plate = {"lit": "litolff", "br": "brahms"}[pl]
P = L.PLATES[plate]
PDF = str(L.LIB / P["pdf"]); U = P["unit"]
rows = [r for r in json.load(open("/private/tmp/claude-501/scr/classified-%s.json" % pl))
        if r["side"] in sides and r["cls"] in classes and r["box"]]
rows.sort(key=lambda r: (r["page"], r["box"][1], r["box"][0]))
out.mkdir(parents=True, exist_ok=True)


def group(r):
    s = " ".join(a + ">" + b for q, a, b in r["trans"])
    if "claimed_by:rest" in s: return "restink"
    if "is_a_beam_piece" in s: return "beampiece"
    if "claimed_by:page_claim" in s: return "pageclaim"
    if "shape_and_position_agree" in s: return "wholerest"
    return "other"


cur, im, key = None, None, []
for r in rows:
    if r["page"] != cur:
        cur = r["page"]; im = Image.fromarray(render_page(PDF, cur, dpi=600).rgb).convert("RGB")
    b = r["box"]; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    x0, y0, x1, y1 = int(cx - 7 * U), int(cy - 4.5 * U), int(cx + 7 * U), int(cy + 4.5 * U)
    c = im.crop((x0, y0, x1, y1)).copy(); d = ImageDraw.Draw(c)
    d.rectangle([b[0] - 2 - x0, b[1] - 2 - y0, b[2] + 2 - x0, b[3] + 2 - y0], outline=(255, 140, 0), width=1)
    c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
    name = "%s_%s_%s_p%02d_%s.png" % (pl, r["side"], group(r), r["page"], r["rg"].replace("glyph/", "").replace("/", "-"))
    c.save(out / name)
    key.append(dict(file=name, rg=r["rg"], side=r["side"], cls=r["cls"], group=group(r), page=r["page"], value=r["value"], trans=r["trans"]))
(out / ("key-%s.json" % pl)).write_text(json.dumps(key, indent=1))
print(len(key), "crops ->", out)
