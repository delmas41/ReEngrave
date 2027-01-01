"""ROADMAP 2.593 (flag `OMR_HEAD_PLACE_FROM_INK`, ON by default since 2026-12-19): a notehead's place on the staff is read from its own ink against its own
staff's lines; the detector box only says where to look (Sean 2026-12-16: "boxes are only for identifying and the read must come from the
ink itself").

THE RULE (ours, in a musician's words): a head in a space stays between its two lines (it fills its space and stops at both lines); a head
on a line shows on both sides of its line, about the same on each side (a hollow head shows its hole on both sides). Heads that share one
column on one side of a stem are a third or more apart, never a second. The place is the one reading of the column that the ink does not
contradict. Where two readings fit, the head carries both steps as candidates and is written GUESSED (blue); where none fits, the position
is NOT READ (an abstention with its margin: the head is unread, red). Never from a box's centre, edge or size (round 2).
A hollow head's hole is part of its ink: each head of a reading has its hole at its step, and no hole in the reading's span is left without
a head (round 2). A box over two heads, or a far head beside the column, identifies no head of the column (round 2).

`head_place` is ONE pure function: page ink (bool, True = ink), the column's x range, one seed (y0, y1) per head (where to look; a box only
identifies a head), the five staff lines AT this x, the staff space. It returns a place per head or a refusal with every reading's reason.

The numbers (MEASUREMENTS on Litolff pp 2-3 and Brahms p1, judged single heads; they may only narrow until another publisher confirms):
 - black: a head on a line shows >= SHOW_BLACK sp of solid ink beyond its line on each side (judged q05 0.31 Litolff, 0.37 Brahms); a head in
   a space shows <= CLEAR_BLACK sp beyond its lines (judged q95 0.12 Litolff, 0.04 Brahms; max 0.19);
 - hollow: on a line q25 0.39 / median 0.51; in a space q95 0.20, max 0.25 (Litolff's hollow heads are taller than a space);
 - between the two cut-offs a check is UNSURE and the reading is not chosen.
"""
import itertools, os
import numpy as np

ENV = "OMR_HEAD_PLACE_FROM_INK"
#: round 2: where two readings of the ink fit, the head is pitched at the first and carries every step the ink allows, written GUESSED (blue)
#: through the existing ink-candidate path (`consequences._stacked_upper_verdict`, `export.stacked_upper_guess_of`)
GUESS_PITCH_REASON = "position_and_clef_head_place_candidates"
GUESS_REASON = "head_place_two_readings_fit"
SOURCE = "head_ink"
SHOW_BLACK, CLEAR_BLACK = 0.30, 0.22
SHOW_HOLLOW, CLEAR_HOLLOW = 0.34, 0.30
#: round 3: a hollow head's own ink beyond the line it sits on (both sides measured on judged hollow heads alone in their column: on a line,
#: the smaller own side is 0.36 sp at the lowest, n=46; in a space, the ink past either bounding line is 0.25 sp at the highest, n=42;
#: `micro/calib_show.py`). The OUTER-EDGE check (no head ink past the stack's bounding line) keeps the round-2 values below.
EDGE_SHOW_HOLLOW, EDGE_CLEAR_HOLLOW = 0.40, 0.32
VIRTUAL_SLACK = 0.15   # past a ledger step with no line printed there, a head may run on a little
#: heads whose boxes share at least this share of the narrower width, and whose centres are within this many spaces, are one column
COLUMN_X_SHARE = 0.5
COLUMN_Y_SPACES = 1.7
#: a box can identify ONE head only if it is at most this many spaces tall (judged heads' boxes: max 1.89 sp; the boxes over two heads
#: that pulled wrong readings in round 1 are 3.4 sp)
BOX_ONE_HEAD_MAX_SPACES = 2.5
#: r11: a box taller than that is looked through WHOLE for its head's step (a head is at least half a space inside its box's edges): the box
#: says where to look, the ink which step (Litolff p8 Clarinets bar 24: head + stem boxed, the middle-window read B4 under a C5 head)
TALL_BOX_WHOLE_WINDOW = True
#: r12 (the never): where no reading of a head's own ink fits, that ink does not choose the step -- never the centre of whatever ink is in the
#: window. The ink place is then filed EXACTLY as the place every other reader reads (`Q.NOTEHEAD_STAFF_POSITION`, main's today: same step,
#: same colour), and the row carries the refusal, the steps the ink allowed and how close each came. Not the finished fix for those heads
#: (they still answer from the box, as today); they are one situation on the loss ledger. Litolff truth pages, r11: the ink-centre order put
#: 11 of his right notes wrong and 4 wrong ones right, the box's step 11 right of the 19 that moved.
NO_READING_WRITES_AS_TODAY = True
NO_READING_WORDS = "no reading of this head's ink fits"
NOT_MEASURABLE_WORDS = "this head's ink could not be measured"
#: r13: where a reading of the head's own ink passes and its step DIFFERS from the step every other reader reads (main's, today), the head is
#: written at the INK's step, GUESSED (blue), carrying both steps -- the ink's first, the box's second; the box's step is only ever a candidate
#: here, never the answer. Where they agree: unchanged (plain). No measured bar exists above which such a reading is written plain (r13 report).
INK_BOX_DISAGREE_GUESSED = True
DISAGREE_PITCH_REASON = "position_and_clef_ink_and_box_disagree"
DISAGREE_REASON = "its ink and its box disagree on the line or space"

#: ROADMAP 2.593 r14 (rides `OMR_HEAD_PLACE_FROM_INK`; ADJUDICATE `ownership._bind_page_arc` via `ownership._ink_end_step`): a tie or slur
#: is judged by the places of the two notes it joins, and a note whose place was read from its own ink is at that place -- the arc binder
#: reads the same place the note is written at, never the box's edge, centre or extent. Two ends read from their ink are the same note
#: when their places are the same; never a tie between notes whose ink places differ; never a note's own place changed. A note whose
#: place was not read from its ink: as before.
ARC_ENDS_FROM_INK_PLACE = True
ARC_END_INK_SOURCE = "ink_place"


def note_arc_end_steps(binding, box_steps, ink_steps, heads) -> None:
    """A place for a replay to count arcs whose end steps the ink moved (no effect in the pipeline)."""
    return None
#: a hollow head's hole cut by its staff line is at most this tall, the line included; two holes in the spaces either side of one line
#: measure more (Litolff judged: one hole across its line q95 0.95 / max 0.98 sp; two holes either side q05 1.12, min 0.69 -- the cut-off
#: decides only where the hole is ALSO checked against the reading, so the overlap below 1.0 can only refuse, never misplace)
HOLE_ACROSS_LINE_MAX = 1.0
#: a head in a space has its hole in the middle of the space: within this many steps of it (judged Litolff hollow heads in a space:
#: median 0.07, q95 0.27; a hole half cut by a line sits about half a step off -- Clarinets bar 50's G4 hole at 5.53, the head on line 6)
HOLE_IN_SPACE_SPACES = 0.35
OWN_ROWS_KEPT = True
#: round 4: where no reading passes, the steps the head's own ink covers are filed as candidates (blue), at most this many
BOUND_CANDIDATES = True
BOUND_MAX = 3
#: round 5: a guessed head's candidates ordered by its own ink's centre (hole, else centroid)
CENTRE_ORDER = True
#: round 5: the inner side of a head whose neighbour in the reading is a whole space or more past its bounding line is an edge too
INNER_EDGES = True
#: a column inked for more than this many staff spaces through a row is a stem or barline (a head is ~1.2 sp tall)
TALL_STROKE = 3.0
THIN_STROKE = 0.5   # round 5: a tall column group this narrow (in staff spaces) is a stroke -- stems ~0.15 sp, Mozart's thick barlines ~0.3 sp
#: how far from a step's centre (sp) the head's own ink is looked for: under half a head's height
BOUND_REACH = 0.35
#: the head's own rows near a step must add up to this share of a staff space (a line's ragged edge is one or two rows)
BOUND_MIN_ROWS = 0.2
#: the head's own ink at those rows must be at least this wide (sp): a head is about 1.2-1.4 sp on all three publishers; a barline or stem ~0.15
BOUND_MIN_WIDTH = 0.6
GAP_BAND_CHECK = True
GAP_BAND_INSET = 0.25
#: both sides measured on judged columns (micro/gapband.py, round 3): the true reading's band 0 to 0.25, the other fitting readings' 1.0
GAP_BAND_MAX = 0.5
EDGE_JOINED = True
#: a row of the column this empty is white paper between two marks (share of the column's columns inked)
EDGE_WHITE_ROW = 0.05
#: two boxes overlapping this much are one head boxed twice
SAME_HEAD_IOU = 0.4
#: the five lines AT x: one shift of the cell's own lines within this many spaces
LOCAL_REACH_SPACES = 0.5
LOCAL_WINDOW_SPACES = 3.0


def enabled() -> bool:
    """ON by default (landed 2026-12-19, ROADMAP 2.593): off only when 0/empty/false/no/off."""
    return os.environ.get(ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


#: ROADMAP 2.593 r10 -- THE SEAM. Which readers take a head's place from its ink. As a musician says it: the ink decides the head's line or
#: space for its PITCH and for the tie or slur that follows the pitch -- the eight rounds measured those; every other reader of the place
#: (the dot's owner, the whole rest, the accidental's owner, the stem, the chord's seconds, the ledger count, the clef carry) reads it exactly
#: as it does with the flag OFF (`0`) until a round of its own measures it by ink. A reader of `Q.NOTEHEAD_STAFF_POSITION_INK` must be named here
#: (`tools/omr/tests/test_head_place_seam_2593.py` fails on any other).
INK_READERS = (
    "consequences.restate_pitch",                  # the pitch: step -> pitch, a guessed head's candidates
    "export._tie_end_unsure",                      # a tie end whose head place is unsure
    "ownership._local_position", "ownership._head_step", "ownership._guessed_steps", "ownership._position_detail",
    "ownership._tall_end_step", "ownership._head_extent",  # the tie/slur kind: same step at both ends (`adjudicate_arc_kind`, `_page_binding`)
    "ownership.adjudicate_arc_kind",
    "ownership._ink_end_step",                     # r14: the arc binder's end step is the place the note was read at from its ink (`_page_binding`)
    "gather.gather_head_place_second_look",        # r16: the second look's facts -- which heads the first look placed plainly, which carry two steps
    "export._head_place_refusals",                 # landing: which heads carry an ink place at all (`place_refusals_quantity_of`)
    "export._stands_on_that_staffs_lines_by_its_ink",  # 2.636 (built OFF): a head the page owner gave another staff by its box's middle is
                                                   # that staff's only where its ink was placed on that staff's lines
    "ownership._written_place",                    # ROADMAP 2.744 (under `OMR_ARC_BOUND_FIRST_THEN_NAMED`, default ON 2027-01-01): the place a tied note will be written at
    "ownership._plain_ink_place",                  # 2.637 (built OFF): the tie or slur judged by its ink -- the place its head's ink reads plainly
    "sign_by_its_ink._head_step",                  # ROADMAP 2.638 (LANDED ON 2026-12-24): the line or space a note is written at, for the sign its own ink stands level with
    "held_chord_ties._Page",                       # ROADMAP 2.672 (LANDED ON 2026-12-26, `OMR_HELD_CHORD_ON_ONE_STEM_TIES_BOTH`): reads only WHETHER a head carries an ink place row
                                                   # (the evidence it records for the tie); it takes no place from it
    "neighbour_staff_owner.articulation_on_the_neighbouring_staff",  # 2.641 (LANDED ON 2026-12-24, `OMR_MARK_OWNER_LOOKS_AT_THE_NEIGHBOURING_STAFF`): of two heads in one column on the neighbouring
                                                   # staff, the mark goes to the outer one by the step read from its ink (or its ledger lines)
    "position._readers_place",                     # ROADMAP 2.685 (LANDED ON 2026-12-27, `OMR_FAR_CHORD_STEM_WALK`): the place the readers give a far
                                                   # chord's box today, through `place_rows`, set against the stem walk's
    "export._head_steps",                          # ROADMAP 2.684 (b) (LANDED ON 2026-12-27, `OMR_REFUSED_HEAD_LEAVES_A_MARK`): the steps a WRITTEN head
                                                   # stands on, from its ink rows only (a refused head on one of them is that note's ink, not a lost note)
    "same_side.ink_read_the_place",                # ROADMAP 2.730 (default ON 2026-12-31 (Sean), `OMR_SAME_SIDE_STEP_NEVER_BOTH`): whether this head's own ink read
                                                   # the step its pitch is written at; only such a step counts in the same-side rule
)
#: handed an ink row (or its abstention) by a reader above, never reading the place themselves
INK_DETAIL_READERS = ("consequences._stacked_upper_verdict",)


def place_rows(ink_rows, plain_rows) -> list:
    """ROADMAP 2.593 landing -- THE ONE DEFINITION every `INK_READERS` reader takes a head's place through (each reader reads both rows
    itself and hands them here; no reader keeps its own copy of the test). As a musician says it: a head whose ink was read is at its ink's
    place; a head with no ink place on the record is read exactly as before the lane (the flag `0`).

    With the flag OFF: the place every reader shares (`plain_rows`). With it ON: every ink row (`ink_rows`), and -- PER HEAD -- the shared
    place of each head that carries no ink row at all. A record gathered with the flag carries an ink row for every head that has a shared
    one (the ink pass files a reading, a narrowing, or -- where the ink cannot tell -- the shared row copied with its refusal riding on it,
    `gather._place_as_today`), so on such a record this returns its ink rows unchanged; a record gathered before the lane carries none, so
    this returns its shared rows unchanged, in their order. Connects the earlier decided reading; never a new answer."""
    plain = list(plain_rows or ())
    if not enabled():
        return plain
    ink = list(ink_rows or ())
    if not plain:
        return ink
    have = {_row_head(r) for r in ink}
    return ink + [r for r in plain if _row_head(r) not in have]


def _row_head(r) -> str:
    """The head a place row (a log row or a saved record's row dict) belongs to."""
    s = r.get("subject") if isinstance(r, dict) else getattr(r, "subject", None)
    to_key = getattr(s, "to_key", None)
    return to_key() if callable(to_key) else str(s)


def place_refusals_quantity_of(head_has_ink_place: bool) -> str:
    """ROADMAP 2.593 landing (`place_rows`'s rule, for abstentions): the quantity whose refusal of a head's place a reader takes -- the ink's
    with the flag ON where the head carries an ink place on the record, else the shared one, exactly as with the flag OFF."""
    from .record import Q
    return Q.NOTEHEAD_STAFF_POSITION_INK if (enabled() and head_has_ink_place) else Q.NOTEHEAD_STAFF_POSITION


def place_q() -> str:
    """The quantity an INK_READERS reader takes the place from: the ink's with the flag ON, else the one place there is."""
    from .record import Q
    return Q.NOTEHEAD_STAFF_POSITION_INK if enabled() else Q.NOTEHEAD_STAFF_POSITION


#: ROADMAP 2.593 r7 (ON since 2026-12-19; ADJUDICATE `ownership._bind_page_arc` + EXPORT `export.arc_follows_guess_of`): an arc bound at both ends to two
#: notes, one of whose places is GUESSED (blue), where the guessed note's candidates do not all give one kind. As a musician says it: the tie or
#: slur the written (blue) note implies is written too, in blue at both notes, carrying the other kind -- a guess that follows a guess, never plain.
#: Never where the arc is open or unbound; never a head's pitch or candidates changed. With it OFF (`0`) the kind is unread and both notes are marked red (r5).
ARC_FOLLOWS_GUESS_ENV = "OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD"
ARC_FOLLOWS_GUESS_RULE = "arc_kind_follows_guessed_head"
ARC_FOLLOWS_GUESS_WORD = "tie or slur: follows a guessed note"


def arc_follows_guess_enabled() -> bool:
    """ON by default (landed 2026-12-19, ROADMAP 2.593): off only when 0/empty/false/no/off."""
    return os.environ.get(ARC_FOLLOWS_GUESS_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


#: ROADMAP 2.593 r7: a column of a mark's own ink counts where at least this share of a space is inked off the staff lines (a line's ragged edge is
#: one or two rows); the rows within LINE_ROW_HALF of a line are not the mark's
INK_COLUMN_MIN = 0.1
LINE_ROW_HALF = 0.1


def ink_right_edge(ink, box, line_ys, sp):
    """ROADMAP 2.593 r7: the rightmost page column of the mark's OWN ink in the place its box names -- the staff lines' rows set aside, a column
    counted only where it holds ink off the lines. The box only says where to look; None where no ink is there."""
    H, W = ink.shape[:2]
    x0, y0 = max(0, int(np.floor(box[0]))), max(0, int(np.floor(box[1])))
    x1, y1 = min(W, int(np.ceil(box[2]))), min(H, int(np.ceil(box[3])))
    if x1 <= x0 or y1 <= y0:
        return None
    sub = np.asarray(ink[y0:y1, x0:x1]) > 0
    half = max(1.0, LINE_ROW_HALF * sp)
    rows = np.arange(y0, y1)
    on_line = np.zeros(len(rows), dtype=bool)
    for ly in line_ys or ():
        on_line |= np.abs(rows - float(ly)) <= half
    sub = sub & ~on_line[:, None]
    cols = np.nonzero(sub.sum(axis=0) >= max(2.0, INK_COLUMN_MIN * sp))[0]
    if not len(cols):
        return None
    return float(x0 + int(cols[-1]) + 1)


def arc_claimed(log, page: int, shape):
    """ROADMAP 2.593 r3: the ink the page's arcs have ALREADY CLAIMED, as pixels -- the traced runs (`Q.SYSTEM_ARC` detail `trace`: `[x, y0, y1]`
    per page column, the ink run the follower walked; filed by `gather_system_arcs` BEFORE the head positions are read). Never the arc's box and
    never a fitted curve. None where the page has no traced arc (the trace is filed with `OMR_ARC_CLAIM`, default ON)."""
    from . import record as R
    from .record import Q, Scope
    H, W = int(shape[0]), int(shape[1])
    m = None
    for r in log.rows(Q.SYSTEM_ARC, R.page(int(page)), scope=Scope.SELF_AND_DESCENDANTS):
        for t in ((getattr(r, "detail", None) or {}).get("trace") or ()):
            try:
                x, a, b = int(t[0]), int(t[1]), int(t[2])
            except (TypeError, ValueError, IndexError):
                continue
            if 0 <= x < W and b >= a:
                if m is None:
                    m = np.zeros((H, W), bool)
                m[max(0, a):min(H, b + 1), x] = True
    return m


def local_lines(ink, lines, sp, x):
    """The five lines measured AT x: the one vertical shift (within LOCAL_REACH_SPACES) of the given lines that puts the most ink under all
    five together over LOCAL_WINDOW_SPACES either side of x (CLAUDE.md section 5: never a staff-wide value)."""
    H, W = ink.shape
    xa, xb = max(0, int(x - LOCAL_WINDOW_SPACES * sp)), min(W, int(x + LOCAL_WINDOW_SPACES * sp))
    r = int(round(LOCAL_REACH_SPACES * sp))
    if xb - xa < 3:
        return [float(v) for v in lines]
    best, bd = -1.0, 0
    for dy in range(-r, r + 1):
        tot = sum(float(ink[int(round(y)) + dy, xa:xb].mean()) for y in lines if 0 <= int(round(y)) + dy < H)
        if tot > best + 1e-9 or (abs(tot - best) <= 1e-9 and abs(dy) < abs(bd)):
            best, bd = tot, dy
    return [float(y) + bd for y in lines]


#: round 5: a box no wider and no taller than this (staff spaces) that no head reading fits may be a DOT the detector boxed as a head (the
#: same size as `aug_dot_join.DOT_SHAPED_MAX_SPACES`); its place is read from its own ink, as a dot's
DOT_BOX_MAX = 0.75


def dot_place(ink, box, lines, sp, claimed=None):
    """ROADMAP 2.593 r5: the staff position (half-steps from the top line, the head's unit) of a DOT the detector boxed as a head, read from
    the dot's own ink: the centre of the ink rows inside its box (a quarter space of margin), the rows of the five local lines left out.
    The box only says where to look. None where no ink of its own is there. Brahms p1 Clarinet bar 9 (`1/0/2/1/7`): with the head reader
    refusing the box (no head fits) the dot lost its height and the dotted B-flat beside it lost its dot."""
    H, W = ink.shape
    pad = 0.25 * sp
    x0, x1 = max(0, int(box[0] - pad)), min(W, int(box[2] + pad) + 1)
    y0, y1 = max(0, int(box[1] - pad)), min(H, int(box[3] + pad) + 1)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return None
    sub = ink[y0:y1, x0:x1].copy()
    if claimed is not None:
        sub &= ~np.asarray(claimed[y0:y1, x0:x1], dtype=bool)
    half = max(1.0, 0.12 * sp)          # a line's own rows: its centre +- about half a line's thickness
    ys = np.arange(y0, y1)
    keep = np.ones(len(ys), dtype=bool)
    for L in lines:
        keep &= np.abs(ys - L) > half
    w = sub.sum(axis=1).astype(float) * keep
    if w.sum() <= 0:
        return None
    yc = float((ys * w).sum() / w.sum())
    L = sorted(float(v) for v in lines)
    for k in range(4):
        if yc <= L[k + 1] or k == 3:
            return 2.0 * k + 2.0 * (yc - L[k]) / max(1e-6, (L[k + 1] - L[k]))
    return None


def columns(boxes, sp, inside=None):
    """Group head boxes (page px x0,y0,x1,y1) into columns: lists of indices. A box overlapping a member by SAME_HEAD_IOU is that head boxed
    twice and joins nothing. A box taller than BOX_ONE_HEAD_MAX_SPACES identifies no single head: it is neither a member nor masked.
    `inside[i]` False (a far head beyond the staff: placed by its ledger lines, page-facts) keeps box i out of other columns."""
    def iou(a, c):
        ix = max(0.0, min(a[2], c[2]) - max(a[0], c[0])); iy = max(0.0, min(a[3], c[3]) - max(a[1], c[1])); i = ix * iy
        u = (a[2] - a[0]) * (a[3] - a[1]) + (c[2] - c[0]) * (c[3] - c[1]) - i
        return i / u if u > 0 else 0.0
    out = {}
    one = [(b[3] - b[1]) <= BOX_ONE_HEAD_MAX_SPACES * sp for b in boxes]
    if inside is None:
        inside = [True] * len(boxes)
    for i, b in enumerate(boxes):
        col = [i]
        for j, o in enumerate(boxes):
            if j == i or not one[j] or not inside[j]:
                continue
            ov = min(o[2], b[2]) - max(o[0], b[0]); w = min(o[2] - o[0], b[2] - b[0])
            if ov < COLUMN_X_SHARE * w or abs((o[1] + o[3]) / 2 - (b[1] + b[3]) / 2) > COLUMN_Y_SPACES * sp:
                continue
            if any(iou(o, boxes[c]) > SAME_HEAD_IOU for c in col):
                continue
            col.append(j)
        others = [k for k in range(len(boxes)) if k not in col and one[k] and not any(iou(boxes[k], boxes[c]) > SAME_HEAD_IOU for c in col)]
        out[i] = (col, others)
    return out



def column_profile(ink, xa, xb, ytop, ybot, sp):
    """the column's own columns, stems taken out: a stem is a NARROW group of columns (at most 0.3 sp wide) whose ink runs on unbroken
    at least 0.7 sp beyond the head (above its top or below its bottom). A beam or an arc crossing is wide, and stays."""
    H,W=ink.shape; n=xb-xa
    def runs(y_start, step):
        out=np.zeros(n)
        for j in range(n):
            y=int(round(y_start)); c=0
            while 0<=y<H and ink[y,xa+j] and c<2*sp: c+=1; y+=step
            out[j]=c
        return out
    # start a little inside the head's seed edge so a stem joined to the head is followed out of it
    up=runs(ytop+0.15*sp,-1); dn=runs(ybot-0.15*sp,1)
    long_=(np.maximum(up,dn)>=0.7*sp+0.15*sp)
    keep=np.ones(n,bool); j=0
    while j<n:
        if long_[j]:
            k=j
            while k<n and long_[k]: k+=1
            if k-j<=max(2,0.3*sp): keep[max(0,j-1):min(n,k+1)]=False
            j=k
        else: j+=1
    if keep.sum()<0.5*n: keep[:]=True
    return keep
def set_aside(ink, claimed):
    """ROADMAP 2.593 r3: the page ink with what another mark has ALREADY CLAIMED set aside -- by ink, never by a box or a fitted curve.
    `claimed`: a bool page mask of pixels another reader has claimed (the arc trace's own pixel runs, `Q.SYSTEM_ARC` detail `trace`).
    A claim takes a column's ink run only where it holds that run WHOLE: where the run also holds ink nobody claimed (the arc meets a head's
    outline, a stem, a staff line), the whole run stays -- the claim stops where the other mark's ink begins, so it never eats a head.
    Returns a new array; `ink` is not changed."""
    if claimed is None or not claimed.any():
        return ink
    out = ink.copy()
    ys, xs = np.nonzero(claimed & ink)
    for x in np.unique(xs):
        col = ink[:, x]; cl = claimed[:, x]
        for y in np.unique(ys[xs == x]):
            if not out[y, x]:
                continue
            a = y
            while a > 0 and col[a - 1]: a -= 1
            b = y
            while b + 1 < len(col) and col[b + 1]: b += 1
            if cl[a:b + 1].all():
                out[a:b + 1, x] = False
    return out


def head_place(ink, xa, xb, seeds, lines, sp, occ_thr=0.25, show=None, clear=None, others=(), hollow=False, claimed=None):
    """See the module docstring. `others`: boxes of other marks (page px) whose area is neither this column's ink nor its absence.
    Returns {'place': [step per seed] or None, 'agree': [step or None per seed] where several readings fit, 'why', 'hyp', 'depth', 'seedpos'}."""
    if show is None: show=SHOW_HOLLOW if hollow else SHOW_BLACK
    if clear is None: clear=CLEAR_HOLLOW if hollow else CLEAR_BLACK
    eshow,eclear=(EDGE_SHOW_HOLLOW,EDGE_CLEAR_HOLLOW) if hollow else (show,clear)
    H,W=ink.shape; hs=sp/2.0
    xa=max(0,int(round(xa))); xb=min(W,int(round(xb)))
    L=[float(v) for v in lines]; L0=L[0]; L4=L[-1]
    ytop=min(s[0] for s in seeds); ybot=max(s[1] for s in seeds)
    ya=max(0,int(ytop-2.5*sp)); yb=min(H,int(ybot+2.5*sp))
    ys=np.arange(ya,yb)
    # line rows: near a staff line AND the line runs on across a wide stretch either side of the column (its own thickness, measured here)
    wa=max(0,int(xa-3*sp)); wb=min(W,int(xb+3*sp)); g=int(0.3*sp)
    fcols=np.array([x for x in range(wa,wb) if not (xa-g<=x<xb+g)])
    fl=ink[ya:yb][:,fcols] if len(fcols) else np.zeros((len(ys),0),bool)
    fv=np.ones_like(fl,bool)
    for (ox0,oy0,ox1,oy1) in others:   # another head beside the column is not the line
        r0=max(ya,int(oy0)); r1=min(yb,int(np.ceil(oy1))); cm=(fcols>=ox0)&(fcols<ox1) if len(fcols) else np.zeros(0,bool)
        if r1>r0 and cm.any(): fv[r0-ya:r1-ya][:,cm]=False
    fn=fv.sum(axis=1)
    lf=np.where(fn>=3,(fl&fv).sum(axis=1)/np.maximum(fn,1),0.0)
    isline=np.zeros(len(ys),bool)
    for l in L: isline|=(np.abs(ys-l)<=0.3*sp)&(lf>=0.7)
    loc=ink[ya:yb,xa:xb]
    if claimed is not None:
        # round 3: ink another mark has ALREADY CLAIMED (the arc trace's own pixel runs) is set aside before the head is read -- but a claim
        # takes a run of a column's ink only where it holds that run WHOLE, a staff line's rows seen through (a line separates runs, it is
        # never held): where the run also holds ink nobody claimed (a head's outline, a stem), the run stays, so a claim never eats a head
        cw=claimed[ya:yb,xa:xb]
        if (cw&loc).any():
            # a run that walls a hollow head's hole (white enclosed by ink across the row beside it) is the head's outline: never taken
            def _walls(k):
                if not (0<=k<loc.shape[0]): return False
                idx=np.flatnonzero(loc[k])
                return len(idx)>=2 and (~loc[k][idx[0]:idx[-1]+1]).sum()>=max(2,0.15*loc.shape[1])
            wall=[_walls(k) for k in range(loc.shape[0])]
            loc=loc.copy()
            for j in np.flatnonzero((cw&loc).any(axis=0)):
                c=loc[:,j]; k0=0; n=len(c)
                while k0<n:
                    if not c[k0] or isline[k0]: k0+=1; continue
                    k1=k0
                    while k1+1<n and c[k1+1] and not isline[k1+1]: k1+=1
                    if cw[k0:k1+1,j].all() and not ((k0>0 and wall[k0-1] and not isline[k0-1]) or (k1+1<n and wall[k1+1] and not isline[k1+1])):
                        c[k0:k1+1]=False
                    k0=k1+1
    keep=column_profile(ink,xa,xb,ytop,ybot,sp)
    win=loc[:,keep]
    valid=np.ones_like(win,bool)
    cols=np.arange(xa,xb)[keep]
    for (ox0,oy0,ox1,oy1) in others:   # another boxed mark's area: not this column's ink, and not its absence either
        r0=max(ya,int(oy0)); r1=min(yb,int(np.ceil(oy1))); cm=(cols>=ox0)&(cols<ox1)
        if r1>r0 and cm.any(): valid[r0-ya:r1-ya][:,cm]=False
    if OWN_ROWS_KEPT:
        # round 3: another mark's box never hides the rows of this column's OWN heads (a far head's box overlapping the head under it,
        # Litolff Oboes bars 38-43, hid the top half of the head on line 0 and no reading fit)
        for (s0,s1) in seeds:
            r0=max(ya,int(s0)); r1=min(yb,int(np.ceil(s1)))
            if r1>r0: valid[r0-ya:r1-ya]=True
    nv=valid.sum(axis=1)
    frac=np.where(nv>=max(2,0.4*len(cols)),(win&valid).sum(axis=1)/np.maximum(nv,1),0.0); occ=frac>=occ_thr
    if hollow:
        # a hollow head's row through its hole is two walls: inked at both sides of the column counts as the head's row
        for k in range(len(occ)):
            if not occ[k]:
                idx=np.flatnonzero(win[k]&valid[k])
                if len(idx)>=2 and (idx[-1]-idx[0]+1)>=0.6*len(cols) and frac[k]>=0.12: occ[k]=True
    # a hollow head's hole: a row of the column with ink, then white, then ink (the white is enclosed)
    # (round 2: across the WHOLE column, a stem included -- a stem on a hollow head's side is one wall of its hole; round 1 took the stem's
    # columns out first, and 33 hollow heads on a line lost the hole on the stem's side)
    def holerow(k):
        r=loc[k]
        idx=np.flatnonzero(r)
        if len(idx)<2: return False
        inner=~r[idx[0]:idx[-1]+1]
        return inner.sum()>=max(2,0.15*(xb-xa)) and not isline[k]
    # staff step of a row against the lines AT this x (piecewise between the five lines, the mean gap beyond them)
    gap=(L4-L0)/4.0
    def pos_of(y):
        if y<=L0: return (y-L0)/(gap/2)
        if y>=L4: return 8+(y-L4)/(gap/2)
        i=min(3,int(np.searchsorted(L,y))-1); return 2*i+2*(y-L[i])/(L[i+1]-L[i])
    def y_of(p):
        if p<=0: return L0+p*gap/2
        if p>=8: return L4+(p-8)*gap/2
        i=min(3,int(p//2)); return L[i]+(p-2*i)/2*(L[i+1]-L[i])
    def edge(l_pos, side):
        """first row index beyond the line at step l_pos on side -1 (above) / +1 (below); a ledger step (no staff line) -> the row at it"""
        yl=y_of(l_pos); i=int(round(yl))-ya
        if 0<=l_pos<=8:
            j=i
            # walk through this line's own rows
            k=i
            while 0<=k<len(ys) and (isline[k] or abs(ys[k]-yl)<1.0): k+=side
            return k+side   # one row more: the line's own soft edge is not the head's ink
        return i
    fullwin=loc
    def extent(k):
        # how wide the row's ink reaches across the column, stems included (a stem on a head's side is the edge of its width),
        # given ink of its own beside any stem
        if frac[k]<0.2: return 0.0
        idx=np.flatnonzero(fullwin[k]); return (idx[-1]-idx[0]+1)/fullwin.shape[1] if len(idx) else 0.0
    def depth(l_pos, side):
        """head ink attached to the line on that side: contiguous inked rows from the line's edge, in sp; and whether it reached the next line.
        ATTACHED means head-wide where it meets the line (a head is wide at a line it sits on or against; a stroke or an arc's end crossing is not)"""
        k=edge(l_pos,side); n=0; nxt=y_of(l_pos+2*side)
        near=[kk for kk in range(k,k+side*max(2,int(round(0.15*sp))),side) if 0<=kk<len(ys)]
        if not near or max(extent(kk) for kk in near)<0.6: return 0.0, False
        solid=(lambda kk: occ[kk]) if hollow else (lambda kk: frac[kk]>=0.5)   # a black head is solid ink; a beam or slur crossing it is not
        while 0<=k<len(ys) and solid(k) and not isline[k] and (ys[k]-nxt)*side<0: n+=1; k+=side
        reached= (0<=k<len(ys) and isline[k])
        return n/sp, reached
    seedpos=[pos_of((s[0]+s[1])/2) for s in seeds]
    cands=[[p for p in range(int(np.floor(sp_-1.5)),int(np.ceil(sp_+1.5))+1) if abs(p-sp_)<=1.5] for sp_ in seedpos]
    if TALL_BOX_WHOLE_WINDOW:
        # r11: a box taller than one head says only that its head is somewhere INSIDE it (a head boxed with its stem: Litolff p8 Clarinets
        # bar 24) -- the head's step is looked for across the whole box, never only near the box's middle, and never outside the box
        for i,(s0,s1) in enumerate(seeds):
            if (s1-s0)>BOX_ONE_HEAD_MAX_SPACES*sp:
                lo=int(np.ceil(pos_of(s0)+1.0)); hi=int(np.floor(pos_of(s1)-1.0))
                if hi>=lo: cands[i]=list(range(lo,hi+1))
    D={}
    def dep(l,side):
        if (l,side) not in D: D[(l,side)]=depth(l,side)
        return D[(l,side)]
    # where the holes ARE: runs of hole rows; a staff line's rows between two runs are bridged when the whole is one hole's height (a line
    # through a hole); each hole's middle is the step its head sits at
    holes=[]
    if hollow:
        hr=[holerow(k) for k in range(len(ys))]
        zone=np.zeros(len(ys),bool)
        for l in L: zone|=np.abs(ys-l)<=0.3*sp
        runs=[]; k=0
        while k<len(ys):
            if hr[k]:
                a0=k
                while k<len(ys) and hr[k]: k+=1
                runs.append([a0,k-1])
            else: k+=1
        merged=[]
        for r in runs:
            if (merged and all(zone[j] for j in range(merged[-1][1]+1,r[0])) and r[0]-merged[-1][1]-1<=0.6*sp
                    and (r[1]-merged[-1][0]+1)<=HOLE_ACROSS_LINE_MAX*sp):
                merged[-1][1]=r[1]
            else: merged.append(list(r))
        for a0,a1 in merged:
            if (a1-a0+1)>=max(3,0.2*sp): holes.append(pos_of((ys[a0]+ys[a1])/2.0))
    out_depth={}
    for l in range(-2,11,2):
        for side in (-1,1): out_depth[(l,side)]=dep(l,side)[0]
    results=[]; bands={}
    def readings(min_gap):
        for P in itertools.product(*cands):
            order=np.argsort(seedpos); Ps=[P[i] for i in order]
            if any(Ps[i+1]-Ps[i]<min_gap for i in range(len(Ps)-1)): continue
            yield P,Ps
    # heads in one column are a third or more apart; a second in one column (two voices at one x) is tried only where no such reading fits
    for gap_pass in (2,1):
     if gap_pass==1 and any(r[1]=='fits' for r in results): break
     for P,Ps in readings(gap_pass):
        if gap_pass==1 and not any(Ps[i+1]-Ps[i]==1 for i in range(len(Ps)-1)): continue
        if min(Ps)<-1 or max(Ps)>9: continue
        verdict='fits'; why=[]; close=[]; closeh={}
        for p in Ps:
            if p%2==0:
                for side in (-1,1):
                    d,_=dep(p,side)
                    if d<clear: verdict='no'; why.append(f'line {p}: nothing on side {side:+d}')
                    elif d<show and verdict=='fits': verdict='unsure'; why.append(f'line {p}: {d:.2f}sp on side {side:+d}')
                    close.append(d-show); closeh.setdefault(p,[]).append(d-show)
                da,db=dep(p,-1)[0],dep(p,1)[0]
                if min(da,db)>=clear and min(da,db)<0.5*max(da,db): verdict='no'; why.append(f'line {p}: not the same on both sides ({da:.2f}/{db:.2f}sp)')
                if hollow:
                    yl=y_of(p)
                    for side in (-1,1):
                        k=edge(p,side); ok=False
                        for kk in range(k, k+side*int(0.35*sp), side):
                            if 0<=kk<len(ys) and holerow(kk): ok=True; break
                        if not ok: verdict='no'; why.append(f'line {p}: hollow head shows no hole on side {side:+d}')
        # the stack's outer edges: no head ink beyond the bounding line. Round 5: and the INNER side of a head whose neighbour in the reading
        # is far (the neighbour's own ink starts a whole space or more past the line bounding this head): a head ends at its line there too
        # (Mozart 40 violins: a head on the top line with a chord note in space 3 read also as the space above, its lower half below the top
        # line left in the gap between the two heads)
        top,bot=Ps[0],Ps[-1]
        sides=[(top,-1),(bot,1)]
        if INNER_EDGES:
            for a_,b_ in zip(Ps,Ps[1:]):
                for p,side,nb in ((a_,1,b_),(b_,-1,a_)):
                    bl=p+side if p%2 else p+2*side
                    if (nb-bl)*side>=2: sides.append((p,side))
        for p,side in sides:
            bl=p+side if p%2 else p+2*side   # the line bounding the head's ink on that side
            if bl<-2 or bl>10: continue
            d,_=dep(bl,side)
            if EDGE_JOINED and not (0<=bl<=8) and d>0:
                # round 3: past a LEDGER step (no staff line there to join marks) the ink counts as the head's only where it is joined to the
                # head: a white row between the head's own step and the bounding step means the ink beyond is another mark's (Litolff Horns /
                # Cello & Bass bar 32: a dynamic under a head on the bottom line)
                ka=int(round(y_of(p)))-ya; kb=int(round(y_of(bl)))-ya
                gap_rows=[kk for kk in range(min(ka,kb),max(ka,kb)+1) if 0<=kk<len(ys) and not isline[kk] and frac[kk]<=EDGE_WHITE_ROW]
                if gap_rows: d=0.0
            sl=0.0 if 0<=bl<=8 else VIRTUAL_SLACK
            d=d-sl
            if d>=eshow: verdict='no'; why.append(f'edge line {bl}: {d:.2f}sp beyond on side {side:+d}')
            elif d>eclear and verdict=='fits': verdict='unsure'; why.append(f'edge line {bl}: {d:.2f}sp beyond')
            close.append(eclear-d); closeh.setdefault(p,[]).append(eclear-d)
        # a head in a space fills its space (touches both lines) unless another head of the column is beside it
        for p in Ps:
            if p%2:
                for side in (-1,1):
                    l=p+side
                    if not (0<=l<=8): continue   # the open side of a space outside the staff: no line to fill to
                    d,reached=dep(l,-side)
                    closeh.setdefault(p,[]).append(d-show)
                    if d<show and not reached: verdict='no'; why.append(f'space {p}: empty against line {l}')
                if hollow:
                    ym=y_of(p); km=int(round(ym))-ya
                    if not any(0<=kk<len(ys) and holerow(kk) for kk in range(km-int(0.2*sp),km+int(0.2*sp)+1)):
                        verdict='no'; why.append(f'space {p}: hollow head shows no hole in its space')
        # round 3: between two heads of a reading a fourth or more apart, the paper shows between them: a head-wide band of solid ink
        # where the reading puts no head is a head it moved (Brahms Bassoon / Viola bar 8, Litolff Horns bars 35 and 43: a head on the top
        # line read as above it). Never on a line's own rows. Black heads only: a hollow head's witness is its hole (checked below: no hole
        # inside the reading's span without a head), and a band between hollow heads is as often a tie or a slur passing.
        if GAP_BAND_CHECK and not hollow:
            for p,q in zip(Ps,Ps[1:]):
                if q-p<3: continue
                ks=[k for k in range(int(np.ceil(y_of(p+1+GAP_BAND_INSET)))-ya,int(np.floor(y_of(q-1-GAP_BAND_INSET)))-ya+1) if 0<=k<len(ys) and not isline[k]]
                if ks:
                    share=sum(1 for k in ks if frac[k]>=0.5 and extent(k)>=0.6)/len(ks); bands[(tuple(Ps),p,q)]=round(share,3)
                    if share>=GAP_BAND_MAX: verdict='no'; why.append(f'between {p} and {q}: a head-wide band of ink ({share:.2f}) where the reading puts no head')
        if hollow and holes and verdict!='no':
            # every head of the reading has its hole at its step, and no hole inside the reading's span is left without a head
            for p in Ps:
                tol=HOLE_IN_SPACE_SPACES if p%2 else 0.6
                if not any(abs(h-p)<=tol for h in holes): verdict='no'; why.append(f'{p}: no hole at that step')
            for h in holes:
                if Ps[0]-1<=h<=Ps[-1]+1 and not any(abs(h-p)<=0.6 for p in Ps): verdict='no'; why.append(f'a hole at {h:.1f} that no head has')
        results.append((tuple(P),verdict,why,min(close) if close else 0.0,{q:min(v) for q,v in closeh.items()}))
    fits=[r for r in results if r[1]=='fits']; unsure=[r for r in results if r[1]=='unsure']
    # how close the column came: the best reading's signed margin in sp (>= 0: every check of it cleared its cut-off)
    margin=round(float(max(r[3] for r in results)),3) if results else None
    out={'gap_bands':bands,'margin':margin,'holes':[round(float(h),2) for h in holes],'depth':out_depth,'seedpos':[round(v,2) for v in seedpos],'hyp':[(r[0],r[1],r[2][:2]) for r in results]}
    if len(fits)==1 and not unsure:
        out['place']=list(fits[0][0]); out['why']='one reading fits'
    elif len(fits)==1:
        out['place']=None; out['why']='one fits, another is unsure'; out['near']=[u[0] for u in unsure]
    elif len(fits)>1:
        # heads every fitting reading agrees on
        agree=[fits[0][0][i] if all(f[0][i]==fits[0][0][i] for f in fits) else None for i in range(len(seeds))]
        out['place']=None; out['agree']=agree; out['why']=f'{len(fits)} readings fit'
        # per head, the steps the fitting readings give it: the ink's own candidates (a narrowing from ink, written GUESSED)
        # round 3: ordered by the INK's own margin for THAT head -- how far its own checks (its line or space, its outer edge) cleared their
        # cut-offs in the best fitting reading that puts it there; never by the box. Equal margins keep the lower step first.
        def _best(i):
            best={}
            for f in fits:
                st=f[0][i]; m=float(f[4].get(st,0.0))
                best[st]=max(best.get(st,-9.0),m)
            return best
        out['candidate_margins']=[]
        out['candidates']=[]
        for i in range(len(seeds)):
            b_=_best(i); order=sorted(b_,key=lambda st:(-round(b_[st],6),st))
            out['candidates'].append(order); out['candidate_margins'].append([round(b_[st],3) for st in order])
    else:
        out['place']=None; out['why']='no reading fits'
    if out['place'] is None and not out.get('candidates') and BOUND_CANDIDATES:
        # round 4: NO READING PASSED, but the head's own ink still bounds its place. Per head, the steps a reading gave it whose centre
        # row holds the column's ink (the ink covers that step), ordered by how close the best reading putting it there came: fewest
        # failed checks, then the larger signed margin -- the ink's own evidence, never the box. At most BOUND_MAX steps. Written GUESSED
        # (blue) carrying them, so the note, its ties, its chord and its accidental stay in the file. None where no step has ink of its own.
        def _inked(st):
            # the head's OWN ink within its half-height of the step -- a staff line's rows never count (a line is not a head: over blank
            # staff the lines alone give no candidate)
            k=int(round(y_of(st)))-ya; w=max(1,int(round(BOUND_REACH*sp)))
            # and more than a line's ragged edge: at least BOUND_MIN_ROWS of a staff space of such rows
            # and the ink there is as wide as a head (read on the page's ink, the box only says where to look; claimed ink set aside):
            # a barline, a stem or a clef's stroke under a box is narrow, a head is not
            n=sum(1 for kk in range(k-w,k+w+1) if 0<=kk<len(ys) and occ[kk] and not isline[kk] and _head_wide(kk+ya))
            return n>=max(2,BOUND_MIN_ROWS*sp)
        def _head_wide(y):
            x0=max(0,int(xa-0.5*sp)); x1=min(W,int(xb+0.5*sp))
            row=ink[y,x0:x1].copy()
            if claimed is not None: row&=~claimed[y,x0:x1]
            # round 5: a column whose ink runs on through this row for more than two staff spaces is a stem or a barline, never a head's
            # breadth (a head is about 1.2 sp tall on all three publishers): a thick barline under a box gives no candidate
            tall=[]
            for j in np.flatnonzero(row):
                xx=x0+j; a_=y; b_=y; lim=int(TALL_STROKE*sp)
                while a_-1>=0 and ink[a_-1,xx] and y-a_<=lim: a_-=1
                while b_+1<ink.shape[0] and ink[b_+1,xx] and b_-y<=lim: b_+=1
                if b_-a_>lim: tall.append(j)
            # only a THIN tall stroke is a stem or a barline (narrower than THIN_STROKE spaces): two heads of a second stacked in one column
            # are tall but broad, and stay a head's breadth (Mozart p0 Bassi bar 2: four heads of seconds went unread with every tall column out)
            k=0
            while k<len(tall):
                e=k
                while e+1<len(tall) and tall[e+1]==tall[e]+1: e+=1
                if tall[e]-tall[k]+1<=THIN_STROKE*sp: row[tall[k]:tall[e]+1]=False
                k=e+1
            idx=np.flatnonzero(row)
            if not len(idx): return False
            gap=max(1,int(0.6*sp)) if hollow else 1
            best=run=1
            for j in range(1,len(idx)):
                run=run+(idx[j]-idx[j-1]) if idx[j]-idx[j-1]<=gap else 1
                best=max(best,run)
            return best>=BOUND_MIN_WIDTH*sp
        bc=[]; bm=[]
        for i in range(len(seeds)):
            best={}
            for r_ in results:
                st=r_[0][i]
                if not _inked(st): continue
                key=(len(r_[2]),-float(r_[3]))
                if st not in best or key<best[st]: best[st]=key
            order=sorted(best,key=lambda st:(best[st],st))[:BOUND_MAX]
            bc.append(order); bm.append([[best[st][0],round(-best[st][1],3)] for st in order])
        if all(bc):
            out['candidates']=bc; out['candidate_margins']=bm; out['bound']=True
    if out.get('candidates') and CENTRE_ORDER:
        # round 5: a GUESSED head's candidates are ordered by where its own ink is centred -- a hollow head by its hole's centre where a
        # hole is seen inside the head's rows, else (and a black head always) the centroid of the head's own ink in its rows (the stem's
        # and any tall stroke's columns out, claimed runs set aside, staff-line rows bridged from the rows above and below). The step
        # nearest that centre first. It ORDERS only: on the judged heads it is never sure enough to decide (both sides measured, FINDINGS).
        cent=[]
        for i,(s0,s1) in enumerate(seeds):
            c=None
            if hollow and OWN_HOLE:
                # round 8: the head's OWN hole (the white its own ink ring encloses), never the holes a window around the box happens to hold;
                # exactly one, or none is read (two holes of one head are never averaged)
                # (a half hole -- half of an on-line head's hole, its other half unseen -- places nothing)
                oh=[h for h in own_holes(ink,xa,xb,s0,s1,L,sp,pos_of,claimed=claimed) if not h['half']]
                # and a hole that names no step the ink's own readings give this head is another head's (Litolff p3 Bassoons bar 67: the
                # hole of an unboxed G3 below the box's Bb3) -- it orders nothing
                if len(oh)==1 and any(abs(oh[0]['pos']-st)<0.5 for st in out['candidates'][i]):
                    c=oh[0]['pos']; src='own hole across a line' if oh[0]['across_line'] else 'own hole'
            elif hollow and holes:
                hs_=[h for h in holes if pos_of(s0)-0.5<=h<=pos_of(s1)+0.5]
                if hs_: c=float(np.mean(hs_)); src='hole'
            if c is None:
                c=_centroid(loc,ya,xa,s0,s1,isline,sp,pos_of,ink=ink); src='centroid'
            if c is not None:
                cs=out['candidates'][i]
                out['candidates'][i]=sorted(cs,key=lambda st:(abs(st-c),st))
                if out.get('candidate_margins'):
                    mm=dict(zip(cs,out['candidate_margins'][i])); out['candidate_margins'][i]=[mm[st] for st in out['candidates'][i]]
            cent.append(None if c is None else (round(c,2),src))
        out['centres']=cent
        if hollow and OWN_HOLE and OWN_HOLE_DECIDES:
            # round 8: the head's own hole DECIDES a guessed hollow head where it names one of the ink's own candidates: a hole joined
            # across a line is the head ON that line (the musician's reading), a whole hole not across a line is the head in its space.
            # Every head of the column must be decided so, or none is (the column stays GUESSED, ordered as above).
            dec=[]
            for i,cc in enumerate(cent):
                st=None
                if cc is not None and cc[1].startswith('own hole'):
                    v=cc[0]; st=int(round(v))
                    if (cc[1]=='own hole across a line')!=(st%2==0) or abs(v-st)>OWN_HOLE_DECIDE_MAX or st not in out['candidates'][i]: st=None
                dec.append(st)
            if dec and all(d is not None for d in dec):
                out['place']=dec; out['why']='own hole'; out['decided_by_own_hole']=True
    return out


# ROADMAP 2.593 r8: THE HEAD'S OWN HOLE. A hollow head's hole is the white its OWN ink ring encloses -- found from the ink, never by scanning a
# window: the box only says where to look. Cut-offs in the page's own staff spaces (sp) or its own staff-line thickness, measured locally.
OWN_HOLE = True
OWN_HOLE_DECIDES = True      # round 8: measured on every judged head, both plates: 0 go wrong (FINDINGS round 8)
OWN_HOLE_DECIDE_MAX = 0.45   # the hole's centre within this many steps of the step it names (judged heads: at most 0.40)
OWN_LOOK_SPACES = 1.0        # where to look: the head's rows and columns, padded this much (a hole leaking out of it is not enclosed)
OWN_PAD_SPACES = 0.25        # a ring's ink is the head's when at least OWN_SHARE of it lies within the head's place padded this much
OWN_SHARE = 0.5
RING_OWN_SHARE = 0.8         # a hole is this head's when at least this share of the ink closing it (lines and stems aside) is the head's own
HOLE_MIN_SPACES2 = 0.03      # a hole's least area, in square staff spaces (a speck of white in a blot is not a hole)
HOLE_MAX_TALL = 1.0          # a hole is never taller than a head (a head is 1.15-1.31 sp on all three publishers)
HOLE_MAX_WIDE = 1.6
#: a piece of ink closing a hole is one of its rings when it holds at least this share of the hole's own ring ink
RING_PIECE_SHARE = 0.25
#: px: how near the head's own ring an arc's claimed ink must lie to stand as the ring's wall (the gap a claim cuts is a pixel or two)
CLAIM_WALL_PX = 2
JOIN_X_SPACES = 0.5          # ...and the two halves lie within this much of each other across (a hollow head's hole is a TILTED oval)
JOIN_MAX_TALL = 1.2          # a hole joined across a line is still one head's hole: never taller than a head (1.15-1.31 sp, all three publishers)
HALF_HOLE_MAX = 0.57         # a hole shorter than this is HALF a hole (an on-line head's, its other half unseen): it places nothing.
                             # Measured on the judged hollow heads: whole holes of heads in a space 0.62-0.97 sp, halves 0.13-0.52 sp
JOIN_SLACK_LINES = 0.5       # two halves are one hole across a line when the ink between them is that line's own thickness, +- this share of it
STEM_RUN_SPACES = 2.0        # a thin column of ink running on longer than this is a stem or a barline, not a ring


def _ring_pieces(labels, ring_of):
    """r8: the rings a hole is closed by -- every piece holding at least RING_PIECE_SHARE of its own ring ink. A head that fills its space
    has its ring's top and bottom ON the two lines, so its ring is two pieces (left and right) once the line rows are set aside; both close it."""
    cnt = np.bincount(labels)
    return {int(ring_of[k]) for k in np.nonzero(cnt)[0] if cnt[k] >= RING_PIECE_SHARE * cnt.sum()}


def own_holes(ink, xa, xb, s0, s1, line_ys, sp, pos_of, claimed=None):
    """ROADMAP 2.593 r8: the holes a hollow head's OWN ink ring encloses. `xa`..`xb`, `s0`..`s1`: where the box says to look (page px);
    `line_ys`: the five staff lines AT this x. A hole is white enclosed by ink (it does not leak out of the look region). It is the head's
    when the ink closing it -- the staff line's rows and any thin stroke (a stem) aside -- is the head's own ink: ink connected (lines and
    stems aside) to a piece that lies mostly within the head's place. A neighbour's hole is closed by the neighbour's ring, not this one's.
    Two such holes one above the other with exactly a staff line's own thickness of ink between them are ONE hole of a head ON that line
    (the musician's reading). Returns [{'pos': step, 'rows': (top, bottom), 'across_line': bool, 'area': px}], top to bottom."""
    from scipy import ndimage as _nd
    H, W = ink.shape
    pad = OWN_LOOK_SPACES * sp
    r0 = max(0, int(s0 - pad)); r1 = min(H, int(np.ceil(s1 + pad))); c0 = max(0, int(xa - pad)); c1 = min(W, int(np.ceil(xb + pad)))
    if r1 - r0 < 4 or c1 - c0 < 4:
        return []
    I = ink[r0:r1, c0:c1]
    taken = np.zeros_like(I)
    if claimed is not None:
        I = set_aside(ink, claimed)[r0:r1, c0:c1]
        taken = ink[r0:r1, c0:c1] & ~I          # ink an arc claimed (its own trace): set aside for whose ring it is, never for the white it closes
    # the staff line's own rows at this x, measured locally: rows near a line inked across most of the look region's outer columns
    rows = np.arange(r0, r1)
    outer = np.r_[0:max(1, int(0.3 * sp)), max(0, (c1 - c0) - int(0.3 * sp)):(c1 - c0)]
    isline = np.zeros(len(rows), bool); thick = {}
    for ly in line_ys:
        near = np.abs(rows - ly) <= 0.3 * sp
        band = near & (I[:, outer].mean(axis=1) >= 0.5)
        if band.any():
            isline |= band; thick[float(ly)] = int(band.sum())
    # thin tall strokes (a stem, a barline): columns of a run longer than STEM_RUN_SPACES, in groups narrower than THIN_STROKE
    tallc = np.zeros(c1 - c0, bool)
    for j in range(c1 - c0):
        col = ink[max(0, r0 - int(2 * sp)):min(H, r1 + int(2 * sp)), c0 + j]; best = run = 0
        for v in col:
            run = run + 1 if v else 0
            best = max(best, run)
        tallc[j] = best > STEM_RUN_SPACES * sp
    j = 0
    while j < len(tallc):
        if tallc[j]:
            k = j
            while k + 1 < len(tallc) and tallc[k + 1]: k += 1
            if k - j + 1 > THIN_STROKE * sp: tallc[j:k + 1] = False
            j = k + 1
        else:
            j += 1
    ring_ink = I.copy(); ring_ink[isline] = False; ring_ink[:, tallc] = False
    lab, n = _nd.label(ring_ink, structure=np.ones((3, 3), bool))
    if n == 0:
        return []
    p = OWN_PAD_SPACES * sp
    inside = np.zeros_like(ring_ink)
    inside[max(0, int(s0 - p) - r0):max(0, int(np.ceil(s1 + p)) - r0), max(0, int(xa - p) - c0):max(0, int(np.ceil(xb + p)) - c0)] = True
    tot = _nd.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    ins = _nd.sum(inside.astype(int), lab, index=np.arange(1, n + 1))
    own = np.zeros(n + 1, bool); own[1:] = (ins / np.maximum(tot, 1)) >= OWN_SHARE
    # the walls a hole may have: the head's own ink, the staff line's own rows and a thin stroke (a stem on a hollow head's side is one
    # wall of its hole, round 2) -- another mark's ink is no wall, so white closed only by a neighbour's stem or head leaks out
    # (the head's OWN stem only: a thin stroke within the head's columns; a neighbour's stem or a barline beside it is no wall)
    ownc = tallc.copy(); ownc[:max(0, int(xa - 0.15 * sp) - c0)] = False; ownc[max(0, int(np.ceil(xb + 0.15 * sp)) - c0):] = False
    # an arc's claimed ink where it meets the head's own ring (a tie ending on the head takes the ring's top with it) still closes the hole:
    # the white is enclosed by ink whoever claimed it -- claimed ink is never TAKEN for the head, only kept as its wall
    rest = taken & _nd.binary_dilation(own[lab], structure=np.ones((3, 3), bool), iterations=CLAIM_WALL_PX)
    walls = own[lab] | rest | (I & isline[:, None]) | (I & ownc[None, :])
    # which ring a piece belongs to: pieces of one ring the claim cut apart are one ring again through the claimed ink between them (never
    # through a stem: two heads on one stem are two rings)
    lab2, _n2 = _nd.label(ring_ink | rest, structure=np.ones((3, 3), bool))
    ring_of = np.zeros(n + 1, int)
    for k_, (sl_y, sl_x) in enumerate(_nd.find_objects(lab), start=1):
        if sl_y is not None:
            ring_of[k_] = int(lab2[sl_y, sl_x][lab[sl_y, sl_x] == k_][0])
    wl, wn = _nd.label(~walls)
    edge = set(np.unique(np.r_[wl[0], wl[-1], wl[:, 0], wl[:, -1]]).tolist())
    found = []
    for k in range(1, wn + 1):
        if k in edge:
            continue
        m = wl == k; area = int(m.sum())
        if area < max(3, HOLE_MIN_SPACES2 * sp * sp):
            continue
        ry, rx = np.nonzero(m)
        if ry.max() - ry.min() + 1 > HOLE_MAX_TALL * sp or rx.max() - rx.min() + 1 > HOLE_MAX_WIDE * sp:
            continue
        dm = _nd.binary_dilation(m, structure=np.ones((3, 3), bool))
        ring = dm & ring_ink
        rl = lab[ring]
        if not len(rl) or ((own[rl].sum() + int((dm & rest).sum())) / (len(rl) + int((dm & rest).sum()))) < RING_OWN_SHARE:
            continue
        found.append({'top': int(ry.min()) + r0, 'bottom': int(ry.max()) + r0, 'x0': int(rx.min()) + c0, 'x1': int(rx.max()) + c0, 'area': area,
                      'mains': {int(ring_of[np.bincount(rl[own[rl]]).argmax()])}, 'rings': _ring_pieces(rl[own[rl]], ring_of)})
    found.sort(key=lambda h: h['top'])
    # FIRST the halves across a line: a piece above a staff line and a piece below it with exactly the line's own thickness of ink between
    # them, close across (a hollow head's hole is a TILTED oval), and no taller together than a head, are ONE hole of a head ON that line
    used = set(); out = []
    for i, a in enumerate(found):
        if i in used:
            continue
        a = dict(a, across_line=False)
        for j in range(i + 1, len(found)):
            h = found[j]
            if j in used:
                continue
            gap = h['top'] - a['bottom'] - 1
            lys = [ly for ly in thick if a['bottom'] < ly < h['top']]
            if (len(lys) == 1 and max(a['x0'], h['x0']) - min(a['x1'], h['x1']) <= JOIN_X_SPACES * sp
                    and all(isline[y - r0] for y in range(a['bottom'] + 1, h['top']))
                    and abs(gap - thick[lys[0]]) <= max(1.0, JOIN_SLACK_LINES * thick[lys[0]])
                    and h['bottom'] - a['top'] + 1 <= JOIN_MAX_TALL * sp):          # one head's hole, not two heads' holes either side
                a.update(bottom=h['bottom'], x0=min(a['x0'], h['x0']), x1=max(a['x1'], h['x1']), area=a['area'] + h['area'], across_line=True,
                         line=lys[0], rings=a['rings'] | h['rings'], mains=a['mains'] | h['mains'], halves=((a['top'], a['bottom']), (h['top'], h['bottom'])))
                used.add(j)
                break
        out.append(a)
    # THEN two pieces left over, closed by the same ring with NO staff line between them: one hole, pinched (two heads of one column are
    # never in one space or on one line, so one stretch of the staff holds one head's hole) -- no taller together than a hole, close across
    same = []
    for h in out:
        if not h['across_line']:
            for a in same:
                if a['across_line']:
                    continue
                t_, b_ = min(a['top'], h['top']), max(a['bottom'], h['bottom'])
                if (a['mains'] & h['mains'] and not any(t_ < ly < b_ for ly in line_ys) and b_ - t_ + 1 <= HOLE_MAX_TALL * sp
                        and max(a['x0'], h['x0']) - min(a['x1'], h['x1']) <= JOIN_X_SPACES * sp):
                    a.update(top=t_, bottom=b_, x0=min(a['x0'], h['x0']), x1=max(a['x1'], h['x1']), area=a['area'] + h['area'],
                             rings=a['rings'] | h['rings'], mains=a['mains'] | h['mains'])
                    break
            else:
                same.append(dict(h))
        else:
            same.append(dict(h))
    out = sorted(same, key=lambda h: h['top'])
    # where the head's place holds holes of more than one ring, the head's ring is the piece of ink most within its place: only the holes
    # THAT ring closes are its own (each hole belongs to the ring that closes it; a neighbour's hole is never this head's)
    if len(out) > 1:
        core = np.zeros_like(ring_ink)
        core[max(0, int(s0) - r0):max(0, int(np.ceil(s1)) - r0), max(0, int(xa) - c0):max(0, int(np.ceil(xb)) - c0)] = True
        cnt = np.bincount(lab[core & own[lab]], minlength=n + 1); cnt[0] = 0
        if cnt.any():
            mine = int(ring_of[cnt.argmax()])
            # each hole belongs to the ring that closes most of it; only where no hole's main ring is the head's (a head filling its space:
            # its ring is two pieces, left and right of the hole) is it the hole the head's ring helps close
            first = [h for h in out if mine in h['mains']]
            out = first if first else [h for h in out if mine in h['rings']]
    def _touches(h):
        # a hole not joined across a line whose white runs right up to a staff line's own rows (the row next to it is the line): half of
        # an on-line head's hole whose other half was not seen, OR a hole in a space that fills its space -- it cannot tell which
        if h['across_line']:
            return False
        for y in (h['top'] - 1, h['bottom'] + 1):
            if r0 <= y < r1 and isline[y - r0]:
                return True
        return False
    return [{'pos': float(pos_of((h['top'] + h['bottom']) / 2.0)), 'rows': (h['top'], h['bottom']), 'across_line': h['across_line'],
             'touches_line': _touches(h), 'half': (not h['across_line']) and (h['bottom'] - h['top'] + 1) < HALF_HOLE_MAX * sp,
             'area': h['area'], 'halves': h.get('halves')} for h in out]


def _centroid(loc, ya, xa, s0, s1, isline, sp, pos_of, ink=None):
    """Round 5: the step at the centroid of a head's own ink in its rows (`s0`..`s1` +- 0.5 sp, the box only says where to look): the look
    window `loc` (claims already set aside), columns inked over more than 2 sp on the page (a stem, a barline) out, the staff-line rows
    bridged from the rows above and below. None where there is no ink."""
    k0=max(0,int(s0-0.5*sp)-ya); k1=min(loc.shape[0],int(np.ceil(s1+0.5*sp))-ya)
    if k1<=k0: return None
    w=loc[k0:k1].copy()
    if ink is not None:
        Y0=max(0,ya+k0-int(2*sp)); Y1=min(ink.shape[0],ya+k1+int(2*sp))
        for j in range(w.shape[1]):
            col=ink[Y0:Y1,xa+j]; best=run=0
            for v in col:
                run=run+1 if v else 0
                if run>best: best=run
            if best>2*sp: w[:,j]=False
    mass=w.sum(axis=1).astype(float); il=isline[k0:k1]
    for k in np.flatnonzero(il):
        a=k-1
        while a>=0 and il[a]: a-=1
        b=k+1
        while b<len(il) and il[b]: b+=1
        mass[k]=((mass[a] if a>=0 else 0)+(mass[b] if b<len(il) else 0))/2.0
    if mass.sum()<=0: return None
    ys=np.arange(ya+k0,ya+k1)
    return float(pos_of(float((ys*mass).sum()/mass.sum())))
