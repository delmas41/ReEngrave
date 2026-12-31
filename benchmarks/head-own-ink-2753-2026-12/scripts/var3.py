"""EK round 3. As round 2, and: a taller window (a stack ran out of it); a head with ONE line's thickness of extra ink at one edge is a head resting on that line, cut there;
a box is matched to a stack's heads in order, or, where more boxes than heads stand on it, by the head it stands on; one box alone on a stack of two is never answered."""
import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEK')
from var2 import *
if __name__=='__main__':
    n=sys.argv[1]; out=[]
    for pub,pg,D,gray,ctx,jobs,heads in setup(n):
        t0=time.time(); B=lg._page_binary(gray)==0; lt=own.thick(B); ps=D.ps.get('page/%d'%pg,{}); HH={k:(v['height_sp']['median'] if v.get('height_sp') else None) for k,v in ps.items()}; hb=HH.get('black') or 1.25
        nb=[h for h in heads if h['subject'] not in D.notn]
        for h in jobs:
            x=T.get((pub,h['subject']))
            r0,c0=read(ctx,h); row=dict(pub=pub,pg=pg,s=h['subject'],box=h['box'],cls=h['cls'],where=x and x['where'],t=x and x['t'],truth=x and x['truth'],his=x and x['his'],ours=x and x['h']['pos'],flag=x and x['flag'],own=D.own.get(h['subject']),base=(r0['pos'],r0['reason']),cap=c0,bs=r0.get('box_source'),lt=lt,HH=HH,notn=h['subject'] in D.notn); out.append(row)
            if not c0: continue
            sp=c0['sp']; sg=c0['sign']; bd=own.body(B,h['box'],sp,lt,reach=3.6); row['sp']=sp
            if bd is None: row['cnt']=(None,'no round ink'); continue
            hol=holes(B,bd); hh=(HH.get('half') or hb+.12) if hol>.06 else hb; row.update(hol=hol,hh=hh,body={a:bd[a] for a in('e','h','w','mid','cen','area')})
            k,why=count(bd,sp,hh,lt); e=bd['e']; cy=(h['box'][1]+h['box'][3])/2
            if why=='one head and a line' and abs(bd['h']-hh-lt/sp)<=lt/2/sp:
                L=[(s_,lg.staff_side_line_on_ink(gray,e,s_,sp)) for s_ in(sg,-sg)]; L=[(s_,l) for s_,l in L if l['ok']]
                if len(L)==1:
                    s_,l=L[0]; a,b=l['rows']; e2=(e[0],e[1],e[2],float(a)) if s_<0 else (e[0],float(b+1),e[2],e[3])
                    if abs((e2[3]-e2[1])/sp-hh)<=1.5*lt/2/sp: k,why,e=1,'one, its %s line cut off'%('staff-side' if s_==sg else 'far'),e2
            row['cnt']=(k,why); tw=[]
            for q in sorted(nb,key=lambda q:q['box'][1]+q['box'][3]):
                b=q['box']; qx,qy=(b[0]+b[2])/2,(b[1]+b[3])/2
                if e[0]-2<=qx<=e[2]+2 and e[1]<=qy<=e[3]:
                    if tw and qy-tw[-1][0]<.5*sp: tw[-1][1].append(q['subject'])
                    else: tw.append((qy,[q['subject']]))
            row['nbox']=len(tw); idx=[i for i,(y,ss) in enumerate(tw) if h['subject'] in ss]; row['idx']=idx[0] if idx else None; row['mates']=tw
            if k is None: continue
            st=0 if k==1 else (bd['h']-hh)*sp/(k-1); C=[e[1]+hh*sp/2+i*st for i in range(k)]; near=min(range(k),key=lambda i:abs(C[i]-cy))
            if k==1: i=0
            elif not idx or row['nbox']<k: i=None
            elif row['nbox']==k: i=idx[0]
            else: i=near if abs(C[near]-cy)<=.25*sp else None
            row['off']=[(c-cy)/sp for c in C]
            if i is None: row['cnt']=(k,why+', boxes do not tell which'); continue
            y=(e[0],C[i]-hh*sp/2,e[2],C[i]+hh*sp/2) if k>1 else e; row['y']=y
            fell=not (c0['ink'] or {}).get('ok'); fn=lambda g,b,s2,ex,sg2,o,hd,y=y: dict(o,ok=True,box=y,why=None)
            a=read(ctx,h,fn)[0]; row['V box']=(a['pos'],a['reason'],fell)
            a=read(ctx,dict(h,box=y),fn)[0]; row['V ink']=(a['pos'],a['reason'],fell)
        print(n,pg,len(out),round(time.time()-t0),'s',flush=True); pickle.dump(out,open(S+'probeEK/v3.%s.pkl'%n,'wb'))
