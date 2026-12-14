import json
F=json.load(open('feat.json'))
sigs={
 'resid>=0.25': lambda o: o.get('resid',0)>=0.25,
 'resid>=0.30': lambda o: o.get('resid',0)>=0.30,
 'resid>=0.35': lambda o: o.get('resid',0)>=0.35,
 'head_how!=alone': lambda o: o.get('head_how') not in ('alone',None),
 'head_how no_head_ink*': lambda o: str(o.get('head_how')).startswith('no_head_ink'),
 'mg_size>1': lambda o: (o.get('mg_size') or 1)>1,
 'stack_clipped': lambda o: bool(o.get('stack_clipped')),
 'fit_disagree': lambda o: bool(o.get('fit_disagree')),
 'strokes>1': lambda o: (o.get('n_strokes') or 1)>1,
 'strokes>2': lambda o: (o.get('n_strokes') or 1)>2,
 'conf<0.5': lambda o: (o.get('conf') or 1)<0.5,
 'conf<0.4': lambda o: (o.get('conf') or 1)<0.4,
 'conf<0.35': lambda o: (o.get('conf') or 1)<0.35,
 'far(fhlp)': lambda o: o.get('fhlp'),
}
W=[o for o in F if o['verdict']=='wrong']; R=[o for o in F if o['verdict']=='right']
WS=[o for o in W if o['kind'].startswith('step')]
print('%-24s %5s %5s %5s %6s'%('signal','wrong','step','right','r/w'))
for n,f in sigs.items():
    w=sum(map(bool,map(f,W))); ws=sum(map(bool,map(f,WS))); r=sum(map(bool,map(f,R)))
    print('%-24s %5d %5d %5d %6.1f'%(n,w,ws,r,r/max(w,1)))
