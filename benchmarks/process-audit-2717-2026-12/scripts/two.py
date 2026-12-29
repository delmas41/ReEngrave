import collections
from order import load
P={'bra':(1,4,5,14,19,25),'lit':(1,2,3,5,7,8,9)}
for pl,ps in P.items():
    C=collections.Counter()
    for p in ps:
        d=load('%s.p%d'%(pl,p)); box={}; 
        for o in d['observations']:
            s=o['subject'].split('/')
            if len(s)<2 or s[1]!=str(p): continue
            if o['quantity']=='notehead_staff_position': box[o['subject']]=o['value']
            if o['quantity']=='notehead_staff_position_ink' and 'head_place_from_ink' in o['detail']:
                b=box.get(o['subject']); C['ink-placed']+=1
                if b is None: C['no shared']+=1
                elif round(b)!=round(o['value']): C['shared place names another step']+=1
            if o['quantity']=='notehead_staff_position_ink' and 'head_place_from_ink' not in o['detail'] and isinstance(o['value'],(int,float)) and -1.5<o['value']<9.5:
                C['in-staff not ink: '+str(o['detail'].get('head_place_why') or o['detail'].get('ink_place_refused') or [k for k in o['detail'] if 'place' in k or 'ink' in k][:3])]+=1
    print(pl,C.most_common(12))
