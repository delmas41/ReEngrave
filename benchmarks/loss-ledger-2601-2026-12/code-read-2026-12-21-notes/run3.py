import sys;sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221')
import census3 as C,ast,collections,json
T,rows,helpers,PC,GC=C.analyze(C.files_in(sys.argv[1:]))
print("HELPERS",helpers)
out=[]
for r in rows:
    if r['hp']: continue
    for nm in r['names']: out.append((nm,r['verdict'],r['f'],r['l'],r['fn'],r['default'],r['gate'],r['expr']))
out.sort()
for o in out: print("\t".join(map(str,o)))
