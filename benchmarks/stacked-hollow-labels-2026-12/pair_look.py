"""Label-file-only pair rule (coordinator's): two noteheadHalf boxes (classes 28,30), x-centres within 0.8 mean width, y-centres 0.7..2.2 mean heights apart.
Prints counts per version/split and writes a look sheet (Sean's boxes only, thin green) of N pairs.  PYTHONPATH=. python3 pair_look.py OUT.png N"""
import sys, os, glob, random, cv2
sys.path.insert(0, os.path.dirname(__file__))
UL = '/Users/seanjohnson/Desktop/ReEngrave/data/user-labeled'
def member(f):
    return {(l.strip().split('/')[-3], os.path.splitext(l.strip().split('/')[-1])[0]) for l in open(f) if l.strip()}
TR = member(UL + '/_catalog_train.txt'); VA = member(UL + '/_catalog_val.txt')
def pairs_in(bx):
    out = []
    for i, a in enumerate(bx):
        for j, b in enumerate(bx):
            if i == j: continue
            mw = (a[3] + b[3]) / 2; mh = (a[4] + b[4]) / 2
            dy = (b[2] - a[2]) / mh
            if abs(a[1] - b[1]) < 0.8 * mw and 0.7 <= dy <= 2.2: out.append((i, j))
    return out
if __name__ == '__main__':
    found = []; cnt = {}
    for vd in sorted(glob.glob(UL + '/v*')):
        v = os.path.basename(vd)
        for lf in glob.glob(vd + '/labels/*.txt'):
            cid = os.path.basename(lf)[:-4]
            bx = [tuple([int(p[0])] + [float(t) for t in p[1:]]) for p in (l.split() for l in open(lf)) if len(p) == 5 and int(p[0]) in (28, 30)]
            ps = pairs_in(bx)
            if ps:
                s = 'NEVER' if v.startswith('v24') else 'TRAINED' if (v, cid) in TR else 'VALIDATED' if (v, cid) in VA else 'OTHER'
                cnt[(s, v[:3])] = cnt.get((s, v[:3]), 0) + len(ps)
                found.append((s, v, cid, bx, ps))
    print(cnt)
    random.Random(1).shuffle(found)
    tiles = []
    for s, v, cid, bx, ps in [f for f in found if f[0] == 'TRAINED'][:int(sys.argv[2])]:
        imf = glob.glob(f'{UL}/{v}/images/{cid}.*')[0]; img = cv2.imread(imf); H, W = img.shape[:2]
        i, j = ps[0]; a, b = bx[i], bx[j]; mh = (a[4] + b[4]) / 2 * H
        cx = (a[1] + b[1]) / 2 * W; cy = (a[2] + b[2]) / 2 * H
        x0 = int(max(0, cx - 3 * mh)); x1 = int(min(W, cx + 3 * mh)); y0 = int(max(0, cy - 3 * mh)); y1 = int(min(H, cy + 3 * mh))
        c = img[y0:y1, x0:x1].copy(); z = 3; c = cv2.resize(c, None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST)
        for k in (i, j):
            _, x, y, w, h = bx[k]
            cv2.rectangle(c, (int((x - w / 2) * W - x0) * z, int((y - h / 2) * H - y0) * z), (int((x + w / 2) * W - x0) * z, int((y + h / 2) * H - y0) * z), (0, 160, 0), 1)
        cv2.putText(c, f'{v[:3]} {cid[-20:]}', (3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 0, 0), 1)
        tiles.append(c)
    hh = max(t.shape[0] for t in tiles); ww = max(t.shape[1] for t in tiles)
    pad = [cv2.copyMakeBorder(t, 0, hh - t.shape[0], 0, ww - t.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles]
    while len(pad) % 5: pad.append(pad[0] * 0 + 255)
    import numpy as np
    cv2.imwrite(sys.argv[1], np.vstack([np.hstack(pad[r:r + 5]) for r in range(0, len(pad), 5)]))
