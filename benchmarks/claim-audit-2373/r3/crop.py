"""2.373 r3: crop a page region (page px) of a library PDF, scaled up, to a PNG (read-only look).  crop.py PLATE PAGE X0 Y0 X1 Y1 OUT.png"""
import sys

import numpy as np
from PIL import Image

from tools.omr.preprocessing import render_page

PDF = {
    'litolff': '/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/'
               'beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf',
}
plate, page = sys.argv[1], int(sys.argv[2])
x0, y0, x1, y1 = (int(float(v)) for v in sys.argv[3:7])
pi = render_page(PDF.get(plate, plate), page)
arr = pi.binary
if arr is None:
    arr = getattr(pi, 'array', pi)
arr = np.asarray(arr)
print('page', arr.shape, type(pi), [a for a in dir(pi) if not a.startswith('_')][:20])
im = Image.fromarray(arr[y0:y1, x0:x1]).resize(((x1 - x0) * 8, (y1 - y0) * 8), Image.NEAREST)
im.save(sys.argv[7])
