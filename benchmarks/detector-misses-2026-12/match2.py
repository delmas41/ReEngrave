import json,sys,collections
SCR='/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-project-status-next-steps-cfb8e2/bc10530d-1c25-4811-96cb-f6261534b141/scratchpad/'
src=open(SCR+'census.py').read().split("if __name__")[0]
exec(src)
cache=json.load(open(SCR+'dets_cache.json'))
for d in cache: d['rect']=d['rect']
def iou(a,b):
    x0=max(a[0],b[0]);y0=max(a[1],b[1]);x1=min(a[2],b[2]);y1=min(a[3],b[3])
    i=max(0,x1-x0)*max(0,y1-y0)
    u=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i
    return i/u if u else 0
HEADS=('black head','hollow head','whole note')
def samefam(k,dk):
    if dk is None: return False
    if k in HEADS: return dk in HEADS
    if k.startswith('rest'): return dk.startswith('rest')
    if k.startswith('accidental'): return dk.startswith('accidental')
    return dk==k
rows=[]
for b in truth['boxes']:
    k=kind(canonical_cls(b['cls']))
    if not k or k=='dot': continue
    t=b['rect']
    cands=[]
    for d in cache:
        c=cover(t,d['rect'])
        if c<0.5: continue
        o=iou(t,d['rect'])
        if o<0.3: continue
        dk=dkind(d['cls'])
        cands.append((samefam(k,dk),d['score'],d,o,c))
    same=[x for x in cands if x[0]]
    best=max(same,key=lambda x:x[1]) if same else None
    other=max([x for x in cands if not x[0]],key=lambda x:x[1]) if [x for x in cands if not x[0]] else None
    # loose: ink covered by any same-family box, no IoU needed
    loose=None
    if not best:
        for d in cache:
            if samefam(k,dkind(d['cls'])) and cover(t,d['rect'])>=0.5:
                if loose is None or d['score']>loose['score']: loose=d
    rows.append(dict(id=b['id'],cls=b['cls'],kind=k,rect=t,origin=b['origin'],cell=b['cell_id'],
        best=None if not best else dict(score=best[1],cls=best[2]['cls'],iou=best[3],floor=best[2]['floor'],rect=best[2]['rect']),
        other=None if not other else dict(score=other[1],cls=other[2]['cls'],iou=other[3]),
        loose=None if not loose else dict(score=loose['score'],cls=loose['cls'],rect=loose['rect'])))
json.dump(rows,open(SCR+'rows_cache.json','w'))
tab=collections.defaultdict(collections.Counter)
for r in rows:
    k=r['kind']; tab[k]['n']+=1
    if r['best'] and r['best']['score']>=0.25: s='at cut'
    elif r['best']: s='below cut'
    elif r['loose']: s='loose-only'
    elif r['other']: s='other class only'
    else: s='never'
    tab[k][s]+=1
    r['status']=s
for k,v in tab.items(): print(k,dict(v))
print()
for r in rows:
    if r['status']!='at cut': print(r['status'],r['id'],r['cls'],r['origin'],r['cell'],[round(x) for x in r['rect']],r['best'] and round(r['best']['score'],3),r['other'] and (r['other']['cls'],round(r['other']['score'],2)), r['loose'] and (r['loose']['cls'],round(r['loose']['score'],2)))
json.dump(rows,open(SCR+'rows_cache.json','w'))
