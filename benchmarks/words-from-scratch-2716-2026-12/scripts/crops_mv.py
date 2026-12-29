import cv2,numpy as np
L='/private/tmp/claude-501/s/939606582134/scratchpad/l2716'
def sheet(items,out=L+'/look.png',cols=5,h=80,w=330,pad=45,pic='R'):
    """items: (pl,p,label,box)"""
    ims={}; o=[]
    for pl,p,lab,b in sorted(items,key=lambda q:(q[0],q[1])):
        if (pl,p) not in ims: ims={(pl,p):cv2.imread(f'{L}/r2/mv/{pl}.p{p}.{pic}.png',0)}
        im=ims[pl,p]; x0,y0,x1,y1=map(int,b); a,b2=max(0,x0-pad),max(0,y0-pad); c=cv2.cvtColor(im[b2:y1+pad,a:x1+pad],cv2.COLOR_GRAY2BGR)
        if not c.size: continue
        cv2.rectangle(c,(x0-a-4,y0-b2-4),(x1-a+4,y1-b2+4),(0,0,255),2); s=min((h-18)/c.shape[0],(w-6)/c.shape[1]); c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
        q=np.full((h,w,3),255,np.uint8); q[17:17+c.shape[0],3:3+c.shape[1]]=c; cv2.putText(q,f'{len(o)} {pl}{p} {lab}',(3,12),0,.38,(160,0,0),1); o.append(q)
    while len(o)%cols: o.append(np.full((h,w,3),255,np.uint8))
    cv2.imwrite(out,np.vstack([np.hstack(o[i:i+cols]) for i in range(0,len(o),cols)]))
