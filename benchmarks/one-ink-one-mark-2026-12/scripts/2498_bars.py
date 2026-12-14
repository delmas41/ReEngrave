import json,sys
import xml.etree.ElementTree as ET
from tools.omr.staged import bar_truth as bt
R='library/_shared-records/overnight-20261213-night/compare/rank/brahms.tag-all.musicxml'
xml=open(R).read(); w=bt.read_written(xml)
tr=json.load(open('data/hand-truth/bars/imslp317803/1.json'))['bars']
tm={(b['place']['system'],b['place']['staff'],b['place']['cell']):b for b in tr}
root=ET.fromstring(xml); parts={p.get('id'):p for p in root.iter('part')}
cells=[tuple(map(int,a.split(','))) for a in sys.argv[1:]]
for c in cells:
    k=(1,)+c
    b=w.bars[k]; t=tm[c]
    print('=====',c,t['place']['staff_name'],'bar',t['place']['bar'])
    print('TRUTH:',t['events'])
    print('MARKS:',t['marks'])
    print('RED  :',b['red_marks'])
    m=[m for m in parts[b['part']].iter('measure') if m.get('number')==str(b['number'])][0]
    for el in m:
        if el.tag=='note':
            p=el.find('pitch'); ps=(p.findtext('step')+(('#' if p.findtext('alter')=='1' else 'b' if p.findtext('alter')=='-1' else 'n' if p.findtext('alter')=='0' else ''))+p.findtext('octave')) if p is not None else 'rest'
            print('  W',('chord ' if el.find('chord') is not None else '      '),ps,el.findtext('type'),'dot'*len(el.findall('dot')),'v'+(el.findtext('voice') or '?'),el.get('rg'),el.get('color') or '', 'noprint' if el.get('print-object')=='no' else '', [n.get('type') for n in el.iter('tie')])
        elif el.tag in('forward','backup'): print('  ',el.tag,el.findtext('duration'))
        elif el.tag=='direction':
            ws=[x.text for x in el.iter('words')]
            if ws: print('  dir',ws)
