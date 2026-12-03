"""ROADMAP 2.392 -- cut the REAL-PIXEL controls of `tools/omr/tests/test_dynamic_ink_2_392.py` from the saved 20261202-night pages (test tooling; run by hand, never by the suite).

    python3 benchmarks/dynamic-claims-every-letter-2026-12/make_fixture.py SLICE_LIT SLICE_BRA

SLICE_* are directories holding `observations.jsonl` / `verdicts.jsonl` cut from the saved whole-movement records (Litolff pages 13, 15; Brahms page 2) by a streamed read
(`tools.omr.staged.judged.iter_array`). A case is a window of a saved page: the page strokes of the window as the page stroke map recorded them (kind, box, length, thickness,
touches), the detector boxes, the detector's dynamic letters, and the page's own binary raster (`render_page(...).binary`, the pipeline's binarisation). A stroke's ink mask is
the page ink inside its recorded box (the map's own masks are not saved in the record) -- the strokes and the pixels are real; NO drawing of what we think the case is (CLAUDE rule 7).

  l13_f_tile11   Litolff p13, Sean's sheet 2.384 tile 11 (glyph/13/0/7/10/7): "a part of an F" -- the notehead reader wrote the hook of an f as a note
  b2_ff_tile6    Brahms p2, the same sheet's tile 6 (glyph/2/0/0/2/20): "part of an F" -- the hook of an ff
  l13_notes      Litolff p13, real noteheads with stems whose boxes lie on the foot of an f (the ink they touch is theirs)
  l13_tile3      Litolff p13, Sean's ink-gate sheet tile 3 (glyph/13/1/4/8/6): "a unison eighth note", an ff printed above and f's below it
"""
from __future__ import annotations

import base64
import gzip
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "tools" / "omr" / "tests" / "data_dynamic_ink_2_392.json.gz"

#: name -> (plate, page, window x0 y0 x1 y1)
CASES = {
    "l13_f_tile11": ("litolff", 13, (1890, 1500, 2000, 1600)),
    "b2_ff_tile6": ("brahms", 2, (2660, 600, 2830, 720)),
    "l13_notes": ("litolff", 13, (2360, 1730, 2450, 1830)),
    "l13_tile3": ("litolff", 13, (1530, 2630, 1700, 2850)),
}


def rows(d, kind):
    with open(pathlib.Path(d) / (kind + ".jsonl")) as f:
        for line in f:
            yield json.loads(line)


def bits(a):
    return base64.b64encode(np.packbits(a.astype(np.uint8).ravel()).tobytes()).decode()


def main(slice_lit, slice_bra):
    import cv2
    from tools.omr.preprocessing import render_page
    from tools.omr.staged import lane_report as LR
    slices = {"litolff": slice_lit, "brahms": slice_bra}
    pages = {}
    out = {}
    for name, (plate, page, win) in CASES.items():
        x0, y0, x1, y1 = win
        if (plate, page) not in pages:
            pages[(plate, page)] = render_page(str(LR.LIB / LR.PLATES[plate]["pdf"]), page, dpi=600).binary
        binary = pages[(plate, page)]
        crop = binary[y0:y1, x0:x1]
        sd = slices[plate]
        strokes, boxes, letters, neigh, sp = [], [], [], {}, None
        for r in rows(sd, "observations"):
            sub = str(r["subject"])
            q, d = r["quantity"], r.get("detail") or {}
            if q == "page_stroke" and sub == "page/%d" % page and d.get("bbox_page_px"):
                b = d["bbox_page_px"]
                if b[0] < x1 and b[2] > x0 and b[1] < y1 and b[3] > y0:
                    strokes.append(dict(ordinal=int(d["ordinal"]), kind=r["value"], box=[b[0], b[1], b[2] - b[0], b[3] - b[1]], length_sp=float(d.get("length_spaces") or 0.0),
                                        thickness_sp=float(d.get("thickness_spaces") or 0.0), end_steps=list(d.get("end_steps_from_top") or (0.0, 0.0)),
                                        touches=[[int(t[0]), float(t[1])] for t in d.get("touches") or ()]))
                    sp = float(d.get("staff_space_local_px") or sp or 0.0)
            elif q == "glyph_box" and sub.startswith("glyph/%d/" % page) and d.get("bbox_page_px"):
                b = d["bbox_page_px"]
                if b[0] < x1 and b[2] > x0 and b[1] < y1 and b[3] > y0:
                    boxes.append(dict(key=sub, cls=r["value"][0], box=b, score=r.get("score")))
            elif q == "dynamic_letter" and sub.startswith("glyph/%d/" % page) and d.get("bbox_page_px"):
                b = d["bbox_page_px"]
                if b[0] < x1 and b[2] > x0 and b[1] < y1 and b[3] > y0:
                    letters.append(dict(key=sub, letter=d.get("letter"), box=b, row=r["id"], spacing=d.get("staff_spacing_px")))
            elif q == "dynamic_letter_neighbours" and sub.startswith("glyph/%d/" % page):
                neigh[sub] = r["value"]
        sp = float(sp or 0.0) or float(np.median([l["spacing"] for l in letters if l.get("spacing")] or [0.0]))
        scale = min(1.0, 16.0 / sp)
        ords = {s["ordinal"]: i for i, s in enumerate(strokes)}
        for s in strokes:
            s["touches"] = [[ords[t[0]], t[1]] for t in s["touches"] if t[0] in ords]
            bx, by, bw, bh = s["box"]
            xa, ya, xb, yb = int(np.floor(bx)) - x0, int(np.floor(by)) - y0, int(np.ceil(bx + bw)) - x0, int(np.ceil(by + bh)) - y0
            xa, ya, xb, yb = max(0, xa), max(0, ya), min(crop.shape[1], xb), min(crop.shape[0], yb)
            ink = (crop[ya:yb, xa:xb] == 0).astype(np.uint8)
            if scale < 1.0 and ink.size:
                ink = (cv2.resize(ink, (max(1, int(round(ink.shape[1] * scale))), max(1, int(round(ink.shape[0] * scale)))), interpolation=cv2.INTER_AREA) > 0).astype(np.uint8)
            s["mask"], s["shape"] = bits(ink), list(ink.shape)
            s["mx"], s["my"] = int(round((x0 + xa) * scale)), int(round((y0 + ya) * scale))
        out[name] = dict(plate=plate, page=page, window=[x0, y0, x1, y1], sp=sp, scale=scale, strokes=strokes, boxes=boxes, letters=letters, neighbours=neigh,
                         ordinals=[s["ordinal"] for s in strokes], ink=bits(crop == 0), ink_shape=list(crop.shape))
        print(name, len(strokes), "strokes", len(boxes), "boxes", len(letters), "letters")
    with gzip.open(OUT, "wt") as fh:
        json.dump(out, fh)
    print("wrote", OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main(*sys.argv[1:3])
