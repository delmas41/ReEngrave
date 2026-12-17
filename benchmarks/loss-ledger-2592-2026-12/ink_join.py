"""2.592 likeness L1 from the INK, for marks other than notes (2.563 measured notes: does not hold). For every row -- lost or right --
that has a box of its own kind in its window (the lost: the detector's or a reader's box; the right: the box of its kind there), the
ink pieces inside the box (staff lines out) are followed outside it: JOINED when more than 0.3 square spaces of those pieces lie
beyond a 0.3-space margin round the box (a mark whose ink runs into another mark). Rows with no box are counted, not measured.
    python3 ink_join.py ledger.json   -> adds ink_join to ledger.json rows, prints the table"""
import json, sys, collections
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, __file__.rsplit("/", 1)[0])
SCR = "/private/tmp/claude-501/s/939606582134/scratchpad/"
_INK = {}


def ink2(plate, page):
    k = (plate, page)
    if k not in _INK:
        a = np.load(SCR + "rgb_%s_%d.npy" % (plate, page))
        g = a.mean(axis=2) if a.ndim == 3 else a
        ink = g < 140
        # staff lines out: thin horizontal runs, rows where most of the width is ink
        rows = ink.mean(axis=1) > 0.35
        out = ink.copy()
        for y in np.nonzero(rows)[0]:
            above = ink[max(0, y - 3)] if y >= 3 else np.zeros_like(ink[0])
            below = ink[min(ink.shape[0] - 1, y + 3)]
            out[y] &= (above & below)
        _INK[k] = out
    return _INK[k]


def joined(plate, page, box, u):
    I = ink2(plate, page)
    H, W = I.shape
    m = int(4 * u)
    x0, y0 = max(0, int(box[0]) - m), max(0, int(box[1]) - m)
    x1, y1 = min(W, int(box[2]) + m), min(H, int(box[3]) + m)
    reg = I[y0:y1, x0:x1]
    lab, n = ndi.label(reg, structure=np.ones((3, 3)))
    bx0, by0, bx1, by1 = int(box[0]) - x0, int(box[1]) - y0, int(box[2]) - x0, int(box[3]) - y0
    ids = set(np.unique(lab[max(0, by0):by1, max(0, bx0):bx1])) - {0}
    if not ids:
        return None
    own = np.isin(lab, list(ids))
    p = int(0.3 * u)
    core = np.zeros_like(own)
    core[max(0, by0 - p):by1 + p, max(0, bx0 - p):bx1 + p] = True
    return float((own & ~core).sum()) / (u * u)


def main(path):
    d = json.load(open(path))
    res = collections.defaultdict(lambda: [[0, 0, 0], [0, 0, 0]])   # kind -> [lost: joined, measured, no box], [right: ...]
    for side, rows in ((0, [r for r in d["lost"] if r["reason"] not in ("lost_with_its_note", "truth_slip")]), (1, d["right"])):
        for r in rows:
            k = r["kind"]
            if k == "note" or not r.get("window"):
                continue
            b = None
            if r.get("own_boxes"):
                b = r["own_boxes"][0]["box"]
            elif r.get("readers"):
                b = r["readers"][0]["box"]
            kk = k if k in ("rest", "dynamic", "word", "hairpin", "slur", "tie", "staccato") else "other"
            if b is None:
                res[kk][side][2] += 1
                continue
            j = joined(r["plate"], r["page"], b, r["u"])
            if j is None:
                res[kk][side][2] += 1
                continue
            r["ink_join_sp2"] = round(j, 2)
            res[kk][side][1] += 1
            if j > 0.3:
                res[kk][side][0] += 1
    json.dump(d, open(path, "w"), default=str)
    tot = [[0, 0, 0], [0, 0, 0]]
    print("L1-ink: its own ink runs into another mark (beyond 0.3 sp of its box)   lost joined/measured (no box) | right joined/measured (no box)")
    for k, (a, b) in sorted(res.items()):
        print("  %-9s %3d/%-3d %3s (%d)   |  %4d/%-4d %3s (%d)" % (k, a[0], a[1], "%d%%" % (100 * a[0] / a[1]) if a[1] else "-", a[2],
                                                               b[0], b[1], "%d%%" % (100 * b[0] / b[1]) if b[1] else "-", b[2]))
        for s in (0, 1):
            for i in range(3):
                tot[s][i] += (a, b)[s][i]
    print("  %-9s %3d/%-3d %3s (%d)   |  %4d/%-4d %3s (%d)" % ("all", tot[0][0], tot[0][1], "%d%%" % (100 * tot[0][0] / max(1, tot[0][1])), tot[0][2],
                                                           tot[1][0], tot[1][1], "%d%%" % (100 * tot[1][0] / max(1, tot[1][1])), tot[1][2]))


if __name__ == "__main__":
    main(sys.argv[1])
