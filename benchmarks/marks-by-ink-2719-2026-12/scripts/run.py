from marks import *
import sys
from multiprocessing import Pool
from refuse import refuse
def one(a):
    pl,p=a; d=prep(pl,p); sp=d['sp']; P,lab,sta=small(d); D=dotsize(P); ev=ready(written(pl,p),d['nl'],sp); tr,J=truth(pl,p); st=tr.get('st',{})
    for q in P: q['kind']=kind(q,D)
    Q=[q for q in P if q['kind']]
    rows_of(Q,sp)
    ctx=dict(pl=pl,p=p,d=d,lab=lab,sta=sta,D=D,ev=ev,P=P); out={}; ref=[]
    def put(q):
        c=[(0,places(q,q['host'],sp) or ('head',0,True,0),q['host'])] if q.get('host') else owner(q,ev,sp)
        if not c: return
        g,z,e=c[0]; q.update(zone=z[0],gap=z[1],over=z[2],dx=z[3],k=e['k'],t=e['t'],pl=pl,p=p,eid=id(e))
        k=(e['k'],e['t']); 
        if q.get('part') and (k in out or e['k'] is None): return
        q['why']=refuse(q,ctx); q.pop('host',None)
        r=st.get(k); q['v']=r['verdict'] if r else ('head not written' if not e['written'] else 'extra' if J.get(e['k'],{}).get('marks') else 'not judged')
        if q['why']: ref.append(q); return
        out.setdefault(k,[]).append(q); out[k].sort(key=lambda q:-q['gap'])
    for q in Q: put(q)
    from touch import touching
    for q in touching(d,P,lab,sta,D,ev,(pl,p)): put(q)
    E={(e['k'],e['t']):e for e in ev if e['written']}
    lost=[dict(pl=pl,p=p,k=k[0],t=k[1],r=r,e=E.get(k),ref=[q['why'] for q in ref if (q['k'],q['t'])==k]) for k,r in st.items() if k not in out]
    acc=[(k,qs[-1]) for k,qs in out.items()]
    return pl,p,D,acc,lost,ref,st
SHAPE=[('bra',1),('bra',4),('bra',25),('lit',1),('lit',3),('lit',5)]
SH=None if 'all' in sys.argv else SHAPE
def main(pages=TRUTH,verbose=True):
    with Pool(4) as pool: R=pool.map(one,pages,chunksize=1)
    pickle.dump(R,open('run.pkl','wb')); tot=collections.Counter()
    for pl,p,D,acc,lost,ref,st in R:
        n=collections.Counter(q['v'] for k,q in acc); al=collections.Counter(r['verdict'] for r in st.values())
        print(pl,p,'D %.2f'%D,'right %d/%d lost-now-read %d/%d'%(n['right'],al['right'],n['unread'],al['unread']),{k:v for k,v in n.items() if k not in('right','unread')},'refused',dict(collections.Counter((q['why'],q['v']) for q in ref)))
        for k,v in n.items(): tot[(pl,k)]+=v
        for k,v in al.items(): tot[(pl,'all '+k)]+=v
        if verbose and (SH is None or (pl,p) in SH):
            for l in lost:
                if l['e']: print('     lost',l['r']['verdict'],l['r']['bar'],l['r']['name'],l['t'],'W' if l['r']['wedge'] else 'D',l['ref'])
            for k,q in acc:
                if q['v']=='extra': print('     extra',J_(q['k']),q['t'],q['kind'],q['zone'],'gap %.2f dx %.2f w %.2f h %.2f on %.2f'%(q['gap'],q['dx'],q['w'],q['h'],q['online']))
    print(dict(tot))
def J_(k): j=truth('bra',1)[1].get(k,{}); return j.get('bar'),j.get('name')
if __name__=='__main__': main()
