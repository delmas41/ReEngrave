import ast,os,sys,re
base='tools/omr'
mods={f[:-3] for f in os.listdir(base) if f.endswith('.py')}
direct=set(l.split('\t')[2] for l in open('/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221/imports.tsv'))
def deps(m):
    p=f'{base}/{m}.py'
    t=ast.parse(open(p).read());out=set()
    for n in ast.walk(t):
        if isinstance(n,ast.ImportFrom):
            if n.level==1 and n.module and n.module.split('.')[0] in mods: out.add(n.module.split('.')[0])
            elif n.level==1 and not n.module:
                for a in n.names:
                    if a.name in mods: out.add(a.name)
            elif n.module and n.module.startswith('tools.omr.') and n.module.split('.')[2] in mods and n.module.count('.')==2: out.add(n.module.split('.')[2])
            elif n.module=='tools.omr':
                for a in n.names:
                    if a.name in mods: out.add(a.name)
        elif isinstance(n,ast.Import):
            for a in n.names:
                s=a.name.split('.')
                if s[:2]==['tools','omr'] and len(s)==3 and s[2] in mods: out.add(s[2])
    return out
seen=set();stack=list(direct)
while stack:
    m=stack.pop()
    if m in seen or m not in mods: continue
    seen.add(m);stack+=list(deps(m))
print("direct",len(direct));print("closure",len(seen))
open('/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221/direct.txt','w').write("\n".join(sorted(direct)))
open('/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221/closure.txt','w').write("\n".join(sorted(seen)))
