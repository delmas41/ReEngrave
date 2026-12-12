"""2.451 census: every written note on every part -- the clef its pitch was read from vs the reference encoding's clef in force at that bar."""
import sys, json, collections
from clefseq import seq
from cmp import inforce  # noqa
R = '/Users/seanjohnson/Desktop/ReEngrave/library/'
CFG = {
 'litolff': dict(ref=R+'reference/beethoven/symphony-5/beethoven--symphony-5--mvt1--gradus.mxl', ext='lit_ext.json', align='lit_align.json',
   sym=R+'_shared-records/overnight-20261210-night/compare/rank/litolff.tag-all.symbols.json',
   parts={'P1':'P1+P2','P2':'P3+P4','P3':'P5+P6','P4':'P7+P8','P5':'P9+P10','P6':'P11+P12','P7':'P13','P8':'P14','P9':'P15','P10':'P16','P11':'P17','P12':'P18'}),
 'brahms': dict(ref=R+'reference/brahms/symphony-1/brahms--symphony-1--mvt1--gradus.mxl', ext='bra_ext.json', align='bra_align.json',
   sym=R+'_shared-records/overnight-20261210-night/compare/rank/brahms.tag-all.symbols.json',
   parts={'P1':'P1+P2','P2':'P3+P4','P3':'P5+P6','P4':'P7+P8','P5':'P9','P6':'P10+P11','P7':'P12+P13','P8':'P14+P15','P9':'P16','P10':'P17','P11':'P18','P12':'P19','P13':'P20','P14':'P21'}),
}
def truth_fn(plate):
    c = CFG[plate]; ref = seq(c['ref']); al = {int(k): v for k, v in json.load(open(c['align'])).items()}
    inf = {pid: inforce(v) for pid, v in ref.items()}
    def truth(part, meas):
        j = al.get(int(meas))
        if j is None: return 'nobar'
        ks = set()
        for rp in c['parts'][part].split('+'):
            s, e = inf[rp]
            ks.add((s[j-1], e[j-1]))
        if len(ks) > 1: return 'players_differ'
        s, e = ks.pop()
        return s if s == e else 'mid'
    return truth, ref, al
def main(plate):
    c = CFG[plate]; d = json.load(open(c['ext'])); truth, ref, al = truth_fn(plate)
    clefid = {x['id']: x['value'] for x in d['clef']}; claimid = {x['id']: x['detail'].get('kind') for x in d['claims']}
    sym = json.load(open(c['sym']))
    tally = collections.Counter(); wrong = collections.defaultdict(list)
    for h in sym['hosts']:
        if h['kind'] != 'note' or not h.get('pitch'): continue
        v = d['pitch'].get(h['rg'])
        used = None; how = None
        if v:
            for b in v[2] or []:
                if b in clefid: used = clefid[b]; how = 'header'; break
                if b in claimid: used = claimid[b]; how = 'change'; break
        t = truth(h['part'], h['measure'])
        if t in ('mid', 'players_differ', 'nobar') or used is None:
            tally[('skip', t if used else 'no_clef_basis')] += 1; continue
        ok = used == t
        tally[('right' if ok else 'wrong', 'blue' if h.get('blue') else 'plain', how)] += 1
        if not ok:
            st = '/'.join(h['rg'].split('/')[1:4])
            wrong[(st, used, t)].append((int(h['measure']), h['rg'], h['pitch'], h.get('blue')))
    print(plate)
    for k, n in sorted(tally.items(), key=lambda kv: -kv[1]): print('  ', k, n)
    print('  wrong-clef staff segments:')
    for (st, used, t), l in sorted(wrong.items(), key=lambda kv: kv[0]):
        ms = sorted(set(x[0] for x in l))
        print(f'    {st} read {used} truth {t}: {len(l)} notes ({sum(1 for x in l if not x[3])} plain) bars {ms[0]}-{ms[-1]} {ms if len(ms)<8 else ""}')
    json.dump({'%s|%s|%s' % k: v for k, v in wrong.items()}, open(plate + '_wrong.json', 'w'))
if __name__ == '__main__':
    main(sys.argv[1])
