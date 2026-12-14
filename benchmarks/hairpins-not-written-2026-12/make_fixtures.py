"""ROADMAP 2.483: the REAL pixels the control is built from (rule 7: never a drawing of what we think the case is). Cuts three crops of the blanked
page ink of the 20261213-night reading's pages, as `gather_wedge_boxes` searches it, into tools/omr/tests/data/hairpin_2483/*.png (0 = ink):
  clean_cresc_brahms_p1.png   a clean '<' 3.7 sp wide on Brahms p1 sys0 staff0 bar 11 (Sean's bar truth: a crescendo there, unread by the file)
  accent_brahms_p5.png        a '>' 2.3 sp wide over a note on Brahms p5 sys1 staff6 (an accent: never a hairpin)
  slur_cresc_brahms_p1.png    the long crescendo of Brahms p1 sys0 staff0 bar 8 with the slur that touches it (a slur must stay refused)
    python3 make_fixtures.py DET_BRAHMS.json
"""
import json, sys, numpy as np, cv2
sys.path.insert(0, '.')
from PIL import Image
from tools.omr import hairpin_detection as H
from tools.omr.staged import cell_map
from tools.omr.staged.gather import _spacing
PDF = "library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"
det = json.load(open(sys.argv[1]))
CUT = {"clean_cresc_brahms_p1": (1, (3190, 680, 3306, 722)), "accent_brahms_p5": (5, None), "slur_cresc_brahms_p1": (1, (995, 670, 1760, 800))}
for name, (page, box) in CUT.items():
    (pws, _c), = cell_map.load_prepared(PDF, [page])
    ink = (pws.page.binary == 0).astype(np.uint8) * 255
    rows = sorted(float(_spacing(s)) for s in pws.staves)
    blanked = H.blank_point_detections(ink, [(x, y, w, h, c) for (pg, x, y, w, h, c) in det if pg == page], rows[len(rows) // 2])
    if box is None:
        added = json.load(open(sys.argv[2]))
        a = [f for f in added if f["page"] == 5][0]
        box = (a["x"] - 8, a["y"] - 8, a["x"] + a["w"] + 8, a["y"] + a["h"] + 8)
    x0, y0, x1, y1 = box
    Image.fromarray(255 - blanked[y0:y1, x0:x1]).save("tools/omr/tests/data/hairpin_2483/%s.png" % name)
    print(name, box)
