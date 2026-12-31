import json,collections,re
W='/private/tmp/claude-501/s/856574397030/scratchpad/probeEF'
items={tuple(k):v for k,v in json.load(open(W+'/items.json'))}
L=json.load(open(W+'/led/ledger.json'))['lost']
def place(r): return (r['plate'],r['page'],r['system'],r['staff'],r['cell'])
chord={}  # (place,t)->pitch items
for k,v in items.items():
    g=collections.defaultdict(list)
    for i in v:
        if i['kind']=='pitch' and i['truth']!='rest' and i['truth'] not in(None,''): g[i['t']].append(i)
    for t,l in g.items(): chord[(k,t)]=l
c=collections.Counter()
for (k,t),l in chord.items():
    pl='L' if k[0]!='brahms' else 'B'
    n='multi' if len(l)>1 else 'single'
    for i in l: c[(pl,n,'right' if i['verdict']=='right' else i['verdict'])]+=1
for x,v in sorted(c.items()): print(x,v)
# first losses on a note sharing a beat
F=[r for r in L if r['first_loss'] and r['kind']=='note' and r['who']=='his']
rows=[]
for r in F:
    l=chord.get((place(r),r['t']),[])
    rows.append((r,len(l)))
c=collections.Counter(('L' if r['plate']!='brahms' else 'B','multi' if n>1 else 'single') for r,n in rows)
print('first losses of his notes',c)
h=collections.Counter(('L' if r['plate']!='brahms' else 'B','multi' if n>1 else 'single') for r,n in rows)
hang=collections.Counter()
for r,n in rows: hang[('L' if r['plate']!='brahms' else 'B','multi' if n>1 else 'single')]+=1+len([x for x in L if x.get('root')==r['key'] and not x['first_loss']])
print('with hanging',hang)
for r,n in sorted(rows,key=lambda x:(x[0]['plate'],x[0]['page'],x[0]['system'],x[0]['staff'])):
    if n>1:
        print(r['plate'][0],r['page'],r['system'],r['staff'],r['cell'],r['where'],r['sub'],'|his',r['his'],'ours',r['ours'],'|',r['loss'],'|',r['stage'].replace('ADJUDICATE: ','A:').replace('GATHER: ','G:'),'|',r['reader'],r['reason'],'|',str(r['how'])[:80],'|hid',r['flag'],'h',len([x for x in L if x.get('root')==r['key'] and not x['first_loss']]))
json.dump([[r,n] for r,n in rows],open(W+'/chordfirst.json','w'),default=str)
