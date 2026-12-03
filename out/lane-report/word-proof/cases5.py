import json
W = 'out/lane-report/word-proof/work/'
for a in ('off','on'):
    s = json.load(open(W+'litolff.%s.symbols.json'%a))
    for h in s['hosts']:
        if h['page']==8 and h['measure']=='119' and h['kind']=='note' and 'sharp' in (h['sub'].get('accidental') or []): print(a,'bar119',h['rg'],h['type'],h['pitch'],h['blue'],h['sub'],h['box'])
        if h['page']==4 and h['measure']=='49' and h['rg'].startswith('glyph/4/0/3/0/'): print(a,'bar49',h['rg'],h['kind'],h['type'],h['pitch'],h['blue'],h['chord'],h['box'])
