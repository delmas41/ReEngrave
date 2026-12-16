import pickle,json,collections,sys
d=pickle.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/2560/litolff_night.pkl','rb'));K=d['kept']
C=json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/2560/litolff_census.json'))
T=json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/2560/tags.json'))
def final(rows):
    sup={r.get('supersedes') for r in rows if r.get('supersedes')}
    return {r['subject']:r for r in rows if r['id'] not in sup}
dur=final([r for r in K['duration'] if r['_k']=='v'])
own=final([r for r in K['glyph_owner'] if r['_k']=='v'])
nn=final(K['notehead_is_not_a_notehead']); rr=final(K['rest_is_not_a_rest'])
ev={r['subject']:r for r in K['event']}; vo=final(K['voices'])
box={r['subject']:r for r in K['glyph_box']}
def gs(cell,g): return 'glyph/'+'/'.join(cell.split('/')[1:])+'/%d'%g
out={}
for b in C['bars']:
    g=b.get('group') or ''
    if not (g.startswith('D') or g.startswith('E')): continue
    cell=b['cell']; staff='staff/'+'/'.join(cell.split('/')[1:4])
    e=ev.get(cell); v=vo.get(cell)
    evs=(e['value']['events'] if e else [])
    ow=set((e['detail'] or {}).get('owned_by_another_staff') or ()) if e else set()
    vgl=[x for vg in ((v['value'] or {}).get('voices') or []) for x in vg] if v else []
    rows=[]
    for ee in evs:
        for gl in ee['glyphs']:
            s=gs(cell,gl); o=own.get(s); d_=dur.get(s)
            rows.append(dict(g=gl,kind=ee['kind'],cls=(box[s]['value'][0] if s in box else '?'),
              owner=(o['value'] if o and o['outcome']=='decided' else None),oreason=o and o['reason'],omargin=o and o['margin'],
              ownerlist=(o or {}).get('detail',{}).get('page_owner_candidates'),
              in_ow=gl in ow, dur=(d_['outcome'],d_['reason']) if d_ else None, refused=(nn.get(s) or rr.get(s) or {}).get('value')))
    out[cell]=dict(group=g[:1],staff=staff,name=b['name'],state=b['state'],target=b['target'],sums=b['sums'],vreason=v and v['reason'],voices=(v['value'] or {}).get('voices') if v else None,ow=sorted(ow),rows=rows,tags=T.get(cell,[]))
json.dump(out,open('de.json','w'),indent=0,default=str)
n=collections.Counter()
for c,o in out.items():
    other=[r for r in o['rows'] if r['owner'] and r['owner']!=o['staff']]
    und=[r for r in o['rows'] if not r['owner'] and r['kind']!='rest']
    inv=[r for r in other if r['g'] in sum(o['voices'] or [],[])]
    n[(o['group'],'has other-owned',bool(other))]+=1
    n[(o['group'],'ow list nonempty',bool(o['ow']))]+=1
    n[(o['group'],'other-owned in voices',bool(inv))]+=1
print(sorted(n.items()))
