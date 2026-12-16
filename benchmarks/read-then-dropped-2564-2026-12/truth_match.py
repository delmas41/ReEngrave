import json,collections,sys
od=sys.argv[1]
cs=[json.loads(l) for l in open(od+'/candidates.jsonl')]
W=[c for c in cs if c['step']==7 and c['box']]
byp=collections.defaultdict(list)
for c in W: byp[c['page']].append(c)
def near(c):
  b=c['box'];best=0
  if not b: return 0
  for o in byp[c['page']]:
    if o['key']==c['key']: continue
    ix=max(0,min(b[2],o['box'][2])-max(b[0],o['box'][0]));iy=max(0,min(b[3],o['box'][3])-max(b[1],o['box'][1]))
    a=min((b[2]-b[0])*(b[3]-b[1]),(o['box'][2]-o['box'][0])*(o['box'][3]-o['box'][1]))
    f=ix*iy/a if a else 0
    best=max(best,f)
  return best
out={'per_page':{}}
tot=collections.Counter()
for p in map(int,sys.argv[2].split(',')):
  bt=json.load(open(od+'/exp/bt%d.json'%p))
  miss=collections.defaultdict(lambda: collections.Counter())
  for i in bt['items']:
    if i['verdict']=='unread' and i['kind'] in ('pitch','rest'):
      miss['cell/%d/%d/%d/%d'%(i['page'],i['system'],i['staff'],i['cell'])]['head' if i['kind']=='pitch' else 'rest']+=1
  answered={'cell/%d/%d/%d/%d'%(b['page'],b['system'],b['staff'],b['cell']) for b in bt['bars']} if bt.get('bars') and isinstance(bt['bars'],list) and isinstance(bt['bars'][0],dict) and 'cell' in bt['bars'][0] else None
  drops=collections.defaultdict(lambda: collections.Counter())
  dropped_list=collections.defaultdict(list)
  for c in cs:
    if c['page']!=p or c['step']==7: continue
    if near(c)>=0.3: continue
    fam='head' if c['kind']=='head' else 'rest'
    drops[c['cell']][fam]+=1; dropped_list[c['cell']].append(c['fate'])
  r=collections.Counter()
  rule_truth=collections.defaultdict(collections.Counter)
  for cell in set(miss)|set(drops):
    for fam in ('head','rest'):
      m=miss[cell][fam]; d=drops[cell][fam]
      r['truth missing '+fam]+=m
      r['truth missing, a dropped box of its family in the bar '+fam]+=min(m,d)
      r['truth missing, nothing dropped in the bar (never drawn or lost elsewhere) '+fam]+=max(0,m-d)
      r['dropped (no written box on it), bar has no unread of its family (truth: not a loss) '+fam]+=max(0,d-m)
    for f in dropped_list[cell]:
      rule_truth[f]['in a bar missing a mark' if sum(miss[cell].values()) else 'in a bar missing nothing']+=1
  out['per_page'][p]={'counts':dict(r),'rules':{k:dict(v) for k,v in rule_truth.items()}}
  tot.update(r)
out['total']=dict(tot)
json.dump(out,open(od+'/truth_match.json','w'),indent=1)
print(json.dumps(out['total'],indent=1))
for p,v in out['per_page'].items():
  print(p, sorted(v['rules'].items(), key=lambda x:-sum(x[1].values()))[:12])
