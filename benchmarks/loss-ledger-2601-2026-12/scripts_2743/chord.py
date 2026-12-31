import json,collections,re
exec(open('/private/tmp/claude-501/s/856574397030/scratchpad/l2743/like.py').read().split('g=collections')[0])
from tools.omr.staged import bar_truth as B
B.EDITION_OF['litolff-fullsize']='imslp575951'; B.PLATE_OF_EDITION['imslp575951']='litolff-fullsize'
P='/private/tmp/claude-501/s/856574397030/scratchpad/l2737/rout/unset/'
items={}
for f,pl,pg in [('bra01','brahms',[1]),('bra1419','brahms',[14,19]),('lit139','litolff-fullsize',[1,3,9])]:
    for it in B.score_file(open(P+f+'.musicxml').read(),pl,pg)['items']:
        if it['kind']=='pitch': items.setdefault((pl,it['page'],it['system'],it['staff'],it['cell']),[]).append(it)
def beat(s): m=re.match(r'beat ([\d.]+)',s); return m and m.group(1)
c=collections.Counter()
allr=collections.Counter()
for k,v in items.items():
    bs=collections.Counter(beat(i['sub']) for i in v)
    for i in v: allr[(k[0][0],'chord' if bs[beat(i['sub'])]>1 else 'single')]+=1
for r in F:
    l=like(r)[:2]
    if l in('N1','N2','N3','N4','N5') and r['kind']=='note':
        v=items.get((r['plate'],r['page'],r['system'],r['staff'],r['cell']),[])
        nb=sum(beat(i['sub'])==beat(r['sub']) for i in v)
        c[('B' if r['plate']=='brahms' else 'L',l,'chord' if nb>1 else 'single')]+=1
for k,v in sorted(c.items()): print(k,v)
print('all his notes on these six pages',allr)
tot=collections.defaultdict(lambda:[0,0]); names=collections.defaultdict(list)
for r in F:
    l=like(r)[:2]
    if l in('N1','N2','N3','N4','N5') and r['kind']=='note':
        v=items.get((r['plate'],r['page'],r['system'],r['staff'],r['cell']),[])
        if sum(beat(i['sub'])==beat(r['sub']) for i in v)>1:
            p='B' if r['plate']=='brahms' else 'L'; tot[p][0]+=1; tot[p][1]+=r.get('hanging') or 0
            names[p].append('%s p%d sys%d staff%d %s %s [%s]'%(p,r['page'],r['system'],r['staff'],r['where'],r['sub'],l))
print(dict(tot))
for p in names: print('\n'.join(names[p]))
allhead=[r for r in F if like(r)[:2] in('N1','N2','N3','N4','N5')]
print('all head rows',collections.Counter('B' if r['plate']=='brahms' else 'L' for r in allhead), sum(r.get('hanging') or 0 for r in allhead))
