"""Per-note rows: each bar_truth pitch item on Litolff p2/p3 joined to the written note's rg, colour, and its bar's red mark."""
import json, sys
import xml.etree.ElementTree as ET
from tools.omr.staged import bar_truth as bt
X = sys.argv[1]; OUT = sys.argv[2]
xml = open(X).read()
w = bt.read_written(xml)
root = ET.fromstring(xml)
parts = {p.get('id'): p for p in root.iter('part')}
res = bt.score_file(xml, 'litolff')
def bar_notes(m):
    vo = {}
    for el in m:
        if el.tag != 'note' or el.get('print-object') == 'no':
            continue
        v = el.findtext('voice') or '1'
        if el.find('rest') is not None:
            whole = el.find('rest').get('measure') == 'yes'
            vo.setdefault(v, []).append(dict(dur=None if whole else bt._type_q(el.findtext('type') or '', len(el.findall('dot'))), pitches=[]))
            continue
        p = el.find('pitch')
        if p is None: continue
        nm = bt.pname(p.findtext('step'), int(p.findtext('octave')), int(float(p.findtext('alter') or 0)))
        rec = dict(name=nm, rg=el.get('rg'), flag=bt.flag_of(el))
        if el.find('chord') is not None and vo.get(v):
            vo[v][-1]['pitches'].append(rec); continue
        vo.setdefault(v, []).append(dict(dur=bt._type_q(el.findtext('type') or '', len(el.findall('dot'))), pitches=[rec]))
    out = []
    for v in sorted(vo):
        t = 0.0
        for e in vo[v]:
            for r in e['pitches']:
                out.append((round(t, 4), r))
            t += e['dur'] or 0.0
    return out
rows = []
for it in res['items']:
    if it['kind'] != 'pitch': continue
    k = (it['page'], it['system'], it['staff'], it['cell'])
    b = w.bars.get(k)
    red = False; rg = None; flag = it['flag']
    if b:
        m = [m for m in parts[b['part']].iter('measure') if m.get('number') == str(b['number'])][0]
        red = any((x.get('color') or '').upper() == '#D00000' for x in m.iter('words'))
        t = float(it['sub'].split()[1])
        c = [r for (tt, r) in bar_notes(m) if tt == round(t, 4) and r['name'] == it['got']]
        if c: rg = c[0]['rg']; flag = c[0]['flag']
    rows.append(dict(it, red_bar=red, rg=rg, nflag=flag, part=b and b['part'], number=b and b['number']))
json.dump(rows, open(OUT, 'w'))
from collections import Counter
print(Counter((r['page'], r['verdict'], r['nflag'], r['red_bar'], r['rg'] is not None) for r in rows))
