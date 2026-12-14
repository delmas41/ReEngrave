import json,re,csv,collections,sys
sys.path.insert(0,'.')
import truth as TR
W='/private/tmp/claude-501/s/939606582134/scratchpad/w/'
rows=list(csv.DictReader(open(sys.argv[1]),delimiter='\t'))
def load(path):
    return json.load(open(path))
LET={'C':0,'D':1,'E':2,'F':3,'G':4,'A':5,'B':6}
PART={'Flutes':'P1','Oboes':'P2','Clarinets':'P3','Bassoons':'P4','Horns':'P5','Trumpets':'P6','Timpani':'P7','Violin I':'P8','Violin II':'P9','Viola':'P10','Cello & Bass':'P11'}
def wparse(p):
    m=re.match(r'([A-G])(.*)$',p); r=m.group(2)
    if r.startswith('-'): return (m.group(1),int(r[2:]),-1)
    if len(r)==2: return (m.group(1),int(r[1]),int(r[0]))
    return (m.group(1),int(r),0)
def dia(l,o): return o*7+LET[l]
S=load(sys.argv[2]); page_filter=True
out=[]
for r in rows:
    page=int(r['page']); part=PART[r['instrument']]
    hs=[h for h in S['hosts'] if h['kind']=='note' and h['part']==part and h['measure']==r['bar'] and h['type'] in('half','whole') and h['pitch'] and h.get('page')==page]
    ons=sorted({h['onset'] for h in hs}, key=lambda s: eval(s) if re.match(r'^[\d/ .]+$',s) else 0)
    # take first onset (rank 0) -- truth77 rank: most bars have one chord
    sel=[h for h in hs if ons and h['onset']==ons[0]]
    wr=sorted({wparse(h['pitch']) for h in sel},key=lambda t:dia(t[0],t[1]))
    s=' '.join('%s%s%d'%(l,{-1:'b',0:'',1:'#'}.get(a,'?'),o) for l,o,a in wr) or 'nothing'
    out.append((r['page'],r['instrument'],r['bar'],r['printed'],r['written_off'],s,len(ons)))
for o in out: print('\t'.join(map(str,o)))
