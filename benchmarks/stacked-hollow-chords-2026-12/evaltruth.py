"""finder vs Sean's answered bars (Litolff p2, p3): recall = truth narrow hollow chords with a finder site in their bar; precision = finder sites in answered bars that sit in a bar with such a chord"""
import truth as TR, union as U, finder as F, finder3 as F3, collections, sys
def cell_of(truth_bars, s):
    for b in truth_bars:
        if b['system'] == s['system'] and b['staff'] == s['staff'] and b['box'][0] - 3 <= s['cx'] <= b['box'][2] + 3:
            return b
def evaluate(sitefn, pages=(2, 3), verbose=False):
    TP = FP = 0; FN = 0; nt = 0; out = []
    for p in pages:
        tb = TR.load(p); sites = sitefn(p)
        hit = collections.defaultdict(int)
        for s in sites:
            b = cell_of(tb, s)
            if b is None: continue
            ok = any(c['narrow'] for c in b['chords'])
            hit[(b['system'], b['staff'], b['cell'])] += 1 if ok else 0
            if ok: TP += 1
            else: FP += 1; out.append(('FP', p, b['name'], b['bar'], s['kind'], b['raw'][:40]))
        for b in tb:
            n = sum(1 for c in b['chords'] if c['narrow'])
            if n:
                nt += n
                if hit[(b['system'], b['staff'], b['cell'])] == 0:
                    FN += n; out.append(('FN', p, b['name'], b['bar'], '', b['raw'][:40]))
    return dict(TP=TP, FP=FP, FN=FN, truth=nt), out
if __name__ == '__main__':
    for name, fn in (('v1', lambda p: U.v1_sites('lit', p)), ('v3', lambda p: U.v3_sites('lit', p)), ('union', lambda p: U.merged('lit', p))):
        r, out = evaluate(fn); print(name, r)
