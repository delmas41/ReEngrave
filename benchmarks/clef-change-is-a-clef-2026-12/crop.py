"""crop.py plate page sys staff x0 x1 out.png [glyph ids to box...] -- a staff strip of the print; thin boxes only on the named heads."""
import sys, json, collections
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a7cab08865c0b69d7')
import cv2
from tools.omr.preprocessing import render_page
from segcrops_lib import PDF, CFG
plate, pg, s, st, x0, x1, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
sym = json.load(open(CFG[plate]['sym']))
hs = [h for h in sym['hosts'] if h['rg'].split('/')[1:4] == [str(pg), str(s), str(st)]]
ys = sorted(y for h in hs for y in (h['box'][1], h['box'][3])); cy = int(ys[len(ys)//2])
im = render_page(PDF[plate], pg).rgb
c = im[max(0, cy-170):cy+170, max(0, x0):x1].copy()
for h in hs:
    if h['rg'] in sys.argv[8:] or 'all' in sys.argv[8:]:
        b = h['box']; cv2.rectangle(c, (int(b[0])-max(0,x0), int(b[1])-max(0,cy-170)), (int(b[2])-max(0,x0), int(b[3])-max(0,cy-170)), (235,111,31), 1)
f = float(sys.argv[9]) if False else 1.0
cv2.imwrite(out, cv2.cvtColor(c, cv2.COLOR_RGB2BGR))
for h in sorted(hs, key=lambda h: h['cx']):
    if x0 <= h['cx'] <= x1: print(h['rg'], h['kind'], h.get('pitch'), int(h['cx']), 'm', h['measure'], 'blue' if h.get('blue') else '')
