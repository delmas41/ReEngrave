"""2.373 r3: for Sean's judged gate tiles present in a measure record, the head verdict reason, the gate's owner, and the head's interior white
(read-only).  judged_rows.py PLATE ARM"""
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
        want[t['glyph']] = 'r1 tile %s: %s' % (t['tile'], ans.get(str(t['tile'])))
for t in key2:
    if t['plate'] == plate:
        want[t['glyph']] = 'r2 tile %s: %s' % (t['tile'], ans2.get(str(t['tile'])) if isinstance(ans2, dict) else '')
rec = json.load(open(W + '%s.%s.gathered.record.json' % (plate, arm)))
rec = rec.get('record', rec)
ink = {}
for r in rec['observations']:
    if r.get('subject') in want and r.get('quantity') == 'notehead_ink':
        ink[r['subject']] = (r.get('detail') or {}).get('interior_white')
mini = json.load(open(W + '%s.%s.mini-record.json' % (plate, arm)))
mini = mini.get('record', mini)
seen = set()
for r in mini['verdicts']:
    if r.get('subject') in want and r.get('quantity') in ('notehead_is_not_a_notehead', 'rest_is_not_a_rest'):
        d = r.get('detail') or {}
        io = d.get('ink_owner') or d.get('claim_final') or d.get('claimed_by') or {}
        print(r['subject'], '|', want[r['subject']], '|', r['quantity'][:8], r.get('value'), r.get('reason'), '|',
              {k: io.get(k) for k in ('owner', 'by', 'share', 'why')}, '| white', ink.get(r['subject']))
        seen.add(r['subject'])
for k in sorted(set(want) - seen):
    print(k, '|', want[k], '| NOT IN THIS RECORD')
