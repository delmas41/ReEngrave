import json,sys,collections
S='/private/tmp/claude-501/s/939606582134/scratchpad/read2593'
out={}
import os
for plate in os.environ.get('PLATES','litolff,brahms').split(','):
    r=json.load(open(f'{S}/on/{plate}.on.gathered.record.json'))['record']
    obs=r['observations']
    cls={o['subject']:o['value'] for o in obs if o['quantity']=='notehead_class'}
    pos=[o for o in obs if o['quantity']=='notehead_staff_position']
    T=collections.defaultdict(collections.Counter); why=collections.defaultdict(collections.Counter)
    for o in pos:
        d=o['detail']; c=cls.get(o['subject'],'?')
        k='hollow' if c.startswith(('noteheadHalf','noteheadWhole','noteheadDouble')) else 'black'
        if 'head_place_from_ink' in d:
            det=d.get('detector_position_float')
            T[k]['ink_agree' if round(det)==d['head_place_from_ink'] else 'ink_different']+=1
            why[k]['placed:'+str(d.get('head_place_why'))]+=1
        elif 'head_place_refused' in d and isinstance(d.get('head_place_readings'),list):
            T[k]['refused']+=1; why[k]['refused:'+str(d['head_place_refused'])]+=1
        elif 'head_place_refused' in d:
            T[k]['refused_key_but_no_readings(extent-got overwrite)']+=1
        else:
            v=o['value']; b=(v<=9.5 and v>-1.5) if True else 0
            T[k]['no_reading_instaff' if -1.5<d.get('detector_position_float',v)<9.5 else 'far_or_outside']+=1
    out[plate]={k:dict(v) for k,v in T.items()}
    out[plate]['why']={k:dict(v) for k,v in why.items()}
print(json.dumps(out,indent=1))
