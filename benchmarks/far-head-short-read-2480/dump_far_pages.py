import sys, pickle, os
sys.path.insert(0, '.')
from tools.omr.annotate import far_head_reader as FH
OUT = os.environ['FH_DUMP_DIR']; os.makedirs(OUT, exist_ok=True)
orig_init = FH.FarHeadPage.__init__
n = [0]
def init(self, gray, heads, page_boxes, staff_lines_by_key, not_a_note=None):
    pg = heads[0]['subject'].split('/')[1] if heads else 'x'
    pickle.dump(dict(gray=gray, heads=heads, page_boxes=page_boxes, staff_lines=staff_lines_by_key, not_a_note=not_a_note),
                open('%s/page_%s.pkl' % (OUT, pg), 'wb'))
    orig_init(self, gray, heads, page_boxes, staff_lines_by_key, not_a_note)
    print('FARPAGE page', pg, 'samples', len(self.samples), 'shape', self.shape_source, flush=True)
FH.FarHeadPage.__init__ = init
from tools.omr.staged.__main__ import main
sys.argv = ['x'] + sys.argv[1:]
sys.exit(main())
