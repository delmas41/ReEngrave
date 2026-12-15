"""(b) refused rests on two-player wind staves (outside / stroke / stem): twin elsewhere?, height, over the other player's notes?"""
import pickle,sys,json,collections
exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/2549/census.py').read().split("bars=[]; rests=[]")[0])
# all rests anywhere, page boxes
allrest=[]
for g,r in V['rest_is_not_a_rest'].items():
    bb=ybox(g)
    if bb: allrest.append((g,bb,r))
bypage=collections.defaultdict(list)
for g,bb,r in allrest: bypage[g.split('/')[1]].append((g,bb,r))
heads=collections.defaultdict(list)   # cell -> live head boxes
for g,b in box.items():
    if not g.startswith('glyph/'): continue
    v=b.get('value'); 
    if not v or not str(v[0]).startswith('notehead'): continue
    if refused('notehead_is_not_a_notehead',g): continue
    bp=b['detail'].get('bbox_page_px')
    if bp: heads[cell_of(g)].append([float(x) for x in bp])
def iou(a,b):
    ix=max(0,min(a[2],b[2])-max(a[0],b[0])); iy=max(0,min(a[3],b[3])-max(a[1],b[1])); i=ix*iy
    u=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i
    return i/u if u>0 else 0
out=[]
for g,bb,r in allrest:
    st=staff_of(g)
    if st not in two_player: continue
    reason=r['reason']; ref=r['outcome']=='decided' and r['value'] is True
    cls=(box.get(g) or {}).get('value',[None])[0]
    twin=None
    for g2,bb2,r2 in bypage[g.split('/')[1]]:
        if staff_of(g2)==st or iou(bb,bb2)<0.5: continue
        twin=(g2, r2['reason'])
        if r2['reason']=='rest': break
    sp=spacing.get(st) or 1
    hs=heads.get(cell_of(g),[])
    xc=(bb[0]+bb[2])/2
    near=[h for h in hs if abs((h[0]+h[2])/2-xc)<1.5*sp]
    rel=None
    if near:
        yc=(bb[1]+bb[3])/2; hy=[(h[1]+h[3])/2 for h in near]
        rel='above' if yc<min(hy) else 'below' if yc>max(hy) else 'between'
    out.append({'g':g,'reason':reason,'refused':ref,'cls':cls,'step':step(g),'twin':twin,'rel':rel,'n_near':len(near),
                'beyond':(r.get('detail') or {}).get('beyond_the_band_spaces'),'sih':(r.get('detail') or {}).get('stroke_into_head')})
json.dump(out,open(mvt+'_rests.json','w'),default=str)
for rs in ('rest_outside_its_staff','rest_stroke_into_a_head','rest_has_a_stem'):
    sel=[o for o in out if o['reason']==rs]
    tw=collections.Counter('twin read as rest' if o['twin'] and o['twin'][1]=='rest' else 'twin refused' if o['twin'] else 'no twin' for o in sel)
    print(mvt,rs,len(sel),dict(tw),'rel to own heads within 1.5sp:',dict(collections.Counter(o['rel'] for o in sel if not (o['twin'] and o['twin'][1]=='rest'))))
read=[o for o in out if o['reason']=='rest' and o['step'] is not None]
print(mvt,'read rests on such staves:',len(read),'step>8 (above top line):',sum(1 for o in read if o['step']>8),'step<0:',sum(1 for o in read if o['step']<0), 'read rests above heads nearby:',sum(1 for o in read if o['rel']=='above'))
