"""usage: full_on.py PDF PAGES OUTSTEM KEY=V... : ONE real read GATHER..EXPORT (CLI, traced export), the listed switches ON; keeps the record"""
import os, sys
for k in [k for k in os.environ if k.startswith('OMR_')]:
    if k != 'OMRNED_PYTHON': del os.environ[k]
os.environ['OMR_SURYA_KEEP_ALIVE'] = '0'
pdf, pages, stem = sys.argv[1:4]
for kv in sys.argv[4:]:
    k, v = kv.split('=', 1); os.environ[k] = v
print('switches', sorted(k for k in os.environ if k.startswith('OMR_') and os.environ[k] == '1'), flush=True)
from tools.omr.staged import lane_report as L, __main__ as M
import tools; print('tree', tools.__path__, flush=True)
W = '/Users/seanjohnson/Desktop/ReEngrave/omr-weights/deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt'
with L.traced_export():
    rc = M.main([pdf, '--pages', pages, '--weights', W, '--out', stem + '.rec.json', '--musicxml', stem + '.musicxml', '--progress'])
sys.exit(rc or 0)
