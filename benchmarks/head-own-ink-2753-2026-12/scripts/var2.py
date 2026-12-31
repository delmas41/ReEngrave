"""EK rounds 2+: usage var2.py SET. The head's own ink = the round ink at the box, told apart into heads by the page's own head height; the k-th box of a stack is its k-th head."""
import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEK')
import base as BB; from base import *; import own; from var import T
CD=S+'probeEK/ctx/'; os.makedirs(CD,exist_ok=True)
def setup(n):
    """as base.pages(), the page context and its standard boxes remembered on disk"""
    pub,pgs=SETS[n]; D=load(n); pool=[]
    for pg in pgs:
        f=CD+'%s.%d.pkl'%(n,pg)
        if os.path.exists(f):
            gray,ctx,jobs,heads,sb=pickle.load(open(f,'rb')); ctx.gray=gray
            for k,v in sb.items(): BB._C[(id(ctx),)+k]=v
        else:
            gray,ctx,jobs,heads=build(D,pub,pg)
            phh=[o['detail'].get('page_head_height_sp') for o in D.raw['obs'] if o['quantity']=='far_head_ledger_position' and o['subject'].startswith('glyph/%d/'%pg) and o['detail'].get('page_head_height_sp')]
            ctx.hollow_height_sp=phh[0] if phh else None; pool+=ctx.samples
            if ctx.shape is None:
                p=FH.pooled_shape(pool)
                if p is not None: ctx.adopt(p,'pool')
        yield pub,pg,D,gray,ctx,jobs,heads
        pickle.dump((gray,ctx,jobs,heads,{k[1:]:v for k,v in BB._C.items() if k[0]==id(ctx)}),open(f,'wb')); BB._C.clear()
def holes(B,bd):
    a,b=bd['org']; m=bd['mask']; I=B[b:b+m.shape[0],a:a+m.shape[1]]; return float((m&~I).sum())/m.sum()
def count(bd,sp,hh,lt,wmax=1.75):
    """how many heads high the round ink is: 1, 2, 3.. or None. A stack's heads stand a third apart: one ledger space, .95 to 1.15 staff spaces on the two plates"""
    t=lt/2/sp; h=bd['h']; 
    if bd['cut']: return None,'runs out of the window'
    if bd['w']>wmax: return None,'two marks side by side'
    if abs(h-hh)<=t: return 1,'one'
    for n in(2,3,4):
        if hh+(n-1)*.95-t<=h<=hh+(n-1)*1.15+t: return n,'stack%d'%n
    return None,'too_short' if h<hh else 'one head and a line' if h<hh+.6 else 'fits no stack'
if __name__=='__main__':
    n=sys.argv[1]; out=[]
    for pub,pg,D,gray,ctx,jobs,heads in setup(n):
        t0=time.time(); B=lg._page_binary(gray)==0; lt=own.thick(B); ps=D.ps.get('page/%d'%pg,{}); HH={k:(v['height_sp']['median'] if v.get('height_sp') else None) for k,v in ps.items()}; hb=HH.get('black') or 1.25
        nb=[h for h in heads if h['subject'] not in D.notn]
        for h in jobs:
            x=T.get((pub,h['subject']))
            if not x: continue
            r0,c0=read(ctx,h); row=dict(pub=pub,pg=pg,s=h['subject'],box=h['box'],cls=h['cls'],where=x['where'],t=x['t'],truth=x['truth'],his=x['his'],ours=x['h']['pos'],flag=x['flag'],own=D.own.get(h['subject']),base=(r0['pos'],r0['reason']),cap=c0,bs=r0.get('box_source'),lt=lt,HH=HH); out.append(row)
            if not c0: continue
            sp=c0['sp']; bd=own.body(B,h['box'],sp,lt); row['sp']=sp
            if bd is None: row['cnt']=(None,'no round ink'); continue
            hol=holes(B,bd); hh=(HH.get('half') or hb+.12) if hol>.06 else hb; row.update(hol=hol,hh=hh,body={a:bd[a] for a in('e','h','w','mid','cen','area')})
            k,why=count(bd,sp,hh,lt); row['cnt']=(k,why); e=bd['e']; cy=(h['box'][1]+h['box'][3])/2
            tw=[] # the boxes on this round ink, copies of one head taken once
            for q in sorted(nb,key=lambda q:q['box'][1]+q['box'][3]):
                b=q['box']; qx,qy=(b[0]+b[2])/2,(b[1]+b[3])/2
                if e[0]-2<=qx<=e[2]+2 and e[1]<=qy<=e[3]:
                    if tw and qy-tw[-1][0]<.5*sp: tw[-1][1].append(q['subject'])
                    else: tw.append((qy,[q['subject']]))
            row['nbox']=len(tw); idx=[i for i,(y,ss) in enumerate(tw) if h['subject'] in ss]; row['idx']=idx[0] if idx else None
            if k is None: continue
            st=0 if k==1 else (bd['h']-hh)*sp/(k-1); C=[e[1]+hh*sp/2+i*st for i in range(k)]; near=min(range(k),key=lambda i:abs(C[i]-cy))
            bx=lambda i:(e[0],C[i]-hh*sp/2,e[2],C[i]+hh*sp/2) if k>1 else e
            pick={'near':near,'order':row['idx'] if row['nbox']==k and idx else None}
            row['pick']=pick; fell=not (c0['ink'] or {}).get('ok')
            for nm,i in pick.items():
                if i is None: continue
                y=bx(i); fn=lambda g,b,s_,ex,sg,o,hd,y=y: dict(o,ok=True,box=y,why=None)
                a=read(ctx,h,fn)[0]; row['V %s, line looked for at the box'%nm]=(a['pos'],a['reason'],fell)
                a=read(ctx,dict(h,box=y),fn)[0]; row['V %s, all from the ink'%nm]=(a['pos'],a['reason'],fell)
        print(n,pg,len(out),HH,round(time.time()-t0),'s',flush=True); pickle.dump(out,open(S+'probeEK/v2.%s.pkl'%n,'wb'))
