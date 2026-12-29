import numpy as np,cv2,pickle
S='/private/tmp/claude-501/s/939606582134/scratchpad/'; L=S+'l2720/'; RED,BLU,GRN=(0,0,220),(220,90,0),(0,140,0)
def view(x,x0,y0,x1,y1,boxes,W,texts):
    g=np.load(S+f'l2719/pg/pg.{x}.npy',mmap_mode='r'); a=np.array(g[y0:y1,x0:x1]); 
    if a.max()<=1: a=(a*255).astype(np.uint8)
    s=W/a.shape[1]; v=cv2.cvtColor(cv2.resize(a.astype(np.uint8),None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC),cv2.COLOR_GRAY2BGR)
    for b,c in boxes: cv2.rectangle(v,(int((b[0]-x0)*s)-3,int((b[1]-y0)*s)-3),(int((b[2]-x0)*s)+3,int((b[3]-y0)*s)+3),c,2,cv2.LINE_AA)
    h=34*len(texts)+14; p=np.full((h+v.shape[0],W,3),255,np.uint8); p[h:]=v
    for i,(t,c) in enumerate(texts): cv2.putText(p,t,(12,32+34*i),0,.8,c,2,cv2.LINE_AA)
    return p
K=(0,0,0)
cv2.imwrite(L+'pic1_litolff_p3_comes_back.png',view('lit.p3',3900,1850,4500,2560,[((4215,2169,4260,2224),BLU),((4243,2162,4285,2245),RED)],1500,
 [('Litolff p3, violin, bar 95. BLUE: the B flat that is not written today. RED: the flat printed after it.',K),('They touch, and the flat took the whole stroke. By shape: 97% of a notehead is there, 72% its own ink.',K)]))
a=view('bra.p1',1640,430,2340,960,[((1944,614,1970,643),BLU)],1500,[('CONTROL THAT BREAKS, Brahms p1: BLUE is a box on the lower half of a clotted natural, not a note.',K),('Asked by shape alone it reads as a whole notehead (92%), but only 39% of that ink is its own.',K)])
M=pickle.load(open(L+'shape.bra.p19.pkl','rb'))['marks']; b=M['glyph/19/1/8/3/17']['box']; cx,cy=int(b[0]),int(b[1])
c=view('bra.p19',cx-350,cy-265,cx+350,cy+265,[(b,BLU)],1500,[('CONTROL THAT BREAKS, Brahms p19: BLUE is a box on the lower half of a clotted sharp, not a note.',K),('By shape alone 90% of a notehead; 35% of that ink its own.',K)])
cv2.imwrite(L+'pic2_controls_that_break.png',np.vstack([a,c]))
cv2.imwrite(L+'pic3_litolff_p9_no_sign_there.png',view('lit.p9',2850,6030,3400,6600,[((3080,6363,3120,6397),BLU),((3081,6320,3116,6358),BLU)],1500,
 [('Litolff p9, viola, bar 295. BLUE: two real noteheads (E flat and C) not written today.',K),('There is NO sign here: the two stacked heads were claimed as a sharp.',K)]))
