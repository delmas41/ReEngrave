"""2.524: one page's index of every reader's output with a page box (read-only over a saved record pickle)."""
import pickle, collections, os
SC = '/private/tmp/claude-501/s/939606582134/scratchpad/2524/'
STATUS_Q = {'notehead': 'notehead_is_not_a_notehead', 'rest': 'rest_is_not_a_rest', 'accidental': 'accidental_is_not_an_accidental',
            'dynamic': 'dynamic_is_not_a_dynamic', 'flag': 'flag_is_not_a_flag'}
CLS_Q = {'slur': 'arc_is_not_an_arc', 'tie': 'arc_is_not_an_arc', 'arpeggiato': 'arpeggiato_is_not_an_arpeggiato',
         'augmentationDot': 'dot_role'}
_R = {}
def rec(plate):
    if plate not in _R:
        _R[plate] = pickle.load(open(SC + ('lit' if plate == 'litolff' else 'bra') + '_rec.pkl', 'rb'))
    return _R[plate]
def live(vs):
    if not vs: return None
    sup = {v.get('supersedes') for v in vs}
    ch = [v for v in vs if v['id'] not in sup] or vs
    return ch[-1]
_I = {}
def index(plate, page):
    k = (plate, page)
    if k in _I: return _I[k]
    f = SC + 'idx_%s_%d.pkl' % (plate, page)
    if os.path.exists(f):
        _I[k] = pickle.load(open(f, 'rb')); return _I[k]
    r = rec(plate)
    pre = lambda s: len(s.split('/')) > 1 and s.split('/')[1] == str(page)
    V = collections.defaultdict(list)
    for v in r['verdicts']:
        if pre(v['subject']): V[(v['subject'], v['quantity'])].append(v)
    O = collections.defaultdict(list)
    for o in r['observations']:
        if pre(o['subject']): O[o['subject']].append(o)
    A = [a for a in r['abstentions'] if pre(a['subject'])]
    staves, cells, objs, strokes, claims = {}, {}, [], {}, []
    scale = collections.defaultdict(list); lines_cf = []
    for subj, os_ in O.items():
        sp = subj.split('/')
        for o in os_:
            q, d = o['quantity'], o.get('detail') or {}
            if q == 'staff_lines': staves[(int(sp[2]), int(sp[3]))] = o['value']
            elif q == 'cell_box': cells[(int(sp[2]), int(sp[3]), int(sp[4]))] = o['value']
            elif q == 'page_stroke' and 'ordinal' in d: strokes[d['ordinal']] = (d['bbox_page_px'], d.get('component'), d.get('length_spaces'), o['value'])
            elif q in ('stem', 'beam_stroke') and sp[0] == 'cell' and isinstance(o['value'], list):
                lines_cf.append(((int(sp[2]), int(sp[3]), int(sp[4])), q, o['value'], subj))
            elif q == 'glyph_box':
                cat, cls = d.get('category'), o['value'][0]
                bp = d['bbox_page_px']
                if bp[2] - bp[0] > 2: scale[tuple(int(v) for v in sp[2:5])].append(o['value'][3] / (bp[2] - bp[0]))
                sq = STATUS_Q.get(cat) or CLS_Q.get(cls)
                st, why = 'kept', None
                if sq:
                    v = live(V.get((subj, sq)))
                    if v is None: st = 'unjudged'
                    elif sq == 'dot_role':
                        st = 'decided' if v['outcome'] == 'decided' else 'refused'; why = v.get('reason') or str(v.get('value'))
                    elif v['value'] is False: st = 'decided'
                    else: st, why = 'refused', v.get('reason')
                objs.append(dict(src='detector', kind=cls, cat=cat, status=st, why=why, box=d['bbox_page_px'], subj=subj, score=o['score']))
            elif q == 'stroke' and 'bbox_page_px' in d:
                objs.append(dict(src='cell_stroke', kind=o['value'], cat='stroke', status='seen', why=None, box=d['bbox_page_px'], subj=subj))
            elif q == 'wedge_box':
                b = d.get('bbox_page_px') or o['value']
                objs.append(dict(src='hairpin_reader', kind='hairpin', cat='hairpin', status='decided', why=None, box=b, subj=subj))
            elif q == 'direction_word' and d.get('bbox_page_px'):
                objs.append(dict(src='word_reader', kind='word', cat='word', status='decided', why=str(o['value'])[:30], box=d['bbox_page_px'], subj=subj))
            elif q == 'page_arc' and d.get('bbox_page_px'):
                objs.append(dict(src='page_arcs', kind='arc', cat='arc', status='seen', why=None, box=d['bbox_page_px'], subj=subj))
            elif q == 'page_beam_ink' and d.get('bbox_page_px'):
                b = d['bbox_page_px']
                objs.append(dict(src='page_beam_ink', kind='beam', cat='beam', status='seen', why=None, box=b, subj=subj))
            elif q == 'claimed_area':
                own = d.get('owner')
                if own in ('page_boxes', 'page_claims'): continue
                st = d.get('page_strokes') or ((d.get('own_ink') or {}).get('page_strokes') if isinstance(d.get('own_ink'), dict) else None)
                box = o['value'] if isinstance(o['value'], list) and len(o['value']) == 4 and d.get('unit') == 'area' else None
                claims.append(dict(owner=own, strokes=list(st or []), box=box, subj=subj, standing=d.get('standing')))
    for a in A:
        d = a.get('detail') or {}
        b = d.get('bbox_page_px') or d.get('box')
        if b and len(b) == 4:
            objs.append(dict(src='abstain:' + a['quantity'], kind=a['quantity'], cat='refused_' + a['quantity'], status='refused',
                             why=d.get('why') or a.get('reason'), box=b, subj=a['subject']))
    for ck, q, v, subj in lines_cf:
        sc = scale.get(ck)
        if not sc or ck not in cells: continue
        sc = sorted(sc)[len(sc) // 2]; cb = cells[ck]
        b = [cb[0] + v[0] / sc, cb[1] + v[1] / sc, cb[0] + (v[0] + v[2]) / sc, cb[1] + (v[1] + v[3]) / sc]
        objs.append(dict(src='cell_' + q, kind=q, cat=q, status='decided', why=None, box=b, subj=subj))
    # claims by stroke -> boxes
    for c in claims:
        c['boxes'] = ([c['box']] if c['box'] else []) + [strokes[s][0] for s in c['strokes'] if s in strokes]
    res = dict(staves=staves, cells=cells, objs=objs, strokes=strokes, claims=claims)
    pickle.dump(res, open(f, 'wb')); _I[k] = res
    return res
if __name__ == '__main__':
    import sys
    for pl, pg in (('litolff', 2), ('litolff', 3), ('brahms', 1)):
        I = index(pl, pg)
        print(pl, pg, len(I['staves']), len(I['cells']), len(I['objs']), len(I['strokes']), len(I['claims']),
              collections.Counter((o['src'], o['status']) for o in I['objs']).most_common(30), collections.Counter(c['owner'] for c in I['claims']))
