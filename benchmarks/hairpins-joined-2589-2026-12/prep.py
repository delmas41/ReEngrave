"""2.589: save the CV hairpin reader's production inputs (page ink, blanked ink, staff rows) for PLATE PAGES from a saved gathered record."""
import json, sys, numpy as np
sys.path.insert(0, '.')
from tools.omr import hairpin_detection as H
from tools.omr.staged import cell_map
from tools.omr.staged.gather import _spacing, _system_local
from tools.omr.staged.record_io import load_record
EDS = {"brahms": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf",
       "litolff": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf"}
W = '/private/tmp/claude-501/s/939606582134/scratchpad/l2589/pages/'
import os; os.makedirs(W, exist_ok=True)
plate, rec_path, pages = sys.argv[1], sys.argv[2], [int(p) for p in sys.argv[3].split(',')]
res = load_record(rec_path); rec = res.get('record', res)
cv = {}
for p in pages:
    det = [(o['detail']['bbox_page_px'], o['value'][0]) for o in rec['observations'] if o.get('quantity') == 'glyph_box' and o['subject'].split('/')[1] == str(p)
           and int(o['subject'].split('/')[-1]) < 100000 and (o.get('detail') or {}).get('bbox_page_px')]
    cv[p] = [o['detail']['bbox_page_px'] for o in rec['observations'] if o.get('quantity') == 'wedge_box' and o['reader'] == 'cv_hairpins' and o['subject'].split('/')[1] == str(p)]
    (pws, cells), = cell_map.load_prepared(EDS[plate], [p])
    ink = (pws.page.binary == 0).astype(np.uint8) * 255
    rows = []
    for st in pws.staves:
        sp = _spacing(st); ys = [float(y) for y in st.line_ys]
        if sp and len(ys) >= 2:
            rows.append({"index": st.staff_index, "top": min(ys), "bottom": max(ys), "spacing": float(sp)})
    local = _system_local(pws.staves)
    med = sorted(r["spacing"] for r in rows)[len(rows) // 2]
    blanked = H.blank_point_detections(ink, [(b[0], b[1], b[2] - b[0], b[3] - b[1], c) for b, c in det], med)
    np.save(W + '%s_%d_ink.npy' % (plate, p), ink); np.save(W + '%s_%d_blanked.npy' % (plate, p), blanked)
    json.dump(dict(rows=rows, local={str(k): v for k, v in local.items()}, med=med, record_cv=cv[p]), open(W + '%s_%d.json' % (plate, p), 'w'))
    print(plate, p, 'rows', len(rows), 'det', len(det), 'record cv', len(cv[p]))
