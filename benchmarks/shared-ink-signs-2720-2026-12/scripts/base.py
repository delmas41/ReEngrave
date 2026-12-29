# every boxed sign standing on the 13 pages + p10: does any head box on it come back as a whole head; and how the layer does on heads that are written RIGHT (its own miss rate)
import pickle,geo,os
GOOD=('the shape is here','the shape is here with other ink joined to it'); from dry import res
ST=pickle.load(open(geo.L+'status.pkl','rb')); T={}
for x in geo.X:
    f=geo.L+f'shape.{x}.pkl'
    if not os.path.exists(f): continue
    M=pickle.load(open(f,'rb'))['marks']; n=g=0; sg=[0,0]
    for i in ST[x]['items']:
        if i.get('kind')=='pitch' and i['verdict']=='right' and i.get('rg') in M: n+=1; g+=res(M,i['rg'])['verdict'] in GOOD
    for k,m in M.items():
        if 'ccidental' in m['cls']: sg[0]+=1; sg[1]+=res(M,k)['verdict'] in GOOD
    print(x,'right notes',n,'layer reads the head',g,'| sign boxes',*sg); a=T.setdefault(x[:3],[0,0,0,0]); a[0]+=n;a[1]+=g;a[2]+=sg[0];a[3]+=sg[1]
print(T)
