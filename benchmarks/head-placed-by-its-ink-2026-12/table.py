import pickle, re, collections, sys
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/p505')
from trace import dia
P = '/private/tmp/claude-501/s/939606582134/scratchpad/p505/'
res = pickle.load(open(P + 'heads.pkl', 'rb'))
VERB = '-v' in sys.argv


def kind(r):
    h = r['host']
    bp = r['box_pos']
    mates = [m for m in r['mates'] if abs(((m['box'][1] + m['box'][3]) / 2 - (h['box'][1] + h['box'][3]) / 2)) < 2.2 * r['sp']
             and abs(((m['box'][0] + m['box'][2]) / 2 - (h['box'][0] + h['box'][2]) / 2)) < 1.0 * r['sp']]
    hollow = h['type'] in ('half', 'whole')
    if mates:
        up = all(((m['box'][1] + m['box'][3]) / 2) > ((h['box'][1] + h['box'][3]) / 2) for m in mates)
        lo = all(((m['box'][1] + m['box'][3]) / 2) < ((h['box'][1] + h['box'][3]) / 2) for m in mates)
        return ('stack-upper' if up else 'stack-lower' if lo else 'stack-mid') + ('-hollow' if hollow else '-black')
    if 'beam' in (h.get('sub') or {}):
        return 'beamed'
    return 'single-hollow' if hollow else 'single-black'


def measures(r):
    """candidate positions: box centre (record), hole (nearest to box centre, one hole), ink rows"""
    out = {}
    pr = r['pos_row']
    out['record'] = pr[0] if pr else None
    out['box_local'] = r['box_pos']
    hs = r['holes']
    if hs:
        best = min(hs, key=lambda x: abs(x[0] - r['box_pos']))
        out['hole'] = best[0] if abs(best[0] - r['box_pos']) < 1.6 else None
        out['n_holes'] = len(hs)
    else:
        out['hole'] = None; out['n_holes'] = 0
    # hole_cut: a hollow head's place is the middle of its hole; a hole piece whose edge rests on a staff line (within 0.35 step)
    # is half of a hole the line cut: the head is ON that line
    out['hole_cut'] = out['hole']
    if hs:
        i = hs.index(best)
        y0, y1 = r['holes_y'][i]
        if out['hole'] is not None and best[2] == 1:
            lines = [0, 2, 4, 6, 8]
            dn = min(lines, key=lambda l: abs(y1 - l)); up_ = min(lines, key=lambda l: abs(y0 - l))
            hh = y1 - y0
            if hh < 1.0:
                if abs(y1 - dn) <= 0.4 and dn > y1 and min(abs(y0 - l) for l in lines) >= 0.6:
                    out['hole_cut'] = float(dn)      # the upper piece of a cut hole: its line is just below
                elif abs(y0 - up_) <= 0.4 and up_ < y0 and min(abs(y1 - l) for l in lines) >= 0.6:
                    out['hole_cut'] = float(up_)
    out['ink'] = r['ink_pos'] if (r['ink_h_sp'] is not None and r['ink_h_sp'] <= 1.35) else None
    return out


tab = collections.Counter()
for plate, rows in res.items():
    for r in rows:
        it = r['item']
        if r.get('host') is None:
            tab[(plate, 'no_host')] += 1; continue
        pr = r['pos_row']
        if not pr:
            tab[(plate, 'no_pos_row')] += 1; continue
        wpos = int(round(pr[0]))
        d = dia(it['got']) - dia(it['truth']) if it['verdict'] == 'wrong' else 0
        if (wpos < -1 or wpos > 9) and not (abs(d) == 1 and -1 <= wpos + d <= 9):
            tab[(plate, 'far')] += 1; continue
        if it['verdict'] == 'wrong' and d == 0:
            tab[(plate, 'accidental_only')] += 1; continue
        if abs(d) > 1:
            tab[(plate, 'wrong_by_%d' % abs(d))] += 1; continue
        true = wpos + d
        k = kind(r)
        m = measures(r)
        r['_k'], r['_true'], r['_m'], r['_d'] = k, true, m, d
        for name in ('box_local', 'hole', 'hole_cut', 'ink'):
            v = m[name]
            if v is not None and '--rel' in sys.argv and name != 'box_local':
                v = pr[0] + (v - r['box_pos'])   # the measure's offset from the box centre, on the record's own grid
            if v is None:
                o = 'none'
            else:
                o = 'R' if int(round(v)) == true else 'W'
            tab[(plate, k, 'written_' + ('R' if d == 0 else 'W'), name, o)] += 1
        if VERB and d != 0:
            print(plate, it['page'], it['where'], it['sub'], 'got', it['got'], k, 'rec %.2f boxL %.2f true %d' % (pr[0], r['box_pos'], true),
                  'hole', m['hole'], 'cut', m['hole_cut'], 'holes', r['holes'], r['holes_y'], 'ink %s h %s' % (None if r['ink_pos'] is None else round(r['ink_pos'], 2), None if r['ink_h_sp'] is None else round(r['ink_h_sp'], 2)),
                  {k2: v2 for k2, v2 in (pr[1] or {}).items() if k2 not in ('residual', 'rounded')})
for k in sorted(tab, key=str):
    print(k, tab[k])
pickle.dump(res, open(P + 'heads2.pkl', 'wb'))
