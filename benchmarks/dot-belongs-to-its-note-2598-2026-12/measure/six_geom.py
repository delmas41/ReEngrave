"""2.598 B: the six judged dot bars (answers-2593-r9-dots.json): the mark in question, measured against its head from the ink (inkgeom). Marks and heads are the ids the trace
(a_trace.py) shows today; `real` = Sean's word.  python3 six_geom.py X OUT.json"""
import json, sys, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))
import pg, inkgeom, geom_run as G
X = pathlib.Path(sys.argv[1])
SIX = [  # tile, plate, extract, head, mark box (page px), what the mark is, Sean says real dot?
    (1, "litolff", "litolff.p11", "glyph/11/0/1/10/7", [1648, 624, 1654, 629], "speck, box `augmentationDot` glyph/11/0/1/10/1 (a tie's cut-off tip)", False),
    (2, "brahms", "brahms.p58", "glyph/5/1/12/9/12", [5369, 6831, 5387, 6849], "knob of the eighth rest, box `noteheadBlackInSpace` glyph/5/1/12/9/1 (refused too_narrow; read as rest8th)", False),
    (3, "brahms", "brahms.p58", "glyph/8/0/2/0/10", [1013, 1274, 1026, 1290], "box `augmentationDot` glyph/8/0/2/0/5", True),
    (4, "brahms", "brahms.p58", "glyph/8/0/3/5/19", [2870, 1575, 2884, 1590], "box `augmentationDot` glyph/8/0/3/5/10", True),
    (5, "brahms", "brahms.p58", "glyph/8/0/7/12/0", [5344, 2697, 5358, 2718], "unboxed ink blob (page stroke 4072)", True),
    (6, "brahms", "brahms.p58", "glyph/8/0/8/10/4", [4619, 2952, 4635, 2975], "unboxed ink blob (page stroke 3563)", True),
]
res = []
from tools.omr.staged import lane_report as L
for tile, plate, ex, head, mbox, what, real in SIX:
    d, boxes, byid, strokes, hink = G.load(X / (ex + ".extract.json"))
    hbox = boxes[head]["detail"]["bbox_page_px"]; pgn = int(head.split("/")[1])
    sp = G.sp_near(strokes, pgn, (hbox[0] + hbox[2]) / 2, (hbox[1] + hbox[3]) / 2, L.PLATES[plate]["unit"])
    m = inkgeom.measure(pg.page(plate, pgn), hbox, mbox, sp, hink.get(head))
    res.append(dict(tile=tile, plate=plate, head=head, what=what, real=real, sp=sp, mark_box=mbox, ink=m))
    print(tile, "real" if real else "NOT", plate, "sp %.1f" % sp, {k: round(v, 2) for k, v in m.items() if k in ("gap_sp", "gap_hw", "dy_sp", "dot_w_sp", "dot_h_sp", "head_w_ink", "dot_px")}, m.get("head_by"))
pathlib.Path(sys.argv[2]).write_text(json.dumps(res))
