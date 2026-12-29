from acc import *
from accv import tile
from sheet1 import sheet
TT={}
for i in allit:
    if i['kind']=='mark:trill' and i['verdict']!='wrong': TT[((i['pl'],i['p'],i['system'],i['staff'],i['cell']),round(float(i['t']),3))]=i['verdict']
# seed: the ink over the timpani note of Brahms p5 bar 84 and Litolff p8 bar 251
def seed(pl,p,bar):
    bw,nl,sp=lifted(pl,p); ev,_=events(pl,p); k,t=[k for k in TT if k[0][:2]==(pl,p) and JD[k[0]]['bar']==bar][0]
    e=[e for e in ev if e['k']==k and e['t']==t][0]; tip=stem_tip(nl,e,sp,True); y=int(tip or e['T']); x=int(e['X']); 
    return nl[y-int(2.1*sp):y+int(.25*sp),x-int(1.1*sp):x+int(1.5*sp)],sp
def pk(img,T,sp0,sp,thr=.4):
    t=cv2.resize(T.astype(np.float32),None,fx=sp/sp0,fy=sp/sp0); R=cv2.matchTemplate(img.astype(np.float32),t,cv2.TM_CCOEFF_NORMED); d=cv2.dilate(R,np.ones((int(sp),int(sp)))); ys,xs=np.nonzero((R==d)&(R>thr))
    return [(float(R[y,x]),x+t.shape[1]/2,y+t.shape[0]/2,(x,y,x+t.shape[1],y+t.shape[0])) for y,x in zip(ys,xs)]
import sys
b,l=sys.argv[1],sys.argv[2]
def seed2(pl,p,bar,a,bb,c,d):
    bw,nl,sp=lifted(pl,p); ev,_=events(pl,p); k,t=[k for k in TT if k[0][:2]==(pl,p) and JD[k[0]]['bar']==bar][0]; e=[e for e in ev if e['k']==k and e['t']==t][0]
    return bw[int(e['T']-a*sp):int(e['T']-bb*sp),int(e['X']-c*sp):int(e['X']+d*sp)],sp
S0=seed('bra',5,b); S0=(S0[0][int(.62*S0[1]):],S0[1]); BW=True
S=[('bra',)+S0,('lit',)+seed2('lit',8,l,4.6,2.6,1.1,1.1)]
sheet([cv2.cvtColor(cv2.resize(255-255*s[1],(240,200)),cv2.COLOR_GRAY2BGR) for s in S],2,"trseed.png")
for name,T,sp0 in S:
    al=[]
    for pl,p in PG:
        bw,nl,sp=lifted(pl,p); ev,_=events(pl,p); W,_=claims(pl,p)
        for e in ev: e['U']=stem_tip(nl,e,sp,True);e['D']=stem_tip(nl,e,sp,False)
        for s,x,y,bb in pk(nl,T,sp0,sp)+pk(bw,T,sp0,sp):
            o=owner(dict(cx=x,cy=y),ev,sp,1.6,5); k=(o[1]['k'],o[1]['t']) if o else None
            al.append((s,pl,p,k,TT.get(k,'extra' if k and JD.get(k[0],{}).get('marks') else 'nj' if k else 'no note'),x,y,bb))
    al.sort(key=lambda r:-r[0]); print('seed',name)
    for r in al[:16]: print('  %.2f'%r[0],r[1],r[2],(JD[r[3][0]]['bar']+' '+JD[r[3][0]]['name'],r[3][1]) if r[3] and r[3][0] in JD else r[3],r[4])
    print('  truths:',[(k[0][0],k[0][1],JD[k[0]]['bar'],JD[k[0]]['name'][:7],round(max([r[0] for r in al if r[3]==k] or [0]),2)) for k in TT])
