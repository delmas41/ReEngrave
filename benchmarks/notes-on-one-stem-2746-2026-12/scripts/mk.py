import sys, pathlib
from tools.omr.staged import lane_report as L
plate, name, rec, pages = sys.argv[1], sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4].split(',')]
L.run_arm(plate, name, [], 'record', 'x', pathlib.Path(sys.argv[5]), pages, gather_record=pathlib.Path(rec))
