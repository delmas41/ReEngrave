"""ROADMAP 2.402 round 5: add the two Litolff controls to tools/omr/tests/fixtures/beam_ink_2_402/ from the REAL page canvases (`dump_canvas.py litolff 2,6`, no
detector, no OCR). The stem boxes and end rows come from the 2026-12-09 read-only probe of the trio-split A402 gathered record (the stroke rows of the two bars).

  * `glyph/2/1/7/13/0` (Sean, rhythm-leftovers-3 tile 6: an eighth): the first stem of bar 2/1/7/13, top end. The stem stops 3 px of paper short of a sloped
    beam that runs on beside its tip; the page read wrote a decided quarter (`no_band_at_tip`, certain 0).
  * `stem/6/1/9/9/375009` (the print: one beam): a stem of bar 6/1/9/9 whose beam hangs under the top staff line, line and beam one 22 px run; the page read
    said open 1-2 (`beams_ambiguous`). Not judged by Sean; the print crop (out/print/trio-split/p6_1_9_9.png) shows one beam.

Run from the worktree root: PYTHONPATH=. python3 benchmarks/beams-on-the-page-2026-12/dev/make_fixture_r5.py"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import devlib as D

D.OUT = pathlib.Path("out/2402")
FX = pathlib.Path("tools/omr/tests/fixtures/beam_ink_2_402")
HALF_W, HALF_H = 9.0, 6.0
#: (key, page, (system, staff, measure), stroke box in the bar's cell px [x, y, w, h], ends [x_top, y_top, x_bot, y_bot], end, truth, who, src, page_measure source key)
NEW = [
    ("glyph/2/1/7/13/0", 2, (1, 7, 13), [206, 712, 50, 388], [206, 712, 225, 1094], "top", 1,
     "Sean (2.317 rhythm-leftovers-3 tile 6: an eighth)", "stem_stops_a_hair_short_of_a_sloped_beam", "glyph/2/1/7/13/1"),
    ("stem/6/1/9/9/375009", 6, (1, 9, 9), [475, 450, 56, 494], [475, 450, 488, 938], "top", 1,
     "the print (one beam under the top staff line; out/print/trio-split/p6_1_9_9.png), not judged by Sean", "beam_touches_a_staff_line", "glyph/6/0/2/10/0"),
    # two of the five other decided quarters the 2026-12-09 probe found (glyph/2/1/9/4/1 and glyph/6/1/10/8/4): the tip stands on a staff line with ink on it
    # that is more than the line and no band is read -- truth unknown (not judged): the control is that it is NOT written "no beam"
    ("stem/2/1/9/4/375021", 2, (1, 9, 4), [325, 412, 44, 569], [325, 975, 356, 412], "bottom", None,
     "none (glyph/2/1/9/4/1's stem; the lane's no-band tip, not judged): the page read wrote a decided quarter", "ink_on_a_staff_line_at_the_tip", "glyph/2/1/7/13/1"),
    ("stem/6/1/10/8/375034", 6, (1, 10, 8), [894, 344, 50, 475], [925, 344, 931, 812], "bottom", None,
     "none (glyph/6/1/10/8/4's stem; the lane's no-band tip, not judged): the page read wrote a decided quarter", "ink_on_a_staff_line_at_the_tip", "glyph/6/0/2/10/0"),
]

doc = json.loads((FX / "controls.json").read_text())
rows = {c["key"]: c for c in doc["controls"]}
arrays = {k: np.load(FX / "crops.npz")[k] for k in np.load(FX / "crops.npz").files}
for key, page, (sy, sf, m), box, ends, end, truth, who, src, pm in NEW:
    ink, geo = D.load("litolff", page)
    raw = D.load("litolff", page, raw=True)[0]
    cell = D.cell_of(geo, sy, sf, m)
    b = D.to_page(cell, box)
    sp = geo["sp"]
    ytop = cell["rect"][1] + min(ends[1], ends[3]) / cell["up"]
    ybot = cell["rect"][1] + max(ends[1], ends[3]) / cell["up"]
    endy = ytop if end == "top" else ybot
    x0, y0 = max(0, int(b[0] - HALF_W * sp)), max(0, int(endy - HALF_H * sp))
    x1, y1 = int(b[0] + b[2] + HALF_W * sp), int(endy + HALF_H * sp)
    name = key.replace("/", "_")
    arrays[name] = np.packbits(ink[y0:y1, x0:x1], axis=1)
    arrays[name + "_raw"] = np.packbits(raw[y0:y1, x0:x1], axis=1)
    rows[key] = dict(key=key, plate="litolff", cell_x=[box[0], box[0] + box[2]], cell_y=box[1], end=end, truth=truth, who=who, src=src, crop=name,
                     shape=[y1 - y0, x1 - x0], origin=[x0, y0], stem_x=[round(b[0] - x0, 2), round(b[0] + b[2] - x0, 2)], end_y=round(endy - y0, 2), sp=sp,
                     page_measure=rows[pm]["page_measure"])
doc["controls"] = list(rows.values())
np.savez_compressed(FX / "crops.npz", **arrays)
(FX / "controls.json").write_text(json.dumps(doc, indent=1))
print(len(doc["controls"]), "controls")
