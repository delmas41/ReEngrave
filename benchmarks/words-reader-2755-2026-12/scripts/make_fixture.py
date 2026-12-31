"""Cuts `tools/omr/tests/data_words_rules_2756.npz` from Probe EL's saved looks and records (`library/_manager-reads-1231/probeEL/`, gitignored): real page pixels
and real rows of the cases the probe names, nothing drawn. Run from the repository root with PYTHONPATH=. ."""
import json, pickle, sys
import numpy as np
from tools.omr.staged import page_words as PW

P = '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
OUT = 'tools/omr/tests/data_words_rules_2756.npz'
meta, arr = {}, {}
slim = lambda n: pickle.load(open(P + n + '.slim.pkl', 'rb'))
looks = lambda n, p: [l for l in pickle.load(open(P + n + '.looks.pkl', 'rb')) if l.page == p][0]
on_page = lambda k, p, q: [r for s in ('observations', 'abstentions') for r in k[s] if r['subject'].split('/')[1] == str(p) and r['quantity'] == q]


def bits(name, ink):
    arr[name] = np.packbits(ink.astype(bool).ravel())
    return [int(v) for v in ink.shape]


# ── rule 1: the false "1." on the barline between two staves, Brahms p1 system 0 ──
k = slim('bra01')
st = pickle.load(open(P + 'bra01.molds.pkl', 'rb'))
look = [l for l in st.pages if l.page == 1][0]
x0, y0, x1, y1 = 1500, 750, 2250, 1150
shape = bits('barline', look.unpack('ink')[y0:y1, x0:x1])
strokes = []
for r in on_page(k, 1, 'page_stroke'):
    bx, by, w, h = r['detail']['stroke_box']
    if bx < x1 and bx + w > x0 and by < y1 and by + h > y0:
        d = r['detail']
        sl = d.get('slope')
        strokes.append([d['ordinal'], r['value'], [bx - x0, by - y0, w, h], sl, None if sl is None else d['intercept'] + sl * y0 - x0])
claims = []
for r in on_page(k, 1, 'claimed_area'):
    v = r.get('value')
    if (r['detail'] or {}).get('owner') == 'barline' and r['subject'].split('/')[2] == '0' and v and x0 < v[0] < x1:
        claims.append([v[0] - x0, v[1] - y0, v[2] - x0, v[3] - y0])
meta['barline'] = dict(shape=shape, strokes=strokes, claims=claims, false_one=[1808 - x0, 923 - y0, 1869 - x0, 982 - y0])

# ── rule 3: `pizz.` over a staccato (Brahms p25); control, a `cresc.` whose letters all stay (Litolff p8) ──
for name, n, p, pick in (('pizz', 'bra2425', 25, lambda r: r.get('value') == [2477.0, 2737.0, 2619.0, 2811.0]), ('cresc', 'lit69', 8, lambda r: (r.get('value') or [])[:2] == [2289.0, 4430.0])):
    k = slim(n)
    c = [r for r in on_page(k, p, 'claimed_area') if r['detail'].get('source') == 'direction_word' and pick(r)][0]
    ids = c['detail']['own_ink']['page_strokes']
    ps = {r['detail']['ordinal']: r['detail']['bbox_page_px'] for r in on_page(k, p, 'page_stroke')}
    lk = looks(n, p)
    im, s = lk.ink(), lk.scale
    vx0, vy0, vx1, vy1 = c['value']
    sx0, sy0, sx1, sy1 = int((vx0 - 60) * s), int((vy0 - 60) * s), int((vx1 + 60) * s), int((vy1 + 60) * s)
    arr[name] = im[sy0:sy1, sx0:sx1]
    ox, oy = sx0 / s, sy0 / s
    meta[name] = dict(scale=s, text=c['detail']['text'], strokes={i: [ps[i][0] - ox, ps[i][1] - oy, ps[i][2] - ox, ps[i][3] - oy] for i in ids}, box=[vx0 - ox, vy0 - oy, vx1 - ox, vy1 - oy])

# ── rule 2: an `a 2` on Brahms p19 known from the copies of an earlier page (p4) ──
p4, p19 = looks('bra35', 4), looks('bra1819', 19)
PW.words_there(p4)
copies = [c for c in p4.own_copies if c[0] in ('a2', 'piu')]
meta['a2'] = dict(scale=p19.scale, copies=[[c[0], c[2]] for c in copies])
for i, (_k, pic, _t) in enumerate(copies):
    arr["copy%d" % i] = pic
s = p19.scale
sx0, sy0, sx1, sy1 = int(1500 * s), int(700 * s), int(2150 * s), int(1150 * s)
arr['a2_page'] = p19.ink()[sy0:sy1, sx0:sx1]
ox, oy = sx0 / s, sy0 / s
meta['a2']['staves'] = [dict(i=q.index, sys=q.system, lines=[y - oy for y in q.lines], x0=q.x0 - ox) for q in p19.staves if q.lines[0] < sy1 / s and q.lines[-1] > sy0 / s]
meta['a2']['want'] = [1744 - ox, 925 - oy, 1829 - ox, 966 - oy]

arr['meta'] = np.frombuffer(json.dumps(meta).encode(), dtype=np.uint8)
np.savez_compressed(OUT, **arr)
print('written', OUT)
