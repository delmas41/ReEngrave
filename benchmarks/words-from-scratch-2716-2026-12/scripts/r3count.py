"""every word each arm writes on the new scores, as contact sheets, and the four full-look pages against my own list. usage: r3count.py ARM PL"""
import sys,json,collections; from r3lib import *; import r3lib
from crops_mv import sheet
r3lib.ARM['freerep']=('G','T'); EIGHT=dict(sai=[2,16,18,34,44,50,66,82],dvo=[5,11,13,21,29,38,45,46])
STEPS=('exact','shape','near','second')
def written(arm,pl):
    use(arm,[pl])
    if arm=='freerep':
        f=f'{L}/r3/second.free.{pl}.pkl'
        if os.path.exists(f): d.SB.update(pickle.load(open(f,'rb')))
    return {p:[r for r in d.words_for(pl,p,cut=.8,use=STEPS)] for p in EIGHT[pl]}
if __name__=='__main__':
    arm,pl=sys.argv[1:3]; W=written(arm,pl); it=[]
    for p in W:
        for r in sorted((r for r in W[p] if r['k']),key=lambda r:(r['b'][1],r['b'][0])): it.append((pl,p,' '.join(r['k'])+'/'+r['how'],[int(v) for v in r['b']]))
    print(arm,pl,'written',len(it),collections.Counter(i[2].split('/')[1] for i in it),collections.Counter(i[2].split('/')[0] for i in it).most_common())
    print('refused by a rule',[(p,r['how'],r.get('alt')) for p in W for r in W[p] if not r['k']])
    pickle.dump(it,open(f'{L}/r3/written.{arm}.{pl}.pkl','wb'))
    for a in range(0,len(it),60): sheet(it[a:a+60],out=f'{L}/r3/sheet.{arm}.{pl}.{a//60}.png')
