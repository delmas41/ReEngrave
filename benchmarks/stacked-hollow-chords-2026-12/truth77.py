"""Every narrow hollow chord in Sean's bar truth (Litolff p2, p3): detector boxing, what was written, right/wrong, seen. OFF = the 12-13 night tree
(2.469 round 2 OFF arm), ON = same with OMR_CHORD_HEAD_AT_ITS_STEP. Read only; boxes located by the truth pitch's own staff position (ours)."""
import json, re, csv, collections, truth as TR, finder as F
D = '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af2783835ba3c96e0/out/lane-report/2469/litolff.r2a/work/litolff.%s.'
PART = {'Flutes': 'P1', 'Oboes': 'P2', 'Clarinets': 'P3', 'Bassoons': 'P4', 'Horns': 'P5', 'Trumpets': 'P6', 'Timpani': 'P7', 'Violin I': 'P8', 'Violin II': 'P9', 'Viola': 'P10', 'Cello & Bass': 'P11'}
LET = {'C': 0, 'D': 1, 'E': 2, 'F': 3, 'G': 4, 'A': 5, 'B': 6}
CLEFS = {'G': ('E', 4), 'F': ('G', 2), 'alto': ('F', 3), 'tenor': ('D', 3)}
def dia(l, o): return o * 7 + LET[l]
def tparse(p):
    m = re.match(r'([A-G])([#bn]*)(-?\d+)$', p); a = m.group(2)
    return (m.group(1), int(m.group(3)), (a.count('#') - a.count('b')))
def wparse(p):
    m = re.match(r'([A-G])(.*)$', p); r = m.group(2)
    if r.startswith('-'): return (m.group(1), int(r[2:]), -1)
    if len(r) == 2: return (m.group(1), int(r[1]), int(r[0]))
    return (m.group(1), int(r), 0)
def load(arm):
    S = json.load(open(D % arm + 'symbols.json')); M = json.load(open(D % arm + 'mini-record.json'))
    R = {}
    for o in M['observations']:
        if o['quantity'] == 'glyph_box' and str(o['value'][0]).startswith('notehead'):
            R[o['subject']] = dict(page=int(o['subject'].split('/')[1]), cls=o['value'][0], box=o['detail']['bbox_page_px'], verd=[])
    for v in M['verdicts']:
        if v['subject'] in R and v['quantity'] == 'notehead_is_not_a_notehead': R[v['subject']]['verd'].append((v['outcome'], v['value'], v['reason']))
    red = set()
    for kind, d in S['red_bar_reasons'].items():
        for e in d.get('list', []): red.add((e['page'], e['system'], e['staff'], int(e['measure'])))
    return dict(S=S, R=R, red=red)
ARMS = {a: load(a) for a in ('off', 'on')}
def refusal(b):
    for o, v, r in b['verd']:
        if r in ('stacked_head_duplicate', 'mark_group_duplicate', 'notehead_is_a_duplicate_box'): return 'twin'
    for o, v, r in b['verd']:
        if o == 'decided' and v is True and r != 'notehead': return 'other'
    return None
def chords_of(page):
    out = []
    for b in TR.load(page):
        # chord onset rank among the bar's narrow chords
        for k, c in enumerate([c for c in b['chords'] if c['narrow']]): out.append((b, c, k))
    return out
def staff_for(page, b):
    staves, _ = F.cmap('lit', page); x0, y0, x1, y1 = b['box']
    best = [s for s in staves if s['system_index'] == b['system'] and y0 - 5 <= s['line_ys'][2] <= y1 + 5]
    if not best: best = [s for s in staves if s['system_index'] == b['system'] and y0 - 40 <= s['line_ys'][2] <= y1 + 40]
    return best[0] if best else None
def boxing(arm, page, b, st, pitches, rank):
    R = [v for v in ARMS[arm]['R'].values() if v['page'] == page]
    x0, y0, x1, y1 = b['box']; ys = st['line_ys']; sp = (ys[4] - ys[0]) / 4
    cands = []
    for clef, (bl, bo) in CLEFS.items():
        base = dia(bl, bo); hy = [ys[4] - (dia(l, o) - base) * sp / 2 for l, o, a in pitches]
        cols = collections.defaultdict(list)
        for v in R:
            cx = (v['box'][0] + v['box'][2]) / 2; cy = (v['box'][1] + v['box'][3]) / 2
            if not (x0 - 4 <= cx <= x1 + 4): continue
            for i, y in enumerate(hy):
                if abs(cy - y) <= 0.6 * sp: cols[round(cx / (0.9 * sp))].append((i, v, cx))
        scored = sorted(((len({i for i, v, c in L}), k) for k, L in cols.items()), reverse=True)
        cands.append((scored[0][0] if scored else 0, clef, hy, cols, scored))
    cands.sort(key=lambda t: -t[0]); cov, clef, hy, cols, scored = cands[0]
    if cov == 0: return 'no_box', clef, 0, hy, []
    top = [k for c, k in scored if c == cov]; top.sort(); k = top[min(rank, len(top) - 1)]
    L = cols[k]; bx = {id(v): v for i, v, c in L}.values()
    # all boxes in that column (also ones covering only the gap)
    cxm = sum(c for i, v, c in L) / len(L); allb = [v for v in R if abs((v['box'][0] + v['box'][2]) / 2 - cxm) <= 0.9 * sp and min(hy) - 1.2 * sp <= (v['box'][1] + v['box'][3]) / 2 <= max(hy) + 1.2 * sp]
    live = [v for v in allb if refusal(v) is None]; tw = [v for v in allb if refusal(v) == 'twin']
    covers = lambda v, y: v['box'][1] - 0.15 * sp <= y <= v['box'][3] + 0.15 * sp
    across = [v for v in live if sum(covers(v, y) for y in hy) >= 2 and (v['box'][3] - v['box'][1]) >= 1.5 * sp]
    between = [v for v in live if not any(covers(v, y) for y in hy)]
    nolive = [i for i, y in enumerate(hy) if not any(covers(v, y) for v in live)]
    if across: cl = 'across_both'
    elif between: cl = 'between_lines'
    elif nolive and any(any(covers(v, hy[i]) for v in tw) for i in nolive): cl = 'twin_refused'
    elif nolive: cl = 'partner_no_box'
    elif all(sum(covers(v, y) for v in live) == 1 for y in hy): cl = 'one_per_head'
    else: cl = 'other'
    return cl, clef, cov, hy, allb
rows = []
for page in (2, 3):
    for (b, c, rank) in chords_of(page):
        st = staff_for(page, b)
        tp = [tparse(p) for p in c['pitches']]; part = PART[b['name']]
        row = dict(page=page, system=b['system'], staff=b['staff'], bar=b['bar'], instrument=b['name'], printed=' '.join(c['pitches']), shape='half' if c['val'] == 2 else 'whole',
                   interval=('second' if min(c['gaps']) == 1 else 'third' if min(c['gaps']) == 2 else 'fourth+'))
        for arm in ('off', 'on'):
            if st is None: row.update({'boxing_' + arm: 'no_staff'}); continue
            cl, clef, cov, hy, allb = boxing(arm, page, b, st, tp, rank)
            S = ARMS[arm]['S']
            hs = [h for h in S['hosts'] if h['kind'] == 'note' and h['part'] == part and h['measure'] == str(b['bar']) and h['type'] in ('half', 'whole') and h['pitch']]
            ons = sorted({h['onset'] for h in hs}, key=lambda s: eval(s.replace('/', '/')) if re.match(r'^[\d/ .]+$', s) else 0)
            sel = [h for h in hs if ons and h['onset'] == ons[min(rank, len(ons) - 1)]]
            wr = sorted({wparse(h['pitch']) for h in sel}, key=lambda t: dia(t[0], t[1]))
            T = set(tp); Wset = set(wr)
            if Wset == T: res, kind = 'RIGHT', ''
            else:
                tl = {(l, o) for l, o, a in T}; wl = {(l, o) for l, o, a in Wset}
                if tl == wl: kind = 'accidental_only'
                else:
                    miss = tl - wl; extra = wl - tl
                    if not wl: kind = 'missing_all'
                    elif miss and extra and len(miss) == len(extra) and all(any(abs(dia(*m) - dia(*e)) == 1 for e in extra) for m in miss): kind = 'step_off'
                    elif miss and not extra: kind = 'note_missing'
                    elif extra and not miss: kind = 'extra_note'
                    else: kind = 'step_off_or_mixed'
                res = 'WRONG'
            blue = any(h['blue'] for h in S['hosts'] if h['part'] == part and h['measure'] == str(b['bar']))
            red = (page, b['system'], b['staff'], int(b['bar'])) in ARMS[arm]['red']
            row.update({'boxing_' + arm: cl, 'clef_' + arm: clef, 'written_' + arm: ' '.join('%s%s%d' % (l, {-1: 'b', 0: '', 1: '#'}.get(a, '?'), o) for l, o, a in wr) or 'nothing', 'result_' + arm: res, 'wrong_kind_' + arm: kind, 'blue_in_bar_' + arm: blue, 'red_bar_' + arm: red, 'seen_' + arm: ('red' if red else 'blue' if blue else 'hidden') if res == 'WRONG' else ''})
        rows.append(row)
cols = list(rows[0])
with open('truth77.tsv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols, delimiter='\t'); w.writeheader(); w.writerows(rows)

import pickle; pickle.dump(rows, open('/private/tmp/claude-501/s/939606582134/scratchpad/w/truth77_rows.pkl', 'wb'))
print(len(rows))
