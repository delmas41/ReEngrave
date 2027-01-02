"""Cuts `tools/omr/tests/data_word_store_2756.npz`: the real pixels of two of the 12-31 failures (Brahms p1 bar 16 `cresc.`, p19 bar 364 `più`), the copies each
two-page read had, and copies the whole-score store holds. Needs the Brahms word store (`python3 -m tools.omr.staged.word_store build`) and the slices' page looks
(`library/_manager-reads-0101/l2756r2/*.looks.pkl`, written by the round's replay). Run from the repository root with PYTHONPATH=. ."""
import json, os, pickle

import cv2
import numpy as np

from tools.omr.staged import page_words as PW, word_store as WS

L = '/Users/seanjohnson/Desktop/ReEngrave/library/'
W = L + '_manager-reads-0101/l2756r2/'
PDF = L + 'editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'
OUT = 'tools/omr/tests/data_word_store_2756.npz'
store, _note = WS.load(PDF)
arr, meta = {}, {}


def keep(tag, copies):
    rows = []
    for i, (k, m, t) in enumerate(copies):
        arr['%s%d' % (tag, i)] = m
        rows.append(['%s%d' % (tag, i), k, t])
    return rows


for case, slice_, page, word, printed_at, other in (('cresc', 'bra01', 1, 'cresc', [1543, 7104, 1708, 7140], []),
                                                    ('piu', 'bra1819', 19, 'piu', [1992, 6832, 2114, 6899], [])):
    looks = pickle.load(open(W + slice_ + '.looks.pkl', 'rb'))
    lk = [l for l in looks if l.page == page][0]
    own = [c for c in PW.copies(looks) if c[0] == word]
    stored = [c for p in store.looks for c in store.looks[p].own_copies if c[0] == word and p not in {l.page for l in looks}][:12]
    x0, y0, x1, y1 = printed_at[0] - 500, printed_at[1] - 260, printed_at[2] + 400, printed_at[3] + 260
    s = lk.scale
    cx, cy = int(x0 * s), int(y0 * s)
    picture = cv2.imdecode(np.frombuffer(lk.png, np.uint8), cv2.IMREAD_GRAYSCALE)[cy:int(y1 * s), cx:int(x1 * s)]
    ox, oy = cx / s, cy / s
    staves = [[st.index, st.system, [y - oy for y in st.lines], st.x0 - ox] for st in sorted(lk.staves, key=lambda st: abs(st.top - printed_at[1]))[:3]]
    boxes = [dict(t=q['t'], b=[int(q['b'][0] - ox), int(q['b'][1] - oy), int(q['b'][2] - ox), int(q['b'][3] - oy)]) for q in lk.boxes
             if q['b'][0] >= x0 and q['b'][2] <= x1 and q['b'][1] >= y0 and q['b'][3] <= y1]
    arr[case + '_png'] = np.frombuffer(cv2.imencode('.png', picture)[1].tobytes(), np.uint8)
    meta[case] = dict(page=page, word=word, png=case + '_png', scale=s, staves=sorted(staves), boxes=boxes, own=keep(case + '_own', own), store=keep(case + '_store', stored),
                      printed_at=[printed_at[0] - ox, printed_at[1] - oy, printed_at[2] - ox, printed_at[3] - oy])
    print(case, 'own', len(own), 'stored', len(stored), 'alone', [g for _k, _m, g in PW.patterns(own)], 'with the store', [g for _k, _m, g in PW.patterns(own + stored)])
meta['two_copies'] = meta['piu']['own'][:2]
meta['third_copy'] = meta['piu']['store']
arr['meta'] = np.frombuffer(json.dumps(meta).encode(), np.uint8)
np.savez_compressed(OUT, **arr)
print(os.path.getsize(OUT), 'bytes')
