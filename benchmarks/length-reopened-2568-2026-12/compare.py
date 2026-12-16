"""2.568: OFF vs ON on one re-adjudicated record: what changed in the written file (notes written plain / blue, notes not written,
red bars), and every glyph whose duration verdict moved, with which rule moved it."""
import collections, json, re, sys
A = '/private/tmp/claude-501/s/939606582134/scratchpad/l2568/arms/'
BLUE = '#1F6FEB'
def load(n, arm):
    x = open(A + '%s.%s.musicxml' % (n, arm)).read()
    notes = collections.defaultdict(lambda: {'n': 0, 'rest': False, 'blue': False})
    for m in re.finditer(r'<note rg="([^"]*)"([^>]*)>(.*?)</note>', x, re.S):
        d = notes[m.group(1)]; d['n'] += 1; d['rest'] |= '<rest' in m.group(3); d['blue'] |= BLUE in (m.group(2) + m.group(3))
    rep = json.load(open(A + '%s.%s.report.json' % (n, arm)))
    red = (rep.get('bars_written_red') or {})
    nred = red.get('count') if isinstance(red, dict) else None
    if nred is None and isinstance(red, dict): nred = len(red.get('bars_list') or [])
    return notes, json.load(open(A + '%s.%s.fates.json' % (n, arm))), json.load(open(A + '%s.%s.dur.json' % (n, arm))), nred, rep
for n in sys.argv[1:]:
    No, Fo, Do, Ro, rpo = load(n, 'off'); Nn, Fn, Dn, Rn, rpn = load(n, 'on')
    def tally(N): 
        c = collections.Counter()
        for k, d in N.items():
            if d['rest']: continue
            c['blue' if d['blue'] else 'plain'] += 1
        return c
    to, tn = tally(No), tally(Nn)
    nwo = sum(1 for f in Fo.values() if f in ('duration_narrowed', 'chord_value_undecided'))
    nwn = sum(1 for f in Fn.values() if f in ('duration_narrowed', 'chord_value_undecided'))
    print('%-8s notes plain %d -> %d, blue %d -> %d | held back for value %d -> %d | red bars %s -> %s' % (n, to['plain'], tn['plain'], to['blue'], tn['blue'], nwo, nwn, Ro, Rn))
    moved = collections.Counter(); lst = []
    for g in sorted(set(Do) | set(Dn)):
        a, b = Do.get(g), Dn.get(g)
        if not a or not b: continue
        if (a['outcome'], json.dumps(a['value'], sort_keys=True, default=str)) == (b['outcome'], json.dumps(b['value'], sort_keys=True, default=str)): continue
        rule = 'rule2' if b['stem_from_join'] else ('rule1' if b['cannot_tell'] else 'follow-on')
        moved[rule] += 1
        lst.append((g, rule, a['outcome'], a['reason'], a['value'] and a['value'].get('beats'), [c.get('beats') for c in a['candidates']], '->', b['outcome'], b['reason'], b['value'] and b['value'].get('beats'),
                    'fate', Fo.get(g), '->', Fn.get(g), 'blue' if Nn.get(g, {}).get('blue') else ('plain' if g in Nn else '-')))
    print('   duration verdicts moved:', dict(moved), '| rule fired (ON, any outcome): rule1 %d, rule2 %d' % (
        sum(1 for d in Dn.values() if d['cannot_tell']), sum(1 for d in Dn.values() if d['stem_from_join'])))
    for r in lst: print('     ', *r)
    # every written-note change by place (glyph key): gained, lost, plain<->blue
    ch = []
    for g in sorted(set(No) | set(Nn)):
        a, b = No.get(g), Nn.get(g)
        sa = ('blue' if a['blue'] else 'plain') if a and not a['rest'] else ('rest' if a else '-')
        sb = ('blue' if b['blue'] else 'plain') if b and not b['rest'] else ('rest' if b else '-')
        if sa != sb or (a and b and a['n'] != b['n']): ch.append((g, sa, '->', sb, Fo.get(g), '->', Fn.get(g)))
    print('   written changes by place: %d' % len(ch))
    for r in ch: print('     ', *r)
