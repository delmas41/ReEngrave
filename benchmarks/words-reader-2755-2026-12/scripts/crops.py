"""Six crops, one staff each, a thin red box the size of the mark (from the mark's own ink)"""
import pickle,numpy as np,cv2,os
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'; O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../out/print/words-1231/'); os.makedirs(O,exist_ok=True)
C=[('1-false-1-on-a-barline.brahms-p1','bra01',1,(3398,5279,3450,5329),700),('2-cresc-bar16-bassoon.brahms-p1','bra01',1,(1738,5058,1903,5096),700),('3-staccato-under-pizz.brahms-p25-cello','bra2425',25,(2517,3569,2525,3578),500),
   ('4-piu-f-bar364-oboe.brahms-p19','bra1819',19,(1982,4488,2102,4551),700),('5-p-before-espr-bar148-clarinet.brahms-p8','bra78',8,(5250,1325,5320,1390),600),('6-printed-sharp-bar18-clarinets.litolff-p1','lit03',1,(1227,1048,1263,1130),500)]
for name,n,p,b,w in C:
    k=np.load(P+'canvas.%s.p%d.npz'%(n,p))['ink']; rec=pickle.load(open(P+n+'.slim.pkl','rb'))
    S=[(r['subject'],[float(v) for v in r['value']]) for r in rec['observations'] if r['quantity']=='staff_lines' and r['subject'].split('/')[1]==str(p) and isinstance(r['value'],list)]
    cy=(b[1]+b[3])/2; sub,ls=min(S,key=lambda s:0 if s[1][0]<=cy<=s[1][-1] else min(abs(cy-s[1][0]),abs(cy-s[1][-1]))); sp=(ls[-1]-ls[0])/4
    y0,y1=int(min(ls[0]-2.5*sp,b[1]-2.5*sp)),int(max(ls[-1]+2.5*sp,b[3]+sp)); cx=(b[0]+b[2])//2; x0,x1=max(0,cx-w),min(k.shape[1],cx+w)
    sl=k[b[1]:b[3],b[0]:b[2]]; ys,xs=np.nonzero(sl); t=(b[0]+xs.min(),b[1]+ys.min(),b[0]+xs.max()+1,b[1]+ys.max()+1) if not name.startswith('1') else b
    im=cv2.cvtColor(np.where(k[y0:y1,x0:x1],0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR); im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_AREA)
    cv2.rectangle(im,(2*(t[0]-x0)-4,2*(t[1]-y0)-4),(2*(t[2]-x0)+3,2*(t[3]-y0)+3),(0,0,255),2); cv2.imwrite(O+name+'.png',im); print(name,sub,'box',t)
