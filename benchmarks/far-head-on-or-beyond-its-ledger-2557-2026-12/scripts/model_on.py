"""2.557: apply the built rule (ledger_grid.hole_cut_by_the_next_line) to every 'space beyond' far head of a reread, on the page raster.
A MODEL of what gather would file (not_ledger is not replayed; line_y is the reader's after flank refine)."""
import json, sys, collections
import cv2
from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as LR
from tools.omr.annotate import ledger_grid as lg
plate, js, out = sys.argv[1:4]
d = json.load(open(js))['heads']
pdf = str(LR.LIB / LR.PLATES[plate]['pdf'])
pages = collections.defaultdict(list)
for s, r in d.items():
    nf = (r.get('cap') or {}).get('nf') or {}
    if r['got'][0] == 'pos' and nf.get('kind') == 'space' and nf.get('line_y') is not None:
        pages[int(s.split('/')[1])].append(s)
res = {}
for p in sorted(pages):
    g = cv2.cvtColor(render_page(pdf, p, dpi=600).rgb, cv2.COLOR_RGB2GRAY)
    for s in pages[p]:
        r = d[s]; c = r['cap']
        h = lg.hole_cut_by_the_next_line(g, tuple(c['box']), float(c['nf']['line_y']), c['sign'], c['sp'], c['rungs'])
        v = 'moves' if h['ok'] else ('both' if h['both'] else 'stays')
        res[s] = dict(v=v, off=r['got'][1], on=(r['got'][1] + int(c['sign'])) if h['ok'] else None, why=h['why'], touch=h.get('touch_px'))
json.dump(res, open(out, 'w'), default=float)
print(plate, 'space-beyond far heads', len(res), dict(collections.Counter(x['v'] for x in res.values())))
for s, x in res.items():
    if x['v'] != 'stays': print(' ', s, x)
