"""L2631 r7 -- Sean's guess (2026-12-23, told the finder cannot tell on 244 | 34 right far notes): "My guess is that a good amount
of those far notes that it can't tell might be notes in different staffs."  Tested by INK, read-only, every far head with a box:

(a) WHOSE LADDER REACHES THE HEAD. From each staff's outer line facing the head (its own staff, and the neighbouring staff across
    the gap), walk out rung by rung: a rung is a thin stroke (no thicker than two of this staff's lines) running at least as wide as (0.9 of) this
    page's head, in the head's own columns, standing about one of this staff's spaces (measured at this staff) beyond the last.
    The ladder reaches the head when the head stands on, or in the space next to, its last rung (or next to the staff itself).
    -> own only / neighbour only / both / neither.
(b) THE OTHER STAFF'S INK IN THE FINDER'S COLUMN. In the head's columns, from its own staff's outer line to one space beyond the
    head, any ink that is not a rung and not a stem (a vertical run taller than two heads), lying on the NEIGHBOURING staff's half
    of the gap (nearer the neighbour's outer line than its own). A proxy for "the other staff's ink stands in the way": it names
    where ink is, not whose it is.
usage: own7.py fs|bra ROWS.json OUT.json"""
import json, sys, os, collections
import numpy as np
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
sys.path.insert(0, f"{L}/r2")
from inklib import vrun
PL, fn, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
rows = [r for r in json.load(open(fn)) if r.get("box") and r.get("m") and "hl" in r["m"]]


def neighbour(p, sy, sf, side):
    S = pf[PF[p]]["pages"][str(p)]["staves"]
    keys = sorted((tuple(int(x) for x in k.split("/")[2:4]), k) for k in S if k.startswith(f"staff/{p}/"))
    order = [k for _, k in keys]
    me = f"staff/{p}/{sy}/{sf}"
    if me not in order: return None
    i = order.index(me) + (-1 if side == "above" else 1)
    return S[order[i]] if 0 <= i < len(order) else None


def rungs(B, x0, x1, ya, yb, wmin, tmax):
    """rows between ya and yb (ya<yb) where the head's columns hold a thin horizontal stroke wider than a head -> list of rung centres"""
    ya, yb = max(0, int(ya)), min(B.shape[0] - 1, int(yb)); x0, x1 = max(0, int(x0)), min(B.shape[1] - 1, int(x1))
    good = []
    for y in range(ya, yb + 1):
        row = B[y, x0:x1 + 1]
        if not row.any(): good.append(False); continue
        # longest run
        best = 0; s = None; bs = None
        for i, v in enumerate(row):
            if v and s is None: s = i
            if (not v or i == len(row) - 1) and s is not None:
                e = i if v else i - 1
                if e - s + 1 > best: best, bs = e - s + 1, (s, e)
                s = None
        if best < wmin: good.append(False); continue
        # thin where it runs outside the head's middle: test its two ends
        a, b = bs[0] + x0, bs[1] + x0
        th = [vrun(B, y, xx)[0] for xx in (a + 2, b - 2)]
        good.append(min(th) <= tmax)
    out = []; s = None
    for i, g in enumerate(good + [False]):
        if g and s is None: s = i
        if not g and s is not None: out.append(ya + (s + i - 1) / 2.0); s = None
    return out


def ladder(R, start, toward, sp, yhead):
    """walk from the staff's outer line `start` toward the head, rung by rung (each 0.6-1.4 of a space beyond the last);
    -> True if the head stands on or next to the ladder's last step"""
    d = 1 if toward > start else -1
    cur = start
    Rs = sorted(R, key=lambda y: d * (y - start))
    while True:
        nxt = [y for y in Rs if 0.6 * sp <= d * (y - cur) <= 1.4 * sp]
        if not nxt or d * (nxt[0] - yhead) > 0.75 * sp: break
        cur = nxt[0]
    return abs(yhead - cur) <= 1.1 * sp, cur


WMIN = float(os.environ.get("WMIN", "0.9"))
out = []
for p in sorted(set(r["page"] for r in rows)):
    z = np.load(f"{L}/r3/ras/{PL}.p{p}.npz"); shp = tuple(z["shape"])
    B = np.unpackbits(z["bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
    for r in rows:
        if r["page"] != p: continue
        m = r["m"]; sp, H, W, lt = m["sp"], m["H"], m["W"], m["lt"]
        own = pf[PF[p]]["pages"][str(p)]["staves"].get(f"staff/{p}/{r['sys']}/{r['staff']}")
        nb = neighbour(p, r["sys"], r["staff"], r["side"])
        yh = (r["box"][1] + r["box"][3]) / 2.0          # where to look (box); the rungs and the ink are read
        hl, hr = m["hl"], m["hr"]
        oL = own["staff_lines"][0] if r["side"] == "above" else own["staff_lines"][-1]
        res = dict(page=p, where=r["where"], his=r["his"], lab=r["lab"], ok=bool(r["f"].get("ok")), why=r["f"].get("why"), box=r["box"])
        if nb is None:
            res.update(cls="no_neighbour"); out.append(res); continue
        nL = nb["staff_lines"][-1] if r["side"] == "above" else nb["staff_lines"][0]
        nsp = (nb["staff_lines"][-1] - nb["staff_lines"][0]) / 4.0
        ya, yb = sorted((oL, nL))
        x0, x1 = hl - 0.6 * W, hr + 0.6 * W
        R = rungs(B, x0, x1, ya + lt, yb - lt, WMIN * W, 2 * lt + 1)
        o_ok, o_end = ladder(R, oL, yh, sp, yh)
        n_ok, n_end = ladder(R, nL, yh, nsp, yh)
        cls = {(True, False): "own_only", (False, True): "neighbour_only", (True, True): "both", (False, False): "neither"}[(o_ok, n_ok)]
        # (b) ink in the finder's column on the neighbour's half of the gap
        mid = (oL + nL) / 2.0
        d = -1 if r["side"] == "above" else 1
        far = yh + d * (H / 2 + sp)                     # one space beyond the head
        lo, hi = sorted((oL, far))
        rr = set(int(round(y)) for y in R)
        cnt = 0
        for y in range(int(lo), int(hi) + 1):
            if (y - mid) * (nL - mid) <= 0: continue   # own half
            if any(abs(y - q) <= lt for q in rr): continue
            for x in range(int(hl), int(hr) + 1):
                if B[y, x] and vrun(B, y, x)[0] <= 2 * H: cnt += 1
        # (b2) the finder's own window: its columns (the head's, and one head's width either side) and rows (from the staff to three
        # spaces past the head, finder6.FAR); ink on the neighbour's half that is not a rung, not a stem, not the neighbour's five lines
        far2 = yh + d * (H / 2 + 3.0 * sp)
        reach = bool((far2 - nL) * d > 0)
        nlines = nb["staff_lines"]
        lo2, hi2 = sorted((oL, far2)); cnt2 = 0
        X2 = range(max(0, int(hl - W)), min(B.shape[1], int(hr + W) + 1))
        for y in range(max(0, int(lo2)), min(B.shape[0], int(hi2) + 1)):
            if (y - mid) * (nL - mid) <= 0: continue
            if any(abs(y - q) <= lt for q in rr): continue
            if any(abs(y - q) <= 1.5 * lt for q in nlines): continue
            if (y - nlines[0]) * (y - nlines[-1]) < 0: continue      # inside the neighbour staff: its own notes, not the gap
            for x in X2:
                if B[y, x] and vrun(B, y, x)[0] <= 2 * H: cnt2 += 1
        res.update(win_reaches_nb=reach, nb_ink2=cnt2)
        res.update(cls=cls, gap_sp=round(abs(nL - oL) / sp, 2), head_to_nb_sp=round(abs(nL - yh) / sp, 2), head_to_own_sp=round(abs(oL - yh) / sp, 2),
                   nb_ink=cnt, nb_ink_share=round(cnt / max(1.0, (hr - hl) * sp), 3), beyond_mid=bool((yh - mid) * (nL - mid) > 0), n_rungs=len(R))
        out.append(res)
    del B, z
    print(p, len(out), file=sys.stderr, flush=True)
json.dump(out, open(OUT, "w"))
