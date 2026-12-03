import json
W = 'out/lane-report/word-proof/work/'
for a in ('off','on'):
    s = json.load(open(W+'brahms.%s.symbols.json'%a))
    for h in s['hosts']:
        if h['rg'].startswith(('glyph/5/0/3/7','glyph/5/1/3/0')): print(a,h['rg'],h['kind'],h['measure'],h['sub'].get('slur'))
    n=[ (h['rg'],h['sub']['slur']) for h in s['hosts'] if h['page']==5 and h['sub'].get('slur')]
    print(a,'page5 slur hosts',len(n))
