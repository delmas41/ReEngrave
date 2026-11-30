import json,collections,numpy as np
from PIL import Image,ImageDraw
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261127-night/"
OUT="/private/tmp/claude-501/trace-slash/"
M=json.load(open("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae5687ab12642caed/out/print/small-marks-claim/tremolo_or_note_12.manifest.json"))
T={t['tile']:t for t in M['tiles']}
need=collections.defaultdict(list)
for t in T.values(): need[(t['plate'],t['page'])].append(t['tile'])
strokes={};claims={};heads={}
for pl in("brahms","litolff"):
    pages={p for (q,p) in need if q==pl}
    for line in open(R+pl+"/observations.jsonl"):
        if '"page_stroke"' in line and 'cv_page_strokes' in line:
            o=json.loads(line);p=int(o['subject'].split('/')[1])
            if p in pages:
                d=o['detail'];strokes[(pl,p,d['ordinal'])]=(o['value'],d['bbox_page_px'],d.get('thickness_spaces'),d.get('length_spaces'),d.get('angle_deg'),d.get('component'))
        elif '"cv_page_tremolo"' in line:
            o=json.loads(line);p=int(o['subject'].split('/')[1])
            claims.setdefault((pl,p),[]).append(o)
json.dump({"n_strokes":len(strokes)},open(OUT+"n.json","w"))
import pickle;pickle.dump((strokes,claims),open(OUT+"sc.pkl","wb"))
print(len(strokes),sum(len(v) for v in claims.values()))
