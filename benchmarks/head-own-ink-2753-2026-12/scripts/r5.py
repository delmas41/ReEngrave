"""EK round 5: as rule D of round 4 (one head only where today goes back to the box; every stack whose heads all have a box; more boxes than heads: the nearest head), WITHOUT the 'cut the line off' step, and with the
never: an ink that ENDS on a ledger line (its last rows, one line thick, run out past the head) is not measured by its height -- today's answer stands."""
import sys,os; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEK')
from base import *
_b={}
def endline(r):
    k=(r['pub'],r['pg'])
    if k not in _b: _b.clear(); _b[k]=lg._page_binary(page(*k))==0
    B=_b[k]; e=[int(v) for v in r['body']['e']]; lt=r['lt']; out=[]
    def run(y):
        row=B[y]; m=[x for x in range(e[0],e[2]) if row[x]]
        if not m: return 0
        best=0; x=e[0]
        while x<e[2]:
            if row[x]:
                a=x
                while row[a-1]: a-=1
                b=x
                while row[b+1]: b+=1
                best=max(best,(min(e[0]-a,99),min(b+1-e[2],99))) if best else (e[0]-a,b+1-e[2]); x=b+1
            else: x+=1
        return best
    for nm,ys in(('top',range(e[1],e[1]+int(1.3*lt)+1)),('bottom',range(e[3]-int(1.3*lt)-1,e[3]))):
        w=[run(y) for y in ys]; n=sum(1 for q in w if q and (q[0]>=2 or q[1]>=2) and q[0]<1.2*r['sp'] and q[1]<1.2*r['sp'])
        if n>=max(2,lt//2): out.append(nm)
    return out
def fire5(r):
    if r.get('edge') or r.get('idx') is None or r.get('cnt') is None: return None
    k,why=r['cnt']
    if k is None or 'cut off' in why: return None
    if k==1:
        if not('V ink' in r and r['V ink'][2]): return None
        a=r['V ink'][0]
    elif r['nbox']>k: a=r['stack'][min(range(k),key=lambda i:abs(r['off'][i]))]
    elif r['nbox']==k and 'V ink' in r: a=r['V ink'][0]
    else: return None
    if a is None: return None
    r['end']=endline(r); return None if r['end'] else a
if __name__=='__main__':
    for pre in sys.argv[1:]:
        c=collections.Counter(); print('\n##',pre)
        for f in sorted(__import__('glob').glob(S+'probeEK/%s.*.pkl'%pre)):
            for r in pickle.load(open(f,'rb')):
                a=fire5(r); b=r['base'][0]; tr=r['his'] is not None; w='no answer of his' if not tr else 'lost' if r['his']!=r['ours'] else 'right'
                if r.get('end'): c[r['pub'],w,'held back: ends on a line']+=1
                if a is None: c[r['pub'],w,'today stands']+=1; continue
                k=('his place' if a==r['his'] else 'same as the count today' if a==b else 'ELSEWHERE') if tr else ('same as the count today' if a==b else 'today refused, box middle the same' if b is None and a==r['pos'] else 'MOVES'); c[r['pub'],w,k]+=1
                if w=='lost' or k in('ELSEWHERE','MOVES'): print('  ',w,r['pub'][:3],r['where'],r['truth'],'his',r['his'],'ours',r['ours'],'count today',b,'written',r['pos'],'now',a,r['cnt'],r['nbox'],r['idx'],r['s'])
        for k,v in sorted(c.items()): print(*k,v)
