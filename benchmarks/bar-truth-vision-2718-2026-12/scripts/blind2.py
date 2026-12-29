from blind import *
P=pickle.load(open('blind.pkl','rb')); random.seed(11); root='/private/tmp/claude-501/s/939606582134/scratchpad/bt3/'
key={}
def crop(im,x0,y0,x1,y1): 
    H_,W_=im.shape; return im[max(0,int(y0)):min(H_,int(y1)),max(0,int(x0)):min(W_,int(x1))]
fmt=lambda j:'not available' if not j or not isinstance(j['ev'],str) else 'notes: %s   marks: %s'%(j['ev'],j['m'] if j['marks'] else '(marks not known)')
for c in 'abcd':
    os.makedirs(root+c,exist_ok=True); o=list(range(len(P))); random.shuffle(o); txt=[]
    for n,i in enumerate(o,1):
        cl,k=P[i]; j=JD[k]; b=j['box']; pl,p=k[:2]; im=page(pl,p); sp=pieces(pl,p)['sp']; key[(c,n)]=(cl,k)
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
pickle.dump(key,open('blindkey.pkl','wb')); print(b, sp)
