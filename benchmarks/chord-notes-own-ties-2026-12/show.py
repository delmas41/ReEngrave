"""ROADMAP 2.470 -- print trace.py's output one item per block (for reading; decides nothing)."""
import json, sys
def sh(g): return g.split('/', 2)[2] if isinstance(g, str) and g.startswith('glyph/') else g
for n, o in enumerate(json.load(open(sys.argv[1]))):
    if len(sys.argv) > 2 and o['group'] not in sys.argv[2].split(','):
        continue
    it, t = o['item'], o['trace']
    where = "%s bar %s@%s %s" % (it.get('staff'), it.get('bar'), it.get('onset'), it.get('pitch', '')) if 'bar' in it else \
        "%s T %s -> %s  F %s -> %s" % (it.get('staff'), (it.get('start') or [None])[1:], (it.get('stop') or [None])[1:], (it.get('file_start') or [None])[1:], (it.get('file_stop') or [None])[1:])
    print("#%d %s | %s | A %s B %s | x%s sp%s %s" % (n, o['group'], where, [sh(g) for g in t.get('A', [])], [sh(g) for g in t.get('B', [])], t.get('x'), t.get('sp'), '' if t.get('same_system', True) else 'ACROSS-SYSTEMS'))
    if t.get('note'): print("   ", t['note'])
    for r in t.get('rows', []):
        x = r['run']
        if x:
            print("   ROW %s st%s cov%.2f w%s | %s %s %s why=%s | L=%s(%s) R=%s(%s) | %s->%s %s%s" % (r['row'][-5:], r['staff'], r['cover'], r['width_sp'], x['status'], x['kind'], x.get('relation') or '', x['why'], sh(x['L']), x['Lm'], sh(x['R']), x['Rm'], sh(x['start']), sh(x['stop']), 'UNWIT ' if x['unwitnessed'] else '', 'FAR ' + str(x['owner_far_side']) if x['owner_far_side'] else ''))
        else:
            print("   ROW %s st%s cov%.2f w%s | no run" % (r['row'][-5:], r['staff'], r['cover'], r['width_sp']))
    for b in t.get('boxes', []):
        print("   BOX %s %s cov%.2f notarc=%s(%s) kind=%s pair=%s/%s %s own=%s pb=%s->%s" % (sh(b['glyph']), b['cls'], b['cover'], b['not_arc'], b['not_arc_reason'], b['kind'], b['pair'][0], b['pair'][1], {k: sh(v) for k, v in (b['pair'][2] or {}).items() if k in ('start', 'stop')}, b['owner'] and b['owner'][6:], sh(b['pb']['start']), sh(b['pb']['stop'])))
