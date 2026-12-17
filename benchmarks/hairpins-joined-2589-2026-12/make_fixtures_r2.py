"""ROADMAP 2.589 round 2: cut the REAL page ink (raw and with the detector's point marks blanked, as `gather_wedge_boxes` searches it)
around the four hairpins the reach-pass rule gains and the two false finds the same change makes on the plain pass, into
tools/omr/tests/data/hairpin_2589/<name>_{ink,blanked}.png (255 = ink) + <name>.json (staff rows in crop pixels, the find's box).
Inputs: the lane's saved pages (prep.py / prep2.py: cell-map master binary + detector boxes of a saved record)."""
import json, sys, numpy as np
from PIL import Image
sys.path.insert(0, '.')
from tools.omr import hairpin_detection as H
P = '/private/tmp/claude-501/s/939606582134/scratchpad/l2589/pages/'
OUT = 'tools/omr/tests/data/hairpin_2589/'
CASES = {  # name: (plate, page, find box x0, y0, x1, y1), what it is on the print
    'gain_brahms_p1_flute18_dim': ('brahms', 1, 3346, 4357, 3639, 4389),      # dim printed against its f, crossing the barline
    'gain_litolff_p3_horns62_dim': ('litolff', 3, 2362, 1115, 2405, 1135),   # dim between sf and p
    'gain_brahms_p5_cresc': ('brahms', 5, 2887, 1458, 3448, 1490),           # long cresc across a barline, a natural at its mouth
    'gain_brahms_p19_dim': ('brahms', 19, 1848, 2076, 2049, 2110),           # dim printed against its f, crossing the barline
    'false_brahms_p5_res_of_cresc': ('brahms', 5, 2657, 1835, 2746, 1865),   # letters 'res' of 'cresc.'
    'false_brahms_p19_accent_slur': ('brahms', 19, 4937, 1402, 5087, 1430),  # an accent glued to a slur
}
for name, (plate, page, x0, y0, x1, y1) in CASES.items():
    ink = np.load(P + '%s_%d_ink.npy' % (plate, page)); bl = np.load(P + '%s_%d_blanked.npy' % (plate, page))
    rows = sorted(json.load(open(P + '%s_%d.json' % (plate, page)))['rows'], key=lambda r: r['bottom'])
    i = max(k for k, r in enumerate(rows) if r['bottom'] < y0)
    own = rows[i]; nxt = rows[i + 1] if i + 1 < len(rows) else None; sp = own['spacing']
    X0, X1 = int(max(0, x0 - 12 * sp)), int(min(ink.shape[1], x1 + 12 * sp))
    Y0 = int(own['top'] - 1.5 * sp); Y1 = int((nxt['bottom'] if nxt else own['bottom'] + 8 * sp) + 1.5 * sp)
    keep = [dict(r, top=r['top'] - Y0, bottom=r['bottom'] - Y0) for r in (own, nxt) if r]
    Image.fromarray(ink[Y0:Y1, X0:X1]).save(OUT + name + '_ink.png'); Image.fromarray(bl[Y0:Y1, X0:X1]).save(OUT + name + '_blanked.png')
    json.dump(dict(plate=plate, page=page, origin=[X0, Y0], rows=keep, find=[x0 - X0, y0 - Y0, x1 - X0, y1 - Y0]), open(OUT + name + '.json', 'w'))
    print(name, ink[Y0:Y1, X0:X1].shape)
