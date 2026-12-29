from blind import *
from contra import G1,G2,N
root='/private/tmp/claude-501/s/939606582134/scratchpad/bt4/'
random.seed(5); Kd=pickle.load(open('dry.pkl','rb')); PGC={}
def clean(k,t):
    q=Kd[k[:2]].get((k,t)); 
    if q is None: return None
    im=page(*k[:2]); x0,y0,x1,y1=q['b']; r=im[y0-4:y1+4,x0-4:x1+4].copy(); r[4:-4,4:-4]=255
    return q['b'] if (r<150).sum()==0 else None
E=[]
random.shuffle(N)
for pl,want in(('bra',5),('lit',4)):
    seen=collections.Counter()
    for k in N:
        if k[0]!=pl or sum(1 for e in E if e[0][0]==pl)>=want or seen[k[1]]>=2: continue
        d=[t for t in TR.get(k,{}) if TR[k][t]['verdict']!='wrong']; c=[(t,clean(k,t)) for t in d]; c=[x for x in c if x[1]]
        if not c: continue
        E.append((k,)+random.choice(c)); seen[k[1]]+=1
used2={e[0] for e in E}; I=[k for k in N if k not in used2]
ib=[k for k in I if k[0]=='bra'][:4]; il=[k for k in I if k[0]=='lit'][:3]
g2b=[k for k in G2 if k[0]=='bra' and k[1] not in(14,)]; g2l=[k for k in G2 if k[0]=='lit']; random.shuffle(g2b); random.shuffle(g2l)
P=[('G1',k) for k in G1]+[('G2',k) for k in g2b[:7]+g2l[:7]]+[('E',e[0]) for e in E]+[('N',k) for k in ib+il]; ER={e[0]:e for e in E}
print(len(P),collections.Counter(x for x,_ in P)); print('erased',[(k,t) for k,t,b in E])

key={}
def crop(im,x0,y0,x1,y1): 
    H_,W_=im.shape; return im[max(0,int(y0)):min(H_,int(y1)),max(0,int(x0)):min(W_,int(x1))]
fmt=lambda j:'not available' if not j or not isinstance(j['ev'],str) else 'notes: %s   marks: %s'%(j['ev'],j['m'] if j['marks'] else '(marks not known)')
for c in 'acd':
    os.makedirs(root+c,exist_ok=True); o=list(range(len(P))); random.shuffle(o); txt=[]
    for n,i in enumerate(o,1):
        cl,k=P[i]; j=JD[k]; b=j['box']; pl,p=k[:2]; im=page(pl,p).copy(); sp=pieces(pl,p)['sp']; key[(c,n)]=(cl,k)
        if cl=='E': x0,y0,x1,y1=ER[k][2]; im[y0-3:y1+3,x0-3:x1+3]=255
        kk=lambda ds,dc:(pl,p,k[2],k[3]+ds,k[4]+dc)
        if c in 'ab':
            z=crop(im,b[0]-.6*sp,b[1]-3.6*sp,b[2]+.6*sp,b[3]+3.6*sp) if (b[3]-b[1])<5*sp else crop(im,b[0]-.6*sp,b[1],b[2]+.6*sp,b[3])
            if c=='a': z=cv2.resize(z,None,fx=2.4,fy=2.4,interpolation=cv2.INTER_CUBIC)
            else: f=1568/max(im.shape); z=cv2.resize(cv2.resize(z,None,fx=f,fy=f,interpolation=cv2.INTER_AREA),None,fx=6,fy=6,interpolation=cv2.INTER_CUBIC)
        elif c=='c':
            z=cv2.cvtColor(crop(im,b[0]-(b[2]-b[0]),b[1]-7*sp,b[2]+(b[2]-b[0]),b[3]+7*sp),cv2.COLOR_GRAY2BGR); X=max(0,int(b[0]-(b[2]-b[0]))); Y=max(0,int(b[1]-7*sp))
            cv2.rectangle(z,(int(b[0]-X),int(b[1]-Y)),(int(b[2]-X),int(b[3]-Y)),(230,90,0),2); f=min(2,1900/max(z.shape[:2])); z=cv2.resize(z,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC)
        if c!='d': cv2.imwrite(root+c+'/%02d.png'%n,z)
        else:
            txt.append('BAR %02d\n  this bar      notes: %s\n  other marks in it: %s\n  bar before    %s\n  bar after     %s\n  staff above   %s\n  staff below   %s\n'%(n,j['ev'],' '.join(m for m in str(j['m'] or '').split() if not m.startswith('stacc')) or 'none',fmt(JD.get(kk(0,-1))),fmt(JD.get(kk(0,1))),fmt(JD.get(kk(-1,0))),fmt(JD.get(kk(1,0)))))
    if c=='d': open(root+'d/bars.txt','w').write('\n'.join(txt))
pickle.dump(ER,open('erased.pkl','wb')); pickle.dump(key,open('blindkey2.pkl','wb')); print(b, sp)
