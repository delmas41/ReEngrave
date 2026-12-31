from read4 import *
from sheet import *
M0=pickle.load(open(S+'mod.pkl','rb')); M={('bra',25):None}
# shapes: the median of the five tuned Brahms pages' (each itself learned on the other pages): never page 25
import copy
q=copy.deepcopy(M0[('bra',14)]); M={('bra',25):q}
for ac,mg in((6,2),(7,2)):
    ans,dbg=read_all(M,ac,mg,cand); Q=report(ans,title=f'HELD OUT p25 accept {ac} margin {mg}')
for i,n in enumerate(C):
    if n['status']=='lost': print(n['ins'],n['bar'],n['t'],n['his']['pitch'],'wrote',n['written'],'printed',n['printed'],'read',ans[i],'mates',[(m['his']['pitch'],m['printed']) for m in n['mates'] if m is not n])
if Q: sheet([b[3] for b in Q],'badh.png',lambda i,n:'%s %s %s %s>%s'%(Q[i][0][:3],n['ins'][:8],n['bar'],n['his']['pitch'],Q[i][4]),cols=6,W=250,H=330)
sil=[n for i,n in enumerate(C) if n['printed'] and not ans[i]]
if sil: sheet(sil[:24],'silh.png',lambda i,n:'%s %s %s %s'%(n['ins'][:8],n['bar'],n['his']['pitch'],n['printed']),cols=8,W=220,H=300)
