"""EK dry run: every far note he has answered, re-read by today's reader with the head's extent taken another way. usage: var.py SET -> var.SET.pkl"""
import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEK')
from base import *; import own
from tools.omr.staged import head_extent as HE
cols,_,_=pickle.load(open(S+'probeEK/cols.pkl','rb')); T={}
for x in cols:
    if x['h'] and x['h']['pos'] is not None: T.setdefault(('Brahms' if x['pl']=='brahms' else 'Litolff',x['h']['rg']),x)
def split(e,sp,hh,cy,tol=.3):
    """a body taller than one head is heads a third (one space) apart; the one the box looks at"""
    h=(e[3]-e[1])/sp; n=int(round(h-hh))+1
    if n<1: return None,'too_short'
    if abs(h-(hh+n-1))>tol: return None,'height_fits_no_stack'
    if n==1: return e,'one'
    st=(h-hh)*sp/(n-1); c=[e[1]+hh*sp/2+i*st for i in range(n)]; i=min(range(n),key=lambda i:abs(c[i]-cy))
    if len(c)>1 and abs(abs(c[0]-cy)-abs(c[1]-cy))<.12*sp and n==2: return None,'box_on_the_join'
    return (e[0],c[i]-hh*sp/2,e[2],c[i]+hh*sp/2),'stack%d'%n
if __name__=='__main__':
    out=[]
    for n,pub,pg,D,gray,ctx,jobs,heads in pages():
        B=lg._page_bool(gray) if hasattr(lg,'_page_bool') else lg._page_binary(gray)==0; lt=own.thick(B); ps=D.ps.get('page/%d'%pg,{})
        HH={k:(v['height_sp']['median'] if v.get('height_sp') else None) for k,v in ps.items()}; hb=HH.get('black') or 1.25; hh=HH.get('half') or hb
        t=time.time(); k=0
        for h in jobs:
            x=T.get((pub,h['subject']))
            if not x: continue
            k+=1; r0,c0=read(ctx,h); row=dict(pub=pub,pg=pg,s=h['subject'],box=h['box'],cls=h['cls'],where=x['where'],t=x['t'],truth=x['truth'],his=x['his'],ours=x['h']['pos'],flag=x['flag'],ver=D.ver.get(h['subject']),own=D.own.get(h['subject']),base=(r0['pos'],r0['reason']),sp=c0 and c0['sp'],cap=c0,bs=r0.get('box_source'),lt=lt)
            if c0:
                sp=c0['sp']; H=hh if 'Half' in h['cls'] or 'Whole' in h['cls'] else hb; row['hh']=H
                bd=own.body(B,h['box'],sp,lt); row['body']=None if bd is None else {a:bd[a] for a in('e','h','w','mid','cen','area')}
                cy=(h['box'][1]+h['box'][3])/2
                # A: the ink the reader finds, whatever it holds (no fallback to the box)
                def A(g,b,s_,ex,sg,o,hd): return dict(o,ok=o['box'] is not None,why0=o['why'])
                def C(g,b,s_,ex,sg,o,hd): return dict(o,ok=True,box=bd['e'],why=None) if bd else o
                sl=split(bd['e'],sp,H,cy) if bd else (None,'no_body'); row['split']=sl
                def E(g,b,s_,ex,sg,o,hd): return dict(o,ok=True,box=sl[0],why=None) if sl[0] else o
                def F(g,b,s_,ex,sg,o,hd): return o if o['ok'] or not sl[0] else dict(o,ok=True,box=sl[0],why=None)
                for nm,fn in (('A no fallback',A),('C round ink',C),('E round ink split',E),('F split only where today falls back',F)):
                    r,_=read(ctx,h,fn); row[nm]=(r['pos'],r['reason'])
                if sl[0]:   # G: the whole reader started from the round ink
                    r,_=read(ctx,dict(h,box=sl[0])); row['G all from round ink']=(r['pos'],r['reason'])
                else: row['G all from round ink']=row['base']
            out.append(row)
        print(n,pg,k,'lt',lt,HH,round(time.time()-t),'s',flush=True); pickle.dump(out,open(S+'probeEK/var.%s.pkl'%n,'wb'))
