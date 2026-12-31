import pickle,json,collections
ANS={'lit03':[1,2,3],'lit45':[5],'lit69':[7,9,8],'bra35':[4,5],'bra1314':[14]}
HOSTS={'lit03':'../probeEF/arm/litolff-fullsize.lit03','lit45':'../probeEF/arm/litolff-fullsize.lit45','lit69':'arm/litolff-fullsize.lit69','bra35':'../probeEF/arm/brahms.bra35','bra1314':'../l2743/arm/brahms.bra1419'}
L=json.load(open('../probeEF/led/ledger.json'))['lost']+json.load(open('led69/ledger.json'))['lost']
res=collections.Counter(); hits=[]
for n,pgs in ANS.items():
    o,v,a=pickle.load(open(n+'.pkl','rb'))
    plate='brahms' if n.startswith('bra') else 'litolff-fullsize'
    sp=28 if plate=='brahms' else 30.8
    sym=json.load(open(HOSTS[n]+'.symbols.json'))
    blue={h['rg']:h.get('blue') for h in sym['hosts']}
    written={h['rg'] for h in sym['hosts']}
    lost=collections.defaultdict(list)
    for r in L:
        if r['plate']==plate and r['page'] in pgs and r['loss']=='note: accidental only' and (r['evidence'] or {}).get('box'): lost[r['evidence']['box']].append(r)
    cells=collections.defaultdict(lambda:([],[]))
    for s,l in o.items():
        p=s.split('/')
        if p[0]!='glyph' or int(p[1]) not in pgs: continue
        for x in l:
            if x['quantity']=='glyph_box':
                c=x['value'][0] if isinstance(x['value'],list) else x['value']
                b=x['detail']['bbox_page_px']
                if c.startswith('accidental'): cells['/'.join(p[:5])][0].append((s,b))
                elif c.startswith('notehead') and s in written: cells['/'.join(p[:5])][1].append((s,b))
    for ck,(signs,heads) in cells.items():
        used=set()
        for s,b in heads:
            chord=[(s2,b2) for s2,b2 in heads if abs((b2[0]+b2[2])/2-(b[0]+b[2])/2)<=1.4*sp and abs((b2[1]+b2[3])/2-(b[1]+b[3])/2)<=4.5*sp]
            key=tuple(sorted(x[0] for x in chord))
            if len(chord)<2 or key in used: continue
            used.add(key)
            lx=min(x[1][0] for x in chord)
            ys=[(x[1][1]+x[1][3])/2 for x in chord]
            col=[(s3,b3) for s3,b3 in signs if 0<=lx-b3[2]+0.3*sp<=2.8*sp and min(ys)-2.5*sp<=(b3[1]+b3[3])/2<=max(ys)+2*sp]
            stacked=any(abs((a1[1]+a1[3])/2-(a2[1]+a2[3])/2)>=0.7*sp for _,a1 in col for _,a2 in col) or any((a1[3]-a1[1])>=4.0*sp for _,a1 in col)
            if not stacked: continue
            res['chords_with_stacked_column_'+plate]+=1
            for s2,b2 in chord:
                vs={z['quantity']+':'+str(z.get('reason')) for z in v.get(s2,[])}
                printed=any('accidental:' in x and ('printed' in x or 'sign_read' in x or 'sign_by' in x) for x in vs)
                if printed: res[plate,'note has a sign']+=1; continue
                if blue.get(s2): res[plate,'already blue','lost' if s2 in lost else 'right']+=1
                else:
                    res[plate,'would turn blue','lost' if s2 in lost else 'right']+=1
                    if s2 in lost: hits.append((plate,lost[s2][0]['where']))
for k,x in sorted(res.items(),key=str): print(k,x)
print(hits)
