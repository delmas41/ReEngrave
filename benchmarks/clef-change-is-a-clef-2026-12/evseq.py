"""Clef EVENT sequences per part: ours (system headers + page-wide changes, repeats collapsed) vs the reference (repeats collapsed), diffed."""
import sys, json, collections, difflib
from clefseq import seq
from census import CFG
plate = sys.argv[1]; c = CFG[plate]; d = json.load(open(c['ext'])); sym = json.load(open(c['sym']))
ref = seq(c['ref'])
al = {int(k): v for k, v in json.load(open(c['align'])).items()}
st_of = collections.defaultdict(collections.Counter); bar_of = collections.defaultdict(dict)
for h in sym['hosts']:
    p = h['rg'].split('/'); key = (int(p[1]), int(p[2])); st_of[(h['part'], key)][int(p[3])] += 1
    bar_of[(int(p[1]), int(p[2]), int(p[3]))].setdefault(int(p[4]), int(h['measure']))
hdr = {tuple(int(x) for x in v['subject'].split('/')[1:]): v['value'] for v in d['clef']}
claims = collections.defaultdict(list)
for cl in d['claims']:
    if cl['detail'].get('change'):
        claims[tuple(int(x) for x in cl['subject'].split('/')[1:])].append((cl['value'][0], cl['detail'].get('kind'), cl['detail'].get('cell')))
systems = sorted({k for (_, k) in st_of})
for part in c['parts']:
    ours = []
    for ps in systems:
        cnt = st_of.get((part, ps))
        if not cnt: continue
        st = cnt.most_common(1)[0][0]; key = ps + (st,)
        b0 = min(bar_of[key].values()) if bar_of[key] else None
        ours.append((hdr.get(key), b0, '%d/%d/%d hdr' % key))
        for x, k, cell in sorted(claims.get(key, [])):
            ours.append((k, bar_of[key].get(cell, b0), '%d/%d/%d x%d' % (key + (x,))))
    oc = [e for i, e in enumerate(ours) if i == 0 or e[0] != ours[i-1][0]]
    inv = {v: k for k, v in al.items() if v}
    rs = []
    for rp in c['parts'][part].split('+')[:1]:
        for (i, num, stn, k, pos) in ref[rp]['clefs']:
            if stn == '1': rs.append((k, inv.get(i + 1, '?'), 'ref m%s pos%d' % (num, pos)))
    rc = [e for i, e in enumerate(rs) if i == 0 or e[0] != rs[i-1][0]]
    if len(rc) <= 1 and len(oc) <= 1: continue
    sm = difflib.SequenceMatcher(a=[e[0] for e in oc], b=[e[0] for e in rc], autojunk=False)
    print(f'== {part} ours {len(oc)} events, ref {len(rc)} events')
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': continue
        print('  ', tag, 'OURS', oc[i1:i2], '| REF', rc[j1:j2])

print('#### bar-window match (+-4 bars)')
for part in c['parts']:
    ours = []
    for ps in systems:
        cnt = st_of.get((part, ps))
        if not cnt: continue
        st = cnt.most_common(1)[0][0]; key = ps + (st,)
        b0 = min(bar_of[key].values()) if bar_of[key] else None
        ours.append((hdr.get(key), b0, '%d/%d/%d hdr' % key))
        for x, k, cell in sorted(claims.get(key, [])):
            ours.append((k, bar_of[key].get(cell, b0), '%d/%d/%d c%s x%d' % (key + (cell, x,))))
    oc = [e for i, e in enumerate(ours) if i == 0 or e[0] != ours[i-1][0]]
    inv = {v: k for k, v in al.items() if v}
    rp = c['parts'][part].split('+')[0]
    rs = [(k, inv.get(i + 1), 'm%s/%d' % (num, pos)) for (i, num, stn, k, pos) in ref[rp]['clefs'] if stn == '1']
    rc = [e for i, e in enumerate(rs) if i == 0 or e[0] != rs[i-1][0]]
    used = set(); miss = []; 
    for k, b, lab in rc[1:]:
        m = [j for j, e in enumerate(oc) if j not in used and e[0] == k and e[1] is not None and b is not None and abs(e[1] - b) <= 4]
        if m: used.add(m[0])
        else: miss.append((k, b, lab))
    extra = [e for j, e in enumerate(oc[1:], 1) if j not in used]
    if miss or extra:
        print(f'== {part}: ref changes {len(rc)-1}, ours {len(oc)-1}; ref not matched {len(miss)}, ours not matched {len(extra)}')
        print('   REF unmatched:', miss); print('   OURS unmatched:', extra)
