"""each pair of readers on LOST and on DECIDED notes, and which one Sean's bar truth sides with (Litolff p2, p3; Brahms p1)."""
import collections, pickle, json
from lib import S, one
from classify import truth_of, value_of, lv
C = pickle.load(open(S + '/l2568/work/classified.pkl', 'rb'))
rows = C['rows']
TP = {'litolff': (2, 3), 'brahms': (1,)}
def on_truth(plate, g): return int(g.split('/')[1]) in TP[plate]

out = collections.OrderedDict()
# ---- STEM pair
st = collections.Counter(); ex = collections.defaultdict(list)
for plate, g, fate, lost, fx in rows:
    if not fx['P_STEM']: continue
    side = 'lost' if lost else 'decided'
    st[(plate, side)] += 1
    t = truth_of(plate, g) if on_truth(plate, g) else None
    if t is None: continue
    if lost:
        st[('truth', side, 'truth_written=%s' % t['written'])] += 1
    else:
        dv = value_of(fx['final']['value'])
        dw = float(fx['final']['value'].get('written', dv)) if isinstance(fx['final']['value'], dict) else None
        ok = abs((dv or -1) - t['q']) < 1e-6
        st[('truth', side, 'decided %s, truth %s, %s' % (dw, t['written'], 'RIGHT' if ok else 'WRONG'), fx['final']['reason'])] += 1
        ex[('decided', ok)].append((plate, g))
print('== STEM: the stem joiner joined a stem; the beam counter found no stem at the head')
for k, n in sorted(st.items(), key=str): print('  ', n, k)
print('   decided wrong ex', ex[('decided', False)][:8])

# ---- PAGE pair
pc = collections.Counter(); pex = collections.defaultdict(list)
for plate, g, fate, lost, fx in rows:
    for kind, w, pv, why in fx['P_PAGE']:
        side = 'lost' if lost else 'decided'
        pc[(plate, side, kind)] += 1
        t = truth_of(plate, g) if on_truth(plate, g) else None
        if t is None: continue
        L = t['levels']
        if kind == 'page_open':
            c_, p_ = pv
            who = 'cell RIGHT' if w == L else ('page range holds truth' if (c_ is not None and p_ is not None and c_ <= L <= p_) else 'neither')
            pc[('truth', side, kind, why, who)] += 1
            pex[(side, kind, who)].append((plate, g, w, pv, L))
        else:
            who = 'cell RIGHT' if w == L else ('page RIGHT' if pv == L else 'neither')
            pc[('truth', side, kind, who)] += 1
            pex[(side, kind, who)].append((plate, g, w, pv, L))
print('== PAGE: the stem\'s own stroke count (cell) settled; the page beam band reader open or reading another count')
for k, n in sorted(pc.items(), key=str): print('  ', n, k)
for k, v in pex.items(): print('   ex', k, v[:5])

# ---- DOT pairs (lost only: the dot readers fire only to reopen)
dc = collections.Counter()
for plate, g, fate, lost, fx in rows:
    f = fx['final']
    if not lost: continue
    if f['decider'] == 'reconcile_unjoined_dots' or f['reason'] == 'dot_ink_no_box':
        t = truth_of(plate, g) if on_truth(plate, g) else None
        dc[(plate, f['reason'])] += 1
        if t: dc[('truth', f['reason'], 'truth dots=%d' % t['dots'])] += 1
print('== DOT: a decided length reopened by a dot reader')
for k, n in sorted(dc.items(), key=str): print('  ', n, k)

# ---- FLAGS (b)
fc = collections.Counter()
for plate, g, fate, lost, fx in rows:
    votes = fx['flag_votes']
    if not votes or len(votes) < 2: continue
    side = 'lost' if lost else 'decided'
    fc[(plate, side)] += 1
    t = truth_of(plate, g) if on_truth(plate, g) else None
    if t: fc[('truth', side, 'votes=%s truth levels=%d' % (json.dumps(votes, sort_keys=True), t['levels']))] += 1
print('== FLAGS: two flag boxes on one stem count different hooks')
for k, n in sorted(fc.items(), key=str): print('  ', n, k)

# ---- CHORD (b): lost heads with a decided value against a mate
cc = collections.Counter()
for plate, g, fate, lost, fx in rows:
    if fate != 'chord_value_undecided': continue
    t = truth_of(plate, g) if on_truth(plate, g) else None
    if t and fx['final']['outcome'] == 'decided':
        dv = value_of(fx['final']['value'])
        cc[('truth', 'own decided value %s' % ('RIGHT' if abs(dv - t['q']) < 1e-6 else 'WRONG'), 'stem joined' if fx['hs_val'] else 'no stem')] += 1
print('== CHORD: heads of one chord read different lengths')
for k, n in sorted(cc.items(), key=str): print('  ', n, k)
