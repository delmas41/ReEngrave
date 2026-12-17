exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2591/load.py').read())
import numpy as np
plate=sys.argv[1]; arm='off'
rows=json.load(open('%s/bnd_%s_%s.json'%(S,plate,arm)))
rec=load(plate,arm); obs=rec['observations']
parows={o['id']:o for o in obs if o['quantity']=='page_arc'}
staffl={o['subject']:o['value'] for o in obs if o['quantity']=='staff_lines'}
pages=sorted(set(r['page'] for r in rows))
rgb={p:np.load('%s/../rgb_%s_%d.npy'%(S,plate,p),mmap_mode='r') for p in pages}
def line_y(p,x,yref,sp):
    """the staff line nearest yref at column x, from the print (darkest row run within +-0.4 sp)"""
    a=rgb[p]; y0=int(yref-0.45*sp); y1=int(yref+0.45*sp)
    win=np.asarray(a[y0:y1,int(x)-6:int(x)+6]).mean(axis=2)
    dark=(win<110).mean(axis=1); i=int(np.argmax(dark))
    return y0+i if dark[i]>0.7 else None
def yat(pts,x):
    pts=sorted(pts); xs=[q[0] for q in pts]; ys=[q[1] for q in pts]
    return float(np.interp(x,xs,ys))
for r in rows:
    o=parows[r['row']]['detail']; sp=o['space_page_px']; pts=o['points']
    x0=min(q[0] for q in pts); x1=max(q[0] for q in pts); w=x1-x0
    sk='staff/%d/%d/%d'%tuple(int(v) for v in r['start'].split('/')[1:4]); L=staffl[sk]
    res=[]
    for f in (0.2,0.8):
        x=x0+f*w; y=yat(pts,x)
        # local tilt: top and bottom line at this x
        lt=line_y(r['page'],x,L[0],sp); lb=line_y(r['page'],x,L[-1],sp)
        res.append((y,lt,lb))
    (ya,ta,ba),(yb,tb_,bb)=res
    if None in (ta,tb_):
        tilt=0; ok=False
    else:
        tilt=tb_-ta; ok=True
    asym=((yb-ya)-tilt)/(sp/2)       # + = the arc's right end sits LOWER (in steps), tilt removed
    dstep=r['pz']-r['pa']            # + = stop head lower on the staff
    r['asym']=asym
    print('%-5s %-18s %-5s %-14s pos %3s->%3s  asym %+.2f steps (toward the step: %+.2f) tilt %s w %.1fsp side %s partner %s'%(
        r['label'],r['where'],r['status'][:4],str(r['kind'] or r['why'])[:14],r['pa'],r['pz'],asym,asym*dstep,tilt if ok else '?',w/sp,r['side'],
        [(q['kind'] or q['why'])[:8]+':'+q['side'] for q in r['partner']]))
json.dump(rows,open('%s/bnd_%s_%s.json'%(S,plate,arm),'w'),indent=1,default=str)
