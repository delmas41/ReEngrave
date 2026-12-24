"""L2631 r4 STEP A -- the head count alone, outside the pipeline. Read-only.

How many heads are in the ink at this stem, read the way a musician does: how many of THIS PAGE'S heads fit along the stem in
this ink. Heads a third apart on one stem touch, one above the other on one side of it (page-facts section 3, Sean 12-23), so n
heads take one head's height plus (n - 1) line-spacings. The mass is the head's own ink in its own columns (the stem set aside),
followed along the stem through every row that has ink in those columns, so a line the stack touches at either end is in it;
paper ends it.

This file only MEASURES (per case): the mass's rows, its height in this page's line spacings past one head, the line rows in it,
whether it runs into the staff, the holes / narrowings round 3 read, and his number of notes at the stem (his notes at the same
staff, bar and beat chained to his note by thirds). The decision (with its 'cannot tell' band) is c4dec.py.
usage: nice python3 c4.py fs|bra"""
import json, sys, os, re, collections
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r2")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r3")
import numpy as np
import finder as F1
import finder2 as F2
import s3helper

L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
R = os.path.expanduser("~/Desktop/ReEngrave-measure-raw-1223/report")
PL = sys.argv[1]
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"}, "nov": {4: "nov", 5: "nov"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
rows = json.load(open(f"{L}/r3/run.{PL}.fin.json"))     # round 3's cases with its finder's reading (holes, narrowings) kept
ST = "CDEFGAB"


def dia(s):
    m = re.fullmatch(r"([A-G])([#bnx]*)(-?\d)", s or "")
    return int(m.group(3)) * 7 + ST.index(m.group(1)) if m else None


ev = collections.defaultdict(set)
for p in (sorted(set(r["page"] for r in rows)) if PL != "nov" else []):
    sc = R + (f"/truth/score.new.p{p}.json" if PL == "fs" else f"/brahms/truth/score.new.p{p}.json")
    for it in json.load(open(sc))["items"]:
        if it["kind"] == "pitch" and dia(it["truth"]) is not None:
            ev[(p, it["system"], it["staff"], it["cell"], it["t"])].add(dia(it["truth"]))


def his_chain(r):
    """his notes at this staff, bar and beat chained to his note by thirds; also any a second from the chain (other side of the
    stem) and the number of his notes at the beat"""
    s = ev.get((r["page"], r["sys"], r["staff"], r["cell"], r["t"]))
    d0 = dia(r["his"])
    if not s or d0 is None: return None
    ch = {d0}
    for step in (2, -2):
        d = d0 + step
        while d in s: ch.add(d); d += step
    c34 = {d0}; grow = True
    while grow:
        grow = False
        for d in s:
            if d not in c34 and any(abs(d - c) in (2, 3) for c in c34): c34.add(d); grow = True
    sec = sorted(d for d in s if d not in ch and any(abs(d - c) == 1 for c in ch))
    top = r["clef_used"]
    qf = (lambda d: d - top) if r["side"] == "above" else (lambda d: (top - d) - 8)
    return dict(n34=len(c34), names34=[ST[d % 7] + str(d // 7) for d in sorted(c34, reverse=True)], n=len(ch), qs=sorted(qf(d) for d in ch), seconds=len(sec), at_beat=len(s), names=[ST[d % 7] + str(d // 7) for d in sorted(ch, reverse=True)])


def measure(B, r, st, sz):
    """the heads' CORES: the ink in the head's own columns with its white holes filled (a hollow ring becomes a solid oval; a hole a
    line cuts in two is two closed halves, both filled) and every stroke thinner than this page's thickest line taken away (an
    erosion by a disk one line-pair wide: staff and ledger lines, stems, slurs, ties go; head ovals stay, smaller by the disk).
    The stack = the cores along the stem from ours outward and inward while the paper between two cores is less than half a space
    (two heads a third apart; a fourth stands clear). Its span against one head's core gives the count."""
    import cv2
    x0, y0, x1, y1 = r["box"]
    lines = st["staff_lines"]
    sp0 = (lines[-1] - lines[0]) / 4.0
    lt = sz["lt"]
    Hk = sz["Hh"] if r["kind"] == "hollow" else sz["Hb"]
    Wk = sz["Wh"] if r["kind"] == "hollow" else sz["Wb"]
    cx = (x0 + x1) / 2.0; cy = (y0 + y1) / 2.0
    ys, _ = F2.local_staff(B, lines, cx, sp0, (x0, x1), lt)
    sp = (ys[-1] - ys[0]) / 4.0
    H = Hk * sp; W = Wk * sp
    hl, hr, stem, why = F1.head_edges(B, r["box"], W, H, sp)
    out = dict(sp=sp, H=H, W=W, lt=lt, ys=ys)
    if why: out["why"] = why; return out
    D = int(2 * lt + 1)
    WIN = float(os.environ.get("WIN", "0.2"))
    if D % 2 == 0: D += 1
    ya = int(min(y0, ys[0]) - 4 * sp); yb = int(max(y1, ys[-1]) + 4 * sp)
    ya = max(0, ya); yb = min(B.shape[0], yb)
    if r["kind"] != "hollow": WIN = 0.0
    xa = max(0, int(np.floor(hl - WIN * W)) - 1); xb = min(B.shape[1], int(np.ceil(hr + WIN * W)) + 2)
    sub = B[ya:yb, xa:xb].astype(np.uint8)
    # fill closed white holes no bigger than a head
    wht = (1 - sub).astype(np.uint8)
    n, lab, stt, _ = cv2.connectedComponentsWithStats(wht, connectivity=4)
    fill = sub.copy()
    for i in range(1, n):
        x, y, w, h, a = stt[i]
        if x == 0 or y == 0 or x + w >= wht.shape[1] or y + h >= wht.shape[0]: continue
        if r["kind"] == "hollow" and a <= 0.8 * W * H: fill[lab == i] = 1
    # every head is read by its outline: in each row, the ink from its left edge to its right edge (a hollow ring, worn open, cut by
    # a line, or closed by the stem itself, becomes a solid oval; a black head is already one)
    raw = fill.copy()
    for yy in (range(fill.shape[0]) if r["kind"] == "hollow" else []):
        idx = np.where(fill[yy])[0]
        if len(idx) >= 2: fill[yy, idx[0]:idx[-1] + 1] = 1
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (D, D))
    core = cv2.erode(fill, k, borderType=cv2.BORDER_CONSTANT, borderValue=0)
    nc, lc, sc, cc = cv2.connectedComponentsWithStats(core, connectivity=8)
    cores = []
    for i in range(1, nc):
        x, y, w, h, a = sc[i]
        gx0, gx1 = x + xa, x + w - 1 + xa
        ov = min(gx1, hr) - max(gx0, hl) + 1
        if ov < 0.3 * min(w, hr - hl + 1): continue           # a core in the head's own columns
        if h < (H - D + 1) - float(os.environ.get("CMIN", "0.5")) * sp: continue   # a crumb where thick strokes cross: smaller than any head
        cores.append(dict(y0=int(y + ya), y1=int(y + h - 1 + ya), x0=int(gx0), x1=int(gx1), a=int(a)))
    out.update(hl=hl, hr=hr, D=D, ncores=len(cores))
    if not cores: out["why"] = "no_head_core"; return out
    cores.sort(key=lambda c: c["y0"])
    # ours: the core at the box middle, else the nearest within half a head
    def dist(c):
        return 0 if c["y0"] <= cy <= c["y1"] else min(abs(cy - c["y0"]), abs(cy - c["y1"]))
    i0 = min(range(len(cores)), key=lambda i: dist(cores[i]))
    if dist(cores[i0]) > 0.5 * H: out["why"] = "no_head_core_at_the_box"; return out
    near = set()
    for s_ in stem: near.update(range(s_ - 2, s_ + 3))
    hcols = np.array([x for x in range(int(np.floor(hl)), int(np.ceil(hr)) + 1) if x not in near and 0 <= x < B.shape[1]])
    def touch_rows(ya_, yb_):
        """paper rows between two cores in the head's own columns (the stem set aside), counted in the page's raw ink;
        and the same with the stem's columns kept (heads that meet only at their stem)"""
        rr = range(ya_ + 1, yb_)
        p1 = sum(1 for y in rr if not B[y, hcols].any())
        allc = np.arange(int(np.floor(hl)) - 3, int(np.ceil(hr)) + 4)
        allc = allc[(allc >= 0) & (allc < B.shape[1])]
        p2 = sum(1 for y in rr if not B[y, allc].any())
        return [p1, p2]
    c_ = cores[i0]
    reg_f = fill[c_["y0"] - ya - D // 2:c_["y1"] - ya + D // 2 + 1, max(0, c_["x0"] - xa - D // 2):c_["x1"] - xa + D // 2 + 1]
    reg_r = raw[c_["y0"] - ya - D // 2:c_["y1"] - ya + D // 2 + 1, max(0, c_["x0"] - xa - D // 2):c_["x1"] - xa + D // 2 + 1]
    out["hole_share"] = float(1 - reg_r.sum() / max(1, reg_f.sum()))
    GAP = float(os.environ.get("GAP", "0.5")) * sp
    a_ = b_ = i0
    gaps = []
    while a_ - 1 >= 0 and cores[a_]["y0"] - cores[a_ - 1]["y1"] - 1 < GAP: gaps.append(cores[a_]["y0"] - cores[a_ - 1]["y1"] - 1); a_ -= 1
    while b_ + 1 < len(cores) and cores[b_ + 1]["y0"] - cores[b_]["y1"] - 1 < GAP: gaps.append(cores[b_ + 1]["y0"] - cores[b_]["y1"] - 1); b_ += 1
    # the next core beyond the stack each way (for the both-sides look at the half-space cut)
    nxt = []
    if a_ - 1 >= 0: nxt.append(cores[a_]["y0"] - cores[a_ - 1]["y1"] - 1)
    if b_ + 1 < len(cores): nxt.append(cores[b_ + 1]["y0"] - cores[b_]["y1"] - 1)
    s0, s1 = cores[a_]["y0"], cores[b_]["y1"]
    span = s1 - s0 + 1
    h1 = H - D + 1                       # one of this page's heads, its core
    hts = [c["y1"] - c["y0"] + 1 for c in cores[a_:b_ + 1]]
    if r["side"] == "above":
        into = s1 > ys[0] + lt
    else:
        into = s0 < ys[-1] - lt
    out.update(ya=int(s0 - (D // 2)), yb=int(s1 + (D // 2)), span=span, h1=h1, x=(span - h1) / sp, nstack=b_ - a_ + 1,
               core_h=[(h - h1) / sp for h in hts], gaps=gaps, next_gap=nxt, into_staff=bool(into),
               cw=[(c["x1"] - c["x0"] + 1 + D - 1) / W for c in cores[a_:b_ + 1]],
               cores=[[c["y0"], c["y1"], c["x0"], c["x1"]] for c in cores], i0=i0,
               touch=[touch_rows(cores[j]["y1"], cores[j + 1]["y0"]) for j in range(len(cores) - 1)])
    return out


out = []
for p in sorted(set(r["page"] for r in rows)):
    z = np.load(f"{L}/r3/ras/{PL}.p{p}.npz"); shp = tuple(z["shape"])
    B = np.unpackbits(z["bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
    d = pf[PF[p]]; sz0 = s3helper.sizes(d, p)
    for r in rows:
        if r["page"] != p or not r.get("box"): continue
        st = d["pages"][str(p)]["staves"].get(f"staff/{p}/{r['sys']}/{r['staff']}")
        if not st: continue
        try:
            m = measure(B, r, st, sz0)
        except Exception as e:
            m = dict(why="error:" + repr(e)[:100])
        f3 = r["f"]
        out.append(dict({k: r.get(k) for k in ("page", "sys", "staff", "cell", "t", "his", "got", "lab", "where", "box", "type", "kind",
                                           "side", "clef_used", "q_his", "q_ours", "chord", "his_mass", "ours", "ours_pos", "rg")},
                        m=m, his=r.get("his"), hc=his_chain(r) if PL != "nov" else None,
                        r3=dict(n_holes=len(f3["holes"]) if "holes" in f3 else None, n_w=f3.get("n_w"), n_heads=f3.get("n_heads"),
                                ok=f3.get("ok"), q=f3.get("q"), why=f3.get("why"))))
    print(p, len(out), file=sys.stderr, flush=True)
    del B, z
json.dump(out, open(f"{L}/r5/m.{PL}.json", "w"), default=float)
