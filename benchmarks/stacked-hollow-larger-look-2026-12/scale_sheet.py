"""2.506 one crop sheet: chords V24 completes (first 4) and chords V24 loses (first 4). Red = shipped 16 px read (C16), blue = V24; green tick = Sean's head rows. Cell pixels as handed to the detector."""
import sys, os, glob, pickle
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-abe8ff6ebd7e57f5d')
ROOT = '/Users/seanjohnson/Desktop/ReEngrave'
rows = pickle.load(open(sys.argv[1] + '.rows.pkl', 'rb'))['rows']; D = pickle.load(open(sys.argv[2], 'rb'))
R = [r for r in rows if 'hy' in r and r['colx'] is not None]
comp = [r for r in R if r['V24']['boxed'] and not r['C16']['boxed']][:4]; lost = [r for r in R if r['C16']['boxed'] and not r['V24']['boxed']][:4]
from tools.omr.staged import cell_map
pdf = glob.glob(ROOT + '/library/editions/*/*/*imslp984073.pdf')[0]
prep = {p: cell_map.load_prepared(pdf, [p], dpi=600, root=cell_map.ROOT_DEFAULT)[0] for p in (2, 3)}
tiles = []
for tag, rs in (('V24 COMPLETES', comp), ('V24 LOSES', lost)):
    for r in rs:
        page, sy, st, ce = r['key']; pws, cells = prep[page]; first = min(x.staff_index for x in cells if x.system_index == sy)
        cell = [x for x in cells if x.system_index == sy and x.staff_index == first + st and x.measure_index == ce][0]
        img = cell.image; img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR) if img.ndim == 2 else np.ascontiguousarray(img[:, :, :3])
        sp = r['sp']; cx = r['colx']; y0 = int(max(0, min(r['hy']) - 3 * sp)); y1 = int(min(img.shape[0], max(r['hy']) + 3 * sp)); x0 = int(max(0, cx - 3.5 * sp)); x1 = int(min(img.shape[1], cx + 3.5 * sp))
        z = 1.2; c = cv2.resize(img[y0:y1, x0:x1], None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST)
        e = D[r['key']]
        for arm, col in (('C16', (0, 0, 255)), ('V24', (255, 0, 0))):
            for (bb, nm, cf) in e['arms'][arm] or []:
                if nm.startswith(('noteheadHalf', 'noteheadWhole')) and abs((bb[0] + bb[2]) / 2 - cx) <= 1.5 * sp:
                    o = 3 if arm == 'V24' else 0
                    cv2.rectangle(c, (int((bb[0] - x0) * z) + o, int((bb[1] - y0) * z)), (int((bb[2] - x0) * z) + o, int((bb[3] - y0) * z)), col, 2)
        for y in r['hy']: cv2.line(c, (0, int((y - y0) * z)), (10, int((y - y0) * z)), (0, 160, 0), 3)
        cv2.putText(c, '%s p%d b%s %s' % (tag, page, r['bar'], r['inst'][:6]), (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (160, 0, 0), 1); tiles.append(c)
w = max(t.shape[1] for t in tiles); h = max(t.shape[0] for t in tiles)
pad = [cv2.copyMakeBorder(t, 0, h - t.shape[0], 0, w - t.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles]
while len(pad) % 4: pad.append(np.full_like(pad[0], 255))
g = np.vstack([np.hstack(pad[i:i + 4]) for i in range(0, len(pad), 4)]); cv2.imwrite(sys.argv[3], g); print(len(comp), len(lost), g.shape)
