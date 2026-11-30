import json,sys,collections
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261127-night/"
M=json.load(open("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae5687ab12642caed/out/print/small-marks-claim/tremolo_or_note_12.manifest.json"))
T=M['tiles']
def rects(o):
    d=o.get("detail") or {};v=o.get("value");out=[]
    if isinstance(v,list) and len(v)==4 and all(isinstance(t,(int,float)) for t in v): out.append(v)
    for k in("area","bbox_page_px","bbox"):
        if isinstance(d.get(k),list) and len(d[k])==4 and all(isinstance(t,(int,float)) for t in d[k]): out.append(d[k])
    for b in d.get("stroke_boxes") or ():
        if isinstance(b,list) and len(b)==4: out.append(b)
    return out
def inter(a,b):
    ix=min(a[2],b[2])-max(a[0],b[0]);iy=min(a[3],b[3])-max(a[1],b[1]);return max(0,ix)*max(0,iy)
res=collections.defaultdict(list)
for pl in("brahms","litolff"):
    ts=[t for t in T if t['plate']==pl]
    for line in open(R+pl+"/observations.jsonl"):
        if '"claimed_area"' not in line and '"glyph_box"' not in line and 'stem_slash' not in line and 'tremolo' not in line and 'head_ink' not in line.lower(): continue
        o=json.loads(line)
        for t in ts:
            q=o['subject'].split('/')
            if len(q)<2 or not q[1].isdigit() or int(q[1])!=t['page']: continue
            b=t['page_box']; pad=[b[0]-5,b[1]-5,b[2]+5,b[3]+5]
            for r in rects(o):
                if inter(r,pad)>0:
                    res[t['tile']].append((o['quantity'],o.get('reader'),o['subject'],[round(x,1) for x in r],json.dumps(o.get('detail'))[:300],json.dumps(o.get('value'))[:100]));break
for t in sorted(res):
    print("=== tile",t,[tt for tt in T if tt['tile']==t][0]['page_box'])
    for x in res[t]: print("  ",x)
