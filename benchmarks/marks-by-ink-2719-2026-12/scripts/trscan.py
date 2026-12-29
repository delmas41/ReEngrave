from marks import *
import glob,re
from multiprocessing import Pool
def one(f):
    if not re.search(r'(bra|lit)\.p(\d+)\.slice',f): return []
    m=re.search(r'(bra|lit)\.p(\d+)\.slice',f); pl,p=m.group(1),int(m.group(2)); r=json.loads(gzip.open(f).read()); out=[]
    for o in r['observations']:
        a=o['subject'].split('/')
        if len(a)<2 or a[1]!=str(p): continue
        b=(o.get('detail') or {}).get('bbox_page_px'); v=o.get('value')
        if o['quantity']=='glyph_box' and v and 'Trill' in v[0] and b: out.append((pl,p,'box',round(o.get('score') or 0,2),tuple(map(int,b)),o['subject']))
        if o['quantity'] in('direction_word','dynamic_page_read') and isinstance(v,str) and re.search(r'\btr\b|^tr',v.lower()) and b and 'tromb' not in v.lower() and 'tranq' not in v.lower(): out.append((pl,p,'word '+v[:12],0,tuple(map(int,b)),o['subject']))
    return out
if __name__=='__main__':
    with Pool(3) as po: R=[z for r in po.map(one,sorted(glob.glob(S+'proof-run-1227/slices/*.slice.json.gz')),chunksize=1) for z in r]
    pickle.dump(R,open('trscan.pkl','wb')); print(len(R)); print(collections.Counter((r[0],r[1]) for r in R))
