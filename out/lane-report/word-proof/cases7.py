import json
W = 'out/lane-report/word-proof/work/'
for a in ('off','on'):
    s = json.load(open(W+'litolff.%s.symbols.json'%a))
    for h in s['hosts']:
        if h['rg'].startswith('glyph/8/0/5/14/'): print(a,h['rg'],h['kind'],h['measure'],h['part'],h['type'],h['pitch'],h['blue'],h['sub'],h['box'])
    print(a,'measure119',[(h['rg'],h['kind'],h['part']) for h in s['hosts'] if h['measure']=='119'][:12])
