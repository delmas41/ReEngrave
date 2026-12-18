"""2.598 A: look at one cell of the frozen-sample record of 2026-11-05 (the m4b-sample whole record; READ ONLY, an OLDER gather than the 12-17 read):
its boxes, page strokes and claim rows inside a page window.   a_old_record_cell.py PLATE PAGE x0 y0 x1 y1"""
import json, sys
F={'litolff':'beethoven5-litolff-mvt1-whole-m4b-sample.record.json','brahms':'brahms1-breitkopf-mvt1-whole-m4b-sample.record.json'}
plate,pgn,x0,y0,x1,y1=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7])
d=json.load(open('/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/'+F[plate])); r=d.get('record',d)
def pg(s):
    p=s.split('/'); return p[1] if len(p)>1 else ''
def inside(b): return b and b[2]>=x0 and b[0]<=x1 and b[3]>=y0 and b[1]<=y1
for o in r['observations']:
    if pg(o['subject'])!=pgn: continue
    q=o['quantity']; dt=o.get('detail') or {}
    if q in('glyph_box','page_stroke','claimed_area','dot_stroke_ink','aug_dot'):
        b=dt.get('bbox_page_px') or dt.get('bbox')
        if inside(b):
            print(q,o['id'],o['subject'],o['value'] if q!='claimed_area' else '', {k:v for k,v in dt.items() if k not in('points','pixels','strokes')} if q!='glyph_box' else [round(v) for v in b])
