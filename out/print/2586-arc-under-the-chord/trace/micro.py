import re
exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2586/trace3.py').read().split("rows=[]")[0])
pos={o['subject']:o['detail'].get('rounded') for o in obs if o['quantity']=='notehead_staff_position'}
pv={}
for v in vs:
    if v['quantity']=='pitch' and v['outcome']=='decided': pv[v['subject']]=v['value']
host_by_rg=collections.defaultdict(list)
for h in hosts:
    if h['kind']=='note': host_by_rg[h['rg']].append(h)
truth={}
for tf in tfiles:
    d=json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2586/base/%s.json'%tf))
    for it in d['items']:
        if it['kind'] in ('tie','pitch'):
            bar=it['where'].split('bar ')[1].split()[0]; part=it['where'].split(' bar')[0]
            truth[(it['kind'],it['page'],it['system'],it['staff'],bar,it['sub'])]=it
def heads_in(p,s,st,c):
    pre='glyph/%d/%d/%d/%d/'%(p,s,st,c)
    out=[]
    for k,o in gb.items():
        if k.startswith(pre) and o['detail'].get('category')=='notehead' and k in pos:
            b=o['detail']['bbox_page_px']; out.append(dict(key=k,cx=(b[0]+b[2])/2,cy=(b[1]+b[3])/2,pos=pos[k]))
    return out
def first_col(hs):
    if not hs: return []
    x=min(h['cx'] for h in hs); return [h for h in hs if h['cx']-x < 12]
def last_col(hs):
    if not hs: return []
    x=max(h['cx'] for h in hs); return [h for h in hs if x-h['cx'] < 12]
from fractions import Fraction
OF=lambda x: float(Fraction(x))
def verdict_of(A):
    hs=host_by_rg.get(A) or []
    if not hs: return 'A not written'
    h=hs[0]; p,s,st=[int(x) for x in A.split('/')[1:4]]
    sub='beat %s %s'%(h['onset'] if '/' not in h['onset'] else h['onset'], None)
    for (k,pp,ss,stt,bar,sb),it in truth.items():
        if k=='tie' and pp==p and ss==s and stt==st and bar==h['measure'] and abs(it['t']-OF(h['onset']))<1e-6 and P(sb.split()[-1])==h['pitch']:
            return 'truth '+it['truth']+' / file '+(it['got'] or '-')
    for (k,pp,ss,stt,bar,sb),it in truth.items():
        if k=='pitch' and pp==p and ss==s and stt==st and bar==h['measure'] and abs(it['t']-OF(h['onset']))<1e-6 and it['got']==it['truth'] and P(sb.split()[-1])==h['pitch']:
            return 'truth NOT tied'
    return 'no truth for A'
props=[]
DBG=os.environ.get('DBG','').split(',')
for p in pages:
    for r in runs_by_page.get(p,[]):
        if r['status']!='abstained': continue
        o=parows[r['row']]['detail']; sp=o['space_page_px']
        for bound,free in (('left','right'),('right','left')):
            A=(r.get(bound) or {}).get('head'); fs=r.get(free) or {}
            if not A or fs.get('head') or fs.get('edge'): continue
            pa,sa,sta,ca=[int(x) for x in A.split('/')[1:5]]
            ex=o['ends'][1 if free=='right' else 0][0]
            if bound=='left':
                cb=cells.get('cell/%d/%d/%d/%d'%(pa,sa,sta,ca)); col=first_col(heads_in(pa,sa,sta,ca+1))
                if not cb or not col: continue
                xbar=cb[2]; ok= xbar-1.5*sp <= ex <= min(h['cx'] for h in col)+1.0*sp
            else:
                cb=cells.get('cell/%d/%d/%d/%d'%(pa,sa,sta,ca-1)); col=last_col(heads_in(pa,sa,sta,ca-1))
                if not cb or not col: continue
                xbar=cb[2]; ok= max(h['cx'] for h in col)-1.0*sp <= ex <= xbar+1.5*sp
            if DBG and r['row'] in DBG: print('DBG',r['row'],bound,A,pos.get(A),'ex',ex,'xbar',xbar,'col',[(h['key'],h['pos'],round(h['cx'])) for h in col],ok)
            if not ok: continue
            same=[h for h in col if pv.get(h['key']) and pv.get(h['key'])==pv.get(A)]
            if len(same)!=1: continue
            B=same[0]['key']
            start,stop=(A,B) if bound=='left' else (B,A)
            props.append((r['row'],r.get('why'),fs.get('unbound'),start,stop,verdict_of(start)))
for x in props: print(plate, *x)
print('N',len(props), collections.Counter(x[-1].split(' / ')[0] for x in props))
