import xml.etree.ElementTree as ET
from acc import NAMES,R
def marks():
    M={}
    for n in NAMES:
        for nt in ET.parse(R+n+'.unset.musicxml').getroot().iter('note'):
            g=nt.get('rg')
            if not g: continue
            for t in ('slur','tied'):
                for s in nt.iter(t):
                    M.setdefault((n,g),[]).append((t,s.get('type'),s.get('color'),s.get('line-type'),s.get('id') or ''))
    return M
