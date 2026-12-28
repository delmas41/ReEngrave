"""ROADMAP 2.127 -- a dot that was SEEN beside a note must not leave that note
written plain and unmarked (STAGED ADJUDICATE, `OMR_AUG_DOT_JOIN`, default ON).

WHAT THE BRAHMS RECORD SAID, AND WHAT IT WAS. `augmentation_decided_but_
unattached` counted 1,108 dots DECIDED augmentation that reach no duration, and
2.124 guessed "~390 of them beside a decided note: dotted notes written
undotted". `benchmarks/omr-aug-dots-2026-10/FINDINGS.md` takes the 1,108 apart:
555 name a ghost head another staff owns, 377 are the same physical dot a head
already carries from its OWN cell, 149 sit beside a note whose duration is not
decided (so the note is not written), and **16** sit beside a note whose
duration IS decided with no dot -- 8 of those a flag's curl boxed as a dot
(Brahms `1/0/5/1/14`, the neighbouring staff's flag tip in this strip's pad).
The second population is the dot the role decision never placed
(`dot_role_ambiguous`, ~65 beside a decided-plain head): 4 of Sean's 7 such
dots on page 0 of Brahms 317803 are dotted halves and quarters written plain.

THE RULE (CLAUDE.md §4, rule 8). A decided plain duration beside dot ink that
was SEEN and never placed is not "plain", it is "cannot tell". This module
does NOT lengthen the note: a flag's curl, a staccato of the next staff and a
real dot are one box to the geometry (the box sits level with the head in all
three), so lengthening would let a guess in. It NARROWS the note to
{as read, dotted} -- the reader's own two candidates, equal support, the order
claims nothing -- and INFER's existing bar collapse may then choose and label
it blue. A dot whose centre lies inside a DETECTED flag box is the flag's own
tip and narrows nothing.

CONNECT, NEVER GUESS: it reads the dot's DECIDED role (`Q.DOT_ROLE`) and the
head's live `Q.DURATION` and supersedes the latter with a narrowed verdict.
"""
from __future__ import annotations

import os
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .. import record as R
from ..record import Kind, Outcome, Q, Scope

AUG_DOT_JOIN_ENV = "OMR_AUG_DOT_JOIN"


def aug_dot_join_enabled() -> bool:
    """DEFAULT ON (Sean, 2026-10-14: "Yes"): an explicit `0`/`false`/`no`/`off`
    turns it off."""
    return os.environ.get(AUG_DOT_JOIN_ENV, "").strip().lower() not in (
        "0", "false", "no", "off")


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.128 -- a dot carries its staff position, and the join may use it
# ─────────────────────────────────────────────────────────────────────────────

DOT_POSITION_JOIN_ENV = "OMR_DOT_POSITION_JOIN"
_OFF_WORDS = ("0", "false", "no", "off")


def dot_position_join_enabled() -> bool:
    """`OMR_DOT_POSITION_JOIN`, DEFAULT ON (Sean, 2026-10-14: "Yes"; only an
    explicit off word turns it off, back to the box-geometry window alone)."""
    return os.environ.get(DOT_POSITION_JOIN_ENV, "").strip().lower() \
        not in _OFF_WORDS


#: A dot is read as ON A LINE only within `DOT_LINE_BAND` half-steps of a line
#: centre, and as IN A SPACE only beyond `DOT_SPACE_BAND`; between, it has not
#: told us (rule 8). CONVENTION CONFIRMED by Sean, 2026-10-14: *"Always in a
#: space"* -- an augmentation dot never stands on a line. So a reading near a
#: line is a measurement near the boundary or not a dot at all, and only a
#: reading CLEARLY on the line may refuse one. Measured on Brahms 317803 p.0
#: against Sean's labels: every one of 120 truth dots lies >= 0.31 steps from
#: a line centre (the nearest, `0/0/3/1/6`, is a dotted quarter's dot Sean
#: confirmed, standing 0.31 from the ledger line above its head); detected
#: dot-class boxes lie as close as 0.004. A cut-off is a measurement: one score.
DOT_LINE_BAND = 0.2
DOT_SPACE_BAND = 0.3
HEAD_MAX_RESIDUAL = 0.25
#: A head standing further than this many half-steps off the five lines has a
#: geometry position that is a long extrapolation (`Q.NOTEHEAD_POSITION`'s
#: ledger-counted verdict owns it), so its step is not read here. Measured on
#: Brahms 317803 p.0 against Sean's OnLine/InSpace labels: parity of the
#: geometry position agrees 205/206 inside the staff, 137/138 up to 4 steps
#: outside, 34/36 beyond 6.
HEAD_MAX_OUTSIDE_STEPS = 4.0


def expected_dot_steps(head_step: int) -> Tuple[int, ...]:
    """The steps an augmentation dot may stand at after a head at `head_step`
    (an even step is a LINE, an odd one a SPACE; 0 is the top line).

    THE CONVENTION (`docs/page-facts.md`: *a dot sits a space higher on a line
    note*; registered nowhere else): a dot stands in a SPACE, never on a line --
    after a note in a space, in that SAME space; after a note on a line, in the
    space ABOVE (`step - 1`, the usual) or, less often, BELOW (`step + 1`).
    Measured against Sean's labels on Brahms 317803 p.0: line heads 41 above /
    19 below / 1 two-above (of 61), space heads 54 of 56 in the same space.
    """
    return (head_step,) if head_step % 2 else (head_step - 1, head_step + 1)


def _clean_step(pos: float, margin_floor: float) -> Optional[int]:
    """A HEAD's step: the nearest integer, or None within `margin_floor` of the
    line/space boundary."""
    step = int(round(pos))
    return step if 0.5 - abs(pos - step) >= margin_floor else None


def _dot_cell(pos: float) -> Tuple[str, Optional[int]]:
    """`("line", even step)`, `("space", odd step)` or `("unclear", None)`.

    A space is the interval between two line centres, so a dot 0.31 steps off
    the line above its head is IN the space above it (step -1), not "on" the
    line: the nearest-integer step of 2.128's first cut read it as the line
    (-2) and vetoed a real dotted quarter.
    """
    line = 2 * int(round(pos / 2.0))
    off = abs(pos - line)
    if off <= DOT_LINE_BAND:
        return "line", line
    if off >= DOT_SPACE_BAND:
        return "space", line + (1 if pos > line else -1)
    return "unclear", None


#: ROADMAP 2.374 r2 (b), `OMR_DOT_HEAD_STEP_BY_CLASS` LANDED ON 2026-12-01 (default ON). "A head the detector names as standing ON A LINE (or IN A SPACE), whose measured place rounds to a line
#: (or a space) of the same kind, stands there even where the measure sits a hair from the cut" -- two witnesses of different sources (the
#: detector's class, the geometry), so the geometry's own residual cut (`HEAD_MAX_RESIDUAL`, one score) need not hold alone. Brahms p10 s1 staff 3
#: `glyph/10/1/3/7/9` (Sean: a dotted half): `noteheadHalfOnLine`, position 5.74 (residual 0.26, the cut is 0.25), its dot at the space below.
HEAD_STEP_BY_CLASS_ENV = "OMR_DOT_HEAD_STEP_BY_CLASS"
#: the largest residual the class may vouch for: never past the quarter-step the nearer line is nearer than the next space by a clear margin
HEAD_CLASS_MAX_RESIDUAL = 0.35


def head_step_by_class_enabled() -> bool:
    """`OMR_DOT_HEAD_STEP_BY_CLASS`, default ON since 2026-12-01 (an explicit 0/false/no/off/empty disables)."""
    return os.environ.get(HEAD_STEP_BY_CLASS_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


def _step_by_class(pos: float, head_class: Optional[str]) -> Optional[int]:
    """The nearest step of a head whose detector class names its kind (`...OnLine` an even step, `...InSpace` an odd one) when that step has
    that kind and the measure is within `HEAD_CLASS_MAX_RESIDUAL` of it; else None (cannot tell)."""
    if not head_class or not head_step_by_class_enabled():
        return None
    step = int(round(pos))
    if abs(pos - step) > HEAD_CLASS_MAX_RESIDUAL:
        return None
    if head_class.endswith("OnLine") and step % 2 == 0:
        return step
    if head_class.endswith("InSpace") and step % 2 == 1:
        return step
    return None


def dot_head_compatible(dot_row: Optional[R.Observation],
                        head_row: Optional[R.Observation],
                        head_staff_key: Optional[str],
                        head_class: Optional[str] = None) -> Optional[bool]:
    """Is this dot where an augmentation dot of this head stands?

    `True` / `False`, or `None` -- CANNOT TELL (rule 8: unknown is never
    "compatible" and never "incompatible"). `None` when either position is
    missing, the dot was measured against a staff other than the head's, the
    head stands far off the five lines (its step there is a ledger reading
    this fact does not own), or either reading sits on the line/space boundary.
    """
    if dot_row is None or head_row is None or not head_staff_key:
        return None
    dd = dot_row.detail or {}
    if dd.get("staff") != head_staff_key:
        return None
    hp = head_row.value
    if not isinstance(hp, (int, float)) or not \
            -HEAD_MAX_OUTSIDE_STEPS <= float(hp) <= 8.0 + HEAD_MAX_OUTSIDE_STEPS:
        return None
    h = _clean_step(float(hp), 0.5 - HEAD_MAX_RESIDUAL)
    if h is None:
        h = _step_by_class(float(hp), head_class)          # ROADMAP 2.374 r2 (b)
    kind, d = _dot_cell(float(dot_row.value))
    if h is None or kind == "unclear":
        return None
    # on a line: never an augmentation dot (Sean: always in a space);
    # in a space: only the head's own, or the one above/below its line
    return kind == "space" and d in expected_dot_steps(h)


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.151 -- a dot is a dot whatever class the detector gave it
# ─────────────────────────────────────────────────────────────────────────────
#
# THE RULE (engraving convention, docs/page-facts.md: a dot stands to the RIGHT
# of its head, in a SPACE -- the head's own, or the one above/below its line).
# The detector boxes some printed dots as NOTEHEADS (Brahms: 39 held cells of
# the 20261014-night record, 15 of 16 crops a real augmentation dot; Sean's
# 2.146 tiles 23 and 34). The notehead gate already says so -- it refuses the
# box `too_narrow` / `is_a_dot` -- and NOTHING READ IT AS A DOT ("the value
# existed and nothing read it"). With the flag on:
#   * `rhythm._attached_dots` counts such a box as THIS head's dot where it
#     stands right of the head, in its augmentation window, the head is the
#     box's best kept head, and its staff position is the head's dot step
#     (`mark_head_compatible` True) -- the same position evidence 2.128 admits
#     a dot-class box on;
#   * a box the gate refused never OWNS a dot (`_attached_dots`): a refused
#     duplicate of a head (`head_cut_piece`) took Brahms p0 `0/0/4/3/0`'s dot
#     from the real head, which was then written plain;
#   * `reconcile_unjoined_dots` narrows a decided-plain head {as read, dotted}
#     beside such a box whose position cannot tell (rule 8) -- never where the
#     position says it is NOT this head's dot step.
# CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: a dot-sized
# (<= `notehead_precision.DOT_SIZED_MAX_SPACES` both sides) notehead-class box
# the gate refused, at a head's dot step, is that head's augmentation dot;
# falsified by Sean's tiles showing such a box is ink of something else (a
# tie end, a letter tip, a staccato of the next staff). Default ON (Sean 2026-10-16).
DOT_BOXED_AS_A_HEAD_ENV = "OMR_DOT_BOXED_AS_A_HEAD"

#: The notehead gate's refusals that say "this box is dot-shaped ink".
DOT_SHAPED_REFUSALS = ("too_narrow", "is_a_dot", "claimed_by:barline",     # 2.277: claim_final.SHAPE_EQUIVALENT_REASONS
                       # ROADMAP 2.371 part 1 (`OMR_HEAD_ON_ANOTHER_MARKS_INK`): a box refused by a later mark's settled ink was `too_narrow` before
                       "claimed_by:dot", "claimed_by:dynamic", "claimed_by:rest", "claimed_by:accidental", "claimed_by:articulation",
                       "claimed_by:text", "claimed_by:beam")
#: A refused box no larger than this on BOTH sides, in staff spaces, is
#: dot-sized (`notehead_precision.DOT_SIZED_MAX_SPACES`; restated as a literal
#: so this light module does not import the notehead adjudicator, and pinned
#: equal to it by a test, `test_staged_dot_boxed_as_head_2_151`).
DOT_SHAPED_MAX_SPACES = 0.75
#: A dot-shaped refused box whose centre lies within this of a dot-class box's
#: is the same ink boxed twice (`rhythm.DOT_TWIN_MAX_SPACES`, 2.127).
TWIN_DOT_MAX_SPACES = 0.3


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.180 -- a "wedge" with no head it points to, standing beside a head
# in that head's dot space, is the head's augmentation dot (POSITION BEFORE SHAPE)
# ─────────────────────────────────────────────────────────────────────────────
# Measured on the 20261018-night Brahms record
# (`benchmarks/omr-augmentation-dots-2026-10/FINDINGS.md`): notes written PLAIN
# (read, not flagged) with a dot box beside them that the 2.131 wedge test called
# a wedge and then refused (`wedge_without_a_head`: no head above or below for it
# to point at); in the crops nearly all are a round augmentation dot whose box the
# staff line it touches has stretched (h/w >= 1.3 is the line's ink, the 2.133
# finding). The engraving rule decides it, the shape cut only narrows: a dot
# stands in a SPACE right of its head (Sean 2026-10-14, "Always in a space").
# Only the case the 2.131 ruling left open is touched: a wedge that POINTS at a
# head is still that head's staccatissimo and never a dot.
# CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: a dot-family mark
# right of a head, in the augmentation window AND at that head's own dot step
# (2.128 staff position, both positions known), with no head above or below it,
# is that head's augmentation dot; falsified by Sean's blind tiles
# (`out/print/2.180-review/`) showing such a mark is a staccatissimo or other ink.
DOT_POSITION_OVER_WEDGE_ENV = "OMR_DOT_POSITION_OVER_WEDGE"


def dot_position_over_wedge_enabled() -> bool:
    """`OMR_DOT_POSITION_OVER_WEDGE`, default ON since 2026-10-20 (ROADMAP 2.180;
    Sean: "Let's land these."); only an explicit off-word disables."""
    return os.environ.get(DOT_POSITION_OVER_WEDGE_ENV, "").strip().lower() not in (
        "0", "false", "no", "off")


# ─────────────────────────────────────────────────────────────────────────────
# lane-dot-by-ink -- a dot stands beside its head's OWN oval, not the box
# ─────────────────────────────────────────────────────────────────────────────
# THE RULE (as a musician says it): a dot of length stands just right of its
# notehead, in the head's space or -- for a head on a line -- the space just
# above (sometimes below); where it stands is judged from the head's own oval of
# ink. The detector box is where to look (CLAUDE.md §4, Sean 2026-11-18).
# NEVER: a dot judged against a box that holds only part of its head (Brahms p0
# `glyph/0/0/4/2/5`, a hollow half on the second ledger line boxed over its
# lower two-thirds: the dot read 0.80 sp above the box centre, outside the
# window, the bar went red); and NEVER the filed ink trim where it is not one
# head's oval -- on Brahms that trim runs on into ledger lines and tails
# (2.327's open fault) and, used for every head, it moved 95 real decided dots
# out of their window on the frozen sample.
# The two numbers stand beside the rule, each measured both sides on Sean's
# labelled Brahms p0 heads (409 matched; he confirmed the detector box on all but
# the few he re-drew, so his box is the oval): the head's own ink reaches at
# least `HEAD_INK_PAST_BOX_MIN_SPACES` past the box on one side (his re-drawn
# part-boxed halves: 0.41-0.46; a confirmed box whose trim stays under the
# height cap reaches under 0.40), and that ink is one head no taller than
# `HEAD_INK_MAX_HEIGHT_SPACES` (re-drawn halves 1.11-1.20; confirmed boxes whose
# trim reached as far ran on to 1.27-1.6). 5 heads move, all to within 0.10 sp
# of his centre; none moves away.
# CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: one plate's
# labels; falsified by a dot this rule joins that Sean reads as not that head's.
DOT_BY_HEAD_INK_ENV = "OMR_DOT_BY_HEAD_INK"
HEAD_INK_PAST_BOX_MIN_SPACES = 0.4
HEAD_INK_MAX_HEIGHT_SPACES = 1.25


def dot_by_head_ink_enabled() -> bool:
    """`OMR_DOT_BY_HEAD_INK`, default ON (Sean 2026-11-23); `0`/false/no/off switches it off."""
    return os.environ.get(DOT_BY_HEAD_INK_ENV, "").strip().lower() not in (
        "0", "false", "no", "off")


def head_oval_from_ink(box: Tuple[float, float, float, float],
                       page_box: Optional[List[float]],
                       head_ink_row: Optional[R.Observation],
                       space: float,
                       other_heads: Sequence[Tuple[float, float, float, float]] = ()
                       ) -> Optional[Tuple[float, float, float, float]]:
    """The head's own oval (cell frame x, y, w, h) where its detector `box`
    holds only part of it, else None (the box stands for the oval).

    `head_ink_row` is the head's `Q.HEAD_INK` OBSERVATION (filed at GATHER,
    2.220: the head trimmed to its own ink on the page raster; an observation
    means the ink read as ONE head), `page_box` the box's own page pixels,
    `space` the cell's staff space in the cell frame.

    NEVER the head next door: where the ink reaching past the box lies in
    ANOTHER notehead box of the cell (`other_heads`, refused ones included) by
    more than `head_extent.MATE_OVERLAP_SPACES`, that ink is the chord-mate's
    (Brahms p25 `glyph/25/1/0/8`, two heads a third apart, each with its own
    dot) or the same head boxed twice (Brahms p8 `glyph/8/0/2/0`, a dotted
    half on a line with a whole box and a part box) -- the other box stands
    for it, and the box is kept.
    """
    if head_ink_row is None or not page_box or len(page_box) != 4 or not space:
        return None
    t = (head_ink_row.detail or {}).get("trimmed")
    if not t or len(t) != 4:
        return None
    pw, ph = float(page_box[2]) - float(page_box[0]), float(page_box[3]) - float(page_box[1])
    if pw <= 0 or ph <= 0 or not box[2] or not box[3]:
        return None
    kx, ky = box[2] / pw, box[3] / ph                 # cell px per page px
    up = (float(page_box[1]) - float(t[1])) * ky / space
    down = (float(t[3]) - float(page_box[3])) * ky / space
    tall = (float(t[3]) - float(t[1])) * ky / space
    if tall > HEAD_INK_MAX_HEIGHT_SPACES or max(up, down) < HEAD_INK_PAST_BOX_MIN_SPACES:
        return None
    oval = (box[0] + (float(t[0]) - float(page_box[0])) * kx,
            box[1] + (float(t[1]) - float(page_box[1])) * ky,
            (float(t[2]) - float(t[0])) * kx, (float(t[3]) - float(t[1])) * ky)
    from ..head_extent import MATE_OVERLAP_SPACES
    grown = []                                  # (y0, y1) of the ink outside the box
    if oval[1] < box[1]:
        grown.append((oval[1], box[1]))
    if oval[1] + oval[3] > box[1] + box[3]:
        grown.append((box[1] + box[3], oval[1] + oval[3]))
    for ob in other_heads:
        if ob is None or ob[0] >= oval[0] + oval[2] or ob[0] + ob[2] <= oval[0]:
            continue
        for y0, y1 in grown:
            if min(y1, ob[1] + ob[3]) - max(y0, ob[1]) > MATE_OVERLAP_SPACES * space:
                return None
    return oval


def dot_boxed_as_a_head_enabled() -> bool:
    """`OMR_DOT_BOXED_AS_A_HEAD`, default ON since 2026-10-16 (ROADMAP 2.151;
    Sean: "Land 2.151 ON."); only an explicit off-word disables."""
    return os.environ.get(DOT_BOXED_AS_A_HEAD_ENV, "1").strip().lower() not in (
        "0", "", "false", "no", "off")


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.437 (flag `OMR_DOT_JOINS_BY_INK`, default ON). STAGED ADJUDICATE.
# ─────────────────────────────────────────────────────────────────────────────
#: THE RULE, as a musician says it (ours, from Sean 2026-11-18 *"We use the boxes to identify something, but then claim only the ink.
#: And when joining things or separating things, we use the ink to distinguish or connect, not the boxes."*): a dot belongs to the
#: printed head it stands beside, whatever boxes the detector drew on that head. Two boxes standing on one head's ink -- a black and a
#: half box, a whole rest boxed over a filled head -- are one note to a dot: the box that won the dot's contest and the box the file
#: writes are the same printed head, so the written one is dotted too. And a dot nobody boxed is not "read" by a slur, tie, beam or
#: hairpin only because their outline rectangle covers it: those marks read their own line of ink (the page claim says which), never the
#: paper their box spans.
#: NEVER: a dot joined to a head whose ink it does not stand beside (a chord's second, a third, a neighbour: their centres stand off this
#: head's middle); a dot added to a note whose head is refused or another staff's; a dot under a spanning mark's CLAIMED ink taken.
#: CAUSE (lane 2.437, 20261210-night, both whole movements): the dot is read and its role decided, but `_attached_dots` gives each dot
#: to ONE box by a nearest-box contest; where the detector drew a second box on the same head, the box that wins may be the one the
#: file does not write (Brahms 16/1/12/1: a whole-rest box on the C# dotted quarter took its dot; 2/0/13/3: a black twin of the
#: dotted half). `missed_dot_mark` refuses an unboxed dot whenever ANY box's rectangle holds its centre (Brahms 11/1/12/9: a beam's
#: outline). Where to look (the middle of the written head's own box): a twin box's centre within `TWIN_CENTRE_SHARE` of its width and
#: height from the head's centre (a second stands half a space off -- about 0.45 of the height -- and a head width aside; a third a
#: full space). OURS, measured on the Brahms twins named above (dx <= 0.04, dy <= 0.10 of the head box).
DOT_JOINS_BY_INK_ENV = "OMR_DOT_JOINS_BY_INK"
TWIN_CENTRE_SHARE = 0.25
#: Marks whose box is the outline of a line or curve, not the mark's ink: a dot under their rectangle is not read by them.
#: (A ledger line is not here: its box is its own thin ink, and a dot touching it is refused by the ink test, `dot_touches_its_note`.)
SPANNING_CLASSES = ("slur", "tie", "beam", "dynamicCrescendo", "dynamicDiminuendo", "hairpin", "wedge", "tupletBracket", "bracket",
                    "brace")


def dot_joins_by_ink_enabled() -> bool:
    """ROADMAP 2.437, `OMR_DOT_JOINS_BY_INK`, default ON (landed 2026-12-12; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(DOT_JOINS_BY_INK_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def stands_on_the_head(head_box, other_box, share: float = TWIN_CENTRE_SHARE) -> bool:
    """Pure rule (boxes x, y, w, h in one frame). Does `other_box` stand on the head `head_box` -- its centre in the middle of the head
    (within `share` of the head's width and height from the head's centre)? A twin box of the same printed head does; a chord's second,
    third or a neighbouring note does not."""
    if head_box is None or other_box is None or head_box[2] <= 0 or head_box[3] <= 0:
        return False
    hx, hy = head_box[0] + head_box[2] / 2.0, head_box[1] + head_box[3] / 2.0
    ox, oy = other_box[0] + other_box[2] / 2.0, other_box[1] + other_box[3] / 2.0
    return abs(ox - hx) <= share * head_box[2] and abs(oy - hy) <= share * head_box[3]


def is_spanning_class(cls: Any) -> bool:
    """A box that outlines a line or curve (slur, tie, beam, hairpin, ...): its rectangle is where to look, never ink it reads."""
    c = str(cls or "")
    return any(c == s or c.startswith(s) for s in SPANNING_CLASSES)


def head_box_is_dot_shaped(refusal: Optional[R.Verdict], w: float, h: float,
                           space: Optional[float]) -> bool:
    """A notehead-class box the gate REFUSED as dot-shaped ink, dot-sized on
    both sides (w, h and space in one unit)."""
    if refusal is None or refusal.outcome is not Outcome.DECIDED \
            or refusal.value is not True \
            or refusal.reason not in DOT_SHAPED_REFUSALS or not space:
        return False
    return w / space <= DOT_SHAPED_MAX_SPACES and h / space <= DOT_SHAPED_MAX_SPACES


def mark_head_compatible(mark_pos: Any, head_pos: Any) -> Optional[bool]:
    """`dot_head_compatible` for a mark measured as a NOTEHEAD (its
    `Q.NOTEHEAD_STAFF_POSITION`, the head's unit, against the same staff):
    True / False, or None where either reading cannot tell."""
    if not isinstance(mark_pos, (int, float)) \
            or not isinstance(head_pos, (int, float)):
        return None
    for p in (mark_pos, head_pos):
        if not -HEAD_MAX_OUTSIDE_STEPS <= float(p) <= 8.0 + HEAD_MAX_OUTSIDE_STEPS:
            return None
    h = _clean_step(float(head_pos), 0.5 - HEAD_MAX_RESIDUAL)
    kind, d = _dot_cell(float(mark_pos))
    if h is None or kind == "unclear":
        return None
    return kind == "space" and d in expected_dot_steps(h)


#: A dot with no decided role counts as "beside" a head when its left edge is
#: no more than this far right of the head's right edge, and no more than
#: `UNRESOLVED_MAX_DY_SPACES` above or below its centre. CONVENTION ASSUMED /
#: WHAT WOULD FALSIFY IT / NOT CONFIRMED: measured over Brahms
#: `overnight-20261013-night` (the role window itself is gap <= ~0.7 sp,
#: 0.75 above / 0.25 below; the 596 refused dots lie mostly in -0.75..-0.25
#: and 0.75..1.0, the two near-misses on Sean's page 0), so the window here
#: only has to include them. A cut-off is a measurement: Sean's tiles decide.
UNRESOLVED_MAX_GAP_SPACES = 1.2
UNRESOLVED_MIN_GAP_SPACES = -0.1
UNRESOLVED_MAX_DY_SPACES = 1.3

#: The role decision's own staccato window (`rhythm.STACCATO_*`), in spaces.
STACCATO_CENTRED_MAX_SPACES = 0.5
STACCATO_OFFSET_MIN_SPACES = 0.75
STACCATO_MAX_GAP_SPACES = 2.0

#: A dot's page box centre inside a flag glyph's page box is the flag's tip.
FLAG_CLASS_PREFIX = "flag"

NARROWED_REASON = "dot_seen_beside_a_plain_note"


def _box(log: R.Log, sub: R.Subject):
    """`(class, value, page bbox)` of a glyph's last `Q.GLYPH_BOX` row."""
    rows = log.rows(Q.GLYPH_BOX, sub)
    if not rows:
        return None
    r = rows[-1]
    v = r.value
    bb = (r.detail or {}).get("bbox_page_px")
    if not isinstance(v, (list, tuple)) or len(v) < 5 or not bb or len(bb) != 4:
        return None
    return str(v[0]), v, tuple(float(x) for x in bb), r


def _undotted_narrowing(v: Optional[R.Verdict]) -> bool:
    """A NARROWED note none of whose candidates carries a dot (Brahms
    `0/0/11/0/4`, `0/0/11/0/9`: candidates {eighth, quarter}, and INFER chose
    the plain quarter where Sean reads a DOTTED quarter)."""
    return (v is not None and v.outcome is Outcome.NARROWED
            and bool(v.candidates)
            and all(isinstance(c.value, dict) and not c.value.get("is_rest")
                    and c.value.get("dots") == 0 for c in v.candidates))


def _plain_note(v: Optional[R.Verdict]) -> bool:
    return (v is not None and v.outcome is Outcome.DECIDED
            and isinstance(v.value, dict) and not v.value.get("is_rest")
            and v.value.get("dots") == 0)


def _dotted_candidate(value: Dict[str, Any]) -> Dict[str, Any]:
    """The same note with one dot: every length scaled by 1.5."""
    out = dict(value)
    out["dots"] = 1
    for k in ("beats", "written"):
        if isinstance(value.get(k), (int, float)):
            out[k] = value[k] * 1.5
    return out


def reconcile_unjoined_dots(log: R.Log) -> Dict[str, int]:
    """Narrow every decided-plain note that has a dot seen beside it.

    Run after `Q.DURATION`. `{}` when `OMR_AUG_DOT_JOIN` is switched off. Returns the
    census (also what the tests read): `narrowed_decided_dot_named_this_head`,
    `narrowed_unplaced_dot_beside_this_head`, `dot_is_a_flag_tip`,
    `head_already_dotted_or_not_a_decided_note`, `no_head_beside_the_dot`.
    """
    if not aug_dot_join_enabled():
        return {}
    census: Counter = Counter()

    # --- page index: flag boxes, and every live non-refused notehead --------
    flags: Dict[Tuple[int, int], List[Tuple[float, float, float, float]]] = \
        defaultdict(list)
    heads: Dict[Tuple[int, int], List[Tuple[str, Tuple[float, ...]]]] = \
        defaultdict(list)
    dots: List[Tuple[R.Subject, R.Verdict]] = []
    # ROADMAP 2.151 (`OMR_DOT_BOXED_AS_A_HEAD`): notehead boxes the gate refused
    # as dot-shaped ink -- (subject, refusal verdict, `_box` tuple)
    as_head = dot_boxed_as_a_head_enabled()
    marks: List[Tuple[R.Subject, R.Verdict, Any]] = []
    dot_centres: Dict[Tuple[int, int], List[Tuple[float, float]]] = \
        defaultdict(list)
    for sub in log.subjects(Kind.GLYPH):
        role = log.verdict(Q.DOT_ROLE, sub)
        if role is not None:
            dots.append((sub, role))
        b = _box(log, sub)
        if b is None:
            continue
        cls, _v, bb, _r = b
        if role is not None:
            dot_centres[(sub.page, sub.system)].append(
                ((bb[0] + bb[2]) / 2.0, (bb[1] + bb[3]) / 2.0))
        if cls.startswith(FLAG_CLASS_PREFIX):
            flags[(sub.page, sub.system)].append(bb)
        elif cls.startswith("notehead"):
            refused = log.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub)
            if refused is not None and refused.outcome is Outcome.DECIDED \
                    and refused.value is True:
                if as_head and refused.reason in DOT_SHAPED_REFUSALS:
                    marks.append((sub, refused, b))
                continue
            heads[(sub.page, sub.system)].append((sub.to_key(), bb))

    # head key -> (dot subject, kind) first claim wins, one narrowing per head
    claims: Dict[str, Tuple[R.Subject, R.Verdict, str]] = {}
    for dsub, role in dots:
        named = (role.detail or {}).get("head")
        if role.outcome is Outcome.DECIDED and role.value == "augmentation":
            if not named:
                continue
            kind = "narrowed_decided_dot_named_this_head"
            target = named
        elif role.outcome is Outcome.ABSTAINED \
                and role.reason == "dot_role_ambiguous":
            target = None
            kind = "narrowed_unplaced_dot_beside_this_head"
        else:
            continue
        db = _box(log, dsub)
        if db is None:
            continue
        _c, dval, dpb, _drow = db
        # ROADMAP 2.598 r2 (`OMR_DOT_NEVER_ANOTHER_MARKS_INK`, ON since 2026-12-18): ink already read as another mark -- a rest, a tie or slur, a word or
        # letter, a notehead -- is never also a note's dot, so it is no dot SEEN beside a plain note either (rule 8 cuts the other way only for ink
        # nobody else holds). Never refuse a dot because a box lies over it: the ink itself must be the other mark's.
        if dot_never_another_marks_ink_enabled() and _drow is not None and not (named and log.rows(Q.REST, R.Subject.from_key(named))) \
                and dot_is_another_marks_ink(_LogAsEvidence(log), _drow, R.Subject.from_key(named) if named else None) is not None:
            census[DOT_OTHER_MARKS_INK_REASON] += 1
            continue
        # ROADMAP 2.663 rule C (`OMR_SPECK_IS_NOT_A_DOT`): a speck is no dot SEEN beside a plain note either
        if _drow is not None and dot_is_a_speck(_LogAsEvidence(log), _drow, R.Subject.from_key(named) if named else None) is not None:
            census[SPECK_REASON] += 1
            continue
        # a flag's own curl is not a dot
        cx, cy = (dpb[0] + dpb[2]) / 2.0, (dpb[1] + dpb[3]) / 2.0
        if any(f[0] <= cx <= f[2] and f[1] <= cy <= f[3]
               for f in flags[(dsub.page, dsub.system)]):
            census["dot_is_a_flag_tip"] += 1
            continue
        if target is None:
            cell = dsub.at(Kind.CELL)
            sp = log.rows(Q.CELL_STAFF_SPACE, cell,
                          scope=Scope.SELF_AND_ANCESTORS)
            if not sp or not dval[3]:
                continue
            k = (dpb[2] - dpb[0]) / float(dval[3])   # page px per cell px
            space = float(sp[-1].value) * k
            if space <= 0:
                continue
            # a mark centred over some OTHER head, above or below it, is that
            # head's staccato (the role decision's own staccato window)
            if any(abs(cx - (hb[0] + hb[2]) / 2.0) <= STACCATO_CENTRED_MAX_SPACES
                   * space and STACCATO_OFFSET_MIN_SPACES * space
                   <= abs((hb[1] + hb[3]) / 2.0 - cy) <= STACCATO_MAX_GAP_SPACES
                   * space for _k, hb in heads[(dsub.page, dsub.system)]):
                census["staccato_like_over_another_head"] += 1
                continue
            best, best_score = None, float("inf")
            for key, hb in heads[(dsub.page, dsub.system)]:
                gap = (dpb[0] - hb[2]) / space
                dy = ((hb[1] + hb[3]) / 2.0 - cy) / space
                if gap < UNRESOLVED_MIN_GAP_SPACES \
                        or gap > UNRESOLVED_MAX_GAP_SPACES \
                        or abs(dy) > UNRESOLVED_MAX_DY_SPACES:
                    continue
                score = gap + 2.0 * abs(dy)
                if score < best_score:
                    best, best_score = key, score
            if best is None:
                census["no_head_beside_the_dot"] += 1
                continue
            target = best
        claims.setdefault(target, (dsub, role, kind))

    for msub, refusal, mb in marks:
        _c, mval, mpb, _mrow = mb
        if not mval[3]:
            continue
        sp = log.rows(Q.CELL_STAFF_SPACE, msub.at(Kind.CELL),
                      scope=Scope.SELF_AND_ANCESTORS)
        if not sp:
            continue
        space = float(sp[-1].value) * (mpb[2] - mpb[0]) / float(mval[3])
        if not head_box_is_dot_shaped(refusal, mpb[2] - mpb[0],
                                      mpb[3] - mpb[1], space):
            continue
        cx, cy = (mpb[0] + mpb[2]) / 2.0, (mpb[1] + mpb[3]) / 2.0
        if dot_never_another_marks_ink_enabled() and _mrow is not None \
                and dot_is_another_marks_ink(_LogAsEvidence(log), _mrow, None) is not None:       # ROADMAP 2.598 r2, as above
            census[DOT_OTHER_MARKS_INK_REASON] += 1
            continue
        if any(f[0] <= cx <= f[2] and f[1] <= cy <= f[3]
               for f in flags[(msub.page, msub.system)]):
            census["dot_boxed_as_a_head_is_a_flag_tip"] += 1
            continue
        # the same ink as a dot-class box: that box's role speaks for it
        if any(abs(cx - x) <= TWIN_DOT_MAX_SPACES * space
               and abs(cy - y) <= TWIN_DOT_MAX_SPACES * space
               for x, y in dot_centres[(msub.page, msub.system)]):
            census["dot_boxed_as_a_head_twin_of_a_dot_box"] += 1
            continue
        if any(abs(cx - (hb[0] + hb[2]) / 2.0) <= STACCATO_CENTRED_MAX_SPACES
               * space and STACCATO_OFFSET_MIN_SPACES * space
               <= abs((hb[1] + hb[3]) / 2.0 - cy) <= STACCATO_MAX_GAP_SPACES
               * space for _k, hb in heads[(msub.page, msub.system)]):
            census["dot_boxed_as_a_head_staccato_like"] += 1
            continue
        mpos = log.rows(Q.NOTEHEAD_STAFF_POSITION, msub)
        best, best_score = None, float("inf")
        for key, hb in heads[(msub.page, msub.system)]:
            gap = (mpb[0] - hb[2]) / space
            dy = ((hb[1] + hb[3]) / 2.0 - cy) / space
            if gap < UNRESOLVED_MIN_GAP_SPACES \
                    or gap > UNRESOLVED_MAX_GAP_SPACES \
                    or abs(dy) > UNRESOLVED_MAX_DY_SPACES:
                continue
            hsub = R.Subject.from_key(key)
            if hsub.staff == msub.staff and hsub.cell == msub.cell:
                hpos = log.rows(Q.NOTEHEAD_STAFF_POSITION, hsub)
                if mpos and hpos and mark_head_compatible(
                        mpos[-1].value, hpos[-1].value) is False:
                    continue        # the position says: not this head's dot
            score = gap + 2.0 * abs(dy)
            if score < best_score:
                best, best_score = key, score
        if best is None:
            census["dot_boxed_as_a_head_beside_no_head"] += 1
            continue
        claims.setdefault(best, (msub, refusal, "narrowed_dot_boxed_as_a_head"))

    for head_key, (dsub, role, kind) in claims.items():
        hsub = R.Subject.from_key(head_key)
        hv = log.verdict(Q.DURATION, hsub)
        if _undotted_narrowing(hv):
            # the reader's own candidates plus each one with a dot, in the
            # reader's order and support; nothing is chosen here
            cands = list(hv.candidates) + [
                R.Candidate(value=_dotted_candidate(dict(c.value)),
                            support=c.support) for c in hv.candidates]
            basis = tuple(x for x in (hv.id, role.id) if x)
            log.record(R.Verdict(
                id=log._next_id("vrd"), subject=hsub, quantity=Q.DURATION,
                outcome=Outcome.NARROWED, value=None,
                decider="reconcile_unjoined_dots",
                reason=NARROWED_REASON, considered=basis, basis=basis,
                used=tuple(hv.used or ()), candidates=tuple(cands),
                supersedes=hv.id,
                detail={"dot": dsub.to_key(), "dot_role": role.reason,
                        "dot_role_outcome": role.outcome.value,
                        "kind": kind, "was_reason": hv.reason,
                        "extended_narrowing": True}))
            census["extended_a_narrowing_with_dotted_candidates"] += 1
            continue
        if not _plain_note(hv):
            census["head_already_dotted_or_not_a_decided_note"] += 1
            continue
        arow = log.rows(Q.AUG_DOT, dsub)
        if arow and arow[-1].id in (hv.used or ()):
            census["already_joined"] += 1
            continue
        plain = dict(hv.value)
        basis = tuple(x for x in (hv.id, role.id) if x)
        out = R.Verdict(
            id=log._next_id("vrd"), subject=hsub, quantity=Q.DURATION,
            outcome=Outcome.NARROWED, value=None,
            decider="reconcile_unjoined_dots", reason=NARROWED_REASON,
            considered=basis, basis=basis, used=tuple(hv.used or ()),
            candidates=(R.Candidate(value=plain, support=1.0),
                        R.Candidate(value=_dotted_candidate(plain),
                                    support=1.0)),
            supersedes=hv.id,
            detail={"dot": dsub.to_key(), "dot_role": role.reason,
                    "dot_role_outcome": role.outcome.value,
                    "kind": kind, "was": plain})
        log.record(out)
        census[kind] += 1
    return dict(census)


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.598 round 2 (flag `OMR_DOT_NEVER_ANOTHER_MARKS_INK`, ON since 2026-12-18). STAGED ADJUDICATE.
# ─────────────────────────────────────────────────────────────────────────────
#: THE RULE, as a musician says it (one sentence, used unchanged in the docstrings, the reason word's comment, the flags row and the controls):
#:
#:   Ink already read as another mark -- a rest, a tie or slur, a word or letter, a notehead -- is never also a note's dot. Never refuse a dot
#:   because a box lies over it: the ink itself must be the other mark's.
#:
#: CAUSE (lane 2.598 round 1, Brahms p5 Cello 45; Sean 2026-12-17: *"a single dot should not be able to be read that far away from the note
#: head.... not to mention a clear 8th rest should be read as one"*): the three dot readers (`rhythm._attached_dots`, `_dots_boxed_as_heads`, the
#: `dot_ink_no_box` reader) take a dot by place or by box centre and none asks whether that ink is already another mark's. `_dots_boxed_as_heads`
#: took the knob of an eighth rest -- ink ADJUDICATE decided `notehead_is_an_eighth_rest` and the file writes as the rest -- as the dot of a note
#: two head-widths to its left.
#: BUILT FOR A REST AND AN ARC ONLY (see `OTHER_MARK_OWNERS`): the page head reader reads a real dot as a head on Mozart; the word reader took a real dot as a letter on Brahms p0.
#: WHAT "READ AS ANOTHER MARK" IS: a DECIDED verdict on that very box (`notehead_is_an_eighth_rest` True; a notehead refusal that names the mark that
#: holds the ink, `claimed_by:<owner>`) or a READ page claim (`Q.CLAIMED_AREA`, filed at GATHER) that holds the ink of the dot's own blob. Never a
#: refused box, never a guess, never a box that merely lies over the dot.
#: BOTH SIDES OF THE BOUNDARY (ink): a dot whose ink is a piece of a LARGER page stroke (it touches its flag, a tie's start, its own note) is not wholly
#: another mark's -- "cannot tell" is never "not a dot" (rule 8) -- so only a stroke that stands inside the dot's own box counts, and only where more
#: than half of the dot's ink is one other owner's (`ink_owner.MOSTLY`). A claim whose members include the note this dot joins is that note's own claim.
#: A staccato is already not an augmentation dot (`dot_role`); this reads none of it.
#: NEVER: a dot refused for lying under an arc's, a word's or a head's BOX; a dot that touches its own note's ink refused by that note's claim; a dot whose
#: ink is unclaimed refused for any other reason here (that is `dot_role`'s and `missed_dot_mark`'s).
DOT_NEVER_ANOTHER_MARKS_INK_ENV = "OMR_DOT_NEVER_ANOTHER_MARKS_INK"
#: the reason word a refused dot records (with the mark it belongs to), beside the rule above
DOT_OTHER_MARKS_INK_REASON = "dot_is_another_marks_ink"
#: page-claim owners that are a mark of their own whose ink a dot is never (`stem`, `flag`, `beam`, `dot` are not here: a dot may touch a flag; a
#: note's stem and beam are its own)
OTHER_MARK_OWNERS = ("rest", "whole_rest", "arc")
#: THE KINDS BUILT ARE THE KINDS MEASURED: a rest (its decided verdict, or a single-bar rest's page claim) and an arc (the page arc claim). A WORD IS NOT
#: HERE EITHER (round 2, Brahms p0 staff 9 `0/0/9/0/12`, our crop look): the word reader's own letters (`own_ink`, "FF -F", an OCR text) took a real dot
#: after a note on a ledger line as a letter, and with the word's claim obeyed the note went out plain and its bar RED -- a real dot lost. A word's, a
#: dynamic's, an accidental's, a clef's, a key's, a meter's, a bracket's, a tremolo's claim: none was seen holding a dot on any page measured except that
#: one, so none is built; each needs its own case first.
#: A NOTEHEAD IS NOT IN THAT LIST EITHER, AND THAT IS A FINDING, NOT AN OMISSION (round 2, Mozart pp4 and 8, third publisher, our crop look): the page head
#: reader (`page_head_one` claims) reads a real augmentation dot as a head -- the claim holds the dot's own whole blob, and the detector boxed the same
#: blob as a head too -- so a head claim on a dot-sized blob is the dot read twice by two readers of the same ink, not a second mark. A head claim
#: refusing it would refuse a real dot (Brahms and Litolff are silent on it; Mozart p4 `4/1/3/3/6` is a plain dot after a stem-up note). A notehead's ink
#: is never a dot, but nothing yet tells a head's blob from a dot the head reader read as one; until a witness from another source does, the claim of a
#: head refuses nothing here. WHAT WOULD FALSIFY IT: a dot-sized blob the head reader claimed that is a real notehead (none seen).


#: A rest claim is the rest's ink only where ONE rest's box made it: a rest that spans bars (`restHBar`, a multi-bar rest) boxes a whole bar, and the page
#: rest claim (`source` page_boxes, `how` ink_share) takes every blob inside that box -- Brahms p5 staff 13 `5/1/13/2/8` is a real dot after a quarter note
#: under a `restHBar` box, claimed as the rest's ("a box lies over it": exactly what the rule says never to refuse for). A rest claim also counts only
#: where it names its class. (Round 2, our crop look on the print.)
SPANNING_REST_CLASSES = ("restHBar", "restDoubleWhole", "restLonga", "restMaxima")


def dot_never_another_marks_ink_enabled() -> bool:
    """`OMR_DOT_NEVER_ANOTHER_MARKS_INK`, **default ON since 2026-12-18** (ROADMAP 2.598; deny-list: only 0, false, no or off turns it off)."""
    return os.environ.get(DOT_NEVER_ANOTHER_MARKS_INK_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


def _claim_owners_by_stroke(claim_rows: Sequence[Any], own_head: Optional[str]) -> Dict[int, List[Tuple[str, str]]]:
    """`{page stroke: [(owner, claim row id)]}` from the READ page claims of `OTHER_MARK_OWNERS` that name their page strokes. A head claim whose members include
    `own_head` (the note this dot joins) is that note's own claim and holds nothing here. Pure."""
    out: Dict[int, List[Tuple[str, str]]] = {}
    for r in claim_rows:
        d = (r.get("detail") if isinstance(r, dict) else getattr(r, "detail", None)) or {}
        owner = str(d.get("owner") or "")
        if owner not in OTHER_MARK_OWNERS or d.get("standing", "READ") != "READ":
            continue
        if owner in ("rest", "whole_rest"):
            cls = str(d.get("cls") or "")
            if not cls or any(cls.startswith(c) for c in SPANNING_REST_CLASSES):
                continue                                # an unnamed rest, or one that spans bars, holds the ink under its BOX: not the rest's ink
        if owner == "head" and own_head and str(own_head) in {str(m) for m in d.get("members") or ()}:
            continue                                    # (unreachable while `head` is not in OTHER_MARK_OWNERS; kept so a later witness cannot forget it)
        rid = str(r.get("id") if isinstance(r, dict) else getattr(r, "id", ""))
        for x in d.get("page_strokes") or ():
            o = int(x[0] if isinstance(x, (list, tuple)) else x)
            if (owner, rid) not in out.setdefault(o, []):
                out[o].append((owner, rid))
    return out


def dot_is_another_marks_ink_by_ink(dot_box: Sequence[float], page_ink: Sequence[Sequence[Any]], claim_rows: Sequence[Any], *,
                                    own_head: Optional[str] = None, own_head_strokes: Sequence[int] = ()) -> Optional[Dict[str, Any]]:
    """PURE. `None`, or `{"other", "by": "claim", "rows", "share", "strokes"}` where more than half of the dot's own ink is one other mark's claimed ink.
    `dot_box` = the dot's box in page px (where to look); `page_ink` = its `[[page stroke, px, line, x0, y0, x1, y1], ...]` (GATHER's ink under the
    box); a page stroke counts as the dot's own ink only where it stands inside the box (`ink_owner.stroke_share_in_box` >= `LETTER_MOSTLY`: a stroke
    that runs on past the box -- a note's head, a flag, an arc's body -- is a larger mark's, and the dot cannot be told from it by this rule), and never
    where it is a stroke of the note's own head (`own_head_strokes`: a dot that touches its note shares the note's stroke)."""
    from .. import ink_owner as _IO
    if not page_ink or dot_box is None or len(dot_box) < 4:
        return None
    mine = [e for e in page_ink if not (len(e) > 2 and bool(e[2]))]
    if not mine:
        return None
    own_px = sum(int(e[1]) for e in mine)
    if own_px <= 0:
        return None
    # a claim that names its ink (a word's own letters, `named_view`) is read by that ink. A claim filed as an AREA (a word's rectangle, `direction_word`) is
    # NEVER read here: its rectangle is a box, not the mark's ink (Brahms p0 `0/0/9/0/12`, our crop look: a real dot after a note on a ledger line, inside a
    # direction word's area). Only a claim that names page strokes counts.
    rows_ = [_IO.named_view(r) for r in claim_rows if str(((r.get("detail") if isinstance(r, dict) else getattr(r, "detail", None)) or {}).get("owner") or "") in OTHER_MARK_OWNERS]
    owners = _claim_owners_by_stroke(list(rows_), own_head)
    owners = {k: v for k, v in owners.items() if k not in {int(s) for s in own_head_strokes}}
    held: Dict[str, int] = {}
    rows: Dict[str, List[str]] = {}
    strokes: Dict[str, List[int]] = {}
    for e in mine:
        o = int(e[0])
        if len(e) < 7 or _IO.stroke_share_in_box(e, [float(v) for v in dot_box[:4]]) < _IO.LETTER_MOSTLY:
            continue
        for k in {w[0] for w in owners.get(o, ())}:
            held[k] = held.get(k, 0) + int(e[1])
            strokes.setdefault(k, []).append(o)
            rows.setdefault(k, []).extend(w[1] for w in owners[o] if w[0] == k and w[1] not in rows.get(k, []))
    if not held:
        return None
    k = max(sorted(held), key=lambda t: held[t])
    share = held[k] / float(own_px)
    if share <= _IO.MOSTLY:
        return None
    return {"other": k, "by": "claim", "rows": rows[k], "share": round(share, 3), "strokes": strokes[k]}


class _LogAsEvidence:
    """The two reads `dot_is_another_marks_ink` makes, over a whole `Log` (for `reconcile_unjoined_dots`, which runs after `Q.DURATION` on the log)."""

    def __init__(self, log: R.Log):
        self._log = log

    def verdict(self, quantity: str, subject: Any = None):
        return self._log.verdict(quantity, subject)

    def rows(self, quantity: str, scope: Any = None, subject: Any = None):
        return self._log.rows(quantity, subject, scope=scope or Scope.EXACT)


def dot_is_another_marks_ink(ev: Any, box_row: Any, own_head_subject: Any = None) -> Optional[Dict[str, Any]]:
    """The rule above, asked of the box `box_row` (a dot box, or a head-class box refused as dot-shaped ink) for the note `own_head_subject` (None: no note
    named). Returns None where `OMR_DOT_NEVER_ANOTHER_MARKS_INK` is off, or the ink is nobody else's; else `{"dot", "other", "by", "rows", ...}`.
    Facts read, all filed before the duration decision runs (`adjudicate.ORDER`: GATHER's `Q.GLYPH_STROKES` / `Q.CLAIMED_AREA`; ADJUDICATE's
    `Q.NOTEHEAD_IS_AN_EIGHTH_REST` and `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` before `Q.DURATION`)."""
    if not dot_never_another_marks_ink_enabled() or box_row is None:
        return None
    from ..record import Scope
    sub = box_row.subject
    key = sub.to_key() if hasattr(sub, "to_key") else str(sub)
    # 1. a DECIDED verdict on this very box (ink ADJUDICATE read as the other mark)
    v = ev.verdict(Q.NOTEHEAD_IS_AN_EIGHTH_REST, subject=sub)
    if v is not None and v.outcome is Outcome.DECIDED and v.value is True:
        return {"dot": key, "other": "rest", "by": "decided_eighth_rest", "rows": [v.id], "reason": v.reason}
    n = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=sub)
    if n is not None and n.outcome is Outcome.DECIDED and n.value is True and str(n.reason or "").startswith("claimed_by:"):
        who = str(n.reason).split(":", 1)[1]
        if who in OTHER_MARK_OWNERS:
            return {"dot": key, "other": who, "by": "refusal_names_the_owner", "rows": [n.id], "reason": n.reason}
    # 2. a READ page claim on the ink of the dot's own blob
    gs = ev.rows(Q.GLYPH_STROKES, subject=sub)
    page_ink = next((((g.detail or {}).get("page_ink")) for g in reversed(gs) if (g.detail or {}).get("page_ink") is not None), None)
    bb = (box_row.detail or {}).get("bbox_page_px")
    if not page_ink or not bb:
        return None
    own_strokes: List[int] = []
    own_key = None
    if own_head_subject is not None:
        own_key = own_head_subject.to_key() if hasattr(own_head_subject, "to_key") else str(own_head_subject)
        for g in ev.rows(Q.GLYPH_STROKES, subject=own_head_subject):
            own_strokes += [int(e[0]) for e in (g.detail or {}).get("page_ink") or ()]
    got = dot_is_another_marks_ink_by_ink(bb, page_ink, ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS, subject=sub),
                                          own_head=own_key, own_head_strokes=own_strokes)
    if got is None:
        return None
    return {"dot": key, **got}


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.663 rule C (flag `OMR_SPECK_IS_NOT_A_DOT`, default ON since 2026-12-28, ROADMAP 2.713). STAGED ADJUDICATE, the dot joins (`rhythm._attached_dots`, for a note and for
# a rest) and the dot seen beside a plain note (`reconcile_unjoined_dots`). THE RULE, as a musician says it: an augmentation dot is a round blot
# about a third of a notehead across, in the space beside its note. A speck a fifth of a notehead across or less is not a dot, whatever the detector
# says. NEVER: a mark of a dot's size is refused for being small (every real dot joined on both publishers' truth pages is a quarter of a head or
# more); never on one reading of the ink alone -- BOTH readings of the dot's own ink must find a speck: the page-wide pass's ink of the mark
# (`Q.PAGE_MARK` `ink_px`, page raster; none at all counts as a speck there) and the cell raster's (`Q.DOT_STROKE_INK` `ink_px`, staff lines
# erased); never where the page's own notehead size is not read (`Q.PAGE_SIZE` black, else the note's own trimmed head height) or a reading is
# missing (silent: the dot is judged as today). CAUSE (2.660 study, holdouts 5, 12, 19, 15/17, and Trumpet bar 250's rest; the full-size Litolff
# plate is worn): specks, the broken end of a tie and a piece of a broken natural sign were boxed as dots (scores 0.26-0.41) and joined; the
# detector's SCORE does not separate them from real dots (19 real Brahms dots score under 0.45), the size of the ink does. The size is read from the
# dot's OWN INK (never its box): the box only says where to look and gives the frame (page px per cell px). The cut stands beside the rule: a
# speck is at most `SPECK_MAX_SHARE_OF_HEAD` of a notehead's height across (the ink's area as a round blot's diameter). OURS, not Sean's: his
# facts speak of a dot's place, not its size, until he has seen the speck sheet (2.660 sheet 3).
# ─────────────────────────────────────────────────────────────────────────────
SPECK_IS_NOT_A_DOT_ENV = "OMR_SPECK_IS_NOT_A_DOT"
SPECK_REASON = "speck_is_not_a_dot"
SPECK_MAX_SHARE_OF_HEAD = 0.2


def speck_is_not_a_dot_enabled() -> bool:
    """`OMR_SPECK_IS_NOT_A_DOT` (ROADMAP 2.663 rule C), default ON since 2026-12-28 (ROADMAP 2.713): ON unless set to 0, false, no or off.
    ADJUDICATE only."""
    return os.environ.get(SPECK_IS_NOT_A_DOT_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def blot_diameter(ink_px: Any) -> Optional[float]:
    """The diameter of a round blot of `ink_px` pixels (its own unit); 0.0 for no ink, None for no reading."""
    import math
    try:
        n = float(ink_px)
    except (TypeError, ValueError):
        return None
    return math.sqrt(4.0 * n / math.pi) if n > 0 else 0.0


def is_a_speck(page_ink_px: Any, page_space_px: Optional[float], cell_ink_px: Any, cell_space_px: Optional[float],
               head_height_sp: Optional[float]) -> Optional[Dict[str, Any]]:
    """PURE. 2.663 rule C. `{"page_share", "cell_share", "head_height_sp"}` where BOTH readings of the dot's own ink are a speck -- a round blot at
    most `SPECK_MAX_SHARE_OF_HEAD` of the page's notehead height across -- else None (a reading missing, the head size unread, or either reading
    of a dot's size)."""
    if not head_height_sp or head_height_sp <= 0 or not page_space_px or page_space_px <= 0 or not cell_space_px or cell_space_px <= 0:
        return None
    dp, dc = blot_diameter(page_ink_px), blot_diameter(cell_ink_px)
    if dp is None or dc is None:
        return None
    sp_, sc_ = dp / page_space_px / head_height_sp, dc / cell_space_px / head_height_sp
    if sp_ <= SPECK_MAX_SHARE_OF_HEAD and sc_ <= SPECK_MAX_SHARE_OF_HEAD:
        return {"page_share": round(sp_, 3), "cell_share": round(sc_, 3), "head_height_sp": round(float(head_height_sp), 3)}
    return None


def _page_head_height(ev: Any, page: int, head_subject: Any = None) -> Tuple[Optional[float], str]:
    """The page's own black notehead height (`Q.PAGE_SIZE`, the page's then the document's), else the note's own trimmed head (`Q.HEAD_INK`
    extent, one head), in staff spaces; (None, "cannot_tell") where neither is read."""
    for sub, src in ((R.page(int(page)), "page"), (R.DOCUMENT, "document")):
        for row in ev.rows(Q.PAGE_SIZE, subject=sub):
            d = getattr(row, "detail", None) or {}
            if getattr(row, "value", None) == "black" and d.get("kind") == "black":
                h = (d.get("height_sp") or {}).get("median")
                if h:
                    return float(h), src
    if head_subject is not None:
        hi = ev.rows(Q.HEAD_INK, subject=head_subject)
        if hi and hi[-1].value in ("filled", "hollow"):
            d = hi[-1].detail or {}
            ext = d.get("extent_sp")
            if ext and len(ext) > 1 and not d.get("not_one_head") and ext[1]:
                return float(ext[1]), "own_head"
    return None, "cannot_tell"


def dot_is_a_speck(ev: Any, box_row: Any, head_subject: Any = None, head_height: Optional[Tuple[Optional[float], str]] = None) -> Optional[Dict[str, Any]]:
    """2.663 rule C, asked of the dot box `box_row` (its `Q.GLYPH_BOX` row) for the event `head_subject` (a note, a rest, or None). Returns None
    where the switch is off or the dot is not a speck (module note above `SPECK_IS_NOT_A_DOT_ENV`); else `{"dot", "page_share", "cell_share",
    "head_height_sp", "head_from", "reason_word"}`. Facts read, all GATHER's: `Q.PAGE_MARK`, `Q.DOT_STROKE_INK`, `Q.CELL_STAFF_SPACE`,
    `Q.PAGE_SIZE`, `Q.HEAD_INK`."""
    if not speck_is_not_a_dot_enabled() or box_row is None:
        return None
    sub = box_row.subject
    v = box_row.value
    bb = (box_row.detail or {}).get("bbox_page_px")
    if not isinstance(v, (list, tuple)) or len(v) < 5 or not bb or len(bb) != 4 or not v[3]:
        return None
    pm = [r for r in ev.rows(Q.PAGE_MARK, subject=sub) if ((r.detail or {}).get("family") == "dot")]
    di = ev.rows(Q.DOT_STROKE_INK, subject=sub)
    sp = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS, subject=sub.at(Kind.CELL))
    if not pm or not di or not sp:
        return None
    try:
        cell_sp = float(sp[-1].value)
        k = (float(bb[2]) - float(bb[0])) / float(v[3])       # the box's frame: page px per cell px (the box only says where, and in which frame)
    except (TypeError, ValueError, ZeroDivisionError):
        return None
    h, src = head_height if head_height is not None else _page_head_height(ev, sub.page, head_subject)
    got = is_a_speck((pm[-1].detail or {}).get("ink_px"), cell_sp * k, (di[-1].detail or {}).get("ink_px"), cell_sp, h)
    if got is None:
        return None
    return {"dot": sub.to_key(), **got, "head_from": src, "page_mark_why": (pm[-1].detail or {}).get("why"), "reason_word": SPECK_REASON}
