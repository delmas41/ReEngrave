import sys,gzip,json
S='/private/tmp/claude-501/s/939606582134/scratchpad/'
x=sys.argv[1]; subs=sys.argv[2].split(','); f=sys.argv[3] if len(sys.argv)>3 else S+f'l2715/{x}.full.json.gz'
d=json.load(gzip.open(f)); d=d if isinstance(d,list) else d['verdicts']
for s in subs:
    print('==',s)
    for v in d:
        if v['subject']=='glyph/'+s:
            de=v.get('detail') or {}; print('  ',v['quantity'],'=',json.dumps(v.get('value'))[:110],'|',v.get('reason'),'|',json.dumps({k:de[k] for k in list(de)[:8] if len(json.dumps(de[k]))<120})[:230])
