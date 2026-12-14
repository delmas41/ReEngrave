"""Boxing class of each finder site, from the detector's boxes (read only; Litolff record lit_heads.pkl, Brahms brah_heads.pkl).
Classes (priority order): across_both, between_lines, no_box, twin_refused, one_per_head, other."""
import pickle, collections
W = '/private/tmp/claude-501/s/939606582134/scratchpad/w/'
REF = {'lit': pickle.load(open(W + 'lit_heads.pkl', 'rb'))}
try: REF['brah'] = pickle.load(open(W + 'brah_heads.pkl', 'rb'))
except Exception: pass
_by = {}
def boxes_of(who, p):
    k = (who, p)
    if k not in _by:
        _by[k] = [dict(id=i, **v) for i, v in REF[who].items() if v['page'] == p]
    return _by[k]
REFUSE = ('stacked_head_duplicate', 'mark_group_duplicate', 'notehead_is_a_duplicate_box')
def refused(b):
    """reason if the box was refused as a twin, 'other:<reason>' if refused for another reason, else None"""
    for q in b['verdicts']:
        if q[0] != 'notehead_is_not_a_notehead': continue
        if q[3] in REFUSE: return q[3]
    for q in b['verdicts']:
        if q[0] == 'notehead_is_not_a_notehead' and q[1] == 'decided' and q[2] is True and q[3] != 'notehead': return 'other:' + str(q[3])
    return None
def classify(who, s):
    sp = s['sp']; hs = s['heads']
    near = []
    for b in boxes_of(who, s['page']):
        x0, y0, x1, y1 = b['box']; cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
        if abs(cx - s['cx']) <= 1.6 * sp and s['y0'] - 0.8 * sp <= cy <= s['y1'] + 0.8 * sp:
            near.append(b)
    if not near: return 'no_box', near, []
    # a box is 'across' if it spans >= 2 of the stack's heads
    def covers(b, h):
        return b['box'][1] - 0.15 * sp <= h['cy'] <= b['box'][3] + 0.15 * sp and b['box'][0] - 0.3 * sp <= h['cx'] <= b['box'][2] + 0.3 * sp
    live = [b for b in near if refused(b) is None]
    ref = [b for b in near if refused(b) and not refused(b).startswith('other:')]
    oth = [b for b in near if refused(b) and refused(b).startswith('other:')]
    cov = {id(b): [i for i, h in enumerate(hs) if covers(b, h)] for b in near}
    across = [b for b in live if len(cov[id(b)]) >= 2 and (b['box'][3] - b['box'][1]) >= 1.5 * sp]
    heads_with_live = {i for b in live for i in cov[id(b)]}
    heads_with_any = {i for b in near for i in cov[id(b)]}
    between = []
    for b in live:
        if cov[id(b)]: continue
        cy = (b['box'][1] + b['box'][3]) / 2
        ys = sorted(h['cy'] for h in hs)
        if ys[0] - 0.2 * sp <= cy <= ys[-1] + 0.2 * sp: between.append(b)
    if across: return 'across_both', near, across
    if between: return 'between_lines', near, between
    miss = [i for i in range(len(hs)) if i not in heads_with_live]
    if ref and any(i in heads_with_any for i in miss): return 'twin_refused', near, ref
    if miss and not ref: return 'no_box', near, []
    if ref: return 'twin_refused', near, ref
    if len(heads_with_live) == len(hs): 
        own = {}
        for b in live:
            for i in cov[id(b)]: own.setdefault(i, []).append(b)
        if all(len(v) == 1 for v in own.values()) and len({id(v[0]) for v in own.values()}) == len(hs): return 'one_per_head', near, live
    return 'other', near, live

import re
LET = {'C': 0, 'D': 1, 'E': 2, 'F': 3, 'G': 4, 'A': 5, 'B': 6}
def dia(p):
    m = re.match(r'([A-G])([#bn]*)(-?\d+)', p); return int(m.group(3)) * 7 + LET[m.group(1)]
_H = None
def hosts_by_rg():
    global _H
    if _H is None:
        H = pickle.load(open(W + 'lit_hosts.pkl', 'rb')); _H = collections.defaultdict(list)
        for h in H:
            if h['kind'] == 'note' and h['pitch']: _H[h['rg']].append(h)
    return _H
def written(who, s, boxes):
    """(status, pitches): written pitches from the hosts of the site's boxes; right if the written diatonic gaps equal the ink's (ours)"""
    if who != 'lit': return 'not_joined', []
    hb = hosts_by_rg(); ps = []
    for b in boxes:
        for h in hb.get(b['id'], []): ps.append(h['pitch'])
    ps = sorted(set(ps), key=dia)
    if not ps: return 'none_written', ps
    if len(ps) < len(s['heads']): return 'partner_not_written', ps
    ds = [dia(p) for p in ps]; gaps = [b - a for a, b in zip(ds, ds[1:])]
    ink = sorted(s['steps']) if s['steps'] else []
    if len(ps) == len(s['heads']) and sorted(gaps) == ink: return 'consistent', ps
    return 'inconsistent', ps

def used_boxes(who, s, near):
    """boxes that cover one of the stack's heads (live ones) -- the ones whose written value is the stack's"""
    sp = s['sp']; out = []
    for b in near:
        if refused(b): continue
        for h in s['heads']:
            if b['box'][1] - 0.15 * sp <= h['cy'] <= b['box'][3] + 0.15 * sp and b['box'][0] - 0.3 * sp <= h['cx'] <= b['box'][2] + 0.3 * sp:
                out.append(b); break
    return out
