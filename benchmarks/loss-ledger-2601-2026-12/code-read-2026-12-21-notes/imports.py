import ast,os,sys,collections
base='tools/omr'
mods={os.path.basename(f)[:-3] for f in os.listdir(base) if f.endswith('.py')}
pk=set(d for d in os.listdir(base) if os.path.isdir(os.path.join(base,d)))
res=[]  # (file,line,module,name or None)
for d,_,fs in os.walk('tools/omr/staged'):
    if '__pycache__' in d: continue
    for f in fs:
        if not f.endswith('.py'): continue
        p=os.path.join(d,f)
        t=ast.parse(open(p).read())
        depth=p.count('/')-2  # staged/x.py -> package tools.omr.staged ; level1 = tools.omr.staged
        pkgparts=os.path.dirname(p).split('/')
        for n in ast.walk(t):
            if isinstance(n,ast.ImportFrom):
                if n.level:
                    parts=pkgparts[:len(pkgparts)-(n.level-1)]
                    full=parts+(n.module.split('.') if n.module else [])
                else: full=(n.module or '').split('.')
                fs_=full
                # tools.omr.<mod>
                if fs_[:2]==['tools','omr'] and len(fs_)>=3 and fs_[2] in mods and (len(fs_)==3):
                    for a in n.names: res.append((p,n.lineno,fs_[2],a.name))
                elif fs_[:2]==['tools','omr'] and len(fs_)==2:
                    for a in n.names:
                        if a.name in mods: res.append((p,n.lineno,a.name,None))
            elif isinstance(n,ast.Import):
                for a in n.names:
                    s=a.name.split('.')
                    if s[:2]==['tools','omr'] and len(s)==3 and s[2] in mods: res.append((p,n.lineno,s[2],None))
for r in sorted(res): print("\t".join(map(str,r)))
