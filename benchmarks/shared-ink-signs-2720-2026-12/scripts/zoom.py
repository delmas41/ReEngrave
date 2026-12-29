import sys,os,pickle
sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/l2720')
import geo,sheet,numpy as np,cv2
D={o[0]:o for o in pickle.load(open(geo.L+'lost.pkl','rb'))}
# n: (x fraction in the cell box, y offset in spaces from the cell box centre)
W={16:.12,33:.15,39:.2,42:.2,36:.3,62:.12,63:.12,53:.25,78:.7,84:.72,83:.72,95:.58,100:.72,108:.55,110:.65,124:.6,134:.6,125:.12,132:.75,145:.8,146:.8,144:.8,121:.42,138:.12,130:.1,141:.42,118:.45,122:.12}
T=[]
for n,f in W.items():
    _,x,k,cb,I,ev,t=D[n]; ink,no,sp,th=geo.masks(x); cx=cb[0]+f*(cb[2]-cb[0]); y0,y1=int(cb[1]),int(cb[3])
    xa=int(cx-3.4*sp); sub=no[y0:y1,xa:int(cx+3.4*sp)]
    cy=(y0+y1)/2; h=int(5*sp); ya=int(max(0,cy-h)); a=ink[ya:ya+2*h,xa:int(cx+3.4*sp)]; v=np.full(a.shape+(3,),255,np.uint8); v[a]=(150,150,150); v[no[ya:ya+2*h,xa:int(cx+3.4*sp)]]=0
    s=560/v.shape[0]; v=cv2.resize(v,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); p=np.full((594,400,3),235,np.uint8); p[34:34+v.shape[0],:min(400,v.shape[1])]=v[:560,:400]
    cv2.putText(p,f"{n} {x} {I[0]['where']}",(3,13),0,.45,(0,0,0),1,cv2.LINE_AA); cv2.putText(p,' '.join(f"{i['truth']}>{i['got'] or '-'}" for i in I)[:52],(3,28),0,.42,(0,0,160),1,cv2.LINE_AA); T.append(p)
sheet.sheet(T[:14],geo.L+'zoom0.png',5) if 0 else None
sheet.sheet(T[:15],geo.L+'zoom0.png',5); sheet.sheet(T[15:],geo.L+'zoom1.png',5)
