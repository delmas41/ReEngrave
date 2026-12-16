"""ROADMAP 2.563 r2 part B: every notehead / rest / flag box in one bar, its reader, whether the file holds it, and its length
verdicts, from the extracts (read-only). usage: r2_probe.py plate page/system/staff/cell"""
import pickle, sys
sys.path.insert(0, '.')
from ledger import Page, written, PLATES
plate, cell = sys.argv[1], sys.argv[2]
X = pickle.load(open(PLATES[plate]['x'], 'rb'))
P = Page(X, int(cell.split('/')[0]))
W = written(PLATES[plate]['xml'])
rdr = {o['subject']: o.get('reader') for o in X['obs']['glyph_box']}
Q = ('duration', 'stem_value', 'head_stem', 'rest_is_not_a_rest', 'notehead_is_not_a_notehead', 'glyph_owner', 'rest_duration',
     'flag_is_not_a_flag', 'beam_value', 'stem_direction')
for s, g in sorted(P.G.items(), key=lambda kv: kv[1]['box'][0]):
    if '/'.join(s.split('/')[1:5]) != cell or g['cat'] not in ('notehead', 'rest', 'flag'):
        continue
    print(s.split('/')[-1], g['cls'], round(g['conf'] or 0, 2), [round(v) for v in g['box']], rdr.get(s), 'WRITTEN' if s in W else '-')
    for v in P.V.get(s, []):
        if v['quantity'] in Q:
            print('     %s %s %s %s [%s] %s' % (v['quantity'], v['outcome'], str(v['value'])[:50], v['reason'], v['decider'], str(v.get('candidates'))[:90]))
    for a in P.A.get(s, []):
        if a['quantity'] in Q:
            print('     ABST %s %s [%s]' % (a['quantity'], a['reason'], a['decider']))
