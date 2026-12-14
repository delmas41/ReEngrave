import json
F=json.load(open('feat2.json')); C=json.load(open('cross.json'))
for o in F: o.update({('x_'+k):v for k,v in C.get(o['rg'],{}).items()})
json.dump(F,open('feat3.json','w'))
W=[o for o in F if o['verdict']=='wrong']; R=[o for o in F if o['verdict']=='right']
sigs={
 'clash': lambda o: o.get('x_clash',0)>0,
 'clash & !own_signed': lambda o: o.get('x_clash',0)>0 and not o.get('x_own_signed'),
 'clash_signed & !own': lambda o: o.get('x_clash_signed',0)>0 and not o.get('x_own_signed'),
 'clash & no agree': lambda o: o.get('x_clash',0)>0 and o.get('x_agree',0)==0,
 'clash>agree & !own': lambda o: o.get('x_clash_staves',0)>o.get('x_agree_staves',0) and not o.get('x_own_signed'),
 'clash>=agree & !own': lambda o: o.get('x_clash_staves',0)>=o.get('x_agree_staves',0) and o.get('x_clash',0)>0 and not o.get('x_own_signed'),
}
for n,f in sigs.items():
    w=[o for o in W if f(o)]; r=[o for o in R if f(o)]
    print('%-24s wrong %2d (acc %2d step %2d) right %3d'%(n,len(w),sum(o['kind']=='accidental' for o in w),sum(o['kind'].startswith('step') for o in w),len(r)))
for o in W: print(o['kind'],o['where'],o['sub'],o['got'],{k:v for k,v in o.items() if k.startswith('x_')})
