import sys,os,pickle,numpy as np,cv2
sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/l2720'); import geo
L=geo.L
def tile(x,cx,cy,boxes,label,half=4.0,size=300):
    ink,no,sp,th=geo.masks(x); h=int(half*sp); H,W=ink.shape
    a=np.full((2*h,2*h,3),255,np.uint8); y0,x0=int(cy)-h,int(cx)-h
    ys=slice(max(0,y0),min(H,y0+2*h)); xs=slice(max(0,x0),min(W,x0+2*h))
    s=ink[ys,xs]; n=no[ys,xs]; v=np.full(s.shape+(3,),255,np.uint8); v[s]=(150,150,150); v[n]=(0,0,0)
    a[ys.start-y0:ys.stop-y0,xs.start-x0:xs.stop-x0]=v
    a=cv2.resize(a,(size,size),interpolation=cv2.INTER_AREA); f=size/(2*h)
    for b,c in boxes: cv2.rectangle(a,(int((b[0]-x0)*f),int((b[1]-y0)*f)),(int((b[2]-x0)*f),int((b[3]-y0)*f)),c,1)
    p=np.full((size+34,size,3),235,np.uint8); p[34:]=a
    for i,t in enumerate(label.split('|')): cv2.putText(p,t,(3,13+15*i),0,.42,(0,0,0),1,cv2.LINE_AA)
    return cv2.copyMakeBorder(p,2,2,2,2,cv2.BORDER_CONSTANT,value=(90,90,90))
def sheet(T,fn,cols=6):
    while len(T)%cols: T.append(np.full_like(T[0],255))
    cv2.imwrite(fn,np.vstack([np.hstack(T[i:i+cols]) for i in range(0,len(T),cols)]))
if __name__=='__main__':
    R=pickle.load(open(L+'geo.pkl','rb')); i=0; T=[];I=[]; idx=[]
    for x,sp,th,A,Hh,P in R:
        for p in P:
            i+=1; a,h=p['a'],p['h']; b=[(a['box'],(0,0,230)),(h['box'],(230,90,0))]
            cx=(a['box'][0]+a['box'][2]+h['box'][0]+h['box'][2])/4;cy=(a['box'][1]+a['box'][3]+h['box'][1]+h['box'][3])/4
            t=tile(x,cx,cy,b,f"{i} {x} {a['cls'][10:]} {a['conf']:.2f} {h['cls'][8:]} {h['conf']:.2f}|{a['sub'][6:]} / {h['sub'][6:]}",half=3.2)
            (I if p['inside'] else T).append(t); idx.append((i,x,p))
    pickle.dump(idx,open(L+'pairs.pkl','wb'))
    for k in range(0,len(T),24): sheet(T[k:k+24],L+f'touch{k//24}.png')
    for k in range(0,len(I),24): sheet(I[k:k+24],L+f'inside{k//24}.png')
