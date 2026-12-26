"""ROADMAP 2.623 round 6 -- THE TREMOLO SLASH READ IN SEAN'S ORDER, FROM INK (STAGED GATHER; switch `OMR_SLASH_READ_IN_ORDER_BY_INK`, LANDED ON 2026-12-23, default ON, a deny-list:
0 / empty / false / no / off disables it; `page_tremolo.in_order_enabled`). Switched off: nothing here is called.


Sean's words (quoted with what they answered):
  2026-10-16, his reading order: notehead, stem, beam or flag, chords sharing a stem, then a tremolo slash.
  2026-11-18: "We use the boxes to identify something, but then claim only the ink. And when joining things or separating things, we use the ink to
               distinguish or connect, not the boxes."
  2026-12-22 (shown twelve full-size Litolff slashes and asked what makes them one mark): "the angle width are different on almost all of those. I just
               know that it is a rectangular shape with some sort of slant on both sides, of the stem. But it's not connected to any other stems and any
               other shapes that are rounded or look different than that are not a part of the slash."
  2026-12-23: "Keep the slash lane going. We need to figure out order and how to use ink instead of boxes. It shouldn't be confused with hollow notehead
               that are disconnected because they only run in one side of the stem - slashes are on both sides"

THE CAUSE (ROADMAP 2.623 rounds 4-5, ledger FINDINGS): the slash was read BEFORE the head claim but AFTER the page head read, and its claim was checked by
detector boxes (`held_boxes`, `head_boxes`): it won by its turn and its boxes, not by its ink; where an earlier reader over-claimed (a dynamic's letter mask
running past the letter, a NARROWED key-change rectangle, a head whose ink the stroke map fused) the slash was lost, and where a page head stood wholly on
slash ink only the slash's earlier turn kept it from being a note.

WITH THE SWITCH ON (this module is a PORT of the frozen dry run, `l2623/r5/shape8_frozen.py` + `run8_frozen.py` with R8_FUSED R8_READONLY R8_LETTERS
R8_HEADEND on; no cut moved):
  * the slash is read and claims AFTER the head claim, the accidental ink and the beam ink (his order; `claim_order.TREMOLO_ORDER_WITH`);
  * it gives way to earlier marks by their CLAIMED INK, and only a READ claim takes ink (a NARROWED claim may narrow a box, never refuse: `claims.py`);
    `held_boxes`, `HELD_SHARE_MIN` and the detector head boxes are not consulted;
  * the head's turn (`page_heads.file_one_claims`) declines a head when two thirds of its own ink lies on a straight slanted bar crossing a stem
    (`head_turn`), and a head the stroke map fused holds the read ink inside its oval;
  * the stem's head end is where a claimed head stands (`head_end_verdict(..., heads=...)`);
  * the beam ink is read before any slash claim stands (his order: beam, then slash), so `beam_ink`'s 2.407 r6 rule ("a slash is not a beam") has no
    slash claim to set aside there. OURS, measured on the full-size p5 replay: handing it the head turn's bars instead moved four stems' beam readings
    (three to "cannot tell"), handing it nothing moved one (to "cannot tell"); nothing is handed.
Switch unset: nothing here runs; `page_tremolo`, `page_heads`, `word_ink`, `beam_ink`, `claim_order` and `gather` run exactly as before.

WHAT EACH VALUE IS READ FROM (the brief's "ink or box"): the staff space and line thickness -- the page's staff finder (ink); the stem's width and centre
line -- the stem's own ink on the rows where it shows plainly (`slash_stem_axis`, ink; the stroke's box only says where to look); the bar's pieces, its
edges, thickness, slant, ends and the bridge across the stem -- the bar's own ink (`slash_side_tracks`, `slash_bridge_fill`); what an earlier mark holds --
the ink its claim names (page strokes, letter runs) or, for a claim that names only a rectangle, the ink inside that rectangle (a BOX, counted as such by
the ledger FINDINGS, rounds 4-5); a head's ink -- its claimed page strokes, or for a fused head the read ink inside the ellipse of its oval (the oval is
measured from the head's ink by the head reader; the ellipse is where to look, the pixels counted are ink); the stem's ends -- the stroke's box ends (BOX,
as today), and which end is the head's -- a claimed head's INK standing against it.
"""
from __future__ import annotations

import os
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .page_tremolo import (END_WINDOW_SP, END_ZONE_SP, NEIGHBOUR_SPACES, OWNER, SOURCE, UNIT, claim_area, head_end_verdict, lines_aside,
                           own_strokes_by_ink, stem_core_enabled, stems_of, wedges_of, in_order_enabled)

DERIVED_CHECK = False

#: the owners whose READ claims a slash gives way to (the frozen dry run's `EARLY`); the heads are added at the slash's turn from their own claims
IN_ORDER_EARLY = ("key_signature", "clef", "leading_column", "meter", "word", "bracket", "rest", "whole_rest", "accidental_ink", "arc", "hairpin")
#: the head's turn: a head is declined (claims nothing) where two thirds or more of its own ink lies on the bar's band. OURS, measured on full-size Litolff
#: pp 1, 3 (heads read on slashes 0.76-1.00, the one real hollow head beside a bar 0.48) -- a cut set on our pages: it may only narrow.
HEAD_DECLINE_SHARE = 0.667
#: the bridge across the stem (round 4, OURS: real slashes at least 0.62, inventions at most 0.47; set on our pages, so it may only NARROW): the emptiest
#: column between the bar's two pieces holds ink over at least half the bar's own band
BRIDGE_MIN = 0.5
#: an upright an earlier claim holds (half its printed pixels claimed) is not a stem (the register's cover cut, `claims.INSIDE_SHARE_MIN`)
HELD_UPRIGHT_SHARE = 0.5
#: a column of a bar's piece whose ink is this much claimed by an earlier mark is set aside (the bar is not seeded there; its band is followed through it)
CLAIMED_COLUMN_SHARE = 0.5
#: the reach either side of the stem the pieces are followed (spaces)
SIDE_MAX_SP = 3.0
#: a stem shorter than this (spaces) carries no slash claim
IN_ORDER_STEM_MIN_SP = 2.5
#: memory only (never saved): what the head's turn leaves for the slash's turn (`pws.<attr>`)
TURN_ATTR = "slash_turn_in_order"


def _runs1(col: Any) -> List[Tuple[int, int]]:
    import numpy as np
    d = np.diff(np.concatenate([[0], np.asarray(col, np.int8), [0]]))
    return list(zip(np.where(d == 1)[0].tolist(), np.where(d == -1)[0].tolist()))


def slash_line_rows(printed: Any, read_ink: Any, sp: float) -> Any:
    """Where a thin level line (a staff or ledger line, set aside from the read ink) runs THROUGH a mark: the row has line ink within 1.5 spaces to the
    left AND to the right (ink). Used only to trim a line off the end of a column run (a line touching a bar's edge is the line's crossing). Pure."""
    import numpy as np
    removed = printed & ~read_ink
    H, W = removed.shape
    D = int(round(1.5 * sp))
    xs = np.arange(W, dtype=np.int32)[None, :]
    big = np.int32(1 << 30)
    lastL = np.where(removed, xs, -big)
    np.maximum.accumulate(lastL, axis=1, out=lastL)
    okL = (xs - lastL) <= D
    del lastL
    lastR = np.where(removed[:, ::-1], xs, -big)
    np.maximum.accumulate(lastR, axis=1, out=lastR)
    okR = ((xs - lastR) <= D)[:, ::-1]
    return okL & okR & read_ink


def _trim(runs: Sequence[Tuple[int, int]], lm: Any, xx: int) -> List[Tuple[int, int, bool, bool]]:
    """Each run as (s, e, top_on_line, bottom_on_line): line rows at its two ends cut off (page-facts 2026-11-10: a line crossing a mark is its crossing)."""
    out = []
    for s, e in runs:
        tl = bl = False
        if lm is not None:
            while s < e and lm[s, xx]:
                s += 1
                tl = True
            while e > s and lm[e - 1, xx]:
                e -= 1
                bl = True
        if e > s:
            out.append((s, e, tl, bl))
    return out


def slash_stem_axis(ink: Any, box: Sequence[float], sp: float, thin_px: float) -> Optional[Tuple[float, float, float, float]]:
    """The stem's own width and centre line, read on the rows where the upright shows plainly (a run no wider than a thin stem): `(w, a, b, plain)` with
    centre x = a*y + b (INK; the stroke's box says where to look), or None (not an upright). Never the page median; never the crossing's rows. Pure."""
    import numpy as np
    H, W = ink.shape
    x, y, w, h = [int(round(v)) for v in box]
    mid = x + w / 2.0
    lo, hi = max(0, x - 6), min(W, x + w + 6)
    ys, ws, cs = [], [], []
    for yy in range(max(0, y), min(H, y + h)):
        best = None
        for s, e in _runs1(ink[yy, lo:hi]):
            s += lo
            e += lo
            if best is None or abs((s + e) / 2.0 - mid) < abs((best[0] + best[1]) / 2.0 - mid):
                best = (s, e)
        if best and best[1] - best[0] <= thin_px:
            ys.append(yy)
            ws.append(best[1] - best[0])
            cs.append((best[0] + best[1]) / 2.0)
    if len(ys) < max(4, 0.15 * h):
        return None
    ws_ = np.array(ws, float)
    sw = float(np.median(ws_))
    ys_, cs_ = np.array(ys, float), np.array(cs, float)
    if len(ys_) >= 4 and ys_.max() - ys_.min() >= 0.5 * h:
        a, b = np.polyfit(ys_, cs_, 1)
    else:
        a, b = 0.0, float(np.median(cs_))
    if abs(a) > 0.15:
        return None
    return sw, float(a), float(b), float(len(ys_)) / max(1.0, float(h))


def slash_rejoin_cut_stems(ink: Any, stems: Sequence[Tuple[int, Tuple[float, float, float, float]]], sp: float) -> Dict[int, Tuple[int, Tuple[float, float, float, float]]]:
    """A stem the stroke map cut round a slash -- the piece above and the piece below on the same columns, the gap between them ink at the stem's column on
    every row (INK) -- is one stem. `{ordinal: (partner, joined box)}`. Pure."""
    out: Dict[int, Tuple[int, Tuple[float, float, float, float]]] = {}
    vs = sorted(stems, key=lambda t: t[1][1])
    for i, (o1, b1) in enumerate(vs):
        c1 = b1[0] + b1[2] / 2.0
        for o2, b2 in vs[i + 1:]:
            gap = b2[1] - (b1[1] + b1[3])
            if gap > 1.5 * sp or gap < 1:
                continue
            c2 = b2[0] + b2[2] / 2.0
            if abs(c1 - c2) > max(b1[2], b2[2], 3):
                continue
            cx = int(round((c1 + c2) / 2.0))
            ya, yb = int(b1[1] + b1[3]), int(b2[1])
            col = ink[max(0, ya):yb, max(0, cx - 1):cx + 2].any(axis=1)
            if col.size and col.all():
                jb = (min(b1[0], b2[0]), b1[1], max(b1[0] + b1[2], b2[0] + b2[2]) - min(b1[0], b2[0]), b2[1] + b2[3] - b1[1])
                out[o1] = (o2, jb)
                out[o2] = (o1, jb)
    return out


def _claimed_share(eb: Any, xx: int, s: int, e: int) -> float:
    """The share of the column run's own pixels (rows s..e at column xx) that an earlier claim's INK holds (`eb`, bool page mask). Pure."""
    if eb is None or e <= s:
        return 0.0
    col = eb[int(s):int(e), int(xx)]
    return float(col.mean()) if col.size else 0.0


def slash_side_tracks(ink: Any, axis: Tuple[float, ...], box: Sequence[float], side: str, sp: float, line_px: float, limit: int,
                      lm: Any = None, eb: Any = None) -> Tuple[List[Dict[str, Any]], int]:
    """The bar's pieces on one side of the stem (INK), found a stem width out from the stem's edge and followed outward along their own slant; a column
    whose ink an earlier mark claims, or taller ink (a head, a letter), is set aside and the bar's own band followed through it. Each track's `pts`:
    `(x, top, bottom, kind, top_on_line, bottom_on_line)`, kind c clean / t thinning / m through other ink. Pure."""
    import numpy as np
    H, W = ink.shape
    sw, a, b = axis[:3]
    x, y, w, h = box
    d = -1 if side == "L" else 1
    ya, yb = int(max(0, y - 0.6 * sp)), int(min(H, y + h + 0.6 * sp))
    ycen = (ya + yb) / 2.0
    edge = (a * ycen + b) + d * (sw / 2.0)
    g = max(2, int(round(sw)))
    x0 = int(round(edge + d * g))
    max_bar = 1.4 * sp
    min_bar = 1.5 * line_px
    seed_cols = max(1, int(round(0.5 * sp)))
    tracks: List[Dict[str, Any]] = []
    for dx in range(0, limit):
        xx = x0 + d * dx
        if not (0 <= xx < W):
            break
        col = ink[ya:yb, xx]
        runs = _trim([(s + ya, e + ya) for s, e in _runs1(col)], lm, xx)
        used = set()
        for t in tracks:
            if not t["alive"]:
                continue
            hist, h0 = t["hist"], t["h0"]
            if len(hist) >= 4:
                xs = np.array([p[0] for p in hist[-16:]], float)
                cy = np.array([p[1] for p in hist[-16:]], float)
                m, k = np.polyfit(xs, cy, 1)
                c = m * xx + k
                pa, pb = c - h0 / 2.0, c + h0 / 2.0
            else:
                pa, pb = t["last"]
            best = None
            for ri, (s, e, _tl, _bl) in enumerate(runs):
                ov = min(e, pb) - max(s, pa)
                if ov > 0 and (best is None or ov > best[2]):
                    best = (s, e, ov, ri)
            if best is None:
                t["alive"] = False
                continue
            s, e, ov, ri = best
            tl, bl = runs[ri][2], runs[ri][3]
            if (e - s) > h0 + 1.5 * line_px or _claimed_share(eb, xx, s, e) >= CLAIMED_COLUMN_SHARE:
                band = ink[int(max(0, pa)):int(min(H, pb)), xx]
                if band.size == 0 or band.mean() < 0.9:
                    t["alive"] = False
                    continue
                t["pts"].append((xx, pa, pb, "m", True, True))
                t["merged_run"] += 1
                if t["merged_run"] > 1.2 * sp:
                    t["alive"] = False
                continue
            t["merged_run"] = 0
            used.add(ri)
            if (e - s) < h0 - 1.5 * line_px:          # thinning: its end -- a square-cut end thins over at most half its own height
                t["thin_run"] = t.get("thin_run", 0) + 1
                if t["thin_run"] > 0.5 * h0:
                    t["alive"] = False
                    continue
                t["pts"].append((xx, s, e, "t", tl, bl))
                t["last"] = (s, e)
                continue
            t["thin_run"] = 0
            t["pts"].append((xx, s, e, "c", tl, bl))
            t["hist"].append((xx, (s + e) / 2.0))
            t["last"] = (s, e)
        if dx < seed_cols:
            for ri, (s, e, tl, bl) in enumerate(runs):
                if ri in used:
                    continue
                if min_bar <= (e - s) <= max_bar and _claimed_share(eb, xx, s, e) < CLAIMED_COLUMN_SHARE \
                        and not any(t["alive"] and t["last"][0] < e and t["last"][1] > s for t in tracks):
                    tracks.append(dict(pts=[(xx, s, e, "c", tl, bl)], hist=[(xx, (s + e) / 2.0)], h0=e - s, last=(s, e), alive=True, merged_run=0, seed=dx))
        if dx >= seed_cols and not any(t["alive"] for t in tracks):
            break
    for t in tracks:
        t["hit_limit"] = t["alive"]
        while t["pts"] and t["pts"][-1][3] == "m":
            t["pts"].pop()
    return tracks, x0


def _edge_fit(pts: Sequence[Tuple[Any, ...]]) -> Tuple[float, float, float, float, float, float]:
    """Top and bottom edge lines, each fitted only on the columns where that edge is not on a line's rows. Pure."""
    import numpy as np

    def one(i: int, flag: int) -> Tuple[float, float, float]:
        q = [p for p in pts if not p[flag]] or list(pts)
        X = np.array([p[0] for p in q], float)
        Y = np.array([p[i] for p in q], float)
        if len(set(X.tolist())) < 2:
            return 0.0, float(Y.mean()), 0.0
        m, k = np.polyfit(X, Y, 1)
        return m, k, float(np.sqrt(np.mean((m * X + k - Y) ** 2)))
    mt, kt, rt = one(1, 4)
    mb, kb, rb = one(2, 5)
    return mt, kt, mb, kb, rt, rb


def _end_taper(pts: Sequence[Tuple[Any, ...]], h_med: float) -> float:
    n = 0
    for p in reversed(pts):
        if p[3] == "m":
            break
        if p[2] - p[1] < 0.7 * h_med:
            n += 1
        else:
            break
    return n / max(1.0, h_med)


def slash_bridge_fill(ink: Any, L: Sequence[Tuple[Any, ...]], R: Sequence[Tuple[Any, ...]]) -> float:
    """ROUND 4, the one-side-or-both test (Sean 2026-12-23, "slashes are on both sides"; ours: ONE bar running on through the stem): the emptiest column
    between the two pieces' inner ends, as the share of the bar's own band (the line through both pieces' column centres, the pieces' own median height)
    that is INK. 1.0 where the pieces touch. A bar is read only where this is at least `BRIDGE_MIN` (0.5, OURS, set on our pages: it may only NARROW --
    it refuses a mark the shape test would take, never makes one). NEVER paper between the bar and the stem; never a mark on one side only. Pure."""
    import numpy as np
    L = [p for p in L if p[3] == "c"] or list(L)
    R = [p for p in R if p[3] == "c"] or list(R)
    if not L or not R:
        return 0.0
    pts = [(p[0], (p[1] + p[2]) / 2.0) for p in list(L) + list(R)]
    X = np.array([p[0] for p in pts], float)
    Y = np.array([p[1] for p in pts], float)
    if len(set(X.tolist())) < 2:
        return 0.0
    m, k = np.polyfit(X, Y, 1)
    th = float(np.median([p[2] - p[1] for p in list(L) + list(R)]))
    xl = max(p[0] for p in L)
    xr = min(p[0] for p in R)
    best = 1.0
    for x in range(int(xl) + 1, int(xr)):
        c = m * x + k
        a, b = int(round(c - th / 2.0)), int(round(c + th / 2.0))
        col = ink[max(0, a):max(0, b), x]
        best = min(best, float(col.mean()) if col.size else 0.0)
    return best


def slash_read_stem(ink: Any, box: Sequence[float], sp: float, line_px: float, thin_px: float, lm: Any = None, eb: Any = None) -> Tuple[List[Dict[str, Any]], Any]:
    """Every slash across this stem, each with a `reason` (None = a slash): a tremolo slash is ONE straight-edged slanted bar that runs on through ONE stem
    -- its piece left of the stem and its piece right of it one band, ink unbroken from each piece into the stem; straight parallel edges, its thickness
    kept, slanted, thinner than a head, ending in paper before another stem. NEVER: ink an earlier mark has claimed (`eb`), a bar that bends at the stem,
    paper between the bar and the stem, a mark on one side only. Every size is the page's own (staff space, line thickness) or the mark's own (the stem's
    width, the bar's thickness). Pure."""
    import math
    import numpy as np
    axis = slash_stem_axis(ink, box, sp, thin_px)
    if axis is None:
        return [dict(reason="S1_stem_not_seen")], None
    sw, a, b, plain = axis
    x, y, w, h = box
    cxm = a * (y + h / 2.0) + b
    lim = int(SIDE_MAX_SP * sp)
    T = {side: slash_side_tracks(ink, axis, box, side, sp, line_px, lim, lm, eb)[0] for side in ("L", "R")}
    out: List[Dict[str, Any]] = []
    cands = []
    for i, lt in enumerate(T["L"]):
        lc = [p for p in lt["pts"] if p[3] == "c"]
        if len(lc) < 3:
            continue
        for j, rt in enumerate(T["R"]):
            rc = [p for p in rt["pts"] if p[3] == "c"]
            if len(rc) < 3:
                continue
            pts = lc + rc
            fitted = _edge_fit(pts)

            def own(cl: Sequence[Tuple[Any, ...]]) -> Optional[Tuple[float, float]]:
                if len(set(p[0] for p in cl)) < 2:
                    return None
                a1, b1, a2, b2, _r1, _r2 = _edge_fit(cl)
                return (a1 + a2) / 2.0, (b1 + b2) / 2.0
            ol, orr = own(lc), own(rc)
            if ol is None or orr is None:
                continue
            ycl = ol[0] * cxm + ol[1]
            ycr = orr[0] * cxm + orr[1]
            vth = float(np.median([p[2] - p[1] for p in pts if not (p[4] or p[5])] or [p[2] - p[1] for p in pts]))
            cands.append((abs(ycl - ycr) / max(1.0, vth), i, j, pts, fitted, vth, ol, orr))
    cands.sort(key=lambda c: max(c[4][4], c[4][5]))      # the two pieces that make ONE straight bar across the stem are paired first, each used once
    usedL, usedR = set(), set()
    for miss_n, i, j, pts, (mt, kt, mb, kb, r1, r2), vth, ol, orr in cands:
        if i in usedL or j in usedR:
            continue
        lt, rt = T["L"][i], T["R"][j]
        lc = [p for p in lt["pts"] if p[3] == "c"]
        rc = [p for p in rt["pts"] if p[3] == "c"]
        rec: Dict[str, Any] = dict(reason=None, stem_w=sw, plain=round(plain, 2), miss=round(miss_n, 2), n_left=len(T["L"]), n_right=len(T["R"]))
        usedL.add(i)
        usedR.add(j)
        x0 = float(min(p[0] for p in lt["pts"] + rt["pts"]))
        x1 = float(max(p[0] for p in lt["pts"] + rt["pts"]))
        m = (mt + mb) / 2.0
        ang = math.degrees(math.atan(abs(m)))
        Hs = np.array([p[2] - p[1] for p in pts if not (p[4] or p[5])] or [p[2] - p[1] for p in pts], float)
        med = float(np.median(Hs))
        keep = float(np.mean(np.abs(Hs - med) <= 1.5 * line_px))
        thick = vth * math.cos(math.atan(m))
        rise = abs(m) * (x1 - x0)
        hl = float(np.median([p[2] - p[1] for p in lc]))
        hr = float(np.median([p[2] - p[1] for p in rc]))
        ycen = ((mt + mb) * ((x0 + x1) / 2.0) + (kt + kb)) / 2.0
        kc = (kt + kb) / 2.0
        rec.update(angle=round(ang, 1), resid=round(max(r1, r2) / line_px, 2), keep=round(keep, 2), thick_lines=round(thick / line_px, 2),
                   rise_lines=round(rise / line_px, 2), taper=(round(_end_taper(lt["pts"], med), 2), round(_end_taper(rt["pts"], med), 2)),
                   slope_lr=(round(ol[0], 3), round(orr[0], 3)), len_lr=(len(lt["pts"]), len(rt["pts"])), hit=(lt["hit_limit"], rt["hit_limit"]),
                   box=[x0, float(min(p[1] for p in pts)), x1 + 1, float(max(p[2] for p in pts))], y=round(ycen, 1),
                   centreline=[x0, round(float(m * x0 + kc), 1), x1, round(float(m * x1 + kc), 1)], thickness_px=round(float(thick), 1),
                   angle_deg=round(ang, 1), thickness_ratio=round(float(thick / line_px), 3) if line_px else None,
                   _runs=[(int(p[0]), int(p[1]), int(p[2])) for p in lt["pts"] + rt["pts"] if p[3] == "c"],
                   _L=[(int(p[0]), int(p[1]), int(p[2])) for p in lt["pts"]], _R=[(int(p[0]), int(p[1]), int(p[2])) for p in rt["pts"]])
        f = []
        if lt["hit_limit"] or rt["hit_limit"]:
            f.append("S5_runs_on_to_another_stem")
        if max(r1, r2) > line_px / 2.0:
            f.append("S3_edges_not_straight")
        if keep < 0.8:
            f.append("S3_thickness_not_kept")
        if thick < 1.5 * line_px:
            f.append("S3_too_thin")
        if thick >= sp:
            f.append("S3_as_thick_as_a_head")
        if rise <= line_px or ang >= 60:
            f.append("S3_not_slanted")
        lcn, rcn = len(lc), len(rc)
        if ol[0] * orr[0] < 0 and min(lcn, rcn) >= vth:
            f.append("S3_bends_at_the_stem")
        if abs(hl - hr) > 1.5 * line_px:
            f.append("S3_sides_differ_in_thickness")
        br = slash_bridge_fill(ink, lt["pts"], rt["pts"])
        rec["bridge"] = round(br, 2)
        if br < BRIDGE_MIN:
            f.append("S7_paper_between_bar_and_stem")
        rec["fails"] = f
        rec["reason"] = f[0] if f else None
        out.append(rec)
    if not out:
        out.append(dict(reason="S2_no_pair", n_left=len(T["L"]), n_right=len(T["R"])))
    return out, axis


def slash_touches_a_stem(pts: Sequence[Tuple[int, int, int]], near: Sequence[Tuple[float, float, float, float]], line_px: float, ink: Any = None,
                         sp: float = 30.0) -> bool:
    """A tracked column of the bar lies on another stem's columns, on that stem's rows (or within half a space past its end), or joined to that stem's end
    by unbroken ink in the stem's own column (a beam on a stem's tip: the stroke map may stop the stem short of the beam). INK, the stems' boxes say where. Pure."""
    for sx, sy, sw, sh in near:
        cx = int(round(sx + sw / 2.0))
        for px, a, b in pts:
            if not (sx - 1 <= px <= sx + sw):
                continue
            if b > sy - 0.5 * sp and a < sy + sh + 0.5 * sp:
                return True
            if ink is not None:
                if b <= sy and sy - b <= sp and ink[int(b):int(sy) + 1, cx].all():
                    return True
                if a >= sy + sh and a - (sy + sh) <= sp and ink[int(sy + sh):int(a) + 1, cx].all():
                    return True
    return False


def slash_bar_pixels(s: Dict[str, Any], shape: Tuple[int, int]) -> Any:
    """The bar's own band: between its fitted top and bottom edges, over its whole length -- both pieces, the gap to the stem and the stem's own columns --
    one pixel of slack each side (from the bar's INK runs, never a box). Pure."""
    import numpy as np
    m = np.zeros(shape, bool)
    pts = list(s.get("_L") or ()) + list(s.get("_R") or ())
    if not pts:
        return m
    X = np.array([p[0] for p in pts], float)
    T = np.array([p[1] for p in pts], float)
    Bt = np.array([p[2] for p in pts], float)
    if len(set(X.tolist())) < 2:
        return m
    mt, kt = np.polyfit(X, T, 1)
    mb, kb = np.polyfit(X, Bt, 1)
    for x in range(int(X.min()), int(X.max()) + 1):
        a, b = int(round(mt * x + kt)) - 1, int(round(mb * x + kb)) + 2
        m[max(0, a):max(0, b), x] = True
    return m


def head_oval_ink(oval: Sequence[float], read_ink: Any) -> Any:
    """A head the head reader READ whose ink the stroke map fused into another stroke (a staff line and its neighbours) holds no stroke of its own; its ink
    is the read INK inside the ellipse of its oval (the oval is measured from the head's ink by the head reader: where to look). Pure."""
    import numpy as np
    m = np.zeros(read_ink.shape, bool)
    x0, y0, x1, y1 = [int(round(v)) for v in oval]
    x0, y0 = max(0, x0), max(0, y0)
    if x1 <= x0 or y1 <= y0:
        return m
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    cx, cy, ax, ay = (x0 + x1) / 2.0, (y0 + y1) / 2.0, max(1.0, (x1 - x0) / 2.0), max(1.0, (y1 - y0) / 2.0)
    e = (((xx - cx) / ax) ** 2 + ((yy - cy) / ay) ** 2) <= 1.0
    sub = read_ink[y0:y1 + 1, x0:x1 + 1]
    m[y0:y0 + sub.shape[0], x0:x0 + sub.shape[1]] = e[:sub.shape[0], :sub.shape[1]] & sub
    return m


def head_oval_ink_crop(oval: Sequence[float], read_ink: Any) -> Tuple[Any, Tuple[int, int]]:
    """`head_oval_ink` as the crop of its oval's window and that crop's origin `(y0, x0)` -- the same pixels, no page-sized mask (round 7). Pure."""
    import numpy as np
    x0, y0, x1, y1 = [int(round(v)) for v in oval]
    x0, y0 = max(0, x0), max(0, y0)
    if x1 <= x0 or y1 <= y0:
        return np.zeros((0, 0), bool), (y0, x0)
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    cx, cy, ax, ay = (x0 + x1) / 2.0, (y0 + y1) / 2.0, max(1.0, (x1 - x0) / 2.0), max(1.0, (y1 - y0) / 2.0)
    e = (((xx - cx) / ax) ** 2 + ((yy - cy) / ay) ** 2) <= 1.0
    sub = read_ink[y0:y1 + 1, x0:x1 + 1]
    return e[:sub.shape[0], :sub.shape[1]] & sub, (y0, x0)


def read_slashes_in_order(read_ink: Any, end_ink: Any, printed: Any, stems: Sequence[Tuple[int, Tuple[float, float, float, float]]], sp: float, line_px: float,
                          claimed: Any, lm: Any, heads: Any = None) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """Every stem of the page read for slashes (the frozen dry run's `read_all`): `read_ink` the page as printed with its thin level lines set aside,
    `end_ink` the page canvas the head-end blob test reads (as today), `printed` the page as printed, `claimed` the earlier claims' INK (bool page mask),
    `heads` the claimed heads' INK (None at the head's turn: the head end is then told by the ink blobs alone). Each record carries `reason` (None = a
    slash), `stem`, `stem_box`. After the shape: a stem shorter than `IN_ORDER_STEM_MIN_SP`, a bar meeting or running into another stem's ink, a bar at the
    stem's head end are refused. Pure."""
    from . import stroke_map as SM
    from .gather import _slash_runs_into_a_stem
    thin = SM.STEM_THIN_SPACES * sp
    joined = slash_rejoin_cut_stems(read_ink, stems, sp)
    wedged = wedges_of(stems, sp)
    seen = set()
    out: List[Dict[str, Any]] = []
    refs: Dict[str, int] = {}
    for ordn, box in stems:
        partner = None
        if ordn in joined:
            o2, jb = joined[ordn]
            if (min(ordn, o2), max(ordn, o2)) in seen:
                continue
            seen.add((min(ordn, o2), max(ordn, o2)))
            box, partner = jb, o2
        wd = {o2 for o2, _w, _s in wedged.get(ordn, ())}
        near = [b for (o, b) in stems if o != ordn and o != partner and o not in wd and abs((b[0] + b[2] / 2) - (box[0] + box[2] / 2)) <= NEIGHBOUR_SPACES * sp
                and b[1] <= box[1] + box[3] + sp and b[1] + b[3] >= box[1] - sp]
        got, _axis = slash_read_stem(read_ink, box, sp, line_px, thin, lm=lm, eb=claimed)
        for s in got:
            if s["reason"] is None and box[3] < IN_ORDER_STEM_MIN_SP * sp:
                s["reason"] = "S6_not_a_stem_too_short"
            if s["reason"] is None and slash_touches_a_stem(s["_L"] + s["_R"], near, line_px, printed, sp):
                s["reason"] = "S5_meets_another_stem"
            if s["reason"] is None and (_slash_runs_into_a_stem(read_ink, s["_L"], -1, near, sp) or _slash_runs_into_a_stem(read_ink, s["_R"], 1, near, sp)):
                s["reason"] = "S5_joins_another_stem"
            if "y" in s:
                s["end"] = head_end_verdict(end_ink, box, float(s["y"]), sp, heads=heads)
            if s["reason"] is None and s.get("end") == "refuse":
                s["reason"] = "S6_at_the_head_end"
            refs[str(s["reason"])] = refs.get(str(s["reason"]), 0) + 1
            s["stem"] = ordn
            s["stem_joined"] = partner
            s["stem_box"] = [float(v) for v in box]
            out.append(s)
    return out, refs


# ── the claims a slash gives way to: their INK, read from the log (only READ claims take ink) ──

def _claim_strokes(d: Dict[str, Any], v: Any) -> List[int]:
    """The page strokes a claim row names: `page_strokes`, its `own_ink`'s page strokes, and a `page_ink` row's value. Pure."""
    import re
    ps = list(d.get("page_strokes")) if isinstance(d.get("page_strokes"), list) else []
    oi = d.get("own_ink")
    if isinstance(oi, dict) and isinstance(oi.get("page_strokes"), list):
        ps += list(oi["page_strokes"])
    elif isinstance(oi, str) and "page_strokes" in oi:
        m = re.search(r"'page_strokes': \[([0-9, ]*)\]", oi)
        if m and m.group(1).strip():
            ps += [int(x) for x in m.group(1).split(",")]
    if d.get("unit") == "page_ink" and isinstance(v, list) and all(isinstance(x, int) for x in v):
        ps += v
    out = set()
    for x in ps:
        if isinstance(x, (list, tuple)) and x:
            x = x[0]
        if isinstance(x, (int, float)) and not isinstance(x, bool):
            out.add(int(x))
    return sorted(out)


def _claim_area(d: Dict[str, Any], v: Any) -> Optional[List[float]]:
    area = d.get("area") or d.get("rect") or d.get("extent")
    if area is None and isinstance(v, list) and len(v) == 4 and all(isinstance(x, (int, float)) for x in v):
        area = v
    if isinstance(area, (list, tuple)) and len(area) == 4 and all(isinstance(x, (int, float)) for x in area):
        return [float(x) for x in area]
    return None


def page_label(pm: Any, shape: Tuple[int, int]) -> Any:
    """The page map's strokes as one label image in its reduced frame (0 none, i + 1 stroke i), `page_heads._label_image`."""
    from .page_heads import _label_image
    return _label_image(pm, shape)


def strokes_ink(lab: Any, scale: float, ids: Sequence[int], shape: Tuple[int, int], window: Optional[Sequence[int]] = None) -> Any:
    """The page px pixels of the page strokes `ids` (the reduced-frame label brought back by nearest pixel), inside `window` (x0, y0, x1, y1) when given. Pure."""
    import numpy as np
    out = np.zeros(shape, bool)
    if not len(ids):
        return out
    x0, y0, x1, y1 = (0, 0, shape[1], shape[0]) if window is None else (max(0, int(window[0])), max(0, int(window[1])),
                                                                           min(shape[1], int(window[2])), min(shape[0], int(window[3])))
    if x1 <= x0 or y1 <= y0:
        return out
    ys = np.minimum((np.arange(y0, y1) * scale).astype(int), lab.shape[0] - 1)
    xs = np.minimum((np.arange(x0, x1) * scale).astype(int), lab.shape[1] - 1)
    sel = np.isin(lab, np.array(sorted(int(i) + 1 for i in ids)))
    out[y0:y1, x0:x1] = sel[ys][:, xs]
    return out


def strokes_ink_crop(lab: Any, scale: float, ids: Sequence[int], shape: Tuple[int, int], window: Sequence[int]) -> Tuple[Any, Tuple[int, int]]:
    """`strokes_ink(..., window=window)` as the crop of the window (clipped to the page) and its origin `(y0, x0)`: the same pixels, read only on the
    label rows and columns the window maps to -- no page-sized mask (round 7). Pure."""
    import numpy as np
    x0, y0, x1, y1 = max(0, int(window[0])), max(0, int(window[1])), min(shape[1], int(window[2])), min(shape[0], int(window[3]))
    if x1 <= x0 or y1 <= y0 or not len(ids):
        return np.zeros((max(0, y1 - y0), max(0, x1 - x0)), bool), (y0, x0)
    ys = np.minimum((np.arange(y0, y1) * scale).astype(int), lab.shape[0] - 1)
    xs = np.minimum((np.arange(x0, x1) * scale).astype(int), lab.shape[1] - 1)
    return np.isin(lab[ys][:, xs], np.array(sorted(int(i) + 1 for i in ids))), (y0, x0)


def earlier_claimed_ink(log: Any, page: int, lab: Any, scale: float, printed: Any) -> Tuple[Any, set, Dict[str, int]]:
    """The INK every earlier READ claim of `IN_ORDER_EARLY` holds on the page (bool page mask, inside the printed ink), the page strokes those claims name,
    and a count by how each claim names its ink. A claim that names page strokes holds their pixels; one that saved its letters' ink runs holds those; one
    that names ONLY a rectangle holds the ink inside it (a BOX: counted "rectangle"). A NARROWED or GUESSED claim holds nothing (it may narrow a box, never
    refuse it: the claim register's rule). A claim another claim `replaces` holds nothing."""
    import numpy as np
    from . import record as R
    from .record import Q, Scope
    rows = list(log.rows(Q.CLAIMED_AREA, R.page(page), scope=Scope.SELF_AND_DESCENDANTS))
    rep = {(r.detail or {}).get("replaces") for r in rows if (r.detail or {}).get("replaces")}
    mask = np.zeros(printed.shape, bool)
    ids: set = set()
    counts: Dict[str, int] = {}
    for r in rows:
        d = r.detail or {}
        if d.get("owner") not in IN_ORDER_EARLY or r.id in rep:
            continue
        if d.get("standing") != "READ":
            counts["not_read"] = counts.get("not_read", 0) + 1
            continue
        st = _claim_strokes(d, r.value)
        runs = d.get("letter_ink_runs") or []
        area = _claim_area(d, r.value)
        if st:
            ids.update(st)
            counts["strokes"] = counts.get("strokes", 0) + 1
        elif runs:
            for row, a, b in runs:
                if 0 <= row < printed.shape[0]:
                    mask[row, max(0, a):b + 1] = True
            counts["letter_runs"] = counts.get("letter_runs", 0) + 1
        elif area:
            x0, y0, x1, y1 = [int(round(v)) for v in area]
            mask[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True
            counts["rectangle"] = counts.get("rectangle", 0) + 1
    if ids:
        mask |= strokes_ink(lab, scale, sorted(ids), printed.shape)
    return mask & printed, ids, counts


def free_stems(stems: Sequence[Tuple[int, Tuple[float, float, float, float]]], ids: set, mask: Any, printed: Any) -> List[Tuple[int, Tuple[float, float, float, float]]]:
    """The uprights no earlier claim holds: an upright whose stroke an earlier claim names, or half of whose printed pixels it holds, is that mark's (INK). Pure."""
    out = []
    for o, b in stems:
        if o in ids:
            continue
        x, y, w, h = [int(round(v)) for v in b]
        px = printed[y:y + h, x:x + max(1, w)]
        if px.sum() > 0 and (mask[y:y + h, x:x + max(1, w)] & px).sum() / px.sum() >= HELD_UPRIGHT_SHARE:
            continue
        out.append((o, b))
    return out


def _page_inputs(pws: Any, pm: Any) -> Optional[Dict[str, Any]]:
    """What both turns read, built once per page and kept in memory on `pws` (never saved): the page as printed, its read ink (thin level lines aside), the
    line rows, the canvas the head-end test reads, the stroke label, the page's uprights, the staff space and line thickness."""
    import numpy as np
    have = getattr(pws, TURN_ATTR, None)
    if isinstance(have, dict) and have.get("pm") is pm:
        return have
    binary = getattr(getattr(pws, "page", None), "binary", None)
    canvas = getattr(getattr(pm, "assembly", None), "canvas", None)
    if pm is None or binary is None or canvas is None or not getattr(pm, "strokes", None):
        return None
    printed = binary == 0
    sp = float(pm.sp)
    thick = [float(getattr(s, "median_line_thickness_px", 0) or 0) for s in pws.staves]
    line_px = float(np.median([t for t in thick if t > 0])) if any(t > 0 for t in thick) else 0.0
    read_ink = lines_aside(printed, line_px, sp)
    ctx = dict(pm=pm, printed=printed, end_ink=(canvas == 0), read_ink=read_ink, lm=slash_line_rows(printed, read_ink, sp), lab=page_label(pm, printed.shape),
               scale=float(pm.scale), stems=stems_of(pm.strokes), sp=sp, line_px=line_px, bars=None, declined=[], fused_ink=None)
    try:
        setattr(pws, TURN_ATTR, ctx)
    except Exception:
        pass
    return ctx


def letters_not_through_a_stem(pws: Any, pm: Any, area: Sequence[float]) -> Any:
    """STEP 2 (the letter reader's give-back, `word_ink.letter_parts(not_letters=...)`): the INK of every straight slanted bar running on through a note's
    stem that crosses the dynamic's rectangle `area` -- the stems (page uprights) crossing the rectangle and running on a full space past its top or bottom
    (a stem, never a letter's upright), each read by the slash's own shape test with nothing handed in. The head-end test is the slash's, not the
    letter's: a straight slanted bar across a note's stem is no letter's stroke wherever it stands. None where nothing crosses (or no page map)."""
    ctx = _page_inputs(pws, pm)
    if ctx is None:
        return None
    sp, line_px, stems = ctx["sp"], ctx["line_px"], ctx["stems"]
    cross = stems_through_area(stems, area, sp)
    return bars_through_stems(ctx["read_ink"], cross, sp, line_px, ctx["lm"])


def stems_through_area(stems: Sequence[Tuple[int, Tuple[float, float, float, float]]], area: Sequence[float], sp: float) -> List[Tuple[int, Tuple[float, float, float, float]]]:
    """The uprights (stroke BOXES: where to look) crossing the rectangle `area` and running on a full space past its top or bottom -- a note's stem, never a
    letter's own upright. Pure."""
    return [(o, b) for o, b in stems if b[0] + b[2] >= area[0] - 2 and b[0] <= area[2] + 2 and b[1] < area[3] and b[1] + b[3] > area[1]
            and (b[1] <= area[1] - sp or b[1] + b[3] >= area[3] + sp)]


def bars_through_stems(read_ink: Any, cross: Sequence[Tuple[int, Tuple[float, float, float, float]]], sp: float, line_px: float, lm: Any) -> Any:
    """The INK band of every straight slanted bar the slash's shape test reads on the stems `cross` (no claim handed in, no head-end test). None = none. Pure."""
    import numpy as np
    from . import stroke_map as SM
    if not cross:
        return None
    out = np.zeros(read_ink.shape, bool)
    for _o, b in cross:
        got, _axis = slash_read_stem(read_ink, b, sp, line_px, SM.STEM_THIN_SPACES * sp, lm=lm, eb=None)
        for s in got:
            if s["reason"] is None:
                out |= slash_bar_pixels(s, out.shape)
    return out if out.any() else None


def head_turn(log: Any, pws: Any, pm: Any, heads: Sequence[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """STEP 1, the head's turn (`page_heads.file_one_claims` with the switch on): the bars that run on through a stem, read by the slash's shape test on the
    ink the earlier READ claims leave (nothing is claimed here), and each head's share of its own INK on a bar's band -- its page strokes, or for a head the
    stroke map fused (no stroke of its own) the read ink inside its oval. A notehead stands on ONE side of its stem (Sean 2026-12-23): a head with two thirds
    or more of its ink on such a bar is DECLINED (it claims nothing; its ink is left to the slash). NEVER a rounded head at its stem's end: its ink there
    is its oval's, not a bar's (the bar refuses at the head end, and a head whose ink lies mostly off the bar is kept). Returns `{declined: set of head
    ordinals, share: {ordinal: share}}` and keeps the bars in memory for the slash's turn; None where there is no page map."""
    import numpy as np
    ctx = _page_inputs(pws, pm)
    if ctx is None:
        return None
    p = int(getattr(pws.page, "page_index", 0))
    printed = ctx["printed"]
    mask, ids, counts = earlier_claimed_ink(log, p, ctx["lab"], ctx["scale"], printed)
    stems = free_stems(ctx["stems"], ids, mask, printed)
    got, _refs = read_slashes_in_order(ctx["read_ink"], ctx["end_ink"], printed, stems, ctx["sp"], ctx["line_px"], mask, ctx["lm"], heads=None)
    bars = [s for s in got if s["reason"] is None]
    bm = bars_mask(bars, printed.shape)
    inks = []
    for h in heads:
        st = list(h.get("strokes") or [])
        oval = h.get("oval")
        # ROUND 7 (the memory peak): each head's ink is kept as the crop of its own window with its origin -- never a page-sized mask per head
        # (round 6 kept one per head: 17.5 GB on full-size p5's 582 heads). The pixels are the same.
        if st:
            hp, org = strokes_ink_crop(ctx["lab"], ctx["scale"], st, printed.shape, _strokes_window(pm, st))
            hp &= printed[org[0]:org[0] + hp.shape[0], org[1]:org[1] + hp.shape[1]]
        elif oval:
            hp, org = head_oval_ink_crop(oval, ctx["read_ink"])
        else:
            continue
        inks.append((int(h["ordinal"]), hp, bool(st), org))
    declined, share, fused = heads_on_bars(inks, bm)
    ctx.update(bars=bm, declined=sorted(declined), fused_ink=fused, early_mask=mask, early_ids=ids, free_stems=stems, early_counts=counts)
    return dict(declined=declined, share=share, bars=len(bars))


def bars_mask(bars: Sequence[Dict[str, Any]], shape: Tuple[int, int]) -> Any:
    """The union of the read bars' own INK bands. Pure."""
    import numpy as np
    bm = np.zeros(shape, bool)
    for s in bars:
        bm |= slash_bar_pixels(s, shape)
    return bm


def heads_on_bars(inks: Sequence[Tuple[Any, ...]], bm: Any) -> Tuple[set, Dict[int, float], Any]:
    """STEP 1's decision on each head's own INK (`(ordinal, pixels, has strokes of its own)`, or with a fourth item `(y0, x0)`: `pixels` is then the crop
    of the page at that origin -- round 7, so no page-sized mask is held per head): its share on the bars' band `bm`; two thirds or more
    (`HEAD_DECLINE_SHARE`) -> declined. NEVER a rounded head at its stem's end (its ink is mostly its oval's, off the bar). Returns (declined ordinals,
    {ordinal: share}, the fused kept heads' oval ink -- held for the slash's turn). Pure."""
    import numpy as np
    declined: set = set()
    share: Dict[int, float] = {}
    fused = np.zeros(bm.shape, bool)
    for it in inks:
        o, hp, has_strokes = it[0], it[1], it[2]
        y0, x0 = it[3] if len(it) > 3 else (0, 0)
        hh, ww = hp.shape
        bsub = bm[y0:y0 + hh, x0:x0 + ww]
        n = int(hp.sum())
        sh = float((hp & bsub).sum()) / n if n else 0.0
        if sh > 0:
            share[o] = round(sh, 3)
        if sh >= HEAD_DECLINE_SHARE:
            declined.add(o)
        elif not has_strokes:
            fused[y0:y0 + hh, x0:x0 + ww] |= hp
    return declined, share, fused


def _strokes_window(pm: Any, ids: Sequence[int], pad: int = 3) -> List[int]:
    bs = [pm.strokes[i].box for i in ids if 0 <= int(i) < len(pm.strokes)]
    if not bs:
        return [0, 0, 0, 0]
    return [int(min(b[0] for b in bs)) - pad, int(min(b[1] for b in bs)) - pad, int(max(b[0] + b[2] for b in bs)) + pad + 1, int(max(b[1] + b[3] for b in bs)) + pad + 1]


def _heads_claimed_ink(log: Any, page: int, ctx: Dict[str, Any]) -> Tuple[Any, set]:
    """The claimed heads' INK: the page strokes each page head claim (`page_head_one`, READ) names, and the fused kept heads' oval ink the head's turn held."""
    from . import record as R
    from .record import Q, Scope
    from .page_heads import ONE_SOURCE, ONE_OWNER
    ids: set = set()
    for r in log.rows(Q.CLAIMED_AREA, R.page(page), scope=Scope.SELF_AND_DESCENDANTS):
        d = r.detail or {}
        if d.get("source") == ONE_SOURCE and d.get("owner") == ONE_OWNER and d.get("standing", "READ") == "READ":
            ids.update(int(i) for i in (d.get("page_strokes") or ()))
    hm = strokes_ink(ctx["lab"], ctx["scale"], sorted(ids), ctx["printed"].shape) & ctx["printed"] if ids else None
    fused = ctx.get("fused_ink")
    if hm is None:
        import numpy as np
        hm = np.zeros(ctx["printed"].shape, bool)
    if fused is not None:
        hm = hm | fused
    return hm, ids


def release_page_inputs(pws: Any) -> None:
    """ROUND 7: the page's working set (`_page_inputs`, eight page-sized arrays) is dropped once the slash's turn -- its last reader -- is done, so a
    page's memory is freed with the page (round 6 kept it on every page's `pws` for the whole run). Memory only."""
    try:
        if hasattr(pws, TURN_ATTR):
            delattr(pws, TURN_ATTR)
    except Exception:
        pass


def gather_in_order(log: Any, pws: Any, pm: Any, *, file: bool = True, progress: bool = False) -> Optional[Tuple[List[Dict[str, Any]], Dict[str, int]]]:
    """The slash's turn (`_gather_in_order`); afterwards the page's working set is released (round 7)."""
    try:
        return _gather_in_order(log, pws, pm, file=file, progress=progress)
    finally:
        release_page_inputs(pws)


def _gather_in_order(log: Any, pws: Any, pm: Any, *, file: bool = True, progress: bool = False) -> Optional[Tuple[List[Dict[str, Any]], Dict[str, int]]]:
    """STEP 3 + 5, the slash's turn with the switch on (AFTER the head claim, the accidental ink and the beam ink): every stem read for slashes on the ink the
    earlier READ claims and the claimed heads leave; the head end told by the claimed heads (step 4). A slash claims the page strokes its ink owns
    (`own_strokes_by_ink`) less any an earlier READ claim names -- those it MARKS (`marked`), never takes. Returns `(slashes, reasons)`."""
    import numpy as np
    from . import record as R
    from .record import Q, READERS, Scope
    from .gather import FRAME_PAGE
    t0 = time.time()
    ctx = _page_inputs(pws, pm)
    if ctx is None:
        return None
    p = int(getattr(pws.page, "page_index", 0))
    sub = R.page(p)
    printed = ctx["printed"]
    mask, ids, _counts = earlier_claimed_ink(log, p, ctx["lab"], ctx["scale"], printed)
    stems = free_stems(ctx["stems"], ids, mask, printed)
    hmask, _hids = _heads_claimed_ink(log, p, ctx)
    got, refs = read_slashes_in_order(ctx["read_ink"], ctx["end_ink"], printed, stems, ctx["sp"], ctx["line_px"], mask | hmask, ctx["lm"], heads=hmask)
    slashes = []
    for s in got:
        if s["reason"] is None:
            d = {k: v for k, v in s.items() if not k.startswith("_")}
            slashes.append(d)
    if not file:
        return slashes, refs
    held: Dict[int, str] = {}
    for r in log.rows(Q.CLAIMED_AREA, sub, scope=Scope.SELF_AND_DESCENDANTS):
        d = r.detail or {}
        if d.get("unit") == "page_ink" and d.get("standing", "READ") == "READ" and d.get("owner") != OWNER:
            for i in (d.get("page_strokes") or ()):
                held.setdefault(int(i), str(d.get("owner") or ""))
    boxes = [(float(s.box[0]), float(s.box[1]), float(s.box[0] + s.box[2]), float(s.box[1] + s.box[3])) for s in pm.strokes]
    for s in slashes:
        won_all = own_strokes_by_ink(s, pm, s["stem"])
        won = [i for i in won_all if i not in held]
        marked = [[i, held[i]] for i in won_all if i in held]
        area = claim_area(s["box"], [boxes[i] for i in won]) if stem_core_enabled() else [float(v) for v in s["box"]]
        log.observe(sub, Q.CLAIMED_AREA, won, reader=READERS.CV_PAGE_TREMOLO, frame=FRAME_PAGE, owner=OWNER, unit=UNIT, standing="READ", source=SOURCE,
                    how="slash_in_order_by_ink", page_strokes=won, contested=[], marked=marked, area=[round(float(v), 1) for v in area],
                    centreline=s.get("centreline"), stem=s["stem"], stem_box=s["stem_box"], angle_deg=s.get("angle_deg"), thickness_px=s.get("thickness_px"),
                    thickness_ratio=s.get("thickness_ratio"), end=s.get("end"))
    if progress:
        print("  gather page tremolo in order (2.623) p%s: %d slashes of %d stems (%d held by earlier ink), heads declined %d, refusals %s, %.2f s"
              % (p, len(slashes), len(ctx["stems"]), len(ctx["stems"]) - len(stems), len(ctx.get("declined") or ()), refs, time.time() - t0))
    return slashes, refs
