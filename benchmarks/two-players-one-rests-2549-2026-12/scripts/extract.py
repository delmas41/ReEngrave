"""stream a whole record once; keep rows of chosen quantities; pickle. python3 extract.py RECORD OUT.pkl"""
import ijson, sys, pickle, collections, time
from ijson.common import ObjectBuilder
KEEP = {'voices','rest_is_not_a_rest','glyph_box','staff_lines','cell_staff_space','part_name','event','stem_direction',
        'meter','cell_box','notehead_is_not_a_notehead','duration','staff_spacing','instrument','printed_bar_number',
        'notehead_staff_position','stem','head_stem','rest','notehead_is_an_eighth_rest','glyph_strokes','stroke_owner'}
t=time.time()
src, out = sys.argv[1], sys.argv[2]
counts = collections.Counter(); kept = collections.defaultdict(list)
PFX = {'record.observations.item':'o','record.verdicts.item':'v','record.abstentions.item':'a'}
b=None; kind=None
with open(src,'rb') as f:
    for prefix, ev, val in ijson.parse(f):
        if b is None:
            if ev=='start_map' and prefix in PFX:
                b=ObjectBuilder(); kind=PFX[prefix]; depth=0; b.event(ev,val); depth=1
            continue
        b.event(ev,val)
        if ev in ('start_map','start_array'): depth+=1
        elif ev in ('end_map','end_array'): depth-=1
        if depth==0:
            o=b.value; b=None
            q=o.get('quantity'); counts[(kind,q)]+=1
            if q in KEEP:
                o['_k']=kind; o.pop('basis',None)
                kept[q].append(o)
pickle.dump({'kept':dict(kept),'counts':counts}, open(out,'wb'))
print('done', time.time()-t, {q:len(v) for q,v in kept.items()}, flush=True)
