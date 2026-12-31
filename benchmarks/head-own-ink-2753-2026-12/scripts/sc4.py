import pickle,glob,collections,sys; S='/private/tmp/claude-501/s/856574397030/scratchpad/'
A=[r for f in sorted(glob.glob(S+'probeEK/v4.*.pkl')) for r in pickle.load(open(f,'rb'))]; R=[r for r in A if r['his'] is not None]
print(collections.Counter((r['pub'],'lost' if r['his']!=r['ours'] else 'right') for r in R),'heads he has no note for',len(A)-len(R))
def fire(r,v,rule):
    """None = today's answer stands"""
    if rule.startswith('F') and r.get('stack') and r.get('idx') is not None and r['nbox']>len(r['stack']): return r['stack'][min(range(len(r['off'])),key=lambda i:abs(r['off'][i]))]
    if v not in r or r.get('idx') is None: return None
    k,why=r['cnt']; fell=r[v][2]
    if rule=='A one head, only where today goes back to the box' : ok=k==1 and why=='one' and fell
    if rule=='B A + the head resting on a line': ok=k==1 and fell
    if rule=='C A + stacks where today goes back to the box': ok=(why=='one' or k>1) and fell
    if rule=='D A + every stack': ok=(why=='one' and fell) or k>1
    if rule=='F E + more boxes than heads: the nearest head' or rule=='E B + every stack': ok=(k==1 and fell) or k>1
    return r[v][0] if ok else None
RULES=['A one head, only where today goes back to the box','B A + the head resting on a line','C A + stacks where today goes back to the box','D A + every stack','E B + every stack','F E + more boxes than heads: the nearest head']
def run(v,rule,show=1):
    t=collections.Counter(); L=[]
    for r in R:
        a=fire(r,v,rule); b=r['base'][0]; w='lost' if r['his']!=r['ours'] else 'right'; d=r['pub'],w
        if a is None: t[d+('today stands',)]+=1; continue
        k='his place' if a==r['his'] else 'same as today' if a==b else 'ELSEWHERE'; t[d+(k,)]+=1
        if b is None and a==r['his']: t[d+('  of them a count today refused',)]+=1
        if w=='lost' or k=='ELSEWHERE': L.append((w,r['pub'][:3],r['where'],r['truth'],'his',r['his'],'ours',r['ours'],'today',b,'now',a,r['cnt'],'boxes',r['nbox'],r['idx'],r['s'],r.get(v,('','one box per head not there: nearest'))[1][:50]))
    ex=[r for r in A if r['his'] is None and fire(r,v,rule) is not None and fire(r,v,rule)!=r['base'][0]]
    print('\n==',v,rule,'| boxes with no note of his that would move:',len(ex)); [print('  ',*k,n) for k,n in sorted(t.items())]
    for l in L: print('     ',*l)
    if '-x' in sys.argv: [print('     x',r['s'],r['pub'][:3],r['base'],fire(r,v,rule),r['cnt'],'not a note' if r['notn'] else '') for r in ex]
if __name__=='__main__':
    for v in('V ink','V box'):
        for rule in RULES: run(v,rule)
