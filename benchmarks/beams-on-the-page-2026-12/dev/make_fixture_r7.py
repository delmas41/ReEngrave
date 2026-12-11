"""ROADMAP 2.402 round 7: add the Litolff p2 quarters whose down-stem runs into an "sf" printed below (the r6 read lost 21 such right quarters: tip = claimed
letter ink -> narrowed) to tools/omr/tests/fixtures/beam_ink_2_402/, with the LETTER ink of the real word claims (`letters_in_areas` over the claim rects of
the 2026-12-09 probe record) beside the canvas and render. Needs `dump_canvas.py litolff 2` (out/2402) and the trio-split A402 record.

Run from the worktree root: PYTHONPATH=. python3 benchmarks/beams-on-the-page-2026-12/dev/make_fixture_r7.py"""
import json
import pathlib
import pickle
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import devlib as D
from tools.omr.staged import beam_ink as BI

S = "/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-project-status-next-steps-cfb8e2/bc10530d-1c25-4811-96cb-f6261534b141/scratchpad"
D.OUT = pathlib.Path("out/2402")
FX = pathlib.Path("tools/omr/tests/fixtures/beam_ink_2_402")
HALF_W, HALF_H = 9.0, 6.0
keep, words = pickle.load(open(S + "/ca.pkl", "rb"))
strokes = {o["id"]: o for o in keep if o["quantity"] == "stroke"}
NEW = [("stem/2/1/3/8/375011", "glyph/2/1/3/8/", "375011", (1, 3, 8), "glyph/2/1/7/13/1"),
       ("stem/2/1/5/9/375026", "glyph/2/1/5/9/", "375026", (1, 5, 9), "glyph/2/1/7/13/1")]
doc = json.loads((FX / "controls.json").read_text())
rows = {c["key"]: c for c in doc["controls"]}
arrays = {k: np.load(FX / "crops.npz")[k] for k in np.load(FX / "crops.npz").files}
ink, geo = D.load("litolff", 2)
raw = D.load("litolff", 2, raw=True)[0]
sp = geo["sp"]
for key, pre, tail, (sy, sf, m), pm in NEW:
    bo = [o for o in keep if o["quantity"] == "beam_ink_at_stem" and o["subject"].startswith(pre) and o["subject"].endswith(tail)][0]
    s = strokes[bo["detail"]["stroke_row"]]["detail"]
    cell = D.cell_of(geo, sy, sf, m)
    b = D.to_page(cell, s["stroke_box"])
    e = s["ends"]
    endy = cell["rect"][1] + max(e[1], e[3]) / cell["up"]          # the bottom end (the stem goes down into the letters)
    x0, y0 = max(0, int(b[0] - HALF_W * sp)), max(0, int(endy - HALF_H * sp))
    x1, y1 = int(b[0] + b[2] + HALF_W * sp), int(endy + HALF_H * sp)
    areas = [w["value"] for w in words if w["value"][0] < x1 and w["value"][2] > x0 and w["value"][1] < y1 and w["value"][3] > y0]
    letters = BI.letters_in_areas(ink, areas) & ink
    name = key.replace("/", "_")
    arrays[name] = np.packbits(ink[y0:y1, x0:x1], axis=1)
    arrays[name + "_raw"] = np.packbits(raw[y0:y1, x0:x1], axis=1)
    arrays[name + "_letters"] = np.packbits(letters[y0:y1, x0:x1], axis=1)
    rows[key] = dict(key=key, plate="litolff", end="bottom", truth=0, who="the lane's crop: a plain quarter whose down-stem runs into an sf (OFF wrote it a quarter; r6 left it narrowed)",
                     src="stem_into_letters", crop=name, shape=[y1 - y0, x1 - x0], origin=[x0, y0], stem_x=[round(b[0] - x0, 2), round(b[0] + b[2] - x0, 2)],
                     end_y=round(endy - y0, 2), sp=sp, page_measure=rows[pm]["page_measure"], letter_areas=areas)
# p16 (r6 lost 9 inner eighths of beamed groups, tiles 34-46): the first stem of the two-note chords at Litolff 16/1/1/2 (heads x907, 2212 and 2236), bottom
# end at the beam. The beam hangs over a staff line AND over a head below it: the line was taken out of the beam where the head's ink stood below it.
ink16, geo16 = D.load("litolff", 16)
raw16 = D.load("litolff", 16, raw=True)[0]
sp16 = geo16["sp"]
sx0, sx1, endy = 897.0, 904.0, 2277.0
x0, y0 = int(sx0 - HALF_W * sp16), int(endy - HALF_H * sp16)
x1, y1 = int(sx1 + HALF_W * sp16), int(endy + HALF_H * sp16)
key = "stem/16/1/1/2/stem1"
arrays["stem_16_1_1_2_stem1"] = np.packbits(ink16[y0:y1, x0:x1], axis=1)
arrays["stem_16_1_1_2_stem1_raw"] = np.packbits(raw16[y0:y1, x0:x1], axis=1)
rows[key] = dict(key=key, plate="litolff", end="bottom", truth=1, who="the print (one beam under a two-note chord; OFF wrote the chord's heads eighths; r6 lost them)",
                 src="beam_over_a_line_and_a_head", crop="stem_16_1_1_2_stem1", shape=[y1 - y0, x1 - x0], origin=[x0, y0], stem_x=[sx0 - x0, sx1 - x0],
                 end_y=endy - y0, sp=sp16, page_measure=rows["glyph/2/1/7/13/1"]["page_measure"])
doc["controls"] = list(rows.values())
np.savez_compressed(FX / "crops.npz", **arrays)
(FX / "controls.json").write_text(json.dumps(doc, indent=1))
print(len(doc["controls"]), "controls")
