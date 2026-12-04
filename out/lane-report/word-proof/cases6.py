import json
W = 'out/lane-report/word-proof/work/'
for a in ('off','on'):
    s = json.load(open(W+'litolff.%s.symbols.json'%a))
    ms=sorted(set(int(h['measure']) for h in s['hosts'] if h['page']==8 and h['measure'].isdigit()))
    print(a,'p8 measures',ms[0],ms[-1])
    for h in s['hosts']:
        if h['page']==8 and h['kind']=='note' and (h['sub'].get('accidental')) and h['type']=='half': print(a,h['measure'],h['rg'],h['pitch'],h['blue'],h['sub'].get('accidental'),h['box'])
