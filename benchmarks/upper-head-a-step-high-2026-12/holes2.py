import sys,pickle,numpy as np
sys.path.insert(0,'.'); sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aa4c6c6f76dd7cc18')
import finder as F
from tools.omr.staged import box_kind as K
T=pickle.load(open('table.pkl','rb'))
G={}
def gray(p):
    if p not in G:
        rgb=np.load('/private/tmp/claude-501/s/939606582134/scratchpad/w/bin/lit%d.npz'%p)['rgb']
        g=rgb.mean(axis=2) if rgb.ndim==3 else rgb
        G[p]=g<128
    return G[p]
def staff_of(page,sys_i,cy):
    st,_=F.cmap('lit',page)
    c=[s for s in st if s['system_index']==sys_i]
    return min(c,key=lambda s:abs((s['line_ys'][0]+s['line_ys'][4])/2-cy))
for o in T:
    r=o['r']
    if len(o['heads'])!=2: continue
    page=int(r['page']); ink=gray(page)
    lo,up=o['heads']; tl,tu=o['truepos']
    if tu<-2 or tl>10: continue
    s=staff_of(page,int(r['system']),up['cy']); ys=s['line_ys']; sp=(ys[4]-ys[0])/4
    ub,lb=up['box'],lo['box']
    d=up['det']; detu=d.get('detector_position_float',up['pos']); detl=lo['det'].get('detector_position_float',lo['pos'])
    top=(ub[1]+ub[3])/2-detu*sp/2   # record grid
    reach=0.25*sp
    h1=K.head_holes(ink,(ub[0],ub[1]-reach,ub[2],ub[3]+reach),sp,top,ys)
    U=(min(ub[0],lb[0]),min(ub[1],lb[1])-reach,max(ub[2],lb[2]),max(ub[3],lb[3])+reach)
    h2=K.head_holes(ink,U,sp,top,ys)
    print('%s p%s %-5s %3s %-8s true(%d,%d) recU %-6s box(%.2f,%.2f) prodU %-14s union %s'%('OK ' if round(up['pos'])==tu else 'BAD',r['page'],r['instrument'][:5],r['bar'],r['printed'],tu,tl,str(d.get('from_head_hole') or d.get('hole_steps')),detu,detl,[x['step'] for x in h1],[(x['step'],'c' if x['cut'] else '') for x in h2]))
