"""2.506 never side: single heads in Sean's complete-pitch bars with no chord token; 'right' = the shipped detector (C16) has exactly one same-family box near the pitch row, centre within 0.25 sp of the row (ours; Sean's pitch is the row). Then each arm: kept / dropped / moved >0.25 sp."""
import sys, os, re, pickle, random, collections
sys.path.insert(0, os.path.dirname(__file__)); import truth as TR
from scale_score import dia, tparse, CLEFS, hollow, black
CL = {'Flutes': 'G', 'Oboes': 'G', 'Clarinets': 'G', 'Violin I': 'G', 'Violin II': 'G', 'Bassoons': 'F', 'Cello & Bass': 'F'}
ARMS = ['C16', 'V16', 'V20', 'V24', 'V32']
D = pickle.load(open(sys.argv[1], 'rb'))
cands = {'hollow': [], 'black': []}
for key, e in D.items():
    for b in TR.load(key[0]):
        if (b['system'], b['staff'], b['cell']) != key[1:] or not b['complete'] or not isinstance(b['raw'], str) or '+' in b['raw'] or b['name'] not in CL: continue
        bl, bo = CLEFS[CL[b['name']]]; base = dia(bl, bo); ys = e['ys']; sp = e['sp']
        toks = []
        for tok in b['raw'].split():
            m = re.match(r'(.+?)/(\d+)', tok)
            if m and not m.group(1).startswith('r') and re.match(r'[A-G][#bn]*-?\d+$', m.group(1)): toks.append((m.group(1), int(m.group(2))))
        for p, v in toks:
            fam = 'hollow' if v <= 2 else 'black' if v == 4 else None
            if fam is None: continue
            y = ys[4] - (dia(*tparse(p)) - base) * sp / 2
            if sum(1 for q, _ in toks if q == p) != 1: continue
            fn = hollow if fam == 'hollow' else black
            near = [x for x in e['arms']['C16'] if fn(x[1]) and abs((x[0][1] + x[0][3]) / 2 - y) <= 0.6 * sp]
            if len(near) != 1: continue
            bb = near[0][0]
            if abs((bb[1] + bb[3]) / 2 - y) > 0.25 * sp or (bb[3] - bb[1]) >= 1.5 * sp: continue
            cands[fam].append((key, b['bar'], p, y, (bb[0] + bb[2]) / 2, fam))
random.seed(506)
rep = []
for fam in ('hollow', 'black'):
    c = cands[fam]; random.shuffle(c); c = c[:40]
    rep.append('%s: candidates %d, used %d' % (fam, len(cands[fam]), len(c)))
    for a in ARMS:
        kept = drop = moved = 0; fp = 0
        for key, bar, p, y, x, _ in c:
            e = D[key]; sp = e['sp']; fn = hollow if fam == 'hollow' else black
            if e['arms'][a] is None: drop += 1; continue
            box = [t for t in e['arms'][a] if fn(t[1]) and abs((t[0][0] + t[0][2]) / 2 - x) <= 0.9 * sp and t[0][1] - 0.15 * sp <= y <= t[0][3] + 0.15 * sp and (t[0][3] - t[0][1]) < 1.5 * sp]
            if not box: drop += 1
            else:
                cy = min(abs((t[0][1] + t[0][3]) / 2 - y) for t in box) / sp
                if cy > 0.25: moved += 1
                else: kept += 1
        rep.append('  %s kept %d dropped %d moved>0.25sp %d (of %d)' % (a, kept, drop, moved, len(c)))
open(sys.argv[2], 'w').write('\n'.join(rep) + '\n'); print('\n'.join(rep))
