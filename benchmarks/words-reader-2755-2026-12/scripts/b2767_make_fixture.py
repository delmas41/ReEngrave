"""Fixture for tests/test_broken_sharp_2767.py: the real pixels of the cells and their boxes. usage (repo root): python3 make_fixture.py"""
import io, json, os, pickle, sys
import numpy as np
sys.path.insert(0, os.getcwd())
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2767')
from tools.omr.staged import pipeline, gather as G, record as R


def det_of(r):
    v, d = r['value'], r.get('detail') or {}
    riv = [(x['class'], x['conf']) for x in ((d.get('one_ink') or {}).get('rivals') or [])]
    return dict(gi=0, smufl_name=v[0], category=d.get('category'), box=[v[1], v[2], v[3], v[4]], rivals=riv, absorbed=d.get('one_ink_absorbed_by'), source=d.get('source'))

A = '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/landing/'
W = '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2767/'
ED = '/Users/seanjohnson/Desktop/ReEngrave/library/editions'
PDF = {'lit': ED + '/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf',
       'bra': ED + '/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'}
rows = {n: pickle.load(open(W + n + '.cells.pkl', 'rb')) for n in ('lit03', 'bra35', 'bra1819')}


def first(n, page, cls, why):
    return [o['subject'] for o in rows[n] if 'fam' in o and o['subject'].split('/')[1] == page and o['cls'] == cls and o['fam']['why'] == why][0]


CASES = {
    'clarinets_18': ('lit03', 'glyph/1/0/2/1/12'),                                      # the printed sharp, right upright broken
    'flat_lit': ('lit03', first('lit03', '2', 'accidentalFlat', 'one_stem_with_a_bowl')),
    'flat_bra': ('bra35', 'glyph/4/0/0/1/0'),
    'sharp_lit': ('lit03', first('lit03', '1', 'accidentalSharp', 'stems_level')),
    'sharp_bra': ('bra35', 'glyph/4/0/1/6/13'),
    'flat_two_bars_no_upright': ('bra35', 'glyph/4/0/7/2/2'),                           # lines run out of its left side
    'flat_uprights_no_bars': ('bra35', 'glyph/4/0/1/2/3'),                             # a neighbour's ink stands where a second upright would
}
arrays, meta = {}, {}
recs, cache = {}, {}
for name, (n, subj) in CASES.items():
    if n not in recs:
        recs[n] = json.load(open(A + n + '.unset.rec.json'))['record']
    _, p, s, st, ci, gi = subj.split('/')
    key = (int(p), int(s), int(st), int(ci))
    if int(p) not in cache.get(n, {}):
        pws, cells = pipeline.prepare_pages(PDF[n[:3]], [int(p)])[0]
        local = G._system_local(pws.staves)
        cache.setdefault(n, {})[int(p)] = {(c.page_index, local[c.staff_index][0], local[c.staff_index][1], c.measure_index): c for c in cells}
    c = cache[n][int(p)][key]
    prefix = 'glyph/%d/%d/%d/%d/' % key
    boxes = sorted(((int(r['subject'].rsplit('/', 1)[1]), r) for r in recs[n]['observations'] if r['quantity'] == 'glyph_box' and r['subject'].startswith(prefix)), key=lambda t: t[0])
    dets = [dict(det_of(r), gi=i) for i, r in boxes]
    arrays[name + '_no_staff'] = np.packbits(c.image_no_staff < 128)
    arrays[name + '_binary'] = np.packbits(c.binary < 128)
    assert set(np.unique(c.image_no_staff)) <= {0, 255}, np.unique(c.image_no_staff)[:10]
    meta[name] = dict(subject=subj, plate=n, gi=int(gi), shape=list(c.image_no_staff.shape), lines=[float(v) for v in c.staff_line_ys_canonical], dets=dets)
arrays['meta'] = np.frombuffer(json.dumps(meta).encode(), dtype=np.uint8)
np.savez_compressed('tools/omr/tests/data_broken_sharp_2767.npz', **arrays)
print({k: v['subject'] for k, v in meta.items()})
