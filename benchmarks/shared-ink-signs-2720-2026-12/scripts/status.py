import sys,os,pickle,json
sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/l2720'); sys.path.insert(0,os.getcwd())
import geo,sc,files
from concurrent.futures import ProcessPoolExecutor
def one(x):
    r=sc.score(x,files.F[x]); T=json.load(open('data/hand-truth/bars/'+{'bra':'imslp317803','lit':'imslp575951'}[x[:3]]+'/'+x.split('.p')[1]+'.json'))['bars']
    return x,dict(items=r['items'],signs=r['signs'],bars=T,covered=r['covered'],cuts=r['cuts'])
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: R=dict(ex.map(one,geo.X))
    pickle.dump(R,open(geo.L+'status.pkl','wb'))
    from collections import Counter
    for x,r in R.items(): print(x,r['covered'],{f'{a} {b}':n for (a,b),n in Counter((i['kind'],i['verdict']) for i in r['items'] if i['kind'] in('pitch','extra')).items()},'flag',Counter(i['flag'] for i in r['items'] if i['kind']=='pitch'))
