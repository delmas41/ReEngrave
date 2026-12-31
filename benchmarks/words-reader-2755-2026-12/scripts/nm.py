import json,sys,pathlib
# note_mark rows near a page box, from a slice/record: REC x0 y0 x1 y1 page
P=pathlib.Path(sys.argv[1]); x0,y0,x1,y1=map(float,sys.argv[2:6]); pg=sys.argv[6]
import re
for kind in('observations','abstentions'):
    for line in open(P/(kind+'.jsonl')):
        if '"note_mark"' not in line and '"articulation_mark"' not in line and 'cv_note_marks' not in line: continue
        r=json.loads(line)
        if r['subject'].split('/')[1]!=pg: continue
        d=r.get('detail') or {}; b=d.get('bbox_page_px') or d.get('box') or d.get('ink_box') or r.get('value')
        try: hit=float(b[0])<x1 and float(b[2])>x0 and float(b[1])<y1 and float(b[3])>y0
        except Exception: hit=False
        if hit: print(kind[:3],r['id'],r['quantity'],r['subject'],str(r.get('value'))[:80],r.get('reason'),str(d)[:500])
