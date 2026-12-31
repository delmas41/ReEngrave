import pickle,json
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
for arm in('.off',''):
    k=pickle.load(open(P+'bra2425'+arm+'.slim.pkl','rb')); print('=====','OFF' if arm else 'ON')
    ps={r['detail'].get('ordinal'):r for r in k['observations'] if r['quantity']=='page_stroke' and r['subject'].split('/')[1]=='25'}
    for nm,(x0,y0,x1,y1) in dict(cello=(2516,3569,2525,3578),violin=(2514,2800,2525,2811),bassoon=(1498,1330,1511,1347)).items():
        for r in k['observations']+k['abstentions']:
            d=r.get('detail') or {}
            if r['subject'].split('/')[1]!='25': continue
            if r['quantity']=='claimed_area':
                b=d.get('rect') or r.get('value')
                if not(isinstance(b,list) and len(b)==4 and all(isinstance(t,(int,float)) for t in b) and b[0]<x1 and b[2]>x0 and b[1]<y1 and b[3]>y0): continue
                own=d.get('own_ink') or {}
                strokes=list(d.get('page_strokes') or ())+list(own.get('page_strokes') or ())
                hit=[(s,[round(v) for v in ps[s]['detail']['bbox_page_px']]) for s in strokes if s in ps and ps[s]['detail'].get('bbox_page_px') and (lambda q:q[0]<x1 and q[2]>x0 and q[1]<y1 and q[3]>y0)(ps[s]['detail']['bbox_page_px'])]
                print(nm,r['id'],d.get('owner'),d.get('source'),d.get('unit'),d.get('text'),[round(v) for v in b],'strokes on the dot',hit, 'own keys',list(own)[:8])
            if r['quantity']=='note_mark':
                b=d.get('bbox_page_px') or [0,0,0,0]
                if b[0]<x1 and b[2]>x0 and b[1]<y1 and b[3]>y0: print(nm,'  MARK',r['id'],r['value'],{a:v for a,v in d.items() if a not in('ink','page_strokes')} )
