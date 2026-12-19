"""2.602 r2 A2/A3: every READ direction word on the sixteen-page sample (the gathered records of the sixteen-page sample), with whether the lexicon
admitted it under the other-language five-letter rule, and every READ word holding a lone `a` (a token `a` with no number, tempo, due,
piacere or poco joined to it). Read-only. Prints rows for a look on the raster."""
import json, pathlib, re, sys
from tools.omr.staged.judged import iter_array
B = '/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/sample-baselines/d1f8983df4747699c96fe071a9145d10796fa6ec/'
out = []
G = '/private/tmp/claude-501/s/939606582134/scratchpad/base-new/baseline-%s/work/%s.off.gathered.record.json'   # the sixteen-page sample, gathered
for plate in ('litolff', 'brahms'):
    for sub in ('',):
        rec = pathlib.Path(G % (plate, plate))
        for o in iter_array(rec, 'observations'):
            if o.get('quantity') != 'direction_word':
                continue
            d = o.get('detail') or {}
            out.append(dict(plate=plate, arm=sub or 'base', subject=o['subject'], text=o.get('value'), other=bool(d.get('other_language')),
                            library=d.get('library'), terms=d.get('terms'), box=d.get('bbox_page_px'), category=d.get('category')))
json.dump(out, open(sys.argv[1], 'w'), indent=0)
print(len(out))
