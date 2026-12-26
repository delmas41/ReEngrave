import sys;sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221')
import census3 as C,ast
files=C.files_in(['tools/omr/staged'])
T,rows,helpers,PC,GC=C.analyze(files)
hmap={}
for name,f,l,idx,v in helpers: hmap.setdefault((f,name),(l,idx,v))
for f,t in T.items():
    mods=[(k) for k in hmap if k[0]==f]
    for n in ast.walk(t):
        if isinstance(n,ast.Call):
            nm=n.func.id if isinstance(n.func,ast.Name) else (n.func.attr if isinstance(n.func,ast.Attribute) else None)
            for (hf,hn),(hl,idx,v) in hmap.items():
                if nm==hn and hf==f and len(n.args)>idx:
                    a=n.args[idx]
                    val=a.value if isinstance(a,ast.Constant) else (PC[f].get(a.id) if isinstance(a,ast.Name) else ast.unparse(a))
                    print(f,n.lineno,hn,hl,val,v)
