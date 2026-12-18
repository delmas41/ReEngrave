"""2.593 read 2 (round 3): what the ON gather record did with every notehead box inside the staff -- placed by its ink (same step as the box
centre or not), blue (two ink steps), unread (the position abstained), or no ink reading at all (must be 0 with the flag ON)."""
import json, collections, os
import os; S = os.environ.get('SCR', '/private/tmp/claude-501/s/939606582134/scratchpad/read2593r3')
out = {}
for plate in os.environ.get('PLATES', 'litolff,brahms').split(','):
    r = json.load(open(f'{S}/on/{plate}.on.gathered.record.json'))['record']
    obs = r['observations']
    cls = {o['subject']: o['value'] for o in obs if o['quantity'] == 'notehead_class'}
    kind = lambda s: 'hollow' if str(cls.get(s, '?')).startswith(('noteheadHalf', 'noteheadWhole', 'noteheadDouble')) else 'black'
    T = collections.defaultdict(collections.Counter)
    for o in obs:
        if o['quantity'] != 'notehead_staff_position':
            continue
        d = o.get('detail') or {}; k = kind(o['subject'])
        if 'head_place_from_ink' in d:
            det = d.get('detector_position_float')
            T[k]['ink, same step as the box' if det is not None and round(det) == d['head_place_from_ink'] else 'ink, another step than the box' if det is not None else 'ink']+=1
        elif 'head_place_candidates' in d:
            T[k]['blue (two ink steps)'] += 1
        else:
            v = d.get('detector_position_float', o['value'])
            T[k]['no ink reading, inside the staff' if -1.5 < float(v) < 9.5 else 'far head (not this reader)'] += 1
    for a in r.get('abstentions', ()):
        if a.get('quantity') == 'notehead_staff_position':
            T[kind(a['subject'])]['unread: ' + str(a.get('reason'))] += 1
    out[plate] = {k: dict(v) for k, v in T.items()}
print(json.dumps(out, indent=1))
