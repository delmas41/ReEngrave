"""ROADMAP 2.637 round 1 (c): the same ink reading on what we lose, and what it would invent.
For every traced piece whose two ends the ink names (inkarc), with both heads' places read from ink: the ink's kind (same place -> tie unless the
written pitches differ by an accidental only, different -> slur). Then, against his truth:
  lost ties (his tie, our file has none at that note): read at his answer / at ours (slur) / elsewhere / silent;
  invents: an ink tie at a note his page has no tie on (his note found, his tie item absent or 'not tied');
  changes right: a right arc of the file the ink reading calls the other kind (the gate's disagree count).
usage: lost.py ARMDIR ARM OUT"""
import sys, json, collections, re, os
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/l2637')
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab48fc2588ec9eb7e')
import inkarc as IA
import xml.etree.ElementTree as ET
from tools.omr.staged import page_arc_bind as PB
armdir, arm, outp = sys.argv[1:4]
L = '/private/tmp/claude-501/s/939606582134/scratchpad/l2637'
TAGS = {'f013': ('fs', [1, 3]), 'f0259': ('fs', [2, 5, 9]), 'f078': ('fs', [7, 8]), 'br014': ('bra', [1, 4])}
ALT = {None: '', '0': '', '-1': 'b', '1': '#', '-2': 'bb', '2': 'x'}


def notes_of(xml):
    """rg -> (pitch, onset in its measure)"""
    out = {}
    root = ET.fromstring(xml)
    div = 1
    for part in root.findall('part'):
        ev = {}
        for m in part.findall('measure'):
            pos = 0; last = 0
            for el in m:
                if el.tag == 'attributes' and el.find('divisions') is not None:
                    div = int(el.findtext('divisions'))
                if el.tag == 'backup':
                    pos -= int(el.findtext('duration') or 0)
                if el.tag == 'forward':
                    pos += int(el.findtext('duration') or 0)
                if el.tag != 'note':
                    continue
                ch = el.find('chord') is not None
                vo = el.findtext('voice') or '1'
                if not ch:
                    ev[vo] = ev.get(vo, 0) + 1
                on = last if ch else pos
                if not ch:
                    last = pos
                    if el.find('grace') is None:
                        pos += int(el.findtext('duration') or 0)
                p = el.find('pitch')
                if p is not None and el.get('rg'):
                    a = p.find('alter')
                    out[el.get('rg')] = (p.findtext('step') + ALT.get(a.text if a is not None else None, '?') + p.findtext('octave'), round(on / div, 4), (part.get('id'), vo, ev.get(vo, 0)))
    return out


def gb(g):
    a = g.split('/'); return int(a[1]), int(a[2]), int(a[3]), int(a[4])


res = collections.Counter(); rows = []
for tag, (plate, pages) in TAGS.items():
    if os.environ.get('TAGS') and tag not in os.environ['TAGS'].split(','):
        continue
    V, O = IA.load_facts('%s/%s.%s.facts.json' % (armdir, tag, arm))
    xml = open('%s/%s.%s.musicxml' % (armdir, tag, arm)).read()
    notes = notes_of(xml)
    items = json.load(open('%s/items.%s.%s.json' % (L, tag, arm)))
    ties = {}
    pitchkeys = set()
    for it in items:
        if it['kind'] == 'tie':
            ties[(it['page'], it['system'], it['staff'], it['cell'], it['sub'].replace('-', 'b'))] = it
        if it['kind'] == 'pitch':
            pitchkeys.add((it['page'], it['system'], it['staff'], it['cell'], it['sub'].replace('-', 'b')))
    mg = collections.defaultdict(list)
    for o in O['mark_group']:
        if (o.get('detail') or {}).get('family') == 'notehead':
            mg[o['value']].append(o['subject'])
    group = {k: v for v in mg.values() for k in v}
    for pg in pages:
        P = IA.Page(plate, pg, V, O)
        hb_ = [P.heads[k] for k in P.heads if k not in P.refused]
        binding = {}
        for v in V['page_arc_binding']:
            if v['subject'] == 'page/%d' % pg:
                for r in (v.get('detail') or {}).get('runs') or ():
                    binding[(r.get('row'), r.get('piece'))] = r
        for o in O['page_arc']:
            if o['subject'] != 'page/%d' % pg or o.get('value') != 'run' or not (o.get('detail') or {}).get('ends'):
                continue
            d0 = o['detail']; sp = float(d0.get('space_page_px') or 0)
            if sp <= 0 or not d0.get('points'):
                continue
            for d in [q for pc in PB.pieces_of(dict(d0), sp) for q in PB.split_at_meeting_heads(pc, hb_, sp)]:
                b = binding.get((o['id'], d.get('piece'))) or binding.get((o['id'], None)) or {}
                home = b.get('home') or ('staff/%d/%d/%d' % (pg, d['staff'][0], d['staff'][1]) if d.get('staff') else None)
                if home is None:
                    continue
                core = d.get('core_ends') or [d['points'][0][:2], d['points'][-1][:2]]
                el, wl = IA.bind_end_by_ink(P, d, tuple(map(float, core[0])), home, sp)
                er, wr = IA.bind_end_by_ink(P, d, tuple(map(float, core[1])), home, sp)
                if wl or wr or not el or not er:
                    continue
                # the written note each end names (the box the file writes, any box of that head)
                def written(e):
                    ks = set(e['twins']) | {m for k in e['twins'] for m in group.get(k, [k])}
                    w = [k for k in sorted(ks) if k in notes]
                    return w[0] if w else None
                A, B = written(el), written(er)
                if not A or not B or A == B or gb(A)[:2] != gb(B)[:2]:
                    continue
                pa, _ = IA.place_of(P, [A] if A in P.place else sorted(set(el['twins'])))
                pb, _ = IA.place_of(P, [B] if B in P.place else sorted(set(er['twins'])))
                (na, ta, ea), (nb, tb, eb) = notes[A], notes[B]
                betw = eb[2] - ea[2] - 1 if ea[:2] == eb[:2] else None
                if pa is None or pb is None:
                    kind = None
                elif pa == pb:
                    kind = 'tie' if na == nb and betw == 0 else 'slur'          # notes between: a slur          # one place, the written alteration changed: the accidental makes it another note
                else:
                    kind = 'slur'
                # his answer at A
                hk = (gb(A)[0], gb(A)[1], gb(A)[2], gb(A)[3], 'beat %g %s' % (ta, na))
                his = ties.get(hk)
                his_note = hk in pitchkeys
                row = dict(tag=tag, page=pg, A=A, B=B, na=na, nb=nb, ink_kind=kind, binder_status=b.get('status'), binder_kind=b.get('kind'),
                           binder_why=b.get('why'), his_tie=(his or {}).get('truth'), our=(his or {}).get('got'), verdict=(his or {}).get('verdict'),
                           where=(his or {}).get('where'), his_note=his_note)
                rows.append(row)
        del P
json.dump(rows, open(outp, 'w'), default=str)
C = collections.Counter()
for r in rows:
    pl = 'bra' if r['tag'] == 'br014' else 'lit'
    if r['his_tie'] == 'tied' and r['our'] != 'tied':
        C[(pl, 'his tie we lose', 'ink: ' + str(r['ink_kind']))] += 1
    elif r['his_tie'] == 'tied':
        C[(pl, 'his tie we write', 'ink: ' + str(r['ink_kind']))] += 1
    elif r['ink_kind'] == 'tie' and r['his_note']:
        C[(pl, 'NO tie on his page', 'ink: tie (INVENTS)')] += 1
    elif r['ink_kind'] == 'tie':
        C[(pl, 'his note not found', 'ink: tie')] += 1
for k, n in sorted(C.items()):
    print(n, k)
