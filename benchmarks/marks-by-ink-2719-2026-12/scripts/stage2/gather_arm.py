"""lane 2.719: ONE real page read (GATHER..EXPORT) with traced export, in the tree given by cwd/PYTHONPATH.
usage: gather_arm.py PDF PAGE OUTSTEM on|unset"""
import os, sys
for k in [k for k in os.environ if k.startswith('OMR_')]:
    if k != 'OMRNED_PYTHON': del os.environ[k]
os.environ['OMR_SURYA_KEEP_ALIVE'] = '0'
pdf, page, stem, arm = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
if arm == 'on': os.environ['OMR_NOTE_MARKS_BY_INK'] = '1'
from tools.omr.staged import lane_report as L, __main__ as M
import tools; print('tree', tools.__path__, 'arm', arm, {k: v for k, v in os.environ.items() if k.startswith('OMR_')}, flush=True)
W = '/Users/seanjohnson/Desktop/ReEngrave/omr-weights/deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt'
with L.traced_export():
    rc = M.main([pdf, '--pages', page, '--weights', W, '--out', stem + '.rec.json', '--musicxml', stem + '.musicxml',
                 '--detector-cache', '/private/tmp/claude-501/s/939606582134/scratchpad/l2719/dc', '--progress'])
sys.exit(rc or 0)
