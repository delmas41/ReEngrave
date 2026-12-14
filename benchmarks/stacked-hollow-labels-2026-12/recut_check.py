"""2.503 item 2, light form: re-cut the page with prepare_pages (the first steps of the staged run) and compare to the batch PNG, byte for byte.
Used when the full run_staged recorder (prove_inference_match.py) stalls on a shared box."""
import sys, os, json
import numpy as np, cv2
from tools.omr.staged.pipeline import prepare_pages
batch = sys.argv[1]
man = {m['cell_id']: m for m in json.load(open(os.path.join(batch, 'cells.json')))}
for cid in sys.argv[2:]:
    m = man[cid]; key = (m['system_index'], m['staff_index'], m['measure_index'])
    pws, cells = prepare_pages(m["pdf"], [m["page"]], dpi=600)[0]
    c = [c for c in cells if (c.system_index, c.staff_index, c.measure_index) == key][0]
    ok, buf = cv2.imencode('.png', cv2.cvtColor(np.asarray(c.image), cv2.COLOR_RGB2BGR))
    print(cid, np.asarray(c.image).shape, 'PNG bytes equal:', open(os.path.join(batch, 'cells', cid + '.png'), 'rb').read() == buf.tobytes(),
          'w,h equal:', (c.width, c.height) == (m['cell_canonical_w'], m['cell_canonical_h']), 'lines equal:', list(c.staff_line_ys_canonical) == m['staff_line_ys_canonical'])
