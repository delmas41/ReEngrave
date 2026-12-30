import json,collections,pickle,sys
SV='/private/tmp/claude-501/s/856574397030/scratchpad/l2726/reads/saved/'
out={}
for n,k in(('lit03','lit'),('lit45','lit'),('lit69','lit'),('bra35','bra'),('bra1314','bra'),('bra1819','bra')):
    r=json.load(open(SV+n+'.rec.json')); r=r.get('record',r)
    D=collections.defaultdict(lambda:dict(box={},pos={},ver=collections.defaultdict(list),lines={}))
    for o in r['observations']:
        p=o['subject'].split('/'); q=o['quantity']
        if len(p)<2: continue
        if q=='glyph_box': D[int(p[1])]['box'][o['subject']]=(o['value'][0] if isinstance(o['value'],list) else o['value'],o['detail']['bbox_page_px'])
        elif q in('notehead_staff_position','notehead_staff_position_ink'): D[int(p[1])]['pos'][(o['subject'],q)]=o['value']
        elif q=='staff_lines': D[int(p[1])]['lines'][o['subject']]=o['value']
    for v in r['verdicts']:
        p=v['subject'].split('/')
        if p[0]=='glyph' and v['quantity'] in('notehead_position','pitch','accidental','glyph_owner','notehead_is_not_a_notehead'): D[int(p[1])]['ver'][v['subject']].append((v['quantity'],v['outcome'],v['value'],v['reason']))
    for pg,d in D.items():
        d['ver']=dict(d['ver']); out[(k,pg)]=d; print(n,pg,len(d['box']),len(d['pos']),len(d['ver']),flush=True)
    del r
pickle.dump(out,open('own.pkl','wb'))
