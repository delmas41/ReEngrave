import pickle,glob,collections,sys; S='/private/tmp/claude-501/s/856574397030/scratchpad/'
R=[r for f in sorted(glob.glob(S+'probeEK/v2.*.pkl')) for r in pickle.load(open(f,'rb'))]
print(collections.Counter((r['pub'],'lost' if r['his']!=r['ours'] else 'right') for r in R))
def score(name,f,v=1):
    """f(row) -> place or None (leave today's answer)"""
    t=collections.Counter(); br=[]; rd=[]
    for r in R:
        a=f(r); lost=r['his']!=r['ours']; w='lost' if lost else 'right'
        if a is None: t[r['pub'],w,'silent']+=1; continue
        b=r['base'][0]; k='his place' if a==r['his'] else ('same as the count today' if a==b else 'ELSEWHERE'); t[r['pub'],w,k]+=1; t[r['pub'],w,'(today refused, now counted)']+=(b is None and a==r['his'])
        if lost: rd.append((r['pub'][:3],r['where'],r['truth'],'his',r['his'],'ours',r['ours'],'now',a))
        elif k=='ELSEWHERE': br.append((r['pub'][:3],r['where'],r['truth'],'his',r['his'],'now',a,r.get('cnt'),r.get('nbox'),r.get('idx'),r.get('hol') and round(r['hol'],2),round(float(r['body']['h']),2),round(r['hh'],2),round(float(r['body']['w']),2),r['s']))
    print('\n==',name); [print('  ',*k,n) for k,n in sorted(t.items())]
    if v: [print('    LOST ',*x) for x in rd]; [print('    BROKE',*x) for x in br]
if __name__=='__main__':
    KS=sorted({k for r in R for k in r if k.startswith('V ')})
    for k in KS:
        for nm,c in(('only where today falls back',lambda r,k=k:r[k][2]),('every far head',lambda r,k=k:True),):
            score(k+' / '+nm,lambda r,k=k,c=c: r[k][0] if k in r and c(r) else None,1)
