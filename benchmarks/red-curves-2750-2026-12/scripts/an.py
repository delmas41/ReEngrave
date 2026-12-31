import json,pickle,re,collections,sys
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ac99cefd5b497d722')
import xml.etree.ElementTree as ET
from tools.omr.staged import arc_seen_not_joined as AS
from acc import *
runs=pickle.load(open('runs.pkl','rb')); ink,gbox=pickle.load(open('ink.pkl','rb'))
T=load()
def why(x): return re.sub(r'glyph/[\d/]+','G',x['why'].split(';')[0].split(' | ')[0])
# written notes per read, and arcs
written={}
for n in NAMES:
    s=set()
    for nt in ET.parse(R+n+'.unset.musicxml').getroot().iter('note'):
        if nt.get('rg') and nt.find('pitch') is not None: s.add(nt.get('rg'))
    written[n]=s
notes_by_page={}
def notes(n,pub,pg):
    k=(n,pg)
    if k not in notes_by_page:
        ix=ink[(pub,pg)]; d={}
        for g in written[n]:
            st=AS.staff_of_glyph(g)
            if st and st[0]==pg:
                d[g]=dict(staff=st,boxes=AS.note_ink_boxes(ix,g))
        notes_by_page[k]=d
    return notes_by_page[k]
def bb(q):
    p=q.get('_pts') or []; xr=q.get('x_range')
    pts=[a for a in p if not xr or xr[0]-1<=a[0]<=xr[1]+1] or p
    return [min(a[0] for a in pts),min(a[1] for a in pts),max(a[0] for a in pts),max(a[1] for a in pts)] if pts else None
used=set()
def match(x):
    pub,pg=x['pub'],x['pl'][0]
    if (pub,pg) not in runs: return None
    w=sorted((x.get('arc') or {}).get('witnesses') or [])
    e=(x.get('arc') or {}).get('ends') or [None,None]
    bx=x['box']; cands=[]
    for r in runs[(pub,pg)]:
        if (pub,pg,r['row']) in used: continue
        b=bb(r)
        if not b: continue
        d=sum(abs(i-j) for i,j in zip(b,bx)) if bx else 0
        sw=sorted(r.get('witnesses') or [])==w
        if w and sw: cands.append((0,d,r['row'],r))
        elif not w and not sw==False and d<60: cands.append((1,d,r['row'],r))
        elif not w and bx and d<60: cands.append((1,d,r['row'],r))
    if not cands: return None
    c=min(cands,key=lambda c:c[:3]); used.add((pub,pg,c[2])); return c[3]
NEAR=2.0
rows=[]
for x in T:
    if not str(x.get('k','')).startswith('arc/'): continue
    rec=dict(read=x['read'],pub=x['pub'],page=x['pl'][0],k=x['k'],box=x['box'],end=x['end'],why=why(x),fullwhy=x['why'],kind=x['kind'],
             bind=x['s'][0].get('why'),bo=x['s'][0].get('o'),arc=x.get('arc'),word='its word is filed' in x['why'],seen=x.get('seen'))
    m=match(x); rec['run']=m
    if m:
        pub,pg=x['pub'],x['pl'][0]
        hm=m.get('home'); li=AS.line_ink(ink[(pub,pg)],m)
        if hm and li:
            q=hm.split('/'); home=(int(q[1]),int(q[2]),int(q[3]))
            nd=notes(x['read'],pub,pg)
            tips=[]
            for i in (0,1):
                c=AS._nearest(nd,home,li['tips'][i][0],li['tips'][i][1],li['sp'])
                tips.append(c[:2])
            rec['tips']=tips; rec['li']=li; rec['home']=home
    rows.append(rec)
nw=[r for r in rows if r['end'].startswith('not written')]
drawn=[r for r in rows if not r['end'].startswith('not written')]
for r in nw:
    if r.get('li'):
        near=[o for o in drawn if o.get('li') and o['pub']==r['pub'] and o['page']==r['page']]
        sh=[(AS.same_ink_share(r['li'],o['li']),o) for o in near if o['home']==r['home'] or abs(o['li']['pts'][:,1].mean()-r['li']['pts'][:,1].mean())<=6*r['li']['sp']]
        r['dup']=max((s for s,_ in sh),default=0)
pickle.dump(rows,open('rows.pkl','wb'))
if __name__=='__main__':
    print('arcs',len(rows),'notwritten',len(nw),'matched',sum(1 for r in nw if r['run']),'withtips',sum(1 for r in nw if 'tips' in r))
    print(collections.Counter((r['pub'],r['page'],bool(r['run'])) for r in nw))
