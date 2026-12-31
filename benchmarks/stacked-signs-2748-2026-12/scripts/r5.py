from read4 import *
import sys
OPT['rim']=True
M=pickle.load(open(S+'mod.pkl','rb')) if not HELD else {('bra',25):pickle.load(open(S+'mod.pkl','rb'))[('bra',14)]}
def scope(bad): return collections.Counter((r,'chord' if n['n']>1 else 'single',n['status']) for r,s,i,n,g in bad)
if __name__=='__main__':
  for ac,mg in((5,2),(6,2),(6,1),(7,2),(7,1),(8,2)):
    ans,dbg=read_all(M,ac,mg,cand); bad=report(ans,title=f'R5 {ac}/{mg}'); print('    ',dict(scope(bad)))
    if (ac,mg)==(6,2): pickle.dump((ans,dbg),open(S+'r5%s.pkl'%HELD,'wb')); show(ans,dbg)
