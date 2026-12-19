"""2.589 micro test: run the CV hairpin reader on Brahms p1's real page ink (production inputs: cell-map master pws.page.binary, staff rows,
detector boxes from the saved gathered record), reproduce the record's finds, and save the inputs for diagnosis."""
import json, sys, numpy as np, pickle
sys.path.insert(0, '.')
from tools.omr import hairpin_detection as H
from tools.omr.staged import cell_map, hairpin_reach
from tools.omr.staged.gather import _spacing, _system_local
PDF = "/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"
W = '/private/tmp/claude-501/s/939606582134/scratchpad/l2589/'
rows_rec = json.load(open(W + 'p1_rows.json'))
det = [(o['detail']['bbox_page_px'], o['value'][0]) for o in rows_rec if o['quantity'] == 'glyph_box' and int(o['subject'].split('/')[-1]) < 100000 and o.get('detail', {}).get('bbox_page_px')]
(pws, cells), = cell_map.load_prepared(PDF, [1])
ink = (pws.page.binary == 0).astype(np.uint8) * 255
rows = []
for st in pws.staves:
    sp = _spacing(st); ys = [float(y) for y in st.line_ys]
    if sp and len(ys) >= 2:
        rows.append({"index": st.staff_index, "top": min(ys), "bottom": max(ys), "spacing": float(sp)})
local = _system_local(pws.staves)
med = sorted(r["spacing"] for r in rows)[len(rows) // 2]
boxes = [(b[0], b[1], b[2] - b[0], b[3] - b[1], c) for b, c in det]
blanked = H.blank_point_detections(ink, boxes, med)
np.save(W + 'ink.npy', ink); np.save(W + 'blanked.npy', blanked)
json.dump(dict(rows=rows, local={str(k): v for k, v in local.items()}, med=med), open(W + 'staves.json', 'w'))
refused = []; one = []
f = H.detect_hairpins(ink, rows, blanked, reach=hairpin_reach.enabled(), no_beams=hairpin_reach.not_a_beam_enabled(), refused=refused,
                      two_arms=hairpin_reach.two_arms_enabled(), one_stroke=one, straight_arms=hairpin_reach.straight_arms_enabled())
print('found', len(f), 'beam-refused', len(refused), 'one-stroke', len(one), 'med', med)
rec_cv = sorted(tuple(int(round(v)) for v in o['detail']['bbox_page_px']) for o in json.load(open(W + 'brahms_gather_wedges.json'))['obs'] if o['reader'] == 'cv_hairpins' and o['subject'].split('/')[1] == '1')
mine = sorted((h.x, h.y, h.x + h.width, h.y + h.height) for h in f)
print('record', len(rec_cv), 'same boxes', len(set(rec_cv) & set(mine)))
print('only record', sorted(set(rec_cv) - set(mine))[:10]); print('only mine', sorted(set(mine) - set(rec_cv))[:10])
