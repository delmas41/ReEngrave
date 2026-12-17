"""2.568 step 1: sort every note whose length was left undecided (or dropped for value at EXPORT) by the pair of readers that disagreed,
and test each pair on notes whose length WAS decided (same records, same pages), against Sean's bar truth where he answered."""
import collections, json, math, pickle, sys
from lib import D, S, chain, one
T = pickle.load(open(S + '/l2568/work/truth.pkl', 'rb'))
LOST_FATES = ('duration_narrowed', 'chord_value_undecided')

def lv(beats_written):
    """beam/flag levels of a written value in quarters (0.5 -> 1, 0.25 -> 2); quarter or longer 0"""
    w = float(beats_written)
    return max(0, int(round(-math.log2(w)))) if w < 1 else 0

def truth_of(plate, g):
    t = T[plate].get(g)
    if not t or t[0] == 'ambiguous': return None
    q, dots = t[0], t[1]
    written = q / (1.5 if dots == 1 else 1.75 if dots == 2 else 1.0)
    return {'q': q, 'dots': dots, 'written': written, 'levels': lv(written)}

def facts(qs):
    hs = one(qs.get('head_stem', []))
    ch, f = chain(qs['duration'])
    first = ch[0]
    adj = [r for r in ch if r['decider'] == 'adjudicate_duration']
    a0 = adj[-1] if adj else first
    det = a0.get('detail') or {}
    ob = det.get('one_beam_count') or {}
    stems = ob.get('stems') or []
    fx = {
        'hs': hs['outcome'] if hs else 'none', 'hs_reason': hs['reason'] if hs else None, 'hs_val': hs['value'] if hs and hs['outcome'] == 'decided' else None,
        'ob_state': ob.get('state'), 'ob_why': ob.get('why') or '', 'stemless': bool(ob.get('stemless')),
        'page_ink_why': (ob.get('page_ink') or {}).get('why'),
        'stems': [{'was': (s.get('was') or [None, None])[:2], 'pb': s.get('page_beam') or {}, 'c': s.get('certain'), 'p': s.get('possible'),
                   'causes': s.get('causes') or [], 'side': s.get('side')} for s in stems],
        'adj_outcome': a0['outcome'], 'adj_reason': a0['reason'], 'adj_value': a0.get('value'),
        'final': f, 'chain': ch, 'flags': det.get('flags_attached'), 'flag_votes': det.get('flag_level_votes'),
        'beam_evidence': det.get('beam_evidence'),
    }
    # the pairs, on every note
    fx['P_STEM'] = fx['hs'] == 'decided' and ((fx['ob_state'] == 'silent' and fx['ob_why'] == 'no_vertical_touches_the_head') or fx['stemless'])
    pg = []
    for s in fx['stems']:
        w, pb = s['was'], s['pb']
        if w[0] is None or not pb: continue
        if w[0] != w[1]: continue        # the stem's own stroke count was not settled
        if pb.get('state') == 'read':
            if pb.get('certain') != w[0]:
                pg.append(('both_read_differ', w[0], pb.get('certain'), pb.get('why')))
        else:
            pg.append(('page_open', w[0], (pb.get('certain'), pb.get('possible')), pb.get('why')))
    fx['P_PAGE'] = pg
    fx['P_DOT'] = any(r['decider'] == 'reconcile_unjoined_dots' for r in ch) and any(r['outcome'] == 'decided' for r in ch[:1])
    return fx

def value_of(v):
    return float(v['beats']) if isinstance(v, dict) and v.get('beats') is not None else None

rows = []
for plate, P in D.items():
    G, F, N = P['G'], P['fates'], P['notes']
    for g, fate in F.items():
        if fate not in ('written',) + LOST_FATES: continue
        qs = G.get(g) or {}
        if 'duration' not in qs or 'notehead_is_not_a_notehead' not in qs: continue    # notes only
        if N.get(g, {}).get('rest'): continue
        fx = facts(qs)
        lost = fate in LOST_FATES or fx['final']['outcome'] != 'decided'
        rows.append((plate, g, fate, lost, fx))
print('notes', collections.Counter((r[0], r[3]) for r in rows))

# chord mates: same cell, same decided stem
mates = collections.defaultdict(list)
for plate, g, fate, lost, fx in rows:
    if fx['hs_val']:
        mates[(plate, '/'.join(g.split('/')[:5]), fx['hs_val'])].append((g, fx))

def group(plate, g, fate, fx):
    f = fx['final']; ch = fx['chain']
    if fx['P_DOT'] and f['decider'] == 'reconcile_unjoined_dots':
        return 'a', 'decided length / unplaced dot that cannot be told (reconcile_unjoined_dots)'
    if f['reason'] == 'dot_ink_no_box':
        return 'a', 'decided length / dot ink with no box beside it (missed_dot)'
    if fate == 'chord_value_undecided':
        if not fx['hs_val']:
            return 'c', 'chord: this head\'s stem not joined, so not known to be in the chord'
        ms = [m for m in mates[(plate, '/'.join(g.split('/')[:5]), fx['hs_val'])] if m[0] != g]
        other = {value_of(m[1]['final']['value']) for m in ms if m[1]['final']['outcome'] == 'decided'}
        if any(m[1]['final']['outcome'] != 'decided' for m in ms):
            return 'a', 'chord: this head decided / a stem-mate left open'
        return 'b', 'chord: this head and a stem-mate each decided, different lengths'
    if f['reason'] == 'flags_disagree':
        return 'b', 'two flag boxes on one stem disagree (flags_disagree)'
    if f['reason'] == 'tip_readers_disagree':
        return 'b', 'two readers of the stem tip disagree (tip_readers_disagree)'
    if f['reason'] == 'beams_ambiguous':
        if fx['P_STEM']:
            return 'a', 'stem joiner joined a stem / beam counter found no stem at the head'
        if fx['hs'] != 'decided':
            return 'c', 'beams: no stem joined to the head (%s)' % fx['hs_reason']
        po = [x for x in fx['P_PAGE'] if x[0] == 'page_open']
        if po:
            return 'a', 'stem\'s own stroke count settled / page beam band open (%s)' % po[0][3]
        rd = [s for s in fx['stems'] if s['pb'].get('state') == 'read']
        if len(fx['stems']) > 1 and len({s['c'] for s in fx['stems']}) > 1:
            return 'b', 'beams: two stems at the head, each counted, counts differ'
        return 'c', 'beams: the stem\'s own count itself open'
    if f['reason'] == 'flag_ink_unread':
        return 'c', 'flag ink seen at the tip, hooks not counted (flag_ink_unread)'
    if f['reason'] in ('head_fill_from_ink', 'whole_class_filled_on_a_stem', 'whole_class_filled_or_stemmed', 'open_head_flag_contradiction'):
        return 'c', 'head fill / class not told (%s)' % f['reason']
    return 'c', 'other: %s' % f['reason']

# ---------- the lost table
tab = collections.defaultdict(lambda: collections.Counter())
lost_rows = []
for plate, g, fate, lost, fx in rows:
    if not lost: continue
    k, name = group(plate, g, fate, fx)
    tab[(k, name)][plate] += 1
    lost_rows.append((plate, g, fate, k, name, fx))
print('\n== LOST (not decided at the end, or dropped for value at EXPORT), by pair')
for (k, name), c in sorted(tab.items(), key=lambda kv: (kv[0][0], -sum(kv[1].values()))):
    print('%s  %-95s litolff %3d  brahms %3d  total %3d' % (k, name, c['litolff'], c['brahms'], sum(c.values())))
tot = collections.Counter()
for (k, name), c in tab.items(): tot[k] += sum(c.values())
print('totals', dict(tot))
pickle.dump({'rows': rows, 'lost': lost_rows}, open(S + '/l2568/work/classified.pkl', 'wb'))
