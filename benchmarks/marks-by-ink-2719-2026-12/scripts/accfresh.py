"""accents on unjudged pages: found by ink, every find looked at; and what the detector boxed as an accent that the ink reader did not find"""
import sys
from accm import *; from accr import ok; from see import crop,sheet; from accent import find
def job(a):
    pl,p=a; d=prep(pl,p); sp=d['sp']; Q=find(d); cl=[]
    from refuse import claims
    cl=claims(dict(pl=pl,p=p)); hb=[b for b,s in allheads(pl,p)]; G=[]
    for q in Q:
        q['m']=measure(d,q) if q['s']>=.62 and q['lift']>=.3 and q['inn']<=.15 else None
        if ok(q):
            q['b']=q['m']['b']; q['cx']=(q['b'][0]+q['b'][2])/2; q['cy']=(q['b'][1]+q['b'][3])/2
            q['why']='clef' if any(n in('clef','word') and b[0]<q['cx']<b[2] and b[1]<q['cy']<b[3] for b,n in cl) else 'head' if any(max(0,min(b[2],q['b'][2])-max(b[0],q['b'][0]))*max(0,min(b[3],q['b'][3])-max(b[1],q['b'][1]))>.12*sp*sp for b in hb) else None; G.append(q)
    G.sort(key=lambda q:q['m']['ru']+q['m']['rd']-.1*min(q['m']['nu'],q['m']['nd'])+.1*max(q['m']['ends'])); K=[]
    for q in G:
        if not any(abs(q['cx']-z['cx'])<1.5*sp and abs(q['cy']-z['cy'])<.8*sp for z in K): K.append(q)
    B=[]
    for o in gather(pl,p)['glyph_box']:
        if o.get('value') and o['value'][0].startswith('articAccent') and (o.get('score') or 0)>=.25:
            b=o['detail']['bbox_page_px']; x,y=(b[0]+b[2])/2,(b[1]+b[3])/2
            if not any(abs(x-z[0])<.8*sp and abs(y-z[1])<.8*sp for z in B): B.append((x,y,b,o['score']))
    from fresh import heads_events
    ev=ready(heads_events(pl,p,d),d['nl'],sp)
    for q in K: q['note']=bool([z for z in ownacc(q,ev,sp) if z[0]<3])
    return pl,p,K,B,sp
if __name__=='__main__':
    PG=[(z.split(':')[0],int(z.split(':')[1])) for z in sys.argv[1].split(',')]
    with Pool(4) as po: R=po.map(job,PG,chunksize=1)
    T=[];U=[]
    for pl,p,K,B,sp in R:
        G=[q for q in K if not q['why'] and q['note']]; ms=[z for z in B if not any(abs(q['cx']-z[0])<.9*sp and abs(q['cy']-z[1])<.8*sp for q in G)]
        print(pl,p,'found',len(G),'refused/no note',len(K)-len(G),'accent boxes',len(B),'boxed not found',len(ms))
        T+=[crop(pl,p,q['cx'],q['cy'],150,190,1.2,[(q['b'],(0,150,0))],'%s%d'%(pl[0],p)) for q in G]; U+=[crop(pl,p,z[0],z[1],150,190,1.2,[(tuple(map(int,z[2])),(0,0,230))],'%s%d %.2f'%(pl[0],p,z[3])) for z in ms]
    print(len(T),len(U)); sheet(T[:140],14,'afF.png'); sheet(U[:84],14,'afM.png')
