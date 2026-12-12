"""ROADMAP 2.402 -- BEAMS ARE READ ONCE ON THE PAGE, FROM THEIR INK (STAGED GATHER reader + the ADJUDICATE join; flag `OMR_BEAMS_READ_ON_THE_PAGE`,
built OFF, deny-list form: unset = OFF until landed).

THE RULE, as a musician reads it: a beam is a thick straight band of ink that runs between stems; a beamed note carries as many beams as there are
bands stacked at its stem's end, counted from the tip inward (the stem runs on through the inner beams to the outer one). The outer beam runs on to
another stem (a band that touches only this stem and reaches no farther than a flag is the flag). Where two beams are printed so close that the paper
between them is lost (a staff line in the gap, Breitkopf), the band is as thick as two beams; it is two beams only where the same band shows the two
apart somewhere along its run. A band is read by what it is (thick ink in long runs) whatever stroke kinds the stroke map filed it as.
NEVER: a hairpin, a slur or tie, a dynamic's or a word's stroke (ink an earlier page-wide claim holds stays that mark's and is never read here), a
staff or ledger line (thin), ink across paper from the tip (the stem does not reach it; a bare tip a hair of paper short of a beam does), a slab
never seen apart (open between one beam and two, never made two: 2.393).

WHY (cause, 2.402 step 1; 2.397's page read): the one beam count (`beam_strokes.beam_count`, ADJUDICATE) counts beams among the cell's STROKES at the
stem's tip, and a stroke is a beam only when the stroke map typed it `horizontal`: beam ink the map stored as a `blob` (two beams fused by the scan,
Brahms 5/0/1/6 stroke 78, 18/0/11/1 strokes 48/49) is not a beam at all; the bar crop cuts a beam at the cell edge; and a horizontal-typed piece of a
hairpin under a stem tip is one. The mark (the band) was never read; only its pieces were typed.

WHAT THIS DOES.
  GATHER (`gather_beam_ink`, once per page, on the page-wide pass after every page-wide claim): the page canvas the page stroke map is built on
  (`page_strokes.Assembly.canvas`: staff-erased bands, barline columns carved), less the ink an earlier page-wide claim names (its page strokes), less
  every pixel not in a horizontal run of at least `ROW_RUN_MIN_SPACES` (a stem, a flag's thin tail, a letter's upright is not band ink) = the BAND INK.
  Each connected piece of band ink is a band (`Q.PAGE_BEAM_INK`, the beams read). The page's own single-beam thickness and level pitch are MEASURED on
  its bands (`measure_page`), the engraving convention (0.5 / 0.75 sp) standing only where the page shows no clean measure. Then, for every vertical
  stroke of every cell long enough to be a stem, both its ends are read against the band ink (`read_end`) and filed on that stroke's own glyph
  subject (`Q.BEAM_INK_AT_STEM`, value {"top": reading, "bottom": reading}).
  ADJUDICATE (`rhythm._one_beam_count`, flag ON): the count of each stem the one beam count found is the page reading at its tip end in place of the
  tip window's stroke walk; a reading that cannot tell narrows, never answers; no reading row (a record gathered without the flag) leaves the count
  as it was.

ROUND 5 (the staff line is never the beam; a stem a hair short still reaches its beam; a tip beside ink on a line cannot tell): the beam's own ink is read
against the staff lines LOCALLY (`staff_line_rows`: the rows the eraser took, bridged across a beam or head, at each x). A beam lying ON a line gets back
the ink the eraser took from it, never the line itself (a bare line stays out) and never where a beam already stands beside the line; a line a beam only
touches is taken out of the band ink where one beam is left (Litolff 6/1/9/9: line and beam one 22 px run). A stem cut by the line the eraser took is read
through the line rows it crosses. A stem that stops a hair of paper short of a beam that also runs on beside its tip reaches it (Sean's eighth, Litolff
2/1/7/13: was a decided quarter). Where no band is found beside a stem's tip but the render holds, beside it, ink on a staff line that is more than the line,
the tip says "cannot tell" (narrowed 0-1), never "no beam" (rule 8). Code + real-crop controls only; no page read.

ROADMAP 2.419 (Sean 2026-12-10, same flag: *"A beam will always have a unique thickness from a staff line ... staff lines are the length of the whole
page ... beams are unique because they have stems attached to them at the edge of its unique thickness, both in the front and behind."*). CAUSE of the r8
losses (8 beamed eighths written quarters, Litolff pp2+16): not the line rule r8 dropped -- that rule had caught them for the wrong reason. 5 of the 8 (4
stems) are a dynamic or word printed right under a beam, touching it: the stem's stroke runs on through the beam into the letter, so its end -- the tip
the reader starts from -- lies in the letter, past the beam, and no beam stands there; 1 is a beam lying on a line, 8-9 px with the line inside it, under
the 0.8-of-the-page's-beam cut (10 px). Built, three witnesses:
  THICKNESS: a level thinner than the page's beam still stands where it is plainly thicker than the staff line beside it (halfway from the line's
  measured thickness to the beam's) and its band has stems front and back (`_thicker_than_line`, `stems_front_and_back`); a staff line -- even one
  the eraser left whole, stems hanging from it -- never is.
  LENGTH: the line is taken out of the band at its own thickness only (round 5, `restore_on_lines`, unchanged).
  STEMS: a stem ends at its beam's outer edge: where no beam stands at the stroke's end, the first band inward (within `INTO_A_MARK_SPACES`, never
  past the stroke's middle) that is a beam with stems front and back, read with at least one beam on it, is the tip (`_beam_short_of_end`).

ROADMAP 2.407 r4 (same flag; Sean 2026-12-10 "1. Start"): A STEM'S END IS FOUND ON THE STEM'S OWN INK. Cause (Litolff 13/1/1/8, 13/1/8/8, r3's four lost
eighths): the walk asked "where does ink in the stroke's columns end?", from the stroke's end -- and the stroke map's end is the far pixel of stem + letter fused
(the "ff" hung under the beam), 1.4-2 sp past the beam, beyond 2.419's inward reach. Measured on the print: the stem is 5-6 px, its edges steady to a pixel over
3 sp; the beam 12 rows; from the first row past the beam's edge the f's stroke is 9-19 px and leans ~0.4 px a row. The walk never checked a width. Built
(`_own_end`, asked in `read_end` before 2.419's reach): the stem's own edges measured on its body (`_stem_line`); walking from its middle outward, a beam
touching its own columns (`_beam_at_stem`, stems front and back) and then, right at the beam's outer edge, ink leaving the stem's edges for half a space is
another mark's: the end is the beam's edge. Paper, the stem's own stroke, or one row of edge noise past the beam leaves the walk's tip as it was; a stroke
too short to measure (< 2 sp) leaves it to 2.419's reach. ONE walk: `_tip` -> `_own_end` -> `_beam_short_of_end` in `read_end`; 2.408's separate walk
(`OMR_STEM_TIP_ENDS_AT_ITS_BEAM`, keyed on claimed ink against the stem) not taken.

ROADMAP 2.407 r5 (Sean 2026-12-10 "Start round 5") -- PAST A BEAM A STEM CROSSES NO PAPER. Cause (print + r4 ON record): r4's lost beamed group 2/0/1/5 and
Sean's judged eighth 2/0/3/1/0 are not the export's: the walk crossed one or two rows of paper past the beam into a letter (an ff's hook under the beam's
corner, reached by a column beside the stem's line; a p's bowl over the beam, taken as the stack's next level), read a one-stem band or two beams there, and
the head's narrowing then emptied its beam ink so the export broke the group. Between the levels of its own stack the stem's stroke fills the gap, so paper
on the stem's own line just past a beam is where the stem ended (`_own_end`: `crossed`); only the stem's own stroke going on across a scan break is still
the stem. Same walk, same flag; `OWN_NO_PAPER_PAST_THE_BEAM` off is r4's walk exactly.

CONVENTION ASSUMED: beams of one plate share one thickness and one level pitch (Gould: 0.5 sp thick, 0.25 sp apart); a beam is straight. WHAT WOULD
FALSIFY IT: a plate whose beams thin toward their ends, or levels at uneven pitch. NOT CONFIRMED beyond Litolff and Breitkopf.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

DERIVED_CHECK = False
ENV = "OMR_BEAMS_READ_ON_THE_PAGE"

#: a pixel is band ink only inside a horizontal run of ink at least this long (a stem is ~0.15 sp wide, a beam runs from stem to stem)
ROW_RUN_MIN_SPACES = 0.6
#: the convention (Gould): a beam 0.5 sp thick, levels 0.75 sp apart edge to edge; used where the page shows no clean measure
CONVENTION_THICKNESS_SPACES = 0.5
CONVENTION_PITCH_SPACES = 0.75
#: the side windows: columns this far from the stem's ink edge (a head or a stem's foot never stands at a beamed tip; a neighbour stem is >= 1 sp away)
WINDOW_NEAR_SPACES = 0.15
WINDOW_FAR_SPACES = 0.7
#: the tip: the stem's own ink is followed outward from the stroke's end, across at most this much paper per step, at most this far
TIP_GAP_SPACES = 0.1
TIP_WALK_MAX_SPACES = 6.0
#: the stack: the first level's outer edge stands within these of the tip (outward slack / inward slack), the next level begins within
#: `STACK_GAP_SPACES` of the previous one's inner edge (pitch - thickness = 0.25 sp; a hair more for a scan), the stack never deeper than this
FIRST_OUTER_SPACES = 0.35
FIRST_INNER_SPACES = 0.6
STACK_GAP_SPACES = 0.45
STACK_DEPTH_SPACES = 3.2
#: a run thinner than this share of the page's beam thickness is a line (slur, hairpin arm, ledger, staff remnant), not a level. Measured both sides:
#: the thinnest run of a beam Sean judged is 0.90 of its page's beam (fixtures/beam_ink_2_402); the lines crossing a stem tip that read as beams on
#: Brahms p5 at 0.6 (cells 0/2/0, 0/2/2, 0/10/5: slur and line ink, the lane's crops, not judged) are 0.67
LEVEL_MIN_SHARE = 0.8
#: a run's thickness is n levels when it lies within this of n * pitch - (pitch - thickness); otherwise it is open between the two n it lies between
LEVEL_TOL_SPACES = 0.2
#: the ink the staff eraser took from a beam lying ON a staff line is given back (round 5): the line rows are the eraser's own -- a level run of at least
#: `LINE_RUN_SPACES` the page render has and the page canvas lacks, bridged across the gaps (a beam, a head) up to `LINE_BRIDGE_SPACES`, a row either side --
#: and only where the canvas holds beam ink touching the line and NO such ink already stands as a beam beside it (a beam that stands by itself beside a
#: line keeps the line out); the whole stood no taller than a fused triple beam with its line (a barline or a stem is taller)
LINE_RUN_SPACES = 0.8
LINE_BRIDGE_SPACES = 10.0
LINE_PAD_ROWS = 0
RESTORE_MIN_SPACES = 0.35
RESTORE_MAX_SPACES = 2.6
#: a beam stands as a beam where its ink is at least this share of the page's own single-beam thickness (measured on the page's beams clear of any line;
#: the convention stands where it shows none); Litolff's beams 0.64-0.70 sp, Brahms 0.51-0.66
BEAM_STANDS_SHARE = 0.85
#: ... and a line is taken out of a run only where what is left is one beam's thickness: no more than this many single beams (a head's ink beside the line is not)
BEAM_ONE_MAX_BEAMS = 1.35
#: ... and at least this share of it (a line is taken out of a beam only where the beam is left whole)
LINE_OUT_SHARE = 0.85
#: a piece of ink this tall (px) beside a line counts as ink standing there
LINE_SIDE_MIN_PX = 3
#: ... and a line is taken out only where no more than this many such pieces are left (one: ink on both sides of a line holds the line inside it)
LINE_SIDE_MAX_PIECES = 1
#: the page's own beam thickness is read from band runs between these (spaces), at least `FLOOR_MIN_COLUMNS` of them
FLOOR_RUN_SPACES = (0.4, 1.0)
FLOOR_MIN_COLUMNS = 40
#: a bare stem tip reaches a band across at most this much paper (a hair: Litolff's stems stop ~0.3 sp short of the beam)
HAIR_GAP_SPACES = 0.45
#: the band over a stem that stops short of it is looked for this far either side of the stem's ink (the stem's box and the page's differ by a few px, and
#: a beam's end is ragged)
HAIR_SIDE_SPACES = 0.25
#: ... and it is a band there only if it stands this share of the page's beam thick (a beam's end is cut slantwise; a slur or hairpin arm is thinner)
HAIR_BAND_SHARE = 0.6
#: a band joins a stem where ink runs on from the band's inner edge toward the heads at least this far
STEM_FROM_BAND_SPACES = 1.0
#: a band that joins ONE stem and reaches no farther from it than this is a flag (a fractional beam is never the outer level: the outer beam spans the group)
FLAG_MAX_REACH_SPACES = 1.6
#: a fused band's levels count only where it shows them apart over at least this stretch
APART_MIN_SPACES = 0.25
#: a side holds a beam where at least this share of its window's columns hold a stack; it holds none below `SIDE_NONE_SHARE`
SIDE_FULL_SHARE = 0.6
SIDE_NONE_SHARE = 0.3
#: the strokes read as possible stems: verticals at least this long (a stem broken by a crossing is pieces; each piece's ends are read)
STEM_MIN_SPACES = 0.6
#: the page measure needs at least this many clean columns, else the convention stands
MEASURE_MIN_COLUMNS = 40

# ROADMAP 2.419 (Sean 2026-12-10): a beam is told from a staff line by its THICKNESS, its LENGTH and its STEMS.
#: THICKNESS: a level thinner than `LEVEL_MIN_SHARE` of the page's beam still stands as a beam where it is thicker than the staff line beside it by
#: at least this share of the way from the line's thickness to the page's beam (halfway) AND its band has stems joined front and back. Measured on
#: Litolff pp2/4/16 (render, bare line runs vs bands with stems front and back, median between their stems): staff line 4 px (p99 5-6), beams clear
#: of a line 9-11 px, beams lying on a line p1 6-8 px (one on p16 8 px); halfway is 7 px.
LINE_TO_BEAM_SHARE = 0.5
#: ... the band's stems: at least two, this far apart (spaces): a stem at the beam's front and one at its back
STEMS_APART_SPACES = 1.0
#: STEMS: a stem ends at its beam's outer edge. Where the stroke runs on past a beam into another mark touching it (a dynamic or word printed under the
#: beam: Litolff 2/0/1/1 "cresc.", 2/1/9/4 "sf", 16/1/1/2 and 16/1/2/2 "ff", 0.8-1.15 sp past the beam), the tip is that beam's outer edge: looked for
#: inward from the stroke's end at most this far (spaces) and never past the middle of the stroke. Measured both sides on pp2+16: the stems that run
#: into a letter stop 0.4-1.15 sp past their beam; at 1.45-2.0 sp the band met is a two-note tremolo's bars across half-note stems or another
#: group's beam (2/0/8/4 quarters, 2/1/2/10 and 2/1/3/10 halves, 16/0/10/14 halves), never the note's own beam
INTO_A_MARK_SPACES = 1.25

# ROADMAP 2.407 r4 (Sean 2026-12-10 "1. Start"; Sean 2026-11-18: join and separate by ink, never by box): a stem is a straight vertical stroke of its
# own width; its end is where that stroke ends, and a beam it meets there, at the beam's edge, is its beam. Ink that runs on past the beam wider than
# the stem or off its line (a letter's stroke, a hairpin) is another mark's.
#: the stem's own width and line are measured on its body: the stroke's rows from its middle to this far short of its end (spaces), only where the
#: stroke is at least `OWN_STROKE_MIN_SPACES` long (a shorter stroke has no body to measure: its end is read as before)
OWN_BODY_SHORT_OF_END_SPACES = 1.0
OWN_STROKE_MIN_SPACES = 2.0
#: a body row counts toward the measure where the ink through the stem's column is no wider than this (spaces: a stem is ~0.3 sp; a head, a beam or
#: a letter's bowl is wider) ...
OWN_BODY_MAX_WIDTH_SPACES = 0.5
#: ... and the measure needs at least this many such rows (spaces)
OWN_BODY_MIN_SPACES = 0.5
#: a row is the stem's own where its ink stays within the stem's own edges, a pixel of slack each side (the scan's edge noise; measured: Litolff
#: p13's stems 5-6 px, edges steady to a pixel over 3 sp; the "ff" under a beam leaves the stem's line 9-19 px wide at the beam's edge)
OWN_EDGE_SLACK_PX = 1
#: right at a beam's outer edge, ink that leaves the stem's own edges for at least this far (spaces) is another mark run on from it (the f's upright
#: under Litolff's beams: 9-19 px against a 5-6 px stem from the first row past the beam); one row (a staff line's remnant, the beam's ragged edge) is not
OWN_LEAVES_SPACES = 0.5
#: ROADMAP 2.407 r5: the stem's own line is a stem only where it is at least this wide (spaces; Litolff's stems are 5-6 px = 0.3-0.4 sp; the cell's
#: left-edge stroke, a barline the canvas carved, measures one pixel)
OWN_STEM_MIN_WIDTH_SPACES = 0.15
#: ROADMAP 2.407 r5 -- PAST A BEAM A STEM CROSSES NO PAPER (the walk's rule, not a flag: it lives under `OMR_BEAMS_READ_ON_THE_PAGE` with r4's stem end; the
#: real-pixel controls turn it off to show they can fail)
OWN_NO_PAPER_PAST_THE_BEAM = True

# ROADMAP 2.407 r6 (Sean 2026-12-11 "Start 1 and 2 now"; page-facts 2.71, Sean 2026-10-09: a tremolo slash is thick, angled, crossing BOTH sides of ONE
# stem, connected to no other note; a beam joins other notes' stems; a slash never shortens the written value). A TREMOLO SLASH IS NOT A BEAM.
#: the switch (landed ON 2026-12-11: unset = ON; 0/false/no/off/empty disables)
SLASH_ENV = "OMR_TREMOLO_SLASH_IS_NOT_A_BEAM"
#: owners whose page-wide claim holds a tremolo slash (`page_tremolo.OWNER`): the slash finder (2.71 / 2.276) files it only for ink that crosses one stem
#: on both sides and runs into no other stem's ink
SLASH_OWNERS = ("tremolo",)
#: the slash's own edge (2.407 r6): band ink lying wholly within this far of the slash's claimed ink is the slash's own rim, which the claim's stroke mask
#: (filed in the page map's reduced frame, brought back to page px) missed by a row -- never a beam running on from it. OURS (Brahms p15: 1 px).
SLASH_RIM_SPACES = 0.1


def slash_rule_enabled() -> bool:
    """`OMR_TREMOLO_SLASH_IS_NOT_A_BEAM` (ROADMAP 2.407 r6), default ON (landed 2026-12-11, Sean "Land it"; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(SLASH_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


# ROADMAP 2.423 (Sean 2026-12-10, 2.419: *"beams are unique because they have stems attached to them at the edge of its unique thickness, both in the
# front and behind"*; page-facts "Beam, flag, slash", Sean 2026-10-09: *"A beam must not only connect to its note but also to another note"*). A BEAM
# JOINS STEMS: band ink at a stem's tip that is joined by ink to no second stem front and back is not a beam -- a dynamic's letter, a slur crossing the
# tip, a staff line -- and the tip reads no beam there. Never at a stem's end that stands at a notehead (that end may be the stem's foot: the head's
# own ink is no reading of the tip, and the reading is left as it was), never on a stroke too short to tell its tip from its foot.
#: the switch (default ON: unset = ON; 0/false/no/off/empty disables)
JOINS_ENV = "OMR_BEAM_JOINS_STEMS"
#: a notehead box (the detector's: where to look) standing within this far of the stem's end marks that end as one that may be the stem's foot. OURS.
JOINS_HEAD_PAD_SPACES = 0.25


def joins_rule_enabled() -> bool:
    """`OMR_BEAM_JOINS_STEMS` (ROADMAP 2.423), default ON (landed 2026-12-11, Sean "Yes"; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(JOINS_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


#: ROADMAP 2.433 S2 (built OFF; needs S1, `staff_line_claim.enabled`): the band ink is read from the RAW page less the staff line's own claim
RAW_ENV = "OMR_BEAMS_FROM_THE_RAW_PAGE"


def from_raw_enabled() -> bool:
    """`OMR_BEAMS_FROM_THE_RAW_PAGE` (ROADMAP 2.433 S2), built OFF (unset = OFF; 1/true/yes/on enables), and only with S1 (`OMR_STAFF_LINE_CLAIM`) on:
    the band ink is read from the raw page less the staff line's claim, never from what the cell eraser left."""
    from . import staff_line_claim as _SLC
    return os.environ.get(RAW_ENV, "").strip().lower() in ("1", "true", "yes", "on") and _SLC.enabled()


#: ROADMAP 2.433 r2, a sub-switch of S2 (read only with S2 on): the staff line's overlapping rows count in a beam's thickness only where the beam needs
#: them. Default ON under S2 (S2 itself is built OFF); 0/false/no/off reads r1's "always" for comparison.
NEEDED_ENV = "OMR_BEAM_LINE_ONLY_WHERE_NEEDED"


def only_where_needed_enabled() -> bool:
    """`OMR_BEAM_LINE_ONLY_WHERE_NEEDED` (ROADMAP 2.433 r2): read only under S2 (`OMR_BEAMS_FROM_THE_RAW_PAGE`); unset = ON, 0/false/no/off/empty = r1."""
    return os.environ.get(NEEDED_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def enabled() -> bool:
    """`OMR_BEAMS_READ_ON_THE_PAGE` (ROADMAP 2.402), default ON (landed 2026-12-10, Sean "Read one Brahms page then land"; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


# ───────────────────────────── the page's band ink ─────────────────────────────

def _row_runs_at_least(a: np.ndarray, n: int) -> np.ndarray:
    """Pixels of `a` (bool 2-D) that lie in a horizontal run of True of length >= n."""
    if n <= 1:
        return a.copy()
    from scipy import ndimage
    return ndimage.binary_opening(a, structure=np.ones((1, int(n)), dtype=bool))


@dataclass
class Page:
    ink: np.ndarray                    # bool, page px: the canvas's ink (claimed ink included)
    band: np.ndarray                   # bool: band ink (unclaimed, in long horizontal runs)
    claimed: np.ndarray                # bool: ink an earlier page-wide claim names
    sp: float
    labels: np.ndarray                 # int32 band pieces (0 = none)
    n_bands: int
    t: float = CONVENTION_THICKNESS_SPACES        # single-beam thickness, spaces
    p: float = CONVENTION_PITCH_SPACES            # level pitch, spaces
    measured: Dict[str, Any] = field(default_factory=dict)
    apart: Dict[int, int] = field(default_factory=dict, repr=False)      # band label -> levels seen apart (cache)
    stems_of: Dict[Tuple[int, int], List[float]] = field(default_factory=dict, repr=False)   # (band label, inward) -> the stems it joins (cache)
    slices: Optional[List[Any]] = field(default=None, repr=False)       # the bands' bounding slices (cache)
    band_all: Optional[np.ndarray] = field(default=None, repr=False)    # band ink with the claimed ink left in (only to ask whether claimed ink could hide a beam)
    raw: Optional[np.ndarray] = field(default=None, repr=False)         # the page render (round 5; None: no render, no line to tell from a beam)
    lines: Optional[np.ndarray] = field(default=None, repr=False)       # the staff line rows, locally (`staff_line_rows`)
    letters: Optional[np.ndarray] = field(default=None, repr=False)     # the claimed ink whose kind is letters (a letter is not a beam)
    slashes: Optional[np.ndarray] = field(default=None, repr=False)     # 2.407 r6: the claimed ink a tremolo slash holds (a slash is not a beam)
    floor_px: Optional[float] = None                                    # the thinnest ink that stands as a beam on this page
    line_px: Optional[float] = None                                     # 2.419: the page's staff-line thickness (bare line runs of the render)
    band_boxes: Optional[list] = field(default=None, repr=False)       # 2.407 r6: each band component's slice (`labels`), filled when first asked
    head_boxes: Optional[List[Sequence[float]]] = field(default=None, repr=False)   # 2.423: the page's notehead boxes (page px x0, y0, x1, y1)
    band_whole: Optional[np.ndarray] = field(default=None, repr=False)  # 2.433 r2: the band ink with every overlapping line row left in (the beam's claim)


def staff_line_thickness(raw: np.ndarray, lines: np.ndarray) -> Optional[float]:
    """ROADMAP 2.419: the page's staff-line thickness (px): the median height of the render's column runs that lie wholly inside the eraser's line rows
    (a bare line: nothing on it). None where the page shows no bare line. Pure."""
    raw = np.asarray(raw, dtype=bool)
    cols = np.flatnonzero(lines.any(axis=0))
    hs: List[int] = []
    for x in cols[::3].tolist():
        for a, b in _runs(raw[:, x]):
            if lines[a:b, x].all():
                hs.append(b - a)
    return float(np.median(hs)) if len(hs) >= MEASURE_MIN_COLUMNS else None


def staff_line_rows(ink: np.ndarray, raw: np.ndarray, sp: float) -> np.ndarray:
    """The rows the staff lines occupy, LOCALLY (each at its own x): what the eraser took out -- ink the page render has that the page canvas lacks,
    in level runs of at least `LINE_RUN_SPACES` -- bridged across the gaps a beam or a head leaves in it (at most `LINE_BRIDGE_SPACES`), a row either
    side. Measured off the ink, never a staff-wide value (a scanned staff tilts and ~1 px decides). Pure."""
    import cv2
    gone = (np.asarray(raw, dtype=bool) & ~np.asarray(ink, dtype=bool)).astype(np.uint8)
    k = max(3, int(round(LINE_RUN_SPACES * sp)))
    lines = cv2.morphologyEx(gone, cv2.MORPH_OPEN, np.ones((1, k), np.uint8))
    if not lines.any():
        return np.zeros(gone.shape, dtype=bool)
    lines = cv2.dilate(lines, np.ones((2 * LINE_PAD_ROWS + 1, 1), np.uint8))
    lines = cv2.morphologyEx(lines, cv2.MORPH_CLOSE, np.ones((1, max(3, int(round(LINE_BRIDGE_SPACES * sp)))), np.uint8))
    return lines.astype(bool)


def _page_beam_floor(ink: np.ndarray, lines: np.ndarray, sp: float, t: Optional[float] = None) -> float:
    """The thinnest ink (px) that stands as a beam on this page: `BEAM_STANDS_SHARE` of the page's single-beam thickness `t` (spaces; the page's own
    measure, `measure_page`, when the caller has it), else read here from the vertical runs of long horizontal ink clear of every staff line (their
    upper quartile: a slur or a hairpin arm is thinner than a beam, a fused double thicker); the convention stands where there are too few."""
    if t is None:
        run = max(2, int(round(ROW_RUN_MIN_SPACES * sp)))
        band = _row_runs_at_least(ink, run)
        clear = band & ~_grow_rows(lines, int(round(0.3 * sp)))
        tt = np.ascontiguousarray(clear.T)
        pad = np.zeros((tt.shape[0], 1), np.int8)
        d = np.diff(np.concatenate([pad, tt.astype(np.int8), pad], axis=1), axis=1)
        st, en = np.argwhere(d == 1), np.argwhere(d == -1)
        heights = (en[:, 1] - st[:, 1]) / float(sp) if len(st) == len(en) else np.array([])
        lo, hi = FLOOR_RUN_SPACES
        heights = heights[(heights >= lo) & (heights <= hi)]
        t = float(np.percentile(heights, 75)) if heights.size >= FLOOR_MIN_COLUMNS else CONVENTION_THICKNESS_SPACES
    return BEAM_STANDS_SHARE * float(t) * sp


def _grow_rows(a: np.ndarray, n: int) -> np.ndarray:
    import cv2
    return cv2.dilate(a.astype(np.uint8), np.ones((2 * max(1, n) + 1, 1), np.uint8)).astype(bool)


def restore_on_lines(ink: np.ndarray, raw: np.ndarray, sp: float, lines: Optional[np.ndarray] = None, floor: Optional[float] = None
                     ) -> Tuple[np.ndarray, np.ndarray]:
    """(ink, band_ink): the staff-erased canvas with the ink the eraser took from a beam lying ON a staff line given back, and the same canvas with the
    staff line taken out of any beam it only TOUCHES. Pure; the render `raw`, the rows of the staff lines `lines` (`staff_line_rows`) and the thinnest
    ink that stands as a beam `floor` (px) are measured on the page when not given.

    A beam that lies ON a line gets back the ink the eraser took from it -- never the line itself, and never a line a beam only touches.
      * GIVEN BACK: a vertical run of the page render, `RESTORE_MIN_SPACES` .. `RESTORE_MAX_SPACES` tall, that holds line rows and ALSO ink beyond them
        (a bare line is no taller than its own rows: never given back), unless the canvas already holds ink beyond the line rows that stands as a beam by
        itself (a beam standing beside the line keeps the line out).
      * TAKEN OUT of the band ink: where the canvas run holds line rows the eraser left (a beam hung from a line, line and beam one run), those rows when
        what is left still stands as a beam; where it does not, the beam lies on the line and the run stays whole. The returned `ink` keeps those rows
        (a stem is read through them); only `band_ink` loses them."""
    ink = np.asarray(ink, dtype=bool)
    raw = np.asarray(raw, dtype=bool)
    if lines is None:
        lines = staff_line_rows(ink, raw, sp)
    if floor is None:
        floor = _page_beam_floor(ink, lines, sp)
    lo = max(2, int(round(RESTORE_MIN_SPACES * sp)))
    hi = max(lo + 1, int(round(RESTORE_MAX_SPACES * sp)))
    out = ink.copy()
    for x in np.flatnonzero((lines & raw & ~ink).any(axis=0)).tolist():
        cr, ci, cl = raw[:, x], ink[:, x], lines[:, x]
        for a, b in _runs(cr):
            if not (lo <= b - a <= hi):
                continue
            on_line = cl[a:b]
            if not on_line.any() or on_line.all():
                continue                                       # no line in it, or a bare line (nothing beyond its own rows)
            if any(e - s_ >= floor for s_, e in _runs(ci[a:b] & ~on_line)):
                continue                                       # a beam already stands beside the line: the line stays out
            out[a:b, x] |= cr[a:b]
    return out, line_out_where_not_needed(out, lines, floor / BEAM_STANDS_SHARE)


def line_out_where_not_needed(ink: np.ndarray, lines: np.ndarray, t_px: float) -> np.ndarray:
    """`ink` with the staff line's rows taken out of every column run where the beam beside them stands as one beam WITHOUT them -- the line counts in
    a beam's thickness only where the beam needs it (Sean 2026-12-11, asked "always" or "only where the beam would be too thin without it":
    *"Whichever gets us more right answers"*; ROADMAP 2.433 r2 measured it). Pure; `t_px` the page's single-beam thickness (px).
    The line is out only where ONE piece is left and it is one beam (`LINE_OUT_SHARE` .. `BEAM_ONE_MAX_BEAMS` of a beam: a beam that hangs from the
    line, or is hung under it); a beam thinner than that without the line keeps it (the beam needs it); a line with ink standing on both sides of it (a
    beam over a line over a head) lies inside the ink, and the run stays whole. Never a row outside the line's own rows."""
    band = ink.copy()
    ceil, floor_out = t_px * BEAM_ONE_MAX_BEAMS, t_px * LINE_OUT_SHARE
    for x in np.flatnonzero((lines & ink).any(axis=0)).tolist():
        co, cl = ink[:, x], lines[:, x]
        for a, b in _runs(co):
            seg = cl[a:b]
            if not seg.any():
                continue
            rest = [e - s_ for s_, e in _runs(~seg)]
            if 0 < sum(1 for r_ in rest if r_ >= LINE_SIDE_MIN_PX) <= LINE_SIDE_MAX_PIECES and any(floor_out <= r_ <= ceil for r_ in rest):
                band[a:b, x] &= ~seg
    return band


def prepare(ink: np.ndarray, sp: float, claimed: Optional[np.ndarray] = None, raw: Optional[np.ndarray] = None, t: Optional[float] = None,
            letters: Optional[np.ndarray] = None, slashes: Optional[np.ndarray] = None, line_rows: Optional[np.ndarray] = None,
            line_px: Optional[float] = None) -> Page:
    """The page's band ink. Pure. `ink` bool page px (True = ink, the staff-erased canvas); `claimed` bool, same shape, or None; `raw` the page render
    (bool), when given the beams the eraser thinned on staff lines are given back and the line a beam only touches is kept out (`restore_on_lines`);
    `t` the page's single-beam thickness (spaces), when known (`measure_page`): what stands as a beam is read against it."""
    from scipy import ndimage
    ink = np.asarray(ink, dtype=bool)
    src = ink
    lines = None
    floor = None
    if line_rows is not None:
        # ROADMAP 2.433 S2: `ink` is the raw page less the staff line's own claim (`from_raw`); the line's rows are the claim's (S1), measured at every x.
        # Nothing is given back and nothing is taken out: a beam lying along a line holds the overlapping rows, and they count in its own thickness
        # (Sean 2026-12-11: "any ink that overlaps belongs to both but is necesarry for the beam")
        lines = np.asarray(line_rows, dtype=bool)
        floor = _page_beam_floor(ink, lines, sp, t)
        cl = np.zeros_like(ink) if claimed is None else (np.asarray(claimed, dtype=bool) & ink)
        run = max(2, int(round(ROW_RUN_MIN_SPACES * sp)))
        src, whole = ink, None
        if only_where_needed_enabled():
            # r2 (Sean 2026-12-11: *"Whichever gets us more right answers"*): the overlapping rows stay both marks' (the beam's claim holds them, `whole`),
            # but count in the beam's THICKNESS only where the beam alone is thinner than one beam (`line_out_where_not_needed`)
            src = line_out_where_not_needed(ink, lines, floor / BEAM_STANDS_SHARE)
            whole = _row_runs_at_least(ink & ~cl, run)
        band = _row_runs_at_least(src & ~cl, run)
        labels, n = ndimage.label(band, structure=np.ones((3, 3), dtype=bool))
        return Page(ink=ink, band=band, claimed=cl, sp=float(sp), labels=labels.astype(np.int32), n_bands=int(n),
                    band_all=_row_runs_at_least(src, run) if cl.any() else None, raw=None if raw is None else np.asarray(raw, dtype=bool),
                    lines=lines, floor_px=floor, letters=None if letters is None else (np.asarray(letters, dtype=bool) & ink),
                    slashes=None if slashes is None else (np.asarray(slashes, dtype=bool) & cl), line_px=line_px, band_whole=whole)
    if raw is not None:
        raw = np.asarray(raw, dtype=bool)
        lines = staff_line_rows(ink, raw, sp)
        floor = _page_beam_floor(ink, lines, sp, t)
        ink, src = restore_on_lines(ink, raw, sp, lines, floor)
    cl = np.zeros_like(ink) if claimed is None else (np.asarray(claimed, dtype=bool) & ink)
    run = max(2, int(round(ROW_RUN_MIN_SPACES * sp)))
    band = _row_runs_at_least(src & ~cl, run)
    labels, n = ndimage.label(band, structure=np.ones((3, 3), dtype=bool))
    band_all = _row_runs_at_least(src, run) if cl.any() else None
    return Page(ink=ink, band=band, claimed=cl, sp=float(sp), labels=labels.astype(np.int32), n_bands=int(n), band_all=band_all,
                raw=raw, lines=lines, floor_px=floor, letters=None if letters is None else (np.asarray(letters, dtype=bool) & ink),
                slashes=None if slashes is None else (np.asarray(slashes, dtype=bool) & cl),
                line_px=staff_line_thickness(raw, lines) if raw is not None and lines is not None else None)


def from_raw(canvas_ink: np.ndarray, raw: np.ndarray, rows: np.ndarray, claim: np.ndarray, line_px: Optional[float],
             held: Sequence[Optional[np.ndarray]] = ()) -> Tuple[np.ndarray, List[Optional[np.ndarray]]]:
    """ROADMAP 2.433 S2: the page's ink for the beams, from the RAW page less the staff line's claim (S1). Pure.
    Inside the lines' own rows (and the claim's slack): the render's ink less the line-only ink the line claims -- a crossing mark's ink and a beam
    lying along a line stay whole, the overlapping rows with them. Everywhere else: the page canvas as before (a barline column the page map carved
    stays out). `held` (the earlier page-wide claims' masks: claimed, letters, slashes) take with them the line rows their mark shares in its own
    columns (the rows a crossing mark shares are that mark's). Returns (ink, held masks widened)."""
    from . import staff_line_claim as _SLC
    canvas_ink = np.asarray(canvas_ink, dtype=bool)
    raw = np.asarray(raw, dtype=bool)
    zone = _grow_rows(rows, _SLC.SLACK_PX)
    ink = (canvas_ink & ~zone) | (raw & zone & ~np.asarray(claim, dtype=bool))
    back = ink & ~canvas_ink                                   # the rows the eraser took that are not the line's alone
    reach = int(np.ceil(line_px or 0.0)) + _SLC.SLACK_PX + 1
    out: List[Optional[np.ndarray]] = []
    for m in held:
        if m is None:
            out.append(None)
            continue
        m = np.asarray(m, dtype=bool)
        out.append(m | (back & _grow_rows(m, reach)) if m.any() else m)
    return ink, out


def band_ink_runs(page: Page, label: int) -> List[List[int]]:
    """ROADMAP 2.433 S2: the ink a band holds, as row runs [[y, x0, x1), ...] (page px) -- the beam's claim."""
    from scipy import ndimage
    if page.slices is None:
        page.slices = ndimage.find_objects(page.labels)
    sl = page.slices[label - 1] if 0 < label <= len(page.slices) else None
    if sl is None:
        return []
    sub = page.labels[sl] == label
    if page.band_whole is not None and page.lines is not None:
        # r2: the beam's claim holds the line rows it overlaps (both marks'), though they were left out of its thickness
        reach = int(np.ceil(page.line_px or 0.0)) + 2
        h = page.labels.shape[0]
        y0, y1 = max(0, sl[0].start - reach), min(h, sl[0].stop + reach)
        sl = (slice(y0, y1), sl[1])
        own = page.labels[sl] == label
        sub = own | (page.band_whole[sl] & page.lines[sl] & _grow_rows(own, reach))
    out: List[List[int]] = []
    for i in range(sub.shape[0]):
        for a, b in _runs(sub[i]):
            out.append([int(sl[0].start + i), int(sl[1].start + a), int(sl[1].start + b)])
    return out


def beam_claim_mask(log: Any, p: int, shape: Tuple[int, int]) -> np.ndarray:
    """ROADMAP 2.433 S2: the ink the page's beams hold (the `Q.PAGE_BEAM_INK` band rows that hold their ink), for a later reader to ask. Pure on the rows."""
    from . import record as R
    from .record import Q, Scope
    out = np.zeros(shape, dtype=bool)
    for r in log.rows(Q.PAGE_BEAM_INK, R.page(p), scope=Scope.SELF_AND_DESCENDANTS):
        d = r.detail or {}
        if r.value != "band" or not d.get("holds"):
            continue
        for y, a, b in d.get("ink_runs") or ():
            if 0 <= y < shape[0]:
                out[y, max(0, a):min(shape[1], b)] = True
    return out


def _runs(col: np.ndarray) -> List[Tuple[int, int]]:
    """[(start, stop)) of True in a 1-D bool array."""
    if col.size == 0:
        return []
    d = np.diff(np.concatenate(([0], col.astype(np.int8), [0])))
    s = np.flatnonzero(d == 1)
    e = np.flatnonzero(d == -1)
    return list(zip(s.tolist(), e.tolist()))


# ───────────────────────────── one stem end ─────────────────────────────

def _walk(page: Page, cols: np.ndarray, y: int, step: int, cap: int, gap_max: int) -> int:
    """The last row with ink in `cols` (a column slice of the canvas) walking from `y` by `step`, across paper of at most `gap_max` rows."""
    h = cols.shape[0]
    last, gap = y, 0
    for k in range(1, cap + 1):
        yy = y + step * k
        if not (0 <= yy < h):
            break
        if cols[yy].any():
            last, gap = yy, 0
        else:
            gap += 1
            if gap > gap_max:
                break
    return last


def _band_beside(page: Page, x0: int, x1: int, y: int) -> bool:
    """Band ink stands beside the stem at row `y` (a beam the stem's end already meets)."""
    sp = page.sp
    a, b = max(0, int(round(x0 - WINDOW_FAR_SPACES * sp))), min(page.band.shape[1], int(round(x1 + WINDOW_FAR_SPACES * sp)) + 1)
    r0, r1 = max(0, y - 2), min(page.band.shape[0], y + 3)
    return bool(page.band[r0:r1, a:b].any())


def _through_lines(cols: np.ndarray, lines: np.ndarray, gap_max: int) -> np.ndarray:
    """The stem's columns with the staff-line rows it crosses read as stem: the eraser takes the line and a hair either side (a stem is cut there), so
    where ink runs on across a stretch of line rows (within a tip gap before it and after it) the stretch is the stem's own. A stem that ENDS at a line
    is not carried across it: nothing is read past the last ink."""
    here = lines.any(axis=1)
    if not here.any():
        return cols
    out = cols.copy()
    stem = cols.any(axis=1)
    n = stem.shape[0]
    for a, b in _runs(here):
        if stem[max(0, a - gap_max - 1):a].any() and stem[b:min(n, b + gap_max + 1)].any():
            out[a:b] = True
    return out


def _ink_run_at(row: np.ndarray, a: int, b: int) -> Optional[Tuple[int, int]]:
    """The extent [left, right] (inclusive) of the ink runs of `row` that touch columns a..b (inclusive); None where a..b holds no ink."""
    w = row.size
    a, b = max(0, a), min(w - 1, b)
    if b < a or not row[a:b + 1].any():
        return None
    xs = np.flatnonzero(row[a:b + 1]) + a
    lft, rgt = int(xs[0]), int(xs[-1])
    while lft > 0 and row[lft - 1]:
        lft -= 1
    while rgt < w - 1 and row[rgt + 1]:
        rgt += 1
    return lft, rgt


def _stem_line(page: Page, x0: int, x1: int, ya: int, yb: int) -> Optional[Tuple[int, int]]:
    """ROADMAP 2.407 r4: the stem's own left and right edges (page columns, inclusive), measured on its body (rows ya..yb, the stroke's columns x0..x1
    with a pixel of slack): the rows where the ink through the stroke is no wider than a stem (`OWN_BODY_MAX_WIDTH_SPACES`), off the staff lines, at
    the stem's own width; each edge their median (a stem is vertical: a fitted slope over a short body tilts the line off the stem). None where the
    body shows too few such rows. Pure."""
    sp = page.sp
    lo, hi = min(ya, yb), max(ya, yb)
    lo, hi = max(0, lo), min(page.ink.shape[0] - 1, hi)
    maxw = OWN_BODY_MAX_WIDTH_SPACES * sp
    ys, ls, rs = [], [], []
    for y in range(lo, hi + 1):
        if page.lines is not None and page.lines[y, max(0, x0 - 1):x1 + 2].any():
            continue
        run = _ink_run_at(page.ink[y], x0 - 1, x1 + 1)
        if run is None or run[1] - run[0] + 1 > maxw:
            continue
        ys.append(y)
        ls.append(run[0])
        rs.append(run[1])
    if len(ys) < max(3, int(round(OWN_BODY_MIN_SPACES * sp))):
        return None
    ys_a, ls_a, rs_a = np.array(ys, float), np.array(ls, float), np.array(rs, float)
    wd = rs_a - ls_a
    keep = np.abs(wd - np.median(wd)) <= 1.0                   # the stem's own width (a lump of a crossing mark is not)
    if keep.sum() < 3:
        return None
    return int(round(float(np.median(ls_a[keep])))), int(round(float(np.median(rs_a[keep]))))


def _band_at_stem(page: Page, a: int, b: int, y: int) -> List[int]:
    """ROADMAP 2.407 r4: the band pieces whose ink TOUCHES the stem's own columns a..b at row `y` (a pixel of slack each side): a band the stem meets,
    joined by ink -- never one that only stands near it (Sean 2026-11-18)."""
    if not (0 <= y < page.labels.shape[0]):
        return []
    lo, hi = max(0, a - OWN_EDGE_SLACK_PX - 1), min(page.labels.shape[1], b + OWN_EDGE_SLACK_PX + 2)
    return [int(v) for v in np.unique(page.labels[y, lo:hi]) if v > 0]


def _beam_at_stem(page: Page, a: int, b: int, y: int, inward: int) -> bool:
    """ROADMAP 2.407 r4: a BEAM meets the stem at row `y`: a band touching its own columns, with stems joined front and back (2.419)."""
    return any(stems_front_and_back(page, lab, inward) for lab in _band_at_stem(page, a, b, y))


def _own_end(page: Page, x0: int, x1: int, end_y: float, outward: int, length_px: float, old_tip: int) -> Optional[int]:
    """ROADMAP 2.407 r4 -- A STEM'S END IS FOUND ON THE STEM'S OWN INK. Pure. A stem is a straight vertical stroke of its own width; its end is where
    that stroke ends, and a beam it meets there, at the beam's edge, is its beam. Walking outward along the stem's own line from its body (its width and
    line measured there, `_stem_line`), the walk crosses a beam (a band with stems front and back beside it); past the beam's outer edge, ink that is
    wider than the stem or off its line (a letter's stroke run on from it, Litolff 13/1/1/8 and 13/1/8/8: the "ff" hung under the beam) is another
    mark's: the stem's end is that beam's outer edge. Returns that row, or None where the rule does not decide (no body to measure, no beam crossed,
    paper or the stem's own stroke past the beam, or the walk's tip `old_tip` already at or inside the beam) -- the walk's own tip then stands.
    NEVER: a stem's end taken from a letter's, a beam's or a head's ink running on from it; a stem end moved where nothing touches the stem past its
    beam (there the walk already ends at the beam's edge)."""
    sp = page.sp
    h, w = page.ink.shape
    if length_px is None or length_px < OWN_STROKE_MIN_SPACES * sp:
        return None
    inward = -outward
    y_mid = int(round(end_y + inward * length_px / 2.0))
    y_body = int(round(end_y + inward * OWN_BODY_SHORT_OF_END_SPACES * sp))
    line = _stem_line(page, x0, x1, y_mid, y_body)
    if line is None:
        return None
    a, b = line
    gap_max = max(1, int(round(TIP_GAP_SPACES * sp)))
    leaves_need = max(2, int(round(OWN_LEAVES_SPACES * sp)))
    last_beam: Optional[int] = None
    gap = leaves = 0
    # 2.407 r5: `recent` -- the beam whose outer edge the stem's own stroke has run on past by less than half a space (a tip standing a row or two out
    # past its beam: Litolff 2/0/1/5); `crossed` -- paper seen on the stem's own line since a beam: the stem has ended at that beam's edge
    recent: Optional[int] = None
    own_after = 0
    crossed = False
    stem_px = max(1, int(round(OWN_STEM_MIN_WIDTH_SPACES * sp)))    # a line narrower than a stem (a barline the canvas carved to a pixel) is not one
    y = y_mid                         # from the stem's body: the stroke's end may stand out past its beam, in the mark fused to it
    stop = old_tip + outward          # never past the walk's own tip

    def _edge() -> Optional[int]:
        e = last_beam if last_beam is not None else recent
        return e if e is not None and (old_tip - e) * outward > 0 else None

    while 0 <= y < h and y != stop:
        on_line = page.lines is not None and bool(page.lines[y, max(0, a - 1):b + 2].any())
        if crossed:
            # r5: PAST A BEAM A STEM CROSSES NO PAPER. Between the levels of its own stack the stem's stroke fills the gap; paper on its own line past a
            # beam is where it ended. Beyond that paper only the stem's own stroke going on (a break in the scan) is still the stem; any other ink --
            # a letter printed a hair off the beam (2/0/3/1 the "p", 2/0/1/5 the "ff"), or a letter fused into the beam's own band elsewhere
            # (13/1/4/5 the "p") -- is another mark's, and the stem's end is the beam's edge
            if not on_line:
                run = _ink_run_at(page.ink[y], a - OWN_EDGE_SLACK_PX, b + OWN_EDGE_SLACK_PX)
                if run is None:
                    gap += 1
                    if gap > gap_max:
                        return _edge()
                elif run[0] >= a - OWN_EDGE_SLACK_PX and run[1] <= b + OWN_EDGE_SLACK_PX:
                    last_beam, recent, crossed, gap, leaves = None, None, False, 0, 0      # the stem's own stroke goes on across the break
                else:
                    return _edge()
        elif _beam_at_stem(page, a, b, y, inward) or (last_beam is not None and leaves == 0 and _band_at_stem(page, a, b, y)):
            last_beam, gap, leaves, recent = y, 0, 0, None   # a beam the stem meets, or more band ink of its stack (a level, its ragged edge)
        elif on_line:
            pass                                         # the eraser took the line here (and a hair beside it): read through it
        else:
            run = _ink_run_at(page.ink[y], a, b)
            if run is None:
                gap += 1
                leaves = 0
                if OWN_NO_PAPER_PAST_THE_BEAM and (last_beam is not None or recent is not None) and b - a + 1 >= stem_px:
                    crossed = True                       # r5: paper on the stem's own line just past its beam
                elif gap > gap_max:
                    return None                         # paper: the stem ends here; the walk's tip stands
            else:
                gap = 0
                own = run[0] >= a - OWN_EDGE_SLACK_PX and run[1] <= b + OWN_EDGE_SLACK_PX
                if last_beam is not None:
                    if own:
                        # the stem's own stroke runs on past the band (the gap between two levels of its stack, or a band of another group it
                        # crosses): only ink leaving the stem AT the beam's edge is run on from it
                        last_beam, leaves, recent, own_after = None, 0, last_beam, 1
                    else:
                        leaves += 1
                        if leaves >= leaves_need:
                            # right at the beam's outer edge the ink leaves the stem's own width or line, row after row: another mark's. The end is
                            # the beam's edge -- only where the walk's tip stood out past it
                            return last_beam if (old_tip - last_beam) * outward > 0 else None
                elif recent is not None:
                    own_after += 1
                    if not own or own_after >= leaves_need:
                        recent = None                    # the stroke runs on (or something else meets it): no longer a tip just past its beam
        y += outward
    return None


def _tip(page: Page, x0: int, x1: int, end_y: float, outward: int) -> int:
    """The row of the stem's last ink outward of the stroke's end: the stem's own columns (a pixel of slack each side: the cell's frame and the page's
    differ by about one) followed across ink (paper of at most `TIP_GAP_SPACES`). A BARE tip -- no band beside it -- that stops a hair of paper short of
    a band standing right over it (Litolff prints stems so, 2.386) reaches that band: at most `HAIR_GAP_SPACES` of paper, and the band thick as a beam."""
    h, w = page.ink.shape
    y = min(max(int(round(end_y)), 0), h - 1)
    cols = page.ink[:, max(0, x0 - 1):min(w, x1 + 2)]
    if cols.shape[1] == 0:
        return y
    gap_max = max(1, int(round(TIP_GAP_SPACES * page.sp)))
    if page.lines is not None:
        cols = _through_lines(cols, page.lines[:, max(0, x0 - 1):min(w, x1 + 2)], gap_max)
    cap = int(round(TIP_WALK_MAX_SPACES * page.sp))
    # the stroke's end, brought back from the cell's frame, can stand a pixel or two out in the paper past the stem's last ink: start on the stem's own
    # ink (the nearest inked row inward, within a tip gap), so the walk never begins by crossing paper toward a mark beyond the tip
    if not cols[y].any():
        for k in range(1, gap_max + 2):
            yy = y - outward * k
            if 0 <= yy < h and cols[yy].any():
                y = yy
                break
    last = _walk(page, cols, y, outward, cap, gap_max)
    pad = max(1, int(round(HAIR_SIDE_SPACES * page.sp)))
    band_cols = page.band[:, max(0, x0 - pad):min(w, x1 + pad + 1)]
    hair = int(round(HAIR_GAP_SPACES * page.sp))
    # a stem that stops a hair of paper short of a band standing right over its own columns reaches that band, whether or not the band also runs on beside
    # the tip (a sloped beam passes beside a stem that stops short of it: Litolff 2/1/7/13, 3 px of paper): the tip is that band's outer edge
    lo_r, hi_r = max(0, last - 2), min(h, last + 3)
    if not band_cols[lo_r:hi_r].any():
        for k in range(1, hair + 1):
            yy = last + outward * k
            if not (0 <= yy < h):
                break
            if band_cols[yy].any():
                run = _walk(page, band_cols, yy, outward, cap, 0)
                if (abs(run - yy) + 1) / page.sp >= HAIR_BAND_SHARE * page.t:
                    return _walk(page, cols, run, outward, cap, gap_max)
                break
    # the tip is the outer edge of the beams the stem meets: once the walk has met band ink, it ends where the band ends and no further band follows
    # within a level's gap -- ink beyond the outer beam (a letter, a hairpin touching it) is another mark's, not the stem's
    seen, stack_gap = None, int(round(STACK_GAP_SPACES * page.sp))
    for k in range(0, abs(last - y) + 1):
        yy = y + outward * k
        if _band_beside(page, x0, x1, yy):
            if seen is not None and abs(yy - seen) > stack_gap + 1:
                break
            seen = yy
    if seen is not None:
        return seen
    return last


def band_stems(page: Page, label: int, inward: int) -> List[float]:
    """The stems band `label` joins: columns where ink runs on inward from the band's inner edge (across at most a hair of paper, `HAIR_GAP_SPACES`) for
    at least `STEM_FROM_BAND_SPACES`, grouped into stems (their x, page px). Joined by ink, never by box (Sean 2026-11-18). Cached on the page."""
    key = (label, inward)
    if key in page.stems_of:
        return page.stems_of[key]
    from scipy import ndimage
    if page.slices is None:
        page.slices = ndimage.find_objects(page.labels)
    sl = page.slices[label - 1] if 0 < label <= len(page.slices) else None
    xs: List[int] = []
    if sl is not None:
        sub = page.labels[sl] == label
        sp = page.sp
        hair, need = int(round(HAIR_GAP_SPACES * sp)), int(round(STEM_FROM_BAND_SPACES * sp))
        h, w = page.ink.shape
        for j in range(sub.shape[1]):
            rows = np.flatnonzero(sub[:, j])
            if rows.size == 0:
                continue
            x = sl[1].start + j
            y_in = sl[0].start + (int(rows.max()) if inward > 0 else int(rows.min()))
            if inward > 0:
                seg = page.ink[y_in + 1:min(h, y_in + 1 + hair + need + 2), max(0, x - 1):min(w, x + 2)].any(axis=1)
            else:
                seg = page.ink[max(0, y_in - hair - need - 2):y_in, max(0, x - 1):min(w, x + 2)].any(axis=1)[::-1]
            if seg.size == 0:
                continue
            first = np.flatnonzero(seg)
            if first.size == 0 or first[0] > hair:
                continue
            body = seg[first[0]:]
            ends = np.flatnonzero(~body)
            if (ends[0] if ends.size else body.size) >= need:
                xs.append(x)
    groups: List[List[int]] = []
    for x in xs:
        if groups and x - groups[-1][-1] <= 2:
            groups[-1].append(x)
        else:
            groups.append([x])
    out = [float(np.mean(g)) for g in groups]
    page.stems_of[key] = out
    return out


def stems_front_and_back(page: Page, label: int, inward: int) -> bool:
    """ROADMAP 2.419 (Sean 2026-12-10: *"beams are unique because they have stems attached to them at the edge of its unique thickness, both in the front
    and behind"*): band `label` has a stem joined by ink at its inner edge in at least two places `STEMS_APART_SPACES` apart. A flag or a head joins one."""
    if label <= 0:
        return False
    xs = band_stems(page, label, inward)
    return len(xs) >= 2 and (max(xs) - min(xs)) >= STEMS_APART_SPACES * page.sp


def _thicker_than_line(page: Page, x: int, y0: int, y1: int) -> Optional[float]:
    """ROADMAP 2.419: the thickness (spaces) a level must reach at column `x` to stand as a beam by being thicker than the staff line: halfway
    (`LINE_TO_BEAM_SHARE`) from the staff line's thickness -- measured LOCALLY, the eraser's line rows in this column near the stack (rows `y0`..`y1`,
    a space either side), else the page's bare-line thickness -- to the page's beam. None where the page has no line measure (no render)."""
    if page.lines is None or page.line_px is None or not (0 <= x < page.lines.shape[1]):
        return None
    sp = page.sp
    h = page.lines.shape[0]
    a, b = max(0, int(y0 - sp)), min(h, int(y1 + sp))
    near = [e - s for s, e in _runs(page.lines[a:b, x])]
    line = float(max(near)) if near else float(page.line_px)
    t_px = page.t * sp
    if t_px <= line:
        return None
    return (line + LINE_TO_BEAM_SHARE * (t_px - line)) / sp


def _column_stack(page: Page, x: int, tip: int, inward: int, band: Optional[np.ndarray] = None) -> List[Tuple[float, float, int]]:
    """The band runs of column `x` stacked from the tip inward: [(outer, inner, label)] in spaces from the tip (inward positive). Thin runs are skipped,
    never counted; the stack ends at paper wider than `STACK_GAP_SPACES`."""
    sp = page.sp
    h = page.band.shape[0]
    lo_d, hi_d = -FIRST_OUTER_SPACES, STACK_DEPTH_SPACES
    if inward > 0:
        y0, y1 = int(tip + lo_d * sp), int(tip + hi_d * sp) + 1
    else:
        y0, y1 = int(tip - hi_d * sp), int(tip - lo_d * sp) + 1
    y0, y1 = max(0, y0), min(h, y1)
    if y1 <= y0 or not (0 <= x < page.band.shape[1]):
        return []
    col = (page.band if band is None else band)[y0:y1, x]
    runs = []
    for a, b in _runs(col):
        ya, yb = y0 + a, y0 + b - 1            # inclusive rows
        if inward > 0:
            outer, inner = (ya - tip) / sp, (yb + 1 - tip) / sp
            lab = int(page.labels[ya, x])
        else:
            outer, inner = (tip - yb) / sp, (tip + 1 - ya) / sp
            lab = int(page.labels[yb, x])
        runs.append((outer, inner, lab))
    runs.sort()
    stack: List[Tuple[float, float, int]] = []
    min_level = LEVEL_MIN_SHARE * page.t
    beam_cut = _thicker_than_line(page, x, y0, y1)
    prev_inner = None
    for outer, inner, lab in runs:
        if inner - outer < min_level:
            # 2.419: thinner than the page's beam, but a beam all the same where it is plainly thicker than the staff line beside it and has stems
            # joined front and back (a beam lying on a line prints thinner: Litolff 16/0/6/2, 8 px with the line inside it); a staff line -- one the
            # eraser left whole, stems crossing it -- is never thicker than itself (Litolff p4 top line, 4 px)
            if beam_cut is None or inner - outer < beam_cut or not stems_front_and_back(page, lab, inward):
                continue
        if prev_inner is None:
            if outer > FIRST_INNER_SPACES or outer < -FIRST_OUTER_SPACES or inner <= 0:
                continue
            stack.append((outer, inner, lab))
            prev_inner = inner
        else:
            if outer - prev_inner > STACK_GAP_SPACES:
                break
            stack.append((outer, inner, lab))
            prev_inner = inner
    return stack


def levels_of(thickness: float, t: float, p: float, apart: int = 0) -> Tuple[int, int, float]:
    """(fewest, most, margin) beams a run `thickness` spaces thick holds. A run thinner than two beams is ONE beam (a lump on it is not a second
    beam: two beams cannot be thinner than twice one). A run as thick as n >= 2 beams -- n * p - (p - t), the paper between them lost -- is n beams
    only where its band shows those levels APART somewhere along its run (`apart`, the most levels seen with paper between them in one column of
    the band, `band_levels_apart`): a slab never seen apart is open between one beam and n (2.393: never a count from thickness alone). `margin`
    = tolerance - distance to the nearest n (signed)."""
    if thickness < 2 * t - LEVEL_TOL_SPACES:
        return 1, 1, round(2 * t - LEVEL_TOL_SPACES - thickness, 3)
    most = 1
    while (most + 1) * t - LEVEL_TOL_SPACES <= thickness and most < 4:
        most += 1
    best, dist = 1, None
    for n in range(1, 5):
        d = abs(thickness - (n * p - (p - t)))
        if dist is None or d < dist:
            best, dist = n, d
    margin = round(LEVEL_TOL_SPACES - float(dist), 3)
    if dist <= LEVEL_TOL_SPACES and best >= 2 and apart >= best:
        return best, best, margin
    return 1, max(most, best if dist <= LEVEL_TOL_SPACES else most), margin


def band_levels_apart(page: Page, label: int) -> int:
    """The most beam levels band `label` shows with paper between them in one column, over a stretch of at least `APART_MIN_SPACES`: each a beam's
    thickness (`LEVEL_MIN_SHARE` .. 1.5 of the page's beam), stacked a pitch apart (+-0.25 sp). 1 when it never splits. Cached on the page."""
    cache = page.apart
    if label in cache:
        return cache[label]
    from scipy import ndimage
    if page.slices is None:
        page.slices = ndimage.find_objects(page.labels)
    sl = page.slices[label - 1] if 0 < label <= len(page.slices) else None
    best = 1
    if sl is not None:
        sub = page.labels[sl] == label
        sp, t, p = page.sp, page.t, page.p
        counts: Dict[int, int] = {}
        for x in range(sub.shape[1]):
            rr = [(a / sp, b / sp) for a, b in _runs(sub[:, x]) if LEVEL_MIN_SHARE * t <= (b - a) / sp <= 1.5 * t]
            k = 1
            for (a0, _b0), (a1, _b1) in zip(rr, rr[1:]):
                if abs((a1 - a0) - p) <= 0.25:
                    k += 1
                else:
                    k = 1
                if k >= 2:
                    counts[k] = counts.get(k, 0) + 1
        need = max(3, int(round(APART_MIN_SPACES * sp)))
        for k in sorted(counts, reverse=True):
            if sum(v for kk, v in counts.items() if kk >= k) >= need:
                best = k
                break
    cache[label] = best
    return best


def _side(page: Page, xs: Sequence[int], tip: int, inward: int, stem_x: float = 0.0) -> Dict[str, Any]:
    """One side of the stem: the stacks of its window's columns, the levels they hold, and whether the stack's edges stay parallel. The OUTER level
    must be a beam that joins this stem to another (a beam runs between stems; a fractional beam is never the outer level): a band that joins only
    this stem and reaches no farther than a flag does is a flag, not a beam; a longer one-stem band leaves the side open."""
    cols = []
    for x in xs:
        st = _column_stack(page, x, tip, inward)
        cols.append(st)
    full = [c for c in cols if c]
    share = len(full) / float(len(cols)) if cols else 0.0
    out: Dict[str, Any] = {"columns": len(cols), "share": round(share, 2)}
    if not full or share < SIDE_NONE_SHARE:
        out.update(state="none", certain=0, possible=0)
        return out
    from collections import Counter as _C
    outer_label = _C(c[0][2] for c in full).most_common(1)[0][0]
    out["outer_band"] = int(outer_label)          # 2.423: the band the side's outer level stands on (asked whether it joins stems front and back)
    others = [x for x in band_stems(page, outer_label, inward) if abs(x - stem_x) > 0.5 * page.sp]
    out["outer_joins"] = len(others) + 1
    if not others:
        sl = page.slices[outer_label - 1] if page.slices is not None and 0 < outer_label <= len(page.slices) else None
        reach = (max(abs(sl[1].start - stem_x), abs(sl[1].stop - stem_x)) / page.sp) if sl is not None else 0.0
        out["reach"] = round(reach, 2)
        if reach <= FLAG_MAX_REACH_SPACES:
            out.update(state="none", certain=0, possible=0, why="one_stem_band")
            return out
        out["one_stem"] = True
    counts = []
    for st in full:
        lo = hi = 0
        for outer, inner, lab in st:
            th = inner - outer
            a, b, _m = levels_of(th, page.t, page.p, band_levels_apart(page, lab) if th >= 2 * page.t - LEVEL_TOL_SPACES else 1)
            lo += a
            hi += b
        counts.append((lo, hi))
    from collections import Counter
    (lo, hi), k = Counter(counts).most_common(1)[0]
    out.update(certain=lo, possible=hi, agree=round(k / float(len(full)), 2),
               outer=round(float(np.median([st[0][0] for st in full])), 3), inner=round(float(np.median([st[-1][1] for st in full])), 3),
               runs=[[round(o, 3), round(i, 3)] for o, i, _l in max(full, key=len)], bands=sorted({l for st in full for _o, _i, l in st}))
    fused = [(i, c) for i, c in enumerate(cols) if c and any(inn - out >= 2 * page.t - LEVEL_TOL_SPACES for out, inn, _l in c)]
    if hi >= 2 and len(fused) >= 3:
        # how much a fused run's thickness changes across the window (recorded, decides nothing: tried as a wedge refusal and dropped -- on the controls
        # Sean's slab L12 drifts 0.03 sp, his fused sixteenths 0.07-0.08, so the cut had no judged mark on its refusing side; the slab is held open by
        # `band_levels_apart` instead)
        xo = np.array([i for i, _c in fused], dtype=float)
        span = np.array([max(inn - out for out, inn, _l in c) for _i, c in fused])
        out["drift"] = round(float(np.polyfit(xo, span, 1)[0] * max(1, len(cols) - 1)), 3)
    if share < SIDE_FULL_SHARE or out.get("one_stem"):
        out.update(state="doubt", certain=0, why=out.get("why") or ("band_joins_one_stem" if out.get("one_stem") else "doubt"))
    else:
        out["state"] = "read" if out["certain"] == out["possible"] else "open"
    return out


def _beam_short_of_end(page: Page, x0: float, x1: float, tip: int, inward: int, length_px: float, left: Sequence[int], right: Sequence[int]
                       ) -> Optional[Tuple[int, Dict[str, Any], Dict[str, Any]]]:
    """ROADMAP 2.419: walking inward from `tip` along the stem (at most `INTO_A_MARK_SPACES`, never past the stroke's middle), the first band beside the
    stem that is a BEAM by Sean's witnesses -- beam-thick (`_column_stack`) and joining this stem and another (stems front and back: the side's outer
    band joins two stems) -- gives the tip: its outer edge. (tip, L, R) or None. A band that joins only this stem (a head, a flag, a letter's stroke)
    is passed by."""
    sp = page.sp
    reach = int(min(INTO_A_MARK_SPACES * sp, 0.5 * length_px))
    a, b = max(0, int(round(x0 - WINDOW_FAR_SPACES * sp))), min(page.band.shape[1], int(round(x1 + WINDOW_FAR_SPACES * sp)) + 1)
    for k in range(1, reach + 1):
        yy = tip + inward * k
        if not (0 <= yy < page.band.shape[0]):
            return None
        # the first row, inward, where a band piece WITH STEMS FRONT AND BACK stands beside the stem is that beam's outer edge (a scrap of a letter
        # or a head beside the stem is passed by: it joins no stem or one)
        labs = {int(v) for v in np.unique(page.labels[yy, a:b]) if v > 0}
        if not any(stems_front_and_back(page, lab, inward) for lab in labs):
            continue
        L = _side(page, left, yy, inward, (x0 + x1) / 2.0)
        R = _side(page, right, yy, inward, (x0 + x1) / 2.0)
        # ... and only a beam plainly there: a side that reads at least one beam on it (a doubtful scrap 1-2 sp inward is no tip)
        if any(s["state"] in ("read", "open") and int(s.get("certain") or 0) >= 1 and int(s.get("outer_joins") or 0) >= 2 and not s.get("one_stem")
               for s in (L, R)):
            for s in (L, R):
                s["short_of_end"] = round(k / sp, 3)
            return yy, L, R
        return None
    return None


def _band_box(page: Page, lab: int):
    """The page-px slice pair of band component `lab` (`page.labels`), found once per page."""
    if page.band_boxes is None:
        from scipy import ndimage
        page.band_boxes = ndimage.find_objects(page.labels, max_label=page.n_bands)
    return page.band_boxes[lab - 1]


def _slash_joins_nothing(page: Page, y0: int, y1: int, xs0: int, xs1: int) -> Optional[np.ndarray]:
    """ROADMAP 2.407 r6 (flag `OMR_TREMOLO_SLASH_IS_NOT_A_BEAM`): the tremolo-slash ink in the tip window [y0:y1, xs0:xs1] that is known NOT to be a beam,
    as a window-local mask; None where the rule is off or no slash ink stands there. A slash crosses one stem and joins no other (2.71): the claim the
    slash finder filed already says so. On the ink: a slash whose claimed ink touches band ink reaching beyond the slash's own edge (a beam running on
    from it) is NOT taken out -- a beam with a slash on it keeps its beam, and a beam piece the finder claimed by mistake stays "cannot tell" (rule 8).
    Band ink lying wholly on the slashes' own rim (`SLASH_RIM_SPACES`: the row the claim's mask missed) is the slash's, and joins nothing. Pure (fills the
    page's band-box cache)."""
    if page.slashes is None or not slash_rule_enabled():
        return None
    sl = page.slashes[y0:y1, xs0:xs1]
    if not sl.any():
        return None
    from scipy import ndimage
    rim = max(1, int(round(SLASH_RIM_SPACES * page.sp))) if SLASH_RIM_SPACES > 0 else 0
    pad = max(2, int(round(0.5 * page.sp)))
    H, W = page.band.shape
    ya, yb, xa, xb = max(0, y0 - pad), min(H, y1 + pad), max(0, xs0 - pad), min(W, xs1 + pad)
    big = page.slashes[ya:yb, xa:xb]
    lab, n = ndimage.label(big, structure=np.ones((3, 3), dtype=bool))
    blab = page.labels[ya:yb, xa:xb]
    free = np.zeros_like(big)
    # the slashes' own rim: one slash's edge row may touch the next piece of slash ink (two slashes stacked, or one slash cut in two by the stem)
    reach = ndimage.binary_dilation(big, structure=np.ones((3, 3), dtype=bool), iterations=rim) if rim else big
    for k in range(1, n + 1):
        comp = lab == k
        if not (comp[y0 - ya:y1 - ya, xs0 - xa:xs1 - xa]).any():
            continue
        near = ndimage.binary_dilation(comp, structure=np.ones((3, 3), dtype=bool))
        touching = [int(v) for v in np.unique(blab[near]) if v]
        joins = False
        for b in touching:
            by, bx = _band_box(page, b)
            # the band component must lie wholly inside this window and on the slash's own rim; else it is band ink of its own (a beam running on)
            if by.start < ya or by.stop > yb or bx.start < xa or bx.stop > xb:
                joins = True
                break
            if ((blab == b) & ~reach).any():
                joins = True
                break
        if not joins:
            free |= comp
    return free[y0 - ya:y1 - ya, xs0 - xa:xs1 - xa]


def _at_a_head(page: Page, x0: float, x1: float, tip: int) -> bool:
    """ROADMAP 2.423: a notehead box (`page.head_boxes`, the detector's: where to look) stands at this stem end -- within `JOINS_HEAD_PAD_SPACES` of the
    tip row and of the end's window columns. Such an end may be the stem's FOOT (a chord's heads, a head the side was not read for), so its reading is
    left as it was. True where the page carries no head boxes (nothing to tell a tip from a foot by: never decide)."""
    if page.head_boxes is None:
        return True
    pad = JOINS_HEAD_PAD_SPACES * page.sp
    xa, xb = x0 - WINDOW_FAR_SPACES * page.sp, x1 + WINDOW_FAR_SPACES * page.sp
    return any(b[0] - pad <= xb and b[2] + pad >= xa and b[1] - pad <= tip <= b[3] + pad for b in page.head_boxes)


def _not_a_beam(page: Page, x0: float, x1: float, tip: int, inward: int, length_px: Optional[float], sides: Sequence[Dict[str, Any]]
                ) -> List[Dict[str, Any]]:
    """ROADMAP 2.423 (flag `OMR_BEAM_JOINS_STEMS`): A BEAM JOINS STEMS. Each side whose outer level stands on a band joined by ink to no second stem
    front and back (`stems_front_and_back`: 2.419's witness, Sean 2026-12-10) is not a beam -- a dynamic's letter, a slur crossing the tip, a staff
    line -- and is set to none in place (state "none", why "not_a_beam"). Returns what each such side read before (empty: nothing changed). Never at an
    end standing at a notehead (`_at_a_head`: it may be the stem's foot), never on a stroke shorter than `OWN_STROKE_MIN_SPACES` (too short to tell its
    tip from its foot), never where the rule is off."""
    if not joins_rule_enabled() or not sides or not length_px or length_px < OWN_STROKE_MIN_SPACES * page.sp:
        return []
    if _at_a_head(page, x0, x1, tip):
        return []
    out = []
    for s in sides:
        lab = int(s.get("outer_band") or 0)
        if lab <= 0 or stems_front_and_back(page, lab, inward):
            continue
        out.append({k: s.get(k) for k in ("state", "certain", "possible", "why", "outer_band", "outer_joins", "reach")})
        s.update(state="none", certain=0, possible=0, why="not_a_beam")
    return out


def read_end(page: Page, x0: float, x1: float, end_y: float, end: str, length_px: Optional[float] = None) -> Dict[str, Any]:
    """The beams one stem END carries, read off the band ink. Pure. `x0`, `x1`: the stem's ink edges (page px) near this end; `end_y`: the stroke's end row;
    `end`: "top" (the tip is the top end: stem up) or "bottom"; `length_px`: the stroke's length (2.419: how far inward its beam may stand short of its
    end; None: not looked for). Returns {"state": read | narrowed, "certain", "possible", "why", "tip_y", "L", "R"}."""
    sp = page.sp
    outward = -1 if end == "top" else 1
    inward = -outward
    xa, xb = int(np.floor(x0)), int(np.ceil(x1))
    tip = _tip(page, xa, xb, end_y, outward)
    own = _own_end(page, xa, xb, end_y, outward, length_px, tip) if length_px else None
    if own is not None:
        tip = own                      # 2.407 r4: the stem's own stroke ends at its beam's edge; the ink run on past it is another mark's
    n0, n1 = WINDOW_NEAR_SPACES * sp, WINDOW_FAR_SPACES * sp
    left = list(range(int(round(x0 - n1)), int(round(x0 - n0)) + 1))
    right = list(range(int(round(x1 + n0)), int(round(x1 + n1)) + 1))
    L = _side(page, left, tip, inward, (x0 + x1) / 2.0)
    R = _side(page, right, tip, inward, (x0 + x1) / 2.0)
    sides = [s for s in (L, R) if s["state"] != "none"]
    if not sides and length_px:
        # 2.419: no beam at the stroke's end; a stem ends at its beam's outer edge, so where the stroke ran on past a beam into a mark touching it
        # (a dynamic printed under the beam), that beam's edge is the tip
        got = _beam_short_of_end(page, x0, x1, tip, inward, length_px, left, right)
        if got is not None:
            tip, L, R = got
            sides = [s for s in (L, R) if s["state"] != "none"]
    not_beams = _not_a_beam(page, x0, x1, tip, inward, length_px, sides)
    if not_beams:
        sides = [s for s in sides if s.get("why") != "not_a_beam"]
    res: Dict[str, Any] = {"tip_y": tip, "tip_walk_sp": round(abs(tip - end_y) / sp, 3), "L": L, "R": R}
    if not_beams:
        res["not_a_beam"] = not_beams          # 2.423: what the side(s) read before their band was found to join no stems front and back
    if L.get("short_of_end") or R.get("short_of_end"):
        res["short_of_end_sp"] = (L.get("short_of_end") or R.get("short_of_end"))
    if own is not None:
        res["own_end_sp"] = round(abs(own - end_y) / sp, 3)       # 2.407 r4: the stroke ran this far past the stem's own end (into a mark touching it)
    if not sides:
        # no band at the tip on either side: a clean tip carries no beam; claimed ink at the tip may hide one (rule 8: never "none" from what we cannot see)
        y0, y1 = (tip - int(0.3 * sp), tip + int(1.0 * sp)) if inward > 0 else (tip - int(1.0 * sp), tip + int(0.3 * sp))
        y0, y1 = max(0, y0), min(page.ink.shape[0], y1 + 1)
        xs0, xs1 = max(0, int(round(x0 - n1))), min(page.ink.shape[1], int(round(x1 + n1)) + 1)
        # a letter is not a beam: ink held by a dynamic's or word's letters never counts as possible beam ink; ink held by a claim of unknown or beam-like
        # kind still does (rule 8)
        other = page.claimed if page.letters is None else (page.claimed & ~page.letters)
        other = other[y0:y1, xs0:xs1]
        slash_free = _slash_joins_nothing(page, y0, y1, xs0, xs1)
        if slash_free is not None:
            # 2.407 r6: a tremolo slash is not a beam (2.71): the slash's ink, crossing this one stem and touching no band, never counts as possible beam ink
            other = other & ~slash_free
            res["slash_at_tip"] = "not_a_beam" if slash_free.any() else "touches_a_band"
        held = bool(other.any())
        if held and page.band_all is not None:
            # the claimed ink stands where a beam would: only if, read as band ink, it stacks at the tip as a beam does (a slur or a letter that
            # merely touches the stem is that mark's, and the tip is clean: 2.367's rule, here on the ink)
            def _share(xs: Sequence[int]) -> float:
                return (sum(1 for x in xs if _column_stack(page, x, tip, inward, band=page.band_all)) / float(len(xs))) if xs else 0.0
            held = max(_share(left), _share(right)) >= SIDE_FULL_SHARE
        if held:
            res.update(state="narrowed", certain=0, possible=1, why="claimed_ink_at_tip")
        else:
            res.update(state="read", certain=0, possible=0, why="no_band_at_tip")
        return res
    certain = max(int(s["certain"]) for s in sides)
    possible = max(int(s["possible"]) for s in sides)
    whys = sorted({str(s.get("why") or s["state"]) for s in sides if s["state"] != "read" or s.get("why")})
    res.update(state="read" if certain == possible else "narrowed", certain=certain, possible=possible, why=",".join(whys))
    return res


# ───────────────────────────── the page measure ─────────────────────────────

def measure_page(page: Page, ends: Sequence[Tuple[float, float, float, str]]) -> Dict[str, Any]:
    """The page's own beam thickness and level pitch, read off the stacks at the stem ends given: the thickness from runs that stand alone (paper on both
    sides) and are thinner than a double, the pitch from two runs stacked with paper between (outer edge to outer edge). Sets `page.t` / `page.p` where
    there are enough columns; the convention stands otherwise (and says so)."""
    sp = page.sp
    singles: List[float] = []
    pitches: List[float] = []
    n0, n1 = WINDOW_NEAR_SPACES * sp, WINDOW_FAR_SPACES * sp
    for x0, x1, end_y, end in ends:
        outward = -1 if end == "top" else 1
        tip = _tip(page, int(np.floor(x0)), int(np.ceil(x1)), end_y, outward)
        for x in list(range(int(round(x0 - n1)), int(round(x0 - n0)) + 1)) + list(range(int(round(x1 + n0)), int(round(x1 + n1)) + 1)):
            st = _column_stack(page, x, tip, -outward)
            for k, (o, i, _l) in enumerate(st):
                th = i - o
                if th < 0.85:
                    singles.append(th)
                if k + 1 < len(st):
                    o2, i2, _l2 = st[k + 1]
                    if th < 0.8 and (i2 - o2) < 0.8:
                        pitches.append(o2 - o)
    out: Dict[str, Any] = {"single_columns": len(singles), "pitch_columns": len(pitches)}
    if len(singles) >= MEASURE_MIN_COLUMNS:
        page.t = round(float(np.median(singles)), 3)
        out["t"] = page.t
        out["t_how"] = "measured"
    else:
        out["t_how"] = "convention"
    if len(pitches) >= MEASURE_MIN_COLUMNS // 2:
        page.p = round(float(np.median(pitches)), 3)
        out["p_how"] = "measured"
    else:
        page.p = round(page.t + (CONVENTION_PITCH_SPACES - CONVENTION_THICKNESS_SPACES), 3)
        out["p_how"] = "convention_gap"
    out["p"] = page.p
    out["t"] = page.t
    page.measured = out
    page.apart.clear()                 # the bands' levels-apart are measured against t and p
    return out


# ───────────────────────────── GATHER: the page, as rows ─────────────────────────────

#: owners whose claimed ink this reader does NOT set aside: the head / stem / beam / flag claims stand after the beams in the claim order (a beam is
#: a page-wide mark read before the heads; CLAUDE §3), so their ink is still the beam's to read here
NOT_BEFORE_THE_BEAM = ("head", "stem", "beam", "flag")
#: owners whose page-wide claim may hold its ink by AREA only (no page strokes named): their letters' ink is read off the area (`letters_in_areas`)
WORD_OWNERS = ("word",)


def _claimed_mask(log: Any, sub: Any, page_map: Any, shape: Tuple[int, int]) -> Tuple[np.ndarray, Dict[str, int], List[Sequence[float]], np.ndarray, np.ndarray]:
    """Every page stroke an earlier page-wide claim names (`Q.CLAIMED_AREA` detail `page_strokes`), as page pixels: the stroke's own mask (the page map's
    reduced frame) brought back to page px. Owners in `NOT_BEFORE_THE_BEAM` are left out. A word claim that names no strokes gives its AREA (page px),
    read by `letters_in_areas`. Returns (mask, {owner: strokes}, word areas, letters' ink, tremolo slashes' ink (2.407 r6))."""
    from .record import Q, Scope
    out = np.zeros(shape, dtype=bool)
    letters = np.zeros(shape, dtype=bool)          # the ink of claims whose kind is known to be letters (`WORD_OWNERS`): a letter is not a beam
    slashes = np.zeros(shape, dtype=bool)          # 2.407 r6: the ink of tremolo-slash claims (`SLASH_OWNERS`): a slash is not a beam
    by_owner: Dict[str, int] = {}
    seen = set()
    scale = float(getattr(page_map, "scale", 1.0) or 1.0)
    masks = getattr(page_map, "masks", None) or []
    words: List[Sequence[float]] = []
    for r in log.rows(Q.CLAIMED_AREA, sub, scope=Scope.SELF_AND_DESCENDANTS):
        d = r.detail or {}
        owner = str(d.get("owner") or "?")
        oi = d.get("own_ink")
        named = [int(x[0] if isinstance(x, (list, tuple)) else x) for x in (oi.get("page_strokes") or ())] \
            if isinstance(oi, dict) and oi.get("how") == "letters_by_ink" else None
        if owner in WORD_OWNERS and named is not None and not d.get("page_strokes"):
            # ROADMAP 2.402 r8: a word that NAMES its letters (`detail.own_ink`, 2.378 stage 5) holds exactly those strokes: a letter is not a beam, even where a stem
            # runs into it (never the area's row runs: a letter whose row runs on past the area's edge was dropped there, and the stem touching it was read as a beam)
            by_owner[owner + ":named"] = by_owner.get(owner + ":named", 0) + 1
            d = dict(d, page_strokes=named)
        elif owner in WORD_OWNERS and d.get("unit") == "area" and getattr(r, "frame", "") == "page" \
                and isinstance(r.value, (list, tuple)) and len(r.value) == 4 and not d.get("page_strokes"):
            runs = d.get("letter_ink_runs")
            if runs is not None:               # ROADMAP 2.407 r2: the word claim holds its letters by ink and saved them: read the claim's own ink
                # r3: that ink is LETTERS (a letter is not a beam: never "claimed ink at the tip"); r2 read the runs as ink of no known kind
                for y, xa, xb in runs:
                    if 0 <= y < shape[0]:
                        out[y, max(0, xa):min(shape[1], xb)] = True
                        letters[y, max(0, xa):min(shape[1], xb)] = True
                by_owner[owner + ":ink"] = by_owner.get(owner + ":ink", 0) + 1
                continue
            words.append([float(v) for v in r.value])
            wb = d.get("word_box")
            if isinstance(wb, (list, tuple)) and len(wb) == 4:
                # ROADMAP 2.402 r8: a spelled dynamic's claim area can be CUT where another mark stood (`marks_left_out`: Litolff 2/1/5/9, the "f" printed under a line,
                # its claim starts below the line and the letter's top stands above it); the letters stand in the whole word box, so their ink is read there too
                # (row runs wholly inside it only: a beam that runs on past the box is never a letter)
                words.append([float(v) for v in wb])
            by_owner[owner + ":area"] = by_owner.get(owner + ":area", 0) + 1
            continue
        if owner in NOT_BEFORE_THE_BEAM or not d.get("page_strokes"):
            continue
        for o in d.get("page_strokes") or ():
            try:
                o = int(o[0]) if isinstance(o, (list, tuple)) else int(o)
            except (TypeError, ValueError, IndexError):
                continue
            if o in seen or not (0 <= o < len(masks)):
                continue
            seen.add(o)
            by_owner[owner] = by_owner.get(owner, 0) + 1
            m, x0, y0 = masks[o]
            h, w = m.shape
            py0, py1 = max(0, int(np.floor(y0 / scale))), min(shape[0], int(np.ceil((y0 + h) / scale)))
            px0, px1 = max(0, int(np.floor(x0 / scale))), min(shape[1], int(np.ceil((x0 + w) / scale)))
            if py1 <= py0 or px1 <= px0:
                continue
            yy = np.clip(((np.arange(py0, py1) + 0.5) * scale - y0).astype(int), 0, h - 1)
            xx = np.clip(((np.arange(px0, px1) + 0.5) * scale - x0).astype(int), 0, w - 1)
            got = m[np.ix_(yy, xx)].astype(bool)
            out[py0:py1, px0:px1] |= got
            if owner in WORD_OWNERS:
                letters[py0:py1, px0:px1] |= got
            if owner in SLASH_OWNERS:
                slashes[py0:py1, px0:px1] |= got
    return out, by_owner, words, letters, slashes


def letters_in_areas(ink: np.ndarray, areas: Sequence[Sequence[float]]) -> np.ndarray:
    """The ink of the words and dynamic letters a page-wide word claim holds by its AREA (no page strokes named): inside the area, the ink of every row
    run that lies wholly inside it. A box is where to look; a beam or a slur running through the area runs on past its edge, so its rows are not the
    letters' (Sean 2026-11-18: claim only the ink). A dynamic's claim that saved its own letter ink (`letter_ink_runs`, ROADMAP 2.407 r2) is read from
    those runs instead (`_claimed_mask`). Pure.
    (2.419 tried and dropped: giving a sloped beam's edge rows back from the area -- Litolff 2/1/9/5 -- by the band piece that runs on past the edge; the
    "ff" touching a beam is the same piece, so its letter ink came back as beam ink and a stem ending inside the "f" read the letter as the beam.)"""
    out = np.zeros(ink.shape, dtype=bool)
    h, w = ink.shape
    for a in areas:
        x0, y0, x1, y1 = (int(round(v)) for v in a)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
        if x1 - x0 < 2 or y1 - y0 < 1:
            continue
        lo, hi = max(0, x0 - 1), min(w, x1 + 1)
        for y in range(y0, y1):
            row = ink[y, lo:hi]
            for a_, b_ in _runs(row):
                if (a_ == 0 and x0 > 0) or (b_ == row.size and x1 < w):
                    continue                     # the run runs on past the area's edge: not a letter's
                out[y, lo + a_:lo + b_] = True
    return out & ink


def head_boxes(log: Any, sub: Any) -> List[List[float]]:
    """ROADMAP 2.423: every notehead box the detector drew on the page (`Q.GLYPH_BOX`, category notehead), page px [x0, y0, x1, y1] -- where to look
    for a stem's foot (`_at_a_head`); a box is never read as ink here."""
    from .record import Q, Scope
    out: List[List[float]] = []
    for r in log.rows(Q.GLYPH_BOX, sub, scope=Scope.SELF_AND_DESCENDANTS):
        d = r.detail or {}
        b = d.get("bbox_page_px")
        if d.get("category") == "notehead" and isinstance(b, (list, tuple)) and len(b) == 4:
            out.append([float(v) for v in b])
    return out


def _compact(r: Dict[str, Any]) -> Dict[str, Any]:
    def side(s: Dict[str, Any]) -> Dict[str, Any]:
        return {k: s[k] for k in ("state", "certain", "possible", "share", "runs", "bands", "why", "drift") if k in s}
    out = {"state": r["state"], "certain": r["certain"], "possible": r["possible"], "why": r.get("why") or "", "tip_y": int(r["tip_y"]),
           "tip_walk_sp": r["tip_walk_sp"], "L": side(r["L"]), "R": side(r["R"])}
    if r.get("short_of_end_sp"):
        out["short_of_end_sp"] = r["short_of_end_sp"]          # 2.419: the stroke ran this far past its beam (into a mark touching it)
    if r.get("own_end_sp") is not None:
        out["own_end_sp"] = r["own_end_sp"]                    # 2.407 r4: the stem's own stroke ended this far short of the stroke's end, at its beam
    if r.get("slash_at_tip"):
        out["slash_at_tip"] = r["slash_at_tip"]                # 2.407 r6: a tremolo slash's ink stood at the tip (not_a_beam | touches_a_band)
    if r.get("not_a_beam"):
        out["not_a_beam"] = r["not_a_beam"]                    # 2.423: what a side read before its band was found to join no stems front and back
    return out


def stem_ends(log: Any, cells: Sequence[Any], local: Dict[int, Tuple[int, int]]) -> List[Tuple[Any, Tuple[float, float, float, float]]]:
    """Every vertical `Q.STROKE` row of every cell long enough to be a stem, with its ink edges and its two end rows in PAGE px
    ((x0, x1, top_y, bottom_y): the cell's canonical px brought back by the cell's page rectangle and upscale)."""
    from . import record as R
    from .record import Q, Scope
    out: List[Tuple[Any, Tuple[float, float, float, float]]] = []
    for c in cells:
        key = local.get(c.staff_index)
        rect, up = getattr(c, "bbox_page_px", None), getattr(c, "upscale_factor", None)
        if key is None or not rect or not up:
            continue
        csub = R.cell(c.page_index, key[0], key[1], c.measure_index)
        for r in log.rows(Q.STROKE, csub, scope=Scope.SELF_AND_DESCENDANTS):
            d = r.detail or {}
            if str(r.value) != "vertical" or float(d.get("length_spaces") or 0.0) < STEM_MIN_SPACES:
                continue
            b = d.get("stroke_box")
            if not b or len(b) < 4:
                continue
            e = d.get("ends") or ()
            ytop, ybot = (min(e[1], e[3]), max(e[1], e[3])) if len(e) >= 4 else (b[1], b[1] + b[3])
            out.append((r, (rect[0] + float(b[0]) / up, rect[0] + (float(b[0]) + float(b[2])) / up,
                            rect[1] + float(ytop) / up, rect[1] + float(ybot) / up)))
    return out


def gather_beam_ink(log: Any, pws: Any, cells: Sequence[Any], local: Dict[int, Tuple[int, int]], page_map: Any, *,
                    progress: bool = False) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.402 (flag `OMR_BEAMS_READ_ON_THE_PAGE`, built OFF), STAGED GATHER, once per page on the page-wide pass AFTER every page-wide claim it sets
    aside and after the cell stroke maps (it reads their `Q.STROKE` rows for the stems' ends). Files `Q.PAGE_BEAM_INK` (each band a stem end counts, and
    a `census`) and `Q.BEAM_INK_AT_STEM` (per vertical `Q.STROKE` row long enough to be a stem, on its own glyph subject: {"top": reading, "bottom":
    reading}). Decides nothing. Returns the census."""
    if not enabled():
        return None
    from . import record as R
    from .record import Q, READERS, ABSTAIN
    from .gather import FRAME_PAGE
    t0 = time.time()
    p = int(getattr(pws.page, "page_index", 0))
    sub = R.page(p)
    asm = getattr(page_map, "assembly", None) if page_map is not None else None
    canvas = getattr(asm, "canvas", None)
    if canvas is None:
        log.abstain(sub, Q.PAGE_BEAM_INK, reader=READERS.PAGE_BEAM_INK, frame=FRAME_PAGE, reason=ABSTAIN.NO_MASK, note="no page canvas (page map off)")
        return None
    ink = canvas == 0
    claimed, by_owner, word_areas, letters, slashes = _claimed_mask(log, sub, page_map, ink.shape)
    if word_areas:
        la = letters_in_areas(ink, word_areas)
        claimed |= la
        letters |= la
    binary = getattr(getattr(pws, "page", None), "binary", None)
    raw = (binary == 0) if binary is not None and getattr(binary, "shape", None) == ink.shape else None
    ends = stem_ends(log, cells, local)
    both = [(x0, x1, yt, "top") for _r, (x0, x1, yt, _yb) in ends] + [(x0, x1, yb, "bottom") for _r, (x0, x1, _yt, yb) in ends]
    s2 = from_raw_enabled() and raw is not None
    s2_lines = None
    if s2:
        # ROADMAP 2.433 S2: the staff line's own claim (S1) is asked; the band ink is the raw page less it (`from_raw`), the line's rows are the claim's
        from . import staff_line_claim as _SLC
        s2_lines = _SLC.page_lines(log, p)
        s2 = bool(s2_lines)
    if s2:
        rows_m, claim_m = _SLC.masks(s2_lines, raw)
        lpx = _SLC.thickness_px(s2_lines)
        ink, (claimed, letters, slashes) = from_raw(ink, raw, rows_m, claim_m, lpx, (claimed, letters, slashes))
        page = prepare(ink, float(page_map.sp), claimed, letters=letters, slashes=slashes, line_rows=rows_m, line_px=lpx)
        t0 = measure_page(page, both).get("t") if both else None
        page = prepare(ink, float(page_map.sp), claimed, raw=raw, t=t0, letters=letters, slashes=slashes, line_rows=rows_m, line_px=lpx)
    else:
        page = prepare(ink, float(page_map.sp), claimed, letters=letters, slashes=slashes)
    if raw is not None and not s2:
        # round 5: what stands as a beam on this page is read against the page's own beam thickness, measured first on the canvas as it stands; the render
        # then gives back the beams the eraser thinned on a line and keeps a line a beam only touches out of the band (`restore_on_lines`)
        t0 = measure_page(page, both).get("t") if both else None
        page = prepare(ink, float(page_map.sp), claimed, raw=raw, t=t0, letters=letters, slashes=slashes)
    meas = measure_page(page, both)
    if joins_rule_enabled():
        page.head_boxes = head_boxes(log, sub)
    cache: Dict[Tuple[int, int, int, str], Dict[str, Any]] = {}
    bands: Dict[int, List[List[str]]] = {}
    states: Dict[str, int] = {}
    for r, (x0, x1, yt, yb) in ends:
        val = {}
        for end, y in (("top", yt), ("bottom", yb)):
            k = (int(round(x0)), int(round(x1)), int(round(y)), end)
            got = cache.get(k)
            if got is None:
                got = _compact(read_end(page, x0, x1, y, end, length_px=yb - yt))
                cache[k] = got
            val[end] = got
            tag = "%s:%s:%s-%s" % (end, got["state"], got["certain"], got["possible"])
            states[tag] = states.get(tag, 0) + 1
            if got["possible"]:
                for sd in ("L", "R"):
                    for lab in got[sd].get("bands") or ():
                        bands.setdefault(int(lab), []).append([r.id, end])
        log.observe(r.subject, Q.BEAM_INK_AT_STEM, val, reader=READERS.PAGE_BEAM_INK, frame=FRAME_PAGE, stroke_row=r.id,
                    thickness_sp=page.t)     # the page's beam thickness and pitch are on the census row
    from scipy import ndimage
    slices = ndimage.find_objects(page.labels)
    for lab, b in sorted(bands.items()):
        sl = slices[lab - 1] if 0 < lab <= len(slices) else None
        if sl is None:
            continue
        held = dict(holds=True, ink_runs=band_ink_runs(page, lab)) if s2 else {}    # 2.433 S2: a band a stem end reads as a beam holds its ink (the beam's claim)
        log.observe(sub, Q.PAGE_BEAM_INK, "band", reader=READERS.PAGE_BEAM_INK, frame=FRAME_PAGE, label=lab,
                    bbox_page_px=[sl[1].start, sl[0].start, sl[1].stop, sl[0].stop], ink_px=int((page.labels[sl] == lab).sum()),
                    levels_apart=band_levels_apart(page, lab), stem_ends=b[:64], **held)
    census = {k: v for k, v in meas.items() if not k.startswith("_")}
    census.update(bands_read=len(bands), band_pieces=page.n_bands, stroke_rows=len(ends), claimed_strokes=by_owner,
                  claimed_px=int(page.claimed.sum()), ends=dict(sorted(states.items())), seconds=round(time.time() - t0, 2),
                  lines_from="the staff line's claim (2.433 S2)" if s2 else "the eraser")
    log.observe(sub, Q.PAGE_BEAM_INK, "census", reader=READERS.PAGE_BEAM_INK, frame=FRAME_PAGE, **census)
    if progress:
        print("  beam ink p%s: %d stem strokes, %d bands read, t %.3f p %.3f (%s/%s), %.1fs" % (p, len(ends), len(bands), page.t, page.p,
              meas.get("t_how"), meas.get("p_how"), time.time() - t0))
    return census


# ───────────────────────────── ADJUDICATE: the join ─────────────────────────────

def reading_for(view: Any, side: Optional[str]) -> Optional[Dict[str, Any]]:
    """The page reading at the TIP end of a stem view (`StrokeView.page_beam`, filled by `rhythm._stroke_views` with the flag on): the top end for a stem
    going up, the bottom end for one going down. None when the view carries no reading (a record gathered without the flag) or has no side."""
    pb = getattr(view, "page_beam", None)
    if not pb or side not in ("up", "down"):
        return None
    return pb.get("top" if side == "up" else "bottom")


def join_count(got: Dict[str, Any], by_o: Dict[int, Any]) -> Dict[str, Any]:
    """The one beam count (`beam_strokes.beam_count`'s dict) with each stem's count taken from the page reading at its tip, in place of the tip window's
    stroke walk. A stem whose view carries no reading keeps its count (`page_beam` None); a reading that cannot tell narrows, never answers. Pure."""
    if got.get("state") == "silent" or not got.get("stems"):
        return got
    per = []
    for st in got["stems"]:
        st = dict(st)
        rd = reading_for(by_o.get(st.get("stem")), st.get("side"))
        if rd is None:
            st["page_beam"] = None
        else:
            st["page_beam"] = {k: rd.get(k) for k in ("state", "certain", "possible", "why", "tip_y")}
            st["was"] = [st.get("certain"), st.get("possible"), list(st.get("causes") or ())]
            st["certain"], st["possible"] = int(rd["certain"]), int(rd["possible"])
            st["causes"] = [] if rd["state"] == "read" else ["page_beam:" + str(rd.get("why") or "open")]
        per.append(st)
    out = dict(got)
    certain = min(int(s["certain"]) for s in per)
    possible = max(int(s["possible"]) for s in per)
    out.update(stems=per, certain=certain, possible=possible, state="read" if certain == possible else "narrowed", beams_from="page_ink")
    return out
