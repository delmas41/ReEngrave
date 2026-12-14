"""2.506 stage 2: score detections.pkl against Sean's bar truth. Chord arms (77), off-row hollow boxes, never side (40 hollow + 40 black singles).
Matching rules are 2.504's two_detectors.py, unchanged: a head is boxed when ONE separate hollow box (height < 1.5 sp) covers its pitch row (+-0.15 sp); the chord column x comes from hollow boxes near any head row, here pooled over the arms (colx_mode)."""
import sys, os, csv, pickle, re, random, statistics as st, collections, json
import numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import truth as TR
LET = {'C': 0, 'D': 1, 'E': 2, 'F': 3, 'G': 4, 'A': 5, 'B': 6}
CLEFS = {'G': ('E', 4), 'F': ('G', 2), 'alto': ('F', 3), 'tenor': ('D', 3)}
def dia(l, o): return o * 7 + LET[l]
def tparse(p):
    m = re.match(r'([A-G])([#bn]*)(-?\d+)$', p); return m.group(1), int(m.group(3))
def hollow(n): return n.startswith('noteheadHalf') or n.startswith('noteheadWhole')
def black(n): return n.startswith('noteheadBlack')
ARMS = ['C16', 'V16', 'V20', 'V24', 'V32']
def main(pk, out):
    D = pickle.load(open(pk, 'rb'))
    trows = list(csv.DictReader(open(os.path.join(os.path.dirname(__file__), 'truth77_from_2497.tsv')), delimiter='\t'))
    chords = []
    for page in (2, 3):
        for b in TR.load(page):
            for k, c in enumerate([c for c in b['chords'] if c['narrow']]): chords.append((page, b, c, k))
    assert len(chords) == len(trows) == 77
    colmode = os.environ.get('COLX', 'C16')
    rows = []; heads_of_cell = collections.defaultdict(list)
    for (page, b, c, rank), tr in zip(chords, trows):
        key = (page, b['system'], b['staff'], b['cell'])
        if key not in D: rows.append(dict(note='no cell', night=tr['result_on'], page=page, bar=b['bar'], inst=b['name'], printed=' '.join(c['pitches']))); continue
        e = D[key]; ys = e['ys']; sp = e['sp']
        bl, bo = CLEFS.get(tr['clef_on'], CLEFS['G']); base = dia(bl, bo)
        hy = sorted(ys[4] - (dia(*tparse(p)) - base) * sp / 2 for p in c['pitches'])
        hol = {a: [x for x in (e['arms'][a] or []) if hollow(x[1])] for a in ARMS}
        usearms = ARMS if colmode == 'ALL' else [colmode]
        cols = collections.defaultdict(set)
        for a in usearms:
            for (bb, nm, cf) in hol[a]:
                cx = (bb[0] + bb[2]) / 2; cy = (bb[1] + bb[3]) / 2
                for i, y in enumerate(hy):
                    if abs(cy - y) <= 0.6 * sp: cols[round(cx / (0.9 * sp))].add((i, round(cx)))
        sc = sorted(((len({i for i, _ in v}), k) for k, v in cols.items()), reverse=True)
        r = dict(page=page, system=b['system'], staff=b['staff'], bar=b['bar'], inst=b['name'], printed=' '.join(c['pitches']), night=tr['result_on'], kind=tr['wrong_kind_on'], sp=sp, hy=hy, key=key)
        colx = None
        if sc:
            top = sorted(k for n, k in sc if n == sc[0][0]); k = top[min(rank, len(top) - 1)]; colx = float(np.mean([x for _, x in cols[k]]))
        r['colx'] = colx
        for a in ARMS:
            if e['arms'][a] is None or colx is None:
                r[a] = dict(boxed=0, n=0, up=None); continue
            near = [bb for (bb, nm, cf) in hol[a] if abs((bb[0] + bb[2]) / 2 - colx) <= 0.9 * sp]
            used = set(); got = []
            for i, y in enumerate(hy):
                cand = [(abs((bb[1] + bb[3]) / 2 - y), j) for j, bb in enumerate(near) if j not in used and bb[1] - 0.15 * sp <= y <= bb[3] + 0.15 * sp and (bb[3] - bb[1]) < 1.5 * sp]
                if cand: j = min(cand)[1]; used.add(j); got.append(near[j])
                else: got.append(None)
            u = got[0]
            r[a] = dict(boxed=int(all(g is not None for g in got)), n=sum(g is not None for g in got), up=None if u is None else round(((u[1] + u[3]) / 2 - hy[0]) / sp, 3),
                        upbox=None if u is None else (u[1] - hy[0]) / sp)
        rows.append(r)
        if key not in heads_of_cell:
            hs = []
            for ev in TR.load(page):
                if (ev['system'], ev['staff'], ev['cell']) == key[1:]:
                    for tok in str(ev['raw']).split():
                        m = re.match(r'(.+?)/(\d+)', tok)
                        if m and int(m.group(2)) <= 2 and not m.group(1).startswith('r'):
                            for p in m.group(1).split('+'):
                                if re.match(r'[A-G][#bn]*-?\d+$', p): hs.append(ys[4] - (dia(*tparse(p)) - base) * sp / 2)
            heads_of_cell[key] = hs
    R = [r for r in rows if 'hy' in r]
    L = ['COLX mode %s; chords with cell %d of 77; with a column %d' % (colmode, len(R), len([r for r in R if r['colx'] is not None]))]
    for a in ARMS:
        both = sum(r[a]['boxed'] for r in R); one = sum(1 for r in R if r[a]['n'] == 1); none = sum(1 for r in R if r[a]['n'] == 0)
        v = [r[a]['up'] for r in R if r[a]['up'] is not None]
        comp = [r for r in R if r[a]['boxed'] and not r['C16']['boxed']]; lost = [r for r in R if r['C16']['boxed'] and not r[a]['boxed']]
        # upper box centre vs Sean's step on the completed ones; also on all both-boxed
        cc = [r[a]['up'] for r in comp if r[a]['up'] is not None]
        bb = [r[a]['up'] for r in R if r[a]['boxed'] and r[a]['up'] is not None]
        off = 0
        for key, hs in heads_of_cell.items():
            e = D[key]
            if e['arms'][a] is None: continue
            off += sum(1 for (bx, nm, cf) in e['arms'][a] if hollow(nm) and not any(abs((bx[1] + bx[3]) / 2 - y) <= 0.6 * e['sp'] for y in hs))
        L.append('%s both %d | one %d | none %d | completed vs C16 %d | lost vs C16 %d | upper centre (sp, vs head row) all-both n=%d median %s ; completed n=%d median %s, within 0.25: %d | off-row hollow boxes in %d chord cells: %d'
                 % (a, both, one, none, len(comp), len(lost), len(bb), ('%+.2f' % st.median(bb)) if bb else '-', len(cc), ('%+.2f' % st.median(cc)) if cc else '-', sum(1 for x in cc if abs(x) <= 0.25), len(heads_of_cell), off))
    L.append('night(ON) cross-tab (both boxed): ' + ' ; '.join('%s: %s' % (res, ' '.join('%s=%d/%d' % (a, sum(r[a]['boxed'] for r in R if r['night'] == res), len([r for r in R if r['night'] == res])) for a in ARMS)) for res in ('RIGHT', 'WRONG')))
    # ---- never side
    random.seed(506)
    pool = {'hollow': [], 'black': []}
    for key, e in D.items():
        page = key[0]
        for b in TR.load(page):
            if (b['system'], b['staff'], b['cell']) != key[1:] or not b['complete'] or not isinstance(b['raw'], str) or '+' in b['raw']: continue
            clef = 'G'
            # clef: take from the chord rows when known else skip; truth rows carry clef only for chords -> use bar-level instrument name
            nm = b['name'].lower()
            pool.setdefault('_bars', []).append((key, b))
    pickle.dump(pool.get('_bars', []), open(out + '.bars.pkl', 'wb'))
    open(out, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
    pickle.dump(dict(rows=rows), open(out + '.rows.pkl', 'wb'))
if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
