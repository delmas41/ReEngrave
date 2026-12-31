import sys,json,glob,collections,pickle
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ac99cefd5b497d722')
import xml.etree.ElementTree as ET
from tools.omr.staged import bar_truth as BT
BT.EDITION_OF['litolff-fullsize']='imslp575951'; BT.PLATE_OF_EDITION['imslp575951']='litolff-fullsize'
from cz import *
from acc import NAMES,R
ink,gbox=pickle.load(open('ink.pkl','rb'))
# written notes: onset, pitch, colour, per read
N={}
for n in NAMES:
    root=ET.parse(R+n+'.unset.musicxml').getroot()
    for p in root.findall('part'):
        div=None
        for m in p.findall('measure'):
            d=m.findtext('attributes/divisions'); div=float(d) if d else div
            t=0.0; last=0.0
            for el in m:
                if el.tag=='backup': t-=float(el.findtext('duration'))/div
                elif el.tag=='forward': t+=float(el.findtext('duration'))/div
                elif el.tag=='note':
                    ch=el.find('chord') is not None
                    dur=float(el.findtext('duration') or 0)/div
                    on=last if ch else t
                    pt=el.find('pitch')
                    if pt is not None and el.get('rg'):
                        N[(n,el.get('rg'))]=dict(on=round(on,3),pitch=BT.pname(pt.findtext('step'),int(pt.findtext('octave')),int(float(pt.findtext('alter') or 0))),blue=(el.get('color') or '').upper()=='#1F6FEB',part=p.get('id'),m=int(m.get('number')),voice=el.findtext('voice'))
                    if not ch: last=t; t+=dur
TR=BT.load_truth()
def truthbar(read,pub,g):
    pg=int(g.split('/')[1]); b=gbox.get((pub,g))
    plate='litolff-fullsize' if pub=='litolff' else 'brahms'
    bars=TR.get((plate,pg))
    if not bars or not b: return None
    cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
    st=int(g.split('/')[3]); sy=int(g.split('/')[2])
    hit=[x for x in bars if x['place']['system']==sy and x['place']['staff']==st and x['place'].get('cell_box_page_px') and x['place']['cell_box_page_px'][0]<=cx<=x['place']['cell_box_page_px'][2]]
    return hit[0] if hit else None
def keyn(x):
    p=x['place']; return (p['system'],p['staff'],p['cell'])
def notes_of(bar):
    out=[]
    for v in BT.parse_bar(bar['events']) if isinstance(bar['events'],str) else bar['events']:
        for t,e in zip(BT.onsets(v),v):
            if not e['rest']:
                for p in e['pitches']:
                    out.append((round(t,3),BT.pname(p['step'],p['octave'],p['alter']),BT.ptied(p,e)))
    return out
def marks(bar):
    return [(k,t) for k,t in BT.parse_marks(bar.get('marks') or '')]
def settle(bar,nt):
    ns=notes_of(bar)
    same=[x for x in ns if x[1]==nt['pitch']]
    if same: return min(same,key=lambda x:abs(x[0]-nt['on']))[0], True
    return nt['on'], False
def has(bar,kinds,t):
    return any(k in kinds and (tt is None or abs(tt-t)<0.02) for k,tt in marks(bar))
def judge(read,pub,a,b):
    A=truthbar(read,pub,a); B=truthbar(read,pub,b)
    if not A or not B: return 'not on his bars'
    na,nb=N[(read,a)],N[(read,b)]
    ta,_=settle(A,na); tb,_=settle(B,nb)
    s=has(A,('slur-start','slur2-start'),ta); e=has(B,('slur-stop','slur2-stop'),tb)
    tie=any(t==ta and p==na['pitch'] and td for t,p,td in notes_of(A)) and na['pitch']==nb['pitch']
    if tie: return 'his tie, these two notes'
    if s and e: return 'his slur, these two notes (beats)'
    if s or e: return 'a slur of his at one end only'
    tiehalf=any(t==ta and p==na['pitch'] and td for t,p,td in notes_of(A)) or any(t==tb and p==nb['pitch'] and td for t,p,td in notes_of(B))
    if tiehalf: return 'a tie of his at one end only'
    # any curve of his in the bars spanned
    bars=TR[('litolff-fullsize' if pub=='litolff' else 'brahms',int(a.split('/')[1]))]
    ka,kb=keyn(A),keyn(B)
    span=[x for x in bars if x['place']['system']==ka[0] and x['place']['staff']==ka[1] and min(ka[2],kb[2])<=x['place']['cell']<=max(ka[2],kb[2])]
    if any(k.startswith('slur') for x in span for k,_ in marks(x)) or any(td for x in span for _,_,td in notes_of(x)):
        return 'he has a curve in these bars, not at these notes'
    return 'he has no curve in these bars'
def candidate(r,near=NEAR):
    ends=(r.get('arc') or {}).get('ends') or [None,None]
    out=[]; how=[]
    for i in (0,1):
        h=ends[i]
        if h and (r['read'],h) in N: out.append(h); how.append('binder'); continue
        t=r.get('tips')
        if t and t[i] and t[i][0][0]<=near and (r['read'],t[i][0][1]) in N: out.append(t[i][0][1]); how.append('tip')
        else: out.append(None); how.append(None)
    return out,how
def order(r,g):
    nt=N[(r['read'],g)]; b=gbox.get((r['pub'],g),[0,0,0,0]); 
    return (int(g.split('/')[2]),b[0])
