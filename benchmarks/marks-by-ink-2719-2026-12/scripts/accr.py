import pickle,collections,sys
from marks import *; from see import crop,sheet
R=pickle.load(open('accm.pkl','rb')); J=truth('bra',1)[1]
def ok(q):
    """each stroke slants toward the other, straight and thin; they open about a space and meet within two and a half; nothing between them; not both going on past the open end"""
    m=q['m']
    if m and (m['few']<.28 or m['stag']>.45) and m['hid']>.2:   # a staff line hides the start of a stroke: what shows must be the plain accent, nothing else
        return .2<=m['su']<=.42 and .1<=-m['sd']<=.35 and .8<=m['open']<=1.05 and 1.6<=m['len']<=2.1 and max(m['ru'],m['rd'])<=.045 and max(m['tu'],m['td'])<=.3 and min(m['nu'],m['nd'])>=.65 and max(m['ends'])<=.2 and q['out']<=.15 and q['inn']<=.05
    return bool(m) and m['few']>=.28 and m['su']>=.10 and m['sd']<=-.05 and .36<=m['su']-m['sd']<=.75 and max(m['ru'],m['rd'])<=(.16 if q['s']>=.88 and q['out']<=.05 and min(m['ru'],m['rd'])<=.05 and max(m['ends'])<=.2 else .05) and max(m['tu'],m['td'])<=.34 and .75<=m['open']<=1.2 and 1.4<=m['len']<=2.4 and m['stag']<=.45 and min(m['nu'],m['nd'])>=.5 and q['inn']<=.15 and min(m['ends'])<.75
def assign(Z,ev,sp,ownacc):
    """one accent, one note: the sharing out of the whole page that costs least"""
    from scipy.optimize import linear_sum_assignment as lsa
    if not Z: return
    C=np.full((len(Z),len(ev)+len(Z)),50.0); K={}
    for i,q in enumerate(Z):
        C[i,len(ev)+i]=5.0
        for z in ownacc(q,ev,sp):
            # the slur that begins at the accent's point: arched up it stands over the note below, arched down under the note above
            if q.get('arch') and (q['arch']<0)==bool(z[5]): z=(max(0,z[0]-.4),)+tuple(z[1:])
            j=next(j for j,e in enumerate(ev) if e is z[4])
            if z[0]<C[i,j]: C[i,j]=z[0]; K[(i,j)]=z
    for i,j in zip(*lsa(C)): Z[i]['own_']=K.get((i,j))
if __name__=='__main__':
    c=collections.Counter(); T=[]; S={}
    from accent import ownacc
    from refuse import claims
    for pl,p,Q,at in R:
        d=prep(pl,p); sp=d['sp']; ev=ready(written(pl,p),d['nl'],sp); cl=claims(dict(pl=pl,p=p)); hb=[b for b,s in allheads(pl,p)]
        for q in Q:
            if ok(q): q['b']=q['m']['b']; q['cx']=(q['b'][0]+q['b'][2])/2; q['cy']=(q['b'][1]+q['b'][3])/2; q['why']='inside a clef or time signature' if any(n=='clef' and b[0]<q['cx']<b[2] and b[1]<q['cy']<b[3] for b,n in cl) else 'inside a word' if any(n=='word' and b[0]<q['cx']<b[2] and b[1]<q['cy']<b[3] for b,n in cl) else 'over a notehead' if any(max(0,min(b[2],q['b'][2])-max(b[0],q['b'][0]))*max(0,min(b[3],q['b'][3])-max(b[1],q['b'][1]))>.12*sp*sp for b in hb) else None
        # one accent, one reading: of the seats that pass on the same ink keep the straightest and fullest
        G=sorted([q for q in Q if ok(q)],key=lambda q:q['m']['ru']+q['m']['rd']-.1*min(q['m']['nu'],q['m']['nd'])+.1*max(q['m']['ends'])); keep=[]
        for q in G:
            if any(abs(q['cx']-z['cx'])<1.5*sp and abs(q['cy']-z['cy'])<.8*sp for z in keep): q['m']=None
            else: keep.append(q)
        A=[o['detail'] for o in gather(pl,p)['page_arc'] if o.get('detail') and o['detail'].get('width_spaces',0)>=2]
        for q in Q:
            if ok(q): z=[a['sagitta_spaces'] for a in A for e_ in a['ends'][:1] if abs(e_[0]-q['b'][2])<1.1*sp and abs(e_[1]-q['cy'])<1.1*sp and abs(a['sagitta_spaces'])>.25]; q['arch']=z[0] if z and all(v*z[0]>0 for v in z) else None
        assign([q for q in Q if ok(q) and not q['why']],ev,sp,ownacc)
        for q in Q:
            if not ok(q): continue
            q['b']=q['m']['b']; q['cx']=(q['b'][0]+q['b'][2])/2; q['cy']=(q['b'][1]+q['b'][3])/2; o=[q['own_']] if q.get('own_') else []; q['k']=None; q['v']='no note'
            if o: e=o[0][4]; q.update(k=e['k'],t=e['t'],zone=o[0][1],gap=o[0][2],dx=o[0][3],over=o[0][5],cost=o[0][0],alt=[(J.get(z[4]['k'],{}).get('name'),z[4]['t'],round(z[0],2),z[1]) for z in ownacc(q,ev,sp)[:3]]); r=at.get((e['k'],e['t'])); q['v']=r['verdict'] if r else 'head not written' if not e['written'] else 'extra' if J.get(e['k'],{}).get('marks') else 'not judged'
    for pl,p,Q,at in R:
        Z=[q for q in Q if ok(q) and not q['why']]
        for q in sorted(Z,key=lambda q:-q['s']):
            k=(q['k'],q['t']); v=q['v']
            if v in('right','unread') and k in S: v='second'
            S.setdefault(k,q); c[(pl,v)]+=1
            if v in('second','extra','no note'): print('  ',v,p,J.get(q['k'],{}).get('bar'),q.get('alt'),q['b'])
            if v not in('right','unread'): T.append((v,pl,p,q))
        for k,r in at.items():
            if k not in S:
                b=[q for q in Q if (q['k'],q['t'])==k]; print('MISS',p,J[k[0]]['bar'],J[k[0]]['name'],k[1],r['verdict'],[(round(q['s'],2),round(q['lift'],2),{a:(np.round(z,2).tolist()) for a,z in q['m'].items()} if q['m'] else None) for q in sorted(b,key=lambda q:-q['s'])[:2]])
    pickle.dump(R,open('accf.pkl','wb')); print(c); T.sort(key=lambda t:t[0])
    sheet([crop(pl,p,q['cx'],q['cy'],210,300,1.0,[(q['b'],(0,150,0))],'%s%d %s %s %s'%(pl[0],p,v[:5],J.get(q['k'],{}).get('bar'),(J.get(q['k'],{}).get('name') or '')[:5])) for v,pl,p,q in T],12,'acc3.png')
