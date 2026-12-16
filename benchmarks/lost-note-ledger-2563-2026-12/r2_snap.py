"""ROADMAP 2.563 r2 part C (replay, reader level, nothing under tools/ changed). His snap idea: replace the reader's box with a
standard head window (1.0 space tall, 1.18 wide: SMuFL noteheadBlack) centred on the head's own ink, and ask the readers that read the
box again:
  (1) the position reader -- an in-staff head's step is its box centre against its staff's lines (page-facts: "a hollow head's position
      is its box centre"); computed here from the staff's own five lines, box centre vs snapped centre, each against the truth step;
  (2) the size gate a head box must pass to stand as one head (`box_kind.head_box_misfit`, ROADMAP 2.245, called as is);
  (3) the existing re-centre reader's own gate (`gather.RECENTRE_BOX_SIZE_GATE`, 2.39b): would it have looked at this box at all.
Lost = not written anywhere in its bar (the 25 note boxes); read = written right (all 1,349, and the seeded 150)."""
import json, pickle, random, sys, pathlib
sys.path.insert(0, '.')
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.staged.box_kind import head_box_misfit
from tools.omr.staged.gather import RECENTRE_BOX_SIZE_GATE
from tools.omr.staged.geometry import STANDARD_HEAD_WIDTH_SPACES, STANDARD_HEAD_HEIGHT_SPACES
from ledger import PLATES, Page, ink_of, head_core
import numpy as np


def local_lines(ink, lines, x):
    """the staff's five lines at the head's own x: the row of most ink within 3 px of each line, over 40 px around x (page-facts:
    measure against the staff locally)"""
    out = []
    x0, x1 = max(0, int(x) - 20), int(x) + 20
    for y in lines:
        best, by = -1, int(y)
        for dy in range(-3, 4):
            c = ink[int(y) + dy, x0:x1].sum()
            if c > best:
                best, by = c, int(y) + dy
        out.append(by)
    return out


def own_centre(ink2, b, u):
    """the head's own ink, found WITHOUT the truth: one head's band at the box's centre, the column run nearest the box's centre,
    and the centre of mass of the ink inside it"""
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    core = head_core(ink2, b, cy, cx, u)
    if not core:
        return None
    x0, y0, x1, y1 = [int(v) for v in core]
    sub = ink2[y0:y1 + 1, x0:x1 + 1]
    if sub.sum() == 0:
        return None
    ys, xs = np.nonzero(sub)
    return x0 + xs.mean(), y0 + ys.mean()
D = json.load(open('ledger.json'))
pages = {}
def P_(plate, page):
    if (plate, page) not in pages:
        pages[(plate, page)] = Page(pickle.load(open(PLATES[plate]['x'], 'rb')), page)
    return pages[(plate, page)]
rows = []
for grp in ('lost', 'read'):
    for r in D[grp]:
        if r['kind'] != 'note' or not r.get('box') or not r.get('ink_box') or (grp == 'lost' and r.get('written_elsewhere')):
            continue
        P = P_(r['plate'], r['page'])
        L = P.lines.get((r['system'], r['staff']))
        if not L:
            continue
        b = r['box']['page_box']
        ink, ink2 = ink_of(r['plate'], r['page'], P)
        L = local_lines(ink, L, (b[0] + b[2]) / 2)
        step = (L[-1] - L[0]) / 8.0
        u = step * 2
        oc = own_centre(ink2, b, u)
        if oc is None:
            continue
        cyb, cye = (b[1] + b[3]) / 2, oc[1]
        pb, pe = (cyb - L[0]) / step, (cye - L[0]) / step
        t = r['pos_expected']
        snapped_w, snapped_h = STANDARD_HEAD_WIDTH_SPACES, STANDARD_HEAD_HEIGHT_SPACES
        w, h = (b[2] - b[0]) / u, (b[3] - b[1]) / u
        rows.append(dict(group=grp, id=r['id'], plate=r['plate'], cls=r['box']['cls'], truth=t, reader=r['box'].get('pos'),
                         box_right=round(pb) == t, snap_right=round(pe) == t,
                         reader_right=(r['box'].get('pos') is not None and round(r['box']['pos']) == t),
                         misfit_box=bool(head_box_misfit(r['box']['cls'], w, h)), misfit_snap=bool(head_box_misfit(r['box']['cls'], snapped_w, snapped_h)),
                         recentre_looks=(w / STANDARD_HEAD_WIDTH_SPACES < RECENTRE_BOX_SIZE_GATE or h / STANDARD_HEAD_HEIGHT_SPACES < RECENTRE_BOX_SIZE_GATE),
                         w=w, h=h, in_staff=-1 <= t <= 9))
random.seed(2563)
read_all = [r for r in rows if r['group'] == 'read']
seed150 = set(id(r) for r in random.sample(read_all, 150))
out = ['standard window %.2f x %.2f spaces; re-centre gate %.2f of it' % (STANDARD_HEAD_WIDTH_SPACES, STANDARD_HEAD_HEIGHT_SPACES, RECENTRE_BOX_SIZE_GATE)]
for name, sel in (('lost', [r for r in rows if r['group'] == 'lost']), ('read right, all', read_all),
                  ('read right, seeded 150', [r for r in read_all if id(r) in seed150])):
    n = len(sel)
    c = lambda f: sum(1 for r in sel if f(r))
    out.append('%s (n %d): step from box centre right %d; from snapped centre right %d; box right->snap wrong %d; box wrong->snap right %d; '
               'size gate refuses box %d, refuses snapped %d; re-centre reader would look %d' % (
                   name, n, c(lambda r: r['box_right']), c(lambda r: r['snap_right']), c(lambda r: r['box_right'] and not r['snap_right']),
                   c(lambda r: not r['box_right'] and r['snap_right']), c(lambda r: r['misfit_box']), c(lambda r: r['misfit_snap']),
                   c(lambda r: r['recentre_looks'])))
out.append('lost one by one: id, class, truth step, reader step, box-centre step right?, snapped right?, size gate box/snap')
for r in sorted([r for r in rows if r['group'] == 'lost'], key=lambda r: r['id']):
    out.append('  %-28s %-20s t %+d reader %s box %s snap %s gate %s/%s' % (r['id'], r['cls'], r['truth'], r['reader'], r['box_right'], r['snap_right'],
                                                                  r['misfit_box'], r['misfit_snap']))
print('\n'.join(out))
open('r2_snap.txt', 'w').write('\n'.join(out) + '\n')
