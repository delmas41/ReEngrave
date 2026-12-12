"""Align our exported measures to the reference measures by note content (strings + bassoon), Needleman-Wunsch."""
import sys, json
from clefseq import load
def pitches(path):
    root = load(path); out = {}
    for part in root.iter('part'):
        ms = []
        for m in part.findall('measure'):
            s = set()
            for n in m.iter('note'):
                p = n.find('pitch')
                if p is not None:
                    s.add(p.findtext('step') + (p.findtext('alter') or '0') + p.findtext('octave'))
            ms.append(s)
        out[part.get('id')] = ms
    return out
def align(ref, our, pairs):
    n = len(our[pairs[0][0]]); m = len(ref[pairs[0][1][0]])
    def sim(i, j):
        t = 0.0
        for o, rs in pairs:
            a = our[o][i]; b = set().union(*[ref[r][j] for r in rs])
            if a or b:
                t += len(a & b) / len(a | b)
            else:
                t += 0.3
        return t / len(pairs)
    G = -0.4
    import numpy as np
    S = np.zeros((n + 1, m + 1)); B = np.zeros((n + 1, m + 1), dtype=int)
    S[:, 0] = np.arange(n + 1) * G; S[0, :] = np.arange(m + 1) * G
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            c = [S[i-1, j-1] + sim(i-1, j-1) - 0.2, S[i-1, j] + G, S[i, j-1] + G]
            k = int(np.argmax(c)); S[i, j] = c[k]; B[i, j] = k
    i, j = n, m; mp = {}
    while i > 0 and j > 0:
        k = B[i, j]
        if k == 0: mp[i] = j; i -= 1; j -= 1
        elif k == 1: mp[i] = None; i -= 1
        else: j -= 1
    return mp
if __name__ == '__main__':
    ref = pitches(sys.argv[1]); our = pitches(sys.argv[2])
    pairs = [(a.split('=')[0], a.split('=')[1].split('+')) for a in sys.argv[3].split(',')]
    mp = align(ref, our, pairs)
    json.dump(mp, open(sys.argv[4], 'w'))
    off = [(i, (j - i) if j else None) for i, j in sorted(mp.items())]
    prev = 'x'
    for i, d in off:
        if d != prev: print('our', i, 'ref offset', d); prev = d
