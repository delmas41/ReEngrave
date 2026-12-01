"""ROADMAP 2.369 r4: ONE tile for Sean -- the run the flag newly writes on Brahms p15 system 1 staff 4 (G2 -> A flat 2). Reading only.

Crops the 600-dpi page raster the pipeline uses (preprocessing.render_page: deskewed RGB), one staff plus the space below it, and draws ONE orange
box -- the arc reader's own run (page_arc obs:046340, `bbox_page_px`), inner edge exactly on the ink extent, 7 px thick, nothing else.

    python3 benchmarks/arc-unwitnessed-2026-11/r4/cut_p15_staff4_tile.py
"""
import json
import pathlib
import sys

import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.omr.preprocessing import render_page  # noqa: E402

PDF = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf")
RUN = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-runs/r4on/brahms.p15.binding.json")
PAGE, ROW = 15, "obs:046340"
CROP = (3560, 4770, 5000, 5075)  # x0, y0, x1, y1 page px
T = 7
ORANGE = (255, 140, 0)
OUT = ROOT / "out" / "print" / "arc-build"


def main() -> None:
    run = next(r for r in json.loads(RUN.read_text())["runs"] if r["id"] == ROW)["detail"]
    bx = run["bbox_page_px"]
    img = render_page(PDF, PAGE, dpi=600)  # the record's page number is the 0-based PDF page index (staff lines match at index 15)
    rgb = np.array(img.rgb)
    x0, y0, x1, y1 = CROP
    tile = rgb[y0:y1, x0:x1].copy()
    # box inner edge on the ink extent: the ring lies OUTSIDE [bx0,bx1]x[by0,by1]
    l, t, r, b = (int(round(bx[0])) - x0, int(round(bx[1])) - y0, int(round(bx[2])) - x0, int(round(bx[3])) - y0)
    tile[t - T:t, l - T:r + T] = ORANGE
    tile[b:b + T, l - T:r + T] = ORANGE
    tile[t:b, l - T:l] = ORANGE
    tile[t:b, r:r + T] = ORANGE
    OUT.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUT / "brahms_p15_s1_staff4_run.png"), cv2.cvtColor(tile, cv2.COLOR_RGB2BGR))
    (OUT / "brahms_p15_s1_staff4_run.json").write_text(json.dumps({
        "plate": "brahms", "page": PAGE, "system": 1, "staff": 4, "dpi": 600, "raster": "tools.omr.preprocessing.render_page (deskewed RGB)",
        "crop_page_px": list(CROP), "box_page_px": bx, "box_line_px": T, "box_colour": "orange",
        "box_is": "the arc reader's own run (cv_page_arcs page_arc %s, detail.bbox_page_px) -- ink extent of the traced run; inner edge of the ring sits on it; one run spans the tie G1->G2 (x 4046-4278) and the slur G2->Ab (x 4278-4491)" % ROW,
        "file_wrote": {"kind": "slur", "start": "glyph/15/1/4/9/0", "stop": "glyph/15/1/4/9/14", "start_pitch": "G2", "stop_pitch": "A-12",
                       "flag": "OMR_ARC_OTHER_LINE_IS_NOT_A_NOTE", "branch": "lane-2.369-r4", "run_record": str(RUN)},
        "question_for_sean": "Is the boxed ink a slur from the second G to the A flat, or the line of an (unread) decrescendo hairpin under a tie between the two G's?",
    }, indent=1))
    print(tile.shape, img.skew_correction_deg)


main()
