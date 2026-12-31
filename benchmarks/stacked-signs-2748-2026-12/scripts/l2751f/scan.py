import sys, xml.etree.ElementTree as ET
def scan(path, verbose=True):
    root = ET.parse(path).getroot(); out = []
    for part in root.findall('part'):
        open_ = {}
        for m in part.findall('measure'):
            for n in m.findall('note'):
                p = n.find('pitch')
                if p is None: continue
                key = (p.findtext('step'), p.findtext('octave'))
                blue = '#1F6FEB' in ET.tostring(n, encoding='unicode')
                types = [t.get('type') for t in n.findall('tie')]
                if 'stop' in types and key in open_:
                    s = open_.pop(key)
                    if s[0] and not blue:
                        out.append((part.get('id'), s[1], m.get('number'), key, p.findtext('alter'), s[2][:200]))
                if 'start' in types:
                    words = ' '.join((e.text or '') for e in n.iter() if e.tag in ('footnote', 'other-notation', 'words'))
                    open_[key] = (blue, m.get('number'), words or ET.tostring(n, encoding='unicode'))
    return out
for f in sys.argv[1:]:
    r = scan(f); print(f.split('arm/')[-1], len(r))
    for x in r: print('    ', x[:5])
