import json,collections
SCR='/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-project-status-next-steps-cfb8e2/bc10530d-1c25-4811-96cb-f6261534b141/scratchpad/'
D='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261208-night/compare/rank/'
rows=json.load(open(SCR+'rows_cache.json'))
hosts=[x for x in json.load(open(D+'brahms.tag-all.symbols.json'))['hosts'] if x['page']==0]
def iou(a,b):
    x0=max(a[0],b[0]);y0=max(a[1],b[1]);x1=min(a[2],b[2]);y1=min(a[3],b[3])
    i=max(0,x1-x0)*max(0,y1-y0); u=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i
    return i/u if u else 0
def inside(h,t):  # host centre inside truth box (grown 30%)
    cx=(h['box'][0]+h['box'][2])/2; cy=(h['box'][1]+h['box'][3])/2
    w=t[2]-t[0]; hh=t[3]-t[1]
    return t[0]-.3*w<=cx<=t[2]+.3*w and t[1]-.3*hh<=cy<=t[3]+.3*hh
tab=collections.defaultdict(collections.Counter); unwritten=[]
for r in rows:
    k=r['kind']
    if not (k in('black head','hollow head','whole note') or k.startswith('rest')): continue
    want='note' if 'head' in k or k=='whole note' else 'rest'
    w=[h for h in hosts if h['kind']==want and (iou(h['box'],r['rect'])>=0.2 or inside(h,r['rect']))]
    r['written']=bool(w)
    tab[k]['n']+=1; tab[k]['written' if w else 'unwritten']+=1
    if not w:
        unwritten.append(r); tab[k]['unwritten:'+r['status']]+=1
for k,v in tab.items(): print(k,dict(v))
print(len(unwritten))
for r in unwritten: print(r['id'],r['cls'],r['origin'],r['cell'],r['status'],[round(v) for v in r['rect']], r['best'] and (r['best']['cls'],round(r['best']['score'],2)))
json.dump(unwritten,open(SCR+'unwritten_p0.json','w'))
