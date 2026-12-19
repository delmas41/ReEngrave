import pickle, numpy as np, cv2, json, sys
G = pickle.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/r2602/geo.pkl', 'rb'))
_B = {}
def binimg(plate, page):
    if (plate, page) not in _B:
        _B[(plate, page)] = np.load(f'/private/tmp/claude-501/s/939606582134/scratchpad/probe-F2/bin_{plate}_{page}.npy', mmap_mode='r')
    return _B[(plate, page)]
def cell_crop(plate, page, system, staff, cell, padx=40, pady=10, ncell=1, box=None, scale=None):
    c0 = G[(plate, page)]['cells'].get((system, staff, cell))
    c1 = G[(plate, page)]['cells'].get((system, staff, cell + ncell - 1)) or c0
    if not c0: return None
    x0, y0, x1, y1 = c0[0] - padx, c0[1] - pady, c1[2] + padx, c0[3] + pady
    b = binimg(plate, page)
    H, W = b.shape
    x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(H, int(y1))
    im = np.where(b[y0:y1, x0:x1], 0, 255).astype(np.uint8)
    im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    if box is not None:
        bx = [int(box[0] - x0), int(box[1] - y0), int(box[2] - x0), int(box[3] - y0)]
        cv2.rectangle(im, (bx[0], bx[1]), (bx[2], bx[3]), (0, 0, 220), 2)
    if scale is None:
        scale = 1.0 if plate == 'litolff' else 0.6
    if scale != 1.0:
        im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return im
def label(im, text):
    pad = np.full((22, im.shape[1], 3), 255, np.uint8)
    cv2.putText(pad, text[:120], (2, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (160, 0, 0), 1)
    return np.vstack([pad, im])
def stack(ims, maxw=1800):
    ims = [i[:, :maxw] for i in ims if i is not None]
    W = max(i.shape[1] for i in ims)
    ims = [np.pad(i, ((0, 6), (0, W - i.shape[1]), (0, 0)), constant_values=255) for i in ims]
    return np.vstack(ims)
