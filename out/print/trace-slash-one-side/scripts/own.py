import json,pickle,collections
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261127-night/"
OUT="/private/tmp/claude-501/trace-slash/"
M=json.load(open("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae5687ab12642caed/out/print/small-marks-claim/tremolo_or_note_12.manifest.json"))
strokes,claims=pickle.load(open(OUT+"sc.pkl","rb"))
def ov(a,b):
    ix=min(a[2],b[2])-max(a[0],b[0]);iy=min(a[3],b[3])-max(a[1],b[1]);return max(0,ix)*max(0,iy)
T={t['tile']:t for t in M['tiles']}
# strokes mostly inside the box
inside={}
for t in T.values():
    hb=t['page_box'];s=[]
    for (pl,pg,i),(k,b,th,ln,an,comp) in strokes.items():
        if pl==t['plate'] and pg==t['page']:
            a=(b[2]-b[0])*(b[3]-b[1])
            if a>0 and ov(b,hb)/a>=0.5: s.append(i)
    inside[t['tile']]=s
    cl=[o for o in claims[(t['plate'],t['page'])] if ov(o['detail']['area'],hb)>0]
    held=set();[held.update(o['detail']['page_strokes']) for o in cl]
    print("tile",t['tile'],"strokes >=half inside the head box",s,"of which in a tremolo claim",[i for i in s if i in held],"not",[ (i,strokes[(t['plate'],t['page'],i)][0]) for i in s if i not in held])
# other claim owners on strokes
pages={(t['plate'],t['page']) for t in T.values()}
own=collections.defaultdict(list)
for pl in("brahms","litolff"):
    for line in open(R+pl+"/observations.jsonl"):
        if '"claimed_area"' in line and '"cv_page_tremolo"' not in line:
            o=json.loads(line);q=o['subject'].split('/')
            if q[0]=="page" and (pl,int(q[1])) in pages:
                d=o['detail'];own[(pl,int(q[1]))].append((o['reader'],d.get('owner'),d.get('unit'),d.get('page_strokes'),d.get('area')))
for t in T.values():
    ins=set(inside[t['tile']]);hits=[]
    for r in own[(t['plate'],t['page'])]:
        ps=set(r[3] or [])
        if ps&ins: hits.append((r[0],r[1],sorted(ps&ins)))
    print("tile",t['tile'],"other page claims on those strokes",hits)
