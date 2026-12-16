"""2.584 micro test (reader level, no pipeline, nothing under tools/): two heads on one stem read as ONE SHAPE.

The cut (how the head ink is taken):
  * the page raster (rgb_<plate>_<page>.npy, ink = darker than 128) and the staff's five lines from the 12-16 record
    (2.582's loaders), refined LOCALLY beside the note (`local_grid`: strips 0.6-2.5 spaces either side, shift -5..5 px);
    the space is the local line spread / 4; ledger positions are the local grid carried on beyond the staff.
  * the head's column: the widest ink run in the rows of the item's middle (+-0.6 space), within 1 space of his x;
    head columns = that run's centre +- 0.85 space.
  * a ROW is head ink where, in those columns, it carries a run at least 0.6 of a space wide, or two runs (a hollow
    head's two rims) spanning at least 0.7 of a space. A row holding one run narrower than that is stem (or a thin
    stroke), not head.
  * a LINE row is a row carrying one run longer than a head is wide (1.55 spaces) through the head's column: a staff
    or ledger line running on past the head (named by the nearest line of the local grid); it is LINE, not head: it is passed when the
    row beyond it is head ink again; where the ink stops AT a line, the edge is that line's centre (the head sits in
    the space and touches the line); elsewhere the edge is the last head row. One clean row of gap is bridged.
  * the shape grows up and down from the rows of the item's middle (his positions' mean, +-0.35 space).
Height = bottom - top, in local spaces. Upper note = top + half a head; lower = bottom - half a head (half a space at
an edge hidden in a line; at a free ink edge, half a head as measured on the lone heads), each snapped to the nearest step of the local grid; margin = signed distance to that step.
"""
import json, sys, math, random, collections, numpy as np
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
sys.path.insert(0, SC + "l2582")
from count import ras, LINES  # 2.582's loaders (page raster as bool ink; staff lines; local refinement)

R = json.load(open(SC + "l2578/trace.json"))
TRUTH = R["truth"]
# Sean's later answers first (DECISIONS 2026-12-15, 2.532 tiles 1-4 and 2.576 group A): the file's F is right there.
OVERRULE = {(2, "Flutes bar 18", 1.0): ("F6", -7), (2, "Oboes bar 18", 1.0): ("F5", 0),
            (2, "Oboes bar 32", 0.5): ("F5", 0), (2, "Oboes bar 32", 1.0): ("F5", 0), (2, "Oboes bar 32", 1.5): ("F5", 0)}
for n in TRUTH:
    k = (n["page"], n["where"], n["t"])
    if n["plate"] == "litolff" and k in OVERRULE and n["pitch"][0] == "G":
        n["pitch"], n["pos"] = OVERRULE[k]; n["verdict"] = "right"; n["overruled"] = True; n["y"] = n["y"] + n["u"] / 2.0

def local_grid(B, lines, x0, x1, u):
    """the five lines found LOCALLY: strips 1-3 spaces either side of the note; one shift of the record's five lines
    (up to 0.7 space either way) maximising ink on the line rows, then each line refined alone by up to 2 px; the
    thickness = rows around each line inked across most of the strips (the record's lines can sit 8 px off here)."""
    H, W = B.shape
    cols = list(range(max(0, int(x0 - 2.2 * u)), max(0, int(x0 - 0.6 * u)))) + list(range(min(W, int(x1 + 0.6 * u)), min(W, int(x1 + 2.2 * u))))
    prof = {}
    def rm(y):
        if y not in prof: prof[y] = B[y, cols].mean() if 0 <= y < H else 0.0
        return prof[y]
    R = int(0.7 * u); best = None
    for d in range(-R, R + 1):
        sc = sum(rm(int(round(y + d))) for y in lines)
        if best is None or sc > best[0] + 1e-9: best = (sc, d)
    ly = []
    for y in lines:
        y0 = int(round(y + best[1])); c = max(range(y0 - 2, y0 + 3), key=lambda yy: rm(yy))
        rows = [yy for yy in range(c - 4, c + 5) if rm(yy) > 0.5] or [c]
        ly.append((min(rows) + max(rows)) / 2.0)
    th = max(max(len([yy for yy in range(int(L) - 4, int(L) + 5) if rm(yy) > 0.5]) for L in ly), 2)
    return ly, th

# round 2 hooks (empty = round 1 exactly): pages whose ink other readers own is set aside, and claimed line boxes
SET_ASIDE = {}
LINE_BOXES = {}

def runs(row):
    out = []; s = None
    for i, v in enumerate(list(row) + [False]):
        if v and s is None: s = i
        elif not v and s is not None: out.append((s, i)); s = None
    return out

def head_row(row, sp):
    rs = runs(row)
    if not rs: return False
    if max(b - a for a, b in rs) >= 0.6 * sp: return True
    return len(rs) >= 2 and (rs[-1][1] - rs[0][0]) >= 0.7 * sp

def measure(plate, page, key, xs, ys, u):
    Bm = ras(plate, page); H, W = Bm.shape
    if (plate, page) in SET_ASIDE: Bm = SET_ASIDE[(plate, page)]   # round 2: ink other readers own, whited out
    lines = LINES.get((plate, page, key[0], key[1]))
    if not lines: return dict(ok=False, why="no_lines")
    x = float(np.mean(xs)); ymid = float(np.mean(ys))
    ly, th = local_grid(Bm, lines, x - 0.8 * u, x + 0.8 * u, u)
    sp = (ly[-1] - ly[0]) / 4.0; top0 = ly[0]; hs = sp / 2.0
    th = max(th, 2)
    # line rows: the five lines and the grid carried on 8 lines each way
    lpos = [top0 + k * sp for k in range(-8, 13)]
    lpos[8:13] = ly  # the staff's own five, as refined
    def band_of(r):
        # a LINE row: one run longer than a head is wide (1.55 spaces) through the head's column -- a staff or ledger
        # line running on past the head (or its thickened edge rows); named by the nearest line of the local grid
        if not (0 <= r < H): return None
        for (bx0, by0, bx1, by1) in LINE_BOXES.get((plate, page), ()):   # round 2: a claimed line's rows are LINE
            if by0 <= r <= by1 and bx0 <= cx <= bx1: return float(r)
        a0 = int(cx - 1.4 * sp)
        for a, b in runs(Bm[r, a0:int(cx + 1.4 * sp)]):
            if b - a >= 1.55 * sp and a0 + a <= cx <= a0 + b:
                L = min(lpos, key=lambda L: abs(L - r))
                return L if abs(L - r) <= th / 2.0 + 4 else float(r)
        return None
    # head column: widest run in the middle rows within 1 space of his x
    cx = x
    best = None
    for r in range(int(ymid - 0.6 * sp), int(ymid + 0.6 * sp) + 1):
        if band_of(r) is not None: continue
        for a, b in runs(Bm[r, int(x - sp):int(x + sp)]):
            if best is None or (b - a) > best[0]: best = (b - a, int(x - sp) + (a + b) / 2.0)
    cx = best[1] if best and best[0] >= 0.4 * sp else x
    c0, c1 = int(round(cx - 0.85 * sp)), int(round(cx + 0.85 * sp)) + 1
    isH = lambda r: 0 <= r < H and head_row(Bm[r, c0:c1], sp)
    # seed rows
    seed = [r for r in range(int(ymid - 0.35 * sp), int(ymid + 0.35 * sp) + 1) if band_of(r) is None and isH(r)]
    seedL = [r for r in range(int(ymid - 0.35 * sp), int(ymid + 0.35 * sp) + 1) if band_of(r) is not None]
    if not seed:
        if seedL:  # the middle is a line: is there head ink on both sides of it?
            L = band_of(seedL[0]); ra, rb = int(L - th / 2.0 - 1.5), int(L + th / 2.0 + 1.5)
            if isH(ra) or isH(rb): seed = [ra if isH(ra) else rb]
        if not seed: return dict(ok=False, why="no_head_ink_at_middle", sp=sp, top0=top0, cx=cx)
    def grow(r, step):
        last = r; gap = 0; cur = r
        while True:
            nxt = cur + step
            if abs(nxt - r) > 6 * sp: return last, "runaway"
            L = band_of(nxt)
            if L is not None:
                # walk across the band
                q = nxt
                while band_of(q) is not None and abs(q - r) < 6 * sp: q += step
                if isH(q) or isH(q + step):
                    cur = q; last = q; gap = 0; continue
                # ink stops at the line: is the head touching it (last head row next to the band)?
                if abs(nxt - last) <= 2: return L, "line"
                return last, "ink"
            if isH(nxt): cur = nxt; last = nxt; gap = 0; continue
            if gap < 1: gap += 1; cur = nxt; continue
            return last, "ink"
    t, th_how = grow(min(seed), -1); b, bh_how = grow(max(seed), +1)
    # edges: where the ink stops AT a line, the head's edge is hidden in it: the edge is that line's centre ("line");
    # elsewhere the edge is the outer boundary of the last head row ("ink")
    top = float(t); bot = float(b) if bh_how == "line" else b + 1.0
    return dict(ok=True, sp=round(sp, 3), th=th, cx=round(cx, 1), top=top, bot=bot, top_how=th_how, bot_how=bh_how,
                height=round((bot - top) / sp, 3), top0=top0)

def ends(m, half_free):
    """the two ends: the upper note's centre = top + half a head, the lower's = bottom - half a head. Half a head is
    half a SPACE where the edge is a line's centre (the head fills its space), and HALF_FREE spaces where the edge is
    the ink's own (calibrated on lone heads, the other side)."""
    sp = m["sp"]; hs = sp / 2.0
    yu = m["top"] + (hs if m["top_how"] == "line" else half_free[0] * sp)
    yl = m["bot"] - (hs if m["bot_how"] == "line" else half_free[1] * sp)
    pu = (yu - m["top0"]) / hs; pl = (yl - m["top0"]) / hs
    m.update(pu=round(pu, 3), pl=round(pl, 3), su=int(round(pu)), sl=int(round(pl)), mu=round(pu - round(pu), 3),
             ml=round(pl - round(pl), 3), steps=int(round(pl)) - int(round(pu)))
    # one head or two: the span between the two ends, unrounded; a second is never printed on one side of a stem, so
    # two heads are at least a third (2 steps) apart: under 1 step of span is one head
    m["span_steps"] = round(pl - pu, 3); m["n_heads"] = 1 if (pl - pu) < 1.0 else 2
    return m

def groups(plate, pages):
    T = collections.defaultdict(list)
    for n in TRUTH:
        if n["plate"] == plate and n["page"] in pages: T[(n["page"], tuple(n["key"]), n["t"])].append(n)
    return T

def items(plate, pages, n_lone=120, seed=17):
    T = groups(plate, pages); pairs = []; lone = []
    for k, ns in T.items():
        for a in ns:
            col = [b for b in ns if abs(b["x"] - a["x"]) < 0.6 * a["u"]]
            if len(col) == 1 and len(ns) == 1 and a["verdict"] == "right":
                lone.append(a)
        done = set()
        for a in ns:
            for b in ns:
                if a is b or a["pos"] >= b["pos"]: continue
                d = b["pos"] - a["pos"]
                if d not in (2, 3, 4) or abs(a["x"] - b["x"]) >= 0.6 * a["u"]: continue
                col = [c for c in ns if abs(c["x"] - a["x"]) < 0.6 * a["u"]]
                if len(col) != 2: continue
                pairs.append((a, b, d))
    random.seed(seed); random.shuffle(lone)
    return pairs, lone[:n_lone]

def far(pos): return pos < -1 or pos > 9

def run(plate, pages, n_lone=120, half_free=None):
    pairs, lone = items(plate, pages, n_lone)
    out = []
    for a in lone:
        m = measure(plate, a["page"], a["key"], [a["x"]], [a["y"]], a["u"])
        out.append(dict(kind="lone", page=a["page"], key=a["key"], where=a["where"], t=a["t"], upper=a["pitch"], pu_true=a["pos"],
                        pl_true=a["pos"], hollow=bool(a["hollow"]), far=far(a["pos"]), x=a["x"], y=[a["y"]], u=a["u"], m=m,
                        written="right", got=[a["got"]], verdicts=[a["verdict"]]))
    if half_free is None:   # calibrate half a head at a free ink edge on the lone heads (median, in spaces), by kind
        half_free = {}
        for hol in (True, False):
            tf = [((r["m"]["top0"] + r["pu_true"] * r["m"]["sp"] / 2) - r["m"]["top"]) / r["m"]["sp"] for r in out if r["m"]["ok"] and r["hollow"] == hol and r["m"]["top_how"] == "ink"]
            bf = [(r["m"]["bot"] - (r["m"]["top0"] + r["pu_true"] * r["m"]["sp"] / 2)) / r["m"]["sp"] for r in out if r["m"]["ok"] and r["hollow"] == hol and r["m"]["bot_how"] == "ink"]
            half_free["hollow" if hol else "black"] = (float(np.median(tf)), float(np.median(bf)), len(tf), len(bf))
    print("half a head at a free edge (spaces; top, bottom, n):", half_free)
    for r in out:
        if r["m"]["ok"]:
            ends(r["m"], half_free["hollow" if r["hollow"] else "black"])
            # a lone head: one head, its centre the middle of its two ends
            pc = (r["m"]["pu"] + r["m"]["pl"]) / 2.0; r["pc"] = round(pc, 3)
            r["shape_pos_right"] = r["m"]["n_heads"] == 1 and int(round(pc)) == r["pu_true"]
    for a, b, d in pairs:
        m = measure(plate, a["page"], a["key"], [a["x"], b["x"]], [a["y"], b["y"]], a["u"])
        written = "right" if a["verdict"] == "right" and b["verdict"] == "right" else "wrong_or_incomplete"
        rec = dict(kind={2: "third", 3: "fourth", 4: "fifth"}[d], page=a["page"], key=a["key"], where=a["where"], t=a["t"],
                   upper=a["pitch"], lower=b["pitch"], pu_true=a["pos"], pl_true=b["pos"], got=[a["got"], b["got"]],
                   verdicts=[a["verdict"], b["verdict"]], written=written, hollow=bool(a["hollow"] or b["hollow"]),
                   far=far(a["pos"]) or far(b["pos"]), x=a["x"], y=[a["y"], b["y"]], u=a["u"],
                   overruled=bool(a.get("overruled") or b.get("overruled")), m=m)
        if m["ok"]:
            ends(m, half_free["hollow" if rec["hollow"] else "black"])
            rec["shape_upper_right"] = m["su"] == a["pos"]; rec["shape_lower_right"] = m["sl"] == b["pos"]
            rec["shape_both_right"] = rec["shape_upper_right"] and rec["shape_lower_right"] and m["n_heads"] == 2
        out.append(rec)
    return out, half_free

if __name__ == "__main__":
    plate = sys.argv[1]; pages = [int(p) for p in sys.argv[2].split(",")]; path = sys.argv[3]
    hf = json.load(open(sys.argv[4]))["half_free"] if len(sys.argv) > 4 else None
    res, hf = run(plate, pages, half_free=hf)
    json.dump(dict(half_free=hf, items=res), open(path, "w"), indent=0, default=float)
    print(path, collections.Counter(r["kind"] for r in res))
