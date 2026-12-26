import ast,os,json,collections
S='/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221'
F=json.load(open(S+'/F.json'));R=json.load(open(S+'/res.json'));sites=json.load(open(S+'/sites.json'))
KW=['PAGE_','_INK','_BY_INK','HEAD_','STEM','BEAM','ARC','DOT','CLEF','KEY','METER','OWNER','LEDGER','ACCIDENTAL','HOLLOW','REST','CLAIM']
sel=sorted(n for n,v in R.items() if v=='ON' and any(k in n for k in KW))
trees={}
def tree(f):
    p='tools/omr/staged/'+f
    if p not in trees: trees[p]=(ast.parse(open(p).read()),)
    return trees[p][0]
BUILT={'len','range','int','float','str','list','dict','set','tuple','min','max','abs','sorted','sum','any','all','enumerate','zip','round','isinstance','getattr','bool','append','get','items','keys','values','extend','add','update','setdefault','sqrt','log','format','join','strip','lower','startswith','endswith','copy','pop','index','count','reversed','map','filter','float','repr','hasattr','id','type','iter','next','deque'}
def offbranch(f,line,callline=None):
    t=tree(f)
    parents={}
    for n in ast.walk(t):
        for c in ast.iter_child_nodes(n): parents[c]=n
    for n in ast.walk(t):
        if isinstance(n,ast.If) and n.lineno==line:
            # polarity: find the predicate calls inside the test; parity of Not above the first call at callline
            par_neg=None
            for c in ast.walk(n.test):
                if isinstance(c,ast.Call) and (callline is None or c.lineno==callline):
                    k=0;x=c
                    while x is not n.test:
                        x=parents[x]
                        if isinstance(x,ast.UnaryOp) and isinstance(x.op,ast.Not): k+=1
                    par_neg=(k%2==1);break
            neg=bool(par_neg)
            blk=None
            p_=parents[n]
            for fld in ('body','orelse','finalbody'):
                b=getattr(p_,fld,None)
                if isinstance(b,list) and n in b: blk=b
            stmts=[]
            if not neg:
                if n.orelse: stmts=n.orelse
                elif isinstance(n.body[-1],(ast.Return,ast.Continue,ast.Raise,ast.Break)) and blk: stmts=blk[blk.index(n)+1:]
            else: stmts=n.body
            expl=(neg) or bool(n.orelse)
            return stmts,(neg,expl)
    return [],None
out={}
for k,v in sites.items():
    fpath,fn=k.split('|')
    for n in sel:
        for vv,ff,l,fnn,note in F[n]:
            if ff.replace('tools/omr/staged/','')==fpath and fnn==fn:
                for (f,line,kind,info) in v:
                    if kind!='if': out.setdefault(n,[]).append((f,line,kind,0,[]));continue
                    stmts,nx=offbranch(f,info['ifline'],line);neg,expl=(nx if nx else (None,False))
                    calls=[]
                    for s in stmts:
                        for c in ast.walk(s):
                            if isinstance(c,ast.Call):
                                nm=c.func.id if isinstance(c.func,ast.Name) else (c.func.attr if isinstance(c.func,ast.Attribute) else '?')
                                if nm not in BUILT: calls.append(nm)
                    lines=(stmts[-1].end_lineno-stmts[0].lineno+1) if stmts else 0
                    out.setdefault(n,[]).append((f,line,'if'+('!' if neg else ''),lines,list(dict.fromkeys(calls))[:6],expl,info['ifline']))
json.dump(out,open(S+'/part3b.json','w'))
c=collections.Counter()
for n in sel:
    r=out.get(n)
    if not r: c['nosites']+=1;continue
    mx=max(x[3] for x in r)
    anycalls=any(x[4] for x in r)
    c['lines>5' if mx>5 else ('calls<=5' if anycalls and mx>0 else ('empty' if mx==0 else 'tiny'))]+=1
print(c)
