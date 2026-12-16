"""2.557 step 0 (b): replay the far-head reader on every page of a slice, then the hole test; small summary."""
import json, sys, os, collections, io, contextlib
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/2557')
import reread as RR, holetest as H
plate, sl, pages, tag = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
S = '/private/tmp/claude-501/s/939606582134/scratchpad/2557'
out = '%s/%s_reread.json' % (S, tag)
if not os.path.exists(out):
    RR.main(plate, sl, pages, out)
d = json.load(open(out))
t = H.run_all(plate, d)
json.dump(t, open('%s/%s_hole.json' % (S, tag), 'w'), default=float)
c = collections.Counter((x['verdict'], (x.get('ev') or [('',)])[0][0] if x['verdict'] == 'moves' else '') for x in t.values())
far = sum(1 for r in d['heads'].values())
print(tag, 'far jobs', far, 'positions', sum(1 for r in d['heads'].values() if r['got'][0] == 'pos'), dict(d['stats']), dict(c))
