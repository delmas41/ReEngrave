"""duplicate slur spans (same start head, same stop head) in a MusicXML: dups.py XML..."""
import sys, collections
import xml.etree.ElementTree as ET

for path in sys.argv[1:]:
    root = ET.parse(path).getroot()
    spans = collections.Counter()
    for part in root.iter('part'):
        open_ = {}
        for n in part.iter('note'):
            rg = n.get('rg') or '?'
            nt = n.find('notations')
            for s in ([] if nt is None else nt.findall('slur')):
                num = s.get('number') or '1'
                if s.get('type') == 'start':
                    open_[num] = rg
                elif s.get('type') == 'stop' and num in open_:
                    spans[(open_.pop(num), rg)] += 1
    d = {k: v for k, v in spans.items() if v > 1}
    print(path.split('/')[-3] + '/' + path.split('/')[-1], 'slurs', sum(spans.values()), 'duplicate spans', len(d), list(d)[:3])
