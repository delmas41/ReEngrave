import json
W = 'out/lane-report/word-proof/work/'
for a in ('off','on'):
    s = json.load(open(W+'litolff.%s.symbols.json'%a))
    for d in s['loose']:
        if d.get('rg','').startswith('glyph/8/0/6/14/') : print(a,json.dumps(d))
    for h in s['hosts']:
        if h['rg'].startswith('glyph/8/0/6/14/') and h['measure'] in ('92','93','94'): print(a,h['rg'],h['kind'],h['measure'],h['type'],h['pitch'],h['blue'],h['sub'],h['box'])
