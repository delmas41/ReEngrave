"""EK harness: today's far-note reader re-run on the saved 12-30 rows and the pipeline's own page render; every head's inputs, ink and count kept.
   heads(pages) yields contexts; run(ctx,...) re-reads one head with head_ink_box replaced by `alt` when given."""
import pickle,collections,sys,json,os,time,numpy as np,cv2
from types import SimpleNamespace as NS
S='/private/tmp/claude-501/s/856574397030/scratchpad/'; sys.path.insert(0,S+'probeEI')
from crop import page
from tools.omr.annotate import far_head_reader as FH, ledger_grid as lg
from tools.omr import measure_extractor as ME
SETS={'lit03':('Litolff',[1,2,3]),'lit45':('Litolff',[5]),'lit69':('Litolff',[7,8,9]),'bra01':('Brahms',[1]),'bra35':('Brahms',[4,5]),'bra78':('Brahms',[8]),'bra1314':('Brahms',[14]),'bra1819':('Brahms',[19]),'bra2425':('Brahms',[25])}
SETS.update(Blit4=('Litolff',[4]),Blit6=('Litolff',[6]),Bbra3=('Brahms',[3]),Bbra13=('Brahms',[13]),Bbra18=('Brahms',[18]),Bbra24=('Brahms',[24]),Zbra0=('Brahms',[0]),Zbra7=('Brahms',[7]),Zlit0=('Litolff',[0]))   # unseen pages, no answers of his
ORIG_INK=lg.head_ink_box; ORIG_NF=lg.derive_note_first_step
def load(n):
    x=pickle.load(open(S+'probeEK/x.%s.pkl'%n,'rb')); D=NS(gb=collections.defaultdict(list),nsp={},cb={},sl={},far={},ver={},own={},ps={},ink={},notn=set())
    for o in x['obs']:
        q,s=o['quantity'],o['subject']
        if q=='glyph_box': D.gb[int(s.split('/')[1])].append(o)
        elif q=='notehead_staff_position': D.nsp[s]=o['value']
        elif q=='cell_box': D.cb[s]=o['value']
        elif q=='staff_lines': D.sl[s]=[float(v) for v in o['value']]
        elif q=='far_head_ledger_position': D.far[s]=(o['value'],o['detail'].get('ledger_reason'),o['detail'].get('box_source'))
        elif q=='off_staff_by_own_ink': D.own[s]=o['value']
        elif q=='page_size': D.ps.setdefault(s,{})[o['value']]=o['detail']
        elif q=='notehead_ink': D.ink[s]=o['detail']
    for a in x['ab']:
        if a['quantity']=='far_head_ledger_position': D.far.setdefault(a['subject'],(None,(a.get('detail')or{}).get('ledger_reason') or a.get('reason'),None))
    for v in x['ver']:
        if v['quantity']=='notehead_position': D.ver[v['subject']]=(v['outcome'],v['value'],v['reason'])
        if v['quantity']=='notehead_is_not_a_notehead' and v['value'] is True: D.notn.add(v['subject'])
    D.raw=x; return D
def grids(D,gray,pg):
    binary=lg._page_binary(gray); pws=NS(page=NS(binary=binary)); G={}
    for c,cb in D.cb.items():
        if int(c.split('/')[1])!=pg: continue
        st='staff/'+'/'.join(c.split('/')[1:4])
        if st not in D.sl: continue
        ys=[int(v) for v in D.sl[st]]; staff=NS(line_ys=ys,line_spacing_px=(ys[-1]-ys[0])/4.0)
        off=ME._cell_line_offset(pws,staff,int(cb[0]),int(cb[2])) if ME._cell_line_trace_enabled() else None
        G[c]=[float(int(round(y+(off[0] if off else 0)))) for y in ys]
    return G
def build(D,pub,pg):
    gray=page(pub,pg); G=grids(D,gray,pg); heads,boxes,used,jobs=[],[],{},[]
    for o in D.gb[pg]:
        s=o['subject']; cls=o['value'][0]; b=o['detail'].get('bbox_page_px')
        if not b: continue
        boxes.append((s,cls,tuple(b)))
        if not str(cls).startswith('notehead') or s not in D.nsp: continue
        st='staff/'+'/'.join(s.split('/')[1:4])
        if st not in D.sl: continue
        gl=G.get('cell/'+'/'.join(s.split('/')[1:5]),D.sl[st]); pos=int(round(float(D.nsp[s]))); used[st]=D.sl[st]
        h=dict(subject=s,box=tuple(b),pos=pos,cls=cls,score=float(o.get('score') or 0),global_lines=gl); heads.append(h)
        if lg.far_head_needs_ledger_read(pos): jobs.append(h)
    return gray,FH.FarHeadPage(gray,heads,boxes,used),jobs,heads
_SB=FH.FarHeadPage._standard_box; _C={}
def _sb(self,h,lines,spacing):   # same answer, remembered: the variants re-read the same box many times
    k=(id(self),h['subject'],tuple(h['box']),tuple(lines),spacing,h.get('kind'))
    if k not in _C: _C[k]=_SB(self,h,lines,spacing)
    return dict(_C[k])
FH.FarHeadPage._standard_box=_sb
CAP=[]
def _spy(img_gray,head_box,edge_y,sign,spacing,rungs_y,*a,**k):
    r=ORIG_NF(img_gray,head_box,edge_y,sign,spacing,rungs_y,*a,**k)
    CAP.append(dict(head_box=tuple(float(v) for v in head_box),edge=float(edge_y),sign=float(sign),sp=float(spacing),rungs=[float(v) for v in rungs_y],offset=r.get('offset'),kind=r.get('kind'),how=r.get('how'),line_y=r.get('line_y'),between=r.get('between'),gaps=r.get('gaps'),reason=r.get('reason'),ink=r.get('ink'),k=k.get('head_kind')))
    return r
lg.derive_note_first_step=_spy
def read(ctx,h,alt=None):
    """alt(img_gray, head_box, spacing, exclude, sign, orig) -> head_ink_box answer"""
    CAP.clear()
    if alt is not None: lg.head_ink_box=lambda g,b,sp,ex=None,sg=None: alt(g,b,sp,ex,sg,ORIG_INK(g,b,sp,ex,sg),h)
    try: r=ctx.read(h['subject'],h['box'],h['cls'],h['global_lines'])
    finally: lg.head_ink_box=ORIG_INK
    return r,(dict(CAP[-1]) if CAP else None)
def pages():
    pool=[]
    for n,(pub,pgs) in SETS.items():
        if len(sys.argv)>1 and n not in sys.argv[1].split(','): continue
        D=load(n)
        for pg in pgs:
            gray,ctx,jobs,heads=build(D,pub,pg)
            hh=[ (d.get('height_sp')or{}) for k,v in D.ps.items() for kk,d in v.items() if kk=='half']
            phh=[o['detail'].get('page_head_height_sp') for o in D.raw['obs'] if o['quantity']=='far_head_ledger_position' and o['subject'].startswith('glyph/%d/'%pg) and o['detail'].get('page_head_height_sp')]
            ctx.hollow_height_sp=phh[0] if phh else None; pool+=ctx.samples
            if ctx.shape is None:
                p=FH.pooled_shape(pool)
                if p is not None: ctx.adopt(p,'pool')
            yield n,pub,pg,D,gray,ctx,jobs,heads
if __name__=='__main__':
    c=collections.Counter(); out=[]
    for n,pub,pg,D,gray,ctx,jobs,heads in pages():
        t=time.time(); m=collections.Counter()
        for h in jobs:
            r,cap=read(ctx,h); rec=D.far.get(h['subject']); same=rec is not None and r['pos']==rec[0]; m['same' if same else 'differ']+=1
            m['rec placed same' if same and rec[0] is not None else 'x']+=1
            if not same and len(out)<4000 : m['diff rec %s'%('None' if rec is None or rec[0] is None else 'placed')]+=1
            out.append(dict(n=n,pub=pub,pg=pg,s=h['subject'],box=h['box'],cls=h['cls'],gl=h['global_lines'],pos=r['pos'],reason=r['reason'],bs=r.get('box_source'),rec=rec,cap=cap,ver=D.ver.get(h['subject']),notn=h['subject'] in D.notn,own=D.own.get(h['subject'])))
        print(n,pg,len(jobs),dict(m),round(time.time()-t),'s',ctx.shape_source,ctx.hollow_height_sp,flush=True)
        pickle.dump(out,open(S+'probeEK/base.%s.pkl'%(sys.argv[1] if len(sys.argv)>1 else 'all'),'wb'))
