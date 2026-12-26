import json
a=json.load(open('ana.json')); rows=json.load(open('ends.json'))
src=open('ana.py').read(); exec("def columns"+src.split("def columns")[1].split("\n\n\nout = []")[0])
key=lambda r:(r['plate'],r['page'],r['ordinal'],r['side'])
amap={key(r):r for r in a}
res=[]
for r in rows:
    A=amap.get(key(r))
    if not A: continue
    A['d_past']=A['d_short']=A['gap_sp']=None; A['noinkP']=None
    sp=r['sp']; cols=columns(r['staff_events'],sp); dr=1 if r['side']=='right' else -1; tx=r['tip'][0]
    passed=[i for i,c in enumerate(cols) if (c['cx']-tx)*dr<=0]
    if passed:
        p=max(passed) if dr==1 else min(passed); q=p+dr
        oe=cols[p]['ink'][2] if dr==1 else cols[p]['ink'][0]
        A['d_past']=(tx-oe)*dr/sp; A['noinkP']=cols[p]['no_ink']
        if 0<=q<len(cols):
            ie=cols[q]['ink'][0] if dr==1 else cols[q]['ink'][2]
            A['d_short']=(ie-tx)*dr/sp; A['gap_sp']=(ie-oe)*dr/sp; A['noinkP']=cols[p]['no_ink'] or cols[q]['no_ink']
    res.append(A)
json.dump(res,open('ana2.json','w'),default=str)
print(len(res))
