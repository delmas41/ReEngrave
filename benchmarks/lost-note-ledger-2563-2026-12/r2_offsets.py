"""ROADMAP 2.563 r2 part C (measure). The reader's own box (detector `glyph_box`, page px) against the head's own ink: the
record's `notehead_staff_position.detail.ink_centre_extent` exists for only ~12% of boxes on these pages, so the ink used is the
head's own ink found WITHOUT the truth (`r2_snap_lib.own_centre`: one head's band at the box's centre, the column run nearest
the box's centre, its centre of mass); sizes against the ledger's one-head ink. Notes only (a rest has no single standard size). Lost = not written anywhere in its bar; read = written right.
In staff spaces of the head's own staff."""
import json, statistics, pickle
from ledger import PLATES, Page, ink_of
from r2_snap_lib import own_centre
D = json.load(open('ledger.json'))
_P = {}
rows = []
for grp in ('lost', 'read'):
    for r in D[grp]:
        if r['kind'] != 'note' or not r.get('box') or not r.get('ink_box') or (grp == 'lost' and r.get('written_elsewhere')):
            continue
        u = r['ink']['px_per_space']; b = r['box']['page_box']; e = r['ink_box']
        k = (r['plate'], r['page'])
        if k not in _P:
            _P[k] = Page(pickle.load(open(PLATES[r['plate']]['x'], 'rb')), r['page'])
        oc = own_centre(ink_of(r['plate'], r['page'], _P[k])[1], b, u)
        if oc is None:
            continue
        rows.append(dict(group=grp, plate=r['plate'], id=r['id'], cls=r['box']['cls'], conf=r['box'].get('conf'),
                         dx=((b[0]+b[2])/2-oc[0])/u, dy=((b[1]+b[3])/2-oc[1])/u,
                         w=(b[2]-b[0])/u, h=(b[3]-b[1])/u, inkw=(e[2]-e[0])/u, inkh=(e[3]-e[1])/u))
tests = [('box centre off the ink > 0.25 sp across', lambda r: abs(r['dx']) > 0.25),
         ('box centre off the ink > 0.25 sp up/down', lambda r: abs(r['dy']) > 0.25),
         ('box centre off the ink > 0.5 sp either way', lambda r: max(abs(r['dx']), abs(r['dy'])) > 0.5),
         ('box taller than 1.5 sp (one head = 1)', lambda r: r['h'] > 1.5),
         ('box wider than 1.8 sp', lambda r: r['w'] > 1.8),
         ('box shorter than 0.8 sp', lambda r: r['h'] < 0.8),
         ('any of the above', lambda r: max(abs(r['dx']), abs(r['dy'])) > 0.25 or r['h'] > 1.5 or r['w'] > 1.8 or r['h'] < 0.8),
         ('detector confidence < 0.5', lambda r: (r['conf'] or 1) < 0.5)]
lines = ['notes with a box: lost %d, read right %d' % (sum(r['group'] == 'lost' for r in rows), sum(r['group'] == 'read' for r in rows))]
for name, f in tests:
    parts = []
    for pl in ('litolff', 'brahms', None):
        L_ = [r for r in rows if r['group'] == 'lost' and (pl is None or r['plate'] == pl)]
        R_ = [r for r in rows if r['group'] == 'read' and (pl is None or r['plate'] == pl)]
        a = sum(map(f, L_)); b = sum(map(f, R_))
        parts.append('%s lost %d/%d=%.0f%% read %d/%d=%.0f%%' % ((pl or 'both')[:3], a, len(L_), 100*a/max(1, len(L_)), b, len(R_), 100*b/max(1, len(R_))))
    lines.append('  %-44s | %s' % (name, ' | '.join(parts)))
for grp in ('lost', 'read'):
    rs = [r for r in rows if r['group'] == grp]
    lines.append('  %s: median |dx| %.2f |dy| %.2f sp; box h %.2f w %.2f sp; ink h %.2f w %.2f sp' % (grp,
        statistics.median(abs(r['dx']) for r in rs), statistics.median(abs(r['dy']) for r in rs),
        statistics.median(r['h'] for r in rs), statistics.median(r['w'] for r in rs),
        statistics.median(r['inkh'] for r in rs), statistics.median(r['inkw'] for r in rs)))
lines.append('  lost, one by one (id, class, conf, dx, dy, box h x w):')
for r in sorted([r for r in rows if r['group'] == 'lost'], key=lambda r: r['id']):
    lines.append('    %-28s %-22s %.2f  dx %+.2f dy %+.2f  %.2f x %.2f' % (r['id'], r['cls'], r['conf'] or 0, r['dx'], r['dy'], r['h'], r['w']))
print('\n'.join(lines))
json.dump(rows, open('r2_offsets.json', 'w'))
open('r2_offsets.txt', 'w').write('\n'.join(lines) + '\n')
