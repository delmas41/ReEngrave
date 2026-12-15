import pickle,sys,json
S='/private/tmp/claude-501/s/939606582134/scratchpad/w/'
cache={}
for spec in sys.argv[1:]:
    pl,*k=spec.split(':'); k=tuple(map(int,k))
    if pl not in cache:
        byc,other=pickle.load(open(S+pl+'.pkl','rb')); idx={}
        for c,d in byc.items():
            for s,rows in d.items():
                for o in rows: idx[o['id']]=(s,o)
        cache[pl]=(byc,other,idx)
    byc,other,idx=cache[pl]
    lines=[o for o in other.get('staff/%d/%d/%d'%k[:3],[]) if o['quantity']=='staff_lines'][0]['value']
    for v in other.get('cell/%d/%d/%d/%d'%k,[]):
        if v['quantity']!='dynamic': continue
        dt=v.get('detail') or {}
        print('##',spec,v['outcome'],v.get('value'),v.get('reason'),'staff lines',lines[0],lines[-1])
        for w in dt.get('words',[]):
            print('   word',w.get('text'),'offsets',w.get('band_offsets'),'x',round(w.get('x_page') or 0))
            for L in w.get('letters',[]):
                s,o=idx.get(L,(None,None))
                if o: print('     ',L,s,o['value'][0],round(o['score'] or 0,2),[round(x) for x in o['detail']['bbox_page_px']])
        print('   ',{a:b for a,b in dt.items() if a!='words' and b})
