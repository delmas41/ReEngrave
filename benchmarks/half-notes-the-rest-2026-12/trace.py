import json,sys,collections
R=json.load(open(sys.argv[1]))
def place(r):
    gl=r['glyphs']
    if r['status']=='half': return None
    if not gl: return 'G:no_head_box' + ('' if r['src']!=['cv'] else '(cv)')
    live=[g for g in gl if not (g[3] and g[3][1] is True)]
    if not live:
        return 'A:refused:'+'/'.join(sorted(set(str(g[3][2]) for g in gl)))
    ds=[g[4] for g in live if g[4]]
    if any(d[0]=='decided' and d[1]==2.0 for d in ds):
        return 'E:decided_half_not_written'+('' if r['status']=='unwritten' else ':written_'+r['status'])
    if any(d[0]=='decided' for d in ds):
        return 'A:decided_%s'%[d[1] for d in ds if d[0]=='decided'][0]
    return 'A:dur_'+'/'.join(sorted(set('%s:%s'%(d[0],d[2]) for d in ds))) if ds else 'A:no_duration'
c=collections.Counter(); ex=collections.defaultdict(list)
for r in R:
    p=place(r)
    if p: c[p]+=1; ex[p].append(r)
for k,v in c.most_common(): print(v,k)
json.dump({k:v for k,v in ex.items()},open(sys.argv[2],'w'),default=str)
