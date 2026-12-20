"""2.602 r2: staves per (page, system) in the gathered sample records, from the cell_box rows. Read-only. argv[1] = out json."""
import sys, json, pathlib, collections
from tools.omr.staged.judged import iter_array
G = '/private/tmp/claude-501/s/939606582134/scratchpad/base-new/baseline-%s/work/%s.off.gathered.record.json'
out = {}
for plate in ('litolff', 'brahms'):
    n = collections.defaultdict(set)
    for o in iter_array(pathlib.Path(G % (plate, plate)), 'observations'):
        if o.get('quantity') == 'cell_box':
            _, p, s, st, c = o['subject'].split('/')[:5]
            n['%s/%s' % (p, s)].add(int(st))
    out[plate] = {k: max(v) + 1 for k, v in n.items()}
json.dump(out, open(sys.argv[1], 'w'))
print(out)
