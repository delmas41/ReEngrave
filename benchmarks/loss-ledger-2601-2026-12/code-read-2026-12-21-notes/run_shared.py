import sys;sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221')
import census3 as C
S='/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221/'
which=sys.argv[1]
mods=[l.strip() for l in open(S+which+'.txt') if l.strip()]
skip={'transcribe','export','contextual'}
use=[f'tools/omr/{m}.py' for m in mods if m not in skip]
T,rows,helpers,PC,GC=C.analyze(use)
names={}
for r in rows:
    if r['hp']: continue
    for n in r['names']:
        names.setdefault(n,[]).append((r['verdict'],r['f'],r['l'],r['fn'],r['default']))
print(which,len(use),"files; helpers",helpers)
for n in sorted(names):
    if n.startswith('OMR_') or n.startswith('?'): 
        for v in names[n]: print(n,*v)
