"""Build tools/omr/tests/fixtures/beam_ink_2_402/: crops of the REAL page canvases (staff-erased bands, barline columns carved, from the master cell map)
around each control stem, packed, with the stem's page px edges / end, the page's measured beam thickness and pitch, and who says what it is."""
import json, sys, pathlib
import numpy as np
sys.path.insert(0, "out/2402")
import devlib as D
from scipy import ndimage
from tools.omr.staged import beam_ink as BI
from tools.omr.tests.test_staged_one_beam_count_2_318 import NOTES as N318

OUT = pathlib.Path("tools/omr/tests/fixtures/beam_ink_2_402")
OUT.mkdir(parents=True, exist_ok=True)
HALF_W, HALF_H = 9.0, 6.0          # spaces each side of the stem's end

fx = json.load(open("tools/omr/tests/fixtures/two_beams_at_stem_2_349/controls.json"))["notes"]
SEAN = {"glyph/17/0/11/4/3": "B01", "glyph/17/0/12/0/6": "B04", "glyph/4/1/13/5/6": "B06", "glyph/4/1/12/5/4": "B10", "glyph/0/0/12/1/1": "2.78 tile 5",
        "glyph/6/0/8/0/3": "L12", "glyph/13/1/8/8/2": "L11"}
controls = []
for k, v in fx.items():
    nn = v.get("note") or N318.get(k, {})
    truth = nn.get("truth")
    if truth is None or not v["tips"]:
        continue
    plate = "brahms" if str(nn.get("plate", "br")).startswith("br") else "litolff"
    t = v["tips"][0]
    controls.append(dict(key=k, plate=plate, cell_x=[t["x"][0], t["x"][1]], cell_y=t["y"], end=t["end"], truth=truth,
                         who="Sean (%s)" % SEAN.get(k, nn.get("tile") or "2.317/2.318 judged"), src=nn.get("src")))
# 2.397's six Brahms notes on pp5/18 (named by 2.397 from the record; not judged by Sean: their truth is the print, our look) -- cell px stem boxes
for k, box in [("glyph/5/0/1/6/6", [1810, 363, 43, 252]), ("glyph/5/0/1/6/13", [1619, 388, 37, 240]), ("glyph/5/0/1/7/6", [1727, 247, 47, 258]),
               ("glyph/18/0/3/6/7", [1532, 143, 32, 486]), ("glyph/18/0/11/1/10", [1390, 286, 29, 208])]:
    controls.append(dict(key=k, plate="brahms", cell_x=[box[0], box[0] + box[2]], cell_y=box[1] + box[3], end="bottom", truth=None,
                         who="2.397 (record; print crop by the lane, not judged)", src="beams_ambiguous"))

pages = {}
arrays = {}
rows = []
for c in controls:
    p = int(c["key"].split("/")[1])
    if (c["plate"], p) not in pages:
        ink, geo = D.load(c["plate"], p)
        pg = BI.prepare(ink, geo["sp"])
        sp = geo["sp"]
        vert = ndimage.binary_opening(ink, structure=np.ones((int(2.5 * sp), 1), dtype=bool))
        lab, _n = ndimage.label(vert)
        ends = []
        for sl in ndimage.find_objects(lab):
            if sl is None or (sl[1].stop - sl[1].start) > 0.3 * sp:
                continue
            ends.append((sl[1].start, sl[1].stop - 1, sl[0].start, "top"))
            ends.append((sl[1].start, sl[1].stop - 1, sl[0].stop - 1, "bottom"))
        m = BI.measure_page(pg, ends)
        pages[(c["plate"], p)] = (ink, geo, {k: v for k, v in m.items() if not k.startswith("_")})
    ink, geo, meas = pages[(c["plate"], p)]
    _, _p, sy, st, mm, _g = c["key"].split("/")
    cell = D.cell_of(geo, int(sy), int(st), int(mm))
    b = D.to_page(cell, [c["cell_x"][0], c["cell_y"], c["cell_x"][1] - c["cell_x"][0], 0])
    sp = geo["sp"]
    x0, y0 = int(b[0] - HALF_W * sp), int(b[1] - HALF_H * sp)
    x1, y1 = int(b[0] + b[2] + HALF_W * sp), int(b[1] + HALF_H * sp)
    x0, y0 = max(0, x0), max(0, y0)
    crop = ink[y0:y1, x0:x1]
    name = c["key"].replace("/", "_")
    arrays[name] = np.packbits(crop, axis=1)
    rows.append(dict(c, crop=name, shape=list(crop.shape), origin=[x0, y0], stem_x=[round(b[0] - x0, 2), round(b[0] + b[2] - x0, 2)],
                     end_y=round(b[1] - y0, 2), sp=sp, page_measure=meas))
# the two eighths over the hairpin, Brahms p18 cell 1/11/5 (2.397 ON read them as sixteenths): stems found in the cell's columns, ends at the beam
ink, geo, meas = pages.get(("brahms", 18)) or (None, None, None)
for gk, (cx0, cx1) in (("glyph/18/1/11/5/1", (3741, 3746)), ("glyph/18/1/11/5/13", (3816, 3821))):
    col = ink[6450:6640, cx0:cx1 + 1].any(axis=1)
    ys = np.flatnonzero(col) + 6450
    endy = int(ys.max())
    sp = geo["sp"]
    x0, y0 = int(cx0 - HALF_W * sp), int(endy - HALF_H * sp)
    crop = ink[y0:int(endy + HALF_H * sp), x0:int(cx1 + 1 + HALF_W * sp)]
    name = gk.replace("/", "_")
    arrays[name] = np.packbits(crop, axis=1)
    rows.append(dict(key=gk, plate="brahms", truth=1, who="the print (one beam over three eighths, a hairpin under it); 2.397 page read wrote them sixteenths",
                     src="hairpin_under_beam", end="bottom", crop=name, shape=list(crop.shape), origin=[x0, y0], stem_x=[cx0 - x0, cx1 + 1 - x0],
                     end_y=endy - y0, sp=sp, page_measure=meas))
np.savez_compressed(OUT / "crops.npz", **arrays)
(OUT / "controls.json").write_text(json.dumps({"what": "ROADMAP 2.402: real page-canvas crops (master cell map, staff-erased bands, barline columns carved) "
                                                "around each control stem; page_measure = the page's own beam thickness / pitch measured on the whole page",
                                                "controls": rows}, indent=1))
print(len(rows), "controls", sum(a.nbytes for a in arrays.values()) // 1024, "KB packed")
for r in rows:
    print(r["key"], r["truth"], r["who"][:30], r["shape"])
