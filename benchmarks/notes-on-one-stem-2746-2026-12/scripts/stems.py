import json,collections,pathlib
from tools.omr.staged import judged as J
W='/private/tmp/claude-501/s/856574397030/scratchpad/probeEF'; S='/private/tmp/claude-501/s/856574397030/scratchpad/l2726/reads/saved'
A='/private/tmp/claude-501/s/856574397030/scratchpad/l2743/arm'
B1='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/claim-readout-slices-bra01.unset/observations.jsonl'
SETS=[('litolff-fullsize',[1,2,3],S+'/lit03.rec.json',W+'/arm/litolff-fullsize.lit03'),('litolff-fullsize',[5],S+'/lit45.rec.json',W+'/arm/litolff-fullsize.lit45'),
('brahms',[4,5],S+'/bra35.rec.json',W+'/arm/brahms.bra35'),('brahms',[14],S+'/bra1314.rec.json',A+'/brahms.bra1419'),('brahms',[1],B1,A+'/brahms.bra01')]
out=[]
for plate,pages,rec,arm in SETS:
    sym=json.load(open(arm+'.symbols.json')); mini=json.load(open(arm+'.mini-record.json'))
    written={h['rg']:h for h in sym['hosts']+sym.get('unprinted',[]) if h.get('rg')}
    fates=sym.get('export_fates',{})
    boxes={o['subject']:o['detail']['bbox_page_px'] for o in mini['observations'] if o['quantity']=='glyph_box'}
    cls={o['subject']:o['value'][0] for o in mini['observations'] if o['quantity']=='glyph_box'}
    nh={v['subject']:(str(v.get('value')),v.get('reason')) for v in mini['verdicts'] if v['quantity']=='notehead_is_not_a_notehead'}
    stems=[]
    if rec.endswith('.jsonl'):
        for l in open(rec):
            if '"note_stem"' in l:
                o=json.loads(l)
                if o['quantity']=='note_stem': stems.append(o)
    else:
        stems=[o for o in J.iter_array(pathlib.Path(rec),'observations') if o['quantity']=='note_stem']
    for o in stems:
        pg=int(o['subject'].split('/')[1])
        if pg not in pages: continue
        d=o['detail']; hs=[h['key'] for h in d.get('heads',[])]
        # keys of this staff: the staff of the majority of written heads
        w=[k for k in hs if k in written]
        out.append(dict(plate=plate,page=pg,stem=o['value'],x=d['x'],heads=[dict(k=k,written=k in written,pitch=written.get(k,{}).get('pitch'),cls=cls.get(k),box=boxes.get(k),fate=(fates.get(k) or {}).get('why'),nh=nh.get(k)) for k in hs]))
json.dump(out,open(W+'/stems.json','w'),default=str)
print(len(out))
def iou(a,b):
    x=max(0,min(a[2],b[2])-max(a[0],b[0])); y=max(0,min(a[3],b[3])-max(a[1],b[1])); i=x*y
    s=min((a[2]-a[0])*(a[3]-a[1]),(b[2]-b[0])*(b[3]-b[1])); return i/s if s else 0
c=collections.Counter(); n2=collections.Counter(); lost=[]
for s in out:
    hs=[h for h in s['heads'] if h['box']]
    if len(hs)<2: continue
    pl=s['plate'][0].upper()
    n2[(pl,'stems with 2+ head boxes')]+=1
    w=[h for h in hs if h['written']]
    if not w: n2[(pl,'no head written')]+=1; continue
    for h in hs:
        if h['written']: n2[(pl,'box written')]+=1; continue
        staff=h['k'].split('/')[1:4]
        same=[x for x in w if x['k'].split('/')[1:4]==staff]
        covered=any(iou(h['box'],x['box'])>0.5 for x in w)
        reason=h['fate'] or (h['nh'][1] if h['nh'] and h['nh'][0]=='True' else 'no_fate')
        kind='overlaps a written head' if covered else 'alone at its height'
        c[(pl,kind,reason,'same staff' if same else 'other staff only')]+=1
        if not covered: lost.append((s['plate'],h['k'],reason,h['cls'],s['stem'],bool(same)))
print(n2)
for k,v in sorted(c.items(),key=lambda x:(x[0][0],x[0][1],-x[1])): print(v,k)
json.dump(lost,open(W+'/dropped_alone.json','w'))
