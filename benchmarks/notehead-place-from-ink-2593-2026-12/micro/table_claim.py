# the judged table with the PIPELINE's own arc claims (traces from the r8 ON gathered record), as the gather reads
import sys, runpy, json, os, numpy as np
sys.path.insert(0,'.'); sys.path.insert(0,'benchmarks/notehead-place-from-ink-2593-2026-12/micro')
from tools.omr.staged import head_place_ink as H2
R='/private/tmp/claude-501/s/939606582134/scratchpad/read2593r8/on/%s.on.gathered.record.json'
TR={}
for pl in ('litolff','brahms'):
    if not os.path.exists(R%pl): continue
    for o in json.load(open(R%pl))['record']['observations']:
        if o.get('quantity')=='system_arc' and (o.get('detail') or {}).get('trace'):
            pg=int(o['subject'].split('/')[1]); TR.setdefault((pl,pg),[]).extend(o['detail']['trace'])
import core
CUR={}
_ink=core.ink
def ink(plate,page):
    I=_ink(plate,page)
    if id(I) not in CUR:
        m=np.zeros(I.shape,bool)
        for x,a,b in TR.get((plate,page),()):
            if 0<=x<I.shape[1] and b>=a: m[max(0,a):min(I.shape[0],b+1),x]=True
        CUR[id(I)]=m if m.any() else None
    return I
core.ink=ink
orig=H2.head_place
def hp(I,*a,**k):
    if k.get('claimed') is None: k['claimed']=CUR.get(id(I))
    return orig(I,*a,**k)
H2.head_place=hp
sys.argv=['table.py','-v']
runpy.run_path('benchmarks/notehead-place-from-ink-2593-2026-12/micro/table.py', run_name='__main__')
