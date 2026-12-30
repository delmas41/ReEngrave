"""ROUND 6: round 5, and (a) a sharp's or natural's two uprights are two strokes: something shorter stands between them; (b) ink the page already names a rest is no flat"""
import read3,read4; from read4 import *
OPT['rim']=True
RESTS=('rest8th','rest16th','rest32nd','restQuarter')
def twostrokes(p,i,j):
    U,D,on=p['U'],p['D'],p['core']>=.6
    t=np.where(on,U+D,0); lo=min(t[i],t[j]) if min(t[i],t[j])>0 else 1.8
    return (t[i+1:j]<min(1.7,.8*lo)).any()
def cand6(p,kind,mod,used=()):
    if kind=='flat' and p.get('rests'):   # an eighth rest can only pass for a flat
        x=p['x']; p=dict(p); on=np.array(p['core']); 
        for a,b in p['rests']:
            m=(x>=a-.05)&(x<=b+.05); on[m]=0; 
            for k in('Ub','Db','U','D'): q=np.array(p[k]); q[m]=0; p[k]=q
        p['core']=on
    if kind=='flat': return read4.cand(p,kind,mod,used)
    x=p['x'];U=p['U'];D=p['D'];Ub=p['Ub'];Db=p['Db'];on=p['core']>=.6
    M=mod[kind]; best=(9e9,None,None,None); lo=max(-2.7,p['lim']-.02); taken=np.zeros(len(x),bool)
    for ux,t,f in used: taken|=np.abs(x-ux)<=.13
    def err(m,s):
        a=np.where(on,np.abs(U-m[0])/s[0]+np.abs(D-m[1])/s[1],99); b=np.abs(Ub-m[0])/s[0]+np.abs(Db-m[1])/s[1]+OPT['bridge']
        return np.where(taken,99,np.minimum(a,b))
    e1=err(M['L'],M['sL']); e2=err(M['R'],M['sR'])
    for i in np.nonzero((x>=lo)&(x<=-.25)&(e1<=9))[0]:
        for j in np.nonzero((x>=x[i]+M['d']-.22)&(x<=x[i]+M['d']+.22)&(x<-.03))[0]:
            c=e1[i]+e2[j]
            if c<best[0] and twostrokes(p,i,j): best=(c,x[i],x[j])
    return best
def tag_rests(pp,PRs,boxes):
    R=collections.defaultdict(list)
    for key,d in boxes.items():
        for s,(nm,b) in d.items():
            if nm in RESTS: q=s.split('/'); R[(key[0],int(q[1]),int(q[2]),int(q[3]))].append(b)
    for i,n in enumerate(pp):
        y=PRs[i]['yy']; PRs[i]['rests']=[((b[0]-n['lx'])/n['sp'],(b[2]-n['lx'])/n['sp']) for b in R[(n['pub'],n['page'],n['sys'],n['staff'])] if b[1]-.5*n['sp']<=y<=b[3]+.5*n['sp'] and n['lx']-3.2*n['sp']<b[2]<=n['lx']+.1*n['sp']]
if __name__=='__main__':
    import pop
    tag_rests(C,read3.PR,{k:d['boxes'] for k,d in pop.P.items()})
    print('notes with a rest just left',sum(1 for i in read3.PR if read3.PR[i]['rests']))
    M=pickle.load(open(S+'mod.pkl','rb'))
    if HELD: M={('bra',25):M[('bra',14)]}
    for ac,mg in((5,2),(6,2),(7,2)):
        ans,dbg=read_all(M,ac,mg,cand6); bad=report(ans,title=f'R6 {ac}/{mg}')
        for r,s,i,n,g in bad: print('    ',r,n['pub'],n['page'],n['ins'],n['bar'],n['t'],n['his']['pitch'],n['printed'],'>',g,'n',n['n'],n['status'])
        if (ac,mg)==(6,2): pickle.dump((ans,dbg),open(S+'r6%s.pkl'%HELD,'wb')); show(ans,dbg)
