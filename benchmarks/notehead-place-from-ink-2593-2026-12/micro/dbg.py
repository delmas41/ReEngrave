from core import *
import test, sys
from run1 import ALL, column_of, iou
import os, sys; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))
from tools.omr.staged.head_place_ink import head_place
for s in sys.argv[1:]:
    b=[x for x in B if x['subj']==s][0]
    I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col); L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
    others=[o for o in pool if o not in col and not any(iou(o['box'],c['box'])>0.4 for c in col)]
    near=[o for o in others if min(o['box'][2],xb)>max(o['box'][0],xa) and abs(o['box'][1]-b['box'][1])<4*sp]
    r=head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=[o['box'] for o in others],hollow=any(test.grp(c['cls'])=='hollow' for c in col))
    print(s, test.truth.get((b['plate'],s)), 'col',[(c['subj'],c['cls'],c['box'],c['fate']) for c in col])
    print('  overlapping others',[(o['subj'],o['cls'],o['box'],o['fate']) for o in near])
    print('  ',r['why'],r.get('place'),r.get('agree'),[h for h in r['hyp']])
