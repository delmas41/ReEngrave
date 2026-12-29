import sys,os; sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/l2720')
import geo,pickle,json
P={}
for f in('pairs0.pkl','pairs1.pkl','pairs3.pkl'):
    for n,x,p in pickle.load(open(geo.L+f,'rb')): P[n]=(x,p['a']['box'],p['a']['cls'][10:],[p['a']['sub']]+[t[0] for t in p['a']['twins']],p['h'])
for n,x,e,h in pickle.load(open(geo.L+'pairs2.pkl','rb')): P[n]=(x,e[0],e[1],[e[2]],h)
R={r[0]:r for r in pickle.load(open(geo.L+'geo.pkl','rb'))}; ST=pickle.load(open(geo.L+'status.pkl','rb'))
TT=[2,6,10,12,13,313,14,16,101,102,309,312,33,34,37,39,45,59,62,72,77,78,86,87,88,218,222,223,249,318,331]; LL=[5,18,22,23,303,304,305,308,311,329,327,85,321]
def claims(x):
    c={}
    for o in geo.load(x)['claimed_area']:
        d=o['detail']
        if d.get('source') in('not_a_note_first','page_accidental_ink'): c[d.get('owner_glyph') or str(o['value'])]=(d['source'][:5],d.get('page_strokes'),d.get('extent'))
    return c
if __name__=='__main__':
    out=[]
    for tag,lst in(('T',TT),('L',LL)):
        for n in lst:
            x,ab,ac,asub,h=P[n]; st=ST[x]; byrg={}
            for i in st['items']:
                if i.get('rg') and i['kind'] in('pitch','extra'): byrg[i['rg']]=i
            hs=[h['sub']]+[t[0] for t in h['twins']]; it=next((byrg[s] for s in hs if s in byrg),None)
            sp=R[x][1]; frac={'Flat':.72}.get(ac,.5); ay=ab[1]+(ab[3]-ab[1])*frac
            # the sign's own note: nearest written head to the right at the sign's height
            best=None
            for g in R[x][4]:
                b=g['box']; dx=(b[0]-ab[2])/sp; dy=abs((b[1]+b[3])/2-ay)/sp
                q=next((byrg[s] for s in [g['sub']]+[t[0] for t in g['twins']] if s in byrg),None)
                if q and -.6<dx<4 and dy<.6 and (best is None or dx+2*dy<best[0]): best=(dx+2*dy,q,g['sub'])
            f=lambda i:'none' if i is None else f"{i['kind']} {i['truth']}->{i['got']} {i['verdict']} {i['flag']}"
            cl=claims(x); c=[k for k in cl if k in asub]
            print(tag,n,x,ac,asub[0][6:],'| head',h['sub'][6:],f(it),'| sign note',f(best[1]) if best else 'none','acc',st['signs'].get(best[1]['rg']) if best else None,'| claim',c and cl[c[0]][:2])
            out.append((tag,n,x,ab,ac,asub,h,it,best,c and cl[c[0]]))
    pickle.dump(out,open(geo.L+'table.pkl','wb'))
