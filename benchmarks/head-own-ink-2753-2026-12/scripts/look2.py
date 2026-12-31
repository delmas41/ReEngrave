import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEK')
from base import *; import own
want=sys.argv[2:]; R=[r for f in sorted(__import__('glob').glob(S+'probeEK/%s.*.pkl'%sys.argv[1])) for r in pickle.load(open(f,'rb'))]; tiles=[]
for g in want:
    pub='Litolff' if g[0]=='L' else 'Brahms'; g=g.lstrip('LB'); r=[r for r in R if r['s']==g and r['pub']==pub][0]
    gray=page(pub,r['pg']); sp=r.get('sp') or 28; bx=r['box']; cx,cy=(bx[0]+bx[2])/2,(bx[1]+bx[3])/2; W=int(3.6*sp); a0,b0=int(cx-W),int(cy-W); k=600/(2*W)
    c=cv2.resize(cv2.cvtColor(gray[b0:b0+2*W,a0:a0+2*W],cv2.COLOR_GRAY2BGR),(600,600)); 
    def rc(e,col): cv2.rectangle(c,(int((e[0]-a0)*k),int((e[1]-b0)*k)),(int((e[2]-a0)*k),int((e[3]-b0)*k)),col,2)
    rc(bx,(0,0,255)); 
    if r.get('body'): rc(r['body']['e'],(0,170,0))
    if r.get('y'): rc(r['y'],(200,120,0))
    cv2.putText(c,'%s %s his %s ours %s base %s'%(r['where'],r['truth'],r['his'],r['ours'],r['base'][0]),(4,18),0,.55,(200,0,0),1); cv2.putText(c,str(r.get('cnt')),(4,590),0,.5,(200,0,0),1); tiles.append(c)
n=4
while len(tiles)%n: tiles.append(np.full((600,600,3),255,np.uint8))
cv2.imwrite(S+'probeEK/l2.png',np.vstack([np.hstack(tiles[i:i+n]) for i in range(0,len(tiles),n)]))
