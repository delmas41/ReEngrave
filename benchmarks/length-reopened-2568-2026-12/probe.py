"""print verdicts/abstentions for glyph subjects from per-page slices. usage: probe.py SLICEDIR glyph/... [quantities,]"""
import json, sys
d, subs = sys.argv[1], sys.argv[2].split(',')
qs = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else None
for s in subs:
    p = s.split('/')[1]
    for kind in ('verdicts', 'abstentions'):
        for line in open('%s/p%s.%s.jsonl' % (d, p, kind)):
            if s not in line: continue
            o = json.loads(line)
            if o.get('subject') != s: continue
            if qs and o.get('quantity') not in qs: continue
            o.pop('missing', None); o.pop('excluded', None)
            print(kind[0], json.dumps(o, default=str)[:int(sys.argv[4]) if len(sys.argv) > 4 else 1500]); print()
