import xml.etree.ElementTree as ET, collections, json
R='/private/tmp/claude-501/s/856574397030/scratchpad/l2726/reads/'
NAMES="bra01 bra1314 bra1819 bra35 lit03 lit45 lit69".split()
W=('arc: tie or slur unread','arc: ends not joined','arc from unread note')
def parse(n):
    root=ET.parse(R+n+'.unset.musicxml').getroot(); out=[]
    names={s.get('id'):s.findtext('part-name') for s in root.iter('score-part')}
    for p in root.findall('part'):
        for m in p.findall('measure'):
            pend=[]; kids=list(m)
            for i,e in enumerate(kids):
                if e.tag=='direction':
                    for w in e.iter('words'):
                        if w.text in W: pend.append((w.text,w.get('color')))
                elif e.tag=='note' and pend:
                    chord=[e]; j=i+1
                    while j<len(kids) and kids[j].tag=='note' and kids[j].find('chord') is not None: chord.append(kids[j]); j+=1
                    marks=[]
                    for nt in chord:
                        for t in ('slur','tied'):
                            for s in nt.iter(t): marks.append((t,s.get('type'),s.get('color'),s.get('line-type'),s.get('id')))
                    for w,c in pend:
                        out.append(dict(read=n,part=names.get(p.get('id')),bar=m.get('number'),word=w,color=c,glyphs=[nt.get('rg') for nt in chord],marks=marks))
                    pend=[]
            for w,c in pend: out.append(dict(read=n,part=names.get(p.get('id')),bar=m.get('number'),word=w,color=c,glyphs=[],marks=[]))
    return out
