import collections, pickle, json
from lib import S
from classify import truth_of, value_of
C = pickle.load(open(S + '/l2568/work/classified.pkl', 'rb'))
TP = {'litolff': (2, 3), 'brahms': (1,)}
c1 = collections.Counter(); c2 = collections.Counter(); c3 = collections.Counter()
for plate, g, fate, lost, fx in C['rows']:
    f = fx['final']
    black = (f.get('detail') or {}).get('head_is_open') is False or (fx['chain'][0].get('detail') or {}).get('head_is_open') is False
    if fx['P_STEM'] and not lost:
        c1[(plate, 'black' if black else 'open/unknown', f['reason'], value_of(f['value']))] += 1
    # page pair on black heads with one stem joined
    if fx['hs'] == 'decided' and black and len(fx['stems']) == 1:
        s = fx['stems'][0]; w = s['was']; pb = s['pb']
        if w[0] is None or not pb: continue
        if w[0] != w[1]:
            kind = 'cell open'
        elif pb.get('state') == 'read':
            kind = 'agree' if pb.get('certain') == w[0] else 'both read, differ'
        else:
            kind = 'cell settled, page open'
        c2[(plate, 'lost' if lost else 'decided', kind)] += 1
        if int(g.split('/')[1]) in TP[plate]:
            t = truth_of(plate, g)
            if t:
                L = t['levels']
                who = []
                if w[0] == w[1] and w[0] == L: who.append('cell')
                if pb.get('state') == 'read' and pb.get('certain') == L: who.append('page')
                c3[(plate, 'lost' if lost else 'decided', kind, '+'.join(who) or 'neither')] += 1
print('== STEM pair, decided side'); [print('  ', n, k) for k, n in sorted(c1.items(), key=lambda x: -x[1])]
print('== PAGE pair on black heads, one stem joined'); [print('  ', n, k) for k, n in sorted(c2.items(), key=str)]
print('== ... against truth (who matches truth levels)'); [print('  ', n, k) for k, n in sorted(c3.items(), key=str)]
