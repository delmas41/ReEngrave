"""Print-only crops of the boundary cases (nothing of ours drawn): one staff, the print as rendered."""
import json, sys, numpy as np
from PIL import Image
import linemodel as M
O = sys.argv[1]
cases = [
 ("bc1", "litolff", 4, 2158, 703, "a slur's tail lies IN a staff line for about a space before it reaches the stem: line-thick ink, the line model alone cannot tell tail from line (only the curve's own path can)"),
 ("bc2", "litolff", 4, 646, 714, "a slur's tail meets the bottom line beside a chord: part of it stands off the line (model keeps it), the end lies in the line (model cannot)"),
 ("bc3", "litolff", 4, 2527, 1384, "a beam lies along a staff line for its whole length, the line fused on its top edge: ink beyond the line is 0.73 of the page's beam, so whether the beam overlaps the line or abuts it is read from thickness, not from the line"),
 ("bc4", "brahms", 4, 5380, 2759, "two beams with a staff line between them (Breitkopf): the ink beyond the line on each side is 0.65-0.7 of a beam, between one thick beam over a line and two beams with the line in the gap"),
 ("bc5", "brahms", 5, 4778, 1093, "a sloped double beam crossing two staff lines (Breitkopf): the path of the line under the beam is not seen for more than a space (interpolated from both sides)"),
]
key = {}
for name, pl, p, x, y, what in cases:
    raw, er, ca, geo = M.load(pl, p)
    sp = geo["sp"]
    st = min(geo["staves"], key=lambda s: abs((s["lines"][0] + s["lines"][-1]) / 2 - y))
    y0, y1 = int(st["lines"][0] - 2 * sp), int(st["lines"][-1] + 2 * sp)
    x0, x1 = int(x - 5 * sp), int(x + 5 * sp)
    a = np.where(raw[y0:y1, x0:x1], 0, 255).astype(np.uint8)
    S = 3 if pl == "litolff" else 2
    Image.fromarray(a).resize((a.shape[1] * S, a.shape[0] * S), Image.NEAREST).save(f"{O}/{name}.png")
    key[name] = dict(plate=pl, pdf_page=p, page_px=[x, y], crop_page_px=[x0, y0, x1, y1], what=what)
json.dump(key, open(f"{O}/key.json", "w"), indent=1)
print(list(key))
