import json, collections, numpy as np
D='/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2593/'
B=json.load(open(D+'trace.json'))['boxes']
import os; S=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'staff_lines.json')))
INK={}
def ink(plate,page):
    k=(plate,page)
    if k not in INK:
        if os.environ.get('INK','pipeline')=='pipeline':
            # round 3: the PIPELINE's own page binary as prepare_pages makes it (micro/dumpraster.py writes it); the Sauvola-on-rgb raster
            # below differs from it on ~6% of the ink pixels, and the wired reader read 6 judged heads unlike the harness because of it
            INK[k]=np.load(os.environ.get('RASTER_DIR','/private/tmp/claude-501/s/939606582134/scratchpad/rasters')+f'/{plate}_{page}.npy')
            return INK[k]
        a=np.load(D+f'rgb_{plate}_{page}.npy')
        if os.environ.get('INK')=='sauvola':
            # the pipeline's own page binary (preprocessing.binarize: Sauvola 25 / 0.2), the raster GATHER's reader sees
            import sys; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')))
            from tools.omr.preprocessing import binarize
            INK[k]=(binarize(np.ascontiguousarray(a[...,:3]))==0)
        else:
            INK[k]=(a[...,:3].mean(axis=2)<128)   # round 1's harness raster
    return INK[k]
def staff_of(b):
    p=b['subj'].split('/'); return f"staff/{p[1]}/{p[2]}/{p[3]}"
def staff_lines_of(b):
    return [float(v) for v in S[b['plate']]['staff'][staff_of(b)]['staff_lines'][0]]
_CELL={}
def _cell_key(b):
    p=b['subj'].split('/'); return (b['plate'],)+tuple(p[1:5])
def cell_lines(b):
    """The lines GATHER measures a head against: its CELL's own grid (round 2). The record keeps no cell lines, but every head's row
    value is (y_centre - top_y) / half_step on them; a row the box centre filed unmoved (a fractional value) gives top_y back. The staff's
    mean gap is the cell's. Falls back to the staff-wide lines where no head of the cell was filed unmoved."""
    k=_cell_key(b)
    if k not in _CELL:
        L=staff_lines_of(b); gap=(L[4]-L[0])/4.0
        tops=[((x['box'][1]+x['box'][3])/2.0)-x['pos']*gap/2.0 for x in B if _cell_key(x)==k and x.get('pos') is not None
              and abs(x['pos']-round(x['pos']))>0.05 and x['cls'].startswith('notehead')]
        _CELL[k]=[float(np.median(tops))+i*gap for i in range(5)] if tops else L
    return _CELL[k]
def nominal_lines(b):
    # LINES=staff: round 1's staff-wide lines (off by up to a step in some cells against the cells' own)
    return staff_lines_of(b) if os.environ.get('LINES','cell')=='staff' else cell_lines(b)
def local_lines(I, lines, sp, x, win=3.0, reach=0.5):
    H,W=I.shape; xa,xb=max(0,int(x-win*sp)),min(W,int(x+win*sp)); r=int(round(reach*sp))
    best,bd=-1,0
    for dy in range(-r,r+1):
        tot=sum(float(I[int(round(y))+dy,xa:xb].mean()) for y in lines if 0<=int(round(y))+dy<H)
        if tot>best+1e-9 or (abs(tot-best)<=1e-9 and abs(dy)<abs(bd)): best,bd=tot,dy
    return [y+bd for y in lines]
def show(b, extra=4.0, cols=None):
    I=ink(b['plate'],b['page']); x0,y0,x1,y1=b['box']; u=b['u']
    L=local_lines(I,nominal_lines(b),u,(x0+x1)/2)
    xa=int(x0-0.6*u); xb=int(x1+0.6*u); ya=int(y0-extra*u/2); yb=int(y1+extra*u/2)
    out=[f"{b['plate']} p{b['page']} {b['subj']} {b['cls']} conf {b['conf']} box {b['box']} pos {b['pos']} u {u}  local lines {[round(v,1) for v in L]}"]
    for y in range(ya,yb):
        row=''.join('#' if I[y,x] else ('|' if (x==int(x0) or x==int(x1)) and y0<=y<=y1 else '.') for x in range(xa,xb))
        tag=''
        for i,l in enumerate(L):
            if abs(y-l)<0.6: tag=f' <- line {i} (pos {2*i})'
        p=(y-L[0])/(u/2)
        out.append(f"{y:5d} {p:6.2f} {row}{tag}")
    return '\n'.join(out)
