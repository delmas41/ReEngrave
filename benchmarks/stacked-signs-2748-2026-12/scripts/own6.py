"""the reader fed only with OUR heads and OUR places (nothing of his): every page of today's six reads; answered pages judged by his truth, the others by the print"""
import os; os.environ.pop('HELD',None)
import read4; from read4 import *
import prof3 as PF, prof2, pop
O=pickle.load(open(S+'own.pkl','rb')); CLo=dict(pickle.load(open(S+'cl.pkl','rb'))); CLo.update(pickle.load(open(S+'cl_o.pkl','rb')))
OPT['rim']=True; M0=pickle.load(open(S+'mod.pkl','rb')); 
truth={}
for n in C:
    if n['mark']: truth[(n['pub'],n['mark'])]=n
def population(pages):
    out=[]
    ST='CDEFGAB'
    def dia(p):
        import re; m=re.match(r'([A-G])[#bnx]*(-?\d+)$',str(p)); return ST.index(m.group(1))+7*int(m.group(2)) if m else None
    for k,pg in pages:
        d=O[(k,pg)]; ink,_=pop.img(k,pg); g=collections.defaultdict(list)
        pop.P[(k,pg)]=dict(boxes=d['box'],written={s for s,v in d['ver'].items() if any(q=='pitch' and o=='decided' for q,o,_,_ in v) and not any(q=='notehead_is_not_a_notehead' and str(val)=='True' for q,o,val,_ in v)},ver={},lines=d['lines'])
        for s in pop.P[(k,pg)]['written']:
            if s not in d['box'] or not str(d['box'][s][0]).startswith('notehead'): continue
            p=list(map(int,s.split('/')[1:]))
            own=[v for q,o,v,_ in d['ver'][s] if q=='glyph_owner' and o=='decided']
            if own and own[-1] and own[-1]!='staff/%d/%d/%d'%tuple(p[:3]): continue
            np_=[v for q,o,v,_ in d['ver'][s] if q=='notehead_position' and o=='decided' and v is not None]
            pos=np_[-1] if np_ else d['pos'].get((s,'notehead_staff_position_ink'),d['pos'].get((s,'notehead_staff_position')))
            Ls=CLo.get((k,)+tuple(p[:4])) 
            if pos is None or not Ls: continue
            pos=int(round(float(pos))); b=d['box'][s][1]; x=(b[0]+b[2])/2; sp0=(Ls[-1]-Ls[0])/4; ll=pop.H.local_lines(ink,Ls,sp0,x); sp=(ll[-1]-ll[0])/4
            acc=[(v,r) for q,o,v,r in d['ver'][s] if q=='accidental' and o=='decided']; pit=[v for q,o,v,_ in d['ver'][s] if q=='pitch' and o=='decided']
            n=dict(pub=k,page=pg,sys=p[1],staff=p[2],cell=p[3],ins='st%d/%d'%(p[1],p[2]),bar='c%d'%p[3],mark=s,box=b,x=x,y=ll[0]+pos*sp/2,sp=sp,place=pos,acc=acc[-1] if acc else None,accs=acc,pitch=pit[-1] if pit else None,his=dict(pitch=str(pit[-1]) if pit else '?'))
            g[tuple(p[:4])].append(n)
        SC=collections.defaultdict(collections.Counter)
        for key,ns in g.items():
            for n in ns:
                if dia(n['pitch']) is not None: SC[key[1:3]][dia(n['pitch'])+n['place']]+=1
        for key,ns in g.items():
            # the place OUR final pitch names (the clef's offset is the one most heads of the bar agree on)
            c=collections.Counter(dia(n['pitch'])+n['place'] for n in ns if dia(n['pitch']) is not None)
            if c and len(c)>1 and c.most_common(2)[0][1]==c.most_common(2)[1][1] or len(ns)<3: c=SC[key[1:3]]
            if c:
                off=c.most_common(1)[0][0]
                for n in ns:
                    q=dia(n['pitch'])
                    if q is not None and off-q!=n['place'] and abs(off-q-n['place'])<=2: n['y']+=(off-q-n['place'])*n['sp']/2; n['place']=off-q; n['moved']=True
            ns.sort(key=lambda n:n['x'])
            # one head per place: twin boxes of one head
            keep=[]
            for n in ns:
                if any(abs(m['x']-n['x'])<.5*n['sp'] and m['place']==n['place'] for m in keep): continue
                keep.append(n)
            cols=[]
            for n in keep:
                if cols and n['x']-cols[-1][0]['x']<1.35*n['sp']: cols[-1].append(n)
                else: cols.append([n])
            for c in cols:
                for n in c: n['mates']=c; n['n']=len(c); n['lx']=min(m['box'][0] for m in c); n['group']=key; n['printed']=None; n['status']='?'
                out+=c
    return out
def run(pages,ac=6,mg=2):
    pp=population(pages); PRn={i:PF.prof3(n) for i,n in enumerate(pp)}
    import read6; read6.tag_rests(pp,PRn,{k:O[k]['box'] for k in pages}); read3.C=pp; read3.PR=PRn; 
    M={(k,pg):M0.get((k,pg)) or M0[(k,{'bra':14,'lit':5}[k])] for k,pg in pages}
    ans,dbg=read3.read_all(M,ac,mg,read6.cand6); return pp,ans,dbg
if __name__=='__main__':
    A=[k for k in O if k in M0]; U=[k for k in O if k not in M0 and k!=('lit',0)]
    pp,ans,dbg=run(A); T=collections.Counter(); rows=[]
    for i,n in enumerate(pp):
        t=truth.get((n['pub'],n['mark']))
        if t is None: T[(n['pub'],'no truth note tied','read' if ans[i] else 'silent')]+=1; continue
        samep=t['place']==n['place']; g=ans[i]
        if not g: v='silent'
        elif t['printed']: v='reads' if g==t['printed'] else 'WRONG'
        else: v='samespell' if g==t['spell'] else 'INVENTS'
        T[(n['pub'],'18' if is18(t) else t['status'],'printed' if t['printed'] else 'none',v,'' if samep else 'OTHER PLACE')]+=1
        if v in('WRONG','INVENTS') or (t['status']=='lost' and v=='reads') : rows.append((n['pub'],n['page'],t['ins'],t['bar'],t['t'],t['his']['pitch'],'wrote',t['written'],'printed',t['printed'],'read',g,v,'18' if is18(t) else '',t['status'], 'acconly' if t['acconly'] else ''))
    for a in sorted(T.items(),key=str): print(*a)
    for r in rows: print(*r)
    pickle.dump((pp,ans,dbg),open(S+'own6A.pkl','wb'))
    pp,ans,dbg=run(U); pickle.dump((pp,ans,dbg),open(S+'own6U.pkl','wb'))
