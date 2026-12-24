"""ROADMAP 2.631 r8: strips cut from the page image the way q1223_silent23.py cuts them (clef and key on the left, the staff and its
neighbour on the note's side, one thin red box, label "number, page, instrument, bar"; nothing of ours drawn, no pitch printed).
usage: strips8.py SPEC.json OUT_PREFIX [per_sheet]
SPEC: [[label_number, pub, row], ...] or [[label, pub, row_lost, pub2, row_twin], ...] (pairs: lost left, twin right)."""
import json, sys
import numpy as np, cv2

L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
REC = {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}
ras, pfs = {}, {}


def raster(pub, p):
    if (pub, p) not in ras:
        ras[(pub, p)] = np.load(f"{L}/r3/ras/{pub}.p{p}.npz")["gray"]
    return ras[(pub, p)]


def facts(pub, p):
    rec = REC[p] if pub == "fs" else "br014"
    if rec not in pfs:
        pfs[rec] = json.load(open(f"{L}/pf.{rec}.json"))["pages"]
    return pfs[rec][str(p)]["staves"]


def strip(n, pub, r, half_w=11):
    p = r["page"]; g = raster(pub, p); sv = facts(pub, p)
    me = sv[f"staff/{p}/{r['sys']}/{r['staff']}"]
    st = me["staff_lines"]; sp = (st[-1] - st[0]) / 4.0; ext = me["staff_extent"]
    x0, y0, x1, y1 = [int(round(v)) for v in r["box"]]
    ya = min(st[0], y0) - 2.6 * sp; yb = max(st[-1], y1) + 2.6 * sp
    best = None
    for k, v in sv.items():
        ls = v["staff_lines"]
        if r["side"] == "above" and ls[-1] < st[0]:
            d = st[0] - ls[-1]
            if best is None or d < best[0]:
                best = (d, ls)
        if r["side"] == "below" and ls[0] > st[-1]:
            d = ls[0] - st[-1]
            if best is None or d < best[0]:
                best = (d, ls)
    if best is not None and best[0] < 16 * sp:
        if r["side"] == "above":
            ya = min(ya, best[1][0] - 1.2 * sp)
        else:
            yb = max(yb, best[1][-1] + 1.2 * sp)
    ya = max(0, int(ya)); yb = min(g.shape[0], int(yb))
    cx = (x0 + x1) // 2
    bxa = max(int(ext[0] + 11 * sp), int(cx - half_w * sp)); bxb = min(g.shape[1], int(cx + half_w * sp))
    left = cv2.cvtColor(g[ya:yb, max(0, int(ext[0] - 1.0 * sp)):int(ext[0] + 11 * sp)], cv2.COLOR_GRAY2BGR)
    bar = cv2.cvtColor(g[ya:yb, bxa:bxb], cv2.COLOR_GRAY2BGR)
    cv2.rectangle(bar, (x0 - bxa - 4, y0 - ya - 4), (x1 - bxa + 4, y1 - ya + 4), (0, 0, 255), 2)
    gap = np.full((left.shape[0], 30, 3), 255, np.uint8)
    cv2.line(gap, (15, 10), (15, gap.shape[0] - 10), (170, 170, 170), 1)
    body = np.hstack([left, gap, bar])
    lab = f"{n}  {'Brahms' if pub == 'bra' else 'Litolff'} page {p}  {r['where']}"
    head = np.full((46, body.shape[1], 3), 255, np.uint8)
    cv2.putText(head, lab, (6, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2)
    return np.vstack([head, body])


def hjoin(a, b):
    H = max(a.shape[0], b.shape[0])
    pad = lambda t: np.vstack([t, np.full((H - t.shape[0], t.shape[1], 3), 255, np.uint8)])
    return np.hstack([pad(a), np.full((H, 60, 3), 255, np.uint8), pad(b)])


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); pre = sys.argv[2]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    tiles = []
    for it in spec:
        if len(it) == 3:
            tiles.append(strip(*it))
        else:
            tiles.append(hjoin(strip(it[0], it[1], it[2]), strip(str(it[0]) + "b", it[3], it[4])))
    for i in range(0, len(tiles), per):
        grp = tiles[i:i + per]
        W = max(t.shape[1] for t in grp) + 20
        sheet = np.full((sum(t.shape[0] + 24 for t in grp) + 10, W, 3), 255, np.uint8); y = 10
        for t in grp:
            sheet[y:y + t.shape[0], 10:10 + t.shape[1]] = t; y += t.shape[0] + 24
        out = f"{pre}_{i // per + 1}.png"
        cv2.imwrite(out, sheet); print(out, sheet.shape)
