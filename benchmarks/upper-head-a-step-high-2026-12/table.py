import pickle,json,re,csv,sys,collections
by,vby,aby=pickle.load(open('idx.pkl','rb'))
S=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'off.symbols.json'))
rows=list(csv.DictReader(open('truth77.tsv'),delimiter='\t'))
night={ (r[0],r[1],r[2]):r[5] for r in (l.rstrip('\n').split('\t') for l in open('night77.txt'))}
LET={'C':0,'D':1,'E':2,'F':3,'G':4,'A':5,'B':6}
PART={'Flutes':'P1','Oboes':'P2','Clarinets':'P3','Bassoons':'P4','Horns':'P5','Trumpets':'P6','Timpani':'P7','Violin I':'P8','Violin II':'P9','Viola':'P10','Cello & Bass':'P11'}
TOP={'G':('F',5),'F':('A',3),'alto':('G',4)}
def dia(p):
    m=re.match(r'([A-G])[#bn\-]*?(-?\d+)$',p.replace('-1','').replace('n','')) if False else None
    m=re.match(r'([A-G])(.*?)(\d)$',p)
    return int(m.group(3))*7+LET[m.group(1)]
out=[]
for r in rows:
    page=int(r['page']); part=PART[r['instrument']]
    hs=[h for h in S['hosts'] if h['kind']=='note' and h['part']==part and h['measure']==r['bar'] and h['type'] in('half','whole') and h['pitch'] and h['page']==page]
    ons=sorted({h['onset'] for h in hs}, key=lambda s: eval(s) if re.match(r'^[\d/ .]+$',s) else 0)
    sel=[h for h in hs if ons and h['onset']==ons[0]]
    sel.sort(key=lambda h:-h['cy'])  # lower first
    tp=sorted(r['printed'].split(),key=dia)
    clef=r['clef_off']; t=TOP[clef]; topd=t[1]*7+LET[t[0]]
    truepos=[topd-dia(p) for p in tp]
    heads=[]
    for h in sel:
        po=[o for o in by.get(h['rg'],[]) if o['quantity']=='notehead_staff_position']
        po=po[-1] if po else None
        gb=[o for o in by.get(h['rg'],[]) if o['quantity']=='glyph_box'][-1]
        heads.append(dict(rg=h['rg'],pitch=h['pitch'],cy=h['cy'],box=h['box'],pos=po['value'] if po else None,det=(po['detail'] if po else {}),src=gb['reader'],gbd=gb['detail']))
    out.append(dict(r=r,truepos=truepos,heads=heads,night=night.get((r['page'],r['instrument'],r['bar']))))
pickle.dump(out,open('table.pkl','wb'))
for o in out:
    r=o['r']; hs=o['heads']
    s=f"p{r['page']} {r['instrument'][:5]:5} {r['bar']:>3} {r['printed']:9} off:{r['written_off']:11} night:{o['night']:11} true={o['truepos']} "
    for h in hs:
        d=h['det']; tag=[]
        if 'from_head_hole' in d: tag.append('HOLE')
        if 'from_head_ink' in d: tag.append('INK')
        if 'from_head_cut' in d: tag.append('CUT')
        if 'hole_refused' in d: tag.append('holeREF:%s:%s:%s'%(d['hole_refused'],d.get('hole_steps'),d.get('hole_ink_position')))
        s+=f"| {h['pos']:.2f} det={d.get('detector_position_float','')} {'/'.join(tag)} {h['src'][:6]} "
    print(s)
