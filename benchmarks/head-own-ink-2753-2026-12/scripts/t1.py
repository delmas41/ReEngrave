"""EK: the lost and right far heads by where the reader took the head from (its ink, or the box because 'the ink is not one head')"""
import pickle,glob,collections,sys; S='/private/tmp/claude-501/s/856574397030/scratchpad/'
cols,_,_=pickle.load(open(S+'probeEK/cols.pkl','rb')); T={}
for x in cols:
    if x['h'] and x['h']['pos'] is not None: T.setdefault(x['h']['rg'] if x['pl']=='brahms' else 'L'+x['h']['rg'],x)
B={}
for f in glob.glob(S+'probeEK/base.*.pkl'):
    for r in pickle.load(open(f,'rb')): B[('L' if r['pub']=='Litolff' else '')+r['s']]=r
c=collections.Counter(); L=[]
for g,x in T.items():
    r=B.get(g)
    if not r: continue
    k=r['cap']; ink=(k or {}).get('ink') or {}
    src='ink' if ink.get('ok') else 'box: '+str(ink.get('why')).split(':')[0] if k else 'none'
    ok='right' if x['his']==x['h']['pos'] else 'lost'
    v=r['ver'] or ('-',None,'no verdict'); c[r['pub'],src,'count' if r['pos'] is not None else 'refused',ok]+=1
    if ok=='lost': L.append((r['pub'],x['where'],x['t'],x['truth'],'his',x['his'],'ours',x['h']['pos'],'count',r['pos'],'boxmid',round(x['h']['boxpos'],2),src,v[2],x['flag'],r['cls'],r['bs'],str(r['reason'])[:70],g))
if __name__=='__main__':
    for k,v in sorted(c.items()): print(*k,v)
    for l in sorted(L,key=str): print(*l)
