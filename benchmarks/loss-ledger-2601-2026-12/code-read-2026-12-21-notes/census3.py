import ast,sys,os,collections
def files_in(paths):
    r=[]
    for p in paths:
        if os.path.isdir(p):
            for d,_,fs in os.walk(p):
                if '/tests' in d or '__pycache__' in d: continue
                r+= [os.path.join(d,f) for f in fs if f.endswith('.py')]
        else: r.append(p)
    return sorted(r)
def lit(n):
    try: return ast.literal_eval(n)
    except Exception: return None
def analyze(files):
    T={}
    for f in files:
        try: T[f]=ast.parse(open(f).read())
        except Exception as e: print("PARSEFAIL",f,e,file=sys.stderr)
    PC={};GC=collections.defaultdict(set);VC={}
    for f,t in T.items():
        PC[f]={};VC[f]={}
        for n in t.body:
            if isinstance(n,ast.Assign):
                v=lit(n.value)
                for tg in n.targets:
                    if isinstance(tg,ast.Name):
                        if isinstance(v,str) and v.startswith("OMR_"): PC[f][tg.id]=v;GC[tg.id].add(v)
                        elif isinstance(v,(tuple,list,set,frozenset)): VC[f][tg.id]=v
                    # frozenset(...) etc
                if isinstance(n.value,ast.Call) and ast.unparse(n.value.func) in('frozenset','set','tuple'):
                    v=lit(n.value.args[0]) if n.value.args else ()
                    for tg in n.targets:
                        if isinstance(tg,ast.Name) and v is not None: VC[f][tg.id]=v
    rows=[];helpers=[]
    for f,t in T.items():
        parents={}
        for n in ast.walk(t):
            for c in ast.iter_child_nodes(n): parents[c]=n
        def enclosing(n):
            c=n
            while c in parents:
                c=parents[c]
                if isinstance(c,(ast.FunctionDef,ast.AsyncFunctionDef)): return c
        def res(a,fn):
            if isinstance(a,ast.Constant): return [a.value],None
            if isinstance(a,ast.Name):
                if fn and a.id in [x.arg for x in fn.args.args]: return None,(fn.name,[x.arg for x in fn.args.args].index(a.id))
                if a.id in PC[f]: return [PC[f][a.id]],None
                return sorted(GC.get(a.id,['?'+a.id])),None
            if isinstance(a,ast.Attribute): return sorted(GC.get(a.attr,['?'+ast.unparse(a)])),None
            return ['?'+ast.unparse(a)],None
        for n in ast.walk(t):
            if not(isinstance(n,ast.Call) and ast.unparse(n.func) in("os.environ.get","os.getenv","environ.get") and n.args): continue
            fn=enclosing(n)
            names,hp=res(n.args[0],fn)
            d=n.args[1] if len(n.args)>1 else ast.Constant(None)
            dv=d.value if isinstance(d,ast.Constant) else None
            # smallest Compare containing n
            c=n;cmp=None
            while c in parents:
                c=parents[c]
                if isinstance(c,ast.Compare): cmp=c;break
                if isinstance(c,ast.stmt): break
            verdict='RAW'
            gate=''
            if cmp is not None:
                src=ast.unparse(cmp).replace(ast.unparse(n),repr(dv))
                try:
                    tr=ast.parse(src,mode='eval')
                    ns=dict(VC[f]);ns.update({k:v for k,v in {}.items()})
                    verdict='ON' if eval(compile(tr,'x','eval'),{},ns) else 'OFF'
                except Exception as e: verdict='?eval'
                # gate: BoolOp parent?
                p=parents.get(cmp)
                if isinstance(p,ast.BoolOp):
                    gate=ast.unparse(p)[:140]
            rr=dict(f=f,l=n.lineno,fn=fn.name if fn else '<module>',names=names,hp=hp,default=repr(dv),verdict=verdict,gate=gate,expr=ast.unparse(cmp if cmp is not None else parents.get(n,n))[:130])
            rows.append(rr)
            if hp: helpers.append((hp[0],f,fn.lineno,hp[1],verdict))
    return T,rows,helpers,PC,GC
