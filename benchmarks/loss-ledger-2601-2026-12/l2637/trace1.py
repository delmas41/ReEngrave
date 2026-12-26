"""2.637 r2 wall 1 (i): why did 2.593 read the two heads of a right tie one line or space apart? For each pair: every head of each
end's column, its box place (detector_position_float), the ink's place, why, the readings the ink fit, and which heads' ink touch.
usage: trace1.py TAG A,B [A,B ...]"""
import sys, json
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/l2637')
import inkarc as IA
tag = sys.argv[1]
V, O = IA.load_facts('/private/tmp/claude-501/s/939606582134/scratchpad/l2637/arms2/%s.unset.facts.json' % tag)
ink = {o['subject']: o.get('detail') or {} for o in O['notehead_staff_position_ink']}
box = {o['subject']: o for o in O['notehead_staff_position']}
plate = 'bra' if tag == 'br014' else 'fs'
for pair in sys.argv[2:]:
    for k in pair.split(','):
        pg = int(k.split('/')[1]); cell = '/'.join(k.split('/')[:5]) + '/'
        P = IA.Page(plate, pg, V, O)
        print('==', k, 'place', P.place.get(k), P.place_src.get(k))
        for h in sorted(x for x in P.heads if x.startswith(cell)):
            b = P.heads[h]; kb = P.heads[k]
            if abs((b[0] + b[2]) / 2 - (kb[0] + kb[2]) / 2) > 30:
                continue
            d = ink.get(h, {})
            print('  ', h, 'box', [round(v) for v in b], 'box place %.2f' % d.get('detector_position_float', float('nan')) if d.get('detector_position_float') is not None else '',
                  'ink', d.get('head_place_from_ink'), {kk: d[kk] for kk in d if kk not in ('head_place_from_ink', 'detector_position_float')}, 'box-row', box.get(h, {}).get('value'),
                  'refused' if h in P.refused else '')
