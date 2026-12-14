"""ROADMAP 2.483: replay the CV hairpin reader (`hairpin_detection.detect_hairpins`, as `gather.gather_wedge_boxes` calls it) on saved pages, flag
OFF vs ON, from the cell map's staves, the page binary and the detector boxes of a saved night record (`det_<plate>.json`: (page, x, y, w, h, class)).
    python3 replay_pages.py PLATE PAGE[,PAGE..] DET.json OUT.json
"""
import json, sys, os, numpy as np
sys.path.insert(0, '.')
from tools.omr import hairpin_detection as H
from tools.omr.staged import cell_map, hairpin_reach
from tools.omr.staged.gather import _spacing, _system_local
EDS = {"brahms": "library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf",
       "litolff": "library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf"}
plate, pages, det, outp = sys.argv[1], [int(p) for p in sys.argv[2].split(",")], json.load(open(sys.argv[3])), sys.argv[4]
res = {}
for page in pages:
    (pws, _cells), = cell_map.load_prepared(EDS[plate], [page])
    ink = (pws.page.binary == 0).astype(np.uint8) * 255
    rows = []
    for st in pws.staves:
        sp = _spacing(st); ys = [float(y) for y in st.line_ys]
        if sp and len(ys) >= 2:
            rows.append({"index": st.staff_index, "top": min(ys), "bottom": max(ys), "spacing": float(sp)})
    local = _system_local(pws.staves)
    med = sorted(r["spacing"] for r in rows)[len(rows) // 2]
    boxes = [(x, y, w, h, c) for (pg, x, y, w, h, c) in det if pg == page]
    blanked = H.blank_point_detections(ink, boxes, med)
    arms = {}
    for tag, flag in (("off", False), ("on", True)):
        refused = []; one = []
        f = H.detect_hairpins(ink, rows, blanked, reach=hairpin_reach.enabled(), no_beams=hairpin_reach.not_a_beam_enabled(), refused=refused,
                              two_arms=hairpin_reach.two_arms_enabled(), one_stroke=one, straight_arms=flag)
        arms[tag] = [dict(staff=h.staff_index, sys_st=list(local.get(h.staff_index, (-1, -1))), kind=h.kind, x=h.x, y=h.y, w=h.width, h=h.height) for h in f]
    res[page] = dict(arms=arms, med=med)
    print(plate, page, "off", len(arms["off"]), "on", len(arms["on"]), flush=True)
json.dump(res, open(outp, "w"))
