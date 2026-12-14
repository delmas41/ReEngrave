import sys, pickle, glob, collections
sys.path.insert(0, '.')
import numpy as np
from tools.omr.annotate import far_head_reader as FH
import cv2
for f in sorted(glob.glob(sys.argv[1] + '/page_*.pkl')):
    d = pickle.load(open(f, 'rb'))
    gray, heads, pb, sl = d['gray'], d['heads'], d['page_boxes'], d['staff_lines']
    self = FH.FarHeadPage(gray, heads, pb, sl, d['not_a_note'])
    ins = [h for h in heads if 0 <= h['pos'] <= 8 and FH.head_kind(h.get('cls'))]
    rows = []
    for h in ins:
        if FH.head_kind(h['cls']) != 'filled' or h['pos'] % 2: continue
        lines = FH.frame_lines_for_head(gray, h['global_lines'], h['box'])
        sp = (max(lines) - min(lines)) / 4.0
        hh = dict(h, spacing=sp)
        iso = self._isolated(hh)
        gate = FH._symbol_gate(gray, hh, pb) if iso else None
        m = FH.measure_clean_head(gray, h['box'], lines, sp, self.thickness) if gate else None
        # area etc.
        b = FH._head_blob(gray, h['box'], lines, sp, self.thickness) if gate else None
        info = None
        if b and b['ok']:
            ms = FH._moments_shape(b['outer'])
            info = dict(area=round(ms['area'] / sp**2, 2), long=round(ms['long_px'] / sp, 2), sol=round(b['solidity'], 2))
        rows.append((iso, gate, (m or {}).get('ok'), (m or {}).get('reason'), info))
    print(f.split('/')[-1], 'on-line filled', len(rows), 'iso', sum(1 for r in rows if r[0]), 'gate', sum(1 for r in rows if r[1]),
          'ok', sum(1 for r in rows if r[2]), 'samples', len(self.samples), 'thick', round(self.thickness, 1))
    for r in rows:
        if r[1]: print('   ', r[2], r[3], r[4])
