import sys,os; sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/l2720'); sys.path.insert(0,os.getcwd())
import geo,files,pickle,re,collections
import xml.etree.ElementTree as ET
from tools.omr.staged import bar_truth as B
ST=pickle.load(open(geo.L+'status.pkl','rb')); FL='FCGDAEB'; out=[]
for x in geo.X:
    key={}; pg=int(x.split('.p')[1])
    for part in ET.parse(files.F[x]).getroot().findall('part'):
        f=0
        for m in part.findall('measure'):
            k=m.find('attributes/key/fifths'); f=int(k.text) if k is not None else f
            for e in m.iter('note'):
                c=B.cell_of_rg(e.get('rg')) or B.cell_of_cell_rg(e.get('rg'))
                if c and c[0]==pg: key[c[1:]]=f
    IT={(i['system'],i['staff'],i['cell'],i['sub']):i for i in ST[x]['items'] if i['kind']=='pitch'}
    pend={}
    for b in sorted(ST[x]['bars'],key=lambda b:(b['place']['system'],b['place']['staff'],b['place']['cell'])):
        p=b['place']; c=(p['system'],p['staff'],p['cell']); f=key.get(c) 
        if f is None: f=next((v for k,v in key.items() if k[:2]==c[:2]),None)
        if f is None: continue
        ks={s:(1 if FL.index(s)<f else 0) if f>=0 else (-1 if FL[::-1].index(s)<-f else 0) for s in FL}
        notes,_=B._items_of(B.parse_bar(b['events'])); st={}; carried=pend.get(c[:2]+(c[2]-1,),set()); nxt=set()
        for t,nm,q,tied,*_ in sorted(notes):
            m=re.fullmatch(r'([A-G])(bb|b|#|x)?(-?\d+)',nm); al={'':0,'b':-1,'bb':-2,'#':1,'x':2}[m[2] or '']; so=(m[1],m[3])
            if tied: nxt.add(nm)
            if nm in carried and t==0: continue
            if al!=st.get(so,ks[m[1]]):
                it=IT.get(c+(f"beat {t:g} {nm}",)); out.append((x,c,t,nm,it)); st[so]=al
        pend[c]=nxt
pickle.dump(out,open(geo.L+'signnotes.pkl','wb'))
for pl in('lit','bra'):
    o=[r for r in out if r[0].startswith(pl)]; C=collections.Counter('?' if r[4] is None else r[4]['verdict'] for r in o); print(pl,len(o),C)
    for r in o:
        if r[4] and r[4]['verdict']!='right': print('  ',r[0],r[4]['where'],r[2],r[3],'->',r[4]['got'],r[4]['flag'])
    allp=[i for x in ST if x.startswith(pl) for i in ST[x]['items'] if i['kind']=='pitch']; print(pl,'all notes',len(allp),'not right',sum(i['verdict']!='right' for i in allp))
