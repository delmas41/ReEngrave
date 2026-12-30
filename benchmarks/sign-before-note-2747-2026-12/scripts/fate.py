import pickle,json,collections,re
ANS={'lit03':[1,2,3],'lit45':[5],'lit69':[7,9,8],'bra35':[4,5],'bra1314':[14]}
L=json.load(open('../probeEF/led/ledger.json'))['lost']+json.load(open('led69/ledger.json'))['lost']
tot=collections.defaultdict(collections.Counter); stk=collections.defaultdict(collections.Counter)
for n,pgs in ANS.items():
    o,v,a=pickle.load(open(n+'.pkl','rb'))
    plate='Lit' if n.startswith('lit') else 'Bra'
    boxes=collections.defaultdict(list)
    for s,l in o.items():
        p=s.split('/')
        if p[0]!='glyph' or int(p[1]) not in pgs: continue
        for x in l:
            if x['quantity']=='glyph_box':
                c=x['value'][0] if isinstance(x['value'],list) else x['value']
                if c.startswith('accidental'): boxes['/'.join(p[:5])].append((s,x['detail']['bbox_page_px']))
    sp=28 if plate=='Bra' else 30.8
    for cell,bs in boxes.items():
        for s,b in bs:
            vs={z['quantity']:z for z in v.get(s,[])}
            ref=vs.get('accidental_is_not_an_accidental')
            own=vs.get('accidental_owner')
            hasp=any(x['quantity']=='accidental_staff_position' for x in o.get(s,[]))
            if ref and str(ref.get('value'))=='True': f='refused:'+str(ref.get('reason'))
            elif own and own.get('value') is not None: f='tied to a note'
            elif own: f='left open:'+str(own.get('reason'))
            elif not hasp: f='no line or space filed (nothing more happens)'
            else: f='other'
            tot[plate][f]+=1
            cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
            st=False
            for s2,b2 in bs:
                if s2==s: continue
                c2x,c2y=(b2[0]+b2[2])/2,(b2[1]+b2[3])/2
                ix=max(0,min(b[2],b2[2])-max(b[0],b2[0]));iy=max(0,min(b[3],b2[3])-max(b[1],b2[1]))
                iou=ix*iy/((b[2]-b[0])*(b[3]-b[1])+(b2[2]-b2[0])*(b2[3]-b2[1])-ix*iy+1e-9)
                if abs(cx-c2x)<=1.8*sp and 0.7*sp<=abs(cy-c2y)<=4*sp and iou<0.3: st=True
            if own and own.get('value') is not None:
                lost=any((r['evidence'] or {}).get('box')==own['value'] and r['loss']=='note: accidental only' and r['plate']==('brahms' if plate=='Bra' else 'litolff-fullsize') and r['page'] in pgs for r in L)
                stk[plate][('stacked' if st else 'alone','lost' if lost else 'not lost')]+=1
for k in tot: print(k,dict(tot[k])); print(k,dict(stk[k]))
