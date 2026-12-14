import json,pickle,collections
V=pickle.load(open('V.pkl','rb')); by=pickle.load(open('by.pkl','rb'))
F=json.load(open('feat.json'))
def box(g):
    b=[x for x in by.get(g,[]) if x['quantity']=='glyph_box']
    return b[0]['detail']['bbox_page_px'] if b else None
acc=[]
for s,vs in V.items():
    for v in vs:
        if v['quantity']=='accidental_owner' and v['reason']!='is_a_key_signature_marker':
            acc.append((s,v,box(s)))
def staff(g): return tuple(g.split('/')[1:4])
for o in F:
    hb=box(o['rg']); sp=(hb[3]-hb[1]); cy=(hb[1]+hb[3])/2
    near=[]
    for s,v,b in acc:
        if staff(s)!=staff(o['rg']) or b is None: continue
        dx=(hb[0]-b[2])/sp; dy=((b[1]+b[3])/2-cy)/sp
        if -0.5<=dx<=3.0 and abs(dy)<=1.5:
            near.append((v['outcome'][:3], v['reason'], v['value']==o['rg'], round(dx,2), round(dy,2), v['detail'].get('alteration')))
    o['acc_near']=near
    o['acc_unbound_near']=any(n[0]!='dec' for n in near)
    o['acc_bound_other_near']=any(n[0]=='dec' and not n[2] for n in near)
    o['acc_mine']=any(n[2] for n in near)
    vs=V.get(o['rg'],[])
    o['acc_reason']=[v['reason'] for v in vs if v['quantity']=='accidental']
    o['head_stem']=[(v['outcome'][:3],v['reason']) for v in vs if v['quantity']=='head_stem']
    o['stem_dir']=[(v['outcome'][:3],v['reason']) for v in vs if v['quantity']=='stem_direction']
    o['np']=[(v['outcome'][:3],v['reason'],v['value']) for v in vs if v['quantity']=='notehead_position']
    o['owner']=[(v['outcome'][:3],v['reason']) for v in vs if v['quantity']=='glyph_owner']
json.dump(F,open('feat2.json','w'))
W=[o for o in F if o['verdict']=='wrong']; R=[o for o in F if o['verdict']=='right']
for o in W:
    if o['kind']=='accidental': print(o['where'],o['sub'],o['got'],o['acc_near'],o['acc_reason'])
for k in ['acc_unbound_near','acc_bound_other_near']:
    print(k, sum(o[k] for o in W), sum(o[k] for o in W if o['kind']=='accidental'), sum(o[k] for o in R))
