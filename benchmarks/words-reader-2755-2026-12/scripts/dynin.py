"""Rules B and C: which dynamics the page reader read stand inside a word the page would now know (earlier pages; a 2). Each would stop being a dynamic."""
import re,ast,pickle
from tools.omr.staged import page_words as PW
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
N={}
for n,pp in {'bra01':[0,1],'bra35':[3,4,5],'bra78':[7,8],'bra1314':[13,14],'bra1819':[18,19],'bra2425':[24,25],'lit03':[1,2,3],'lit45':[4,5],'lit69':[6,7,8,9]}.items():
    for p in pp: N[(n[:3],p)]=n
tiles=[]
for l in open(P+'prefix.txt'):
    m=re.match(r'(bra|lit) p (\d+) known.*earlier pages (\[.*?\]) \| a 2 known \d+ (\[.*?\]) \| unsaid',l)
    if not m: continue
    w=ast.literal_eval(m[3])+ast.literal_eval(m[4]); n=N[(m[1],int(m[2]))]
    if not w: continue
    k=pickle.load(open(P+n+'.slim.pkl','rb'))
    for q in ast.literal_eval(m[4]): tiles.append((n,int(m[2]),q[1]))
    for r in k['observations']:
        if r['quantity']!='dynamic_page_read' or r['subject'].split('/')[1]!=m[2]: continue
        b=r['detail'].get('bbox_page_px'); cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
        for t,x,f in w:
            if x[0]<=cx<=x[2] and x[1]<=cy<=x[3]: print(n,m[2],'dynamic',r['value'],r['detail'].get('kind'),r['detail'].get('owner'),[round(v) for v in b],'inside',t,x)
pickle.dump(tiles,open(P+'a2.tiles.pkl','wb'))
print('--- detector letter boxes that would become the word\'s (INSIDE_A_WORD)')
import json
S='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1230/score/'
for l in open(P+'prefix.txt'):
    m=re.match(r'(bra|lit) p (\d+) known.*earlier pages (\[.*?\]) \| a 2 known \d+ (\[.*?\]) \| unsaid',l)
    if not m: continue
    w=[(a,'earlier') for a in ast.literal_eval(m[3])]+[(a,'a2') for a in ast.literal_eval(m[4])]; n=N[(m[1],int(m[2]))]
    if not w: continue
    k=pickle.load(open(P+n+'.slim.pkl','rb')); say={}
    for r in k['verdicts']:
        if r['quantity']=='dynamic': say[r['subject']]=r.get('value')
    for r in k['observations']:
        if r['quantity']!='dynamic_letter' or r['subject'].split('/')[1]!=m[2]: continue
        b=r['detail'].get('bbox_page_px'); 
        if not b: continue
        for (t,x,f),why in w:
            if max(0,min(b[2],x[2])-max(b[0],x[0]))*max(0,min(b[3],x[3])-max(b[1],x[1]))>=PW.INSIDE_A_WORD*(b[2]-b[0])*(b[3]-b[1]):
                c='cell/'+'/'.join(r['subject'].split('/')[1:5]); print(n,m[2],why,t,'letter',r['value'],r['subject'],'bar written now as',say.get(c))
