import ast,os,json,re,collections
S='/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221'
F=json.load(open(S+'/F.json'));R=json.load(open(S+'/res.json'))
KW=['PAGE_','_INK','_BY_INK','HEAD_','STEM','BEAM','ARC','DOT','CLEF','KEY','METER','OWNER','LEDGER','ACCIDENTAL','HOLLOW','REST','CLAIM']
sel={n for n,v in R.items() if v=='ON' and any(k in n for k in KW)}
print("ON flags matching keywords:",len(sel),"of ON",sum(1 for v in R.values() if v=='ON'))
# predicate registry
pred={}   # (file,fn)->set(flags)
for n in sel:
    for v,f,l,fn,note in F[n]:
        if fn.startswith('<'): continue
        pred.setdefault((f.replace('tools/omr/staged/',''),fn),set()).add(n)
files=[]
for d,_,fs in os.walk('tools/omr/staged'):
    if '__pycache__' in d: continue
    files+=[os.path.join(d,f) for f in fs if f.endswith('.py')]
trees={f:ast.parse(open(f).read()) for f in files}
def rel(f): return f.replace('tools/omr/staged/','')
# map module basename -> relpath
modpath={os.path.basename(f)[:-3]:rel(f) for f in files}
sites=collections.defaultdict(list)
for f,t in trees.items():
    parents={}
    for n in ast.walk(t):
        for c in ast.iter_child_nodes(n): parents[c]=n
    alias={};direct={}
    for n in ast.walk(t):
        if isinstance(n,ast.ImportFrom):
            for a in n.names:
                if a.name in modpath: alias[a.asname or a.name]=modpath[a.name]
                if n.module:
                    mp=modpath.get(n.module.split('.')[-1])
                    if mp and (mp,a.name) in pred: direct[a.asname or a.name]=(mp,a.name)
        elif isinstance(n,ast.Import):
            for a in n.names:
                b=a.name.split('.')[-1]
                if b in modpath: alias[a.asname or b]=modpath[b]
    for n in ast.walk(t):
        if not isinstance(n,ast.Call): continue
        key=None
        if isinstance(n.func,ast.Name):
            if n.func.id in direct: key=direct[n.func.id]
            elif (rel(f),n.func.id) in pred: key=(rel(f),n.func.id)
        elif isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id in alias:
            k=(alias[n.func.value.id],n.func.attr)
            if k in pred: key=k
        if not key: continue
        # skip the predicate's own definition? (calls inside other predicates are gates)
        # find enclosing statement chain
        c=n;kind='other';info={}
        enclosing_fn=None
        while c in parents:
            p=parents[c]
            if isinstance(p,(ast.FunctionDef,ast.AsyncFunctionDef)) and enclosing_fn is None: enclosing_fn=p
            if isinstance(p,ast.If) and c is p.test or (isinstance(p,ast.If) and any(c is x for x in ast.walk(p.test))):
                neg=isinstance(p.test,ast.UnaryOp) and isinstance(p.test.op,ast.Not)
                def span(stmts): return (stmts[-1].end_lineno-stmts[0].lineno+1) if stmts else 0
                body=span(p.body);orelse=span(p.orelse)
                bare=lambda stmts: all(isinstance(s,(ast.Return,ast.Continue,ast.Pass,ast.Break)) or (isinstance(s,ast.Expr) and isinstance(s.value,ast.Constant)) for s in stmts)
                kind='if';info=dict(neg=neg,body=body,orelse=orelse,bare_body=bare(p.body),bare_else=bare(p.orelse) if p.orelse else None,ifline=p.lineno,
                    body_ends_exit=isinstance(p.body[-1],(ast.Return,ast.Continue,ast.Raise,ast.Break)))
                # fall-through code after the if in the same block
                par=parents[p]
                for fld in ('body','orelse','finalbody'):
                    blk=getattr(par,fld,None)
                    if isinstance(blk,list) and p in blk:
                        idx=blk.index(p);rest=blk[idx+1:]
                        info['after']=span(rest)
                        # names called in else / fallthrough
                break
            if isinstance(p,ast.IfExp):
                kind='ternary';break
            if isinstance(p,ast.stmt) and not isinstance(p,(ast.If,)):
                if isinstance(p,ast.Return): kind='return'
                break
            c=p
        sites[key].append((rel(f),n.lineno,kind,info))
json.dump({'|'.join(k):v for k,v in sites.items()},open(S+'/sites.json','w'))
print(len(sites),"predicates with sites;",sum(len(v) for v in sites.values()),"sites")
