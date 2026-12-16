import json,sys,collections,statistics
sys.path.insert(0,'.')
import analyse
rows=[]
for n in ('mahler','brahms','beet'):
    d=json.load(open(n+'.json'))
    for k,v in d['staves'].items():
        iv=(v['ver'].get('instrument') or {}).get('value'); nm=iv.get('name') if isinstance(iv,dict) else None
        ks=v['ver'].get('key_signature') or {}
        if nm=='Clarinet' and ks.get('reason')=='markers' and ks.get('value') in(1,-1):
            p,s,i=map(int,k.split('/')[1:]); f=analyse.feat(n,p,s,i)
            if not f['markers']: continue
            # real signature = leftmost marker
            ms=sorted([m for m in f['markers'] if 'bbox' in m],key=lambda m:m['bbox'][0])
            if not ms: continue
            m=ms[0]; rows.append((n,p,s,i,m.get('gap_clef_sp'),m.get('v_out_sp'),m.get('step'),m.get('slot1_step'),m.get('touch_head'),m['cls'],ks.get('value'),len(ms)))
json.dump(rows,open('ctl_rows.json','w'))
print(len(rows), collections.Counter(r[0] for r in rows))
import numpy as np
g=[r[4] for r in rows]; print('gap_clef min/med/max',min(g),statistics.median(g),max(g)); 
dv=[abs((r[6] or 0)-(r[7] or 0)) for r in rows if r[7] is not None]; print('|step-slot1| min/med/max',min(dv),statistics.median(dv),max(dv))
print('v_out max',max(r[5] for r in rows)); print('touch',collections.Counter(r[8] for r in rows)); print('cls',collections.Counter(r[9] for r in rows))
# how many of controls have gap>3, or |step-slot1|>1.5
print('gap>3',[r for r in rows if r[4]>3][:5]); print('off-step>1.5',[r[:9] for r in rows if r[7] is not None and abs((r[6] or 0)-r[7])>1.5][:8], sum(1 for r in rows if r[7] is not None and abs((r[6] or 0)-r[7])>1.5))
