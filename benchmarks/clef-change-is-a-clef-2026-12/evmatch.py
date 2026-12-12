"""Every reference clef CHANGE (each player part) vs our page-wide change claims on that part's staff, +-2 bars, same kind."""
import sys, json, collections
from clefseq import seq
from census import CFG
plate = sys.argv[1]; c = CFG[plate]; d = json.load(open(c['ext'])); sym = json.load(open(c['sym']))
ref = seq(c['ref']); al = {int(k): v for k, v in json.load(open(c['align'])).items()}
inv = {v: k for k, v in al.items() if v}
loc = collections.defaultdict(collections.Counter)   # (part, our measure) -> (page,sys,staff,cell)
for h in sym['hosts']:
    p = [int(x) for x in h['rg'].split('/')[1:5]]
    loc[(h['part'], int(h['measure']))][tuple(p)] += 1
claims = collections.defaultdict(list)
for cl in d['claims']:
    if cl['detail'].get('change'):
        claims[tuple(int(x) for x in cl['subject'].split('/')[1:])].append(cl)
hdr = {tuple(int(x) for x in v['subject'].split('/')[1:]): v['value'] for v in d['clef']}
def where(part, m):
    for mm in (m, m - 1, m + 1, m - 2, m + 2):
        cnt = loc.get((part, mm))
        if cnt:
            (pg, s, st, cell), _ = cnt.most_common(1)[0]
            return (pg, s, st), mm
    return None, None
used = set(); rows = []
for part, rps in c['parts'].items():
    for rp in rps.split('+'):
        prev = None
        for (i, num, stn, k, pos) in ref[rp]['clefs']:
            if stn != '1': continue
            if i == 0 or k == prev: prev = k; continue
            prev = k
            m = inv.get(i + 1)
            if m is None: continue
            key, mm = where(part, m)
            if key is None: rows.append((part, rp, num, k, None, 'no_staff')); continue
            # same kind claimed on that staff within +-2 bars of ours, or a system header of that kind starting within 1 bar
            got = None
            for (pg, s, st) in {w for w in [key] + [where(part, m + dd)[0] for dd in (-2, -1, 1, 2)] if w}:
                for cl in claims.get((pg, s, st), []):
                    cm = None
                    for (pt, mb), cnt in loc.items():
                        if pt == part and (pg, s, st, cl['detail'].get('cell')) in cnt: cm = mb; break
                    if cl['detail'].get('kind') == k and cm is not None and abs(cm - m) <= 2:
                        got = ('claim', cl['id'], '%d/%d/%d c%s x%d' % (pg, s, st, cl['detail'].get('cell'), cl['value'][0])); break
                if got: break
                # header of a system that starts within 1 bar
                firsts = [mb for (pt, mb), cnt in loc.items() if pt == part and any(x[:3] == (pg, s, st) for x in cnt)]
                if firsts and abs(min(firsts) - m) <= 1 and hdr.get((pg, s, st)) == k:
                    got = ('header', None, '%d/%d/%d hdr' % (pg, s, st)); break
            if got: used.add(got[1])
            rows.append((part, rp, num, k, '%d/%d/%d' % key, got))
miss = [r for r in rows if not r[5]]
print(plate, 'ref changes', len(rows), 'matched', len(rows) - len(miss))
for r in miss: print('  MISS?', r)
allc = [(k, cl) for k, l in claims.items() for cl in l]
extra = [(k, cl['detail'].get('kind'), cl['detail'].get('cell'), cl['value'][0]) for k, cl in allc if cl['id'] not in used]
print('  our change claims', len(allc), 'not matched to a ref change', len(extra))
for e in sorted(extra): print('  EXTRA?', e)
json.dump({'miss': miss, 'extra': extra}, open(plate + '_ev.json', 'w'), default=str)
