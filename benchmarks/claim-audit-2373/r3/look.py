"""2.373 r3: for each glyph key, the ON arm's notehead verdict (reason, used, detail) and the claim rows it used (read-only)."""
import json
import sys

W = '/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1201/out-2.373/work/'
rec = json.load(open(W + sys.argv[1]))
rec = rec.get('record', rec)
keys = set(sys.argv[2:])
byid = {}
for sec in ('observations', 'verdicts', 'abstentions'):
    for r in rec.get(sec) or ():
        byid[r['id']] = r
for r in rec['verdicts']:
    if r.get('subject') in keys and r.get('quantity') == 'notehead_is_not_a_notehead':
        print('==', r['subject'], r['reason'], json.dumps(r.get('detail'))[:600])
        for u in r.get('used') or ():
            x = byid.get(u)
            if x is None:
                print('   used', u, 'MISSING')
                continue
            d = dict(x.get('detail') or {})
            print('   used', u, x.get('quantity'), x.get('subject'), x.get('reader') or x.get('decider'), json.dumps(x.get('value'))[:200], json.dumps(d)[:900])
