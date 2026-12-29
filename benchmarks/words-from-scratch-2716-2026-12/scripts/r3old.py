from r3lib import *; import collections,sys
B=lambda k:next(w['box'] for w in d.W if (w['pl'],w['p'],w['id'],tuple(w['toks']))==k)
def run(arm,uses=(('exact',),('exact','shape'),('exact','shape','near'),('exact','shape','near','second'))):
    use(arm,['bra','lit']); out={}
    for u in uses:
        T,ex,per,how,R=d.tally(u); out[u]=(T,ex,per,how,R)
        print(arm,'+'.join(u),'Brahms',T['bra','right'],'wrong',T['bra','wrongword'],'| Litolff',T['lit','right'],'wrong',T['lit','wrongword'],'| invented',len(ex),dict(how))
    for e in ex: print('   invented',e[0],e[1],e[2],[int(v) for v in e[3]['b']],e[3]['how'],e[3]['t'])
    for k,v in per.items():
        if v=='wrongword': print('   wrong',k,[(r['t'],r['how']) for r in R[k[0],k[1]] if ov(r['b'],B(k))>.4])
    return out
if __name__=='__main__':
    a=run('mac'); b=run('free'); L4=('exact','shape','near','second')
    A,Bb=a[L4][2],b[L4][2]
    m=[(k[0]+str(k[1]),' '.join(k[3])) for k in A if A[k]=='right' and Bb[k]!='right']; print('mac has, free lacks',len(m),collections.Counter(x[1] for x in m).most_common())
    m=[(k[0]+str(k[1]),' '.join(k[3])) for k in A if A[k]!='right' and Bb[k]=='right']; print('free has, mac lacks',len(m),m)
