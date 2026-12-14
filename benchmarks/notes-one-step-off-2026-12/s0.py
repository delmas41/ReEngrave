"""Union of hidden one-step-off notes: bar_truth pitch items on Sean's pages, written plain in an unmarked bar, a different letter."""
import json, sys, re
import xml.etree.ElementTree as ET
from tools.omr.staged import bar_truth as bt
RANK='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261213-night/compare/rank/'
STEPS='CDEFGAB'
def parse(n):
    m=re.match(r'([A-G])(#|b|##|bb)?(-?\d)',n); s,a,o=m.groups(); return STEPS.index(s)+7*int(o)
def bar_notes(m):
    vo={}
    for el in m:
        if el.tag!='note' or el.get('print-object')=='no': continue
        v=el.findtext('voice') or '1'
        if el.find('rest') is not None:
            whole=el.find('rest').get('measure')=='yes'
            vo.setdefault(v,[]).append(dict(dur=None if whole else bt._type_q(el.findtext('type') or '',len(el.findall('dot'))),pitches=[])); continue
        p=el.find('pitch')
        if p is None: continue
        nm=bt.pname(p.findtext('step'),int(p.findtext('octave')),int(float(p.findtext('alter') or 0)))
        rec=dict(name=nm,rg=el.get('rg'),flag=bt.flag_of(el))
        if el.find('chord') is not None and vo.get(v): vo[v][-1]['pitches'].append(rec); continue
        vo.setdefault(v,[]).append(dict(dur=bt._type_q(el.findtext('type') or '',len(el.findall('dot'))),pitches=[rec]))
    out=[]
    for v in sorted(vo):
        t=0.0
        for e in vo[v]:
            for r in e['pitches']: out.append((round(t,4),r))
            t+=e['dur'] or 0.0
    return out
rows=[]
for plate in ('litolff','brahms'):
    xml=open(RANK+plate+'.tag-all.musicxml').read()
    w=bt.read_written(xml); root=ET.fromstring(xml)
    parts={p.get('id'):p for p in root.iter('part')}
    res=bt.score_file(xml,plate)
    items=[it for it in res['items'] if it['kind']=='pitch']
    for it in items:
        k=(it['page'],it['system'],it['staff'],it['cell']); b=w.bars.get(k); rg=None
        if b and it['got'] not in ('a rest','-',''):
            m=[m for m in parts[b['part']].iter('measure') if m.get('number')==str(b['number'])][0]
            t=float(it['sub'].split()[1])
            c=[r for (tt,r) in bar_notes(m) if tt==round(t,4) and r['name']==it['got']]
            if c: rg=c[0]['rg']
        it=dict(it,plate=plate,rg=rg)
        if it['verdict']=='wrong':
            same=[x for x in items if (x['page'],x['system'],x['staff'],x['cell'])==k and x['sub'].split()[1]==it['sub'].split()[1] and x is not it]
            try:
                d=parse(it['got'])-parse(it['truth'])
            except Exception: d=None
            it['cls']='scorer:chord-member' if any(x['truth']==it['got'] for x in same) else ('rest' if d is None else ('accidental' if d==0 else 'step%+d'%d))
        rows.append(it)
json.dump(rows,open(sys.argv[1],'w'))
from collections import Counter
print(Counter((r['plate'],r['page'],r['verdict'],r.get('seen'),r.get('cls')) for r in rows if r['verdict']=='wrong'))
