"""ROADMAP 2.401 round 2 -- cut the REAL-PIXEL control of `test_word_names_no_head_2_401_r2.py` (test tooling; run by hand, never by the suite).

    python3 benchmarks/dynamic-notehead-2026-12/fixture_2401_r2.py     # writes tools/omr/tests/data_word_head_2_401_r2.json.gz

No page read, no gather: the strokes' own rows (kind, box, length, thickness, contacts) and the word's claim row are the 20261208-night record's (read only); the PIXELS are one 600 dpi
crop of the edition page (`pdftoppm`), a stroke's mask being the dark paper inside its saved box (touching strokes may share a pixel; the rules read a mask only for ink contact
and for "how much of this stroke's ink lies in the rectangle").

  piu_p7   Litolff p7, system 0: the word `piu` (the word claim's rectangle [1046, 767, 1181, 838], source `direction_word`) names stroke 1564 -- the BODY of the black head `glyph/7/0/3/5/0`
           (detector box [1157.9, 810.7, 1180.3, 833.8], score 0.87) -- as a letter. The head's stem is stroke 1546 (7 sp long, 0.32 sp thick, cut by the staff lines and by the page-stroke
           splitter from the head's body: no `touches` row joins them), and a 3 px sliver of the head's right edge is stroke 1578.
"""
from __future__ import annotations

import base64
import gzip
import json
import pathlib
import subprocess
import tempfile

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "tools" / "omr" / "tests" / "data_word_head_2_401_r2.json.gz"
RECORD = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/beethoven5-litolff-mvt1-whole-20261208-night.record.json")
PAGE, SYSTEM = 7, 0
WIN = (1030, 750, 1200, 960)


#: The real page map's masks, measured on a 20261208-night-tag re-gather of Litolff p7 (a debug print of `window_mask`): stroke 1546 (the stem) stands at x 1158-1162 down the head's left
#: edge, stroke 1564 (the head's body) starts at x 1165, and TWO columns (x 1163-1164) belong to neither. The paper inside a stroke's saved box would make them touch; the map's masks do not.
REAL_CUT = {1546: ("xmax", 1162, 840), 1564: ("xmin", 1165, 0)}


def _pdf() -> pathlib.Path:
    import sys
    sys.path.insert(0, str(ROOT))
    from tools.omr.staged import lane_report as L
    return L.LIB / L.PLATES["litolff"]["pdf"]


def _pack(a: np.ndarray) -> str:
    return base64.b64encode(np.packbits(a.astype(bool)).tobytes()).decode()


def main() -> None:
    rec = json.load(open(RECORD))["record"]
    x0, y0, x1, y1 = WIN
    with tempfile.TemporaryDirectory() as td:
        base = pathlib.Path(td) / "crop"
        subprocess.run(["pdftoppm", "-r", "600", "-f", str(PAGE + 1), "-l", str(PAGE + 1), "-x", str(x0), "-y", str(y0), "-W", str(x1 - x0), "-H", str(y1 - y0),
                        "-gray", "-singlefile", "-png", str(_pdf()), str(base)], check=True)
        gray = np.array(Image.open(str(base) + ".png").convert("L"))
    dark = gray < 128
    strokes, n_strokes, rows, boxes = [], 0, [], []
    for o in rec["observations"]:
        q, s, dd = o["quantity"], o["subject"], o.get("detail") or {}
        if q == "page_stroke" and s == "page/%d" % PAGE:
            n_strokes = max(n_strokes, int(dd["ordinal"]) + 1)
            bx0, by0, bx1, by1 = dd["bbox_page_px"]
            if bx1 >= x0 and bx0 <= x1 and by1 >= y0 and by0 <= y1 and o["value"] != "barline":
                lx0, ly0, lx1, ly1 = max(int(bx0), x0) - x0, max(int(by0), y0) - y0, min(int(bx1), x1) - x0, min(int(by1), y1) - y0
                m = dark[ly0:ly1 + 1, lx0:lx1 + 1].copy()
                cut = REAL_CUT.get(int(dd["ordinal"]))
                if cut:                                          # the real page map's own mask, not the paper inside the box (see REAL_CUT)
                    cols = x0 + lx0 + np.arange(m.shape[1])[None, :]
                    rws = y0 + ly0 + np.arange(m.shape[0])[:, None]
                    m &= ~(((cols > cut[1]) & (rws <= cut[2])) if cut[0] == "xmax" else (cols < cut[1]))
                strokes.append(dict(i=int(dd["ordinal"]), kind=o["value"], box=[bx0, by0, bx1 - bx0, by1 - by0], length_sp=dd.get("length_spaces"),
                                    thickness_sp=dd.get("thickness_spaces"), end_steps=list(dd.get("end_steps_from_top") or (0.0, 0.0)), touches=[list(t) for t in dd.get("touches") or ()],
                                    mx=int(lx0 + x0), my=int(ly0 + y0), shape=list(m.shape), mask=_pack(m)))
        elif q == "claimed_area" and s.startswith("system/%d/" % PAGE):
            own = (dd.get("own_ink") or {})
            rows.append(dict(id=o["id"], system=s, value=o["value"], detail=dict(owner=dd.get("owner"), unit=dd.get("unit"), standing=dd.get("standing"), source=dd.get("source"),
                                                                                  named=own.get("page_strokes"), refused=own.get("refused"))))
        elif q == "glyph_box" and s.startswith("glyph/%d/%d/" % (PAGE, SYSTEM)):
            bb = dd.get("bbox_page_px")
            if bb and bb[2] >= x0 and bb[0] <= x1 and bb[3] >= y0 and bb[1] <= y1:
                boxes.append([str(o["value"][0] if isinstance(o["value"], list) else o["value"]), bb, s])
    rect = next(r["value"] for r in rows if r["system"] == "system/7/0" and r["detail"]["source"] == "direction_word" and 1564 in (r["detail"]["named"] or ()))
    case = dict(n_strokes=n_strokes, scale=1.0, sp=15.65, strokes=strokes, boxes=boxes, rows=[r for r in rows if r["detail"]["owner"] != "word"], rect=rect)
    with gzip.open(OUT, "wt") as fh:
        json.dump(dict(piu_p7=case), fh)
    print("wrote", OUT, len(strokes), "strokes, rect", rect)


if __name__ == "__main__":
    main()
