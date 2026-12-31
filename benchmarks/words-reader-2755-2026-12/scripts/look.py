import sys,pickle,numpy as np,cv2
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
def tile(n,p,box,m=110,scale=1.6,c={}):
    if (n,p) not in c: c[(n,p)]=np.load(P+'canvas.%s.p%d.npz'%(n,p))['ink']
    ink=c[(n,p)]; x0,y0,x1,y1=[int(v) for v in box]
    a,b,cc,d=max(0,x0-m),max(0,y0-m),x1+m,y1+m
    im=np.where(ink[b:d,a:cc],0,255).astype(np.uint8); im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
    cv2.rectangle(im,(x0-a,y0-b),(x1-a,y1-b),(0,0,255),1)
    im=cv2.resize(im,(420,420)); cv2.putText(im,'%s %d %d,%d'%(n,p,x0,y0),(4,16),0,.5,(255,0,0),1); return im
def sheet(items,out,cols=5):
    t=[tile(*i) for i in items]
    while len(t)%cols: t.append(np.full_like(t[0],255))
    cv2.imwrite(P+out,np.vstack([np.hstack(t[i:i+cols]) for i in range(0,len(t),cols)]))
if __name__=='__main__':
    sheet([('bra01',0,(5371,2282,5444,2354)),('bra01',0,(5442,2746,5504,2805)),('bra01',0,(5441,5996,5503,6055)),('bra01',1,(1817,2898,1880,2960)),('bra01',1,(1828,3826,1883,3879)),
      ('bra01',1,(917,4374,965,4418)),('bra01',1,(1060,4850,1106,4892)),('bra01',1,(2676,4107,2721,4155)),('bra01',1,(3398,5279,3450,5329)),('bra01',1,(1808,923,1869,982))],'l1.png')
