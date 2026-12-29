from marks import *
R=pickle.load(open('accf.pkl','rb')); J=truth('bra',1)[1]; c=collections.Counter()
import glob
for pl,p,Q,at in R:
    if not at: continue
    fs=glob.glob(S+'l2715/%s*p%d.full.json.gz'%(pl,p)); 
    r=json.loads(gzip.open(fs[0]).read()) if fs else None
    if r is None: print('no verdicts',pl,p,glob.glob(S+'l2715/*.gz')[:3]); continue
    V=collections.defaultdict(list)
    for v in r.get('verdicts',[]): V[v['subject']].append(v)
    O=collections.defaultdict(list)
    for o in r.get('observations',[]): O[o['subject']].append(o)
    seen={}
    for q in Q:
        if 'why' in q and not q['why'] and q['v'] in('right','unread'): seen[(q['k'],q['t'])]=q
    sp=prep(pl,p)['sp']
    for k,q in seen.items():
        if q['v']!='unread': continue
        b=q['b']; N=[]
        for o in gather(pl,p)['glyph_box']:
            z=(o.get('detail') or {}).get('bbox_page_px')
            if not z or not o.get('value'): continue
            iw=min(z[2],b[2])-max(z[0],b[0]); ih=min(z[3],b[3])-max(z[1],b[1])
            if iw>.4*(b[2]-b[0]) and ih>.4*(b[3]-b[1]) and (z[2]-z[0])<4*sp: N.append((o['value'][0],round(o.get('score') or 0,2),o['subject']))
        names={n for n,_,_ in N}; kd='accent box' if any(n.startswith('articAccent') for n in names) else 'no box' if not N else '+'.join(sorted(names)); c[(pl,p,kd)]+=1
        for n,s,sb in N:
            if n.startswith('articAccent'): print(pl,p,J[k[0]]['bar'],J[k[0]]['name'],n,s,sb,[(v.get('quantity'),v.get('value'),v.get('status'),(v.get('reason') or v.get('rule') or v.get('why') or '')[:110]) for v in V.get(sb,[])])
print(c)
