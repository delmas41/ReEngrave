"""ROADMAP 2.378 stage 5g -- cut the REAL-PIXEL control of `test_word_ink_2_378_s5g.py` (test tooling; run by hand, never by the suite).

    python3 benchmarks/claim-order-2026-12/stage5g_fixtures.py     # writes tools/omr/tests/data_word_ink_2_378_s5g.json.gz

No page read, no gather: the strokes' own rows (kind, box, length, thickness, ink contacts) are the landing run's saved ON record's `page_stroke` rows of Brahms p5
(`out/lane-report/land-on/short/work/brahms.on.gathered.record.json`, read only), and the PIXELS are one 600 dpi crop of that page, read once from the edition PDF
(`pdftoppm`): a stroke's mask is the dark paper inside its saved box. Strokes that touch share ink, so a mask here may hold a neighbour's pixels (the letters rule reads a
mask only for "how much of this stroke's ink lies in the rectangle", and every stroke of this word lies wholly in or wholly out).

  fag_p5   Brahms p5, system 1 (also `rect2`, `K-Fag.`): the instrument name `Fag.` (the OCR rectangle [456, 4762, 587, 4833], the record's own claim row) with the real `g` and full stop at x 540-581.
           `staves` = the system's staff starts and lines as the record holds them (`staff_extent`, `staff_lines`): staff 5 starts at 537, left of every other staff.
"""
from __future__ import annotations

import base64
import gzip
import json
import pathlib
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "tools" / "omr" / "tests" / "data_word_ink_2_378_s5g.json.gz"
RECORD = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a517bbe7a278d23eb/out/lane-report/land-on/short/work/brahms.on.gathered.record.json")
PDF = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf")
PAGE, SYSTEM = 5, 1
WIN = (395, 4735, 705, 5030)
RECT = [456.0, 4762.0, 587.0, 4833.0]
RECT2 = [404.0, 4940.0, 607.0, 5016.0]          # `K-Fag.`, the next label of the same system: its full stop-like blob (stroke 442) was freed the same way


def _pack(a: np.ndarray) -> str:
    return base64.b64encode(np.packbits(a.astype(bool)).tobytes()).decode()


def main() -> None:
    rec = json.load(open(RECORD))["record"]
    x0, y0, x1, y1 = WIN
    with tempfile.TemporaryDirectory() as td:
        base = pathlib.Path(td) / "crop"
        subprocess.run(["pdftoppm", "-r", "600", "-f", str(PAGE + 1), "-l", str(PAGE + 1), "-x", str(x0), "-y", str(y0), "-W", str(x1 - x0), "-H", str(y1 - y0),
                        "-gray", "-singlefile", "-png", str(PDF), str(base)], check=True)
        gray = np.array(Image.open(str(base) + ".png").convert("L"))
    dark = gray < 128
    strokes, n_strokes = [], 0
    rows, boxes, staves = [], [], {}
    for o in rec["observations"]:
        q, s, dd = o["quantity"], o["subject"], o.get("detail") or {}
        if q == "page_stroke" and s == "page/%d" % PAGE:
            n_strokes = max(n_strokes, int(dd["ordinal"]) + 1)
            bx0, by0, bx1, by1 = dd["bbox_page_px"]
            if bx1 >= x0 and bx0 <= x1 and by1 >= y0 and by0 <= y1 and o["value"] != "barline":
                lx0, ly0, lx1, ly1 = max(int(bx0), x0) - x0, max(int(by0), y0) - y0, min(int(bx1), x1) - x0, min(int(by1), y1) - y0
                m = dark[ly0:ly1 + 1, lx0:lx1 + 1].copy()
                strokes.append(dict(i=int(dd["ordinal"]), kind=o["value"], box=[bx0, by0, bx1 - bx0, by1 - by0], length_sp=dd.get("length_spaces"),
                                    thickness_sp=dd.get("thickness_spaces"), end_steps=list(dd.get("end_steps_from_top") or (0.0, 0.0)), touches=[list(t) for t in dd.get("touches") or ()],
                                    mx=int(lx0 + x0), my=int(ly0 + y0), shape=list(m.shape), mask=_pack(m)))
        elif q == "claimed_area" and s == "system/%d/%d" % (PAGE, SYSTEM):
            rows.append(dict(id=o["id"], value=o["value"], detail=dict(owner=dd.get("owner"), unit=dd.get("unit"), standing=dd.get("standing"), source=dd.get("source"), text=dd.get("text"))))
        elif q == "glyph_box" and s.startswith("glyph/%d/%d/" % (PAGE, SYSTEM)):
            bb = dd.get("bbox_page_px")
            if bb and bb[2] >= x0 and bb[0] <= x1 and bb[3] >= y0 and bb[1] <= y1:
                boxes.append([str(o["value"][0] if isinstance(o["value"], list) else o["value"]), bb])
        elif q in ("staff_extent", "staff_lines") and s.startswith("staff/%d/%d/" % (PAGE, SYSTEM)):
            staves.setdefault(s, {})["x_start" if q == "staff_extent" else "lines"] = o["value"][0] if q == "staff_extent" else o["value"]
    case = dict(n_strokes=n_strokes, scale=1.0, sp=27.5, strokes=strokes, boxes=boxes, rows=rows, rect=RECT, rect2=RECT2,
                staves=[[v["x_start"], v["lines"]] for _k, v in sorted(staves.items()) if "x_start" in v and "lines" in v])
    with gzip.open(OUT, "wt") as fh:
        json.dump(dict(fag_p5=case), fh)
    print("wrote", OUT, len(strokes), "strokes,", len(case["staves"]), "staves")


if __name__ == "__main__":
    main()
