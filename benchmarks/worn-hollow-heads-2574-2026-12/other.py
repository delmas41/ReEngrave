"""2.574 the prototype on other publishers, reader level: Mozart 40/i (Barenreiter) pp 18, 20; Tchaikovsky 4/i (Jurgenson) pp 141, 143.
Every head box of the page held, other marks' confident boxes claimed; the page binary 2.573 saved (render_page at 600 dpi). No truth
exists there: the count of proposals is the measure (a flood is a failure). Read only.   python3 other.py"""
import sys, json, collections, numpy as np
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
        got = W.read_page(ink, sp, held=held, claimed=claimed)
        out['%s_%d' % (name, pg)] = dict(sp=sp, heads_boxed=len(held), proposed=len(got['heads']),
                                         props=[dict(mid=h['mid'], slit=h['slit_sp2'], dx=h['dx_sp']) for h in got['heads']],
                                         refused=collections.Counter(c['why'] for c in got['refused']).most_common(8))
        print(name, pg, 'sp %.1f' % sp, 'head boxes', len(held), 'proposed', len(got['heads']), flush=True)
json.dump(out, open(S + 'l2574/other.json', 'w'), indent=0, default=str)
