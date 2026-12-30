import json,collections,pathlib,re
W='/private/tmp/claude-501/s/856574397030/scratchpad/probeEF'
items={tuple(k):v for k,v in json.load(open(W+'/items.json'))}
L=json.load(open(W+'/led/ledger.json'))['lost']
chord={}
for k,v in items.items():
    g=collections.defaultdict(list)
    for i in v:
        if i['kind']=='pitch' and i['truth'] not in(None,'','rest'): g[i['t']].append(i)
    for t,l in g.items(): chord[(k,t)]=l
STEMS={'C':0,'D':1,'E':2,'F':3,'G':4,'A':5,'B':6}
def dia(p):
    m=re.match(r'([A-G])[#bx]*(-?\d)',p); return int(m.group(2))*7+STEMS[m.group(1)]
def place(r): return (r['plate'],r['page'],r['system'],r['staff'],r['cell'])
F=[r for r in L if r['first_loss'] and r['kind']=='note' and r['who']=='his' and len(chord.get((place(r),r['t']),[]))>1]
cases=[]
for r in F:
    cat='sign' if r['loss']=='note: accidental only' else 'value' if r['loss']=='rest or value' else 'head'
    mates=chord[(place(r),r['t'])]
    cases.append(dict(cat=cat,row=r,mates=[(m['truth'],m['verdict'],m['got']) for m in mates],hang=len([x for x in L if x.get('root')==r['key'] and not x['first_loss']])))
json.dump(cases,open(W+'/cases.json','w'),default=str)
c=collections.Counter((x['cat'],'B' if x['row']['plate']=='brahms' else 'L') for x in cases); print(c)
for x in cases:
    r=x['row']
    if x['cat']=='head': print(r['plate'][0],r['page'],r['system'],r['staff'],r['cell'],r['where'],r['sub'],'| mates',x['mates'])
