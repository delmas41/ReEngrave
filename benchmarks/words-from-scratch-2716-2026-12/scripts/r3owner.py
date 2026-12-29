"""owner and bar rule (step 6) on the new scores: gap above / below each written word, and the staff the rule picks"""
from r3count import *; import cv2
BEL={'a2','1','pizz','arco','div','unis','ten','rit','ritard','tempo','lento','molto','tranquillo','allegro','meno','mosso','poco','piu','marcato'}
sus=[]; n=collections.Counter()
for pl in('sai','dvo'):
    for _,p,l,b in pickle.load(open(f'{L}/r3/written.mac.{pl}.pkl','rb')):
        k=l.split('/')[0].split()[0]; q=meta(pl,p)['staves']; sp=np.median([s['sp'] for s in q]); y=(b[1]+b[3])/2
        up=[s for s in q if (s['top']+s['bottom'])/2<y]; dn=[s for s in q if (s['top']+s['bottom'])/2>=y]; a=max(up,key=lambda s:s['top']) if up else None; c=min(dn,key=lambda s:s['top']) if dn else None
        if a and c and a['sys']!=c['sys']: a,c=((a,None) if y-a['bottom']<c['top']-y else (None,c))
        ga=(b[1]-a['bottom'])/sp if a else 99; gb=(c['top']-b[3])/sp if c else 99; r='below' if k in BEL else 'above'
        if r=='above' and not a: r='below'
        if r=='below' and not c: r='above'
        n[pl,k,r,'nearer '+('above' if ga<gb else 'below')]+=1
        if (r=='above')!=(ga<gb): sus.append((pl,p,f'{k}->{r} {ga:.1f}/{gb:.1f}',[b[0]-220,b[1]-260,b[2]+220,b[3]+260]))
for k,v in sorted(n.items()): print(k,v)
print(len(sus)); pickle.dump(sus,open(L+'/r3/sus.pkl','wb'))
sheet(sus,out=L+'/r3/sus.png',cols=6,h=230,w=300,pad=5)
