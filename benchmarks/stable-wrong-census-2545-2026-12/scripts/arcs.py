import pickle,sys,json
S='/private/tmp/claude-501/s/939606582134/scratchpad/w/'
cache={}
for spec in sys.argv[1:]:
    pl,*k=spec.split(':'); k=tuple(map(int,k))
    if pl not in cache: cache[pl]=pickle.load(open(S+pl+'.pkl','rb'))
    byc,other=cache[pl]
    print('#####',spec)
    for s,rows in sorted(byc.get(k,{}).items(),key=lambda x:int(x[0].split('/')[-1])):
        b=[o for o in rows if o['quantity']=='glyph_box']
        if not b or b[0]['value'][0] not in ('tie','slur'): continue
        b=b[0]
        vs=[o for o in rows if o['quantity'] in ('arc_kind','tie_pair','arc_is_not_an_arc','arc_owner','system_arc')]
        print('  %s %s %.2f %s | %s'%(s.split('/')[-1],b['value'][0],b['score'] or 0,b['value'][1:],' ; '.join('%s=%s %s/%s'%(o['quantity'],o.get('outcome') or '',json.dumps(o.get('value'))[:90],o.get('reason')) for o in vs)))
