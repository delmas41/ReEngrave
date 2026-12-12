import pickle, json, collections, sys
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ad41372bd48a5af4f')
from tools.omr.staged import geometry as G
def iou(a,b):
    ix=max(0,min(a[2],b[2])-max(a[0],b[0])); iy=max(0,min(a[3],b[3])-max(a[1],b[1])); I=ix*iy
    U=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-I
    return I/U if U>0 else 0
def sig(n):
    s=str(n); return (not s.startswith('keyboard')) and s.startswith(('clef','key','timeSig'))
def headrest(n):
    s=str(n); return s.startswith(('notehead','rest'))
for plate in ('litolff','brahms'):
    cc,mp=pickle.load(open('cellclasses_%s.pkl'%plate,'rb'))
    ncell={}
    for subj,v in mp.items():
        _,p,s,st=subj.split('/'); ncell[(int(p),int(s))]=max(ncell.get((int(p),int(s)),0),int(v))
    bysys=collections.defaultdict(lambda: collections.defaultdict(dict))
    for (p,s,st,c),rows in cc.items(): bysys[(p,s)][c][st]=rows
    print('==',plate,'systems',len(ncell))
    allcells=0; flagged=[]
    for (p,s),cells in sorted(bysys.items()):
        for c,staves in sorted(cells.items()):
            allcells+=1
            n_tot=len(staves); n_old=0; n_new=0
            for st,rows in staves.items():
                names=[r[0] for r in rows]
                tsv=[[r[0]]+[0,0,0,0] for r in rows if sig(r[0])]
                # old rule: every box signature or timesig-dup (approximate dup by bbox)  -- use page boxes
                tsb=[r[1] for r in rows if str(r[0]).startswith('timeSig') and r[1]]
                ok=True
                for r in rows:
                    if sig(r[0]): continue
                    if r[1] and any(iou(r[1],t)>0.9 for t in tsb) and str(r[0]).startswith('notehead'): continue
                    ok=False;break
                n_old+=ok
                n_new+= (any(sig(x) for x in names) and not any(headrest(x) for x in names))
            last=(c==ncell.get((p,s),0)-1)
            if 2*n_new>n_tot or 2*n_old>n_tot:
                flagged.append((p,s,c,'LAST' if last else 'mid','old %d/%d'%(n_old,n_tot),'new %d/%d'%(n_new,n_tot)))
    print('cells',allcells)
    for f in flagged: print('  ',f)
