"""ROADMAP 2.433 S1 -- THE STAFF LINE IS THE FIRST MARK ON THE PAGE, AND IT CLAIMS ITS OWN INK (STAGED GATHER; flag `OMR_STAFF_LINE_CLAIM`,
built OFF; S2, the beams read from the raw page less this claim, is `beam_ink.from_raw_enabled`).

THE RULE, as a musician reads it: a staff line runs the whole width of its staff at its own thickness and has no stems. Where nothing else is printed
on it, its ink is the line's. Where a mark crosses it or lies along it (a head, a stem, a beam, a clef, an accidental), the column is more than the
line at that place: that ink belongs to the mark there -- and where a beam lies along a line the overlapping ink is the line's AND the beam's, and
counts in the beam's own thickness (Sean 2026-12-11: *"it is assumed that the beam is on top of the staff son any ink that overlaps belongs to both
but is necesarry for the beam."*). NEVER: a mark's ink given to the line; a line claimed where the column is thicker than the line.

WHY (ROADMAP 2.430's study, `benchmarks/staff-line-as-a-mark-2026-12/FINDINGS.md`): nothing claimed the staff line. The frozen cell eraser removes it
first and six readers re-derive it from what the eraser left (the `beam_ink` line functions among them). One line model, measured on the raw page at
every x and seeded from the cells' own line fits, fits the bare columns within 1 px (Litolff 99.8%, Brahms 97-98%); the page-level line y is off by up
to half a space at page edges (a model seeded from it inflated "lost" ink ~8x), so it is never used here.

WHAT THIS DOES (GATHER, once per page, FIRST among the claims -- before the barline claim -- right after the geometry):
  for every line of every staff, the path and thickness of the line at every x of the staff's width, on the RAW page render: at each column the ink
  run nearest the line's path (within `SEARCH_SPACES`); the columns whose run is no taller than `BARE_CAP_SPACES` are bare line; the line's top and
  bottom are running medians of the bare columns' top and bottom over `WINDOW_SPACES`, carried across the columns a mark stands on. Two passes (the
  seed, then the first pass's path). The CLAIM is the line-only ink: the columns whose run lies within the line's own rows (a pixel of scan slack each
  side, `SLACK_PX`); every other column -- a crossing mark's -- is left to the mark.
  Files `Q.STAFF_LINE_CLAIM`, one row per staff (value "staff_line", detail `lines`: per line `x0`, `x1`, `path` [[x, top, bottom], ...] at each
  change, `claimed` [[x0, x1), ...] the line-only columns, `thickness_px`, `bare_share`). The ink is re-derived EXACTLY from the row and the render
  (`page_masks`): at a claimed column, the render's ink within the line's rows and the slack -- the run the claim held, nothing else.
Decides nothing. Nothing reads the rows unless S2 is on (`beam_ink.gather_beam_ink`).

CONVENTION ASSUMED: a staff line is straight to within its running median over 3 sp, and a bare line is no taller than 0.4 sp (2.430's cuts, ours) on
the first pass and no taller than the line's own measured thickness (one pixel of slack each side) on the second; one pixel of slack each side of the
line's own rows for the claim. WHAT WOULD FALSIFY IT: a plate whose lines bow inside 3 sp, or a bare line thicker than 0.4 sp.
NOT CONFIRMED beyond Litolff and Breitkopf.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

DERIVED_CHECK = False
ENV = "OMR_STAFF_LINE_CLAIM"

#: a bare line is no taller than this (2.430, ours; the eraser's own thickness cap is 0.35 sp)
BARE_CAP_SPACES = 0.4
#: the running window of the line's path (2.430, ours)
WINDOW_SPACES = 3.0
#: the run through the line is the ink nearest its path within this
SEARCH_SPACES = 0.3
#: a column is claimed when its run lies within the line's own rows and this many pixels of scan slack either side
SLACK_PX = 1
#: a line with fewer bare columns than this is not measured (no claim)
MIN_BARE_COLUMNS = 10


def enabled() -> bool:
    """`OMR_STAFF_LINE_CLAIM` (ROADMAP 2.433 S1), built OFF (unset = OFF; 1/true/yes/on enables)."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


# ───────────────────────────── the line, measured (pure) ─────────────────────────────

def runs_through(raw: np.ndarray, path: np.ndarray, x0: int, r: int, k: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """At each column x0 + i, the vertical ink run of `raw` holding the ink row nearest `path[i]` (within `r` rows; ties above first).
    Returns (found, A, B, tall): the run's first and last row (inclusive) and whether it runs past `k` rows from the path (taller than any line). Pure."""
    raw = np.asarray(raw, dtype=bool)
    H, W = raw.shape
    n = len(path)
    xs = np.clip(np.arange(x0, x0 + n), 0, W - 1)
    yc = np.rint(np.asarray(path, dtype=float)).astype(int)
    offs = np.arange(-k, k + 1)
    rows = yc[:, None] + offs[None, :]
    inside = (rows >= 0) & (rows < H)
    strip = raw[np.clip(rows, 0, H - 1), xs[:, None]] & inside
    big = 10 * (2 * k + 2)
    key = np.where(strip & (np.abs(offs) <= r)[None, :], 2 * np.abs(offs) + (offs > 0), big)
    j0 = key.argmin(axis=1)
    found = key.min(axis=1) < big
    idx = np.arange(2 * k + 1)[None, :]
    paper = ~strip
    up = np.where(paper & (idx < j0[:, None]), idx, -1).max(axis=1) + 1
    dn = np.where(paper & (idx > j0[:, None]), idx, 2 * k + 1).min(axis=1) - 1
    tall = (up == 0) | (dn == 2 * k)
    return found, yc + up - k, yc + dn - k, tall


def model_line(raw: np.ndarray, seed: np.ndarray, x0: int, sp: float) -> Optional[Dict[str, Any]]:
    """One staff line from `x0` over len(`seed`) columns, seeded at `seed` (page y per column). None where fewer than `MIN_BARE_COLUMNS` columns are
    bare. Returns {top, bot (int rows per column, inclusive), claimed (bool per column), thickness_px, bare_share}. Pure."""
    from scipy.ndimage import median_filter
    n = len(seed)
    if n < MIN_BARE_COLUMNS:
        return None
    cap = BARE_CAP_SPACES * sp
    r = max(1, int(round(SEARCH_SPACES * sp)))
    k = r + int(np.ceil(cap)) + 2
    win = max(3, int(WINDOW_SPACES * sp) | 1)
    idx = np.arange(n)
    path = np.asarray(seed, dtype=float)
    tm = bm = None
    bare = None
    for it in range(2):
        found, A, B, tall = runs_through(raw, path, x0, r, k)
        if it == 1:
            # the second pass: a bare line is no taller than the line's own thickness, measured on the first pass's bare columns (the slack each side);
            # a beam's or a slur's edge as short as 0.4 sp beside the line is not the line (Brahms: 0.4 sp is 11 px, the line 6)
            cap = min(cap, float(np.median((B - A + 1)[bare])) + 2 * SLACK_PX)
        bare = found & ~tall & ((B - A + 1) <= cap)
        if int(bare.sum()) < MIN_BARE_COLUMNS:
            return None
        ti = np.interp(idx, idx[bare], A[bare].astype(float))
        bi = np.interp(idx, idx[bare], B[bare].astype(float))
        tm = median_filter(ti, size=win, mode="nearest")
        bm = median_filter(bi, size=win, mode="nearest")
        path = (tm + bm) / 2.0
    # the line has ONE thickness along its whole width (the bare columns' median); its rows are centred on the path at every x. Under a long mark the path
    # is carried across from both sides; its thickness is never read there (a beam's edge beside the line is not the line)
    own = max(1, int(round(float(np.median((B - A + 1)[bare])))))
    top = np.rint(path - (own - 1) / 2.0).astype(int)
    bot = top + own - 1
    found, A, B, tall = runs_through(raw, path, x0, r, k)
    claimed = found & ~tall & (A >= top - SLACK_PX) & (B <= bot + SLACK_PX)
    th = (B - A + 1)[claimed]
    return dict(top=top, bot=bot, claimed=claimed, thickness_px=float(np.median(th)) if th.size else float(np.median(bot - top + 1)),
                bare_share=round(float(bare.mean()), 4))


def cell_seeds(cells: Sequence[Any], staff_index: int, x0: int, x1: int, n_lines: int) -> Optional[List[np.ndarray]]:
    """The cells' own line fits (each cell's `staff_line_ys_canonical`, brought back to page px by its rectangle), interpolated over x0..x1: the
    eraser's own anchors, which follow a tilted staff. None where no cell of the staff has `n_lines` lines."""
    pts = []
    for c in cells:
        lys = getattr(c, "staff_line_ys_canonical", None)
        rect = getattr(c, "bbox_page_px", None)
        img = getattr(c, "image", None)
        if c.staff_index != staff_index or not lys or len(lys) != n_lines or not rect or img is None:
            continue
        sc = img.shape[0] / max(1.0, float(rect[3]) - float(rect[1]))
        pts.append(((float(rect[0]) + float(rect[2])) / 2.0, [float(rect[1]) + float(y) / sc for y in lys]))
    if not pts:
        return None
    pts.sort(key=lambda t: t[0])
    xs = np.array([p_[0] for p_ in pts])
    at = np.arange(x0, x1, dtype=float)
    return [np.interp(at, xs, np.array([p_[1][j] for p_ in pts])) for j in range(n_lines)]


def staff_extent(cells: Sequence[Any], staff: Any, width: int) -> Optional[Tuple[int, int]]:
    """The staff's width on the page: its own line extent where the geometry gives one, widened to its cells."""
    xs = [c.bbox_page_px for c in cells if c.staff_index == staff.staff_index and getattr(c, "bbox_page_px", None)]
    lo = [float(r[0]) for r in xs]
    hi = [float(r[2]) for r in xs]
    sx0, sx1 = getattr(staff, "x_start", None), getattr(staff, "x_end", None)
    if sx0 is not None and sx1 is not None and float(sx1) > float(sx0):
        lo.append(float(sx0))
        hi.append(float(sx1))
    if not lo:
        return None
    x0, x1 = max(0, int(min(lo))), min(width, int(np.ceil(max(hi))))
    return (x0, x1) if x1 - x0 >= MIN_BARE_COLUMNS else None


# ───────────────────────────── the row, both ways ─────────────────────────────

def encode(m: Dict[str, Any], x0: int) -> Dict[str, Any]:
    """A measured line as the row's detail: the path at each change, the claimed columns as [x0, x1) intervals (page px)."""
    top, bot, cl = m["top"], m["bot"], m["claimed"]
    n = len(top)
    ch = np.flatnonzero((np.diff(top) != 0) | (np.diff(bot) != 0)) + 1
    starts = np.concatenate(([0], ch))
    path = [[int(x0 + i), int(top[i]), int(bot[i])] for i in starts.tolist()]
    d = np.diff(np.concatenate(([0], cl.astype(np.int8), [0])))
    s, e = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    return dict(x0=int(x0), x1=int(x0 + n), path=path, claimed=[[int(x0 + a), int(x0 + b)] for a, b in zip(s.tolist(), e.tolist())],
                thickness_px=round(float(m["thickness_px"]), 2), bare_share=m["bare_share"])


def decode_path(line: Dict[str, Any]) -> Tuple[int, np.ndarray, np.ndarray]:
    """(x0, top, bot) per column of a row's line."""
    x0, x1 = int(line["x0"]), int(line["x1"])
    top = np.zeros(x1 - x0, dtype=int)
    bot = np.zeros(x1 - x0, dtype=int)
    pts = list(line["path"]) + [[x1, 0, 0]]
    for (xa, t, b), (xb, _t, _b) in zip(pts, pts[1:]):
        top[xa - x0:xb - x0] = t
        bot[xa - x0:xb - x0] = b
    return x0, top, bot


def masks(lines: Sequence[Dict[str, Any]], raw: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """(rows, claim), bool page px: `rows` the lines' own rows at every x of their staves (top..bottom, the line at its own thickness, under a mark
    too); `claim` the line-only ink the claim holds (the render's ink in the line's rows and the slack, at the claimed columns). Pure."""
    raw = np.asarray(raw, dtype=bool)
    H, W = raw.shape
    rows = np.zeros((H, W), dtype=bool)
    claim = np.zeros((H, W), dtype=bool)
    for ln in lines:
        x0, top, bot = decode_path(ln)
        xs = np.arange(x0, x0 + len(top))
        ok = (xs >= 0) & (xs < W)
        xs, top, bot = xs[ok], top[ok], bot[ok]
        if xs.size == 0:
            continue
        lo, hi = int(max(0, top.min() - SLACK_PX)), int(min(H, bot.max() + SLACK_PX + 1))
        yy = np.arange(lo, hi)[:, None]
        own = (yy >= top[None, :]) & (yy <= bot[None, :])
        rows[lo:hi, xs] |= own
        cl = np.zeros(W, dtype=bool)
        for a, b in ln.get("claimed") or ():
            cl[max(0, a):min(W, b)] = True
        sel = cl[xs]
        win = (yy >= top[None, :] - SLACK_PX) & (yy <= bot[None, :] + SLACK_PX) & sel[None, :]
        claim[lo:hi, xs] |= win & raw[lo:hi, xs]
    return rows, claim


def page_lines(log: Any, p: int) -> List[Dict[str, Any]]:
    """Every line the page's `Q.STAFF_LINE_CLAIM` rows hold (the claim a later reader asks)."""
    from . import record as R
    from .record import Q, Scope
    out: List[Dict[str, Any]] = []
    for r in log.rows(Q.STAFF_LINE_CLAIM, R.page(p), scope=Scope.SELF_AND_DESCENDANTS):
        out.extend((r.detail or {}).get("lines") or ())
    return out


def thickness_px(lines: Sequence[Dict[str, Any]]) -> Optional[float]:
    """The page's staff-line thickness: the median of its lines' own (bare-column) thickness."""
    th = [float(ln["thickness_px"]) for ln in lines if ln.get("thickness_px")]
    return float(np.median(th)) if th else None


# ───────────────────────────── GATHER ─────────────────────────────

def gather_staff_line_claim(log: Any, pws: Any, cells: Sequence[Any], local: Dict[int, Tuple[int, int]]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.433 S1 (flag `OMR_STAFF_LINE_CLAIM`, built OFF), STAGED GATHER, once per page, FIRST among the claims (before the barline claim):
    files `Q.STAFF_LINE_CLAIM` per staff (see the module doc). Decides nothing. Returns a small census."""
    if not enabled():
        return None
    from . import record as R
    from .record import Q, READERS, ABSTAIN
    from .gather import FRAME_PAGE
    p = int(getattr(pws.page, "page_index", 0))
    binary = getattr(getattr(pws, "page", None), "binary", None)
    if binary is None:
        log.abstain(R.page(p), Q.STAFF_LINE_CLAIM, reader=READERS.STAFF_LINE_CLAIM, frame=FRAME_PAGE, reason=ABSTAIN.NO_MASK, note="no page render")
        return None
    raw = binary == 0
    W = raw.shape[1]
    n_lines = n_staves = 0
    for s in getattr(pws, "staves", ()) or ():
        key = local.get(s.staff_index)
        ys = list(getattr(s, "line_ys", None) or [])
        sp = float(getattr(s, "line_spacing_px", 0.0) or 0.0)
        ext = staff_extent(cells, s, W)
        if key is None or not ys or sp <= 0 or ext is None:
            continue
        x0, x1 = ext
        seeds = cell_seeds(cells, s.staff_index, x0, x1, len(ys))
        sub = R.staff(p, key[0], key[1])
        lines = []
        for j, y in enumerate(ys):
            seed = seeds[j] if seeds is not None else np.full(x1 - x0, float(y))
            m = model_line(raw, seed, x0, sp)
            if m is not None:
                lines.append(dict(encode(m, x0), line=j, seeded="cells" if seeds is not None else "staff"))
        if not lines:
            log.abstain(sub, Q.STAFF_LINE_CLAIM, reader=READERS.STAFF_LINE_CLAIM, frame=FRAME_PAGE, reason=ABSTAIN.NO_MASK, note="no line measured")
            continue
        log.observe(sub, Q.STAFF_LINE_CLAIM, "staff_line", reader=READERS.STAFF_LINE_CLAIM, frame=FRAME_PAGE, staff_index=int(s.staff_index), lines=lines)
        n_staves += 1
        n_lines += len(lines)
    return dict(staves=n_staves, lines=n_lines)
