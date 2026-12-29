"""one option = picture x windowing x scale x reader. Returns word boxes in page px: [text, x0,y0,x1,y1, conf, alts]"""
import sys,os,cv2,json,time,subprocess,numpy as np,pickle,tempfile,shutil
from look import load,L
PAGES=[('bra',p) for p in(1,4,5,14,19,25)]+[('lit',p) for p in(1,2,3,5,7,8,9)]
ST={}
def staves(pl,p):
    if (pl,p) not in ST: f=f'{L}/r2/mv/{pl}.p{p}.pkl'; ST[pl,p]=pickle.load(open(f if os.path.exists(f) else f'{L}/base.{pl}.p{p}.pkl','rb'))['staves']
    return ST[pl,p]
def windows(pl,p,mode,shape):
    H,W=shape
    if mode=='full': return [(0,0,W,H)]
    out=[]
    s=[] if mode=='tile' else sorted(staves(pl,p),key=lambda q:q['top'])
    if mode=='tile':  # plain overlapping tiles, no staff knowledge
        w,h=1600,900
        for y in range(0,H-200,h//2):
            for x in range(0,W-200,w//2): out.append((x,y,min(W,x+w),min(H,y+h)))
        return out
    mids=[(q['top']+q['bottom'])/2 for q in s]; edges=[max(0,s[0]['top']-14*s[0]['sp'])]+mids+[min(H,s[-1]['bottom']+9*s[-1]['sp'])]
    if mode=='gap': rng=[(max(0,s[0]['top']-14*s[0]['sp']),s[0]['top'])]+[(a['bottom'],b['top']) for a,b in zip(s,s[1:])]+[(s[-1]['bottom'],min(H,s[-1]['bottom']+9*s[-1]['sp']))]
    else: rng=list(zip(edges,edges[1:]))
    for a,b in rng:
        sp=s[0]['sp']; a,b=int(a-.4*sp),int(b+.4*sp)
        if b-a<1.5*sp: continue
        if b-a>16*sp and mode!='gap':   # between two systems: two halves
            bands=[(a,a+int(11*sp)),(b-int(11*sp),b)]
        else: bands=[(a,b)]
        for a2,b2 in bands:
            w=int(max(5*(b2-a2),26*sp))
            for x in range(100,W-300,w//2): out.append((x,max(0,a2),min(W,x+w),min(H,b2)))
    return out
def merge(ws):
    """the same word from two overlapping windows: keep the one farther from its window's edge"""
    ws=sorted(ws,key=lambda w:-w['edge']); keep=[]
    for w in ws:
        a=w['b']; dup=False
        for k in keep:
            b=k['b']; ix=min(a[2],b[2])-max(a[0],b[0]); iy=min(a[3],b[3])-max(a[1],b[1])
            if ix>0 and iy>0 and ix*iy>.5*min((a[2]-a[0])*(a[3]-a[1]),(b[2]-b[0])*(b[3]-b[1])): dup=True; k.setdefault('more',[]).append(w['t']); break
        if not dup: keep.append(w)
    return keep
def run(pl,p,pic,mode,scale,reader,psm=11,langs='it-IT,de-DE,fr-FR,en-US',corr=0,words='-',pad=0,tlang='eng+fra'):
    im=cv2.imread(f'{L}/r2/{pl}.p{p}.{pic}.png',0); t0=time.time(); T=tempfile.mkdtemp(dir=L+'/r2'); W=windows(pl,p,mode,im.shape); fs=[]; res=[]
    for i,(x0,y0,x1,y1) in enumerate(W):
        c=im[y0:y1,x0:x1]
        if (c<128).sum()<60: continue
        if scale!=1: c=cv2.resize(c,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC)
        if pad: c=cv2.copyMakeBorder(c,pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=255)
        f=f'{T}/{i}.png'; cv2.imwrite(f,c,[cv2.IMWRITE_PNG_COMPRESSION,1]); fs.append((i,f))
    def add(i,t,b,conf,alts=None):
        x0,y0,x1,y1=W[i]; b=[x0+(b[0]-pad)/scale,y0+(b[1]-pad)/scale,x0+(b[2]-pad)/scale,y0+(b[3]-pad)/scale]
        e=min(b[0]-x0 if x0>100 else 999,x1-b[2] if x1<im.shape[1] else 999); res.append(dict(t=t,b=[round(v) for v in b],c=conf,edge=e,alts=alts))
    if reader=='vis':
        for k in range(0,len(fs),40):
            subprocess.run([L+'/vis',T+'/o.json',langs,str(corr),words,'0']+[f for _,f in fs[k:k+40]],stderr=subprocess.DEVNULL); O=json.load(open(T+'/o.json'))
            for i,f in fs[k:k+40]:
                for l in O.get(f,{}).get('lines',[]):
                    for w in l['words']: add(i,w['t'],w['b'],l['alts'][0][1],[a[0] for a in l['alts']] if len(l['words'])==1 else None)
    else:
        open(T+'/l.txt','w').write('\n'.join(f for _,f in fs)); 
        for psm_ in [psm]:
            out=subprocess.run(['tesseract',T+'/l.txt','-','-l',tlang,'--psm',str(psm_),'--dpi',str(int(600*scale)),'tsv']+(['--user-words',words] if words!='-' else []),capture_output=True,text=True,env={**os.environ,'OMP_THREAD_LIMIT':'2'}).stdout
            for ln in out.split('\n')[1:]:
                q=ln.split('\t')
                if len(q)<12 or q[0]!='5' or not q[11].strip(): continue
                x,y,w,h=map(int,q[6:10]); add(fs[int(q[1])-1][0],q[11],[x,y,x+w,y+h],float(q[10])/100)
    shutil.rmtree(T); return merge(res),round(time.time()-t0,1),len(fs)
if __name__=='__main__':
    for pl,p in(('bra',5),('lit',5)):
        for a in (('R','full',.5,'vis'),('R','tile',1,'vis'),('N','strip',1,'vis'),('R','strip',1,'vis'),('R','full',.5,'tes'),('N','full',.5,'tes'),('N','strip',.75,'tes')):
            r,s,n=run(pl,p,*a); print(pl,p,a,'words',len(r),'windows',n,'sec',s,'|',' '.join(w['t'] for w in sorted(r,key=lambda w:-w['c']) if len(w['t'])>2)[:420],flush=True)
