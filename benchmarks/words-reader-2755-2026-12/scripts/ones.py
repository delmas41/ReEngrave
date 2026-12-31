import pickle
S='/private/tmp/claude-501/s/856574397030/scratchpad/'
from collections import Counter
for n in 'bra01 bra35 bra78 bra1314 bra1819 bra2425 lit03 lit45 lit69'.split():
    k=pickle.load(open(S+n+'.slim.pkl','rb'))
    print('==',n, Counter((r['reader'],str(r.get('value')),(r.get('detail') or {}).get('how')) for r in k['observations'] if r['quantity']=='letter_mold_fill'))
    print('  abst',Counter((r['reader'],(r.get('detail') or {}).get('text'),(r.get('detail') or {}).get('why')) for r in k['abstentions'] if r['quantity']=='letter_mold_fill').most_common(12))
    print('  dirwords', Counter((r['reader'],str(r['value'])) for r in k['observations'] if r['quantity']=='direction_word'))
    if n in('bra01','bra78'):
        for r in k['observations']:
            if r['quantity']=='letter_mold_fill' and str(r['value']) in('1.','1'):
                d=r['detail']; print(d['owner'],[round(v) for v in d['bbox_page_px']],'R%.2f O%.2f U%.2f m%s c%s'%(d['R'],d['O'],d['free_share'],d.get('margin'),d['copies']),d['mold'],d['scale'],d['inread'])
        for r in k['observations']:
            if r['quantity']=='direction_word' and str(r['value']) in('1.','1'): print(r['subject'],r['value'],r['detail'])
