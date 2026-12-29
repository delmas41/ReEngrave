# type of read behind each head place / hairpin / stem / beam row, truth pages in slices (page-filtered)
import sys,collections,json
from order import load
S='/private/tmp/claude-501/s/939606582134/scratchpad/proof-run-1227/slices/'
import os
P={'bra':(1,4,5,14,19,25),'lit':(1,2,3,5,7,8,9)}
A=[a for a in sys.argv[1:]] or None
res={}
for pl,ps in P.items():
    C=collections.Counter()
    for p in ps:
        f='%s.p%d'%(pl,p)
        if not os.path.exists(S+f+'.slice.json.gz'): C['MISSING '+f]+=1; continue
        d=load(f)
        for o in d['observations']:
            s=o['subject'].split('/')
            if len(s)<2 or s[1]!=str(p): continue
            q=o['quantity']; det=o.get('detail') or {}
            if q in('notehead_staff_position','notehead_staff_position_ink'):
                t='ink_step' if 'head_place_from_ink' in det else 'ink_candidates' if 'head_place_candidates' in det else 'box_or_other'
                v=o.get('value'); far=isinstance(v,(int,float)) and not(-1.5<v<9.5)
                C[(q,t,'far' if far else 'in')]+=1
            elif q in('claimed_area',): C[(q,det.get('owner'),o['reader'])]+=1
            elif q in('wedge_box','stem','beam_stroke','flag_mark','flag','aug_dot','dynamic_letter','direction_word','rest','articulation_mark','fermata','ornament','tuplet','tuplet_marker','accidental_glyph','accidental','arc','slur','system_arc','page_arc','repeat_dots','volta','printed_bar_number','margin_label'): C[(q,o['reader'])]+=1
        del d
    res[pl]=C
json.dump({k:[[str(a),b] for a,b in v.items()] for k,v in res.items()},open('prov.json','w'))
ks=sorted({k for v in res.values() for k in v},key=str)
for k in ks: print(res['bra'][k],res['lit'][k],k)
