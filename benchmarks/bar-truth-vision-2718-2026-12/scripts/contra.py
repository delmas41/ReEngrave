from blind import *
used={k for _,k in pickle.load(open('blind.pkl','rb'))}
def info(k):
    j=JD.get(k)
    if not j or not j['marks'] or not isinstance(j['ev'],str) or '||' in j['ev']: return None
    n=notes(j['ev']); 
    if not n: return None
    return [round(x,3) for x in n],{round(float(m.split('@')[1]),3) for m in st(j)}
G1=[];G2=[];N=[]
for k,j in JD.items():
    a=info(k)
    if not a or k in used or len(a[0])>8 or (k[0],k[1],str(j['bar'])) in DOUBT: continue
    n,s=a
    if any(x not in n for x in s): continue
    nb=[]
    for ds,dc in((0,-1),(0,1),(-1,0),(1,0)):
        b=info((k[0],k[1],k[2],k[3]+ds,k[4]+dc))
        if b: nb.append(b)
    same=[b[1] for b in nb if b[0]==n]
    if s and not any(b[1]&s for b in nb): G1.append(k)                     # dots here, none at these beats next door
    if not s and any(b for b in same): G2.append(k)                        # none here, the same rhythm next door has them
    if s and k not in G1: N.append(k)
if __name__=='__main__':
    c=lambda L:collections.Counter(k[:2] for k in L); print(len(G1),c(G1));print(len(G2),c(G2));print(len(N),c(N))
    for L in(G1,G2): 
        for k in L[:60]: print(k,JD[k]['bar'],JD[k]['name'],JD[k]['ev'],'|',JD[k]['m'])
        print()
