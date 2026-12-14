import json, sys, collections, pickle
def far(path, out):
    r = json.load(open(path))['record']
    obs = {o['subject']: o['value'] for o in r['observations'] if o['quantity'] == 'far_head_ledger_position'}
    ab = {a['subject']: a['reason'] for a in r['abstentions'] if a['quantity'] == 'far_head_ledger_position'}
    shp = collections.Counter((o['subject'].split('/')[1], (o['detail'] or {}).get('shape_source')) for o in r['observations'] if o['quantity'] == 'far_head_ledger_position')
    pickle.dump(dict(obs=obs, ab=ab, shp=dict(shp)), open(out, 'wb'))
    per = collections.Counter(s.split('/')[1] for s in obs)
    perab = collections.Counter((s.split('/')[1], v) for s, v in ab.items())
    print(path.split('/')[-1], 'observed per page', dict(per), 'abstained', dict(perab))
far(sys.argv[1], sys.argv[2])
