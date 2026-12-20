import sys; sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/2542')
import numpy as np, cv2
def xref_of(sys_staves):
    xs=sorted(s['x0'] for s in sys_staves); lo=xs[0]
    near=[x for x in xs if x<=lo+100]; return near[len(near)//2]
def words_in_zone(gray, st, prev_bot, sp, xref, reach=16.0, up=5.0):
    """ink groups above the staff's left end: list of (x0,y0,x1,y1) page px"""
    top=st['top']
    y0=int(max(top-up*sp, (prev_bot+0.3*sp) if prev_bot is not None else top-up*sp))
    y1=int(top+0.2*sp)
    x0=int(xref-1.0*sp); x1=int(xref+reach*sp)
    z=(gray[y0:y1,x0:x1]<140).astype(np.uint8)
    n,lab,stats,_=cv2.connectedComponentsWithStats(z,connectivity=8)
    boxes=[]
    for i in range(1,n):
        x,y,w,h,a=stats[i]
        if a<12: continue
        # attached to staff lines / clef: reaches the top line zone and is tall or long
        if y+h>=(top-y0)-0.15*sp: continue
        if h>2.2*sp or w>6*sp: continue
        boxes.append([x+x0,y+y0,x+w+x0,y+h+y0])
    return boxes,(x0,y0,x1,y1)
def group(boxes,sp):
    """words: ink pieces on one baseline, no more than 1.3 sp apart"""
    boxes=sorted(boxes,key=lambda b:b[0]); out=[]
    for b in boxes:
        for g in out:
            if b[0]-g['x1']<1.3*sp and abs(b[3]-g['base'])<0.6*sp:
                g['x0']=min(g['x0'],b[0]);g['y0']=min(g['y0'],b[1]);g['x1']=max(g['x1'],b[2]);g['y1']=max(g['y1'],b[3])
                if (b[3]-b[1])>g['hh']: g['hh']=b[3]-b[1]; g['base']=b[3]
                break
        else: out.append(dict(x0=b[0],y0=b[1],x1=b[2],y1=b[3],base=b[3],hh=b[3]-b[1]))
    return [[g['x0'],g['y0'],g['x1'],g['y1']] for g in out]
