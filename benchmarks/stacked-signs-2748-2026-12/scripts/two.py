from own6 import *; from sheet import *
pp,ans,dbg=pickle.load(open(S+'own6A.pkl','rb')); L=[]
for i,n in enumerate(pp):
    t=truth.get((n['pub'],n['mark']))
    if t and ans[i] and ((t['printed'] and ans[i]!=t['printed']) or (not t['printed'] and ans[i]!=t['spell'])):
        L.append((n,t,ans[i])); print(n['pub'],n['page'],t['ins'],t['bar'],t['t'],t['his']['pitch'],'truth place',t['place'],'ours',n['place'],'our pitch',n['pitch'],n['mark'],'read',ans[i],'n',n['n'],[(m['mark'],m['place'],(truth.get((m['pub'],m['mark'])) or {'his':{'pitch':None}})['his']['pitch']) for m in n['mates']],t['status'])
sheet([l[0] for l in L],'two.png',lambda i,n:'%s %s %s ours pl%d>%s'%(L[i][1]['ins'],L[i][1]['bar'],L[i][1]['his']['pitch'],n['place'],L[i][2]),cols=4,W=400,H=480)
