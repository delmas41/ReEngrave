"""2.373 r3: for each judged glyph, the page head claims naming it as a member (its own head reading), and how much of the box's own ink they hold
(read-only).  own_head_claim.py PLATE ARM"""
import json
import sys

W = '/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1201/out-2.373/work/'
plate, arm = sys.argv[1], sys.argv[2]
man = json.load(open('out/print/claimed-ink/gate_removes_24.manifest.json'))['tiles']
ans = json.load(open('out/print/claimed-ink/answers_gate_removes.json'))['answers']
key2 = json.load(open('out/print/claimed-ink/gate_removes_r2_9_key.json'))
ans2 = json.load(open('out/print/claimed-ink/answers_gate_removes_r2_9.json'))
ans2 = ans2.get('answers', ans2)
want = {}
for t in man:
    if t['plate'] == plate:
        want[t['glyph']] = 'r1 t%s: %s' % (t['tile'], ans.get(str(t['tile'])))
for t in key2:
    if t['plate'] == plate:
        want[t['glyph']] = 'r2 t%s: %s' % (t['tile'], ans2.get(str(t['tile'])))
rec = json.load(open(W + '%s.%s.gathered.record.json' % (plate, arm)))
rec = rec.get('record', rec)
pink, heads, others = {}, {}, {}
for r in rec['observations']:
    d = r.get('detail') or {}
    if r.get('subject') in want and r.get('quantity') == 'glyph_strokes' and d.get('page_ink') is not None:
        pink[r['subject']] = d['page_ink']
    if r.get('quantity') == 'claimed_area' and d.get('page_strokes'):
        ps = [int(x[0] if isinstance(x, list) else x) for x in d['page_strokes']]
        if d.get('owner') == 'head':
            for m in d.get('members') or ():
                if m in want:
                    heads.setdefault(m, []).append((r['id'], d.get('how'), ps))
        others.setdefault(str(r['subject']).split('/')[1], []).append((d.get('owner'), set(ps)))
for k in sorted(want):
    pi = pink.get(k)
    if pi is None:
        print(k, '|', want[k], '| no page_ink here')
        continue
    own = {int(e[0]): int(e[1]) for e in pi if not (len(e) > 2 and e[2])}
    n = sum(own.values()) or 1
    hs = heads.get(k, [])
    hheld = set().union(*[set(h[2]) for h in hs]) if hs else set()
    page = k.split('/')[1]
    by = {}
    for o, ps in others.get(page, []):
        if o in ('head', 'arc', 'hairpin', 'arc_trace', 'hairpin_trace'):
            continue
        for s in own:
            if s in ps:
                by[o] = by.get(o, set()) | {s}
    print(k, '|', want[k], '| own px', n, '| own head claim', [(h[1], h[2]) for h in hs], 'holds %.2f' % (sum(v for s, v in own.items() if s in hheld) / n),
          '| others', {o: round(sum(own[s] for s in ss) / n, 2) for o, ss in by.items()})
