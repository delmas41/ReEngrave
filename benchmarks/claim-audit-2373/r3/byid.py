"""2.373 r3: print rows by id, or by subject+quantity, from a saved record (read-only).  byid.py FILE id... | byid.py FILE --subj SUBJ [QTY]"""
import json
import sys

W = '/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1201/out-2.373/work/'
rec = json.load(open(W + sys.argv[1]))
rec = rec.get('record', rec)
args = sys.argv[2:]
rows = [r for sec in ('observations', 'verdicts', 'abstentions') for r in rec.get(sec) or ()]
if args and args[0] == '--subj':
    subj = args[1]
    q = args[2] if len(args) > 2 else None
    for r in rows:
        if r.get('subject') == subj and (q is None or r.get('quantity') == q):
            print(json.dumps(r)[:3000])
else:
    want = set(args)
    for r in rows:
        if r['id'] in want:
            print(json.dumps(r)[:3000])
