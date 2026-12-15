import pickle,collections,json
rows=pickle.load(open('fl_cls.pkl','rb'))
for r in rows:
    c=r['cat']; k=r['kind']
    if k not in ('head','rest','accidental','flag/beam (value)','dot','extra (written, none printed)') and str(r['truth']) in ('none',''):
        r['kind']=k; r['cat']='iii'; r['why']='mark written where none printed'
    # lane's look on the sheets: i? with a box of the kind beside it -> read, lost later
    if c=='i?' and r['plate']=='brahms' and k in ('head','rest'): r['cat']='iv'; r['why']='box of the kind there (lane look)'
    if c=='i?' and r['plate']=='litolff' and k=='head': r['cat']='iv?'; r['why']='stacked boxes there; place not settled (lane look)'
    if c=='i?' and k=='hairpin' and r['plate']=='brahms' and r['where'] in ('Violin bar 16',): r['cat']='iv'
    elif c=='i?' and k=='hairpin': r['cat']='i'      # Flute 8, Violin 8, Viola 8, Lit Horns 62: unboxed wedges on the print
    if c=='i?' and k=='rest': r['cat']='iv'
    if c=='i?' and k=='head (grace)': r['cat']='ii'; r['why']='grace: page head claim / small box, no grace reader'
    if k=='head (grace)' and c=='iv': r['cat']='ii'
for r in rows:
    if r['plate']=='litolff' and (r['where'],r['sub']) in (('Cello & Bass bar 82','beat 1 rest'),('Clarinets bar 55','beat 0 Ab4')): r['cat']='ii'; r['why']='unboxed-rest reader: shape_cannot_tell'
T=collections.defaultdict(lambda: collections.Counter())
for r in rows:
    T[r['kind']][(r['plate'][0].upper()+('H' if r['seen']=='hidden' else 'M'), r['cat'].rstrip('?'))]+=1
cats=['i','ii','iii','iv']
print('| kind | ' + ' | '.join('(%s) L h/m ; B h/m'%c for c in cats)+' | total |')
tot=collections.Counter()
for k in sorted(T,key=lambda k:-sum(T[k].values())):
    v=T[k]; cells=[]
    for c in cats:
        cells.append('%d/%d ; %d/%d'%(v[('LH',c)],v[('LM',c)],v[('BH',c)],v[('BM',c)])); 
        for p in ('LH','LM','BH','BM'): tot[(p,c)]+=v[(p,c)]
    print('| %s | %s | %d |'%(k,' | '.join(cells),sum(v.values())))
print('| ALL | '+' | '.join('%d/%d ; %d/%d'%(tot[('LH',c)],tot[('LM',c)],tot[('BH',c)],tot[('BM',c)]) for c in cats)+' | %d |'%sum(tot.values()))
# outside crop
oc=[r for r in rows if r['cat'] in ('i','ii') ]
print('i+ii',len(oc),'outside every crop of own staff:',sum(1 for r in oc if r.get('outside')), [ (r['plate'],r['where'],r['kind']) for r in oc if r.get('outside')])
pickle.dump(rows,open('fl_final.pkl','wb'))
for r in rows:
    if r['cat'] in ('i','ii'): print(r['cat'],r['plate'][:3],r['where'],r['kind'],r['sub'],'|',r['why'][:60],'| out' if r.get('outside') else '', r['seen'])
