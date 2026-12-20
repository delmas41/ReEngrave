import sys, pickle, numpy as np
sys.path.insert(0, '.')
from tools.omr.annotate import far_head_reader as FH
def shapes(path, area_max):
    FH.AREA_SP2 = (0.7, area_max)
    d = pickle.load(open(path, 'rb'))
    ctx = FH.FarHeadPage(d['gray'], d['heads'], d['page_boxes'], d['staff_lines'], d['not_a_note'])
    s = ctx.samples
    if not s: return 0, None
    med = lambda k: round(float(np.median([m[k] for m in s])), 3)
    return len(s), dict(long=med('long_sp'), short=med('short_sp'), tilt=med('tilt'))
D = sys.argv[1]
for pg in (2, 16):
    for am in (1.45, 1.75):
        print('page', pg, 'area_max', am, shapes('%s/page_%d.pkl' % (D, pg), am))
