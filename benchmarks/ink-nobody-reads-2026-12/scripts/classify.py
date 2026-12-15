"""2.524 step 1-2: classify each first loss (i)-(iv) by what the record holds at its place."""
import pickle, sys, re, collections, json
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/2524')
from idx import index, rec
SC = '/private/tmp/claude-501/s/939606582134/scratchpad/2524/'
UNIT = {'litolff': 15.75, 'brahms': 32.0}
FLOOR = 0.12
BOTTOM = {'treble': 7*4+2, 'bass': 7*2+4, 'alto': 7*3+3, 'tenor': 7*3+1, 'percussion': 7*4+2}
_CLEF = {}
def clef(plate, pg, s, st):
    if plate not in _CLEF:
        _CLEF[plate] = {tuple(int(v) for v in x['subject'].split('/')[1:4]): x['value'] for x in rec(plate)['verdicts'] if x['quantity'] == 'clef'}
    v = _CLEF[plate].get((pg, s, st)); return v if isinstance(v, str) else 'treble'
_C = {}
def comps(plate, pg):
    if (plate, pg) not in _C:
        _C[(plate, pg)] = [c for c in pickle.load(open(SC + 'ink_%s_%d.pkl' % (plate, pg), 'rb'))['comps'] if c['sp2'] >= FLOOR]
    return _C[(plate, pg)]
def cen(b): return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
def inside(b, R):
    if not isinstance(b, (list, tuple)) or len(b) < 4: return False
    try: x, y = cen([float(v) for v in b[:4]])
    except Exception: return False
    return R[0] <= x <= R[2] and R[1] <= y <= R[3]
def overl(b, R):
    try: b = [float(v) for v in b[:4]]
    except Exception: return False
    return b[0] < R[2] and b[2] > R[0] and b[1] < R[3] and b[3] > R[1]
def ypitch(plate, pg, s, st, lines, p):
    m = re.match(r'([A-G])(bb|b|#|x|n)?(\d)', p or '')
    if not m or not lines: return None
    idx = 7 * int(m.group(3)) + 'CDEFGAB'.index(m.group(1))
    u = (lines[4] - lines[0]) / 4
    return lines[4] - (idx - BOTTOM.get(clef(plate, pg, s, st), 30)) * u / 2
def xwin(r, u):
    t = r['t']; cb = r['cell_box']; W = r['written']
    if t is None or not cb: return (cb[0], cb[2]) if cb else None
    same = [b for tt, b in W if abs(tt - t) < 0.01]
    if same:
        xs = [cen(b)[0] for b in same]; return (min(xs) - 2.2 * u, max(xs) + 2.2 * u)
    pre = [b for tt, b in W if tt < t - 0.01]; nxt = [b for tt, b in W if tt > t + 0.01]
    x0 = max(b[2] for b in pre) + 0.2 * u if pre else cb[0]
    x1 = min(b[0] for b in nxt) - 0.2 * u if nxt else cb[2]
    if x1 <= x0: x0, x1 = x0 - 2 * u, x0 + 2 * u
    return (x0, x1)
def band(r, I, u):
    L = r['lines']; s, st = r['sys'], r['staff']
    top, bot = L[0] - 5 * u, L[4] + 5 * u
    up = I['staves'].get((s, st - 1)); dn = I['staves'].get((s, st + 1))
    if up: top = max(top, (up[4] + L[0]) / 2)
    if dn: bot = min(bot, (L[4] + dn[0]) / 2)
    return top, bot
HEADS = lambda o: o['src'] == 'detector' and o['cat'] == 'notehead'
def find(I, R, pred): return [o for o in I['objs'] if pred(o) and (overl(o['box'], R))]
def residual(plate, pg, R):
    return [c for c in comps(plate, pg) if overl(c['box'], R)]
def owners_at(I, R, exclude=()):
    """decided boxes or claims of OTHER readers that hold ink at R"""
    out = []
    for o in I['objs']:
        if o['src'] == 'detector' and o['status'] in ('decided', 'kept') and o['kind'] not in ('staff', 'brace', 'ledgerLine') and o['cat'] not in exclude and inside(o['box'], R):
            out.append('box:' + o['kind'])
    for c in I['claims']:
        if c['owner'] in exclude or c['owner'] in ('barline', 'leading_column', 'bracket'): continue
        if any(inside(b, R) for b in c['boxes']): out.append('claim:' + c['owner'])
    return sorted(set(out))
def classify(r):
    plate, pg = r['plate'], r['page']; I = index(plate, pg); u = UNIT[plate]
    k = r['kind']; cb = r['cell_box']; L = r['lines']
    if not cb or not L: return ('?', 'no cell', None)
    xw = xwin(r, u); top, bot = band(r, I, u)
    if k == 'extra (written, none printed)': return ('iii', 'written where none printed', None)
    if k == 'head' and r['loss'] in ('note one step off', 'note two or more steps off'): return ('iv', 'head read, placed a step off', None)
    if k in ('head', 'head (grace)'):
        y = ypitch(plate, pg, r['sys'], r['staff'], L, r['truth'] if r['item_kind'] == 'pitch' else None)
        if y is None: y = (L[0] + L[4]) / 2
        R = (xw[0], y - 0.9 * u, xw[1], y + 0.9 * u)
        hs = find(I, R, HEADS)
        if any(h['status'] == 'decided' for h in hs): return ('iv', 'head box decided, note not written', R)
        if hs:
            h = max(hs, key=lambda h: h['score'] or 0); why = str(h['why'])
            if 'claim' in why or 'owner' in why or 'rest' in why or 'dynamic' in why or 'word' in why: return ('iii', 'head refused: ' + why, R)
            return ('ii', 'head box refused: ' + why, R)
        hc = [c for c in I['claims'] if c['owner'] in ('head', 'page_head_one') and any(overl(b, R) for b in c['boxes'])]
        ow = owners_at(I, R, exclude=('notehead', 'head', 'page_head_one'))
        res = residual(plate, pg, R)
        if res: return ('i', 'no head box; unclaimed ink here' + (' (beside ' + ','.join(ow) + ')' if ow else ''), R)
        if hc: return ('ii', 'page head claim, no head box', R)
        if ow: return ('iii', 'ink held by ' + ','.join(ow), R)
        return ('i?', 'no head box, no unclaimed ink found at the estimated place', R)
    if k == 'accidental':
        R = (xw[0] - 2.5 * u, L[0] - 4 * u, xw[1], L[4] + 4 * u)
        acc = find(I, R, lambda o: o['src'] == 'detector' and o['cat'] == 'accidental')
        if any(a['status'] == 'decided' for a in acc): return ('iv', 'accidental box decided (owner/carry later)', R)
        if acc: return ('ii', 'accidental box refused: ' + str(acc[0]['why']), R)
        return ('iv', 'no accidental printed here (key/carry rule)', R)
    if k == 'rest':
        R = (xw[0], L[0] - 1 * u, xw[1], L[4] + 1 * u)
        rs = find(I, R, lambda o: o['src'] == 'detector' and o['cat'] == 'rest')
        rc = [c for c in I['claims'] if c['owner'] in ('rest', 'whole_rest') and any(overl(b, R) for b in c['boxes'])]
        if any(x['status'] == 'decided' for x in rs) or rc: return ('iv', 'rest box/claim decided', R)
        if rs: return ('ii', 'rest box refused: ' + str(rs[0]['why']), R)
        ow = owners_at(I, R, exclude=('rest', 'whole_rest'))
        res = residual(plate, pg, R)
        if res: return ('i', 'no rest box; unclaimed ink here', R)
        if ow: return ('iii', 'ink held by ' + ','.join(ow), R)
        return ('i?', 'no rest box, no unclaimed ink', R)
    if k in ('flag/beam (value)', 'dot'):
        R = (xw[0], top, xw[1] + 1.5 * u, bot)
        cat = 'flag' if k.startswith('flag') else None
        fs = find(I, R, lambda o: o['src'] == 'detector' and (o['cat'] == 'flag' if cat else o['kind'] == 'augmentationDot'))
        if any(f['status'] in ('decided', 'kept') for f in fs): return ('iv', k + ' box read, value lost later', R)
        if fs: return ('ii', k + ' box refused: ' + str(fs[0]['why']), R)
        res = residual(plate, pg, R)
        if res: return ('i', 'no %s box; unclaimed ink here' % k, R)
        return ('iv', 'value from bar/beam, no mark lost', R)
    if k in ('tie', 'slur'):
        R = (xw[0] - 2 * u, top, xw[1] + 2 * u, bot)
        lft = lambda o: isinstance(o['box'], (list, tuple)) and R[0] <= float(o['box'][0]) <= R[2] or (isinstance(o['box'], (list, tuple)) and float(o['box'][0]) < R[0] and float(o['box'][2]) > R[0] and float(o['box'][0]) < cb[0] + u)
        arcs = [o for o in find(I, R, lambda o: (o['src'] == 'detector' and o['kind'] in ('slur', 'tie'))) if lft(o)]
        pa = [o for o in find(I, R, lambda o: o['src'] in ('page_arcs', 'abstain:page_span', 'abstain:system_arc')) if lft(o)]
        ac = [c for c in I['claims'] if c['owner'] == 'arc' and any(overl(b, R) for b in c['boxes'])]
        if any(a['status'] == 'decided' for a in arcs) or ac: return ('iv', 'arc decided here (kind/ends/binding lost later)', R)
        if arcs or pa: return ('ii', 'arc seen, refused: ' + ','.join(sorted({str(a['why'] or a['src']) for a in arcs + pa}))[:80], R)
        res = residual(plate, pg, R)
        if res: return ('i', 'no arc seen; unclaimed ink here', R)
        return ('i?', 'no arc seen, no unclaimed ink', R)
    if k in ('dynamic letter', 'word', 'hairpin', 'articulation', 'other', 'tremolo slash'):
        if k == 'tremolo slash':
            R = (xw[0], L[0] - 4 * u, xw[1], L[4] + 4 * u)
            tc = [c for c in I['claims'] if c['owner'] == 'tremolo' and any(overl(b, R) for b in c['boxes'])]
            ar = find(I, R, lambda o: o['src'] == 'detector' and o['kind'] == 'arpeggiato')
            if tc or any(a['status'] == 'decided' for a in ar): return ('iv', 'slash claimed (bound/written later)', R)
            if ar: return ('ii', 'slash box refused: ' + str(ar[0]['why']), R)
            return ('ii', 'stem-slash finder saw strokes under its cut (2.501)', R)
        if k == 'hairpin':
            R = (xw[0] - 2 * u, top, xw[1] + 2 * u, bot)
            lft = lambda o: isinstance(o['box'], (list, tuple)) and (R[0] <= float(o['box'][0]) <= R[2] or float(o['box'][0]) < cb[0] + u <= float(o['box'][2]))
            hp = [o for o in find(I, R, lambda o: o['src'] == 'hairpin_reader' or (o['src'] == 'detector' and 'Hairpin' in o['kind'])) if lft(o)]
            ab = [o for o in find(I, R, lambda o: o['src'] == 'abstain:wedge_box') if lft(o)]
            if any(h['status'] in ('decided', 'kept') for h in hp): return ('iv', 'hairpin read here (bound/written later)', R)
            if hp or ab: return ('ii', 'hairpin seen, refused: ' + ','.join(sorted({str(a['why']) for a in hp + ab}))[:80], R)
            res = [c for c in residual(plate, pg, R) if (c['box'][2] - c['box'][0]) > 1.5 * u]
            if res: return ('i', 'no hairpin seen; unclaimed long ink here', R)
            return ('i?', 'no hairpin seen, no unclaimed long ink', R)
        if k == 'dynamic letter':
            R = (xw[0] - 1.5 * u, top, xw[1] + 1.5 * u, bot)
            dy = find(I, R, lambda o: o['src'] == 'detector' and o['cat'] == 'dynamic')
            if any(d['status'] == 'decided' for d in dy): return ('iv', 'dynamic letter decided (spelled/placed later)', R)
            if dy: return ('ii', 'dynamic box refused: ' + str(dy[0]['why']), R)
            wc = [c for c in I['claims'] if c['owner'] == 'word' and any(overl(b, R) for b in c['boxes'])]
            res = residual(plate, pg, R)
            if res: return ('i', 'no dynamic box; unclaimed ink here' + (' (word claim near)' if wc else ''), R)
            if wc: return ('iii', 'held by a word claim', R)
            return ('i?', 'no dynamic box, no unclaimed ink', R)
        if k == 'word':
            R = (xw[0] - 2 * u, top, xw[1] + 4 * u, bot)
            ww = find(I, R, lambda o: o['src'] == 'word_reader')
            wc = [c for c in I['claims'] if c['owner'] == 'word' and any(overl(b, R) for b in c['boxes'])]
            ab = find(I, R, lambda o: o['src'] == 'abstain:direction_word')
            if ww or wc: return ('iv', 'word read here (spelled/placed later)', R)
            if ab: return ('ii', 'word candidate refused: ' + str(ab[0]['why']), R)
            res = residual(plate, pg, R)
            dy = find(I, R, lambda o: o['src'] == 'detector' and o['cat'] == 'dynamic' and o['status'] == 'decided')
            if res: return ('i', 'no word seen; unclaimed ink here', R)
            if dy: return ('iii', 'held by dynamic letters', R)
            return ('i?', 'no word seen, no unclaimed ink', R)
        if k == 'articulation':
            if r['item_kind'] == 'mark:staccato' and r['got'] and not r['truth']: return ('iii', 'staccato written where none printed', None)
            R = (xw[0] - u, top, xw[1] + u, bot)
            fm = find(I, R, lambda o: o['src'] == 'detector' and o['cat'] == 'ornament' and o['kind'] != 'arpeggiato')
            if fm: return ('iv', 'mark box read (owner/writer lost it)', R)
            res = residual(plate, pg, R)
            if res: return ('i', 'no mark box; unclaimed ink here', R)
            return ('i?', 'no mark box, no unclaimed ink', R)
        R = (xw[0] - u, top, xw[1] + u, bot)
        res = residual(plate, pg, R)
        return ('i' if res else 'i?', 'other: ' + r['item_kind'], R)
    return ('?', 'unhandled ' + k, None)
def outside_crop(r, ev):
    """is the evidence (residual comps / region) outside every cell crop of its own staff?"""
    I = index(r['plate'], r['page'])
    cbs = [b for (s, st, c), b in I['cells'].items() if s == r['sys'] and st == r['staff']]
    return not any(b[0] <= ev[0] <= b[2] and b[1] <= ev[1] <= b[3] for b in cbs)
if __name__ == '__main__':
    rows = pickle.load(open(SC + 'fl_rows.pkl', 'rb'))
    for r in rows:
        cat, why, R = classify(r); r['cat'], r['why'], r['R'] = cat, why, R
        r['res'] = residual(r['plate'], r['page'], R) if R and cat in ('i', 'ii') else []
        if r['res']:
            c = max(r['res'], key=lambda c: c['area']); r['ev'] = cen(c['box'])
        elif R: r['ev'] = cen(R)
        else: r['ev'] = None
        r['outside'] = outside_crop(r, r['ev']) if r['ev'] and cat in ('i', 'ii', 'i?') else None
    pickle.dump(rows, open(SC + 'fl_cls.pkl', 'wb'))
    T = collections.Counter((r['kind'], r['cat'], 'hidden' if r['seen'] == 'hidden' else 'marked', r['plate']) for r in rows)
    for k, v in sorted(T.items()): print(k, v)
    print(collections.Counter(r['why'][:60] for r in rows).most_common(40))
