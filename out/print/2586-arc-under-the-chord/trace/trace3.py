import re
import json, sys, collections
exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2586/trace.py').read().split("for tf in tfiles:")[0])
part_of={}
for h in hosts:
    k=tuple(int(x) for x in h['rg'].split('/')[1:4]); part_of.setdefault(k,collections.Counter())[h['part']]+=1
part_of={k:v.most_common(1)[0][0] for k,v in part_of.items()}
def flat(x):
    if isinstance(x,(list,tuple)):
        for y in x: yield from flat(y)
    elif isinstance(x,str): yield x
def keys_side(r,side):
    sd=r.get(side) or {}
    ks=set()
    if sd.get('head'): ks.add(sd['head'])
    ks|=set(k for k in flat(sd.get('candidates') or []) if k.startswith('glyph'))
    if sd.get('was'): ks.add(sd['was'])
    return ks
def P(x):
    m=re.match(r'([A-G])(bb|b|##|#)?(-?\d+)$',x); a={'b':'-1','bb':'-2','#':'1','##':'2'}.get(m.group(2) or '','')
    return m.group(1)+a+m.group(3)
def hosts_for(p,s,st,bar,pitch,t):
    pt=part_of.get((p,s,st))
    return [h for h in hosts if h['kind']=='note' and h['part']==pt and h['measure']==str(bar) and h['pitch']==P(pitch) and abs(float(eval(h['onset']) if '/' in h['onset'] else float(h['onset']))-t)<1e-6]
def label(rr, gids):
    if rr['status']=='written': return 'WRITTEN_'+str(rr.get('kind'))
    w=rr.get('why')
    if w=='end_unbound':
        sides=[]
        for side in ('left','right'):
            sd=rr.get(side) or {}
            if sd.get('unbound'): sides.append(side[0]+':'+sd['unbound'])
            elif sd.get('edge'): sides.append(side[0]+':edge')
        return 'UNBOUND['+','.join(sides)+']'
    return 'ABST_'+str(w)
rows=[]
for tf in tfiles:
    d=json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2586/base/%s.json'%tf))
    for it in d['items']:
        if it['kind']!='tie' or it['verdict']=='right': continue
        p,s,st,c=it['page'],it['system'],it['staff'],it['cell']
        pitch=it['sub'].split()[-1]; t=it['t']
        bar=int(it['where'].split('bar ')[1].split()[0])
        hs=hosts_for(p,s,st,bar,pitch,t); gids=set(h['rg'] for h in hs)
        nxt=hosts_for(p,s,st,bar+1,pitch,0.0) or [h for h in hosts if h['kind']=='note' and h['measure']==str(bar+1) and h['pitch']==P(pitch) and h['part']==part_of.get((p,s,st))]
        ev=[]
        for r in runs_by_page.get(p,[]):
            if (keys_side(r,'left')|({r['start']} if r.get('start') else set())) & gids:
                ev.append(('from', r['row'], label(r,gids), r.get('kind'), r.get('stop')))
        old=[(g,v['outcome'],v.get('reason'),(v.get('value') or {}).get('stop')) for g,v in tp.items() if isinstance(v.get('value'),dict) and v['value'].get('start') in gids]
        rows.append(dict(tf=tf, where=it['where'], sub=it['sub'], verdict=it['verdict'], flag=it.get('flag'), seen=it.get('seen'),
             host=sorted(gids), host_tie=[h['sub'].get('tie') for h in hs], host_voice=[h['voice'] for h in hs], host_type=[h['type'] for h in hs],
             next=[(h['rg'],h['onset'],h['voice'],h['sub'].get('tie')) for h in nxt], runs=ev, old=old))
json.dump(rows,open('/private/tmp/claude-501/s/939606582134/scratchpad/l2586/ties_%s.json'%plate,'w'),indent=1)
for r in rows:
    print(r['tf'][-2:], r['verdict'][:5], r['where'], r['sub'], '| host', r['host'], r['host_type'], r['host_tie'], 'v', r['host_voice'], '| next', r['next'])
    for e in r['runs']: print('      RUN', e)
    for e in r['old']: print('      OLD', e)
