import json,pickle,numpy as np,collections,csv
OUT="/private/tmp/claude-501/trace-slash/"
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261127-night/"
M=json.load(open("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae5687ab12642caed/out/print/small-marks-claim/tremolo_or_note_12.manifest.json"))
strokes,claims=pickle.load(open(OUT+"sc.pkl","rb"))
tiles={t['glyph']:t['tile'] for t in M['tiles']}
pages={(t['plate'],t['page']) for t in M['tiles']}
sean={1:"slash",2:"slash",3:"slash",4:"half note",5:"slash",6:"slash",7:"slash",8:"slash",9:"slash",10:"slash",11:"slash",12:"slash"}
def ov(a,b):
    ix=min(a[2],b[2])-max(a[0],b[0]);iy=min(a[3],b[3])-max(a[1],b[1]);return max(0,ix)*max(0,iy)
# head boxes on those pages
heads=collections.defaultdict(dict)
written=set()
for pl in("brahms","litolff"):
    for line in open(R+pl+"/observations.jsonl"):
        if '"glyph_box"' in line and '"notehead' in line:
            o=json.loads(line);q=o['subject'].split("/")
            if len(q)==6 and (pl,int(q[1])) in pages and (o['value'][0].startswith('notehead')):
                heads[(pl,int(q[1]))][o['subject']]=(o['detail']['bbox_page_px'],o['value'][0],o['reader'])
    # verdicts: refused heads and written durations
    refused=set();dur={}
    sup=set();vv=[json.loads(l) for l in open(R+pl+"/verdicts.jsonl") if '"notehead_is_not_a_notehead"' in l or '"quantity": "duration"' in l]
    sup={v['supersedes'] for v in vv if v.get('supersedes')}
    for v in vv:
        if v['id'] in sup: continue
        if v['quantity']=="notehead_is_not_a_notehead" and v['value'] is True: refused.add(v['subject'])
        if v['quantity']=="duration" and v['outcome'] in("decided","narrowed") and v['subject'].startswith("glyph/") : dur[v['subject']]=v['outcome']
    for s in dur:
        if s not in refused: written.add((pl,s))
rows=[]
for (pl,pg),hs in heads.items():
    z=None
    cl=claims[(pl,pg)]
    # load ink around each head lazily from the page crops only for tiles; for other heads we use stroke-box overlap only (no raster)
    for g,(bb,cls,rd) in hs.items():
        for o in cl:
            d=o['detail'];a=d['area']
            if ov(bb,a)<=0.25*(bb[2]-bb[0])*(bb[3]-bb[1]): continue
            held=[strokes[(pl,pg,i)] for i in d['page_strokes']]
            # share of the box's area inside the claim's non-stem stroke boxes (box-based; used only to RANK, ink measured for tiles below)
            sb=d['stem_box'];sx0,sx1=sb[0],sb[0]+sb[2]
            hb=bb
            left=hb[0]<sx0-2;right=hb[2]>sx1+2
            cl_left=any(h[1][2]<=sx0+1 for h in held);cl_right=any(h[1][0]>=sx1-1 for h in held)
            rows.append(dict(plate=pl,page=pg,glyph=g,tile=tiles.get(g,""),cls=cls,reader=rd,written=(pl,g) in written,box=[round(v) for v in bb],
                 box_sides=("L" if left else "")+("R" if right else ""),claim_sides=("L" if cl_left else "")+("R" if cl_right else ""),claim_area=a,
                 claim_both=cl_left and cl_right,head_ink=None))
print(len(rows))
json.dump(rows,open(OUT+"probe_rows.json","w"))
by=collections.Counter()
for r in rows:
    by[(r['plate'],r['page'],r['tile']!="",r['written'])]+=1
for k,v in sorted(by.items(),key=str): print(k,v)
