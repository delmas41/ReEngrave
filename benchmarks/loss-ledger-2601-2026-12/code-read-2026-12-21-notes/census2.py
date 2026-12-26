import ast,sys,os,glob,collections,copy
def files_in(paths):
    r=[]
    for p in paths:
        if os.path.isdir(p):
            for d,_,fs in os.walk(p):
                if '/tests' in d or '__pycache__' in d: continue
                r+= [os.path.join(d,f) for f in fs if f.endswith('.py')]
        else: r.append(p)
    return sorted(r)
def parse(files):
    T={}
    for f in files:
        try: T[f]=ast.parse(open(f).read())
        except Exception as e: print("PARSEFAIL",f,e)
    return T
def consts_of(T):
    C={}
    for f,t in T.items():
        for n in ast.walk(t):
            if isinstance(n,ast.Assign) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str) and n.value.value.startswith("OMR_"):
                for tg in n.targets:
                    if isinstance(tg,ast.Name): C.setdefault(tg.id,set()).add(n.value.value)
    return C
def isenv(n):
    fn=ast.unparse(n.func)
    return fn in("os.environ.get","os.getenv","environ.get")
class Rep(ast.NodeTransformer):
    def __init__(s,target,default): s.t=target;s.d=default
    def visit_Call(s,n):
        if n is s.t: return ast.copy_location(ast.Constant(s.d),n)
        return s.generic_visit(n)
def classify(node,parents,call,default):
    # climb to the largest expression that is a Compare/Not/BoolOp/ Call chain containing call, within the return/if statement
    cur=call;best=None
    while cur in parents:
        p=parents[cur]
        if isinstance(p,(ast.Compare,ast.BoolOp,ast.UnaryOp)): best=p
        if isinstance(p,(ast.Return,ast.If,ast.Assign,ast.stmt)): break
        cur=p
    return best
def analyze(files):
    T=parse(files);C=consts_of(T)
    rows=[];helpers={}
    for f,t in T.items():
        parents={}
        for n in ast.walk(t):
            for c in ast.iter_child_nodes(n): parents[c]=n
        fdefs=[n for n in ast.walk(t) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
        def enclosing(n):
            c=n
            while c in parents:
                c=parents[c]
                if isinstance(c,(ast.FunctionDef,ast.AsyncFunctionDef)): return c
            return None
        for n in ast.walk(t):
            if isinstance(n,ast.Subscript) and ast.unparse(n.value) in("os.environ","environ"):
                if isinstance(n.ctx,ast.Load):
                    a=n.slice
                    nm=a.value if isinstance(a,ast.Constant) else ast.unparse(a)
                    rows.append(dict(f=f,l=n.lineno,names=[nm],kind='subscript-load',default='KeyError',verdict='REQUIRED',expr=ast.unparse(n)))
                continue
            if not(isinstance(n,ast.Call) and isenv(n) and n.args): continue
            a=n.args[0]
            d=n.args[1] if len(n.args)>1 else ast.Constant(None)
            dv=d.value if isinstance(d,ast.Constant) else None
            names=None
            if isinstance(a,ast.Constant): names=[a.value]
            elif isinstance(a,ast.Name):
                fn=enclosing(n)
                if fn and a.id in [x.arg for x in fn.args.args]:
                    helpers[(fn.name)] =(f,fn.lineno,[x.arg for x in fn.args.args].index(a.id))
                    names=['<param %s of %s>'%(a.id,fn.name)]
                else: names=sorted(C.get(a.id,['?'+a.id]))
            elif isinstance(a,ast.Attribute): names=sorted(C.get(a.attr,['?'+ast.unparse(a)]))
            else: names=['?'+ast.unparse(a)]
            best=classify(None,parents,n,dv)
            verdict='?'
            expr=ast.unparse(best) if best is not None else ast.unparse(parents.get(n,n))
            if best is not None and isinstance(d,ast.Constant):
                try:
                    tr=Rep(n,dv); b=tr.visit(copy.deepcopy(best)) if False else None
                except Exception: pass
            # evaluate
            try:
                src=ast.unparse(best if best is not None else n)
                # replace the exact call text
                ctext=ast.unparse(n)
                src2=src.replace(ctext,repr(dv))
                ns={}
                # other calls in src2 (e.g. enabled()) -> unevaluable
                tree2=ast.parse(src2,mode='eval')
                other=[x for x in ast.walk(tree2) if isinstance(x,ast.Call) and ast.unparse(x.func) not in('.strip','')]
                strip_only=all(isinstance(x.func,ast.Attribute) and x.func.attr in('strip','lower') for x in other)
                if best is None:
                    verdict='RAW(default=%r)'%(dv,)
                elif strip_only:
                    verdict='ON' if eval(compile(tree2,'x','eval'),{},{}) else 'OFF'
                else: verdict='COMPOSITE'
            except Exception as e: verdict='?eval'
            rows.append(dict(f=f,l=n.lineno,names=names,kind='get',default=repr(dv),verdict=verdict,expr=expr[:160]))
    return rows,helpers,T,C
if __name__=="__main__":
    rows,helpers,T,C=analyze(files_in(sys.argv[1:]))
    for r in rows: print("\t".join([r['f'],str(r['l']),",".join(r['names']),r['kind'],r['default'],r['verdict'],r['expr']]))
    print("HELPERS",helpers,file=sys.stderr)
