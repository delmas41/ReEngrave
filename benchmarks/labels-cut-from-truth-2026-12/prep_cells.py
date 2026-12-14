"""2.510: the staged cell cut (prepare_pages, 600 dpi) of Brahms p1 (pdf page index 1), pickled for to_cells.py.  python3 prep_cells.py OUT.pkl"""
import sys, pickle, numpy as np
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.staged.pipeline import prepare_pages
pdf=str(ROOT / 'library') + '/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'
pws, cells = prepare_pages(pdf, [1], dpi=600)[0]
out=[dict(system=c.system_index, staff=c.staff_index, measure=c.measure_index, bbox=tuple(int(v) for v in c.bbox_page_px), shape=np.asarray(c.image).shape, lines=list(c.staff_line_ys_canonical), up=c.upscale_factor, image=np.asarray(c.image)) for c in cells]
pickle.dump(out, open(sys.argv[1],'wb'))
print('cells', len(out))
