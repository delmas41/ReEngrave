import re, json, sys
O = sys.argv[1]
man = json.load(open(sys.argv[2]))
tiles = {t['glyph']: t['tile'] for t in man['tiles']}
ans = json.load(open(sys.argv[3]))['answers']


def notes(p):
    x = open(p).read()
    out = {}
    for m in re.finditer(r'<note rg="([^"]+)">(.*?)</note>', x, re.S):
        b = m.group(2)
        kind = 'rest' if '<rest' in b else 'note'
        pm = re.search(r'<step>(\w)</step>(?:\s*<alter>(-?\d)</alter>)?\s*<octave>(\d)', b)
        tp = re.search(r'<type>(\w+)</type>', b)
        out[m.group(1)] = (kind, (pm.group(1) + (pm.group(2) or '') + pm.group(3)) if pm else '-', tp.group(1) if tp else '-')
    return out


for pl in ('litolff', 'brahms'):
    a = notes('%s/work/%s.off.musicxml' % (O, pl))
    b = notes('%s/work/%s.on.musicxml' % (O, pl))
    for k in sorted(set(a) - set(b)):
        t = tiles.get(k)
        print(pl, k, a[k], 'REMOVED', ('SEAN TILE %d: %s' % (t, ans[str(t)])) if t else 'not a judged tile')
    for k in sorted(set(b) - set(a)):
        print(pl, k, b[k], 'GAINED')
