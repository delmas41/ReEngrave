"""ROADMAP 2.616 -- THIS PAGE'S OWN SIZES, MEASURED ONCE AND FILED FOR EVERY READER (STAGED GATHER, right after the page head read, before the
readers that use a fixed head size; flag `OMR_PAGE_FILES_ITS_OWN_SIZES`, default ON since 2026-12-22 -- only the far-head reader's half-note bound reads the rows).

THE RULE, as a musician would say it (Sean 2026-12-21: *"a notehead of a particular type, any particular symbol, generally Should have a
relatively predictable [size] and the box match that"*; *"I was not saying that hollow and black no hands [noteheads] were the same size"*):
every page prints its own sizes. How big a black notehead is here, how big a half note's head, a whole note's, and how thick a staff line is,
are each read off this page's own clean marks of that kind -- each with how many marks it rests on and how much they vary. NEVER a size borrowed
from another publisher, never a ratio carried between kinds or plates (Probe BA: on the larger Litolff a half note's head is taller and wider
than a black head, on Breitkopf only wider), never a size from a detector box (boxes identify; the ink is read). Where the page gives too few
clean marks of a kind the answer is "cannot tell"; the document's other pages may then be pooled (`pool_document`); where even the pool is too
few, every reader keeps what it does today, and the row says so.

A CLEAN MARK (the one ink situation counted): a head the page head read (`page_heads.read_one`) holds as one head, whose box class names a
black, half or whole notehead (the box IDENTIFIES the kind), standing inside the staff on a line or a space (so no ledger line runs through it),
with no other notehead box centred inside the window its ink is read in; its ink is the one piece of ink at its own centre once the stem (a vertical run longer than any head) and the
five staff lines measured at its own x (the bar's own lines, CLAUDE §5) are taken out -- the line is kept only between the head's own outer
columns read just above and below it; that piece must lie inside the window (it touches no other mark), and its fill must agree with the kind
(a black head is filled, a half or whole note's head is open). Only a head that sits ON a line is measured: a head in a space ends where the
two lines run, so its top and bottom are hidden in them. Width and height are the extent of ONE OVAL fitted to the piece's own outer edge
where nothing hides it -- not where the stem was taken out, not on the line's own rows (there the edge is the cut, not the head); the oval
must run over ink all the way round. Every size is in staff spaces of the head's own bar.

GATHER decides nothing: a row is a measurement with its count and spread, never a verdict about any head.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

ENV = "OMR_PAGE_FILES_ITS_OWN_SIZES"
#: ROADMAP 2.616 r3, the first reader of the fact (default ON since 2026-12-22; needs `ENV` on, so the row exists): beyond the staff, a half or whole note's head is
#: one head while it is no taller than this page's own half-note heads (the far-head reader's one-head bound and its trim's cap, together).
HOLLOW_BOUND_ENV = "OMR_HALF_NOTE_HEAD_AS_TALL_AS_THE_PAGE_PRINTS"

#: the kinds measured, and the notehead classes that name each (the detector's box identifies the kind; the ink then confirms its fill)
KINDS = ("black", "half", "whole")
_CLASS_KIND = (("noteheadBlack", "black"), ("noteheadHalf", "half"), ("noteheadWhole", "whole"))

#: a head stands inside the staff (no ledger line through it) when its centre is within this many half-steps of the five lines
STAFF_STEPS = (-0.5, 8.5)
#: ... and on a line or a space when its centre is within this share of a half-step of one
PLACE_SLACK_STEPS = 0.35
#: the window the head's ink is read in (staff spaces either side of its centre); the piece that reaches its edge touches another mark. Width and height are the extent of the head's own piece
WINDOW_X_SP = 1.1
WINDOW_Y_SP = 0.9
#: the taller window the stem is found in, and a stem: a vertical run of ink at least this long (no head is this tall)
STEM_WINDOW_Y_SP = 2.5
STEM_MIN_SP = 1.6
#: the head's own piece of ink is every piece that holds ink within this much of its centre (a broken ring is two pieces)
CORE_X_SP = 0.45
CORE_Y_SP = 0.35
#: the fill of the middle of the piece (share of ink in its middle 40% by 40%): a black head is filled at least this, an open head at most
#: `OPEN_FILL_MAX`; between the two the ink does not say which, and the head is not counted
BLACK_FILL_MIN = 0.80
OPEN_FILL_MAX = 0.78
#: the oval is fitted to at least this many points of the piece's outer edge, and at least this share of the edge must be free of a stem or a line
OUTLINE_MIN_POINTS = 12
OUTLINE_FREE_MIN = 0.4
#: the edge points stray from the fitted oval by at most this (median, staff spaces); more = the piece is not one oval
FIT_RESID_MAX_SP = 0.06
#: the fitted oval's outline lies on ink (or within a pixel of it) for at least this share of its length
OVAL_ON_INK_MIN = 0.9
#: the fewest clean marks of a kind a page (or the document's pool) is measured from; fewer = "cannot tell"
MIN_MARKS = 6


def enabled() -> bool:
    """`OMR_PAGE_FILES_ITS_OWN_SIZES` (ROADMAP 2.616), default ON since 2026-12-22; deny-list: unset = ON, 0/false/no/off and the empty string
    turn it off."""
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def kind_of(cls: Any) -> Optional[str]:
    """The kind a notehead class names (black / half / whole), or None (a cue, grace, X or slashed head is another kind, not measured here)."""
    c = str(cls or "")
    for pre, k in _CLASS_KIND:
        if c.startswith(pre) and not any(w in c for w in ("Small", "Cue", "Grace", "Slash", "X", "Diamond", "Square")):
            return k
    return None


def _runs(row: np.ndarray) -> List[Tuple[int, int]]:
    xs = np.flatnonzero(row)
    if not len(xs):
        return []
    cut = np.flatnonzero(np.diff(xs) > 1)
    starts = np.concatenate(([xs[0]], xs[cut + 1]))
    ends = np.concatenate((xs[cut], [xs[-1]]))
    return list(zip(starts.tolist(), ends.tolist()))


def measure_head(ink: np.ndarray, cx: float, cy: float, lines: Sequence[float], line_thick_px: float, kind: str,
                 keep_mask: bool = False) -> Dict[str, Any]:
    """One head's outer size from its own ink. `ink` = the page raster as bool (True = ink); (cx, cy) = the head's ink centre (page px);
    `lines` = the five staff lines AT the head (page px, the bar's own lines measured at x); `line_thick_px` = the staff's line thickness.
    Returns `ok` (a clean mark of `kind`), `why` (None, or the reason it is not counted), `place` (line / space), `w_px`, `h_px`
    (line heads only), `w_sp`, `h_sp`, `sp`, `fill`, `pos`."""
    out: Dict[str, Any] = dict(ok=False, why=None, kind=kind, place=None, w_px=None, h_px=None, w_sp=None, h_sp=None, sp=None, fill=None, pos=None)
    L = [float(v) for v in lines]
    if len(L) != 5 or L[4] <= L[0]:
        out["why"] = "no_lines"
        return out
    sp = (L[4] - L[0]) / 4.0
    out["sp"] = round(sp, 3)
    pos = (cy - L[0]) / (sp / 2.0)
    out["pos"] = round(pos, 3)
    if not (STAFF_STEPS[0] <= pos <= STAFF_STEPS[1]):
        out["why"] = "outside_staff"
        return out
    if abs(pos - round(pos)) > PLACE_SLACK_STEPS:
        out["why"] = "between_places"
        return out
    out["place"] = "line" if int(round(pos)) % 2 == 0 else "space"
    if out["place"] == "space":
        # a head in a space ends where the two lines run: its top and bottom are hidden in them, and an oval fitted to what is left is too small
        out["why"] = "in_a_space"
        return out
    H, W = ink.shape
    x0, x1 = int(round(cx - WINDOW_X_SP * sp)), int(round(cx + WINDOW_X_SP * sp)) + 1
    y0, y1 = int(round(cy - WINDOW_Y_SP * sp)), int(round(cy + WINDOW_Y_SP * sp)) + 1
    Y0, Y1 = int(round(cy - STEM_WINDOW_Y_SP * sp)), int(round(cy + STEM_WINDOW_Y_SP * sp)) + 1
    if x0 < 0 or Y0 < 0 or x1 > W or Y1 > H:
        out["why"] = "page_edge"
        return out
    import cv2
    tall = np.ascontiguousarray(ink[Y0:Y1, x0:x1]).astype(np.uint8)
    # the stem (and a barline): a vertical run longer than any head, found in the tall window (a stem runs out of its head); one column of its
    # anti-aliased edge either side with it
    k = max(3, int(round(STEM_MIN_SP * sp)))
    stem = cv2.morphologyEx(tall, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, k)))
    stem = cv2.dilate(stem, cv2.getStructuringElement(cv2.MORPH_RECT, (3, 1)))
    raw = tall[y0 - Y0:y1 - Y0].astype(bool)
    stem_w = stem[y0 - Y0:y1 - Y0].astype(bool)
    w = raw & ~stem_w
    # the five lines at the head's own x: their rows (centre +- half the staff's own thickness, a pixel of tilt either side) are kept only between
    # the head's own outer columns as read on the rows just above and just below that line; where the head does not cross the line, the line
    # rows are taken out whole
    half = max(1.0, float(line_thick_px or 0.0) / 2.0) + 1.0
    line_rows = np.zeros(w.shape[0], bool)
    for ly in L:
        a, b = int(np.floor(ly - half)) - y0, int(np.ceil(ly + half)) - y0
        if b < 0 or a >= w.shape[0]:
            continue
        a, b = max(0, a), min(w.shape[0] - 1, b)
        line_rows[a:b + 1] = True

        def ext(y: int) -> Optional[Tuple[int, int]]:
            if y < 0 or y >= w.shape[0]:
                return None
            xs = np.flatnonzero(w[y])
            return (int(xs[0]), int(xs[-1])) if len(xs) else None
        up, dn = ext(a - 1), ext(b + 1)
        # each line row keeps the columns between the head's edges as they run from the row above to the row below (a tilted oval's edge
        # moves across the line's rows; the union of the two would leave corners standing out of the oval)
        for y in range(a, b + 1):
            keep = np.zeros(w.shape[1], bool)
            if up and dn:
                f = float(y - a + 1) / float(b - a + 2)
                lo = int(round(up[0] + f * (dn[0] - up[0])))
                hi = int(round(up[1] + f * (dn[1] - up[1])))
                keep[max(0, lo):max(0, hi) + 1] = True
            w[y] &= keep
    n, lab, st, _c = cv2.connectedComponentsWithStats(w.astype(np.uint8), connectivity=8)
    if n <= 1:
        out["why"] = "no_ink"
        return out
    ccx, ccy = int(round(cx)) - x0, int(round(cy)) - y0
    rx, ry = max(1, int(round(CORE_X_SP * sp))), max(1, int(round(CORE_Y_SP * sp)))
    core = lab[max(0, ccy - ry):ccy + ry + 1, max(0, ccx - rx):ccx + rx + 1]
    ids = sorted(set(core.ravel().tolist()) - {0})
    if not ids:
        out["why"] = "no_ink"
        return out
    m = np.isin(lab, ids)
    ys, xs = np.nonzero(m)
    ry0, ry1, rx0, rx1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
    if rx0 <= 0 or ry0 <= 0 or rx1 >= w.shape[1] - 1 or ry1 >= w.shape[0] - 1:
        out["why"] = "touches_another_mark"
        return out
    # THE OVAL FROM ITS OWN OUTLINE: the piece's outer edge, every point of it that is not where a stem or a staff line was taken out (there the
    # edge is the cut, not the head), fitted with one oval; the head's width and height are that oval's extent. The cut places are where the
    # head meets its stem and where a line crosses it -- exactly where the extent of the ink alone is the stem's or the line's, not the head's.
    cut = (raw & ~w).astype(np.uint8)
    near_cut = cv2.dilate(cut, np.ones((3, 3), np.uint8)).astype(bool)
    cnts, _h = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    pts = np.vstack([c.reshape(-1, 2) for c in cnts]) if cnts else np.zeros((0, 2), int)
    free = pts[~near_cut[pts[:, 1], pts[:, 0]] & ~line_rows[pts[:, 1]]] if len(pts) else pts
    out["outline_free"] = round(float(len(free)) / max(1, len(pts)), 3)
    out["ext_w_px"], out["ext_h_px"] = int(rx1 - rx0 + 1), int(ry1 - ry0 + 1)
    if len(free) < OUTLINE_MIN_POINTS or out["outline_free"] < OUTLINE_FREE_MIN:
        out["why"] = "outline_hidden"
        return out
    (ex, ey), (A, B), ang = cv2.fitEllipse(free.astype(np.float32))
    a2, b2, t = A / 2.0, B / 2.0, np.deg2rad(ang)
    if a2 <= 0 or b2 <= 0:
        out["why"] = "outline_hidden"
        return out
    # the fit runs through the centres of the edge pixels: the ink reaches half a pixel beyond on each side
    wpx = 2.0 * float(np.hypot(a2 * np.cos(t), b2 * np.sin(t))) + 1.0
    hpx = 2.0 * float(np.hypot(a2 * np.sin(t), b2 * np.cos(t))) + 1.0
    u = (free[:, 0] - ex) * np.cos(t) + (free[:, 1] - ey) * np.sin(t)
    v = -(free[:, 0] - ex) * np.sin(t) + (free[:, 1] - ey) * np.cos(t)
    rr = np.hypot(u / a2, v / b2)
    resid = float(np.median(np.abs(rr - 1.0))) * (a2 + b2) / 2.0
    out["fit_resid_sp"] = round(resid / sp, 4)
    out["tilt_deg"] = round(float(ang), 1)
    if keep_mask:
        out["_ell"] = ((float(ex) + x0, float(ey) + y0), (float(A), float(B)), float(ang))
        out["_mask"], out["_origin"] = m, (x0, y0)
    if resid > FIT_RESID_MAX_SP * sp:
        out["why"] = "not_an_oval"
        return out
    # the fitted oval runs over ink all the way round (the head's own edge, or the stem or line that hid it); an oval that crosses paper was
    # extrapolated past the head
    ang_s = np.linspace(0.0, 2.0 * np.pi, 72, endpoint=False)
    px = ex + (a2 - 0.5) * np.cos(ang_s) * np.cos(t) - (b2 - 0.5) * np.sin(ang_s) * np.sin(t)
    py = ey + (a2 - 0.5) * np.cos(ang_s) * np.sin(t) + (b2 - 0.5) * np.sin(ang_s) * np.cos(t)
    rawg = cv2.dilate(raw.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    ix, iy = np.round(px).astype(int), np.round(py).astype(int)
    inside = (ix >= 0) & (iy >= 0) & (ix < raw.shape[1]) & (iy < raw.shape[0])
    on_ink = float(np.mean(np.where(inside, rawg[np.clip(iy, 0, raw.shape[0] - 1), np.clip(ix, 0, raw.shape[1] - 1)], False)))
    out["oval_on_ink"] = round(on_ink, 3)
    if on_ink < OVAL_ON_INK_MIN:
        out["why"] = "oval_over_paper"
        return out
    # the fill of the piece's middle (its middle 60% by 60%, the staff lines' own rows left out): a black head is ink there, an open head paper
    bw, bh = rx1 - rx0 + 1, ry1 - ry0 + 1
    mx0, mx1 = rx0 + int(round(0.2 * bw)), rx1 - int(round(0.2 * bw))
    my0, my1 = ry0 + int(round(0.2 * bh)), ry1 - int(round(0.2 * bh))
    rows_ok = [y for y in range(my0, my1 + 1) if not line_rows[y]]
    mid = m[rows_ok][:, mx0:mx1 + 1] if rows_ok else np.zeros((0, 0), bool)
    fill = float(mid.mean()) if mid.size else 0.0
    out["fill"] = round(fill, 3)
    if keep_mask:
        out["_mask"], out["_origin"] = m, (x0, y0)
    out["w_px"], out["w_sp"] = round(wpx, 2), round(wpx / sp, 4)
    out["h_px"], out["h_sp"] = round(hpx, 2), round(hpx / sp, 4)
    if kind == "black" and fill < BLACK_FILL_MIN:
        out["why"] = "fill_disagrees"
        return out
    if kind in ("half", "whole") and fill > OPEN_FILL_MAX:
        out["why"] = "fill_disagrees"
        return out
    out["ok"] = True
    return out


def staff_thickness(staves: Sequence[Any], local: Dict[int, Tuple[int, int]]) -> Dict[Tuple[int, int], float]:
    """(system, staff) -> the staff finder's own line thickness (`Staff.line_thickness_px`, the median of its five lines), page px."""
    out: Dict[Tuple[int, int], float] = {}
    for st in staves or ():
        key = local.get(getattr(st, "staff_index", None))
        t = getattr(st, "line_thickness_px", None)
        if key is None or t is None:
            continue
        v = [float(x) for x in (t if isinstance(t, (list, tuple)) else [t]) if x is not None]
        if v:
            out[(int(key[0]), int(key[1]))] = float(np.median(v))
    return out


def head_list(oh: Any, cells: Sequence[Any], local: Dict[int, Tuple[int, int]], ink: np.ndarray,
              thick: Optional[Dict[Tuple[int, int], float]] = None) -> List[Dict[str, Any]]:
    """The page's heads as the page head read holds them (`page_heads.OneHeads`), each with its kind (from its representative box's class),
    its ink centre, its bar's own five lines measured at its x and its staff's line thickness, and whether another notehead box stands near it.
    The detector box only says which kind and where to look; nothing here is measured from it."""
    from . import clef_pagewide as CP
    by_key: Dict[Tuple[int, int, int, int], Any] = {}
    for c in cells:
        key = local.get(c.staff_index)
        if key is not None:
            by_key[(int(c.page_index), int(key[0]), int(key[1]), int(c.measure_index))] = c
    items = {it["key"]: it for it in oh.items}
    boxes = [(it["key"], it["box"]) for it in oh.items]
    out: List[Dict[str, Any]] = []
    for h in oh.heads:
        rep = items.get(h["rep"])
        if rep is None:
            continue
        kind = kind_of(rep.get("cls"))
        page, system, staff, cell = rep["cell"]
        c = by_key.get((int(page), int(system), int(staff), int(cell)))
        row = dict(key=h["rep"], members=list(h.get("members") or ()), kind=kind, cls=rep.get("cls"), cx=float(rep["cx"]), cy=float(rep["cy"]),
                   cell=list(rep["cell"]), lines=None, thick_px=None, neighbour=False)
        if c is not None:
            lines = CP.cell_lines_page(c)
            if lines:
                sp = (lines[4] - lines[0]) / 4.0
                row["lines"] = CP.local_lines(ink, lines, sp, row["cx"])
            row["thick_px"] = (thick or {}).get((int(system), int(staff)))
        mine = set(row["members"])
        x, y = row["cx"], row["cy"]
        sp_ = ((row["lines"][4] - row["lines"][0]) / 4.0) if row["lines"] else None
        if sp_:
            for k2, b in boxes:
                if k2 in mine:
                    continue
                bx, by = (b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0
                if abs(bx - x) < WINDOW_X_SP * sp_ and abs(by - y) < WINDOW_Y_SP * sp_:
                    row["neighbour"] = True
                    break
        out.append(row)
    return out


def measure_page(ink: np.ndarray, heads: Sequence[Dict[str, Any]], thick_of: Any = None) -> List[Dict[str, Any]]:
    """`measure_head` on every head of `head_list` that is lone and of a measured kind; the heads that are not are returned with their reason
    (`why`) so the count says how many were looked at and why each was left out."""
    rows: List[Dict[str, Any]] = []
    for h in heads:
        r: Dict[str, Any] = dict(key=h["key"], kind=h.get("kind"), cell=h.get("cell"))
        if h.get("kind") not in KINDS:
            r.update(ok=False, why="not_a_measured_kind")
        elif not h.get("lines"):
            r.update(ok=False, why="no_lines")
        elif h.get("neighbour"):
            r.update(ok=False, why="neighbour")
        else:
            th = h.get("thick_px")
            if th is None and thick_of is not None:
                th = thick_of(h)
            r.update(measure_head(ink, h["cx"], h["cy"], h["lines"], float(th or 0.0), h["kind"]))
        rows.append(r)
    return rows


def _stat(vals: Sequence[float]) -> Optional[Dict[str, float]]:
    if not vals:
        return None
    a = np.asarray(vals, float)
    med = float(np.median(a))
    return dict(median=round(med, 4), mad=round(float(np.median(np.abs(a - med))), 4), p10=round(float(np.percentile(a, 10)), 4),
                p90=round(float(np.percentile(a, 90)), 4), p95=round(float(np.percentile(a, 95)), 4), n=int(len(a)))


def summarize(rows: Sequence[Dict[str, Any]], min_marks: int = MIN_MARKS) -> Dict[str, Dict[str, Any]]:
    """Per kind: the width (every clean head) and height (clean heads on a line) in staff spaces -- median, spread (median absolute
    deviation, 10th and 90th percentiles) and count -- and `state` "read" or "cannot_tell" (fewer than `min_marks` clean marks)."""
    out: Dict[str, Dict[str, Any]] = {}
    for k in KINDS:
        ok = [r for r in rows if r.get("ok") and r.get("kind") == k]
        wv = [r["w_sp"] for r in ok]
        hv = [r["h_sp"] for r in ok if r.get("h_sp") is not None and r.get("place") == "line"]
        out[k] = dict(kind=k, n=len(ok), n_line=len(hv), width_sp=_stat(wv), height_sp=_stat(hv),
                      width_state="read" if len(wv) >= min_marks else "cannot_tell",
                      height_state="read" if len(hv) >= min_marks else "cannot_tell",
                      left_out={w: sum(1 for r in rows if r.get("kind") == k and not r.get("ok") and r.get("why") == w)
                                for w in sorted({r.get("why") for r in rows if r.get("kind") == k and not r.get("ok")} - {None})})
    return out


def staff_line_row(staves: Sequence[Any]) -> Optional[Dict[str, Any]]:
    """The page's staff-line thickness as the staff finder measured it on every staff (`Staff.line_thickness_px`, its own line-by-line
    measure), in px and in each staff's own spaces -- one place to take it from, not a new measure."""
    px: List[float] = []
    sp_: List[float] = []
    for st in staves or ():
        t = getattr(st, "line_thickness_px", None)
        ys = list(getattr(st, "line_ys", None) or ())
        v = [float(x) for x in (t if isinstance(t, (list, tuple)) else [t]) if x is not None] if t is not None else []
        if not v or len(ys) != 5:
            continue
        m = float(np.median(v))
        px.append(m)
        sp_.append(m / ((ys[4] - ys[0]) / 4.0))
    if not px:
        return None
    return dict(thickness_px=_stat(px), thickness_sp=_stat(sp_), n=len(px), source="staff_finder")


def _values(rows: Sequence[Dict[str, Any]], kind: str) -> List[List[float]]:
    return [[r["w_sp"], r["h_sp"]] for r in rows if r.get("ok") and r.get("kind") == kind]


def gather_page_sizes(log: Any, pws: Any, cells: Sequence[Any], local: Dict[int, Tuple[int, int]], oh: Any, *,
                      progress: bool = False) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.616 (flag `OMR_PAGE_FILES_ITS_OWN_SIZES`, default ON since 2026-12-22), STAGED GATHER, decides nothing: this page's own sizes, filed on the PAGE as
    `Q.PAGE_SIZE` -- per kind (black / half / whole) an observation with the width and height in staff spaces (median, spread, count, the
    measured values), or, where fewer than `MIN_MARKS` clean marks of that kind stand on the page, an abstention (`below_threshold`) that
    carries the count and values it had; and one `staff_line` observation (the staff finder's thickness). Right AFTER the page head read (its
    input), before the far-head reader, the first reader of the rows."""
    if not enabled():
        return None
    from . import record as R
    from .record import Q, READERS, ABSTAIN
    from .gather import FRAME_PAGE
    p = int(getattr(pws.page, "page_index", 0))
    sub = R.page(p)
    binary = getattr(getattr(pws, "page", None), "binary", None)
    if oh is None or binary is None:
        log.abstain(sub, Q.PAGE_SIZE, reader=READERS.PAGE_SIZES, frame=FRAME_PAGE, reason=ABSTAIN.NO_MASK,
                    note="no page head read or no page raster")
        return None
    ink = np.asarray(binary) == 0
    heads = head_list(oh, cells, local, ink, staff_thickness(getattr(pws, "staves", ()), local))
    rows = measure_page(ink, heads)
    summ = summarize(rows)
    for k in KINDS:
        s = summ[k]
        det = dict(kind=k, n=s["n"], floor=MIN_MARKS, width_sp=s["width_sp"], height_sp=s["height_sp"], looked_at=sum(1 for r in rows if r.get("kind") == k),
                   left_out=s["left_out"], values=_values(rows, k), measured_on="clean lone heads on a staff line; one oval fitted to the head's own edge")
        if s["n"] >= MIN_MARKS:
            log.observe(sub, Q.PAGE_SIZE, k, reader=READERS.PAGE_SIZES, frame=FRAME_PAGE, **det)
        else:
            log.abstain(sub, Q.PAGE_SIZE, reader=READERS.PAGE_SIZES, frame=FRAME_PAGE, reason=ABSTAIN.BELOW_THRESHOLD, **det)
    line = staff_line_row(getattr(pws, "staves", ()))
    if line is not None:
        log.observe(sub, Q.PAGE_SIZE, "staff_line", reader=READERS.PAGE_SIZES, frame=FRAME_PAGE, **line)
    if progress:
        print("  gather page sizes (2.616) p%d: %s" % (p, {k: (summ[k]["n"], summ[k]["width_sp"] and summ[k]["width_sp"]["median"],
                                                            summ[k]["height_sp"] and summ[k]["height_sp"]["median"]) for k in KINDS}))
    return summ


def file_document(log: Any) -> None:
    """ROADMAP 2.616: AFTER every page, the document's pool per kind (`far_head_reader`'s own pattern for black heads, `far_head_reader.py`
    `pooled_shape`): every page's clean marks of that kind together, filed on the DOCUMENT as `Q.PAGE_SIZE` -- an observation where the pool
    holds `MIN_MARKS`, else an abstention with its count. A reader asks its page first and the document second; where both say too few, it
    keeps what it does today."""
    if not enabled():
        return
    from . import record as R
    from .record import Q, READERS, ABSTAIN, Scope
    from .gather import FRAME_PAGE
    by_kind: Dict[str, List[List[float]]] = {k: [] for k in KINDS}
    pages: Dict[str, List[int]] = {k: [] for k in KINDS}
    seen = False
    # a page with too few marks of a kind filed an abstention: its marks still count in the pool
    for row in list(log.rows(Q.PAGE_SIZE, R.DOCUMENT, scope=Scope.SELF_AND_DESCENDANTS)) + list(log.refusals(Q.PAGE_SIZE, R.DOCUMENT, scope=Scope.SELF_AND_DESCENDANTS)):
        d = getattr(row, "detail", None) or {}
        k = d.get("kind")
        if k not in by_kind or row.subject.kind != R.Kind.PAGE:
            continue
        seen = True
        vals = d.get("values") or []
        by_kind[k].extend(vals)
        if vals:
            pages[k].append(int(row.subject.page))
    if not seen:
        return
    for k in KINDS:
        v = by_kind[k]
        det = dict(kind=k, n=len(v), floor=MIN_MARKS, pages=sorted(pages[k]), width_sp=_stat([x[0] for x in v]), height_sp=_stat([x[1] for x in v]),
                   measured_on="every page's clean lone heads of this kind, pooled")
        if len(v) >= MIN_MARKS:
            log.observe(R.DOCUMENT, Q.PAGE_SIZE, k, reader=READERS.PAGE_SIZES, frame=FRAME_PAGE, **det)
        else:
            log.abstain(R.DOCUMENT, Q.PAGE_SIZE, reader=READERS.PAGE_SIZES, frame=FRAME_PAGE, reason=ABSTAIN.BELOW_THRESHOLD, **det)


def size_of(log: Any, page: int, kind: str) -> Tuple[Optional[Dict[str, Any]], str]:
    """For a reader: this page's size of `kind` (`width_sp`, `height_sp` stats), else the document's pool, else None -- and where it came from
    ("page", "document", "cannot_tell"). Reads the rows `gather_page_sizes` / `file_document` filed."""
    from . import record as R
    from .record import Q
    for sub, src in ((R.page(int(page)), "page"), (R.DOCUMENT, "document")):
        for row in log.rows(Q.PAGE_SIZE, sub):
            d = getattr(row, "detail", None) or {}
            if getattr(row, "value", None) == kind and d.get("kind") == kind:
                return d, src
    return None, "cannot_tell"


def hollow_bound_enabled() -> bool:
    """`OMR_HALF_NOTE_HEAD_AS_TALL_AS_THE_PAGE_PRINTS` (ROADMAP 2.616 r3), default ON since 2026-12-22; deny-list: unset = ON, 0/false/no/off and
    the empty string turn it off. It reads the filed `Q.PAGE_SIZE` row, so with `ENV` off there is no row and it does nothing."""
    return os.environ.get(HOLLOW_BOUND_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def far_hollow_height(log: Any, page: int) -> Optional[float]:
    """ROADMAP 2.616 r3. THE RULE (a musician's words): a half note's head beyond the staff is ONE head while its ink is no taller than this
    page's own half-note heads are printed -- the tallest usual one (95th percentile of the page's clean half-note heads) with a ledger line's
    thickness on it (the staff finder's line on this page). NEVER: a black head's bound moved; a size from another page or publisher (only this
    page's own row; the document pool is filed after this reader runs); a bound lower than today's 1.35 sp (the page may only widen it); a page
    with too few clean half-note heads (its row is an abstention) -- None, today's bound. Returns the height in staff spaces, or None."""
    if not hollow_bound_enabled() or log is None:
        return None
    from . import record as R
    from .record import Q
    from . import head_extent as HE
    sub = R.page(int(page))
    half = line = None
    for row in log.rows(Q.PAGE_SIZE, sub):
        d = getattr(row, "detail", None) or {}
        if row.value == "half":
            half = d
        elif row.value == "staff_line":
            line = d
    if not half or int(half.get("n") or 0) < MIN_MARKS or not line:
        return None
    h = (half.get("height_sp") or {})
    t = (line.get("thickness_sp") or {})
    if h.get("p95") is None or int(h.get("n") or 0) < MIN_MARKS or t.get("median") is None:
        return None
    return round(max(HE.MAX_INK_HEIGHT_SPACES, float(h["p95"]) + float(t["median"])), 3)
