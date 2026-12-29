"""point 2, dry: a mark whose own note was refused as a notehead.  A = today (refused heads taken away first); B = every head seen is measured, then the refusals are looked at"""
import sys,glob; L='/private/tmp/claude-501/s/939606582134/scratchpad/l2719/'; sys.path.insert(0,L); from both2 import *
REF=pickle.load(open(L+'refused.pkl','rb')); PG=sorted((f.split('.')[-3],int(f.split('.')[-2][1:])) for f in glob.glob(L+'both.*.pkl'))
tot=collections.Counter()
for a in PG:
    d=load(*a); ev=d['ev']; rf=lambda m:REF.get((a[0],m)); kept={}; back=[]
    for i,e in enumerate(ev):
        h=[dict(h,members=[m for m in h['members'] if rf(m) is None]) for h in e['heads']]; h=[x for x in h if x['members']]
        if h: k=NB.column(h,e); k['key']=e['key']; k['on']=e.get('on'); kept[i]=k
    nums=sorted(kept); A=NB.bind(d['marks'],[kept[i] for i in nums],d['sp']); B=NB.bind(d['marks'],ev,d['sp']); own=owners(d)
    st=lambda x:'none' if x['note'] is None else 'second' if x.get('second') else 'bound'
    for q,x,y in zip(d['marks'],A,B):
        i=None if x['note'] is None else nums[x['note']]; j=y['note']; tot['marks']+=1
        if i==j and st(x)==st(y): continue
        k=q['kind']; h=lambda n: None if n is None else (ev[n]['key'],'HIS' if his(d,ev[n],k) else 'his?' if his(d,ev[n],k) is None else 'not his') if k!='trill' else (ev[n]['key'],'')
        lost=[] if j is None else [(m,rf(m)) for z in ev[j]['heads'] for m in z['members'] if rf(m) is not None]
        new='same note' if i==j else 'unread' if j is not None and j not in kept else 'given to the chord it stands over' if j is not None else 'none'
        tot[new]+=1; o=own.get(id(q))
        print(a,k,[int(v) for v in q['b']],'| today',st(x),h(i),x.get('gap'),'| new',new,st(y),h(j),y.get('gap'),'| refused',lost[:3],'| truth note',o['key'] if o else None)
print(dict(tot),len(PG),'pages')
