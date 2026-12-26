"""ROADMAP 2.667 -- two readings of a note beyond the staff that decide whether a ledger line runs THROUGH it, each read from the
page's own ink at the note, each behind its own switch (allow-list: only 1/true/yes/on enables; unset = today's reading, byte-identical).

RULE A (`OMR_LEDGER_LINE_TAKEN_ONLY_WHEN_NEITHER_SIDE_SHOWS_IT`), a musician's words: a ledger line through a note is taken away only when
NEITHER side of the note shows it -- on each side there is white, or a scrap of ink shorter than a line's end. One clear end, or a side
where the line runs under other ink (a neighbouring note, an accidental, a stem), leaves today's reading alone. NEVER take a line away
because one end is hidden. Where the sizes cannot be read beside the note (the staff's own line thickness there), it cannot tell and
today's reading stands.

PART 2 (`OMR_FAR_UNREAD_GUESS_AT_ITS_INK`): a far note whose ledger count refused is written blue, as today, with both candidates, at the
place of its INK's middle, never its box's middle (`consequences.restate_pitch`).

RULE B (`OMR_HOLLOW_HEAD_STREAK_STANDS_ON_A_LINE`; Sean 2026-12-25: "the middle is white not a streak of black surrounded by white on either
side - unless it is had a hollow head"): a hollow head whose own ink shows a streak of black with white above and below it stands ON a
line -- the line is the streak's row. NEVER "in a space" from not seeing the streak: the rule acts only where the streak is seen; where
the head's ink is not one head (a chord of touching heads), it is silent.

Every size is read from the page's own ink at the note (CLAUDE.md 4.9): the staff space there (the caller's local spacing), the staff's
own line thickness measured on its outer line beside the note. The box only says where to look.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

SIDES_ENV = "OMR_LEDGER_LINE_TAKEN_ONLY_WHEN_NEITHER_SIDE_SHOWS_IT"
STREAK_ENV = "OMR_HOLLOW_HEAD_STREAK_STANDS_ON_A_LINE"
FAR_GUESS_INK_ENV = "OMR_FAR_UNREAD_GUESS_AT_ITS_INK"

#: reason words (the same sentence as the docstring, in a word)
TAKEN_NEITHER_SIDE = "ledger_line_taken:neither_side_shows_it"
STREAK_ON_LINE = "streak:on_the_line"

#: the measures, each a share of what the page's own ink gives at the note (the number beside the rule, never in it)
END_SHARE_OF_SPACE = 0.12          # a line's end: about an eighth of the staff space there
THICK_SHARE_OF_SPACE = 0.45        # thicker than this share of a space is not a line (a head, an accidental)
LINE_MIN_SHARE_OF_LINE = 0.5       # a stroke "about a line thick": from half the staff line's thickness ...
LINE_MAX_SHARE_OF_LINE = 1.8       # ... to nearly twice it
ROWS_SHARE_OF_LINE = 0.5           # the rows looked at: within half a line's thickness of the line's row
JOIN_GAP_SHARE_OF_LINE = 0.25      # a break in the join no wider than a quarter of the line's thickness
REACH_SPACES = 2.5                 # how far beside the head a side is followed
WHITE_MIN_SHARE_OF_SPACE_SQ = 0.006  # a white shut inside the head counts from this share of a space squared
SECOND_WHITE_SHARE = 0.25          # the smaller of the two whites is at least a quarter of the larger
STREAK_LINE_TOL_SPACES = 0.25      # the line today's reading names is the streak's line within a quarter of a space


def _on(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes", "on")


def sides_enabled() -> bool:
    """`OMR_LEDGER_LINE_TAKEN_ONLY_WHEN_NEITHER_SIDE_SHOWS_IT`, default ON, landed 2026-12-26 (landing run 10): ON unless set to 0, false, no or off;
    unset and empty are ON. (The streak rule and the far guess stay OFF, allow-list, through `_on`.)"""
    return os.environ.get(SIDES_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def streak_enabled() -> bool:
    """`OMR_HOLLOW_HEAD_STREAK_STANDS_ON_A_LINE`, built OFF (allow-list)."""
    return _on(STREAK_ENV)


def far_guess_from_ink_enabled() -> bool:
    """`OMR_FAR_UNREAD_GUESS_AT_ITS_INK`, built OFF (allow-list). PART 2 of the 2.662 study's variant: a far note whose ledger count
    refused is written blue at its INK's middle, never its box's middle (STAGED EVALUATE `consequences.restate_pitch`)."""
    return _on(FAR_GUESS_INK_ENV)


def _vruns(ink: "np.ndarray") -> "np.ndarray":
    """per ink pixel, the height of the vertical run of ink through it"""
    H, W = ink.shape
    up = np.zeros((H, W), np.int32); acc = np.zeros(W, np.int32)
    for y in range(H):
        acc = (acc + 1) * ink[y]; up[y] = acc
    dn = np.zeros((H, W), np.int32); acc = np.zeros(W, np.int32)
    for y in range(H - 1, -1, -1):
        acc = (acc + 1) * ink[y]; dn[y] = acc
    return np.where(ink, up + dn - 1, 0)


def local_line_thickness(ink: "np.ndarray", box: Sequence[float], spacing: float, edge_y: float) -> Optional[float]:
    """The staff's own line thickness beside the head (INK): on its outer line, within `REACH_SPACES`+ of the head, the median
    height of the ink column through that line where it is no thicker than a line can be. None where fewer than 5 columns show it."""
    sp = float(spacing); x0, _y0, x1, _y1 = (float(v) for v in box); H, W = ink.shape
    xa, xb = max(0, int(x0 - 3.0 * sp)), min(W, int(x1 + 3.0 * sp))
    tmax = int(np.ceil(THICK_SHARE_OF_SPACE * sp))
    ea, eb = max(0, int(edge_y - THICK_SHARE_OF_SPACE * sp)), min(H, int(edge_y + THICK_SHARE_OF_SPACE * sp) + 1)
    t = ink[ea:eb, xa:xb].sum(axis=0)
    t = t[(t > 0) & (t <= tmax)]
    return float(np.median(t)) if len(t) >= 5 else None


def side_kinds(ink: "np.ndarray", box: Sequence[float], y: float, spacing: float, edge_y: float) -> Optional[Dict[str, Any]]:
    """What stands beside the head on each side at the line's row `y` (INK; `ink` True = ink; the box names the column):
    'end' -- a level stroke about a line thick, joined to the head, at least a line's end long; 'hidden' -- joined ink that long but too
    thick to be a line (it runs under a neighbour, an accidental, a stem); 'short' -- joined ink shorter than a line's end; 'white'.
    None where it cannot tell (no head columns under the box, no line thickness read beside it)."""
    sp = float(spacing); x0, y0, x1, y1 = (float(v) for v in box); H, W = ink.shape
    lt = local_line_thickness(ink, box, sp, edge_y)
    if lt is None or sp <= 0:
        return None
    ya, yb = max(0, int(y0 - 1.2 * sp)), min(H, int(y1 + 1.2 * sp)); xa, xb = max(0, int(x0 - 3.0 * sp)), min(W, int(x1 + 3.0 * sp))
    w = ink[ya:yb, xa:xb]
    if w.size == 0:
        return None
    V = _vruns(w); tmax = int(np.ceil(THICK_SHARE_OF_SPACE * sp)); thick = w & (V > tmax)
    tmin = max(1, int(round(LINE_MIN_SHARE_OF_LINE * lt)))
    smin = max(1, int(round(END_SHARE_OF_SPACE * sp)))
    dy = max(1, int(round(ROWS_SHARE_OF_LINE * lt)))
    gapmax = max(1, int(round(JOIN_GAP_SHARE_OF_LINE * lt)))
    thin = w & (V <= max(tmax, int(np.ceil(LINE_MAX_SHARE_OF_LINE * lt)))) & (V >= tmin)
    Kh = _vruns(thick.T).T; body = thick & (Kh >= 0.5 * sp)
    b0, b1 = int(x0 - xa), int(x1 - xa)
    cols = np.nonzero(body[max(0, int(y0 - ya)):int(y1 - ya) + 1, max(0, b0 - 2):b1 + 3].any(axis=0))[0]
    if not len(cols):
        return None
    hx0, hx1 = max(0, b0 - 2) + int(cols[0]), max(0, b0 - 2) + int(cols[-1])
    reach = int(REACH_SPACES * sp); out: List[str] = []
    for d in (-1, 1):
        mxthin = 0; mxink = 0
        for yy in range(int(round(y)) - ya - dy, int(round(y)) - ya + dy + 1):
            if not (0 <= yy < w.shape[0]):
                continue
            x = (hx0 - 1) if d < 0 else (hx1 + 1); run = 0; gap = 0; n = 0; got = 0
            while 0 <= x < w.shape[1] and n < reach:
                if w[yy, x]:
                    gap = 0; got += 1; run = run + 1 if thin[yy, x] else 0; mxthin = max(mxthin, run)
                else:
                    gap += 1; run = 0
                    if gap > gapmax:
                        break
                x += d; n += 1
            mxink = max(mxink, got)
        out.append("end" if mxthin >= smin else "hidden" if mxink >= smin else "short" if mxink >= 1 else "white")
    return dict(sides=out, line_px=round(lt, 2), end_px=smin)


def neither_side_shows(sk: Optional[Dict[str, Any]]) -> bool:
    """RULE A's test: both sides white or a scrap; never True where it could not tell."""
    return sk is not None and all(v in ("white", "short") for v in sk["sides"])


def streak_row(ink: "np.ndarray", ink_box: Sequence[float], spacing: float) -> Tuple[Optional[float], str]:
    """RULE B's look (INK): inside the head's own ink, the whites shut in by it. Two whites one above the other (the smaller at least
    `SECOND_WHITE_SHARE` of the larger) = a streak of black with white either side; returns (the streak's middle row, 'streak'),
    else (None, why)."""
    from scipy import ndimage as ndi
    sp = float(spacing); x0, y0, x1, y1 = (int(round(float(v))) for v in ink_box); H, W = ink.shape
    sub = ~ink[max(0, y0):min(H, y1 + 1), max(0, x0 - 1):min(W, x1 + 2)]
    if sub.size == 0:
        return None, "no_ink"
    lb, nn = ndi.label(sub)
    brd = set(np.unique(np.concatenate([lb[0], lb[-1], lb[:, 0], lb[:, -1]]))); comps = []
    for i in range(1, nn + 1):
        if i in brd:
            continue
        m = lb == i; a = int(m.sum())
        if a < WHITE_MIN_SHARE_OF_SPACE_SQ * sp * sp:
            continue
        ys = np.nonzero(m.any(axis=1))[0]; comps.append((a, int(ys[0]), int(ys[-1])))
    if not comps:
        return None, "no_white"
    comps.sort(reverse=True)
    if len(comps) >= 2:
        a, b = comps[0], comps[1]
        if (a[2] < b[1] or b[2] < a[1]) and b[0] >= SECOND_WHITE_SHARE * a[0]:
            up, lo = (a, b) if a[2] < b[1] else (b, a)
            return max(0, y0) + (up[2] + lo[1]) / 2.0, "streak"
    return None, "one_white"
