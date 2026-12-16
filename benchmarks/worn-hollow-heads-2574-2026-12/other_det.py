"""2.574 micro test, other publishers: the slit prototype's proposals kept only inside a detector notehead box (det_all.py, floor
0.05 / 0.10) that no record head box holds. Mozart pp 18, 20; Tchaikovsky pp 141, 143. No truth there.  python3 other_det.py"""
import sys, json, numpy as np
sys.path.insert(0, '.'); sys.path.insert(0, '../..'); sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/l2574/b2573')
import reader_proto as W
import other_publishers as OP
from tools.omr.staged.stem_end_heads import is_head, _OTHER_FAMILY_PREFIXES
S = '/private/tmp/claude-501/s/939606582134/scratchpad/'
out = {}
for name, pages in (('mozart', (18, 20)), ('tchaikovsky', (141, 143))):
    obs, _ = OP.extract(name, set(pages))
    boxes = [dict(subj=o['subject'], cls=o['value'][0], conf=float(o['score'] or 0), box=[float(v) for v in o['detail']['bbox_page_px']])
             for o in obs['glyph_box'] if (o['detail'] or {}).get('bbox_page_px')]
    for pg in pages:
        ink = np.load(S + 'l2573/bin_%s_%d.npy' % (name, pg)) == 0
        sp = float(np.median([float(o['value']) for o in obs['staff_spacing'] if OP.page_of(o['subject']) == pg]))
        pb = [b for b in boxes if OP.page_of(b['subj']) == pg]
        held = [b['box'] for b in pb if is_head(b['cls'])]
        claimed = [b['box'] for b in pb if str(b['cls']).startswith(_OTHER_FAMILY_PREFIXES + ('dynamic', 'flag')) and b['conf'] >= 0.25]
        dets = json.load(open(S + 'l2574/det_%s_%d.json' % (name, pg)))
        pre = W.prepare(ink, sp)
        for u in (99.0, 2.4):
            W.FAR_UPRIGHT_SP = u
            heads = W.read_page(ink, sp, held=held, claimed=claimed, pre=pre)['heads']
            for fl in (0.05, 0.10):
                free = [d['box'] for d in dets if d['conf'] >= fl and not any(h[0] <= (d['box'][0] + d['box'][2]) / 2 <= h[2] and h[1] <= (d['box'][1] + d['box'][3]) / 2 <= h[3] for h in held)]
                kept = [h for h in heads if any(b[0] <= h['mid'][0] <= b[2] and b[1] <= h['mid'][1] <= b[3] for b in free)]
                out['%s_%d_up%s_f%s' % (name, pg, u, fl)] = dict(slit_only=len(heads), kept=len(kept), mids=[k['mid'] for k in kept])
                print(name, pg, 'uprights', u, 'floor', fl, 'slit alone', len(heads), 'kept', len(kept), flush=True)
json.dump(out, open(S + 'l2574/other_det.json', 'w'), indent=0, default=str)
