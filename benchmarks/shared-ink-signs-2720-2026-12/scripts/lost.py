import sys,os,pickle,json
sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/l2720')
import geo,sheet,numpy as np,cv2,collections
ST=pickle.load(open(geo.L+'status.pkl','rb')); R={r[0]:r for r in pickle.load(open(geo.L+'geo.pkl','rb'))}
# touching pairs, all (boxed + unboxed)
tp=collections.defaultdict(list)
for x,r in R.items():
    for p in r[5]:
        if p['touch']: tp[x].append((p['a']['box'],p['h']['box'],p['a']['sub'],p['h']['sub']))
for n,x,e,h in pickle.load(open(geo.L+'pairs2.pkl','rb')):
    if n in(218,222,223,239,249): tp[x].append((e[0],h['box'],e[2],h['sub']))
n=0;out=[]
for x,r in ST.items():
    bars={(b['place']['system'],b['place']['staff'],b['place']['cell']):b for b in r['bars']}
    by=collections.defaultdict(list)
    for i in r['items']:
        if (i['kind']=='pitch' and i['verdict']!='right') or i['kind']=='extra': by[(i['system'],i['staff'],i['cell'])].append(i)
    for k,I in sorted(by.items()):
        b=bars[k]; cb=b['place']['cell_box_page_px']; n+=1
        t=[(a,h) for ab,hb,a,h in tp[x] if cb[0]<(hb[0]+hb[2])/2<cb[2] and cb[1]<(hb[1]+hb[3])/2<cb[3]]
        out.append((n,x,k,cb,I,b['events'],t))
        print(n,x,I[0]['where'],k,'|',b['events'],'|',' ; '.join(f"{i['kind'][0]}@{i['t']} {i['truth']}->{i['got'] or '-'} {i['flag']}" for i in I),'| TOUCH' if t else '',[(a[6:],h[6:]) for a,h in t] if t else '')
pickle.dump(out,open(geo.L+'lost.pkl','wb'))
