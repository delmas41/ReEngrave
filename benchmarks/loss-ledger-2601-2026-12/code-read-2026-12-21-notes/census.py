import ast,sys,os,re,json,glob
def run(files):
    out=[]
    for f in files:
        src=open(f).read()
        try: tree=ast.parse(src)
        except Exception as e: print("PARSEFAIL",f,e); continue
        lines=src.splitlines()
        consts={}
        for n in ast.walk(tree):
            if isinstance(n,ast.Assign) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str) and n.value.value.startswith("OMR_"):
                for t in n.targets:
                    if isinstance(t,ast.Name): consts[t.id]=n.value.value
        for n in ast.walk(tree):
            name=None;default=None;kind=None
            if isinstance(n,ast.Call):
                fn=ast.unparse(n.func)
                if fn in("os.environ.get","os.getenv","environ.get") and n.args:
                    a=n.args[0]
                    if isinstance(a,ast.Constant): name=a.value
                    elif isinstance(a,ast.Name): name=consts.get(a.id,"?"+a.id)
                    else: name="?"+ast.unparse(a)
                    default=ast.unparse(n.args[1]) if len(n.args)>1 else "None"
                    kind="get"
            elif isinstance(n,ast.Subscript) and ast.unparse(n.value) in("os.environ","environ"):
                a=n.slice
                if isinstance(a,ast.Constant): name=a.value
                elif isinstance(a,ast.Name): name=consts.get(a.id,"?"+a.id)
                kind="sub";default="KeyError"
            if name is None: continue
            out.append((f,n.lineno,name,default,kind,lines[n.lineno-1].strip()))
    return out
if __name__=="__main__":
    files=sys.argv[1:]
    for r in run(files): print("\t".join(map(str,r)))
