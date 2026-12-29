import mmap,re,collections,json,sys
S='/private/tmp/claude-501/s/939606582134/scratchpad/'
F={('bra',p):S+'ledger-1227/mini/bra.p%d.unset.mini-record.json'%p for p in(1,4)}
F.update({('bra',p):S+'ledger-1228/night/bra.p%d.mini-record.json'%p for p in(14,19,25)})
F.update({('lit',p):S+'ledger-1227/mini/lit.p%d.unset.mini-record.json'%p for p in(1,2,3,5,7,8,9)})
out={}
import os
F[('bra',14)]=S+'r5/dbg/p14a/bra.p14.unset.mini-record.json'
for (pl,p),f in F.items():
    if not os.path.exists(f): continue
    fh=open(f,'rb'); m=mmap.mmap(fh.fileno(),0,access=mmap.ACCESS_READ)
    C=collections.Counter(); L=[]
    for x in re.finditer(rb'"subject": "(glyph|cell|ink)[^"]*?/%d/[^"]*", "quantity": "([a-z_]+)", "outcome": "([a-z_]+)", "value": (.{1,80}?), "decider": "([^"]*)", "reason": "([^"]*)"'%p,m):
        s=x.group(0).split(b'"')[3].decode()
        if s.split('/')[1]!=str(p): continue
        q,o,v,r=[x.group(i).decode() for i in(2,3,4,6)]
        C[(q,o,v[:14],r)]+=1
        if 'claim' in r: L.append((s,q,o,v,r))
    out['%s.p%d'%(pl,p)]={'n':[[list(k),c] for k,c in C.items()],'claims':L}
    print(pl,p,sum(C.values()),flush=True)
json.dump(out,open(S+'l2717/refusals.json','w'))
