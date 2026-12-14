"""2.503 -- OUR look at candidate cells (never shown to Sean): a contact sheet with the finder's heads boxed red.
    PYTHONPATH=. python3 lookup_sheet.py OUT.png tag:imslp:page:s:st:m [...]   (cols 4)"""
import sys, os, glob
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import finder_cell as FC, scan_pages as SP
from tools.omr.staged.pipeline import prepare_pages
def main():
    out = sys.argv[1]; specs = [s.split(':') for s in sys.argv[2:]]
    tiles = []; cache = {}
    for tag, imslp, page, s, st, m in specs:
        k = (imslp, int(page))
        if k not in cache:
            cache.clear(); cache[k] = {(c.system_index, c.staff_index, c.measure_index): c for c in prepare_pages(SP.pdf_of(imslp), [int(page)], dpi=600)[0][1]}
        c = cache[k][(int(s), int(st), int(m))]
        r = FC.find_cell(c)
        im = cv2.cvtColor(c.image, cv2.COLOR_RGB2BGR).copy()
        for h in r['heads']:
            cv2.rectangle(im, (int(h['x0']), int(h['y0'])), (int(h['x1']), int(h['y1'])), (0, 0, 255), 4)
        im = cv2.resize(im, (480, int(480 * im.shape[0] / im.shape[1])))
        cv2.putText(im, f'{tag}{page}.{s}.{st}.{m}', (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
        tiles.append(im)
    h = max(t.shape[0] for t in tiles); cols = 4
    tiles = [cv2.copyMakeBorder(t, 0, h - t.shape[0], 0, 6, cv2.BORDER_CONSTANT, value=(200, 200, 200)) for t in tiles]
    while len(tiles) % cols: tiles.append(np.full_like(tiles[0], 255))
    rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
    cv2.imwrite(out, np.vstack(rows))
main()
