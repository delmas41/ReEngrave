"""The words the whole score's copies bring over the two-to-four pages' own copies (mis.*.own / mis.*.book), and those lost by it; a sheet of every one"""
import ast,re,pickle,numpy as np,cv2,collections
from tools.omr.staged import page_words as PW
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
def g(f):
    out={}
    for l in open(f):
        m=re.match(r'p (\d+) guessed (.*)$',l)
        if m: out[int(m[1])]=ast.literal_eval(m[2])
    return out
items=[]
for n in 'bra01 bra35 bra78 bra1314 bra1819 bra2425 lit03 lit45 lit69'.split():
    a,b=g(P+'mis.%s.own.txt'%n),g(P+'mis.%s.book.txt'%n); looks={l.page:l for l in pickle.load(open(P+n+'.looks.pkl','rb'))}
    for p in b:
        o=[(t,bx) for t,bx,*_ in a.get(p,[])]
        for t,bx,fit,how,ra in b[p]:
            if not any(PW.overlap(bx,q)>.4 for _,q in o): items.append((n,p,t,bx,fit,how))
        for t,bx in o:
            m=[q[0] for q in b[p] if PW.overlap(bx,q[1])>.4]
            if m!=[t]: print('GONE or changed with the wider copies',n,p,t,bx,m)
    im=None
print(len(items),collections.Counter((i[0],i[1],i[2]) for i in items))
sheets=[]
for k,(n,p,t,bx,fit,how) in enumerate(items):
    c=np.load(P+'canvas.%s.p%d.npz'%(n,p))['ink'] if (n,p) in {('bra01',0),('bra01',1),('bra35',4),('bra35',5),('bra78',7),('bra78',8),('bra1314',14),('bra1819',19),('bra2425',25),('lit03',1),('lit03',2),('lit03',3),('lit45',5),('lit69',7),('lit69',8),('lit69',9)} else None
    if c is None:
        lk={l.page:l for l in pickle.load(open(P+n+'.looks.pkl','rb'))}[p]; im=255-lk.ink(); s=lk.scale
    else: im=np.where(c,0,255).astype(np.uint8); s=1
    x0,y0,x1,y1=[int(v*s) for v in bx]; mx,my=int(110*s),int(50*s)
    w=cv2.cvtColor(im[max(0,y0-my):y1+my,max(0,x0-mx):x1+mx].copy(),cv2.COLOR_GRAY2BGR); cv2.rectangle(w,(min(x0,mx)-3,min(y0,my)-3),(min(x0,mx)+x1-x0+3,min(y0,my)+y1-y0+3),(0,0,255),1 if s<1 else 2)
    w=cv2.resize(w,(400,170)); cv2.putText(w,'%d %s p%d %s %.2f'%(k,n,p,t.encode('ascii','replace').decode(),fit),(3,14),0,.45,(255,0,0),1); sheets.append(cv2.copyMakeBorder(w,1,1,1,1,0,value=(0,0,0)))
while len(sheets)%5: sheets.append(np.full_like(sheets[0],255))
rows=[np.hstack(sheets[i:i+5]) for i in range(0,len(sheets),5)]
for i in range(0,len(rows),9): cv2.imwrite(P+'extra%d.png'%(i//9),np.vstack(rows[i:i+9]))
