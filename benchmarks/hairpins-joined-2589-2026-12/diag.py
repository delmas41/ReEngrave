"""2.589: every band component of the CV hairpin reader on Brahms p1, with each test's result, in all three passes (instrumented copy of
hairpin_detection._search_bands; the reader is unchanged)."""
import json, sys, numpy as np, cv2
sys.path.insert(0, '.')
from tools.omr import hairpin_detection as H
W = '/private/tmp/claude-501/s/939606582134/scratchpad/l2589/'
ink = np.load(W + 'ink.npy'); blanked = np.load(W + 'blanked.npy'); st = json.load(open(W + 'staves.json'))
rows = st['rows']; local = {int(k): v for k, v in st['local'].items()}

def search(iso_ink, srch, reach, minw, tag):
    _n, full_lab, full_stats, _c = cv2.connectedComponentsWithStats(iso_ink, 8)
    out = []
    order = sorted(range(len(rows)), key=lambda i: rows[i]["bottom"]); ordered = [rows[i] for i in order]
    for i, s in enumerate(ordered):
        sp = float(s["spacing"]); top, bot = H._band_bounds(ordered, i)
        band = srch[top:bot, :]
        n, lab, stats, _ = cv2.connectedComponentsWithStats(band, 8)
        for k in range(1, n):
            x, y, w, h, area = stats[k]
            if w < 1.6 * sp: continue
            mask = ((lab[y:y + h, x:x + w] == k).astype(np.uint8)) * 255
            m = H.measure_component(mask, sp)
            r = dict(tag=tag, staff=s['index'], sys_st=local.get(s['index']), x=int(x), y=int(top + y), w=int(w), h=int(h), w_sp=round(w / sp, 2), band=[top, bot])
            fails = []
            if w > H.MAX_WIDTH_SPACES * sp: fails.append('too_wide')
            if w < minw * sp: fails.append('narrow')
            if m is None:
                r['fails'] = fails + ['unmeasurable']; out.append(r); continue
            r.update({k2: (round(v, 3) if isinstance(v, float) else v) for k2, v in m.items()})
            if m['open_spaces'] < H.MIN_OPEN_SPACES: fails.append('open')
            rr = H.robust_outline_rms(mask, sp); r['robust_rms'] = round(rr, 3) if rr is not None else None
            if m['outline_rms_spaces'] > H.MAX_OUTLINE_RMS_SPACES:
                if not reach and not (w > H.STRAIGHT_ARMS_MIN_W_SP * sp and H.converges(m)):
                    fails.append('outline')
                elif rr is None or rr > H.MAX_OUTLINE_RMS_SPACES:
                    fails.append('outline_robust')
            r['converges'] = H.converges(m)
            if reach and not H.converges(m): fails.append('converge')
            r['trend'] = round(H.extent_trend(mask), 2)
            if reach and r['trend'] < H.REACH_MIN_EXTENT_TREND: fails.append('trend')
            iso = H._is_isolated(full_lab, full_stats, x, top + y, w, h); r['isolated'] = iso
            if not iso: fails.append('isolated')
            r['two_arms'] = round(H.mouth_two_arms(mask, str(m['kind'])), 2)
            if r['two_arms'] < H.TWO_ARMS_MIN_SHARE: fails.append('one_stroke')
            r['fails'] = fails
            out.append(r)
    return out
sp = st['med']
allc = search(ink, blanked, False, H.MIN_WIDTH_SPACES, 'p0')
srch, iso_ink = H.reach_inks(ink, blanked, rows)
allc += search(iso_ink, srch, True, H.REACH_MIN_W_SP, 'p1')
allc += search(H.straight_runs(iso_ink, sp), H.straight_runs(srch, sp), True, H.REACH_LINE_MIN_W_SP, 'p2')
json.dump(allc, open(W + 'cands.json', 'w'), default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print(len(allc), sum(1 for c in allc if not c['fails']))
