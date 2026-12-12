"""Scratch 2.444: every hollow-head candidate on the read pages vs what the written file has there."""
import sys, json, pickle, collections
S='/private/tmp/claude-501/s/885800263654/scratchpad/2444/'
G=pickle.load(open(sys.argv[1],'rb')); SYM=json.load(open(sys.argv[2])); pages=[int(x) for x in sys.argv[3].split(',')]; out=sys.argv[4]
JT=json.load(open('/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a6df1b353fd0b1dba/benchmarks/acceptance/judged-tiles.json'))['tiles']
SP=15.75
OTHER=('clef','acc','key','flag','rest','dynamic','arpeg','timeSig','brace','bracket','fermata','tuplet','ornament')
byp=collections.defaultdict(list)
for s,g in G.items():
    p=int(s.split('/')[1])
    if p in pages and g.get('bbox'): byp[p].append((s,g))
def at(p,x,y,pad=1):
    return [(s,g) for s,g in byp[p] if g['bbox'][0]-pad<=x<=g['bbox'][2]+pad and g['bbox'][1]-pad<=y<=g['bbox'][3]+pad]
cands=[]
for s,g in G.items():
    p=int(s.split('/')[1]); c=str(g.get('cls'))
    if p not in pages or not g.get('bbox'): continue
    if c.startswith(('noteheadHalf','noteheadWhole')) or (g.get('source')=='stem_end_head' and 'Half' in c):
        b=g['bbox']; cands.append(dict(page=p,x=(b[0]+b[2])/2,y=(b[1]+b[3])/2,src='box:'+c[8:14],box=list(b)))
for t in JT:
    if t.get('doc')!='litolff' or t.get('value')!=2.0: continue
    s=t.get('subject') or ''
    if not s.startswith('glyph/') or int(s.split('/')[1]) not in pages: continue
    g=G.get(s); b=(g or {}).get('bbox') or t.get('page_box')
    if b: cands.append(dict(page=int(s.split('/')[1]),x=(b[0]+b[2])/2,y=(b[1]+b[3])/2,src='sean:'+s,box=list(b)))
for p in pages:
    for r in json.load(open(S+'rings_%d.json'%p)) if False else []: pass
R=[]
for f in sys.argv[5:]: R+=json.load(open(f))
for r in R:
    if r['page'] not in pages: continue
    x0,y0,x1,y1=r['hole']; hw=(x1-x0)/r['sp']; hh=(y1-y0)/r['sp']
    if not (0.28<=hw<=0.75 and 0.2<=hh<=0.6 and 2.3<=r['stem_len']<=10): continue
    gl=at(r['page'],r['cx'],r['cy'])
    names=[str(g['cls']) for s,g in gl]
    if any(n.startswith(OTHER) for n in names) and not any(n.startswith('notehead') for n in names): continue
    cands.append(dict(page=r['page'],x=r['cx'],y=r['cy'],src='cv',box=[r['cx']-0.7*SP,r['cy']-0.5*SP,r['cx']+0.7*SP,r['cy']+0.5*SP]))
def iou(a,b):
    ix=max(0,min(a[2],b[2])-max(a[0],b[0])); iy=max(0,min(a[3],b[3])-max(a[1],b[1])); i=ix*iy
    u=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i
    return i/u if u>0 else 0
# cluster
cl=[]
for c in sorted(cands,key=lambda c:(c['page'],c['x'])):
    for k in cl:
        if k['page']==c['page'] and abs(k['x']-c['x'])<=0.6*SP and abs(k['y']-c['y'])<=0.4*SP:
            k['src'].add(c['src']); k['boxes'].append(c['box']); break
    else:
        cl.append(dict(page=c['page'],x=c['x'],y=c['y'],src={c['src']},boxes=[c['box']]))
hosts=[h for h in SYM['hosts'] if h['kind']=='note' and h['page'] in pages]
res=collections.Counter(); rows=[]
for k in cl:
    gl=at(k['page'],k['x'],k['y'],2)
    gk=set(s for s,g in gl if str(g['cls']).startswith('notehead'))
    w=[h for h in hosts if h['page']==k['page'] and (h['rg'] in gk or (h.get('box') and max(iou(h['box'],b) for b in k['boxes'])>=0.45))]
    types=sorted(set(h['type'] for h in w))
    st='half' if 'half' in types or 'whole' in types else ('other:'+'/'.join(types) if types else 'unwritten')
    info=[]
    for s,g in gl:
        if not str(g['cls']).startswith('notehead'): continue
        v=g.get('v',{}); d=v.get('duration'); nn=v.get('notehead_is_not_a_notehead')
        info.append((s,g['cls'],g.get('source'),nn and (nn[0],nn[1],nn[2]),d and (d[0],(d[1] or {}).get('written') if isinstance(d[1],dict) else d[1],d[2])))
    k.update(status=st,glyphs=info,src=sorted(k['src']),written=[(h['rg'],h['type'],h['pitch'],h['blue']) for h in w])
    res[(st.split(':')[0], 'cvonly' if k['src']==['cv'] else 'has_box_or_sean')]+=1
    rows.append(k)
json.dump(rows,open(out,'w'),default=str)
for kk,v in sorted(res.items()): print(kk,v)
