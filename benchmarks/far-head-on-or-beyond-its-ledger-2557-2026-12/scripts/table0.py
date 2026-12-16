import json, sys, cv2, numpy as np
from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as LR
S='/private/tmp/claude-501/s/939606582134/scratchpad/2557'
d=json.load(open(S+'/step0_8.json'))
SEAN={'glyph/2/0/2/1/10':(6,12,'A3'),'glyph/2/0/8/15/0':(7,11,'Bb3'),'glyph/2/1/0/11/9':(8,-4,'C6'),'glyph/3/0/0/2/4':(10,-7,'F6'),
      'glyph/3/0/0/4/8':(11,-4,'C6'),'glyph/3/0/0/5/6':(12,-6,'Eb6'),'glyph/3/0/0/6/2':(13,-6,'Eb6'),'glyph/2/0/0/1/1':(5,-7,'F6')}
pdf=str(LR.LIB/LR.PLATES['litolff']['pdf']); pages={}
def run(B,y,x):
    for dx in (0,1,-1,2,-2,3,-3):
        if B[y,x+dx]: x=x+dx; break
    else: return None
    a=x
    while B[y,a-1]: a-=1
    b=x
    while B[y,b+1]: b+=1
    return a,b
for s,(tile,spos,name) in SEAN.items():
    r=d['heads'][s]; p=int(s.split('/')[1])
    if p not in pages:
        g=cv2.cvtColor(render_page(pdf,p,dpi=600).rgb,cv2.COLOR_RGB2GRAY); _,b=cv2.threshold(g,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU); pages[p]=b==0
    B=pages[p]; c=r['cap']; nf=c['nf']; L=r['lines']; hs=(L[-1]-L[0])/8; box=c['box']; cx=int(round((box[0]+box[2])/2))
    P=lambda y:(y-L[0])/hs
    ink=nf['ink'] or {}
    ib=ink.get('box')
    print('tile %d %s Sean %s pos %d | file pos %d (%s) | box pos %.2f..%.2f mid %.2f | ink %s %s | rungs %s | line %s %s'%(
        tile,s,name,spos,r['got'][1],nf['kind'],P(box[1]),P(box[3]),P((box[1]+box[3])/2),
        ('pos %.2f..%.2f mid %.2f'%(P(ib[1]),P(ib[3]),P((ib[1]+ib[3])/2))) if ib else None, ink.get('why'),
        [round(P(v),2) for v in c['rungs']], nf['how'], round(P(nf['line_y']),2) if nf['line_y'] else None))
    for rg in c['rungs']:
        best=None
        for y in range(int(rg)-2,int(rg)+3):
            rr=run(B,y,cx)
            if rr and (best is None or rr[1]-rr[0]>best[1]-best[0]): best=rr
        if best: print('     rung pos %.2f: stub left of box %.1f px, right of box %.1f px (sp %.1f)'%(P(rg),box[0]-best[0],best[1]-box[2],c['sp']))
