from dry import *
allit,_h=pickle.load(open('items.pkl','rb'))
AT=collections.defaultdict(dict)
for i in allit:
    if i['kind']=='mark:accent' and i['verdict']!='wrong': AT[(i['pl'],i['p'],i['system'],i['staff'],i['cell'])][round(float(i['t']),3)]=i['verdict']
def wedge(m,sp,th):
    """two strokes apart on the left that run together to one point on the right"""
    h,w=m.shape; n=6; c=np.array_split(np.arange(w),n); sp_=[];two=[]
    for k in c:
        s=m[:,k]; r=np.nonzero(s.any(1))[0]
        if not len(r): return None
        sp_.append((r[-1]-r[0]+1)/sp)
        t=0
        for x in k:
            v=np.nonzero(np.diff(np.concatenate([[0],m[:,x],[0]]).astype(int))==1)[0]; t+=len(v)>=2
        two.append(t/len(k))
    return sp_,two
def find(pl,p):
    bw,nl,sp=lifted(pl,p); th=pieces(pl,p)['th']; n,lab,sta,cen=cv2.connectedComponentsWithStats(nl,connectivity=8); out=[]
    # also with the line crumbs healed: a stroke of the accent crossing a line is rejoined
    heal=cv2.morphologyEx(nl,cv2.MORPH_CLOSE,np.ones((int(th*sp)+4,3),np.uint8))
    for img,tag in((nl,'cut'),(heal,'healed')):
        n,lab,sta,cen=cv2.connectedComponentsWithStats(img,connectivity=8)
        for i in range(1,n):
            x,y,w,h,a=sta[i]
            if not(1.0<=w/sp<=2.7 and .45<=h/sp<=1.45): continue
            m=(lab[y:y+h,x:x+w]==i).astype(np.uint8); r=wedge(m,sp,th)
            if not r: continue
            s,t=r
            L=max(s[0],s[1])
            ok=L>=.42 and s[-1]<=.62*L and s[-2]<=.9*L and s[2]>=s[4]-.08 and np.mean(t[:3])>=.6 and a/(w*h)<=.62
            if ok: out.append(dict(b=(x,y,x+w,y+h),w=w/sp,h=h/sp,fill=a/w/h,cx=x+w/2,cy=y+h/2,tag=tag,s=s,t=t))
    u=[]
    for q in out:
        if not any(abs(q['cx']-v['cx'])<.4*sp and abs(q['cy']-v['cy'])<.4*sp for v in u): u.append(q)
    return u,bw,nl,sp
def owner(q,ev,sp,dxm=1.0,reach=6.5):
    best=None
    for e in ev:
        dx=(q['cx']-e['X'])/sp
        if abs(dx)>dxm: continue
        gap=(e['T']-q['cy'])/sp if q['cy']<e['T'] else (q['cy']-e['B'])/sp if q['cy']>e['B'] else 0
        up=q['cy']<e['T']; tip=e['U'] if up else e['D']
        g=gap if tip is None else min(gap,max(0,((tip-q['cy']) if up else (q['cy']-tip))/sp)+.3)
        if g<=reach and (best is None or g<best[0]): best=(g,e,dx,up,gap)
    return best
if __name__=='__main__':
    tot=collections.Counter(); keep=[]
    for pl,p in PG:
        u,bw,nl,sp=find(pl,p); ev,oth=events(pl,p)
        for e in ev: e['U']=stem_tip(nl,e,sp,True);e['D']=stem_tip(nl,e,sp,False)
        seen=set();c=collections.Counter()
        for q in u:
            o=owner(q,ev,sp)
            if not o: c['no note']+=1; keep.append((pl,p,q,None,None,'nonote',0));continue
            k,t=o[1]['k'],o[1]['t']; v=AT.get(k,{}).get(t)
            if v is None: v='extra' if JD.get(k,{}).get('marks') else 'nj'
            elif (k,t) in seen: v='second'
            seen.add((k,t)); c[v]+=1; keep.append((pl,p,q,k,t,v,o[0]))
        al=collections.Counter(v for k,d in AT.items() if k[:2]==(pl,p) for v in d.values())
        print(pl,p,'accents found by shape',dict(c),'his',dict(al),flush=True)
        for a,b in c.items(): tot[(pl,a)]+=b
        for k,d in AT.items():
            if k[:2]==(pl,p):
                for t,v in d.items():
                    if (k,t) not in seen: print('    missed',v,JD[k]['bar'],JD[k]['name'],k[2:],t)
    print(tot); pickle.dump(keep,open('acc.pkl','wb'))
