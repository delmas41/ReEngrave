"""contact sheets of accepted extras / refused true ones / lost, on chosen pages"""
from marks import *
import sys
def crop(pl,p,cx,cy,W,Hh,z,boxes=(),lab='',img=None):
    im=page(pl,p) if img is None else 255-255*img
    w=int(W/z);h=int(Hh/z);x0=int(cx-w/2);y0=int(cy-h/2); c=np.full((h,w),255,np.uint8); a,b=max(0,y0),max(0,x0); s=im[a:y0+h,b:x0+w]; c[a-y0:a-y0+s.shape[0],b-x0:b-x0+s.shape[1]]=s
    c=cv2.resize(cv2.cvtColor(c,cv2.COLOR_GRAY2BGR),(W,Hh),interpolation=cv2.INTER_CUBIC)
    for b,col in boxes: cv2.rectangle(c,(int((b[0]-x0)*z)-3,int((b[1]-y0)*z)-3),(int((b[2]-x0)*z)+3,int((b[3]-y0)*z)+3),col,1)
    c=cv2.copyMakeBorder(c,18,2,2,2,cv2.BORDER_CONSTANT,value=(225,225,225)); cv2.putText(c,lab,(2,13),0,.4,(0,0,0),1,cv2.LINE_AA); return c
def sheet(ts,cols,out):
    ts=list(ts)
    if not ts: return print('none',out)
    while len(ts)%cols: ts.append(np.full_like(ts[0],255))
    cv2.imwrite(out,np.vstack([np.hstack(ts[i:i+cols]) for i in range(0,len(ts),cols)])); print(out,len(ts))
def J_(k): j=truth('bra',1)[1].get(k,{}); return '%s %s'%(j.get('bar'),(j.get('name') or '')[:7])
if __name__=='__main__':
    R=pickle.load(open('run.pkl','rb')); PGS=[tuple([a.split(':')[0],int(a.split(':')[1])]) for a in sys.argv[2].split(',')]; what=sys.argv[1]; T=[]
    for pl,p,D,acc,lost,ref,st in R:
        if (pl,p) not in PGS: continue
        if what=='extra': L=[q for _,q in acc if q['v']=='extra']
        elif what=='nj': L=[q for _,q in acc if q['v'] in('not judged','head not written')]
        elif what=='reft': L=[q for q in ref if q['v'] in('right','unread')]
        elif what=='ref': L=[q for q in ref if q['v'] not in('right','unread')]
        else: L=[]
        T+=[crop(pl,p,q['cx'],q['cy'],170,190,1.3,[(q['b'],(0,150,0))],'%s%d %s %s'%(pl[0],p,J_(q['k']),(q['why'] or q['zone'])[:9])) for q in L]
        if what=='lost':
            for l in lost:
                if l['e']: e=l['e'];T.append(crop(pl,p,e['X'],(e['T']+e['B'])/2,230,300,1.4,[((e['x0'],e['T'],e['x1'],e['B']),(0,0,230))],'%s%d %s %s %s%s'%(pl[0],p,J_(l['k']),l['t'],l['r']['verdict'][0],'W' if l['r'].get('wedge') else 'D')))
    sheet(T[:90],10 if what!='lost' else 7,what+'.png')
