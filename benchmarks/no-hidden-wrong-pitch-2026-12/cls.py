import json,re
rows=json.load(open('rows.json'))
STEPS='CDEFGAB'
def parse(n):
    m=re.match(r'([A-G])(#|b|##|bb)?(\d)',n); s,a,o=m.groups(); return STEPS.index(s)+7*int(o), {'#':1,'b':-1,'##':2,'bb':-2}.get(a,0)
def cls(r):
    if r['got']=='a rest' or r['rg'] is None: return 'scorer:rest'
    same=[x for x in rows if (x['page'],x['system'],x['staff'],x['cell'])==(r['page'],r['system'],r['staff'],r['cell']) and x['sub'].split()[1]==r['sub'].split()[1] and x is not r]
    if any(x['truth']==r['got'] for x in same): return 'scorer:chord-member'
    d1,a1=parse(r['truth']); d2,a2=parse(r['got'])
    if d1==d2: return 'accidental'
    return 'step%+d'%(d2-d1)
for r in rows: r['cls']=cls(r) if r['verdict']=='wrong' else ''
json.dump(rows,open('rows.json','w'))
from collections import Counter
H=[r for r in rows if r['verdict']=='wrong' and r['nflag']=='plain' and not r['red_bar']]
print(Counter(r['cls'] for r in H))
for r in H: print(r['cls'],r['where'],r['sub'],r['got'])
