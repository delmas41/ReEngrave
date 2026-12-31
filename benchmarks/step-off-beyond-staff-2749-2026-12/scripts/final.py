import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
from r5 import *
L,HD=pickle.load(open(S+'probeEI/r4.pkl','rb')); W=whole(L,HD)
for i,H in HD.items():
    if len(C[i]['his'])==len(H):
        for h,m in zip(C[i]['his'],H): m['his']=h
for T in (.91,.92,.93,.94,.95):
    now={(a,i):(None if m['refused'] else m['pos']) for a,H in HD.items() for i,m in enumerate(H)}; setto={}
    nb=collections.defaultdict(list)
    for a,b,i,n in W:
        if n>=T: nb[(a,i)].append((b,i)); nb[(b,i)].append((a,i))
    for rnd in(1,2,3):
        new={}
        for x in now:
            v=collections.Counter(now[y] for y in nb[x] if now[y] is not None)
            if len(v)==1:
                p,n=v.most_common(1)[0]
                if p!=now[x] and n>=(1 if now[x] is None else 2): new[x]=p
        if not new: break
        now.update(new); setto.update(new)
    c=collections.Counter(); 
    for (a,i),p in setto.items():
        m=HD[a][i]
        if p==m['pos']: c['refused, box place agreed']+=1; continue
        k=C[a]['pl'][:3]+(' RIGHT->' if m['his']==m['pos'] else ' lost->')+('right' if p==m['his'] else 'WRONG'); c[k]+=1
        if T==.93: print('  ',k,C[a]['where'],C[a]['t'],m['pos'],'->',p,'blue' if m['blue'] else 'PLAIN')
    for x in now:   # one against one: both counted, disagree
        a,i=x; m=HD[a][i]
        if x in setto or now[x] is None: continue
        v=collections.Counter(now[y] for y in nb[x] if now[y] is not None)
        if v and set(v)!={now[x]}:
            c['disagree, left: '+('right' if m['his']==m['pos'] else 'LOST')+(' plain' if not m['blue'] else ' blue')]+=1
            if T==.93: print('     disagree',C[a]['where'],C[a]['t'],'ours',m['pos'],'his',m['his'],dict(v),'blue' if m['blue'] else 'PLAIN')
    print(T,dict(c))
lost=[(C[a]['where'],m['pos'],m['his'],'n twins %d'%len(nb[(a,i)])) for a,H in HD.items() for i,m in enumerate(H) if m['pos']!=m['his']]; print(lost)
