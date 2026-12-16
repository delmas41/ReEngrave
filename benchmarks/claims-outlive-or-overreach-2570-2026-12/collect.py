"""2.570 count collector. READ-ONLY over lane 2.564's per-page row slices of the 20261216-night whole-movement records
(plain-JSON row dumps, one streaming pass each, made earlier; nothing loaded through the project loader).
usage: collect.py PLATE   (litolff|brahms)  -> writes out/<plate>.json (rows) """
import collections, glob, json, os, re, sys
S = '/private/tmp/claude-501/s/939606582134/scratchpad'
PL = {'litolff': S + '/2564/lit', 'brahms': S + '/bf'}
plate = sys.argv[1]; D = PL[plate]
OUT = os.path.dirname(os.path.abspath(__file__)) + '/out'; os.makedirs(OUT, exist_ok=True)
# family of a box -> the quantity whose verdict says "this box is not that mark"
ISNOT = {'notehead_is_not_a_notehead': 'head', 'rest_is_not_a_rest': 'rest', 'accidental_is_not_an_accidental': 'accidental',
         'arc_is_not_an_arc': 'arc', 'dynamic_is_not_a_dynamic': 'dynamic', 'ledger_is_not_a_ledger': 'ledger',
         'articulation_is_not_an_articulation': 'mark', 'arpeggiato_is_not_an_arpeggiato': 'mark', 'flag_is_not_a_flag': 'flag',
         'tuplet_marker_is_not_a_marker': 'mark', 'keysig_marker_is_not_a_marker': 'keysig_marker'}
COPY = ('notehead_is_a_duplicate_box', 'stacked_head_duplicate', 'rest_is_a_duplicate_box', 'owned_by_another_staff')
fates = {}
for f in glob.glob(D + '/exp/s*.json'):
    fates.update(json.load(open(f))['fates'])
rows = {'strokes': [], 'boxes': [], 'claimed_by': [], 'stems': [], 'gbox': {}}
pages = sorted(int(re.search(r'p(\d+)\.verdicts', f).group(1)) for f in glob.glob(D + '/slices/p*.verdicts.jsonl'))
for pg in pages:
    base = '%s/slices/p%d' % (D, pg)
    status = {}      # glyph key -> (family, refused, reason, outcome)
    whole = {}       # glyph key -> whole rest verdict value
    owner_v = {}     # cell -> strokes
    hs = {}          # glyph -> stem_box
    cell_of_head = {}
    for l in open(base + '.verdicts.jsonl'):
        if '"quantity":"' not in l: continue
        o = json.loads(l); q = o['quantity']
        if q in ISNOT and o['subject'].startswith('glyph/'):
            refused = (o['outcome'] == 'decided' and o['value'] is True)
            status[o['subject']] = (ISNOT[q], refused, o.get('reason'), o['outcome'], (o.get('detail') or {}).get('ink_owner'))
        elif q == 'notehead_is_a_whole_rest' and o['outcome'] == 'decided' and o['subject'].startswith('glyph/'):
            whole[o['subject']] = (o['value'], o['reason'])
        elif q in ('unboxed_ink_is_a_rest', 'head_ink_is_a_rest') and o['subject'].startswith('glyph/'):
            ok = o['outcome'] == 'decided' and isinstance(o['value'], str) and o['value'] not in ('False',)
            status[o['subject']] = ('unboxed_rest', not ok, o.get('reason'), o['outcome'], None)
        elif q == 'stroke_owner' and o['subject'].startswith('cell/'):
            owner_v[o['subject'][5:]] = o['detail']
        elif q == 'head_stem' and o['outcome'] == 'decided':
            sb = (o.get('detail') or {}).get('stem_box')
            if sb: hs[o['subject']] = (sb, o['value'])
    strokes = collections.defaultdict(dict)   # cell -> ord -> stroke obs
    gstrokes = {}; gbox = {}
    for l in open(base + '.observations.jsonl'):
        if '"quantity":"stroke"' in l[:160]:
            o = json.loads(l)
            if o['quantity'] != 'stroke': continue
            c = '/'.join(o['subject'].split('/')[1:5]); d = o['detail']; sp = float(d.get('staff_space_local_px') or 0)
            bx = d['stroke_box']
            strokes[c][int(o['subject'].split('/')[-1]) - 375000] = dict(kind=o['value'], box=bx[:4], len=d.get('length_spaces'), thick=d.get('thickness_spaces'),
                                                                        area=(float(d.get('fill') or 0) * bx[2] * bx[3] / (sp * sp)) if sp > 0 else 0.0, sp=sp)
        elif '"quantity":"glyph_strokes"' in l[:160]:
            o = json.loads(l)
            if o['quantity'] == 'glyph_strokes': gstrokes[o['subject']] = o['value']
        elif '"quantity":"glyph_box"' in l[:160]:
            o = json.loads(l)
            if o['quantity'] == 'glyph_box': gbox[o['subject']] = (o['value'][0], (o.get('detail') or {}).get('bbox_page_px'))
    for k, (cls, bb) in gbox.items():
        if bb and (cls.startswith('notehead') or cls.startswith('rest') or cls.startswith('accidental') or cls.startswith('dynamic')):
            rows['gbox'][k] = [cls, bb, fates.get(k)]
    def final(key):
        """-> ('standing'|'refused'|'copy'|'unknown', reason)"""
        s = status.get(key)
        if s is None:
            w = whole.get(key)
            if w is not None: return ('standing', 'whole_rest') if w[0] is True else ('refused', 'whole_rest:' + str(w[1]))
            return ('unknown', None)
        if not s[1]: return ('standing', s[2])
        if s[2] in COPY: return ('copy', s[2])
        return ('refused', s[2])
    for cell, d in owner_v.items():
        for ordn, st in (d.get('strokes') or {}).items():
            state, fam, owners = st[0], st[1], st[2]
            if state not in ('decided', 'merged'): continue
            ink = strokes.get(cell, {}).get(int(ordn))
            if not ink: continue
            cls = []
            for w in owners:
                w = str(w)
                if w.startswith('glyph/'): cls.append(final(w) + (w,))
                elif w.startswith('page_head/'): cls.append(('page_head', None, w))
                else: cls.append(('area', fam, w))
            rows['strokes'].append(dict(pg=pg, cell=cell, ord=int(ordn), state=state, fam=fam, owners=[(c[0], c[1], c[2]) for c in cls], kind=ink['kind'], area=ink['area'], box=ink['box'], len=ink['len']))
    # turned away: boxes refused claimed_by:K, whose claimer(s) of family K
    for key, s in status.items():
        if s[1] and s[2] and s[2].startswith('claimed_by:'):
            K = s[2].split(':', 1)[1]
            cell = '/'.join(key.split('/')[1:5]); st = (owner_v.get(cell) or {}).get('strokes') or {}
            claimers = {}
            vt = ((owner_v.get(cell) or {}).get('vetoes') or {}).get(key)
            if vt:
                rv = str(vt[1]); claimers[rv] = list(final(rv)) if rv.startswith('glyph/') else ['area', None]
                claimers[rv].append(vt[2])
            for o in gstrokes.get(key, []) or []:
                e = st.get(str(o))
                if e and e[0] in ('decided', 'merged') and (e[1] == K or (K == 'accidental' and e[1] in ('accidental', 'accidental_ink'))):
                    for w in e[2]:
                        claimers[str(w)] = final(str(w)) if str(w).startswith('glyph/') else ('area' if not str(w).startswith('page_head') else 'page_head', None)
                if e and len(e) > 4:
                    for cd in e[4]:
                        if cd[1] == K and str(cd[0]).startswith('glyph/') and str(cd[0]) != key and str(cd[0]) not in claimers:
                            claimers[str(cd[0])] = list(final(str(cd[0]))) + ['cand']
            rows['claimed_by'].append(dict(pg=pg, key=key, fam=s[0], K=K, veto=vt, fate=fates.get(key), claimers={k: list(v) for k, v in claimers.items()}, ink_owner=s[4]))
    # joined stems of every decided head: which stroke, owned by whom
    for g, (sb, side) in hs.items():
        cell = '/'.join(g.split('/')[1:5]); st = (owner_v.get(cell) or {}).get('strokes') or {}
        best, bov = None, 0
        for o, ink in strokes.get(cell, {}).items():
            bx, by, bw, bh = ink['box']
            if bx > sb[0] + sb[2] + 6 or bx + bw < sb[0] - 6: continue
            if ink['kind'] not in ('vertical', 'line', 'blob') and False: continue
            ov = min(by + bh, sb[1] + sb[3]) - max(by, sb[1])
            if ov > bov: best, bov = o, ov
        e = st.get(str(best)) if best is not None else None
        ow = []
        if e:
            for w in e[2]:
                w = str(w)
                ow.append(final(w) + (w,) if w.startswith('glyph/') else (('page_head', None, w) if w.startswith('page_head') else ('area', e[1], w)))
        rows['stems'].append(dict(pg=pg, g=g, fate=fates.get(g), stroke=best, state=e[0] if e else None, fam=e[1] if e else None, owners=[list(x) for x in ow],
                                  kind=strokes[cell][best]['kind'] if best is not None else None))
    print(plate, 'p%d' % pg, len(rows['strokes']), len(rows['claimed_by']), len(rows['stems']), flush=True)
rows['fates'] = fates
json.dump(rows, open('%s/%s.json' % (OUT, plate), 'w'))
