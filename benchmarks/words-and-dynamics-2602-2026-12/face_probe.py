"""2.602 r1 way (b): can a dynamic's bold face be told from a word letter's face by its own ink? Stroke thickness = 2 x the median distance-transform
value on the ink's skeleton ridge inside the detector box, in staff spaces. R = letters of dynamics he has and we wrote right; W = boxes over letters of
printed words that we wrote as dynamics (the extras looked at on crops: Litolff p8 sempre piu, p9 pizz., Brahms p1 espr./dim., p4 cresc.)."""
import sys, json, numpy as np, cv2, collections
sys.path.insert(0, '.')
from crop import binimg
d = json.load(open('joined.json'))
WORDCELLS = {('litolff', 8, 'Flute bar 218'), ('litolff', 8, 'Oboe bar 217'), ('litolff', 8, 'Oboe bar 218'), ('litolff', 8, 'Clarinet bar 218'),
             ('litolff', 8, 'Bassoon bar 218'), ('litolff', 8, 'Viola bar 218'), ('litolff', 8, 'Viola bar 219'), ('litolff', 8, 'Cello bar 218'),
             ('litolff', 8, 'Cello bar 219'), ('litolff', 9, 'Violin bar 254'), ('brahms', 1, 'Violin bar 11'), ('brahms', 1, 'Viola bar 11'),
             ('brahms', 1, 'Flute bar 19'), ('brahms', 4, 'Contrabass bar 72')}
def thick(plate, page, bb, sp):
    b = binimg(plate, page)
    x0, y0, x1, y1 = [int(round(v)) for v in bb]
    m = np.ascontiguousarray(b[max(0, y0):y1, max(0, x0):x1]).astype(np.uint8)
    if m.sum() < 10: return None
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 3)
    ridge = dt[(dt >= cv2.dilate(dt, np.ones((3, 3))) - 1e-6) & (m > 0)]
    return 2 * float(np.median(ridge)) / sp
out = collections.defaultdict(list)
for i in d:
    if i['kind'] != 'mark:dynamic': continue
    key = (i['plate'], i['page'], i['where'])
    sp = None
    for v in i['lean']['dynamic_letter']:
        sp = (v.get('detail') or {}).get('staff_spacing_px') or sp
    if not sp: continue
    if i['verdict'] == 'right' and len(i['truth']) <= 2:
        for v in i['lean']['dynamic_letter']:
            bb = (v.get('detail') or {}).get('bbox_page_px')
            t = bb and thick(i['plate'], i['page'], bb, sp)
            if t: out[(i['plate'], 'R right dynamic letter')].append(t)
    elif key in WORDCELLS and (i['sub'].startswith('extra') or 'unnamed' in i['sub']):
        for b in i['det_dynamic']:
            t = thick(i['plate'], i['page'], b['bbox'], sp)
            if t: out[(i['plate'], 'W letter of a word')].append(t)
for k, v in sorted(out.items()):
    v = np.array(v); print(k, len(v), 'median %.3f  p10 %.3f  p90 %.3f' % (np.median(v), np.percentile(v, 10), np.percentile(v, 90)))
json.dump({'%s|%s' % k: v for k, v in out.items()}, open('face_probe.json', 'w'))
