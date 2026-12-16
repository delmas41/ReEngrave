import json, sys
from crops import *
plate = sys.argv[1]; out = sys.argv[2]; keys = sys.argv[3:]
d = json.load(open(SC / 'l2583' / ('cells_%s.json' % plate)))
tiles = []
for k in keys:
    c = d[k]; pg = c['cell'][0]; cb = c['cell_box']
    tiles.append(labelled(crop(plate, pg, cb), '%s %s | %s' % (k, c['items'][0]['where'], '; '.join('%s %s %s t%s g%s' % (i['kind'][0], i['sub'][:14], i['verdict'][:3], i['truth'], i['got']) for i in c['items'])[:140])))
stack(tiles).save(out)
