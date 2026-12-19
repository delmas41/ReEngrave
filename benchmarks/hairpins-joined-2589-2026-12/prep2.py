"""2.589: reader inputs for frozen-sample Brahms pages from the 12-08 slice (detector boxes from glyph_box rows; page ink from the cell-map master)."""
import json, sys, numpy as np, os
sys.path.insert(0, '.')
from tools.omr import hairpin_detection as H
from tools.omr.staged import cell_map
from tools.omr.staged.gather import _spacing, _system_local
PDF = "/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"
SL = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261208-night/brahms-keyed/d9269359bf1d/observations.jsonl"
W = '/private/tmp/claude-501/s/939606582134/scratchpad/l2589/pages/'
pages = [int(p) for p in sys.argv[1].split(',')]
det = {p: [] for p in pages}; cv = {p: [] for p in pages}
with open(SL) as fh:
    for line in fh:
        if '"glyph_box"' not in line and '"wedge_box"' not in line:
            continue
        o = json.loads(line); s = o['subject'].split('/')
        if len(s) < 2 or not s[1].isdigit() or int(s[1]) not in det: continue
        p = int(s[1]); b = (o.get('detail') or {}).get('bbox_page_px')
        if o['quantity'] == 'glyph_box' and b and int(s[-1]) < 100000: det[p].append((b, o['value'][0]))
        if o['quantity'] == 'wedge_box' and o['reader'] == 'cv_hairpins': cv[p].append(b)
for p in pages:
    (pws, cells), = cell_map.load_prepared(PDF, [p])
    ink = (pws.page.binary == 0).astype(np.uint8) * 255
    rows = []
    for st in pws.staves:
        sp = _spacing(st); ys = [float(y) for y in st.line_ys]
        if sp and len(ys) >= 2: rows.append({"index": st.staff_index, "top": min(ys), "bottom": max(ys), "spacing": float(sp)})
    local = _system_local(pws.staves); med = sorted(r["spacing"] for r in rows)[len(rows) // 2]
    blanked = H.blank_point_detections(ink, [(b[0], b[1], b[2] - b[0], b[3] - b[1], c) for b, c in det[p]], med)
    np.save(W + 'brahms_%d_ink.npy' % p, ink); np.save(W + 'brahms_%d_blanked.npy' % p, blanked)
    json.dump(dict(rows=rows, local={str(k): v for k, v in local.items()}, med=med, record_cv=cv[p]), open(W + 'brahms_%d.json' % p, 'w'))
    print('brahms', p, 'det', len(det[p]), 'night cv', len(cv[p]), flush=True)
