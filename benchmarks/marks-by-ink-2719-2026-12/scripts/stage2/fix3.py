"""real pixels for the nevers: pieces refused for ONE reason only, on a bar Sean judged that has no such mark there; and real marks he named"""
import os,sys,json,gzip,pickle,collections; os.environ['OMR_NOTE_MARKS_BY_INK']='1'
import numpy as np
from multiprocessing import Pool
sys.path.insert(0,"/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af6bf10a8e1ff65b1/benchmarks/marks-by-ink-2719-2026-12/scripts")
from marks import truth
WORD={"staccato":"stac","staccatissimo":"stac","accent":"accent","trill":"tr@"}
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import note_mark_ink as NM
S='/private/tmp/claude-501/s/939606582134/scratchpad/'; L=S+'l2719/'
RUN=pickle.load(open(L+'run.pkl','rb')); ACC=pickle.load(open(L+'accf.pkl','rb'))
def crop(g,inp,cx,cy,D,W=13,H=10):
    sp=inp['sp']; x0,y0,x1,y1=[int(v) for v in(max(0,cx-W*sp),max(0,cy-H*sp),min(g.shape[1],cx+W*sp),min(g.shape[0],cy+H*sp))]
    sh=lambda b:[round(float(b[0]-x0),1),round(float(b[1]-y0),1),round(float(b[2]-x0),1),round(float(b[3]-y0),1)]
    inb=lambda b:b[2]>x0 and b[0]<x1 and b[3]>y0 and b[1]<y1
    st={k:[v-y0 for v in L_] for k,L_ in inp['staves'].items() if L_[0]>y0-1*sp and L_[-1]<y1+1*sp} or {k:[v-y0 for v in L_] for k,L_ in inp['staves'].items() if L_[-1]>y0 and L_[0]<y1}
    return dict(bw=g[y0:y1,x0:x1]<NM.INK_GREY,staves=[[*k,*v] for k,v in st.items()],heads=[sh(h['box']) for h in inp['heads'] if h['box'][0]>=x0 and h['box'][2]<=x1 and h['box'][1]>=y0 and h['box'][3]<=y1],
      areas=[dict(kind=a['kind'],box=sh(a['box']),text=a.get('text'),ink=[sh(t) for t in a.get('ink') or []]) for a in inp['areas'] if inb(a['box'])],
      arcs=[dict(ends=[[z[0]-x0,z[1]-y0] for z in a['ends']],width=a['width'],sagitta=a['sagitta']) for a in inp['arcs'] if any(x0<z[0]<x1 and y0<z[1]<y1 for z in a['ends'])],dot=D,at=[cx-x0,cy-y0],off=[x0,y0])
def run(c,off=()):
    NM._DISABLED.clear(); NM._DISABLED.update(off)
    gray=np.where(c['bw'],0,255).astype(np.uint8)
    r=NM.read_page(gray,{(int(s[0]),int(s[1])):s[2:] for s in c['staves']},[dict(box=b,members=['glyph/%d'%i],how='ink') for i,b in enumerate(c['heads'])],c['areas'],c['arcs'],dot=c['dot'])
    NM._DISABLED.clear(); return r
def at(L_,c,sp): return [q for q in L_ if abs(q['cx']-c['at'][0])<.5*sp and abs(q['cy']-c['at'][1])<.5*sp]
def one(a):
    pl,p=a; rec=json.loads(gzip.open(S+'proof-run-1227/slices/%s.p%d.slice.json.gz'%(pl,p)).read()); rec['verdicts']=[]
    log,_=RR.rebuild_gather(rec); g_=np.array(np.load(L+'pg/pg.%s.p%d.npy'%(pl,p),mmap_mode='r')); inp=NM.inputs_from_log(log,p); r=NM.read_page(g_,inp['staves'],inp['heads'],inp['areas'],inp['arcs']); sp=inp['sp']; D=r['dot']; P=r['page']
    tr,J=truth(pl,p); JJ=[(k,v) for k,v in J.items() if k[:2]==(pl,p)]
    def bars(q): return [(k,v) for k,v in JJ if v['box'][0]<=q['cx']<=v['box'][2] and v['box'][1]<=q['cy']<=v['box'][3]]
    out=[]; n=collections.Counter()
    for q in r['refused']:
        k=q['kind']; why=q['why']; bb=bars(q)
        if not bb or not all(v['marks'] for _,v in bb) or any(WORD[k] in (v['m'] or '') for _,v in bb) or n[(k,why)]>=(6 if why in(NM.R_AUG,NM.R_ONE) else 3): continue
        ys=list(NM._nevers(q,q['around'])) if k in(NM.STACCATO,NM.WEDGE) else list(NM._accent_nevers(q)) if k==NM.ACCENT else [why]
        g=sorted(set(ys)|{why})
        if len(g)>1 and k!=NM.ACCENT and why not in(NM.R_I,NM.R_AUG,NM.R_CLEF): continue
        c=crop(g_,inp,q['cx'],q['cy'],D); R1=run(c); R2=run(c,g)
        ok=(why==NM.R_TR_WEAK and any(z['why']==why for z in at(R1['refused'],c,sp)) and not at(R1['marks'],c,sp)) or any(z['why']==why for z in at(R1['refused'],c,sp)) and not at(R1['marks'],c,sp) and bool(at(R2['marks'],c,sp))
        if ok: n[(k,why)]+=1; out.append(dict(c,pl=pl,p=p,kind=k,why=why,off=g,his=[(v['name'],v['bar'],v['m'],v['ev']) for _,v in bb]))
    for m in r['marks']:
        bb=bars(m); k=m['kind']
        if not bb or not all(v['marks'] for _,v in bb) or n[(k,m['sure'])]>=2: continue
        if not any(({'staccato':'staccato','staccatissimo':'staccatissimo','accent':'accent','trill':'tr'}[k]+'@') in (v['m'] or '') for _,v in bb): continue
        c=crop(g_,inp,m['cx'],m['cy'],D); R1=run(c); z=at(R1['marks'],c,sp)
        if z and z[0]['kind']==k: n[(k,m['sure'])]+=1; out.append(dict(c,pl=pl,p=p,kind=k,why=None,sure=m['sure'],his=[(v['name'],v['bar'],v['m'],v['ev']) for _,v in bb]))
    return pl,p,out,r['dot']
if __name__=='__main__':
    al=[]
    with Pool(3) as po:
        for pl,p,o,D in po.imap_unordered(one,[('bra',x) for x in(1,4,5,14,19,25)]+[('lit',x) for x in(1,3,5,7,8,9)],chunksize=1):
            print(pl,p,collections.Counter((c['kind'],c['why'] or c['sure']) for c in o),flush=True); al+=o
    pickle.dump(al,open(L+'fix3.pkl','wb')); print(collections.Counter((c['kind'],c['why'] or c['sure']) for c in al))
