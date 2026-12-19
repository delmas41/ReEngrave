"""Read one head (and its column) with the module on this tree: python3 one.py glyph/3/0/2/1/3 [...]  (INK=sauvola|mean128)"""
import sys
from table import *
from tools.omr.staged import head_place_ink as H2
for s in sys.argv[1:]:
    b=[x for x in test.B if x['subj']==s][0]
    I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col); L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
    r=H2.head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=others_of(b,pool,col),hollow=any(test.grp(c['cls'])=='hollow' for c in col))
    print('>>',s,b['fate'],test.truth.get((b['plate'],s)),'col',[c['subj'] for c in col],'->',r.get('place'),r.get('agree'),r.get('candidates'),r['why'],'holes',r.get('holes'))
    print('>>   readings not ruled out:',[h for h in r['hyp'] if h[1]!='no'][:6])
