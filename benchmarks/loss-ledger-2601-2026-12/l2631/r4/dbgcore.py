import json, sys, numpy as np, cv2
L="/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, page, where, his = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
R=json.load(open(f'm.{PL}.g0r.dec.json'))
r=[r for r in R if r['page']==page and r['where']==where and r['his']==his][0]
z=np.load(f"{L}/r3/ras/{PL}.p{page}.npz"); shp=tuple(z['shape']); B=np.unpackbits(z['bits'])[:shp[0]*shp[1]].reshape(shp).astype(bool)
m=r['m']; x0,y0,x1,y1=[int(v) for v in r['box']]
ya,yb=y0-60,y1+60; xa,xb=int(m['hl'])-1,int(m['hr'])+2
sub=B[ya:yb, int(m['hl'])-25:int(m['hr'])+25]
for i,row in enumerate(sub):
    s=''.join('#' if v else '.' for v in row)
    s=s[:24]+'|'+s[24:-24]+'|'+s[-24:]
    mark=''.join(('G' if c[0]<=ya+i<=c[1] else '') for c in m['cores'])
    print(ya+i, s, mark)
