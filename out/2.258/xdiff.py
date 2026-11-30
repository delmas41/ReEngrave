"""per-head tie/slur differences between two MusicXML files: xdiff.py OFF.xml ON.xml -> prints and writes JSON list"""
import sys, json
import xml.etree.ElementTree as ET


def by_head(path):
    out = {}
    for n in ET.parse(path).iter('note'):
        rg = n.get('rg')
        if not rg:
            continue
        ties = sorted(t.get('type') for t in n.findall('tie'))
        sl = []
        nt = n.find('notations')
        for s in ([] if nt is None else nt.findall('slur')):
            sl.append(s.get('type'))
        p = n.find('pitch')
        pitch = None if p is None else '%s%s%s' % (p.findtext('step'), p.findtext('alter') or '', p.findtext('octave'))
        e = out.setdefault(rg, dict(tie=[], slur=[], pitch=[]))
        e['tie'] += ties
        e['slur'] += sorted(sl)
        e['pitch'].append(pitch)
    return out


a, b = by_head(sys.argv[1]), by_head(sys.argv[2])
rows = []
for rg in sorted(set(a) | set(b)):
    x, y = a.get(rg, dict(tie=[], slur=[], pitch=[])), b.get(rg, dict(tie=[], slur=[], pitch=[]))
    if sorted(x['tie']) != sorted(y['tie']) or sorted(x['slur']) != sorted(y['slur']):
        rows.append(dict(rg=rg, off=x, on=y))
for r in rows:
    print(r['rg'], 'OFF tie', r['off']['tie'], 'slur', r['off']['slur'], '| ON tie', r['on']['tie'], 'slur', r['on']['slur'])
print(len(rows), 'heads differ')
if len(sys.argv) > 3:
    json.dump(rows, open(sys.argv[3], 'w'), indent=1)
