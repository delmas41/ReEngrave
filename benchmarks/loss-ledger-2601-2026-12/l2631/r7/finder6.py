"""L2631 r4 THE FINDER (round 3's, with STEP A's head count and head rows given in place of holes and narrowings)
L2631 r3 THE FINDER, BY COUNTING HEADS AND LINES -- outside the pipeline. Nothing places a head by a distance.

In a musician's words (ours, from his rulings in page-facts section 3 and his answer of 2026-12-23):
  * HOW MANY HEADS in a mass of ink: a hollow head has ONE white hole -- count the holes (a hole a ledger line cuts in two is still
    one hole: the two halves meet at the line's own ink and nothing else); black heads stacked a third apart show a WAIST -- the
    mass's free side steps in and out again between them. A mass whose heads can be counted neither way: cannot tell (never its
    height).
  * WHAT EACH LINE DOES: a line inside a head (head ink of the SAME head on both sides: no waist, no hole boundary at it) runs
    THROUGH it -- the head is on it. A line at a waist (or between two holes) is where two heads meet -- both in spaces. A line at
    the mass's end only touches it.
  * THE THIRD RULE (his answer): heads on one stem straight above one another and touching are a third apart -- all on lines or all
    in spaces. Once ONE head's place is read, the rest follow by thirds; covered lines are not looked for.
  * WHERE THE STACK STARTS: count the ledger lines clear of the mass between the staff and it (K, counted). The innermost head
    is in the space beyond line K if it touches line K, or on line K+1 if paper stands between them.
  * NEVER: a place from a distance; the third rule across heads that do not touch; a mass whose head count could not be made; two
    readings of the stack that disagree (cannot tell, not the likelier one).
"""
import os
import numpy as np
import finder as F1
import finder2 as F2
from inklib import vrun

STEP = int(os.environ.get("STEP", "4"))
CACHE = {}
DEPTH = [0]
DUMP = os.environ.get("DUMP", "0") == "1"
GIVEN = None      # r4: [(y_start, y_end), ...] absolute rows of each head of the stack, from step A; None = round 3's own count
RT = float(os.environ.get('RT', '0.5'))   # through-the-middle vs at-the-edge: the nearer of the two readings
FAR = 3.0           # how far past the box to look (a search size, in spaces; never a place)


def runs_of(idx):
    if not len(idx): return []
    out = []; s0 = idx[0]; pv = idx[0]
    for v in idx[1:]:
        if v != pv + 1: out.append((s0, pv)); s0 = v
        pv = v
    out.append((s0, pv)); return out


def find(B, box, lines, side, sz, debug=False):
    out = dict(ok=False)
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2.0; cy = (y0 + y1) / 2.0
    sp0 = (lines[-1] - lines[0]) / 4.0
    Hk = sz["Hh"] if sz["kind"] == "hollow" else sz["Hb"]
    Wk = sz["Wh"] if sz["kind"] == "hollow" else sz["Wb"]
    lt = sz["lt"]
    ys, th = F2.local_staff(B, lines, cx, sp0, (x0, x1), lt)
    sp = (ys[-1] - ys[0]) / 4.0
    sign = -1 if side == "above" else 1
    edge = ys[0] if sign < 0 else ys[-1]
    H = Hk * sp; W = Wk * sp
    hl, hr, stem, why = F1.head_edges(B, box, W, H, sp)
    out.update(hl=hl, hr=hr, W=round(W, 1), sp=round(sp, 2), edge=round(edge, 1),
               stem_side=("right" if stem and min(stem) > hr - 2 else ("left" if stem and max(stem) < hl + 2 else None)))
    if why: out["why"] = why; return out
    far = max(abs(y0 - edge), abs(y1 - edge)) + FAR * sp
    inner = ys[1] if sign < 0 else ys[3]
    r0 = int(round(inner - sign * 2 * lt))
    rows = np.arange(r0, int(round(edge + sign * far)), sign)
    rows = rows[(rows >= 0) & (rows < B.shape[0])]
    if not len(rows): out["why"] = "off_page"; return out
    ck = (sz.get("key"), int(rows[0]), len(rows), round(hl, 1), round(hr, 1))
    if ck in CACHE:
        L, R, acr_c = CACHE[ck]
    else:
        L = [F2.side_at(B, int(y), int(round(hl)), -1, lt, W, stem) for y in rows]
        R = [F2.side_at(B, int(y), int(round(hr)), 1, lt, W, stem) for y in rows]
        acr_c = None
    kl = [a[0] for a in L]; kr = [a[0] for a in R]
    tmax_ = 2 * lt + 1
    cols_ = [x for x in range(int(np.floor(hl)), int(np.ceil(hr)) + 1) if x not in stem and 0 <= x < B.shape[1]]

    def across(y):
        n_in = 0; n_thick = 0; run_t = 0; best_t = 0
        for x in cols_:
            if not B[y, x]: run_t = 0; continue
            if vrun(B, y, x)[0] > tmax_:
                n_thick += 1; run_t += 1; best_t = max(best_t, run_t); continue
            run_t = 0; n_in += 1
        if best_t > tmax_ or n_thick > best_t: return False
        return n_in >= F2.ACROSS * (len(cols_) - n_thick)
    acr = acr_c if acr_c is not None else [across(int(y)) for y in rows]
    CACHE[ck] = (L, R, acr)
    both = [(kl[i] == "stub" and kr[i] == "stub") or (acr[i] and (kl[i] == "stub" or kr[i] == "stub")) for i in range(len(rows))]
    # STEP 3: a stub on one free side, the other side covered by INK (never paper) -- a line through a head whose other side a mate,
    # the stem's far neighbour or an accidental hides
    one = [(kl[i] == "stub" and kr[i] == "covered") or (kl[i] == "covered" and kr[i] == "stub") for i in range(len(rows))]
    # ...and only THROUGH A HEAD: in a row of the head's own ink (between the staff and the head a ledger stands clear, and shows
    # both its ends)
    hc0 = [x for x in range(int(np.floor(hl)), int(np.ceil(hr)) + 1) if x not in stem]
    def head_row(y):
        seg = B[int(y), hc0]; rr = runs_of(np.where(seg)[0])
        return sum(r[1] - r[0] + 1 for r in rr) >= 0.5 * len(hc0) and any(vrun(B, int(y), hc0[(r[0] + r[1]) // 2])[0] > tmax_ for r in rr)
    # r6 (Sean 2026-10-01/05, page-facts s3: "the line must touch the head's ink -- on either side is enough"): Litolff's ledger lines
    # often stop at the stem, so a line through a head shows its stub only on the side AWAY from the stem; a stub there, in a row of the
    # head's own ink, with the stem standing at the head's other edge, is a line. NEVER a one-sided stub where the other edge has no stem
    # (paper at the head's own edge there: a neighbour's mark or a slur's end may make it).
    st_r6l = bool(stem) and any(abs(s_ - hl) <= 3 for s_ in stem); st_r6r = bool(stem) and any(abs(s_ - hr) <= 3 for s_ in stem)
    r6on = os.environ.get("R6_STEMSIDE", "0") == "1" and (sz["kind"] == "hollow" or os.environ.get("R6_STEMSIDE_BLACK", "0") == "1")
    one6 = [r6on and ((kl[i] == "stub" and kr[i] == "free" and st_r6r and not st_r6l) or
            (kr[i] == "stub" and kl[i] == "free" and st_r6l and not st_r6r)) for i in range(len(rows))]
    is_line = [both[i] or (STEP >= 3 and one[i] and head_row(rows[i])) for i in range(len(rows))]
    bands = []; i = 0
    while i < len(rows):
        if is_line[i]:
            j = i
            while j + 1 < len(rows) and is_line[j + 1]: j += 1
            bands.append([i, j]); i = j + 1
        else: i += 1
    bands = [b for b in bands if (b[1] - b[0] + 1) <= 2 * lt + 1]
    if any(one6):
        # the one-sided (stem-side) strokes are their own bands, only where no line was already read within a line's thickness
        near = np.zeros(len(rows), bool)
        for b in bands: near[max(0, b[0] - int(np.ceil(lt))):b[1] + int(np.ceil(lt)) + 1] = True
        c6 = [i for i in range(len(rows)) if one6[i] and not near[i] and not is_line[i] and head_row(rows[i])]
        for a_, b_ in (runs_of(np.array(c6)) if c6 else []):
            if (b_ - a_ + 1) <= 2 * lt + 1: bands.append([a_, b_])
        bands.sort()
    if os.environ.get("R4_HALFSPACE", "1") == "1":
        # r4 (ours): two printed lines never stand closer than half this staff's space; of two strokes that close, keep the one
        # seen with both ends (a slur, a dynamic or a line's ragged edge read as a second line goes)
        kept = []
        for b in bands:
            if kept and abs((b[0] + b[1]) / 2.0 - (kept[-1][0] + kept[-1][1]) / 2.0) < 0.5 * sp:
                bb_ = any(both[k] for k in range(b[0], b[1] + 1)); kb_ = any(both[k] for k in range(kept[-1][0], kept[-1][1] + 1))
                if bb_ and not kb_: kept[-1] = b
                continue
            kept.append(b)
        bands = kept
    if os.environ.get("R5_STAFFLINE", "1") == "1" and len(bands) >= 2:
        # r5: lines are counted from the staff's own outer line (read locally at the head, F2.local_staff), never from whatever
        # stroke the scan meets first -- a sliver of a dynamic or the staff's inner line in two pieces put an extra 'line' in front
        # and moved every count by one line (Flute 221)
        k_edge = sign * (edge - rows[0])
        i_out = min(range(len(bands)), key=lambda i: abs((bands[i][0] + bands[i][1]) / 2.0 - k_edge))
        if i_out >= 2:
            out["r5_staffline_shift"] = i_out - 1
            bands = bands[i_out - 1:]
    # a one-sided band must be one-sided because something covers that side: keep it only where at least one row is not 'both'
    # and it is no thicker than a line (a covered side seen on every row of a thick stroke is a mark's edge, not a line)
    bwhy = []
    for b in bands:
        bwhy.append("both" if any(both[k] for k in range(b[0], b[1] + 1)) else "one_side")
    hc = [x for x in range(int(np.floor(hl)), int(np.ceil(hr)) + 1) if x not in stem]
    ex = int(np.ceil(lt / 2.0))
    raw = [list(b) for b in bands]
    # a line's own ink runs a little thicker where it meets the head and its ragged edge goes on a row or two: the band takes the
    # rows next to it where a stub still shows on one side or thin ink still lies across the head (at most a line's thickness more)
    def widen(b):
        a, c = b
        for _ in range(int(np.ceil(lt))):
            if a - 1 >= 0 and (kl[a - 1] == "stub" or kr[a - 1] == "stub" or acr[a - 1]): a -= 1
            else: break
        for _ in range(int(np.ceil(lt))):
            if c + 1 < len(rows) and (kl[c + 1] == "stub" or kr[c + 1] == "stub" or acr[c + 1]): c += 1
            else: break
        return [max(0, a - ex), min(len(rows) - 1, c + ex)]
    bands = [widen(b) for b in bands]
    inband = np.zeros(len(rows), bool)
    for b in bands: inband[b[0]:b[1] + 1] = True

    def head_ink(y):
        seg = B[int(y), hc]
        rr = runs_of(np.where(seg)[0])
        if not rr: return False
        nar = 2 * lt + 1; e = 2 * lt + 1; n_ = len(hc)
        at_l = [r for r in rr if r[1] - r[0] + 1 <= nar and r[0] <= e]
        at_r = [r for r in rr if r[1] - r[0] + 1 <= nar and r[1] >= n_ - 1 - e]
        if len(rr) == 1 and (at_l or at_r) and not (at_l and at_r): return False
        return True
    hink = np.array([head_ink(y) for y in rows])
    k_mid = int(round(sign * (cy - rows[0])))
    if not (0 <= k_mid < len(rows)) or not (hink[k_mid] or inband[k_mid]):
        out["why"] = "box_middle_on_paper"; return out

    def grow(k, d):
        while 0 <= k + d < len(rows):
            n = k + d
            if hink[n] and not inband[n]: k = n; continue
            if inband[n]:
                m = n
                while 0 <= m + d < len(rows) and inband[m + d]: m += d
                if 0 <= m + d < len(rows) and hink[m + d] and not inband[m + d]: k = m + d; continue
            break
        return k
    ka, kb = grow(k_mid, -1), grow(k_mid, +1)
    # the head's thin tips (a tilted oval's end, a hollow ring's thin close) are head ink when they join the ink next to them
    def tip(k, d):
        lim = int(H)
        nearstem = np.array([any(abs(x - s_) <= 2 for s_ in stem) for x in hc]) if stem else np.zeros(len(hc), bool)
        prev = np.where(B[int(rows[k]), hc] & ~nearstem)[0]
        for _ in range(lim):
            n = k + d
            if not (0 <= n < len(rows)) or inband[n]: break
            # the stem's own fringe is not a tip
            cur = np.where(B[int(rows[n]), hc] & ~nearstem)[0]
            if not len(cur) or not len(prev): break
            if np.min(np.abs(cur[:, None] - prev[None, :])) > 1: break
            k = n; prev = cur
        return k
    ka, kb = tip(ka, -1), tip(kb, +1)
    clamped = False
    if bands and ka <= bands[0][1] and k_mid > bands[0][1]: ka = bands[0][1] + 1; clamped = True
    out["head_rows"] = [float(rows[ka]), float(rows[kb])]
    if len(bands) < 2 or bands[0][0] > int(3 * lt) + 2:
        out["why"] = "staff_lines_not_read_at_the_head"; return out
    out["lines"] = [float(rows[(b[0] + b[1]) // 2]) for b in bands]
    out["band_why"] = bwhy
    if debug:
        out["prof"] = "".join({"stub": "s", "free": ".", "covered": "#"}[a] + {"stub": "s", "free": ".", "covered": "#"}[b] + ("H" if hink[i] else " ") + ("L" if inband[i] else " ") for i, (a, b) in enumerate(zip(kl, kr)))
        out["rows0"] = int(rows[0])

    if GIVEN is not None:
        # ---------------- STEP 1 (r4): the count and each head's rows from step A's cores --------------------------------------
        def kk(y): return int(round(sign * (y - rows[0])))
        hs = sorted([sorted((kk(y0_), kk(y1_))) for y0_, y1_ in GIVEN])
        hs = [h_ for h_ in hs if 0 <= (h_[0] + h_[1]) / 2.0 < len(rows)]
        if not hs: out["why"] = "count:stack_inside_the_staff"; return out
        hs = [[max(0, h_[0]), min(len(rows) - 1, h_[1])] for h_ in hs]
        hs0 = [list(h_) for h_ in hs]     # r5: each head's own rows from its solid core (step A), before round 3's tips are added
        # the head's own thin tips run a little past its core's oval: the stack's ends take the head ink round 3 grew from the box
        # (its own rule) where that lies within half a head of the core's estimate
        ka0, kb0 = ka, kb
        if os.environ.get("R6_NOTIP", "0") != "1":
            # (r6: R6_NOTIP=1 removes this growth -- it has no boundary shown on his heads and swallowed the ledger a head touches)
            if abs(ka0 - hs[0][0]) <= 0.5 * H: hs[0][0] = min(hs[0][0], ka0)
            if abs(kb0 - hs[-1][1]) <= 0.5 * H: hs[-1][1] = max(hs[-1][1], kb0)
        if os.environ.get("R5_STUB", "0") == "1" and os.environ.get("R5_TIPS", "0") == "1":
            # r5: a head's tip never runs over a line: growing out from the core's own rows stops at the first row where a line's stub
            # stands beside the head on either side (a ledger the head touches is the line, not the head's tip)
            # (searched from the solid core's own edge: the half-pen padding round the core is not yet the head's ink)
            Dh = int(round(lt))
            c0, c1 = hs0[0][0] + Dh, hs0[-1][1] - Dh
            for k_ in range(c0 - 1, hs[0][0] - 1, -1):
                if kl[k_] == "stub" or kr[k_] == "stub": hs[0][0] = k_ + 1; break
            for k_ in range(c1 + 1, hs[-1][1] + 1):
                if kl[k_] == "stub" or kr[k_] == "stub": hs[-1][1] = k_ - 1; break
        n = len(hs)
        holes = hole_read(B, rows, hs[0][0], hs[-1][1], raw, hl, hr, W, H, lt) if sz["kind"] == "hollow" else None
        if holes is not None: out["holes"] = [(float(rows[h["k0"]]), float(rows[h["k1"]]), h["cut"]) for h in holes]
        ka, kb = hs[0][0], hs[-1][1]
        clamped = False
        if bands and ka <= bands[0][1] and k_mid > bands[0][1]: ka = bands[0][1] + 1; clamped = True; hs[0][0] = ka
        out["head_rows"] = [float(rows[ka]), float(rows[kb])]
        out["n_heads"] = n; out["n_w"] = None
        meet = set(); segs = []
        prev = ka
        for i_ in range(n - 1):
            cut = (hs[i_][1] + hs[i_ + 1][0]) / 2.0
            bb = [bi for bi, bd in enumerate(bands) if bd[0] - ex - 1 <= cut <= bd[1] + ex + 1]
            if bb:
                bd = bands[bb[0]]; meet.add(bb[0]); segs.append([prev, bd[0] - 1]); prev = bd[1] + 1
            else:
                c_ = int(round(cut)); segs.append([prev, c_]); prev = c_
        segs.append([prev, kb])
    else:
        # ---------------- STEP 1: HOW MANY HEADS -----------------------------------------------------------------------------------
        # the mass's free-side extent per row (head columns, stem left out), line rows left out
        def extent(k):
            seg = B[int(rows[k]), hc]; idx = np.where(seg)[0]
            if not len(idx): return 0
            return int(idx[-1] - idx[0] + 1)
        ks = [k for k in range(ka, kb + 1) if not inband[k]]
        prof = [extent(k) for k in ks]
        # waists: a row where the extent has stepped in from the hump before it and steps out again to the hump after it, each by
        # more than a line's thickness (the page's own line thickness: telling a notch between two heads from a ragged edge)
        DEP = float(os.environ.get("DEP", "1.0")) * lt
        # every dip of the profile: its depth = the smaller of the rise to the hump before it and to the hump after it
        dips = []
        n_ = len(prof)
        for j in range(1, n_ - 1):
            if prof[j] <= prof[j - 1] and prof[j] <= prof[j + 1] and (prof[j] < prof[j - 1] or prof[j] < prof[j + 1]):
                # extend plateau
                lm = max(prof[:j]); rm = max(prof[j + 1:])
                dips.append((j, min(lm, rm) - prof[j]))
        # keep the deepest dip of each run between humps: greedy, deepest first, a dip must be separated from a kept one by a hump
        dips.sort(key=lambda t: -t[1])
        kept = []
        for j, dpt in dips:
            if dpt <= DEP: break
            ok = True
            for kj in kept:
                a, b = sorted((j, kj))
                seg = prof[a:b + 1]
                if max(seg) - max(prof[j], prof[kj]) <= DEP: ok = False; break
            if ok: kept.append(j)
        waists = sorted(ks[j] for j in kept)
        out["dips"] = sorted([(float(rows[ks[j]]), float(d)) for j, d in dips], key=lambda t: -t[1])[:4]
        out["waists"] = [float(rows[k]) for k in waists]
        out["wprof"] = list(zip([int(rows[k]) for k in ks], prof)) if debug else None
        n_w = len(waists) + 1
        holes = None
        if sz["kind"] == "hollow":
            holes = hole_read(B, rows, ka, kb, raw, hl, hr, W, H, lt)
            out["holes"] = [(float(rows[h["k0"]]), float(rows[h["k1"]]), h["cut"]) for h in holes]
            n_h = len(holes)
            if n_h == 0:
                out["why"] = "count:no_hole_in_a_hollow_head"; out["n_w"] = n_w; return out
            n = n_h
        else:
            n = n_w
        out["n_heads"] = n; out["n_w"] = n_w
        # the heads' row spans: hollow by their holes, black by the waists
        if sz["kind"] == "hollow":
            segs = []
            hs = sorted(holes, key=lambda h: h["k0"])
            cuts = [ka]
            for a, b in zip(hs, hs[1:]):
                # the boundary between two heads: the narrowest row between their holes (a band there is where they meet)
                mid = [k for k in range(a["k1"] + 1, b["k0"])]
                bb = [bi for bi, bd in enumerate(bands) if bd[0] >= a["k1"] and bd[1] <= b["k0"]]
                if bb: cuts.append(("band", bb[0]))
                elif mid:
                    cuts.append(min(mid, key=lambda k: (extent(k), abs(k - (a["k1"] + b["k0"]) / 2))))
                else: cuts.append((a["k1"] + b["k0"]) // 2)
            cuts.append(kb)
        else:
            cuts = [ka]
            for w in waists:
                # a waist next to a band: the band is the meeting place
                bb = [bi for bi, bd in enumerate(bands) if bd[0] - ex - 1 <= w <= bd[1] + ex + 1]
                cuts.append(("band", bb[0]) if bb else w)
            cuts.append(kb)
        # segments [a,b] per head and the bands that mark meetings
        meet = set(); segs = []
        def lo_hi(c):
            if isinstance(c, tuple):
                bd = bands[c[1]]; meet.add(c[1]); return bd[0] - 1, bd[1] + 1
            return c, c
        prev = ka
        for c in cuts[1:-1]:
            a_, b_ = lo_hi(c)
            segs.append([prev, a_]); prev = b_
        segs.append([prev, kb])
    out["segs"] = [[float(rows[a]), float(rows[b])] for a, b in segs]
    if DUMP:
        out["_d"] = dict(rows0=int(rows[0]), sign=sign, raw=[list(map(int, b)) for b in raw], bands=[list(map(int, b)) for b in bands],
                         segs=[list(map(int, s_)) for s_ in segs], kl="".join(a[0] for a in kl), kr="".join(a[0] for a in kr),
                         hink="".join("1" if h_ else "0" for h_ in hink), acr="".join("1" if a_ else "0" for a_ in acr),
                         hc=[int(hc[0]), int(hc[-1])], stem=[int(s_) for s_ in stem], bwhy=bwhy, lt=float(lt), sp=float(sp), H=float(H), W=float(W),
                         meet=sorted(int(m_) for m_ in meet), k_mid=int(k_mid), hl=float(hl), hr=float(hr),
                         hs=[[int(a_), int(b_)] for a_, b_ in hs0] if GIVEN is not None else None)
    if STEP == 1:
        return place_r2(out, rows, bands, raw, ka, kb, n, k_mid, kl, kr, inband, cols_, B, tmax_, lt, sz, holes)

    # ---------------- r5 STEP 2: THROUGH THE HEAD OR ONLY TOUCHING IT, from where the line's stubs stand against the head's own rows
    # (ours, in a musician's words): a ledger line through a head shows a stub on BOTH sides level with the head's middle (its widest
    # row); a head that only touches a line has the stubs level with its top or bottom edge. The head's own rows come from its solid
    # core (step A: the head's ink with lines, stems and arcs worn away) -- never from its box. Which of the three rows (top, middle,
    # bottom) the stubs stand nearest decides; within half a line's thickness of the boundary between two of them: cannot tell.
    # NEVER: a call where the stubs are hidden on a side (a chord mate, a beam, an accidental, the stem) -- cannot tell.
    R5 = os.environ.get("R5_STUB", "0") == "1"
    def stub_call(bi, hi):
        wb = bands[bi]
        s2 = [k for k in range(wb[0], wb[1] + 1) if kl[k] == "stub" and kr[k] == "stub"]
        if not s2: s2 = [k for k in range(wb[0], wb[1] + 1) if one6[k]]     # r6: the stem-side line shows its one free stub
        if not s2: return "hidden", None
        y = float(np.mean(s2)); T, Bt = hs0[hi]; h = max(1, Bt - T)
        p = (y - T) / h
        if min(abs(p - 0.25), abs(p - 0.75)) * h < lt / 2.0: return "unsure", round(p, 2)
        return ("top" if p < 0.25 else ("through" if p < 0.75 else "bottom")), round(p, 2)
    r5why = []
    out["r5"] = []
    # ---------------- STEP 2 (+3, +4): EACH LINE'S PART, THEN THE THIRD RULE -------------------------------------------------
    wit = []                      # (parity 'on'|'space', head index, absolute q of that head or None, what)
    for bi in range(len(bands)):
        rb = raw[bi]
        if bi in meet:
            i_ = [s for s in range(n - 1) if segs[s][1] < rb[0] and segs[s + 1][0] > rb[1]]
            if i_: wit.append(("space", i_[0], 2 * (bi - 1) - 1, "meet"))
            continue
        for si, (a, b) in enumerate(segs):
            if rb[0] > a and rb[1] < b:
                # inside one head's rows: THROUGH its middle, or AT ITS EDGE with the head's ink bulging past (Litolff's heads are
                # taller than a space). Hollow (step 4): through iff the line crosses the head's hole; else at the ring's edge.
                if os.environ.get("R4_OWNINK", "0") == "1":
                    # r4: the head's own ink on each side of the line, the other lines' rows set aside
                    up = sum(1 for k in range(a, rb[0]) if hink[k] and not inband[k]); dn = sum(1 for k in range(rb[1] + 1, b + 1) if hink[k] and not inband[k])
                else:
                    up = sum(1 for k in range(a, rb[0]) if hink[k]); dn = sum(1 for k in range(rb[1] + 1, b + 1) if hink[k])
                if holes is not None and STEP >= 4:
                    hh = [h for h in holes if h["k0"] <= rb[1] + 1 and h["k1"] >= rb[0] - 1 and a <= (h["k0"] + h["k1"]) / 2 <= b]
                    thr = bool(hh)
                    hs = [h for h in holes if a - 1 <= (h["k0"] + h["k1"]) / 2 <= b + 1]
                    inner_short = bool(hs) and all(h["k0"] > rb[1] for h in hs)
                    outer_short = bool(hs) and all(h["k1"] < rb[0] for h in hs)
                    if not thr and not (inner_short or outer_short): continue
                else:
                    if not up or not dn: continue
                    ratio = min(up, dn) / float(max(up, dn))
                    out.setdefault("ratios", []).append((bi, si, round(ratio, 2)))
                    thr = ratio >= RT
                    inner_short = up < dn; outer_short = dn < up
                if R5 and GIVEN is not None:
                    c5, p5 = stub_call(bi, si); out["r5"].append((bi, si, c5, p5))
                    if c5 in ("hidden", "unsure"): r5why.append("line_" + c5 + "_at_the_head"); continue
                    if holes is not None and STEP >= 4 and thr != (c5 == "through"):
                        r5why.append("hollow:_hole_and_stubs_disagree"); continue
                    thr = c5 == "through"; inner_short = c5 == "top"; outer_short = c5 == "bottom"
                if thr:
                    wit.append(("on", si, 2 * (bi - 1), "through" + ("" if bwhy[bi] == "both" else "_one_side")))
                elif inner_short:
                    wit.append(("space", si, 2 * (bi - 1) + 1, "edge_inner" if si == 0 else "edge_meet"))
                else:
                    wit.append(("space", si, 2 * (bi - 1) - 1, "edge_outer" if si == n - 1 else "edge_meet"))
    # the mass's two ends: the line it touches there (a band within a line's thickness of its end, outside it), paper beyond
    hc_ns = [x for x in hc if not any(abs(x - s_) <= 2 for s_ in stem)]
    def inky(k):
        return bool(B[int(rows[k]), hc_ns].any())
    def touching(k_end, d):
        """the nearest line at this end, touched when no paper row stands between its ink and the head's (by ink, no distance)"""
        if d < 0:
            cand = [bi for bi, bd in enumerate(bands) if bd[0] < k_end]
            if not cand: return None
            bi = max(cand, key=lambda i: bands[i][1]); bd = bands[bi]
            return bi if bd[1] >= k_end - 1 or all(inky(k) for k in range(bd[1] + 1, k_end)) else None
        cand = [bi for bi, bd in enumerate(bands) if bd[1] > k_end]
        if not cand: return None
        bi = min(cand, key=lambda i: bands[i][0]); bd = bands[bi]
        return bi if bd[0] <= k_end + 1 or all(inky(k) for k in range(k_end + 1, bd[0])) else None
    stemset = set(stem)
    def end_is_line(k_end, d):
        """in the head's last rows at this end (as many as a line is thick), does ink run past the head's own left AND right edge
        columns (a side where the stem stands is passed over to its far side)?"""
        xl = int(np.floor(hl)) - 1; xr = int(np.ceil(hr)) + 1
        st_l = any(abs(s_ - hl) <= 2 for s_ in stemset); st_r = any(abs(s_ - hr) <= 2 for s_ in stemset)
        while xl in stemset: xl -= 1
        while xr in stemset: xr += 1
        for j in range(int(np.ceil(lt)) + 1):
            k = k_end + d * j
            if not (0 <= k < len(rows)): break
            y = int(rows[k])
            if not (0 <= xl and xr < B.shape[1]): break
            # a side where the stem stands is covered by the stem's ink (step 3), never paper
            if (B[y, xl] or st_l) and (B[y, xr] or st_r) and (B[y, xl] or B[y, xr]): return True
        return False
    def another_between():
        """head ink between the staff and our stack. A head sitting against the staff's outer line (its ink runs from the line) and
        clear of the next line out hides no ledger line (r4, ours); any other head there may hide one: cannot tell."""
        ks = [k for k in range(bands[1][1] + 1, ka) if hink[k] and not inband[k]]
        if not ks: return False
        if os.environ.get("R4_STAFFHEAD", "1") != "1": return True
        runs = runs_of(np.array(ks))
        if os.environ.get("R6_CARRY", "0") == "1" and len(runs) > 1:
            # r6: one head cut by a line through it is one run of head ink (the line's rows between its two halves)
            mr = [list(runs[0])]
            for a_, b_ in runs[1:]:
                if all(inband[k] for k in range(mr[-1][1] + 1, a_)): mr[-1][1] = b_
                else: mr.append([a_, b_])
            runs = [tuple(x) for x in mr]
        nxt = [bd for bd in bands[2:] if bd[0] > bands[1][1]]
        lim = nxt[0][0] if nxt else ka
        # and the next line out stands a space from the staff's outer line: no ledger line is hidden in that head
        out.setdefault("m_next_out_sp", [] ).append(round(((nxt[0][0] + nxt[0][1]) / 2.0 - (bands[1][0] + bands[1][1]) / 2.0) / sp, 3) if nxt else None)
        if not nxt or (nxt[0][0] + nxt[0][1]) / 2.0 - (bands[1][0] + bands[1][1]) / 2.0 > 1.25 * sp:
            if os.environ.get("R6_CARRY", "0") != "1": return True
            return not all(carry(a_, b_) for a_, b_ in runs)
        for a_, b_ in runs:
            if not (a_ <= bands[1][1] + ex + 1 and b_ < lim):
                if not carry(a_, b_): return True
        return False
    carried = []
    def carry(a_, b_):
        """r6 STEP 3, the count carried up the stem: the head between the staff and ours is placed first, by its own ink and lines
        (this same finder, its own rows given); where it is read, its ink hides no line (its own witnesses agree) and our head's
        lines are counted on past it. Where it cannot be read, ours cannot be told. NEVER: a head between that is more than one head
        tall (two heads there); a head between that our head touches (that is our own stack); our head nearer to it than a fourth."""
        global GIVEN
        if os.environ.get("R6_CARRY", "0") != "1" or DEPTH[0] >= 3: return False
        y_a, y_b = sorted((float(rows[a_]), float(rows[b_])))
        out.setdefault("m_between_H", []).append(round((y_b - y_a + 1) / H, 3))
        if (y_b - y_a + 1) > 1.5 * H: out["carry_why"] = "two_heads_between"; return False
        sv = GIVEN
        GIVEN = [(y_a, y_b)]; DEPTH[0] += 1
        try:
            box_in = (x0, y_a, x1, y_b)
            try:
                f_in = find(B, box_in, lines, side, dict(sz, key=(sz.get("key"), "inner", int(y_a))))
            except Exception as e_:
                f_in = dict(ok=False, why="inner_error:" + repr(e_)[:60])
        finally:
            GIVEN = sv; DEPTH[0] -= 1
        if not f_in.get("ok"):
            out["carry_why"] = f_in.get("why"); return False
        # the lines we count on past it must agree with its own place: a head in a space has no line through its middle, a head on a
        # line has exactly one (else a stroke inside it was taken for a line, or a line in it was missed: cannot tell)
        lo_, hi_ = sorted((a_, b_)); h_ = hi_ - lo_
        mid = [bi for bi, bd in enumerate(bands) if bi >= 1 and lo_ + 0.25 * h_ <= (bd[0] + bd[1]) / 2.0 <= hi_ - 0.25 * h_]
        if len(mid) != (1 if f_in["q"] % 2 == 0 else 0):
            out["carry_why"] = "r6:lines_counted_past_it_disagree_with_its_place"; return False
        carried.append((a_, b_, f_in["q"]))
        return True
    ti = touching(ka, -1)
    to = touching(kb, +1)
    if R5 and GIVEN is not None:
        # a line the stack touches at an end must stand level with that head's edge, never with its middle
        for tb, hi, want in ((ti, 0, "top"), (to, n - 1, "bottom")):
            if tb is None or tb < 1: continue
            c5, p5 = stub_call(tb, hi); out["r5"].append((tb, hi, "touch:" + c5, p5))
            if c5 == "through": r5why.append("a_touching_line_stands_at_the_heads_middle")
    # K: the lines clear of the mass, from the staff's outer line (band 1) out to the mass
    clear = [bi for bi, bd in enumerate(bands) if bd[1] < ka]
    if clamped:
        inner_q = None
    else:
        if another_between(): out["why"] = "another_head_between_the_staff_and_ours"; return out
        if ti is not None:
            wit.append(("space", 0, 2 * (ti - 1) + 1, "touch_inner"))
        elif any(w[3] == "edge_inner" for w in wit): pass
        else:
            if not clear: out["why"] = "no_line_before_the_mass"; return out
            K = clear[-1]
            inb2 = inband.copy()
            for a_, b_, _q in carried: inb2[a_:b_ + 1] = True
            if F2_half_seen(bands[K][1] + 1, ka - 1, kl, kr, inb2, rows, B, cols_, tmax_):
                out["why"] = "a_stroke_between_staff_and_head_not_read_as_a_line"; return out
            if F2_hidden(bands[K][1] + 1, ka - 1, kl, kr, inb2, lt):
                out["why"] = "a_line_could_hide_between_staff_and_head"; return out
            # the mass's staff-side end must be the head's own tip: ink there that runs out past the head's own edges on both sides
            # (a side covered by the stem counts as covered, not paper) is a line touching the head that was not read
            # nothing but lines and paper may stand between the staff and the stack in the head's columns: another head there (a
            # chord mate that does not touch ours) may hide lines in its ink
            if another_between(): out["why"] = "another_head_between_the_staff_and_ours"; return out
            if R5 and GIVEN is not None and (end_is_line(ka, +1) or os.environ.get("R5_ENDALWAYS", "0") == "1"):
                # r5: a stroke at the head's staff-side end is a LINE only where it shows a stub on both sides (or on one side with
                # the other covered by ink) in rows level with the head's top edge; then the head touches it and hangs in the space
                # beyond. No such stubs: it is the head's own tip, and the head sits on the next line out (clear_inner).
                T0, B0 = hs0[0]; h0 = max(1, B0 - T0)
                zone = [k for k in range(max(0, int(T0 - lt - 1)), int(T0 + 0.25 * h0) + 1) if k < len(rows) and not inband[k]]
                # the stem's side: the stem itself stands where the line's stub would (Litolff's ledgers often stop at the stem)
                sl_ = any(abs(s_ - hl) <= 2 for s_ in stem); sr_ = any(abs(s_ - hr) <= 2 for s_ in stem)
                def okside(a_, st_): return a_ in ("stub", "covered") or st_
                # Sean 2026-10-01/05: "the line must touch the head's ink -- on either side is enough"
                cand = [k for k in zone if (kl[k] == "stub" or kr[k] == "stub")]
                # one run of such rows, no thicker than a line (a line's stub, not an accidental's or a mate's side)
                runs5 = runs_of(np.array(sorted(cand))) if cand else []
                runs5 = [ru for ru in runs5 if ru[1] - ru[0] + 1 <= 2 * lt + 1]
                st2 = []
                if len(runs5) == 1:
                    yc = (runs5[0][0] + runs5[0][1]) / 2.0; p_ = (yc - T0) / h0
                    if p_ < 0.25 and (0.25 - p_) * h0 >= lt / 2.0: st2 = list(range(runs5[0][0], runs5[0][1] + 1))
                    else: out["why"] = "r5:a_stroke_at_the_heads_end_neither_at_its_edge_nor_clear"; return out
                elif len(runs5) > 1:
                    out["why"] = "r5:two_strokes_at_the_heads_end"; return out
                # the second witness (step D of round 4, a measurement between ledger lines, CONFIRMS only): the head's near end a full
                # space out from the last line read -> it touches the next line; half a space out -> that line runs through it
                dist = abs(float(rows[T0]) - float(rows[(bands[K][0] + bands[K][1]) // 2])) / sp
                dw = "touch" if dist >= 0.70 else ("through" if dist <= 0.55 else "unsure")
                end_fired = end_is_line(ka, +1)
                mine = "touch" if st2 else "through"
                out["r5_end"] = dict(stubs=len(st2), fired=bool(end_fired), dist=round(dist, 2), dw=dw, mine=mine)
                if not end_fired and mine == "through":
                    pass                                   # nothing at the head's edge: round 4's reading stands (clear_inner)
                elif dw != mine:
                    out["why"] = "r5:end_line_witnesses_disagree_" + mine + "_vs_" + dw; out["q_if_line"] = 2 * K + 1; return out
                if mine == "touch":
                    wit.append(("space", 0, 2 * K + 1, "line_at_end_touch"))
                else:
                    wit.append(("on", 0, 2 * K, "clear_inner"))
            else:
                if end_is_line(ka, +1):
                    out["why"] = "a_line_at_the_heads_staff_side_end_not_read"; out["q_if_line"] = 2 * K + 1; return out
                wit.append(("on", 0, 2 * K, "clear_inner"))
    if to is not None:
        wit.append(("space", n - 1, 2 * (to - 1) - 1, "touch_outer"))
    if R5 and GIVEN is not None and os.environ.get("R5_THRU", "1") == "1":
        # a line whose stubs stand at a head's middle places that head ON it (page-facts: a ledger THROUGH a head, stubs on both
        # sides, means the head is on it); a line the same head merely touches at its edge is then the next line in or out, and its
        # "space" reading is set aside (round 4 read both and fell silent, or let the touch win)
        thr_h = set(w[1] for w in wit if w[3].startswith("through"))
        aside = ("touch_inner", "touch_outer", "line_at_end_touch") + (("edge_inner", "edge_outer") if os.environ.get("R6_THRU_EDGE", "0") == "1" else ())
        drop = [w for w in wit if w[1] in thr_h and w[3] in aside]
        if drop: out["r5_set_aside"] = [w[3] for w in drop]; wit = [w for w in wit if w not in drop]
    if R5 and GIVEN is not None and os.environ.get("R6_OUTERMOST", "0") == "1":
        # r6 (Sean 2026-09-24: ledger lines exist only where there are notes): where a line runs THROUGH a head and the same head also
        # touches a line at its staff-side edge, and no head stands further out on this stem (no head ink in the head's columns beyond
        # it, out to the end of the search), the line through it is there for this head alone: the head is ON it. NEVER where any head
        # ink stands further out (the line may be that head's -- Brahms Horn 78, D3+D4: the upper head touches the staff and the
        # lower one's ledger crosses it).
        thr6 = set(w[1] for w in wit if w[3].startswith("through"))
        hits = [w for w in wit if w[1] in thr6 and w[3] in ("edge_inner", "touch_inner")]
        if hits and n == 1:
            beyond = [k for k in range(kb + 1, len(rows)) if hink[k] and not inband[k]]
            runs_b = runs_of(np.array(beyond)) if beyond else []
            out["m_beyond_H"] = round(max([b_ - a_ + 1 for a_, b_ in runs_b] or [0]) / H, 3)
            if not any(b_ - a_ + 1 >= 0.3 * H for a_, b_ in runs_b):
                out["r6_outermost"] = [w[3] for w in hits]; wit = [w for w in wit if w not in hits]
    if R5 and GIVEN is not None and os.environ.get("R5_MIDPAPER", "0") == "1":
        # "a head that only touches a line has paper beside its middle": a 'space' reading from a line at a head's edge stands only
        # where at least one side of that head's middle half shows no covering ink (paper, or a line's stub) -- with ink pressed
        # against both sides of its middle (beamed neighbours, a chord mate, an accidental) a line through it may be hidden
        def mid_open(hi):
            T, Bt = hs0[hi]; h = Bt - T
            zz = [k for k in range(int(T + 0.25 * h), int(T + 0.75 * h) + 1) if 0 <= k < len(rows)]
            # a stub on either side level with the middle is a line there (Sean: "on either side is enough"); covering ink on both
            # sides may hide one
            # (a stub stroke counts here when its own rows centre in the middle half -- the tail of the edge line's stub does not)
            for side in (kl, kr):
                ks_ = [k for k in range(max(0, int(T - lt)), min(len(rows), int(Bt + lt) + 1)) if side[k] == "stub"]
                for a_, b_ in (runs_of(np.array(ks_)) if ks_ else []):
                    if T + 0.25 * h <= (a_ + b_) / 2.0 <= T + 0.75 * h and b_ - a_ + 1 <= 2 * lt + 1: return False
            return any(all(side[k] != "covered" for k in zz) for side in (kl, kr))
        for w in wit:
            if w[0] == "space" and w[3] in ("edge_inner", "edge_outer", "touch_inner", "touch_outer", "line_at_end_touch") and not mid_open(w[1]):
                r5why.append("a_line_could_hide_at_the_heads_middle"); break
    out["wit"] = wit
    if r5why: out["why"] = "r5:" + r5why[0]; return out
    # a place is READ only from a line seen through a head or touched at its edge (his rulings); "paper between the last line and
    # the head" fixes where the stack starts but reads no place by itself
    if not [w for w in wit if w[3] != "clear_inner"]: out["why"] = "head_meets_no_line"; return out
    par = set(w[0] for w in wit)
    if len(par) > 1:
        out["why"] = "witnesses_disagree:" + "+".join(sorted(set(w[3] for w in wit))); return out
    par = par.pop()
    # the anchor: the innermost witness counted from the staff (lines inside heads further out may be covered and missed)
    anc = min(wit, key=lambda w: (w[1], {"touch_inner": 0, "clear_inner": 0, "line_at_end_touch": 0, "edge_inner": 0, "edge_meet": 2, "edge_outer": 3, "through": 1, "through_one_side": 1, "meet": 2, "touch_outer": 3}[w[3]]))
    q0 = anc[2] - 2 * anc[1]
    qs = [q0 + 2 * i for i in range(n)]
    # every other witness must agree; in a stack on lines an outer witness may count short by the covered lines inside (not looked for)
    for w in wit:
        qw = w[2] - 2 * w[1]
        if qw != q0:
            if par == "on" and qw < q0 and w[3].startswith("through") and (q0 - qw) // 2 <= w[1]: continue
            out["why"] = "witnesses_disagree_in_count"; out["qs_try"] = [q0, qw]; return out
    out["qs"] = qs
    i_t = None
    for si, (a, b) in enumerate(segs):
        if a <= k_mid <= b: i_t = si
    if i_t is None:
        i_t = min(range(n), key=lambda s: min(abs(k_mid - segs[s][0]), abs(k_mid - segs[s][1])))
    q = qs[i_t]
    if q < 0: out["why"] = "our_head_is_inside_the_staff"; return out
    if STEP >= 2 and n > 1 and ("through" not in anc[3]) and False: pass
    if carried:
        q_in = max(c[2] for c in carried)
        out["carried"] = [c[2] for c in carried]
        # heads on one stem that do not touch stand at least a fourth apart (Sean 12-23: "I can't imagine. 4th touching")
        if qs[0] - q_in < 3: out["why"] = "r6:carried_head_nearer_than_a_fourth"; return out
    out.update(ok=True, q=q, how="%s_%d_of_%d_anchor_%s" % (par, i_t, n, anc[3]), anchor=anc[3])
    return out


def F2_half_seen(a, b, kl, kr, inband, rows, B, cols_, tmax_):
    run = 0
    for k in range(a, b + 1):
        if inband[k]: run = 0; continue
        y = int(rows[k])
        thin = sum(1 for x in cols_ if B[y, x] and vrun(B, y, x)[0] <= tmax_)
        cand = kl[k] == "stub" or kr[k] == "stub" or thin >= F2.HALF * len(cols_)
        run = run + 1 if cand else 0
        if run >= 2: return True
    return False


def F2_hidden(a, b, kl, kr, inband, lt):
    best = run = 0
    for k in range(a, b + 1):
        if not inband[k] and kl[k] != "free" and kr[k] != "free": run += 1
        else: run = 0
        best = max(best, run)
    return best >= max(2, int(lt))


def hole_read(B, rows, ka, kb, raw, hl, hr, W, H, lt):
    """the holes in the mass: white areas closed by ink on every side, inside the head's columns. Two white areas that meet across
    nothing but one line's ink (a band's rows, in some column white straight above and below it) are ONE hole the line cuts: the line
    runs through that head. Returns [{k0,k1,cut:[band index]}] in row order (k = row index into `rows`)."""
    import cv2
    lo0, hi0 = sorted((int(rows[ka]), int(rows[kb])))
    # the ring's thin top and bottom may not count as head ink row by row: look half a head further each way for the ring's close
    lo = max(0, int(lo0 - 0.5 * H)); hi = min(B.shape[0] - 1, int(hi0 + 0.5 * H))
    sgn = 1 if rows[-1] > rows[0] else -1
    xa = int(hl - 0.1 * W); xb = int(hr + 0.1 * W) + 1
    sub = B[lo:hi + 1, xa:xb]
    wht = (~sub).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(wht, connectivity=4)
    keep = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if x == 0 or y == 0 or x + w >= wht.shape[1] or y + h >= wht.shape[0]: continue
        if a < F2.HOLE_MIN * W * H: continue
        if y + lo > hi0 or y + h - 1 + lo < lo0: continue      # a hole wholly outside the mass is another head's
        keep.append(i)
    # merge across a band
    par = {i: i for i in keep}
    def fnd(i):
        while par[i] != i: i = par[i]
        return i
    cutby = {i: set() for i in keep}
    for bi, rb in enumerate(raw):
        ya, yb = sorted((int(rows[rb[0]]), int(rows[rb[1]])))
        ya -= 1; yb += 1
        if yb < lo or ya > hi: continue
        ym = (ya + yb) // 2 - lo
        if not (0 <= ym < wht.shape[0]): continue
        above, below = [], []
        for x in range(wht.shape[1]):
            if wht[ym, x]: continue
            # the white met right above and right below the line's own ink: the line's ink here is no thicker than a line
            uu = ym
            while uu >= 0 and not wht[uu, x] and ym - uu <= lt + 1: uu -= 1
            vv = ym
            while vv < wht.shape[0] and not wht[vv, x] and vv - ym <= lt + 1: vv += 1
            if 0 <= uu and wht[uu, x] and lab[uu, x] in par: above.append((x, lab[uu, x]))
            if vv < wht.shape[0] and wht[vv, x] and lab[vv, x] in par: below.append((x, lab[vv, x]))
        # a slanted hole crosses the line on a slant: its two halves meet the line within a line's thickness of one another
        for xa_, la in above:
            for xb_, lb in below:
                if la != lb and abs(xa_ - xb_) <= lt:
                    ra, rb2 = fnd(la), fnd(lb)
                    if ra != rb2: par[rb2] = ra
                    cutby[la].add(bi); cutby[lb].add(bi)
    groups = {}
    for i in keep:
        groups.setdefault(fnd(i), []).append(i)
    res = []
    for g, mem in groups.items():
        y0 = min(st[i][1] for i in mem) + lo; y1 = max(st[i][1] + st[i][3] - 1 for i in mem) + lo
        cut = sorted(set().union(*[cutby[i] for i in mem])) if len(mem) > 1 else []
        k0 = int(round(sgn * (y0 - rows[0]))); k1 = int(round(sgn * (y1 - rows[0])))
        k0, k1 = sorted((k0, k1))
        res.append(dict(k0=k0, k1=k1, cut=cut))
    return sorted(res, key=lambda h: h["k0"])


def place_r2(out, rows, bands, raw, ka, kb, n, k_mid, kl, kr, inband, cols_, B, tmax_, lt, sz, holes):
    """STEP 1 only: round 2's placement with the head count from holes/waists in place of the height"""
    inside = []; touch_a = touch_b = None
    for bi, b in enumerate(bands):
        rb = raw[bi]
        if rb[0] - ka >= F2.LIN * lt and kb - rb[1] >= F2.LIN * lt: inside.append(bi)
        elif ka <= b[1] + 1 and rb[0] - ka < F2.LIN * lt and kb > rb[1]: touch_a = bi
        elif kb >= b[0] - 1 and kb - rb[1] < F2.LIN * lt and ka < rb[0]: touch_b = bi
    m = len(inside)
    if m and any(b2 - b1 != 1 for b1, b2 in zip(inside, inside[1:])):
        out["why"] = "lines_inside_not_in_order"; return out
    if m == n: slots = [("on", bi) for bi in inside]
    elif m == n - 1:
        if m: first = inside[0] - 1
        elif touch_a is not None: first = touch_a
        elif touch_b is not None: first = touch_b - 1
        else: out["why"] = "head_meets_no_line"; return out
        slots = [("space", first + i) for i in range(n)]
    else:
        out["why"] = "heads_and_lines_do_not_fit"; out["m"] = m; return out
    qs = [2 * (bi - 1) if kind == "on" else 2 * (bi - 1) + 1 for kind, bi in slots]
    def where(kind, bi):
        if kind == "on": return (bands[bi][0] + bands[bi][1]) / 2.0
        if bi + 1 < len(bands): return (bands[bi][1] + bands[bi + 1][0]) / 2.0
        return bands[bi][1] + 0.5 * sz.get("Hb", 1.0)
    i_t = min(range(n), key=lambda i: abs(where(*slots[i]) - k_mid))
    q = qs[i_t]
    if q < 0: out["why"] = "our_head_is_inside_the_staff"; return out
    if F2_half_seen(bands[1][1] + 1, ka - 1, kl, kr, inband, rows, B, cols_, tmax_):
        out["why"] = "a_stroke_between_staff_and_head_not_read_as_a_line"; return out
    if F2_hidden(bands[1][1] + 1, ka - 1, kl, kr, inband, lt):
        out["why"] = "a_line_could_hide_between_staff_and_head"; return out
    out.update(ok=True, q=q, qs=qs, how="r2place_%s_%d_of_%d" % (slots[i_t][0], i_t, n))
    return out
