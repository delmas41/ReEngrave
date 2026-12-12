"""Scratch prototype 2.444 r3: a chord's other hollow heads -- a leaning white inside, on the same stem (by ink) as a boxed head."""
import sys, json, pickle, math
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a6df1b353fd0b1dba')
import numpy as np
from scipy import ndimage
from tools.omr.staged import cell_map as CM
S='/private/tmp/claude-501/s/885800263654/scratchpad/2444/'
pdf='/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf'
exec(open(S+'proto2.py').read().split('def whites')[1].split('\nres=[]')[0].join(['def whites','']) if False else '')
src=open(S+'proto2.py').read(); i=src.index('def whites'); j=src.index('\nres=[]'); exec(src[i:j])
def vrun(b, x, y):
    """length (px) of the vertical ink run through (x, y)."""
    H=b.shape[0]; x=int(round(x)); y=int(round(y))
    if not (0<=y<H) or b[y,x]!=0: return 0, y, y
    a=y
    while a>0 and b[a-1,x]==0: a-=1
    z=y
    while z<H-1 and b[z+1,x]==0: z+=1
    return z-a+1, a, z
def stem_at(b, xs, y, sp):
    """the longest vertical ink run through row y over columns xs: (len, x, top, bottom)."""
    best=(0,None,None,None)
    for x in xs:
        n,a,z=vrun(b,x,y)
        if n>best[0]: best=(n,x,a,z)
    return best
if __name__=='__main__':
    G=pickle.load(open(S+sys.argv[1],'rb')); pages=[int(x) for x in sys.argv[2].split(',')]; out=sys.argv[3]
    res=[]
    for p in pages:
        (pws,cells),=CM.load_prepared(pdf,[p]); b=np.asarray(pws.page.binary)
        sp=float(np.median([(c.staff_line_ys_canonical[-1]-c.staff_line_ys_canonical[0])/(len(c.staff_line_ys_canonical)-1)/float(c.upscale_factor) for c in cells if getattr(c,'staff_line_ys_canonical',None) and len(c.staff_line_ys_canonical)>1]))
        heads=[(s,g['bbox']) for s,g in G.items() if int(s.split('/')[1])==p and g.get('bbox') and str(g.get('cls')).startswith('notehead')]
        hb=[h for _,h in heads]
        found=[]
        for key,h in heads:
            hx=(h[0]+h[2])/2; hy=(h[1]+h[3])/2
            win=[hx-1.0*sp, hy-4.0*sp, hx+1.0*sp, hy+4.0*sp]
            for w in whites(b,win,sp):
                if not (10<=w['ang']<=60 and w['el']>=1.6 and 0.25<=w['w']<=0.9 and w['h']<=0.7): continue
                if abs(w['cx']-hx)>0.6*sp or abs(w['cy']-hy)<0.6*sp: continue
                ring=[w['cx']-0.65*sp, w['cy']-0.5*sp, w['cx']+0.65*sp, w['cy']+0.5*sp]
                def ov(a,q):
                    ix=max(0,min(a[2],q[2])-max(a[0],q[0])); iy=max(0,min(a[3],q[3])-max(a[1],q[1])); return ix*iy/((a[2]-a[0])*(a[3]-a[1]))
                if any(ov(ring,q)>=0.35 for q in hb): continue
                # one stem by ink: a vertical run >= 2.5 sp at the ring's left or right edge through the ring's row that also reaches the anchor
                ok=None
                for side,xs in (('L',range(int(ring[0]-0.15*sp),int(ring[0]+0.35*sp))),('R',range(int(ring[2]-0.35*sp),int(ring[2]+0.15*sp)))):
                    n,sx,a,z=stem_at(b,xs,w['cy'],sp)
                    if n>=2.5*sp and a-0.3*sp<=hy<=z+0.3*sp and a-0.3*sp<=w['cy']<=z+0.3*sp: ok=(side,sx,a,z); break
                if not ok: continue
                if any(abs(f['cx']-w['cx'])<0.6*sp and abs(f['cy']-w['cy'])<0.6*sp for f in found): continue
                found.append(dict(page=p,cx=w['cx'],cy=w['cy'],sp=sp,ring=ring,stem=ok,white=w,anchor=key))
        res+=found; print(p,len(found),flush=True)
    json.dump(res,open(S+out,'w'),default=str)
