import json,pickle,collections,sys,glob; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
import numpy as np
S='/private/tmp/claude-501/s/856574397030/scratchpad/probeEI/'
from r5 import C
L,HD=pickle.load(open(S+'r4.keep.pkl','rb'))
G=collections.defaultdict(list)
for f in glob.glob(S+'ink.*.json'):
    for o in json.load(open(f)):
        m=HD[o['a']][o['i']]; G[(C[o['a']]['pl'][:3],'right' if m['his']==m['pos'] else 'lost')].append((o,C[o['a']]['where'],m))
keys=sorted({k for v in G.values() for o,*_ in v for k in o if k.startswith('k_')}|{'none'})
for g,v in sorted(G.items()): print(g,len(v),{k:round(float(np.mean([o.get(k,0)/max(1,o['ink']) for o,*_ in v])),2) for k in keys}, 'no ledger claim',sum(not o.get('k_ledger',o.get('k_ledger_line',0)) for o,*_ in v))
for g,v in G.items():
    if g[1]=='lost':
        for o,w,m in v: print(g[0],w,m['pos'],m['his'],{k:round(o.get(k,0)/max(1,o['ink']),2) for k in keys if o.get(k)})
