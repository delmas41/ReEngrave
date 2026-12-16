"""2.574 knock-out and silence at reader level (no pipeline). Read only.

Page binary = the render the pipeline read (2.573's `bin_<plate>_<page>.npy`, render_page at 600 dpi). For each page the reader is run
twice: with NO head box held (every slit the rule reads, as if nothing were boxed: the knock-out) and with every head box of the record
held (what it would add). Each candidate is matched to his judged notes by place (pop2574: two witnesses).
    python3 knockout.py [SLIT_MIN]  -> SCR/l2574/knock.json"""
import json, sys, collections, numpy as np
sys.path.insert(0, '.'); sys.path.insert(0, '../..')
import pop2574 as PP
import reader_proto as W
from tools.omr.staged.stem_end_heads import is_head, _OTHER_FAMILY_PREFIXES
OTHER = _OTHER_FAMILY_PREFIXES + ('dynamic', 'flag')
#: the page-wide pass's claims a head may not take (the claim order: these claim before heads)
CLAIM_OWNERS = ('clef', 'key_signature', 'word', 'accidental_ink', 'meter', 'tremolo', 'leading_column', 'rest', 'whole_rest', 'bracket')
S = '/private/tmp/claude-501/s/939606582134/scratchpad/'
if len(sys.argv) > 1: W.SLIT_MIN_SP2 = float(sys.argv[1])
#: the coordinator's micro test (2026-12-16): a second witness, the detector's own notehead box at a low floor (det_all.py, production
#: weights at 0.05 on the pipeline's bar pictures). A slit is kept only inside a notehead box of score >= DET_FLOOR that no head box held
#: by the record holds. Unset = the slit alone.
DET_FLOOR = float(sys.argv[2]) if len(sys.argv) > 2 else None
import os
def det_ok(heads, plate, pg, held_now):
    if DET_FLOOR is None: return heads
    dets = [d['box'] for d in json.load(open(S + 'l2574/det_%s_%d.json' % (plate, pg))) if d['conf'] >= DET_FLOOR]
    def held_box(b):
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        return any(h[0] <= cx <= h[2] and h[1] <= cy <= h[3] for h in held_now)
    free = [b for b in dets if not held_box(b)]
    return [h for h in heads if any(b[0] <= h['mid'][0] <= b[2] and b[1] <= h['mid'][1] <= b[3] for b in free)]
pop, _ = PP.rows()
def local_top(ink, ln, x, sp):
    """the top staff line's y measured at x (the darkest row within 0.25 sp of the record's line, over one space of columns)"""
    y0 = int(round(ln[0])); r = int(round(0.25 * sp)); xs = slice(int(x - sp / 2), int(x + sp / 2))
    rows = [(ink[y, xs].mean(), y) for y in range(y0 - r, y0 + r + 1)]
    best = max(v for v, _ in rows)
    ys = [y for v, y in rows if v >= best - 1e-9]
    return sum(ys) / len(ys)
def claim_rect(c):
    v, d = c['value'], c.get('detail') or {}
    if d.get('rect'): return d['rect']
    if d.get('unit') == 'area' and isinstance(v, list) and len(v) == 4 and all(isinstance(t, (int, float)) for t in v): return v
    return None
PAGES = (('litolff', 2), ('litolff', 3), ('brahms', 1))
res = dict(found=[], missed=[], black_hit=[], adds=[], flags=[])
def match(c, plate, pg, sp):
    best = None
    for r in pop:
        if r['plate'] != plate or r['page'] != pg: continue
        dx, dy = abs(r['cx'] - c['mid'][0]) / sp, abs(r['cy'] - c['mid'][1]) / sp
        if dx <= 0.6 and dy <= 0.45 and (best is None or dy < best[1]): best = (r, dy, dx)
    return best
for plate, pg in PAGES:
    ink = np.load(S + 'l2573/bin_%s_%d.npy' % (plate, pg)) == 0
    P = PP.plate(plate)
    sp = float(np.median([v for k, v in P.sp.items() if k.startswith('staff/%d/' % pg)]))
    boxes = [b for b in P.boxes if int(b['subj'].split('/')[1]) == pg]
    held = [b['box'] for b in boxes if is_head(b['cls'])]
    flags = [b['box'] for b in boxes if str(b['cls']).startswith('flag')]
    other = [b['box'] for b in boxes if str(b['cls']).startswith(OTHER) and b['conf'] >= 0.25]
    claims = [claim_rect(c) for c in P.claims if c['subject'].split('/')[1] == str(pg) and (c.get('detail') or {}).get('owner') in CLAIM_OWNERS]
    claims = [c for c in claims if c]
    claimed = other + claims
    pre = W.prepare(ink, sp)
    judged = [r for r in pop if r['plate'] == plate and r['page'] == pg]
    lines = {k: v for k, v in P.lines.items() if k.startswith('staff/%d/' % pg)}
    for r in judged:
        # the knock-out: every head box of the page held EXCEPT those over this head; only stems near it
        mine = lambda b: b[0] - 0.2 * sp <= r['cx'] <= b[2] + 0.2 * sp and b[1] - 0.2 * sp <= r['cy'] <= b[3] + 0.2 * sp
        h2 = [b for b in held if not mine(b)]
        near_st = [st for st in pre['stems'] if abs(st['x'] - r['cx']) <= 2.5 * sp and st['yt'] - 4 * sp <= r['cy'] <= st['yb'] + 4 * sp]
        got = W.read_page(ink, sp, held=h2, claimed=claimed, pre=dict(pre, stems=near_st))
        cands = det_ok(got['heads'], plate, pg, h2)
        hits = [c for c in cands if abs(r['cx'] - c['mid'][0]) <= 0.6 * sp and abs(r['cy'] - c['mid'][1]) <= 0.45 * sp]
        hit = min(hits, key=lambda c: abs(r['cy'] - c['mid'][1])) if hits else None
        step = None
        if hit and r.get('pos_expected') is not None:
            ln = lines['staff/%d/%d/%d' % (r['page'], r['system'], r['staff'])]
            top = local_top(ink, ln, hit['mid'][0], sp)
            step = round((hit['mid'][1] - top) / (sp / 2.0)) - r['pos_expected']
        row = dict(id=r['id'], where=r['where'], pitch=r['pitch'], group=r['group'], hollow=r['hollow'], step_off=step,
                   dy_sp=(round((hit['mid'][1] - r['cy']) / sp, 2) if hit else None), slit=(hit['slit_sp2'] if hit else None), fill=(hit['fill'] if hit else None))
        if r['group'] == 'read' and r.get('pos_expected') is not None:   # control: the written box's own middle by the same measure
            ln = lines['staff/%d/%d/%d' % (r['page'], r['system'], r['staff'])]
            wb = r['wbox']; wy = (wb[1] + wb[3]) / 2.0
            row['written_step_off'] = round((wy - local_top(ink, ln, (wb[0] + wb[2]) / 2.0, sp)) / (sp / 2.0)) - r['pos_expected']
        if r['hollow']:
            if not hit:   # why: the refused candidates near it
                near = [c for c in got['refused'] if abs(r['cx'] - c['mid'][0]) <= 0.6 * sp and abs(r['cy'] - c['mid'][1]) <= 0.45 * sp]
                row['why'] = sorted({c['why'] for c in near}) or ['no_slit_beside_a_stem']
            res['found' if hit else 'missed'].append(row)
        elif hit:
            res['black_hit'].append(row)
    added = W.read_page(ink, sp, held=held, claimed=claimed, pre=pre)
    for c in det_ok(added['heads'], plate, pg, held):
        m = match(c, plate, pg, sp)
        res['adds'].append(dict(plate=plate, page=pg, mid=c['mid'], slit=c['slit_sp2'], fill=c['fill'], dx=c['dx_sp'], near=c['near_sp'],
                                to=(m[0]['id'] if m else None), to_group=(m[0]['group'] if m else None), to_hollow=(m[0]['hollow'] if m else None),
                                in_flag=any(f[0] <= c['mid'][0] <= f[2] and f[1] <= c['mid'][1] <= f[3] for f in flags)))
    print(plate, pg, 'sp %.1f' % sp, 'adds', len(added['heads']))
json.dump(res, open(S + 'l2574/knock.json', 'w'), indent=0)
for plate in ('litolff', 'brahms'):
    f = [x for x in res['found'] if ('-%s-' % plate[:3]) in x['id']]; m = [x for x in res['missed'] if ('-%s-' % plate[:3]) in x['id']]
    for g in ('read', 'lost'):
        print(plate, g, 'hollow found', sum(x['group'] == g for x in f), 'missed', sum(x['group'] == g for x in m),
              'wrong step', sum(x['group'] == g and x['step_off'] not in (0, None) for x in f), collections.Counter(x['step_off'] for x in f if x['group'] == g))
    print(plate, 'CONTROL written box step off (hollow read)', collections.Counter(x.get('written_step_off') for x in f + m if x['group'] == 'read'))
    print(plate, 'black heads hit', sum(('-%s-' % plate[:3]) in x['id'] for x in res['black_hit']))
print('missed why', collections.Counter(w for x in res['missed'] for w in x['why']))
a = res['adds']
print('adds:', len(a), collections.Counter((x['plate'], x['to_group'], x['to_hollow']) for x in a), 'in a flag box', sum(x['in_flag'] for x in a))
print('lost hollow found:', [x['where'] + ' ' + x['pitch'] for x in res['found'] if x['group'] == 'lost'])
print('lost hollow missed:', [(x['where'] + ' ' + x['pitch'], x['why']) for x in res['missed'] if x['group'] == 'lost'])
