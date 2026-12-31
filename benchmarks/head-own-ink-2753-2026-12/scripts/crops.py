"""EK crops: red = today's box and its middle, green = the head's own round ink and its middle."""
import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEK')
from base import *; from sc4 import R
O='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a68394770518f1f03/out/print/head-ink-1230/'
W=[('1_violin_224','Litolff',['glyph/7/0/6/18/1']),('2_horn_169','Litolff',['glyph/5/1/4/11/4']),('3_flutes_54','Litolff',['glyph/2/0/0/5/14']),('4_bassoon_298','Litolff',['glyph/9/1/3/10/10','glyph/9/1/3/10/8']),('5_flutes_55','Litolff',['glyph/2/0/0/6/6']),('6_oboe_102_still_lost','Litolff',['glyph/3/1/1/4/13'])]
z=6
for nm,pub,ss in W:
    rs=[next(r for r in R if r['s']==s and r['pub']==pub) for s in ss]; r=rs[0]; g=page(pub,r['pg']); sp=r['sp']; b=r['box']; cx=(b[0]+b[2])/2; cy=np.mean([(q['box'][1]+q['box'][3])/2 for q in rs]); x0,x1,y0,y1=int(cx-6*sp),int(cx+6*sp),int(cy-4.2*sp),int(cy+4.2*sp)
    c=cv2.resize(cv2.cvtColor(g[y0:y1,x0:x1],cv2.COLOR_GRAY2BGR),None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC); RED,GR=(0,0,230),(0,150,0)
    P=lambda x,y:(int((x-x0)*z),int((y-y0)*z))
    for i,q in enumerate(rs):
        e=q['box']; cv2.rectangle(c,P(e[0],e[1]),P(e[2],e[3]),RED,4); m=(e[1]+e[3])/2; cv2.line(c,P(e[0]-1.4*sp,m),P(e[0]-.15*sp,m),RED,5)
        hh=q.get('hh'); y=q.get('y')
        if y is None and q.get('off'): k=min(range(len(q['off'])),key=lambda i:abs(q['off'][i])); cc=m+q['off'][k]*sp; f=q['body']['e']; y=(f[0],cc-hh*sp/2,f[2],cc+hh*sp/2)
        if y is None: y=q['body']['e']
        cv2.rectangle(c,P(y[0],y[1]),P(y[2],y[3]),GR,4); my=(y[1]+y[3])/2
        if q.get('hh') and (y[3]-y[1])/sp<1.9: cv2.line(c,P(y[2]+.15*sp,my),P(y[2]+1.4*sp,my),GR,5)
    cv2.imwrite(O+nm+'.png',c); print(nm,c.shape,[(q['his'],q['ours'],q['cnt']) for q in rs])
