import xml.etree.ElementTree as ET
from acc import NAMES,R
def pairs():
    P={}
    for n in NAMES:
        root=ET.parse(R+n+'.unset.musicxml').getroot()
        for p in root.findall('part'):
            op={}
            for nt in p.iter('note'):
                g=nt.get('rg')
                for t in ('slur','tied'):
                    for s in nt.iter(t):
                        num=(t,s.get('number') or '1') if t=='slur' else (t,nt.findtext('pitch/step'),nt.findtext('pitch/octave'))
                        if s.get('type')=='start': op[num]=g
                        elif s.get('type')=='stop' and num in op: P.setdefault((n,op.pop(num)),[]).append(((n,g),t,True))
        for (n2,a),v in list(P.items()):
            pass
    R2={}
    for (n,a),v in P.items():
        for (nb,b),t,_ in v:
            R2.setdefault((n,a),[]).append(('start',b,t)); R2.setdefault((nb,b),[]).append(('stop',a,t))
    return R2
