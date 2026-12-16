"""2.557: cut real-pixel controls -- for each chosen far head, the page raster around it and the exact inputs GATHER's reader gave
`ledger_grid.derive_note_first_step` (captured by a spy), coordinates shifted to the crop. The test replays them OFF and ON."""
import json, sys, os
import numpy as np
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/2557')
import reread as RR
from tools.omr.annotate import ledger_grid as lg

plate, sl, pages, out, want_json = sys.argv[1:6]
WANT = json.load(open(want_json))          # {subject: {"name":..., "want_off": pos, "want_on": pos, "why": ...}}
CAP = {}
_orig = RR.spy_read

def spy_read(ctx, subject, box, cls, gl):
    if subject not in WANT:
        return _orig(ctx, subject, box, cls, gl)
    o_nf = lg.derive_note_first_step
    def spy(img_gray, head_box, edge_y, sign, spacing, rungs_y, *a, **kw):
        CAP[subject] = dict(img=img_gray, head_box=head_box, edge_y=edge_y, sign=sign, spacing=spacing, rungs_y=list(rungs_y), a=a, kw=kw)
        return o_nf(img_gray, head_box, edge_y, sign, spacing, rungs_y, *a, **kw)
    lg.derive_note_first_step = spy
    try:
        r = ctx.read(subject, box, cls, gl)
    finally:
        lg.derive_note_first_step = o_nf
    return r, {}

RR.spy_read = spy_read
RR.main(plate, sl, pages, out + '.reread.json', set(WANT))
arrays, meta = {}, {}
for s, c in CAP.items():
    sp = float(c['spacing']); hb = [float(v) for v in c['head_box']]
    ys = [c['edge_y']] + list(c['rungs_y']) + [hb[1], hb[3]]
    y0 = int(max(0, min(ys) - 3 * sp)); y1 = int(min(c['img'].shape[0], max(ys) + 3 * sp))
    x0 = int(max(0, hb[0] - 5 * sp)); x1 = int(min(c['img'].shape[1], hb[2] + 5 * sp))
    crop = np.ascontiguousarray(c['img'][y0:y1, x0:x1])
    sh = lambda b: [float(b[0]) - x0, float(b[1]) - y0, float(b[2]) - x0, float(b[3]) - y0]
    kw = dict(c['kw'])
    if kw.get('not_ledger') is not None:
        kw['not_ledger'] = '__dropped__'
    a = list(c['a'])
    exclude = [sh(b) for b in (a[0] if a else kw.get('exclude_boxes') or [])]
    kw.pop('exclude_boxes', None)
    for key in ('far_side_partner_boxes', 'text_boxes', 'artic_boxes'):
        if kw.get(key) is not None:
            kw[key] = [sh(b) if len(b) == 4 and not isinstance(b[0], str) else b for b in kw[key]]
    # the page's own Otsu cut, so the crop binarises as the page did
    import cv2
    t_page, _ = cv2.threshold(c['img'], 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    key = s.replace('/', '_')
    arrays[key] = crop
    meta[s] = dict(WANT[s], key=key, origin=[x0, y0], head_box=sh(hb), edge_y=float(c['edge_y']) - y0, sign=float(c['sign']),
                   spacing=sp, rungs_y=[float(v) - y0 for v in c['rungs_y']], exclude_boxes=exclude, otsu_page=float(t_page),
                   kw={k: v for k, v in kw.items() if k not in ('img_gray',)})
np.savez_compressed(out + '.npz', **arrays)
json.dump(meta, open(out + '.json', 'w'), indent=1, default=str)
print('captured', len(CAP), 'of', len(WANT))
