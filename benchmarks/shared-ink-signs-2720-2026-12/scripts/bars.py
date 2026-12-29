import sys,os,pickle
sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/l2720')
import geo,sheet,numpy as np,cv2
R={r[0]:r for r in pickle.load(open(geo.L+'geo.pkl','rb'))}
T=[]
for n,x,k,cb,I,ev,t in pickle.load(open(geo.L+'lost.pkl','rb')):
    ink,no,sp,th=geo.masks(x); x0,y0,x1,y1=[int(v) for v in cb]; x0=max(0,x0-int(.5*sp)); x1+=int(.5*sp); cy=(y0+y1)/2; hh=max(6.2*sp,(y1-y0)/2); 
    ya,yb=int(max(0,cy-hh)),int(min(ink.shape[0],cy+hh))
    v=np.full((yb-ya,x1-x0,3),255,np.uint8); a=ink[ya:yb,x0:x1]; v[:a.shape[0],:a.shape[1]][a]=(150,150,150); v[:a.shape[0],:a.shape[1]][no[ya:yb,x0:x1]]=0
    for r in R[x][3]:
        b=r['box']
        if x0<b[0]<x1 and ya<b[1]<yb: cv2.rectangle(v,(int(b[0])-x0,int(b[1])-ya),(int(b[2])-x0,int(b[3])-ya),(0,0,230),2)
    f=min(450/v.shape[1],300/v.shape[0]); v=cv2.resize(v,None,fx=f,fy=f,interpolation=cv2.INTER_AREA)
    p=np.full((336,456,3),235,np.uint8); p[34:34+v.shape[0],2:2+v.shape[1]]=v
    cv2.putText(p,f"{n} {x} {I[0]['where']} {ev}"[:62],(3,13),0,.4,(0,0,0),1,cv2.LINE_AA); cv2.putText(p,' '.join(f"{i['truth']}>{i['got'] or '-'}" for i in I)[:62],(3,28),0,.4,(0,0,160),1,cv2.LINE_AA)
    T.append(p)
for k in range(0,len(T),20): sheet.sheet(T[k:k+20],geo.L+f'bars{k//20}.png',4)
