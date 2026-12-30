"""pop.pkl: per page boxes (heads, accidentals), staff lines; per truth note one row."""
import json,glob,pickle,collections,re,os
N='/private/tmp/claude-501/s/856574397030/scratchpad/probeEH/nj/'
out={}
for d in ['lit03','lit45','lit69','bra01','bra35','bra1314','bra1819']:
    mr=[x for x in glob.glob(N+d+'/read.mini-record.json')]
    src=mr[0] if mr else '/private/tmp/claude-501/s/856574397030/scratchpad/l2743/arm/brahms.bra01.mini-record.json'
    r=json.load(open(src)); 
    pages=[int(re.search(r'\.p(\d+)\.',f).group(1)) for f in glob.glob(N+d+'/journey*.jsonl')]
    k='lit' if d.startswith('lit') else 'bra'
    B=collections.defaultdict(dict);SL=collections.defaultdict(dict)
    for o in r['observations']:
        p=o['subject'].split('/')
        if len(p)<2 or p[1] not in map(str,pages): continue
        if o['quantity']=='glyph_box': B[int(p[1])][o['subject']]=(o['value'][0] if isinstance(o['value'],list) else o['value'],o['detail']['bbox_page_px'])
        elif o['quantity']=='staff_lines': SL[int(p[1])][o['subject']]=(o['value'],o.get('detail'))
    V=collections.defaultdict(dict)
    for v in r['verdicts']:
        if v['quantity'] in('accidental_owner','accidental','accidental_is_not_an_accidental','pitch') and v['subject'].split('/')[1] in map(str,pages):
            V[int(v['subject'].split('/')[1])].setdefault(v['subject'],[]).append((v['quantity'],v.get('value'),v.get('reason')))
    for f in glob.glob(N+d+'/journey*.jsonl'):
        pg=int(re.search(r'\.p(\d+)\.',f).group(1))
        J=[]
        for l in open(f):
            j=json.loads(l)
            J.append(dict(sys=j['system'],staff=j['staff'],cell=j['cell'],ins=j['instrument'],bar=j['bar'],t=j['beat'],his=j['his'],mark=j['mark'],places=j['places'],need=j['inputs'].get('sign_need'),kind=j['inputs'].get('sign_kind'),clef=j['inputs'].get('clef_in_force'),key=(j['inputs'].get('key_signature')or{}).get('value'),ex=j['pitch']['EXPORT'],final=j['final'],boxes=j['inputs'].get('sign_boxes'),slid=j['slid'],signG=j['pitch']['GATHER'].get('sign')))
        out[(k,pg)]=dict(boxes=B[pg],lines=SL[pg],notes=J,ver=V[pg])
        print(k,pg,len(B[pg]),len(SL[pg]),len(J),collections.Counter(str(j['need'])[:12] for j in J),collections.Counter(j['ex'].get('as') for j in J),flush=True)
pickle.dump(out,open(N+'../pop.pkl','wb'))
