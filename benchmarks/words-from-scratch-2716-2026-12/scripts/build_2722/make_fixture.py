"""ROADMAP 2.722: cut the test windows out of the real pages (Litolff p7 first system, the `sempre piu` column; Brahms p1 bars with "1." and stems)."""
import json,pickle,sys
import numpy as np,cv2
L='/private/tmp/claude-501/s/939606582134/scratchpad/l2716'; out=sys.argv[1]; Z={}; M={}
for name,pl,p,(X0,Y0,X1,Y1) in (('sempre','lit',7,(2700,430,3650,3220)),('piu','bra',4,(300,400,2600,3900)),('ten','lit',8,(2050,1950,2500,2520)),('arco','bra',25,(3700,3300,4300,3850)),('pdolce','bra',14,(1100,4150,2600,4950))):
    m=pickle.load(open(f'{L}/r2/mv/{pl}.p{p}.pkl','rb')); R=cv2.imread(f'{L}/r2/mv/{pl}.p{p}.R.png',0)[Y0:Y1,X0:X1]
    st=[dict(i=s['i'],sys=s['sys'],lines=[float(v)-Y0 for v in s['lines']],x0=float(s['x0'])-X0) for s in m['staves'] if s['lines'][0]>Y0 and s['lines'][-1]<Y1]
    rd={k:[dict(t=w['t'],b=[w['b'][0]-X0,w['b'][1]-Y0,w['b'][2]-X0,w['b'][3]-Y0]) for w in pickle.load(open(f'{L}/r3/read/{k}.{pl}.p{p}.pkl','rb'))['r'] if w['b'][0]>=X0 and w['b'][1]>=Y0 and w['b'][2]<=X1 and w['b'][3]<=Y1] for k in 'VT'}
    ink=R<128; Z[name]=np.packbits(ink); M[name]=dict(shape=ink.shape,staves=st,V=rd['V'],T=rd['T'],origin=[X0,Y0])
np.savez_compressed(out,meta=np.frombuffer(json.dumps(M).encode(),np.uint8),**Z)
