import re,sys,collections,json
import xml.etree.ElementTree as ET
d=sys.argv[1]
def notes(f):
    r=ET.parse(f).getroot(); out=[]
    for el in r.iter('note'):
        p=el.find('pitch'); out.append((el.get('rg'), p is not None and (p.findtext('step'),p.findtext('alter'),p.findtext('octave')), el.findtext('duration'), el.get('color')))
    return out
a=notes(d+'/off.traced.musicxml'); b=notes(d+'/on.traced.musicxml')
assert len(a)==len(b)
pv=sum(1 for x,y in zip(a,b) if x[:3]!=y[:3]); print('notes',len(a),'pitch/duration/glyph changes',pv)
c=collections.Counter(); L=[]
for x,y in zip(a,b):
    if x[3]!=y[3]: c[int(x[0].split('/')[1])]+=1; L.append(x[0])
print('blue added per page',dict(sorted(c.items())))
json.dump(L,open(d+'/added.json','w'))
