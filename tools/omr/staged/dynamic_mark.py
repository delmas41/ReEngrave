"""ROADMAP 2.694 -- ONE DYNAMIC, READ ONCE, WHOLE, FROM THE PAGE: THE MARK (switch `OMR_ONE_DYNAMIC_READ_WHOLE`, ON since landing run 13, round 4).

PATH: STAGED. Round 3 wires it behind ONE switch, built OFF:
  GATHER      `file_page`, called from `gather.gather_page_claims` (the page-wide pass, after the word reader) IN PLACE OF lane 2.665's
              `dynamic_page_read.file_page`: one `Q.DYNAMIC_PAGE_READ` row per printed mark, read once, whole, from its own ink, with
              its level (READ / GUESSED with its candidates), the staff it stands under and the two staves of the gap it stands in.
              The same pass claims its ink exactly as it claims 2.665's reads (the rows have 2.665's shape).
  ADJUDICATE  `adjudicators/text.py::adjudicate_dynamic` takes the bar's marks from these rows (`dynamic_page_read.bar_reading`, as
              for 2.665): a READ mark is written plain, a GUESSED one blue carrying its candidates; an UNREAD or refused-not-a-word
              mark is silent and the bar is decided as today. `adjudicate_dynamic_gap_owner` asks `gap_owner` of each mark in a gap.
  INFER       `inferences.gap_dynamic_to_the_part_coming_in` chooses a narrowed owner; EXPORT writes the mark on the staff below,
              blue, carrying both owners.
ROUND 4 (the three causes of round 3's failed dry run): (a) a refusal that names what the ink IS -- the letters of a word of type
inside the word reader's text box, a tr told by its upright t and its r -- is a WORD read, so the bar takes no dynamic from those
boxes (round 3 left it silent, and the per-bar box rules wrote the box's `f` plain); a refusal of a PIECE (no stroke, of a note, not
letter-shaped: what a lifted staff line or a stem leaves of a real dynamic) stays silent, the bar decided as today -- 113 of his right
dynamics on his nine pages are still read there by the per-bar rules. (b) blue with the ink's own first choice: the ink's f count,
a letter cut by a stem still counted, an o's counter never the m of mp, an unnamed small letter only s/m/r before or z after, the f
first where no box names a z. (c) a dynamic standing at one end of a word the word reader READ without it is its own mark (blue).
ROUND 6 (round 5's two Brahms p4 right->wrong): a solid head no box names beside the letters, and an m a staff line cut into legs
whose last leg runs into the f, each make the mark UNREAD (silent: the bar decided as today) -- never a letter added from a note's
ink, never an s read from the width of a letter the line broke apart.
The switch unset leaves every byte as it was (2.665's reader runs as today). Retires, when it lands ON: `dynamic_page_read`'s
reader (`page_reads`, `read_place` and their helpers; its `bar_reading` connection stays).

THE CAUSE (ROADMAP 2.661 study). The detector sees one staff and one bar per crop, so a letter printed between two staves arrives as
one to five boxes. Every reader so far kept the BOX as its unit: the per-bar rules join boxes by overlap, width and centre; 2.665
(landed ON, 2026-12-26) joins boxes into "places" by overlap and side-by-side distance, names each letter by its boxes' votes, and
falls silent on three places in ten, where the per-bar rules still decide.

WHAT THIS MODULE MAKES. `page_marks` returns each dynamic MARK of a page once. Its unit is the INK: the pieces of ink the boxes point
at, joined with what stands on their own line of type by ink and letter spacing. Two boxes are the same mark because they point at
the same ink, never because they overlap. A box only says where to look, and which letter a detector took the ink for.

THE RULE, IN A MUSICIAN'S WORDS. A dynamic is a short group of bold slanted letters standing by itself under its staff: f, p, m, s,
z, r, in a spelling that exists. It is read once, where it is printed, whole. Its f's and p's are counted by their strokes; an f is
as tall as this page's other f's and a p as this page's other p's.
NEVER: a letter that is part of a line of type (letters running on at letter spacing: cresc., dimin., sempre, pizz., piu) is the
word's letter and the word reader owns it -- unless a dynamic letter stands apart at the word's end or start (piu f, p cresc.).
NEVER: ink that is not the size of a dynamic letter, or whose stroke stands upright, or that stands in a frame (a tr, a flat, a
note's flag, a boxed rehearsal letter) is a dynamic.
NEVER: a mark the ink cannot spell becomes an answer: it is GUESSED (the best candidate, carried with the others) or UNREAD.

INK OR BOX, per value (the report says the same):
  where to look ............................ box   (letter boxes of every crop; a text box of the word reader alone points at
                                                    no mark -- it only says which ink is a word's)
  which pieces of ink are one mark ......... ink   (pieces on one line of type closer than a word space)
  how many f and p ......................... ink   (long strokes found along the letters' slant, `strokes`)
  f or p ................................... ink   (a stroke's reach against this page's own clear f and p)
  each letter's size ....................... ink   (against this page's own clear letters)
  f, p or neither .......................... ink   (a p carries its bowl at its head; a tr, a d, a note do not)
  that a small letter stands before an f ... ink   (its own piece of ink, or 2.644's `s_columns` at a lone f's foot)
  m or s ................................... ink   (an m is wide: its width against this page's f)
  s or r; the z after an f ................. BOX   names it; the ink only shows a small letter there. Never plain on a box alone
                                                    against the ink.
  a word of type beside it ................. ink   (letter spacing), and box: the word reader's text box says the run is type
  what stands beside it on its line ........ ink
  the staff it stands under ................ ink   (the mark's ink centre against the staff lines)
  the staff above / below it ............... ink   (the same centre; the voices of the bar below are NOT read here)
  READ or GUESSED .......................... ink and box must agree letter by letter for READ

SIZES. Every length is the page's own: its staff space, its staff line thickness, the height of its own clear f and clear p
(2.644's `clear_letter_heights`). The SHARES of those lengths below were set on two plates (Litolff full size, Brahms / Breitkopf)
and looked at on a third (Novello). CONVENTION ASSUMED: those shares travel / WHAT WOULD FALSIFY IT: a dynamic Sean reads one way
that this reads another, plain, on a third publisher / NOT CONFIRMED beyond those plates.

KEPT from 2.644 (`dynamic_letters_ink`): `lift_lines`, `clear_letter_heights`, `line_thickness_at`, `s_columns` (through
`read_dynamic_ink`), the shears.
"""
from __future__ import annotations

import collections
from typing import Any, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np

from . import dynamic_letters_ink as DLI

SWITCH = "OMR_ONE_DYNAMIC_READ_WHOLE"


def enabled() -> bool:
    """`OMR_ONE_DYNAMIC_READ_WHOLE` (ROADMAP 2.694), default ON, landed 2026-12-28 (landing run 13): ON unless set to 0, false, no or off."""
    import os
    return os.environ.get(SWITCH, "").strip().lower() not in ("0", "false", "no", "off")

DYNAMIC_WORDS = frozenset({"p", "pp", "ppp", "pppp", "f", "ff", "fff", "ffff", "mp", "mf", "sf", "sfz", "fp", "rf", "rfz", "sfp", "fz"})
SMALL_LETTERS = ("s", "z", "m", "r")
#: which small letters may stand before / after the strokes of a spelling that exists
SMALL_BEFORE, SMALL_AFTER = ("s", "m", "r"), ("z",)

READ, GUESSED, UNREAD, REFUSED = "read", "guessed", "unread", "refused"

# ── where to look (box): the window round a box, in staff spaces ───────────────────────────────────────────────────────────────────
ZONE_PAD_X_SPACES, ZONE_PAD_Y_SPACES = 4.2, 1.6
#: a piece of ink is POINTED AT by a box that holds this share of it
#: ink that ONLY a text box points at makes no mark: measured both ways in the round-1 dry run (it brought none of his dynamics
#: on nine truth pages and fourteen that he has not: the l of Vcl., the p of pizz. and espr., eighth rests)
TEXT_BOX_ALONE = False
POINTED_SHARE = 0.35
#: ... or the piece is this share of all the letters' ink the box holds
BOX_MOSTLY_SHARE = 0.6
#: a piece of ink that lay against a note's ink (a stem, a barline, a beam) along this share of its own length and carries no
#: slanted stroke is the note's remains: never a letter
NOTE_CONTACT_SHARE = 0.6
#: a piece that carries a letter's stroke is a letter only while it is open: no fuller than this (a notehead, a beam are solid)
STROKED_MAX_FILL = 0.55
#: two marks whose ink touches are cut where the ink is thinner than this many staff spaces (each way)
NECK_SPACES = 0.08
#: ink beside a mark that was not read counts as part of what was printed there where ONE letter box holds this share of it and
#: it is at least this share of the mark's own height
UNREAD_BESIDE_HELD, UNREAD_BESIDE_MIN_H = 0.5, 0.7
#: ... and ink before it that a box names a small letter is at least this share of the mark's height
SMALL_BESIDE_MIN_H = 0.3
#: a stem's ink is kept where letters' ink stands on BOTH sides of it in the same row, within this many staff spaces (a stem drawn
#: through a letter does not cut the letter in two)
CROSSING_REACH_SPACES = 0.4
#: a stem's ragged edge: ink within this many staff spaces of a stem, in a row thinner than one and a half times that
STEM_EDGE_SPACES = 0.12
# ── the line of type (ink) ─────────────────────────────────────────────────────────────────────────────────────────────────────────
#: two pieces of ink closer than this (staff spaces) and level are one word of type; further apart, two words
WORD_SPACE_SPACES = 0.5
#: how far along its line a mark's neighbours are looked for
LINE_REACH_SPACES = 3.0
#: level: the pieces share this much of the lower one's height
LEVEL_SHARE = 0.5
# ── letters (ink), as shares of the page's own clear f (hf) and clear p (hp) ───────────────────────────────────────────────────────
#: a speck or a dot: smaller than this (square staff spaces) or lower than DOT_H of the page's p
MIN_AREA_SQ_SPACES, DOT_H = 0.04, 0.3
F_LO, F_HI, P_LO, P_HI, SMALL_LO, SMALL_HI = 0.75, 1.3, 0.75, 1.3, 0.25, 0.8
#: a letter's stroke is at least this share of the page's p long, stood upright by a shear
STROKE_LONG = 0.8
#: f or p: a stroke reaching past the page's p by this share of the f-p difference is an f's
FP_CUT = 0.4
#: the page's f must be this much taller than its p, else f and p are not told apart by reach on this page
FP_MIN_RATIO = 1.2
#: a slanted stroke: stood upright by a shear it is at least this many times longer than it stands in the print
SLANT_GAIN = 1.25
#: ... a piece's own stroke counts as slanted from this gain (a p leans less than an f)
SLANT_GAIN_P = 1.1
#: a p carries its bowl at its head: the ink of its upper half is at least this many times its lower half's (a flat, a t: less)
P_HEAD_HEAVY = 1.1
#: ink wider than this many times its height is a line (a hairpin's arm, a slur, a ledger line): never a letter
LONG_RATIO = 2.5
#: a letter of a word in the text face: no narrower / wider than this (staff spaces), no fuller than this
TEXT_MIN_W_SPACES, TEXT_MAX_W_SPACES, TEXT_MAX_FILL = 0.2, 1.6, 0.62
#: a narrow letter of bold type (an i, an l, a t) fills its own width: a piece narrower than this that the word reader's text box
#: holds is a letter whatever its fill
TEXT_NARROW_W_SPACES = 0.75
#: a small-letter box names a letter of its own only this far (staff spaces) from every f / p stroke
SMALL_OFF_STROKE_SPACES = 0.45
#: a p's stem is its left edge: its own ink reaches no further left of its stroke than this share of the page's p
P_LEFT_REACH = 0.9
#: a letter after an f (the z of fz): ink of the f's own piece below this share of its height and this far right of its stroke
AFTER_F_BELOW, AFTER_F_RIGHT_SPACES = 0.55, 0.45
#: m or s: a small letter before an f is an m where its own piece is at least this share of the page's f wide, or -- joined to
#: the f -- where the ink reaches at least this share of the page's f left of the f's stroke
M_WIDTH, M_REACH_JOINED = 0.55, 0.8
#: ... and an m is no wider than this share of the page's f, no fuller than this
M_MAX_W, M_MAX_FILL = 1.05, 0.7
#: a small bold letter of a dynamic (an m) is denser than a letter of text: a piece of small-letter size that a small-letter box
#: names is a letter up to this fill
SMALL_NAMED_MAX_FILL = 0.75
#: a dynamic letter at the end of a run of smaller type (`Basso p`): the run's own letters are lower than this share of it
OTHER_FACE_SHARE = 0.55
#: ink running level this long (staff spaces) is a beam or a line; a column of ink this tall is a stem or a barline
LEVEL_LINE_SPACES = 2.5
#: a frame: a line this share of the mark's width / height long, within FRAME_REACH staff spaces of it on each of its four sides
FRAME_SHARE, FRAME_REACH_SPACES = 0.8, 1.2
# ── round 2 (each change counted alone, both ways, in the dry run) ─────────────────────────────────────────────────────────────────
#: (tried and removed: "a piece inside the reach of the letters' own ink is theirs" -- read 5 of his on Litolff and Brahms, but on
#: the third publisher it took the z of Novello's sfz and fz, which the f's crossbar reaches over, as the f's own and wrote sf and f
#: plain; with the next rule on it adds nothing on his pages)
#: a mark on the staff lines whose letters are read whole (every stroke, its size, nothing beside it) is plain like any other
ON_STAFF_PLAIN_WHEN_WHOLE = True
#: two marks are at one place where their ink centres are this close (staff spaces)
SAME_PLACE_SPACES = 1.5
#: the small letter before an f is named by its ink (an m wide or cut in two, an s narrow with no upright stem); a solid round
#: blob against the letters' foot (fuller than this, no bigger than this many staff spaces, this close) is the f's own terminal
SMALL_LETTER_FROM_INK = True
SMALL_OPEN_FILL, BLOB_MAX_SPACES, BLOB_REACH_SPACES = 0.7, 0.8, 0.3
#: an upright stem: a column of the small letter's own ink this share of its height (an r's stem; an s's spine slants)
SMALL_UPRIGHT_SHARE = 0.75
#: an m cut in two by a line is told from a cut s by its legs: this many separate runs of ink across one row
M_LEGS = 3
#: a p standing free of other ink with its bowl at its head is a p, though a box named it f
INK_P_WITH_ITS_BOWL_OVER_A_BOX = True
#: a piece against the letters (within this many staff spaces) that touches ink taken out was cut from them by it
CUT_BY_A_LIFTED_LINE_IS_ITS_OWN = True
CUT_GAP_SPACES = 0.15
#: a p whose bowl other ink cuts (a note's head run into it, a staff line lifted through it), the size of this page's p and named
#: p by its boxes, is carried blue
SPOILED_SHAPE_CARRIES_ITS_BOXES = True
#: ... also for ink run into a note or a word (measured: it carried one f of a cello ff run into "Basso." -- left OFF)
RUNS_INTO_OTHER_INK_CARRIES_ITS_BOXES = False
# ── round 4 (each change counted alone, both ways, against his judged dynamics) ───────────────────────────────────────────────────
#: (a) ink with no f or p stroke whose letters run on at letter spacing inside the word reader's text box is a WORD of type (the c of
#: cresc. a box took for an f): refused as a word's letters, so the bar takes no dynamic from those boxes -- never handed back to the
#: per-bar box rules, which wrote the box's f plain (Litolff p3 Horn 84)
NO_STROKE_IN_A_TEXT_BOX_IS_A_WORD = True
#: (a) a tr: one stroke no longer than a p's, no bowl at its head, standing upright for an f (an f's stroke slants by `SLANT_GAIN`),
#: with ink low and right of it (the r): the letters of a trill, not a dynamic -- refused as letters, ON the staff lines too (a tr's
#: shape is told by its upright t and its r, not by a whole outline). Litolff p8 Trumpet 249 and 251 (boxes took the t for an f)
UPRIGHT_STROKE_WITH_ITS_R_IS_A_TR = True
#: (b) the first choice from the ink's letter count: where the ink's strokes spell no dynamic, the boxes LETTER BY LETTER
#: (`boxes_spelling`) spell one of f's only, and the ink has exactly that many f strokes (one more short stroke beside them that no
#: letter needs), that spelling is first and the longer one carried (Litolff p9 Trumpet 296: ff, not fff). Never plain
FIRST_CHOICE_FROM_THE_INKS_F_COUNT = True
#: (b) a piece cut from the letters by other ink (a stem through a p), beside the strokes at letter spacing, as tall as this page's p
#: (or f) and named f or p by a box, is a LETTER of the mark: the spelling with it is first, the one without it carried; never plain
#: (Litolff p7 Clarinet 233: pp, not p)
A_LETTER_CUT_BESIDE_IS_COUNTED = True
#: (b) the small letter the ink shows before or after the strokes can only be a small letter of a dynamic (s, m, r before; z after):
#: never an f or a p (those are strokes), so `fp` and `pp` are not spellings of "a small letter, then p"
UNNAMED_SMALL_LETTER_IS_SMALL = True
#: (b) a small piece before the strokes that closes round a counter (an o, an e, an a: a hole in its own ink at least
#: `COUNTER_MIN_SQ_SPACES` square staff spaces; measured: the o of Basso 0.29, a false hole where an m's leg was cut from its f 0.05)
#: is a letter of type run into the mark, never the s, m or r of a dynamic (none of those
#: closes); it is counted as a letter running on (Litolff p1 `Bassop cresc.`: the o of Basso touching the p)
A_SMALL_PIECE_WITH_A_COUNTER_IS_TYPE = True
COUNTER_MIN_SQ_SPACES = 0.15
#: (c) a dynamic standing at one end of a word of type that the word reader READ without it (`f Adagio.`): its stroked pieces stand
#: outside every read text box, every other piece of the run inside one -- the dynamic is read by itself, blue (never plain: the
#: split is ours), the run's other letters left to the word (Litolff p8 Flute 268: f, before it was refused as a letter of the word)
A_DYNAMIC_OUTSIDE_THE_READ_WORD_IS_ITS_OWN = True
#: (b) the z after an f is named by a BOX (this module's own convention, above); where only ink shows something low and right of a lone
#: f and no box names a z there (an arc run into the f's foot), the f alone is first and fz carried (his pages: 2 of 2 are f --
#: Litolff p5 Cello 168, p8 Flute 268)
AFTER_F_UNNAMED_KEEPS_THE_F_FIRST = True
#: (a, Brahms) a mark whose every piece lies inside one word the word reader READ (one word of type, not itself a dynamic: "pesante",
#: "espr") is a letter of that word -- the p of pesante, the p of espr. -- never a dynamic; it is refused as the word's (Brahms p4
#: Timpani 60 `pesante` read pp, p1 Violin 11 `espr.` read p and mp). Never where the word reader's text is a dynamic or holds a space
#: (`p cresc.`: the dynamic and the word are two marks)
A_LETTER_OF_A_READ_WORD_IS_THE_WORDS = True
#: (round 5, [4.9]) a z after an f is read from the INK: its own piece beyond the f, or the f's carriers reaching low and right of the
#: f's stem (its diagonal and foot). A z box with neither -- the box lying inside the f's own ink -- names no letter: no z, and the
#: f is read alone (Brahms p4 Violin 78: f, before fz first). Never applied to the small letter BEFORE the strokes (an s or m a box
#: shows where the ink is cut: Litolff p1 Violins 39, Viola 43, p9 Clarinet 282, sf, his answers)
A_Z_IS_READ_FROM_ITS_INK = True
#: (round 5, page fact 2026-12-27, Sean "Bar 21" for Brahms p1 1st Violins; the general rule OURS) a dynamic printed across a barline
#: belongs to the bar after it, where its note starts: the barline's own x on its staff (ink: an upright crossing the five lines, at
#: the bar boxes' edge) against the mark's ink. Across = at least half of one letter's share of its ink past the barline (Brahms pp
#: 0.43; the Litolff p3 ff touching it 0.03 and 0.00 stay). Never placed by the middle of its ink alone
A_DYNAMIC_ACROSS_A_BARLINE_IS_THE_NEXT_BARS = True
UPRIGHT_FULL_SHARE = 0.97
# ── round 6 (the two Brahms p4 right->wrong of round 5's read; each rule abstains, the bar decided as today) ─────────────────────────
#: a notehead is a solid oval; a letter is drawn in strokes. A piece that carries a stroke, that no letter box names, that touched the
#: ink taken out (its stem, its ledger lines) and is SOLID -- it fills this share of its own outline (convex hull) and this share of its
#: ink survives thinning by `HEAD_CORE_SPACES` -- is a note's head beside the mark, never a letter of it. The mark is not whole: UNREAD,
#: the bar decided as today. NEVER a letter added from ink a notehead or its stem could own (Brahms p4 Trumpet 68: the f and the head
#: of the note after it read "fp"; Timpani 60: a flat and a head read "p"). Measured on his five pages: heads 0.87-0.95 / 0.51-0.61;
#: stroked letters no box names at most 0.74 / 0.37
A_SOLID_HEAD_NO_BOX_NAMES_IS_NO_LETTER = True
HEAD_SOLID_SHARE, HEAD_CORE_SHARE, HEAD_CORE_SPACES = 0.8, 0.45, 0.3
#: the m of mf whose arches a staff line lifted through cuts into separate legs, and whose last leg runs into the f's own ink, has no
#: width of its own to measure: its narrow pieces are not an s. Where a box names that small letter an m and the ink is too narrow
#: only because it is cut and run into the f, the ink cannot tell m from s: UNREAD, the bar decided as today. NEVER an s read
#: against a box's m from the width of a letter a staff line broke apart and the f swallowed (Brahms p4 Timpani 78: mf read "sf")
A_CUT_SMALL_LETTER_RUN_INTO_THE_F_HAS_NO_WIDTH = True


def _a_word_not_a_dynamic(text: Optional[str]) -> bool:
    """box: the word reader's text is one word of type of 3 or more letters and not a dynamic's spelling."""
    t = (text or "").strip().lower().rstrip(".")
    return len(t) >= 3 and t.isalpha() and t not in DYNAMIC_WORDS


# ─────────────────────────────────────────────────────────────────────────────
# small pure helpers
# ─────────────────────────────────────────────────────────────────────────────

def staff_space(staves: Dict[Any, Sequence[float]]) -> Optional[float]:
    """The page's own staff space: the median gap between neighbouring lines of its staves (ink: the staff reader's lines)."""
    gaps = [b - a for ys in staves.values() for a, b in zip(ys, ys[1:])]
    return float(np.median(gaps)) if gaps else None


def _longest_runs(A: np.ndarray) -> np.ndarray:
    """Per column of the boolean image A, the longest vertical run of ink (rows). Vectorised."""
    if A.size == 0:
        return np.zeros(A.shape[1] if A.ndim == 2 else 0)
    c = np.cumsum(A, axis=0, dtype=np.int32)
    base = np.maximum.accumulate(np.where(A, 0, c), axis=0)
    return (c - base).max(axis=0)


def strokes(M: np.ndarray, sp: float, hf: float, hp: float) -> Dict[str, Any]:
    """The long slanted strokes in the ink M (one word of type, rows x columns): each stood upright by the shear that makes the
    longest stroke longest (2.644's shears). Returns {"strokes": [(x_column, "f" | "p", reach_px)], "upright_px": the longest
    stroke as it stands in the print, "slanted_px": the longest after the shear}. A stroke reaching past the page's p by FP_CUT of the
    f-p difference is an f's. Pure."""
    ys, xs = np.nonzero(M)
    if not len(xs):
        return {"strokes": [], "upright_px": 0.0, "slanted_px": 0.0}
    upright = float(_longest_runs(M).max())
    ymid = (ys.min() + ys.max()) / 2
    best = None
    for k in DLI.SHEARS:
        xx = (xs + k * (ys - ymid)).round().astype(int)
        off = int(xx.min())
        xx -= off
        A = np.zeros((M.shape[0], int(xx.max()) + 1), bool)
        A[ys, xx] = True
        longest = _longest_runs(A)
        sc = float(longest.max())
        if best is None or sc > best[0]:
            best = (sc, longest, off)
    slanted, longest, off = best
    need = STROKE_LONG * hp
    cut_fp = hp + FP_CUT * (hf - hp)
    out: List[Tuple[int, str, float]] = []
    i, n = 0, len(longest)
    while i < n:
        if longest[i] >= need:
            j, mx, arg, gap = i, longest[i], i, 0
            while j + 1 < n and (longest[j + 1] >= need or gap < DLI.STROKE_GAP_SPACES * sp):
                j += 1
                if longest[j] >= need:
                    gap = 0
                    if longest[j] > mx:
                        mx, arg = longest[j], j
                else:
                    gap += 1
            out.append((int(arg + off), "f" if mx >= cut_fp else "p", float(mx)))
            i = j + 1
        else:
            i += 1
    return {"strokes": out, "upright_px": upright, "slanted_px": slanted}


def zones(boxes: Sequence[Sequence[float]], sp: float, shape: Tuple[int, int]) -> List[List[int]]:
    """The windows the boxes point at, each padded and joined with every window it overlaps (so a piece of ink is cut out of the
    page once). Where to look; nothing is read here. Pure."""
    H, W = shape
    rects = [[max(0, int(b[0] - ZONE_PAD_X_SPACES * sp)), max(0, int(b[1] - ZONE_PAD_Y_SPACES * sp)),
              min(W, int(b[2] + ZONE_PAD_X_SPACES * sp) + 1), min(H, int(b[3] + ZONE_PAD_Y_SPACES * sp) + 1)] for b in boxes]
    rects = [r for r in rects if r[2] > r[0] and r[3] > r[1]]
    changed = True
    while changed:
        changed = False
        rects.sort()
        out: List[List[int]] = []
        for r in rects:
            for o in out:
                if r[0] < o[2] and r[2] > o[0] and r[1] < o[3] and r[3] > o[1]:
                    o[0], o[1], o[2], o[3] = min(o[0], r[0]), min(o[1], r[1]), max(o[2], r[2]), max(o[3], r[3])
                    changed = True
                    break
            else:
                out.append(list(r))
        rects = out
    return rects


def clean_zone(ink: np.ndarray, rect: Sequence[int], lines: Sequence[float], th: Optional[float], sp: float
               ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The letters' ink of one window: the staff lines lifted at their own thickness (2.644's `lift_lines`), every column of ink
    taller than a letter's stroke (a stem, a barline) and every level run longer than a letter (a beam, a hairpin's arm) taken out.
    Returns (letters' ink, where any other ink was taken out, where a NOTE's ink -- stem, barline, beam -- was taken out; the last
    two grown by a pixel). Pure."""
    import cv2
    x0, y0, x1, y1 = rect
    raw = ink[y0:y1, x0:x1].copy()
    B = raw.copy()
    if th:
        ly = [y - y0 for y in lines if -2 * th <= y - y0 <= (y1 - y0) + 2 * th]
        if ly:
            B = DLI.lift_lines(B, ly, th)
    lifted = B.copy()
    vk = max(3, int(DLI.LETTER_RUN_MAX_SPACES * sp) + 1)
    V = cv2.morphologyEx(B.astype(np.uint8), cv2.MORPH_OPEN, np.ones((vk, 1), np.uint8)) > 0
    B &= ~V
    fromL, fromR, l, r = np.zeros_like(B), np.zeros_like(B), B.copy(), B.copy()
    for _ in range(max(1, int(CROSSING_REACH_SPACES * sp))):
        l = np.pad(l, ((0, 0), (1, 0)))[:, :-1] & V
        r = np.pad(r, ((0, 0), (0, 1)))[:, 1:] & V
        fromL |= l
        fromR |= r
    B |= fromL & fromR
    # the stem's ragged edge: ink beside the stem thinner than a letter's thinnest stroke goes with the stem
    near = cv2.dilate(V.astype(np.uint8), np.ones((1, 2 * max(1, int(STEM_EDGE_SPACES * sp)) + 1), np.uint8)) > 0
    wide = cv2.morphologyEx(B.astype(np.uint8), cv2.MORPH_OPEN, np.ones((1, max(3, int(1.5 * STEM_EDGE_SPACES * sp))), np.uint8)) > 0
    B &= ~(near & ~wide)
    hk = max(3, int(LEVEL_LINE_SPACES * sp))
    B &= ~(cv2.morphologyEx(B.astype(np.uint8), cv2.MORPH_OPEN, np.ones((1, hk), np.uint8)) > 0)
    taken = cv2.dilate((raw & ~B).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    notes = cv2.dilate((lifted & ~B).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    return B, taken, notes


def _text_like(c: Dict[str, Any], sp: float, hf: float, hp: float) -> bool:
    """A piece of ink shaped like a letter: compact, not solid (a notehead is solid), not a line, no taller than the page's f."""
    if c["long"] or c["edge"]:
        return False
    if not (DOT_H * hp <= c["h"] <= F_HI * hf):
        return False
    fill = c["area"] / max(1, c["w"] * c["h"])
    if SMALL_LO * hp <= c["h"] <= SMALL_HI * hp and M_WIDTH * hf <= c["w"] <= M_MAX_W * hf:
        return fill <= M_MAX_FILL                         # the bold m of mf, mp: wide, and denser than a letter of text
    if c["w"] < TEXT_MIN_W_SPACES * sp or c["w"] > max(TEXT_MAX_W_SPACES * sp, 1.2 * c["h"]):
        return False
    return not (fill > TEXT_MAX_FILL and c["w"] >= 0.3 * sp)


def in_a_frame(ink: np.ndarray, bbox: Sequence[float], sp: float) -> bool:
    """Does the ink stand in a frame (a boxed rehearsal letter)? A line at least FRAME_SHARE of its width above AND below it, and a
    line at least FRAME_SHARE of its height left AND right of it, each within FRAME_REACH staff spaces. Read from the page's raw ink
    (the frame's own lines are what the cleaning takes out). Pure."""
    H, W = ink.shape
    x0, y0, x1, y1 = (int(v) for v in bbox)
    r = int(FRAME_REACH_SPACES * sp)
    w, h = max(1, x1 - x0), max(1, y1 - y0)

    def level_line(ya: int, yb: int) -> bool:
        ya, yb = max(0, ya), min(H, yb)
        if yb <= ya:
            return False
        band = ink[ya:yb, max(0, x0):min(W, x1)]
        return bool(band.size) and bool((band.sum(axis=1) >= FRAME_SHARE * w).any())

    def upright_line(xa: int, xb: int) -> bool:
        xa, xb = max(0, xa), min(W, xb)
        if xb <= xa:
            return False
        band = ink[max(0, y0):min(H, y1), xa:xb]
        return bool(band.size) and bool((band.sum(axis=0) >= FRAME_SHARE * h).any())
    return level_line(y0 - r, y0) and level_line(y1, y1 + r) and upright_line(x0 - r, x0) and upright_line(x1, x1 + r)


def staff_under(bbox: Sequence[float], staves: Dict[Tuple[int, int], Sequence[float]]) -> Tuple[Optional[Tuple[int, int]], bool]:
    """((system, staff) the mark's ink stands under, whether it stands ON that staff's lines). Sean 2026-10-09: "It sits below the
    staff it belongs to" -- the LAST staff of its system whose top line lies above the ink's centre; above a system's first staff,
    that first staff. (None, False) where no system is near. Ink: the mark's own centre, never a box's. Pure."""
    cy = (bbox[1] + bbox[3]) / 2
    systems: Dict[int, List[Tuple[int, Sequence[float]]]] = collections.defaultdict(list)
    for (sy, stf), ys in staves.items():
        systems[sy].append((stf, ys))
    best = None
    for sy, L in sorted(systems.items()):
        L.sort()
        top, bot = L[0][1][0], L[-1][1][-1]
        sp = (L[0][1][-1] - L[0][1][0]) / 4
        if top - 6 * sp <= cy <= bot + 8 * sp:
            above = [(stf, ys) for stf, ys in L if ys[0] < cy]
            d = 0 if top <= cy <= bot else min(abs(cy - top), abs(cy - bot))
            if best is None or d < best[0]:
                stf, ys = max(above) if above else L[0]
                best = (d, (sy, stf), bool(ys[0] <= cy <= ys[-1]))
    return (None, False) if best is None else (best[1], best[2])


# ─────────────────────────────────────────────────────────────────────────────
# the mark
# ─────────────────────────────────────────────────────────────────────────────

def _piece(k: int, x: int, y: int, m: np.ndarray, rect: Sequence[int], shape: Tuple[int, int], taken: np.ndarray,
           notes: np.ndarray, sp: float, hf: float, hp: float) -> Dict[str, Any]:
    """One piece of ink (its mask m at window offset x, y) with what its own ink shows: its size, whether it is shaped like a
    letter, the strokes it carries, how much of its edge lay against a note's ink. Ink."""
    h, w = m.shape
    a = int(m.sum())
    c = dict(k=k, x0=rect[0] + x, y0=rect[1] + y, x1=rect[0] + x + w, y1=rect[1] + y + h, w=w, h=h, area=a, long=w > LONG_RATIO * h,
             edge=x == 0 or y == 0 or x + w >= shape[1] or y + h >= shape[0],
             touches=bool((taken[y:y + h, x:x + w] & m).any()), note_px=int((notes[y:y + h, x:x + w] & m).sum()),
             votes=collections.Counter(), by=[], texts=[], strokes=[], slanted=False, cut=False,
             row_lo=np.where(m.any(axis=1), m.argmax(axis=1), w).astype(np.int32) + rect[0] + x,
             row_hi=np.where(m.any(axis=1), w - 1 - m[:, ::-1].argmax(axis=1), -1).astype(np.int32) + rect[0] + x)
    if not c["long"] and STROKE_LONG * hp <= h <= F_HI * hf:
        S = strokes(m, sp, hf, hp)
        c["strokes"] = S["strokes"]
        c["slanted"] = bool(S["strokes"]) and S["slanted_px"] >= SLANT_GAIN_P * S["upright_px"]
    c["text_like"] = _text_like(c, sp, hf, hp)
    c["of_a_note"] = c["note_px"] >= NOTE_CONTACT_SHARE * max(w, h) and not c["slanted"]
    # a letter by its strokes: it carries a letter's long stroke and is open (a notehead, a beam are solid)
    stroked = bool(c["strokes"]) and a / max(1, w * h) <= STROKED_MAX_FILL
    c["letterish"] = (c["text_like"] or stroked) and not c["of_a_note"] and not c["edge"]
    return c


def _bodies(B: np.ndarray, taken: np.ndarray, notes: np.ndarray, rect: Sequence[int], sp: float, hf: float, hp: float
            ) -> Tuple[np.ndarray, List[Dict[str, Any]]]:
    """The pieces of ink of one cleaned window, in page pixels. Specks and dots are left out."""
    import cv2
    n, lab, st, _ = cv2.connectedComponentsWithStats(B.astype(np.uint8), connectivity=8)
    out = []
    for k in range(1, n):
        x, y, w, h, a = (int(v) for v in st[k])
        if a < MIN_AREA_SQ_SPACES * sp * sp or h < DOT_H * hp:
            continue
        out.append(_piece(k, x, y, lab[y:y + h, x:x + w] == k, rect, B.shape, taken, notes, sp, hf, hp))
    return lab, out


def _narrow_in_text(c: Dict[str, Any], sp: float, hf: float, hp: float) -> bool:
    """A narrow dense piece of letter height inside a text box of the word reader (the i and the accent-bearing u of piu): a
    letter of that text. The box says where to look; its size and that it is no note's remains are the ink's."""
    return (bool(c["texts"]) and not c["long"] and not c["edge"] and not c["of_a_note"] and DOT_H * hp <= c["h"] <= F_HI * hf
            and TEXT_MIN_W_SPACES * sp <= c["w"] < TEXT_NARROW_W_SPACES * sp)


def _cut_at_the_neck(bodies: List[Dict[str, Any]], lab: np.ndarray, taken: np.ndarray, notes: np.ndarray, rect: Sequence[int],
                     sp: float, hf: float, hp: float) -> List[Dict[str, Any]]:
    """Ink a box points at that is no letter as it stands (a p whose head touches a natural; an f run into a notehead): cut where
    the ink is thinner than NECK_SPACES and see whether a letter comes free. The freed parts are new pieces (`cut` True: a mark made
    of one is never plain); the piece they came from stays filed. Separated by INK -- its own thin place -- never by a box's edge."""
    import cv2
    new: List[Dict[str, Any]] = []
    nxt = int(lab.max()) + 1
    kn = 2 * max(1, int(NECK_SPACES * sp)) + 1
    for c in bodies:
        if not c["by"] or c["letterish"] or c["edge"] or c["h"] > 3 * F_HI * hf or c["w"] > 12 * sp:
            continue
        x, y = c["x0"] - rect[0], c["y0"] - rect[1]
        m = (lab[y:y + c["h"], x:x + c["w"]] == c["k"]).astype(np.uint8)
        opened = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kn, kn)))
        n, sub, st, _ = cv2.connectedComponentsWithStats(opened, connectivity=8)
        if n < 2:
            continue
        # each part takes back the ink nearest it (the opening shaved its thin strokes), up to the neck
        parts = []
        for j in range(1, n):
            xx, yy, w, h, a = (int(v) for v in st[j])
            if a < MIN_AREA_SQ_SPACES * sp * sp or h < DOT_H * hp:
                continue
            grown = cv2.dilate((sub == j).astype(np.uint8), np.ones((kn, kn), np.uint8)) & m & ~((sub != j) & (sub > 0)).astype(np.uint8)
            ys_, xs_ = np.nonzero(grown)
            gx, gy, gw, gh = int(xs_.min()), int(ys_.min()), int(xs_.max() - xs_.min() + 1), int(ys_.max() - ys_.min() + 1)
            pc = _piece(nxt, x + gx, y + gy, grown[gy:gy + gh, gx:gx + gw] > 0, rect, lab.shape, taken, notes, sp, hf, hp)
            parts.append((pc, grown, gx, gy, gw, gh))
            nxt += 1
        if not any(pc["letterish"] for pc, *_r in parts):
            continue
        for pc, grown, gx, gy, gw, gh in parts:
            if not pc["letterish"]:
                continue
            region = lab[y + gy:y + gy + gh, x + gx:x + gx + gw]
            region[(grown[gy:gy + gh, gx:gx + gw] > 0) & (region == c["k"])] = pc["k"]
            pc["cut"] = True
            new.append(pc)
        c["was_cut"] = True
    return new


def _small_named(c: Dict[str, Any], sp: float, hp: float) -> bool:
    """A piece of small-letter size that a small-letter box names (the bold m of mf, denser than a letter of text): the box says
    where to look and which letter; the size and that it is no note's remains are the ink's."""
    top = c["votes"].most_common(1)[0][0] if c["votes"] else None
    return (top in SMALL_LETTERS and SMALL_LO * hp <= c["h"] <= SMALL_HI * hp and 0.3 * sp <= c["w"] <= 2.6 * sp
            and c["area"] / max(1, c["w"] * c["h"]) <= SMALL_NAMED_MAX_FILL and not c["of_a_note"] and not c["edge"])


def _point(bodies: List[Dict[str, Any]], lab: np.ndarray, rect: Sequence[int], letters: Sequence[Dict[str, Any]],
           texts: Sequence[Dict[str, Any]]) -> None:
    """Which boxes point at which piece of ink (where to look): a letter box holding POINTED_SHARE of the piece names it -- or a
    box most of whose ink is the piece (a small letter's box on ink joined to its neighbour: the s of a joined sf) -- weighted by
    how much of it the box holds and how sure the detector was; a text box holding half of it marks it as inside that text."""
    x0, y0 = rect[0], rect[1]
    by_k = {c["k"]: c for c in bodies}

    def counts(b: Sequence[float]) -> Dict[int, int]:
        a, bq = max(0, int(b[1] - y0)), max(0, int(b[3] - y0) + 1)
        c, d = max(0, int(b[0] - x0)), max(0, int(b[2] - x0) + 1)
        sub = lab[a:bq, c:d]
        if not sub.size:
            return {}
        ks, ns = np.unique(sub, return_counts=True)
        return {int(k): int(v) for k, v in zip(ks, ns) if k in by_k}
    for L in letters:
        b = L["bbox"]
        if b[2] < rect[0] or b[0] > rect[2] or b[3] < rect[1] or b[1] > rect[3]:
            continue
        got = counts(b)
        inside = sum(got.values())
        for k, v in got.items():
            c = by_k[k]
            if v >= POINTED_SHARE * c["area"] or v >= BOX_MOSTLY_SHARE * inside:
                c["votes"][L.get("letter") or "?"] += v * (0.5 + float(L.get("score") or 0.0))
                c["by"].append(L)
                c["held"] = max(c.get("held", 0.0), v / max(1, c["area"]))
    for T in texts:
        b = T["bbox"]
        if b[2] < rect[0] or b[0] > rect[2] or b[3] < rect[1] or b[1] > rect[3]:
            continue
        for k, v in counts(b).items():
            if v >= 0.5 * by_k[k]["area"]:
                by_k[k]["texts"].append(T)


def _level(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
    return (min(a["y1"], b["y1"]) - max(a["y0"], b["y0"])) >= LEVEL_SHARE * min(a["h"], b["h"])


def _words_of_type(cands: List[Dict[str, Any]], sp: float) -> List[List[Dict[str, Any]]]:
    """The pieces of ink joined into words of type: level, and closer than a word space (ink to ink, row by row). Pure."""
    n = len(cands)
    par = list(range(n))

    def root(i: int) -> int:
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    order = sorted(range(n), key=lambda i: cands[i]["x0"])
    for ii, i in enumerate(order):
        a = cands[i]
        for j in order[ii + 1:]:
            b = cands[j]
            if b["x0"] - a["x1"] >= WORD_SPACE_SPACES * sp:
                if b["x0"] - a["x0"] > 6 * sp:
                    break
                continue
            if _level(a, b):
                par[root(i)] = root(j)
    groups: Dict[int, List[Dict[str, Any]]] = collections.OrderedDict()
    for i in order:
        groups.setdefault(root(i), []).append(cands[i])
    return list(groups.values())


def _beside(word: List[Dict[str, Any]], others: List[Dict[str, Any]], sp: float) -> Dict[str, Any]:
    """What stands beside the word on its line of type: on each side the nearest level letter-like piece of ink within
    LINE_REACH_SPACES -- its gap in staff spaces, its height, and whether a box named it or a text box holds it. Ink."""
    x0, x1 = min(c["x0"] for c in word), max(c["x1"] for c in word)
    y0, y1 = min(c["y0"] for c in word), max(c["y1"] for c in word)
    band = dict(y0=y0, y1=y1, h=y1 - y0)
    out: Dict[str, Any] = {"left": None, "right": None}
    for c in others:
        if any(c is w for w in word) or not _level(c, band):
            continue
        if c["x1"] <= x0 + 1:
            gap, side = (x0 - c["x1"]) / sp, "left"
        elif c["x0"] >= x1 - 1:
            gap, side = (c["x0"] - x1) / sp, "right"
        else:
            continue
        if gap <= LINE_REACH_SPACES and (out[side] is None or gap < out[side]["gap_spaces"]):
            out[side] = {"gap_spaces": round(float(gap), 2), "height_spaces": round(c["h"] / sp, 2), "named": bool(c["by"]),
                         "in_text": bool(c["texts"])}
    return out


def solid_like_a_head(m: np.ndarray, sp: float) -> Tuple[float, float]:
    """ink: (the share of its own outline -- convex hull -- the piece fills, the share of its ink that survives thinning by
    HEAD_CORE_SPACES). A notehead is a solid oval (both high); a letter is drawn in strokes. Pure."""
    import cv2
    m8 = m.astype(np.uint8)
    a = int(m8.sum())
    if not a:
        return 0.0, 0.0
    cnts, _ = cv2.findContours(m8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    hull = float(cv2.contourArea(cv2.convexHull(np.vstack(cnts)))) if cnts else 0.0
    k = max(3, int(HEAD_CORE_SPACES * sp)) | 1
    core = int(cv2.erode(m8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))).sum())
    return a / max(1.0, hull), core / a


def _head_heavy(M: np.ndarray) -> float:
    """Ink in the upper half of M over ink in its lower half: a p carries its bowl at its head, a flat at its foot."""
    h = M.shape[0]
    return float(M[:h // 2].sum()) / max(1.0, float(M[h - h // 2:].sum()))


def read_word(ink: np.ndarray, lab: np.ndarray, rect: Sequence[int], word: List[Dict[str, Any]], sp: float, hf: float, hp: float,
              lines: Sequence[float], th: Optional[float], refs: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Read ONE word of type as a dynamic, from its own ink. Returns {"level": READ | GUESSED | UNREAD | REFUSED, "spelling",
    "candidates", "why", ...}. `run_on_pieces` counts the letters that run on beside it at letter spacing and belong to no spelling
    (`page_marks` judges them). Pure."""
    x0, y0 = rect[0], rect[1]
    wx0, wy0 = min(c["x0"] for c in word), min(c["y0"] for c in word)
    wx1, wy1 = max(c["x1"] for c in word), max(c["y1"] for c in word)
    M = np.isin(lab[wy0 - y0:wy1 - y0, wx0 - x0:wx1 - x0], [c["k"] for c in word])
    S = strokes(M, sp, hf, hp)
    out: Dict[str, Any] = {"ink_bbox": [float(wx0), float(wy0), float(wx1), float(wy1)], "height_spaces": round((wy1 - wy0) / sp, 2),
                           "strokes": [(round(x / sp, 2), t, round(mx / hp, 2)) for x, t, mx in S["strokes"]],
                           "slant_gain": round(S["slanted_px"] / max(1.0, S["upright_px"]), 2), "candidates": [], "spelling": None,
                           "run_on_pieces": 0}

    def done(level: str, why: Optional[str], spelling: Optional[str] = None, candidates: Sequence[str] = ()) -> Dict[str, Any]:
        out.update(level=level, why=why, spelling=spelling, candidates=list(candidates))
        return out
    def spoiled(why: str) -> Dict[str, Any]:
        """round 2: where the ink touches ink taken out (a note, a line lifted through it) the shape is spoiled, not unread: the
        boxes' spelling is carried blue where the ink has a stroke for each letter (`_carry_boxes`)."""
        if SPOILED_SHAPE_CARRIES_ITS_BOXES and any(c["touches"] for c in carriers):
            _carry_boxes(out, [L for c in carriers for L in c["by"]], len(st), sp, why + "_other_ink_spoils_it")
            if out.get("level") == GUESSED:
                return out
        return done(UNREAD, why)
    st = [(float(x + wx0), t, mx) for x, t, mx in S["strokes"]]
    carriers = [c for c in word if any(c["x0"] - 0.2 * sp <= x <= c["x1"] + 0.2 * sp for x, _t, _m in st)]
    rest = sorted((c for c in word if not any(c is k for k in carriers)), key=lambda c: c["x0"])
    if not st:
        out["run_on_pieces"] = len(word)
        return done(REFUSED, "no_f_or_p_stroke_in_it")
    if A_SOLID_HEAD_NO_BOX_NAMES_IS_NO_LETTER:
        # round 6: ink: the piece's solidity and core, that it touched the ink taken out (stem, ledger lines); box: none names it
        for c in carriers:
            if c["by"] or not c["touches"]:
                continue
            solid, core = solid_like_a_head(lab[c["y0"] - y0:c["y1"] - y0, c["x0"] - x0:c["x1"] - x0] == c["k"], sp)
            if solid >= HEAD_SOLID_SHARE and core >= HEAD_CORE_SHARE:
                out["a_head_beside_it"] = [c["x0"], c["y0"], c["x1"], c["y1"], round(solid, 2), round(core, 2)]
                return done(UNREAD, "a_notehead_no_box_names_carries_a_stroke")
    has_f = any(t == "f" for _x, t, _m in st)
    gain = S["slanted_px"] / max(1.0, S["upright_px"])
    if has_f and gain < SLANT_GAIN:
        return done(REFUSED, "its_stroke_stands_upright")
    cy0, cy1 = min(c["y0"] for c in carriers), max(c["y1"] for c in carriers)
    cx0, cx1 = min(c["x0"] for c in carriers), max(c["x1"] for c in carriers)
    ch = cy1 - cy0
    if len(st) > 4:
        return done(REFUSED, "more_strokes_than_a_dynamic_has")
    # the letters that stand beside the strokes: at most one small letter before them (s, m, r), one after an f (z); the rest run on
    first_x, last_x = min(x for x, _t, _m in st), max(x for x, _t, _m in st)
    left = [c for c in rest if (c["x0"] + c["x1"]) / 2 < first_x]
    right = [c for c in rest if (c["x0"] + c["x1"]) / 2 > last_x]
    mid = [c for c in rest if not any(c is k for k in left + right)]
    is_small = lambda c: SMALL_LO * hp <= c["h"] <= SMALL_HI * hp and c["y1"] >= cy0 + 0.35 * ch
    foot: List[Dict[str, Any]] = []
    parts: List[Dict[str, Any]] = []
    if SMALL_LETTER_FROM_INK:
        # round 2: a solid round blob against the letters' foot is the f's own terminal (printed apart) or a dot: never a small
        # letter and never a letter running on. Ink: its fill and size
        foot = [c for c in left if c["area"] / max(1, c["w"] * c["h"]) > SMALL_OPEN_FILL and max(c["w"], c["h"]) <= BLOB_MAX_SPACES * sp
                and cx0 - c["x1"] <= BLOB_REACH_SPACES * sp]
        left = [c for c in left if not any(c is k for k in foot)]
        # an m cut in two by a staff line lifted through it: small pieces level side by side before the strokes, closer than a
        # lifted line is thick, each touching the ink taken out
        if left and is_small(left[-1]):
            parts = [left[-1]]
            for c in reversed(left[:-1]):
                if (is_small(c) and parts[-1]["x0"] - c["x1"] <= CUT_GAP_SPACES * sp and _level(c, parts[-1])
                        and c["touches"] and parts[-1]["touches"]):
                    parts.append(c)
                else:
                    break
    own_left = left[-1] if left and is_small(left[-1]) else None
    if A_SMALL_PIECE_WITH_A_COUNTER_IS_TYPE and own_left is not None and len(parts) < 2:
        # round 4 (b): ink: a hole in the piece's own ink (its counter)
        from scipy.ndimage import binary_fill_holes
        pm = lab[own_left["y0"] - y0:own_left["y1"] - y0, own_left["x0"] - x0:own_left["x1"] - x0] == own_left["k"]
        hole = int(binary_fill_holes(pm).sum() - pm.sum()) if pm.size else 0
        if hole >= COUNTER_MIN_SQ_SPACES * sp * sp:
            out["small_before_counter_px"] = hole
            own_left = None
            parts = []
    if len(parts) >= 2:
        own_left = dict(parts[0], x0=min(c["x0"] for c in parts), x1=max(c["x1"] for c in parts), area=sum(c["area"] for c in parts),
                        votes=sum((c["votes"] for c in parts), collections.Counter()), by=[L for c in parts for L in c["by"]],
                        n_parts=len(parts))
        own_left["w"] = own_left["x1"] - own_left["x0"]
        # an m has three legs, an s one spine: the most separate runs of ink across one row of the joined pieces (ink)
        PM = np.isin(lab[min(c["y0"] for c in parts) - y0:max(c["y1"] for c in parts) - y0, own_left["x0"] - x0:own_left["x1"] - x0],
                     [c["k"] for c in parts])
        rows = PM[int(0.25 * PM.shape[0]):max(int(0.25 * PM.shape[0]) + 1, int(0.75 * PM.shape[0]))]
        own_left["legs"] = int(max((int((np.diff(r.astype(np.int8)) == 1).sum() + r[0]) for r in rows), default=0))
    own_right = right[0] if (right and is_small(right[0]) and max(st)[1] == "f"
                             and any(k in SMALL_AFTER for k in right[0]["votes"])) else None
    own = [c for c in (own_left, own_right) if c is not None] + parts + foot
    run_on = [c for c in rest if not any(c is k for k in own) and not (any(c is k for k in mid) and c["h"] <= SMALL_HI * hp)]
    if CUT_BY_A_LIFTED_LINE_IS_ITS_OWN:
        # round 2: a piece against the letters (closer than a lifted line is thick) that touches ink taken out -- a staff line
        # lifted through the letter, a stem -- was cut from the letter by that ink: the letter's own, never a letter running on
        run_on = [c for c in run_on if not (c["touches"] and max(c["x0"] - cx1, cx0 - c["x1"]) <= CUT_GAP_SPACES * sp)]
    out["kept_as_its_own"] = [dict(w=round(c["w"] / sp, 2), h=round(c["h"] / hp, 2), fill=round(c["area"] / max(1, c["w"] * c["h"]), 2),
                                   right_of_last=round((c["x0"] - last_x) / sp, 2), low=round((c["y0"] - cy0) / max(1, ch), 2), touches=c["touches"],
                                   votes=dict(c["votes"])) for c in rest if not any(c is k for k in run_on) and not any(c is k for k in own)]
    out["run_on_pieces"] = len(run_on)
    out["run_on_in_text"] = len([c for c in run_on if c["texts"]])
    if len([c for c in mid if not c["strokes"]]) >= 2:
        # letters BETWEEN the strokes: a word of type that carries a dynamic at its end (piu f). The dynamic is what stands
        # after the word's last letter; `page_marks` reads that by itself
        out["dynamic_after_x"] = float(max(c["x1"] for c in mid))
    if any(c["cut"] for c in carriers):
        out["cut_from_other_ink"] = True
    if not has_f and out["run_on_pieces"] < 2:
        # a p carries its bowl at its head. Strokes of a p's length with no bowl there are not p's: an f printed small or cut
        # short (its boxes say f: the ink's best, never plain), or no dynamic at all (the d of dim., a tr, a flat)
        CM = np.isin(lab[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0], [c["k"] for c in carriers])
        out["head_heavy"] = round(_head_heavy(CM), 2)
        if out["head_heavy"] < P_HEAD_HEAVY:
            says = collections.Counter(L.get("letter") for c in carriers for L in c["by"] if L.get("letter") in ("f", "p"))
            word_f = "f" * len(st)
            low = CM[int(AFTER_F_BELOW * ch):, max(0, int(max(st)[0] - cx0 + AFTER_F_RIGHT_SPACES * sp)):]
            tr_like = bool(low.sum() >= MIN_AREA_SQ_SPACES * sp * sp * 2)       # ink low and right of the stroke: the r of tr
            solid = CM.sum() / max(1, CM.size) > STROKED_MAX_FILL
            out["after_ink_px"] = int(low.sum())
            if UPRIGHT_STROKE_WITH_ITS_R_IS_A_TR and tr_like and gain < SLANT_GAIN:
                # round 4 (a): ink: the stroke's slant, the ink low and right of it
                return done(REFUSED, "a_tr_its_t_upright_and_its_r")
            if tr_like or solid:
                return done(REFUSED, "its_bowl_is_not_at_its_head")
            if says and says.most_common(1)[0][0] == "f" and P_LO * hp <= ch <= F_HI * hf and not rest and word_f in DYNAMIC_WORDS:
                out["size_share"] = round(ch / hf, 2)
                out["letters"] = [(round((x - wx0) / sp, 2), "f", "box") for x, _t, _m in st]
                out["boxes_say"] = word_f
                return done(GUESSED, "strokes_short_for_an_f_and_no_bowl_of_a_p", word_f, [word_f])
            if says and not out["run_on_pieces"]:
                if says.most_common(1)[0][0] == "p" and P_LO * hp <= ch <= P_HI * hp:
                    return spoiled("no_bowl_at_its_head_and_too_short_for_an_f")
                return done(UNREAD, "no_bowl_at_its_head_and_too_short_for_an_f")
            return done(REFUSED, "its_bowl_is_not_at_its_head")
    # sizes: the ink that carries the strokes, against the page's own letters
    lo, hi = (F_LO * hf, F_HI * hf) if has_f else (P_LO * hp, P_HI * hp)
    out["size_share"] = round(ch / (hf if has_f else hp), 2)
    if ch > hi:
        return done(UNREAD, "ink_larger_than_its_letters")
    if ch < lo:
        return done(UNREAD, "ink_smaller_than_its_letters")
    # stroke by stroke: the ink's letter, and the letter the boxes took that ink for
    letters: List[Tuple[float, str, str]] = []        # (x, letter, "ink" | "box")
    doubts: List[str] = []
    boxes_say: List[Tuple[float, str]] = []
    for x, t, _mx in st:
        votes: collections.Counter = collections.Counter()
        for c in carriers:
            for L in c["by"]:
                b = L["bbox"]
                if L.get("letter") in ("f", "p") and b[0] - 0.2 * sp <= x <= b[2] + 0.2 * sp:
                    votes[L["letter"]] += 0.5 + float(L.get("score") or 0.0)
        letters.append((x, t, "ink"))
        top = votes.most_common(1)[0][0] if votes else "?"
        boxes_say.append((x, top))
        if top == "?":
            doubts.append("a_stroke_no_box_names")
        elif top != t:
            if (INK_P_WITH_ITS_BOWL_OVER_A_BOX and t == "p" and top == "f" and not has_f
                    and (out.get("head_heavy") or 0) >= P_HEAD_HEAVY and not any(c["touches"] for c in carriers)):
                # round 2: a p standing free of all other ink, its bowl at its head and a p's reach, is a p whatever a box took it
                # for: the box only said where to look (Sean 2026-12-16, "boxes identify; the ink is read")
                continue
            doubts.append("ink_says_%s_boxes_say_%s" % (t, top))
    # a small letter BEFORE the strokes (s, m, r) and AFTER an f (z). INK says a small letter stands there: a piece of ink of its
    # own, or -- joined to a lone f -- 2.644's reader of the ink at the f's foot (it sees an m as well as an s), or ink low and
    # right of an f's stem (a lone f has none there). A BOX names which letter it is.
    foot_ink = None
    if has_f and len(st) == 1 and th and "f" in refs:
        fbox = [{"letter": "f", "bbox": [float(max(wx0, first_x - 1.3 * sp)), float(cy0), float(min(wx1, first_x + 1.3 * sp)), float(cy1)],
                 "score": 1.0, "sp": sp}]
        rd = DLI.read_dynamic_ink(ink, fbox, list(lines), th, refs, [])
        foot_ink = rd.get("s_seen")
        out["s_ink"] = {k: rd.get(k) for k in ("s_seen", "s_strict", "s_loose")}
    after_ink = False
    if st and max(st)[1] == "f":
        CMk = np.isin(lab[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0], [c["k"] for c in carriers])
        low = CMk[int(AFTER_F_BELOW * ch):, max(0, int(last_x - cx0 + AFTER_F_RIGHT_SPACES * sp)):]
        after_ink = bool(low.sum() >= MIN_AREA_SQ_SPACES * sp * sp * 2)
        out["after_ink_px"] = int(low.sum())
    if not has_f and (first_x - cx0) >= P_LEFT_REACH * hp:
        foot_ink = True                                  # a p's stem is its left edge: ink reaching further left is a letter
        out["ink_before_the_p"] = round((first_x - cx0) / hp, 2)   # joined before it (the m of mp; the es of a touching espr.)
    box_small: Dict[str, List[Tuple[float, str]]] = {"before": [], "after": []}
    seen = set()
    for c in carriers:
        for L in c["by"]:
            if L.get("letter") not in SMALL_LETTERS or id(L) in seen:
                continue
            seen.add(id(L))
            cx = (L["bbox"][0] + L["bbox"][2]) / 2
            if any(abs(cx - x) <= SMALL_OFF_STROKE_SPACES * sp for x, _t, _m in st):
                continue
            if cx < first_x and L["letter"] in SMALL_BEFORE:
                box_small["before"].append((0.5 + float(L.get("score") or 0.0), L["letter"]))
            elif cx > last_x and L["letter"] in SMALL_AFTER:
                box_small["after"].append((0.5 + float(L.get("score") or 0.0), L["letter"]))
    smalls: List[Tuple[float, str, str]] = []
    box_alt = None
    for side, piece, allowed, joined_ink, x_at in (("before", own_left, SMALL_BEFORE, foot_ink, first_x - 0.6 * sp),
                                                   ("after", own_right, SMALL_AFTER, after_ink, last_x + 0.6 * sp)):
        name = None
        if piece is not None:
            name = next((k for k, _v in piece["votes"].most_common() if k in allowed), None)
            x_at = (piece["x0"] + piece["x1"]) / 2
        if name is None and box_small[side]:
            name = max(box_small[side])[1]
        shown = piece is not None or bool(joined_ink)
        if shown and side == "before":
            # m or s, by the ink: an m is as wide as two s's. Its own piece's width, or -- joined -- how far the ink reaches left
            # of the stroke, against the page's own f
            wide = ((piece["w"] >= M_WIDTH * hf or piece.get("legs", 0) >= M_LEGS) if piece is not None
                    else ((first_x - cx0) >= M_REACH_JOINED * hf))
            out["small_before_wide"] = bool(wide)
            if SMALL_LETTER_FROM_INK and name is None and has_f:
                # round 2: the INK names it. An m is wide (or cut in two by a line); an s is narrow and has no upright stem (an r
                # has one: never seen on our plates, and never written plain where the ink shows a stem)
                if piece is not None and not wide:
                    pm = lab[piece["y0"] - y0:piece["y1"] - y0, piece["x0"] - x0:piece["x1"] - x0] == piece["k"]
                    stem = float(_longest_runs(pm).max()) if pm.size else 0.0
                    out["small_before_stem"] = round(stem / max(1, piece["h"]), 2)
                    clear = stem < SMALL_UPRIGHT_SHARE * piece["h"]
                else:
                    clear = piece is not None or bool((out.get("s_ink") or {}).get("s_seen"))
                if clear:
                    smalls.append((x_at, "m" if wide else "s", "ink"))
                    continue
            if (A_CUT_SMALL_LETTER_RUN_INTO_THE_F_HAS_NO_WIDTH and name == "m" and not wide and piece is not None
                    and piece.get("n_parts", 1) >= 2 and cx0 - piece["x1"] <= CUT_GAP_SPACES * sp):
                # round 6: ink: the small letter in pieces a lifted line cut apart, its last piece against the f's own ink
                out["small_before_cut_into_the_f"] = piece["n_parts"]
                return done(UNREAD, "a_small_letter_cut_by_a_line_and_run_into_the_f")
            if name == "m" and not wide:
                doubts.append("a_box_names_an_m_the_ink_is_too_narrow_for")
                smalls.append((x_at, "s" if has_f else "?", "ink"))
                box_alt = "m"
                continue
            if name in ("s", "r") and wide:
                doubts.append("a_box_names_an_%s_the_ink_is_too_wide_for" % name)
                smalls.append((x_at, "m", "ink"))
                box_alt = name
                continue
            if name is None and has_f:
                doubts.append("a_small_letter_no_box_names")
                smalls.append((x_at, "m" if wide else "s", "ink"))
                continue
        if shown and name:
            smalls.append((x_at, name, "box"))
        elif shown:
            # ink shows a small letter no box names: before a lone f the commonest is the s of sf; the others stay candidates
            smalls.append((x_at, "?", "ink"))
            doubts.append("a_small_letter_no_box_names")
        elif name and side == "after" and A_Z_IS_READ_FROM_ITS_INK:
            out["z_box_without_ink"] = name           # round 5: no piece of its own, no ink low and right of the f: no z
        elif name:
            smalls.append((x_at, name, "box"))
            doubts.append("a_small_letter_only_a_box_shows")
    bare_without_cut = None
    if A_LETTER_CUT_BESIDE_IS_COUNTED:
        # round 4 (b): ink: the piece's height against this page's p and f, where it stands (beside the strokes, not on one), its touching
        # the ink taken out; box: a box names it f or p (the box only says a letter stands there; its letter is read from its height)
        mid_fp = (hp + hf) / 2 if hf >= FP_MIN_RATIO * hp else None
        for c in rest:
            if (any(c is k for k in run_on) or any(c is k for k in own) or not c["touches"]
                    or not any(k in ("f", "p") for k in c["votes"])):
                continue
            cxm = (c["x0"] + c["x1"]) / 2
            if first_x - 0.6 * sp <= cxm <= last_x + 0.6 * sp or any(abs(cxm - x) <= 0.6 * sp for x, _t, _w in smalls):
                continue                                  # on a stroke the word has, or the small letter already read there
            own_st = [t for _x, t, _m in c["strokes"]]
            if len(own_st) == 1 and (own_st[0] == "p") == (c["h"] < (mid_fp or 0)):
                ltr = own_st[0]                           # its own stroke, agreeing with its height
            elif own_st:
                continue
            elif mid_fp is not None and P_LO * hp <= c["h"] < mid_fp:
                ltr = "p"
            elif mid_fp is not None and mid_fp <= c["h"] <= F_HI * hf:
                ltr = "f"
            else:
                continue
            if (cxm < first_x and any(x < first_x for x, _t, _w in smalls)) or (cxm > last_x and any(x > last_x for x, _t, _w in smalls)):
                continue                                  # the small letter read on that side is that piece
            if "".join(t for _x, t, _w in sorted(letters + smalls + [(cxm, ltr, "ink")])) not in DYNAMIC_WORDS:
                continue                                  # only a letter that makes a spelling that exists
            if bare_without_cut is None:
                bare_without_cut = "".join(t for _x, t, _w in sorted(letters + smalls))
            letters.append((cxm, ltr, "ink"))
            doubts.append("a_letter_cut_by_other_ink_beside_it")
    letters = sorted(letters + smalls)
    spelling = "".join(t for _x, t, _w in letters)
    bare = "".join(t for _x, t, _w in letters if t in ("f", "p"))
    out["letters"] = [(round((x - wx0) / sp, 2), t, w) for x, t, w in letters]
    out["boxes_say"] = "".join(t for _x, t in sorted(boxes_say + [(x, t) for x, t, w in smalls if w == "box"]))
    if any(c["touches"] for c in carriers):
        out["touches_other_ink"] = True
    if hf < FP_MIN_RATIO * hp:
        doubts.append("page_f_not_taller_than_its_p")
    if "?" in spelling or spelling not in DYNAMIC_WORDS:
        if bare not in DYNAMIC_WORDS:
            alt = out["boxes_say"].replace("?", "")
            bx = boxes_spelling([L for c in carriers for L in c["by"]], sp)
            if (FIRST_CHOICE_FROM_THE_INKS_F_COUNT and "?" not in spelling and bx in DYNAMIC_WORDS and set(bx) == {"f"}
                    and len(bx) == bare.count("f") and len(bx) == len(st) - 1 and bx != alt):
                # round 4 (b): ink: its f strokes (2); box: the letters the boxes name, one per printed letter (2) -- they agree; the short
                # stroke beside them (no bowl, no letter's) is carried only as the longer candidate
                return done(GUESSED, "the_ink_has_one_stroke_more_than_its_letters", bx, [bx] + ([alt] if alt in DYNAMIC_WORDS and alt != bx else []))
            if alt in DYNAMIC_WORDS and len([t for t in alt if t in "fp"]) == len(st) and "?" not in spelling:
                # the ink's strokes spell no dynamic (an f's stroke bent short reads as a p's); its boxes spell one: carried, blue
                lead = next((bare[:n] for n in range(len(bare) - 1, 0, -1) if bare[:n] in DYNAMIC_WORDS and len(set(bare[:n])) == 1), None)
                return done(GUESSED, "ink_spells_no_dynamic_its_boxes_spell_one", alt, [alt] + ([lead] if lead and lead != alt else []))
            return done(UNREAD, "its_letters_spell_no_dynamic")
        q_before = any(t == "?" and x < first_x for x, t, _w in letters)
        q_after = any(t == "?" and x > last_x for x, t, _w in letters)
        known = "".join(t for _x, t, _w in letters if t != "?")
        fits = [w for w in sorted(DYNAMIC_WORDS, key=lambda w: (w[0] != "s", w)) if len(w) == len(known) + q_before + q_after
                and (w[1:] if q_before else w)[:len(known)] == known and (q_before or q_after)
                and not (UNNAMED_SMALL_LETTER_IS_SMALL and ((q_before and w[0] not in SMALL_BEFORE) or (q_after and w[-1] not in SMALL_AFTER)))]
        if fits and AFTER_F_UNNAMED_KEEPS_THE_F_FIRST and q_after and not q_before and known in DYNAMIC_WORDS:
            return done(GUESSED, "ink_after_the_f_no_box_names_a_z", known, [known] + fits)
        if fits:                                            # the ink's best spelling first (sf), every other one carried
            return done(GUESSED, "a_small_letter_the_ink_shows_is_not_named", fits[0], fits + ([known] if known in DYNAMIC_WORDS else []))
        return done(GUESSED, "its_letters_spell_no_dynamic", bare, [bare])
    if doubts:
        alt = out["boxes_say"].replace("?", "")
        if box_alt:
            alt = box_alt + bare
        cands = [spelling] + ([alt] if alt in DYNAMIC_WORDS and alt != spelling else [])
        cands += [w for w in (bare, bare_without_cut) if w and w in DYNAMIC_WORDS and w not in cands]
        return done(GUESSED, doubts[0], spelling, cands)
    return done(READ, None, spelling, [spelling])


def page_sizes(ink: np.ndarray, letters: Sequence[Dict[str, Any]], staves: Dict[Tuple[int, int], Sequence[float]]) -> Dict[str, Any]:
    """The page's OWN sizes, measured once from its ink: its staff space, its staff line thickness, the height of its clear f and
    of its clear p (2.644's `clear_letter_heights`: letters standing free of everything else). {"space_px", "line_thickness_px",
    "f", "p"}; "f" / "p" absent where the page has no clear one. Pure."""
    sp = staff_space(staves)
    out: Dict[str, Any] = {"space_px": sp, "line_thickness_px": None}
    if sp is None:
        return out
    all_lines = sorted(y for ys in staves.values() for y in ys)
    th = DLI.line_thickness_at(ink, all_lines, 300, ink.shape[1] - 300) if all_lines else None
    out["line_thickness_px"] = th
    named = [dict(x, sp=float(x.get("sp") or sp)) for x in letters if x.get("letter") in ("f", "p") + SMALL_LETTERS and not x.get("unread")]
    refs = DLI.clear_letter_heights(ink, named, lambda L: ([y for y in all_lines if L["bbox"][1] - 3 * sp <= y <= L["bbox"][3] + 3 * sp], th))
    for k in ("f", "p"):
        if k in refs:
            out[k] = float(refs[k]["height_px"])
    return out


def page_marks(ink: np.ndarray, letters: Sequence[Dict[str, Any]], texts: Sequence[Dict[str, Any]],
               staves: Dict[Tuple[int, int], Sequence[float]], sizes: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Every dynamic mark of a page, once.

    `ink`     the page's ink (True where the grey raster is darker than `dynamic_letters_ink.INK_BELOW`).
    `letters` the detector's dynamic-letter boxes of EVERY staff-and-bar crop: [{"key", "letter", "bbox" (page px), "score", "sp"}].
    `texts`   the word reader's text boxes, read or not: [{"key", "bbox", "text" (None where unread)}].
    `staves`  {(system, staff): the five line ys}.
    `sizes`   the page's own sizes (`page_sizes`); measured here when not given. A part of a page is read with its page's sizes.

    Returns {"space_px", "line_thickness_px", "clear_letters", "marks": [...]}; each mark:
      level        READ (the spelling FOLLOWS: ink and boxes agree letter by letter, every size is the page's own letter's, it stands
                   apart) | GUESSED (the ink's best spelling, `candidates` carries every one) | UNREAD (ink a box named, not spelled)
                   | REFUSED (not a dynamic: `why` says what it is instead)
      spelling, candidates, why
      ink_bbox     the mark's own ink on the page (ink)          pieces   each piece of that ink [x0, y0, x1, y1, pixels] (ink)
      pointed_by   the letter boxes that pointed at it (box)     texts    the text boxes it stands in (box)
      strokes, letters, boxes_say, size_share, slant_gain, s_ink   what was measured (ink; `boxes_say` is the boxes' own spelling)
      beside       what stands beside it on its line of type (ink)
      staff        (system, staff) it stands under (ink)          on_staff   it stands ON the staff's lines
      staff_above, staff_below   the staves the gap it stands in lies between (ink; `staff_below` None under a system's last staff)
    Pure: no record, no switch, no file."""
    marks: List[Dict[str, Any]] = []
    sizes = sizes if sizes is not None else page_sizes(ink, letters, staves)
    sp, th, hf, hp = sizes.get("space_px"), sizes.get("line_thickness_px"), sizes.get("f"), sizes.get("p")
    base = {"space_px": sp, "line_thickness_px": th, "clear_letters": {k: sizes[k] for k in ("f", "p") if sizes.get(k)}, "marks": marks}
    if sp is None or not (letters or texts):
        return base
    if not hf or not hp:
        base["silent"] = "no_clear_f_and_p_on_the_page"
        return base
    all_lines = sorted(y for ys in staves.values() for y in ys)
    refs = {"f": {"height_px": hf}, "p": {"height_px": hp}}
    boxes = [x["bbox"] for x in letters] + [t["bbox"] for t in texts]
    for rect in zones(boxes, sp, ink.shape):
        lines = [y for y in all_lines if rect[1] - 3 * sp <= y <= rect[3] + 3 * sp]
        B, taken, notes = clean_zone(ink, rect, lines, th, sp)
        lab, bodies = _bodies(B, taken, notes, rect, sp, hf, hp)
        _point(bodies, lab, rect, letters, texts)
        freed = _cut_at_the_neck(bodies, lab, taken, notes, rect, sp, hf, hp)
        if freed:
            _point(freed, lab, rect, letters, texts)
            bodies = bodies + freed
        for c in bodies:
            c["letterish"] = c["letterish"] or _small_named(c, sp, hp) or _narrow_in_text(c, sp, hf, hp)
        cands = [c for c in bodies if c["letterish"]]
        in_a_word = set()
        for word in _words_of_type(cands, sp):
            pointed = [c for c in word if c["by"]]
            if not pointed and not any(c["texts"] for c in word):
                continue
            r = read_word(ink, lab, rect, word, sp, hf, hp, lines, th, refs)
            if r.get("dynamic_after_x") is not None:
                tail = [c for c in word if c["x0"] >= r["dynamic_after_x"] - 0.5 * sp and c["strokes"]]
                if tail and any(c["by"] for c in tail):
                    in_a_word.update(c["k"] for c in word)
                    word, pointed = tail, [c for c in tail if c["by"]]
                    r = read_word(ink, lab, rect, word, sp, hf, hp, lines, th, refs)
                    r["of_a_word"] = "it_stands_at_the_end_of_a_word_of_type"
            if A_DYNAMIC_OUTSIDE_THE_READ_WORD_IS_ITS_OWN and (r.get("run_on_pieces") or 0) >= 2 and r.get("dynamic_after_x") is None:
                # round 4 (c): box: the word reader's READ text boxes say which pieces are the word's; ink: which pieces carry an f or p stroke
                in_read = lambda c: any(T.get("text") for T in c["texts"])
                ordered = sorted(word, key=lambda c: c["x0"])
                for head in (ordered[:1], ordered[-1:]):
                    hc = head[0]
                    others = [c for c in ordered if c is not hc]
                    if (hc["strokes"] and hc["by"] and not hc["texts"] and len(others) >= 2 and all(in_read(c) for c in others)):
                        r2 = read_word(ink, lab, rect, head, sp, hf, hp, lines, th, refs)
                        if r2["level"] in (READ, GUESSED) and r2.get("spelling"):
                            in_a_word.update(c["k"] for c in word)
                            word, pointed, r = head, [hc], r2
                            r.update(level=GUESSED, why="a_dynamic_beside_a_word_the_word_reader_read_without_it", of_a_word=True)
                        break
            if A_LETTER_OF_A_READ_WORD_IS_THE_WORDS and r["level"] in (READ, GUESSED) and not r.get("of_a_word"):
                # round 4 (Brahms): box: the word reader READ one word over every piece ("pesante", "espr"); ink: the pieces lie in it
                shared = None
                for c in word:
                    ks = {T.get("key") for T in c["texts"] if _a_word_not_a_dynamic(T.get("text"))}
                    shared = ks if shared is None else shared & ks
                if shared:
                    r.update(level=REFUSED, spelling=None, candidates=[], why="a_letter_of_a_word_the_word_reader_read")
            if not pointed and (r["level"] in (REFUSED, UNREAD) or not TEXT_BOX_ALONE):
                continue                                  # a word of a text nobody took for a dynamic: the word reader's, no mark
            in_a_word.update(c["k"] for c in word)
            r["pieces"] = [[c["x0"], c["y0"], c["x1"], c["y1"], c["area"]] for c in sorted(word, key=lambda c: c["x0"])]
            r["pointed_by"] = sorted({L["key"] for c in word for L in c["by"] if L.get("key")})
            r["texts"] = sorted({T["key"] for c in word for T in c["texts"] if T.get("key")})
            r["beside"] = _beside(word, cands, sp)
            r["n_pieces"] = len(word)
            _place(r, staves)
            if A_DYNAMIC_ACROSS_A_BARLINE_IS_THE_NEXT_BARS and r["level"] in (READ, GUESSED):
                r["uprights_through_it"] = _uprights_through(ink, r, staves, sp)
            _judge_its_place(ink, r, word, sp, hp)
            _ink_beside_it_not_read(r, word, bodies, in_a_word, sp)
            marks.append(r)
        for c in bodies:                                  # ink a box pointed at that is no letter: filed, never dropped ([4.2])
            if c["by"] and c["k"] not in in_a_word and not c["letterish"] and not c.get("was_cut"):
                top = c["votes"].most_common(1)[0][0] if c["votes"] else None
                runs_in = (top in ("f", "p") and c.get("held", 0.0) >= UNREAD_BESIDE_HELD and not c["of_a_note"] and not c["long"]
                           and c["h"] >= P_LO * hp and c["area"] / max(1, c["w"] * c["h"]) <= STROKED_MAX_FILL)
                r = {"level": UNREAD if runs_in else REFUSED,
                     "why": "its_ink_runs_into_other_ink" if runs_in else
                            "of_a_note" if c["of_a_note"] else ("a_line" if c["long"] else "not_shaped_like_a_letter"),
                     "spelling": None, "candidates": [], "ink_bbox": [float(c["x0"]), float(c["y0"]), float(c["x1"]), float(c["y1"])],
                     "pieces": [[c["x0"], c["y0"], c["x1"], c["y1"], c["area"]]], "pointed_by": sorted({L["key"] for L in c["by"] if L.get("key")}),
                     "texts": [], "beside": {"left": None, "right": None}, "n_pieces": 1, "height_spaces": round(c["h"] / sp, 2)}
                if runs_in and SPOILED_SHAPE_CARRIES_ITS_BOXES and RUNS_INTO_OTHER_INK_CARRIES_ITS_BOXES:
                    x, y = c["x0"] - rect[0], c["y0"] - rect[1]
                    S = strokes(lab[y:y + c["h"], x:x + c["w"]] == c["k"], sp, hf, hp)
                    _carry_boxes(r, c["by"], len(S["strokes"]), sp, "its_ink_runs_into_other_ink_its_boxes_spell_it")
                _place(r, staves)
                marks.append(r)
    marks.sort(key=lambda m: (m["ink_bbox"][1], m["ink_bbox"][0]))
    if ON_STAFF_PLAIN_WHEN_WHOLE:
        _two_alike_at_one_place(marks, staves, sp)
    return base


def boxes_spelling(by: Sequence[Dict[str, Any]], sp: float) -> str:
    """What the detector's boxes spell, letter by letter: boxes whose centres stand within half a staff space are ONE letter (the
    same ink boxed by two crops), named by their weighted vote; read left to right. BOX only. Pure."""
    groups: List[List[Dict[str, Any]]] = []
    for L in sorted((L for L in by if L.get("letter") in ("f", "p") + SMALL_LETTERS), key=lambda L: (L["bbox"][0] + L["bbox"][2]) / 2):
        cx = (L["bbox"][0] + L["bbox"][2]) / 2
        if groups and cx - np.mean([(g["bbox"][0] + g["bbox"][2]) / 2 for g in groups[-1]]) <= 0.5 * sp:
            groups[-1].append(L)
        else:
            groups.append([L])
    out = ""
    for g in groups:
        v: collections.Counter = collections.Counter()
        for L in g:
            v[L["letter"]] += 0.5 + float(L.get("score") or 0.0)
        out += v.most_common(1)[0][0]
    return out


def _carry_boxes(r: Dict[str, Any], by: Sequence[Dict[str, Any]], n_strokes: int, sp: float, why: str) -> None:
    """Ink a box named whose shape other ink spoils (a note, a word, a line run into it): where the boxes spell a dynamic and the
    ink carries exactly one long stroke for each of its f's and p's, that spelling is carried, GUESSED -- never plain, never where the ink
    shows more or fewer strokes than the spelling has. In place."""
    word = boxes_spelling(by, sp)
    if word in DYNAMIC_WORDS and n_strokes == sum(1 for t in word if t in "fp"):
        r.update(level=GUESSED, why=why, spelling=word, candidates=[word], boxes_say=word)


def _two_alike_at_one_place(marks: List[Dict[str, Any]], staves: Dict[Tuple[int, int], Sequence[float]], sp: float) -> None:
    """A staff takes one dynamic at one place. Where a mark stands ON a staff's lines and the same dynamic stands under that staff
    at the same place, the one on the lines was printed low for the staff above (crowded): it is written on the staff above, blue,
    the staff it stands on carried as the other owner. Where the staff above has that dynamic at that place too, it stays on its
    staff, blue. Ink: each mark's own centre. NEVER plain; never by distance alone. In place."""
    live = [m for m in marks if m["level"] in (READ, GUESSED) and m.get("staff") is not None]
    for m in live:
        if not m.get("on_staff"):
            continue
        sy, stf = m["staff"]
        cx = (m["ink_bbox"][0] + m["ink_bbox"][2]) / 2
        alike = lambda o, s: (o is not m and o.get("staff") == s and not o.get("on_staff") and o["spelling"] == m["spelling"]
                              and abs((o["ink_bbox"][0] + o["ink_bbox"][2]) / 2 - cx) <= SAME_PLACE_SPACES * sp)
        if not any(alike(o, (sy, stf)) for o in live):
            continue
        above = max((k for k in staves if k[0] == sy and k[1] < stf), default=None)
        if above is not None and not any(alike(o, above) for o in live):
            m.update(level=GUESSED, why="the_same_dynamic_stands_under_its_staff_printed_low_for_the_staff_above", staff=above,
                     owners=[above, (sy, stf)], staff_above=above, staff_below=(sy, stf))
        else:
            m.update(level=GUESSED, why="the_same_dynamic_stands_under_its_staff_at_one_place", owners=[(sy, stf)])


def _place(r: Dict[str, Any], staves: Dict[Tuple[int, int], Sequence[float]]) -> None:
    """The staff the mark stands under, and the two staves of the gap it stands in (ink: its own centre against the staff lines)."""
    r["staff"], r["on_staff"] = staff_under(r["ink_bbox"], staves)
    r["staff_above"], r["staff_below"] = r["staff"], None
    if r["staff"] is not None:
        cy = (r["ink_bbox"][1] + r["ink_bbox"][3]) / 2
        sy, stf = r["staff"]
        if staves[(sy, stf)][0] > cy:                     # above its system's first staff
            r["staff_above"], r["staff_below"] = None, (sy, stf)
        else:
            nxt = min((k for k in staves if k[0] == sy and k[1] > stf), default=None)
            r["staff_below"] = nxt


def _judge_its_place(ink: np.ndarray, r: Dict[str, Any], word: List[Dict[str, Any]], sp: float, hp: float) -> None:
    """The nevers that need the mark's surroundings: letters running on at letter spacing (a word's letter), a frame round it, ink
    on the staff lines, a mark only a text box pointed at. Lowers a reading; never raises one. In place."""
    if r.get("on_staff") and r["pointed_by"]:
        # ink a box named, standing ON the staff's lines: the lines were lifted through it, so its shape is not whole. Never plain,
        # and never called "not a dynamic" from that shape (ROADMAP 2.661 group III: not this lane's to read)
        if r["level"] == REFUSED and r["why"] in ("its_stroke_stands_upright", "no_f_or_p_stroke_in_it", "its_bowl_is_not_at_its_head"):
            r.update(level=UNREAD, why="on_the_staff_lines", spelling=None, candidates=[])
        elif r["level"] == READ and not ON_STAFF_PLAIN_WHEN_WHOLE:
            r.update(level=GUESSED, why="on_the_staff_lines")
    if (NO_STROKE_IN_A_TEXT_BOX_IS_A_WORD and r["level"] == REFUSED and r["why"] == "no_f_or_p_stroke_in_it"
            and (r.get("run_on_pieces") or 0) >= 2 and len([c for c in word if c["texts"]]) * 2 > len(word)):
        # round 4 (a): letters running on, most of them inside a text box of the word reader, not one f or p stroke among them: a word
        # of type. Ink: the pieces, their spacing, no stroke; box: the word reader's text box says the run is type
        r.update(why="letters_of_a_word_of_type")
    if r["level"] == REFUSED:
        return
    if in_a_frame(ink, r["ink_bbox"], sp):
        r.update(level=REFUSED, why="it_stands_in_a_frame", refused_spelling=r.get("spelling"), spelling=None, candidates=[])
        return
    extra = r.get("run_on_pieces") or 0
    if extra >= 2 and (r.get("run_on_in_text") or 0) < 2 and r["level"] in (READ, GUESSED):
        # ink runs on beside it that no text box of the word reader holds: not known to be type. Never plain; not refused
        r.update(level=GUESSED, why="ink_runs_on_beside_it_no_text_box_holds")
        return
    if extra >= 2:
        # letters running on at letter spacing: a word of type -- unless ONE dynamic letter of a larger face ends or starts it
        ends = sorted(word, key=lambda c: c["x0"])
        big = [c for c in word if c["strokes"]]
        lows = [c["h"] for c in word if not c["strokes"]]
        if (r["level"] in (READ, GUESSED) and len(big) == 1 and big[0]["by"] and (big[0] is ends[0] or big[0] is ends[-1]) and lows
                and float(np.median(lows)) <= OTHER_FACE_SHARE * big[0]["h"]):
            bare = "".join(t for _x, t, _w in r.get("letters") or [] if t in ("f", "p"))
            r.update(level=GUESSED, why="a_larger_face_at_the_end_of_smaller_type", spelling=bare, candidates=[bare], of_a_word=True)
            return
        r.update(level=REFUSED, why="a_letter_of_a_line_of_type", refused_spelling=r.get("spelling"), spelling=None, candidates=[])
        return
    if extra == 1 and r["level"] == READ:
        r.update(level=GUESSED, why="one_letter_runs_on_beside_it")
    if r["level"] == READ and not r["pointed_by"]:
        r.update(level=GUESSED, why="only_a_text_box_points_at_it")


def _ink_beside_it_not_read(r: Dict[str, Any], word: List[Dict[str, Any]], bodies: List[Dict[str, Any]], in_a_word: set,
                            sp: float) -> None:
    """It stands by itself -- or it is not whole. Ink at letter spacing beside the mark that a dynamic-letter box names f or p and
    that could not be read as a letter (an f run into the note under it) is part of what was printed there: the mark is never
    plain, and the spelling with that letter added is carried first. The same for ink before the mark that a box names a small
    letter (the m of a face whose m is not shaped like this page's other letters). The ink says something stands there; the BOX names it. In
    place; the neighbour is filed with this mark, not apart."""
    if r["level"] not in (READ, GUESSED):
        return
    x0, y0, x1, y1 = r["ink_bbox"]
    band = dict(y0=y0, y1=y1, h=y1 - y0)
    add = {"left": "", "right": ""}
    for c in bodies:
        if c["letterish"] or not c["by"] or c["k"] in in_a_word or c.get("was_cut") or any(c is w for w in word):
            continue
        top = c["votes"].most_common(1)[0][0] if c["votes"] else None
        small = top in SMALL_BEFORE and not any(t in SMALL_LETTERS for t in (r["spelling"] or ""))
        if (top not in ("f", "p") and not small) or not _level(c, band):
            continue
        # ink that could be a letter: one box holds half of it, it is open, as tall as a letter, and no note's remains
        if (c.get("held", 0.0) < UNREAD_BESIDE_HELD or c["of_a_note"]
                or c["h"] < (SMALL_BESIDE_MIN_H if small else UNREAD_BESIDE_MIN_H) * (y1 - y0)
                or c["area"] / max(1, c["w"] * c["h"]) > (SMALL_NAMED_MAX_FILL if small else STROKED_MAX_FILL)):
            continue
        mid, cmid = (x0 + x1) / 2, (c["x0"] + c["x1"]) / 2
        if cmid > mid and c["x1"] > x1 and c["x0"] - x1 < WORD_SPACE_SPACES * sp and not small:
            add["right"] += top
        elif cmid < mid and c["x0"] < x0 and x0 - c["x1"] < WORD_SPACE_SPACES * sp:
            add["left"] = top + add["left"]
        else:
            continue
        in_a_word.add(c["k"])
        r["pointed_by"] = sorted(set(r["pointed_by"]) | {L["key"] for L in c["by"] if L.get("key")})
    if add["left"] or add["right"]:
        whole = add["left"] + (r["spelling"] or "") + add["right"]
        cands = ([whole] if whole in DYNAMIC_WORDS else []) + [w for w in r["candidates"] if w != whole]
        r.update(level=GUESSED, why="ink_beside_it_that_a_box_names_is_not_read", spelling=cands[0], candidates=cands,
                 unread_beside=add)


# ─────────────────────────────────────────────────────────────────────────────
# whose is a dynamic printed in the gap between two staves (round 2; pure, no call site yet)
# ─────────────────────────────────────────────────────────────────────────────

#: a LEVEL is carried by a part until it changes; an accent (sf, sfz, fz, rf, fp) strikes the one note it stands at
LEVELS = frozenset({"p", "pp", "ppp", "pppp", "mp", "mf", "f", "ff", "fff", "ffff"})


def gap_owner(spelling: Optional[str], voices_below_differ: bool, below_top_comes_in: bool, above_comes_in: bool,
              above_carries: Optional[str], above_strikes_here: Optional[bool] = None,
              below_has_its_own_here: bool = False) -> Dict[str, Any]:
    """Whose is a dynamic printed in the gap between two staves. In a musician's words: it is the staff ABOVE's -- it sits under
    the staff it belongs to -- unless ALL of these hold, and then the TOP VOICE of the staff below may have it:
      (1) the bar below holds two voices (two layers of      page-facts, Sean 2026-12-15 "Dynamics always are under the staff
          different rhythm)                                  unless there are multiple voices"; 2026-12-26 "it belongs to the top
                                                             voice of the measure below"
      (2) that top voice has a note BEGINNING at the mark,   page-facts, Sean 2026-12-26 (Brahms p1 bar 13: "D is oboe. A is
          after rests (a part coming in)                     clarinets. And C and B are bassoons.")
      (3) the staff above has no part coming in there        the same
      (4) the staff below has no like mark of its own        page-facts, Sean 2026-12-26 "there's no reason to restate the same
          under it at that place                             dynamic marking. You only add one if it changes." -- HEDGED
      (5) for a LEVEL: the staff above already carries that  the same (a level is carried until it changes)
          same level
          for an ACCENT: the staff above strikes no note at  OURS from the same words (page-facts 2026-12-27, Sean: "any marking
          the mark                                           relating to a voice can be put above or below, depending on space
                                                             but all of the other factors do apply"): an accent strikes the one
                                                             note it stands at and is printed again at every note it strikes, so
                                                             it is never "already carried"; the staff above keeps it wherever it
                                                             has a note struck there
    Where it is printed (above or below a staff) is not itself a test (Sean 2026-12-27). Where all hold the owner is NARROWED --
    {the staff below's top voice, the staff above} -- for INFER to choose and label blue; it is never DECIDED here. NEVER plain on
    the staff below; never by distance; never where any test is unknown (an unknown counts as not holding). Inputs are the page's
    own readings: voices, onsets and rests of the two bars; the level the upper part carries (its own marks before this one, else
    its part's last dynamic); the marks under the staff below. Pure.
    Dry run 2026-12-27 (12-26 night, his 9 truth pages): moves 1 (Brahms p4 Horn 66 f, his: lower staff), 0 of 270 Litolff gap marks,
    0 of his answers made wrong. Round 3: the 13 Litolff gap sf the round-2 accent never held are held by (4) AND by (5) for an
    accent, each alone (13 of 13: the staff above strikes a note at the sf, and the staff below has its own sf under it there); of
    the 86 gap accents on his pages (Litolff 78, Brahms 8) he keeps all 86 above and every one has a note struck above."""
    if spelling is None or not spelling:
        return {"owner": "above", "narrowed": False, "candidates": ["above"]}
    common = voices_below_differ and below_top_comes_in and not above_comes_in and not below_has_its_own_here
    if spelling in LEVELS:
        held = common and above_carries is not None and above_carries == spelling
    else:
        held = common and above_strikes_here is False
    if not held:
        return {"owner": "above", "narrowed": False, "candidates": ["above"]}
    return {"owner": None, "narrowed": True, "candidates": ["below_top_voice", "above"],
            "why": ("a_part_comes_in_below_and_the_staff_above_already_carries_it" if spelling in LEVELS
                    else "a_part_comes_in_below_and_the_staff_above_strikes_no_note_there")}


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.757: one piece of printed ink is one letter (switch `OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK`, default ON 2027-01-02)
# ─────────────────────────────────────────────────────────────────────────────

LETTER_INK_SWITCH = "OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK"
#: the spellings each letter's ink is compared against (Sean 2026-12-31: "compared to a model of what a single F or a double F looks like, or a
#: triple F"); a model is the mean of the score's own clean printed copies (`letter_molds.clean_copies`), never a drawing
#: sf, fz and fp are models too: an f that stands joined to its s is compared with the score's own "sf", not with "ff"
FAMILIES = {"f": ("f", "ff", "fff", "sf", "fz", "fp"), "p": ("p", "pp", "ppp", "fp")}
#: THE CUTS (ours, set on two plates, may only leave a mark unanswered): the winner's leftover (ink the model does not explain plus model the ink
#: does not fill, over both) is at most MODEL_CEIL, and the next model's leftover is larger by at least MODEL_MARGIN
MODEL_CEIL, MODEL_MARGIN = 0.22, 0.10
#: ... and where the winner holds TWO letters or more: at most this share of the MARK's ink left unexplained ON THE LETTERS' LINE (a third f
#: beside an ff model is a third of the mark, and there may be no fff copy to beat it; NOT tested on a printed fff: our plates hold none)
UNEXPLAINED_MAX = 0.22
#: two pieces of the letters' ink are looked at together (one mark) when they are level and stand closer than this (staff spaces)
MODEL_JOIN_SPACES = 0.5


def letter_ink_enabled() -> bool:
    """`OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK` (ROADMAP 2.757), ON by default since 2027-01-02 (Sean's standing rule of 2026-12-31; 0, false, no or off turn it OFF): each letter of a dynamic is counted from its own ink. NEVER where the
    count would change a bar's answer while a letter of that bar runs into writing nobody read (round 2, `adjudicators.text`). Also (r2, `one_letter_boxed_twice`, no score model needed): two boxes over the same ink, that ink no wider than one letter, are ONE letter."""
    import os
    return os.environ.get(LETTER_INK_SWITCH, "").strip().lower() not in ("0", "false", "no", "off")


def _leftover(q: np.ndarray, model: np.ndarray) -> Tuple[float, float]:
    """The misfit of a mark against a model, BOTH ways: (ink of the mark the model does not explain + ink of the model the mark does not fill) /
    (both inks), one pixel of tolerance, at the best place and size. 0 = the same shape. A score that only counted covered ink would favour the
    bigger model. Both in the copier's frame at its size (`letter_molds.NORM`). Returns (that, the share of the MARK's ink unexplained on the model's own line). Pure."""
    import cv2
    from . import letter_molds as LM
    K = np.ones((3, 3), np.uint8)
    qb = (q > 0.5).astype(np.uint8)
    n_q = int(qb.sum())
    moved = [np.roll(qb, (dy, dx), (0, 1)) for dy in range(-6, 7) for dx in range(-8, 9)]
    grown: Dict[int, np.ndarray] = {}
    best, own = 1.0, 1.0
    for sc in LM.SCALES:
        mm = LM._frame(cv2.resize(model.astype(np.float32), None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR), *LM.DYN_FRAME)
        if mm is None:
            continue
        mb = (mm > 0.5).astype(np.uint8)
        outside = 1 - cv2.dilate(mb, K)
        total = float(n_q + mb.sum()) or 1.0
        rows_of_model = mb.any(axis=1)[:, None]
        unexplained = [int((m & outside).sum()) for m in moved]
        for i in np.argsort(unexplained):
            if unexplained[i] / total >= best:
                break
            if i not in grown:
                grown[i] = cv2.dilate(moved[i], K)
            v = (unexplained[i] + int((mb & (1 - grown[i])).sum())) / total
            if v < best:
                # a further letter stands BESIDE the others, on their line: ink over or under the letters (a note, a slur) is not one
                best, own = v, int((moved[i] & outside & rows_of_model).sum()) / float(n_q or 1)
    return best, own


def letter_groups(ink: np.ndarray, letters: Sequence[Dict[str, Any]], staves: Dict[Tuple[int, int], Sequence[float]], family: str,
                  sizes: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """The printed marks the `family` letter boxes (f or p) point at, each once: the pieces of cleaned ink (staff lines, stems and barlines lifted, so a
    letter a barline cuts is whole) the boxes point at, level pieces closer than MODEL_JOIN_SPACES taken together, cut to where the boxes look.
    Each: {"keys", "box" (page ink bbox), "space", "shape" (the ink in the copier's frame, or None where it does not fit one)}. The boxes only say where
    to look; which ink is the mark is read from the ink. Pure."""
    from . import letter_molds as LM
    sizes = sizes if sizes is not None else page_sizes(ink, letters, staves)
    sp, th, hf, hp = sizes.get("space_px"), sizes.get("line_thickness_px"), sizes.get("f"), sizes.get("p")
    wanted = [L for L in letters if L.get("letter") == family and not L.get("unread")]
    if sp is None or not hf or not hp or not wanted:
        return []
    lines = sorted(y for ys in staves.values() for y in ys)
    out: List[Dict[str, Any]] = []
    for rect in zones([L["bbox"] for L in letters], sp, ink.shape):
        B, taken, notes = clean_zone(ink, rect, [y for y in lines if rect[1] - 3 * sp <= y <= rect[3] + 3 * sp], th, sp)
        lab, bodies = _bodies(B, taken, notes, rect, sp, hf, hp)
        _point(bodies, lab, rect, wanted, [])
        freed = _cut_at_the_neck(bodies, lab, taken, notes, rect, sp, hf, hp)
        if freed:
            _point(freed, lab, rect, wanted, [])
            bodies = bodies + freed
        pcs = sorted((c for c in bodies if c["by"]), key=lambda c: c["x0"])
        groups: List[List[Dict[str, Any]]] = []
        for c in pcs:
            for g in groups:
                if any(c["x0"] - o["x1"] < MODEL_JOIN_SPACES * sp and o["x0"] - c["x1"] < MODEL_JOIN_SPACES * sp and _level(c, o) for o in g):
                    g.append(c)
                    break
            else:
                groups.append([c])
        for g in groups:
            by = {L["key"]: L for c in g for L in c["by"]}
            # where to look: all the boxes cover, a wide one too (the third f of an fff is often only in it); other ink there only makes the match poorer
            looks = [L["bbox"] for L in by.values()]
            wx0, wy0 = int(min(b[0] for b in looks) - 0.2 * sp), int(min(b[1] for b in looks) - 0.2 * sp)
            wx1, wy1 = int(max(b[2] for b in looks) + 0.2 * sp) + 1, int(max(b[3] for b in looks) + 0.2 * sp) + 1
            mask = np.zeros(lab.shape, bool)
            for c in g:
                mask |= lab == c["k"]
            cut = np.zeros_like(mask)
            cut[max(0, wy0 - rect[1]):max(0, wy1 - rect[1]), max(0, wx0 - rect[0]):max(0, wx1 - rect[0])] = True
            mask &= cut
            ys, xs = np.nonzero(mask)
            if not len(xs):
                continue
            m = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            shape = LM._frame(LM._normalize(m, sp), *LM.DYN_FRAME)
            out.append({"keys": sorted(by), "boxes": {k: list(L["bbox"]) for k, L in by.items()}, "space": sp, "shape": shape,
                        "box": [int(rect[0] + xs.min()), int(rect[1] + ys.min()), int(rect[0] + xs.max() + 1), int(rect[1] + ys.max() + 1)]})
    return out


def letter_count(shape: Optional[np.ndarray], family: str, models: Dict[str, np.ndarray], copies: Dict[str, int]) -> Dict[str, Any]:
    """How many f's (or p's) one mark holds, by the model it plainly matches: {"n": 1|2|3|None, "why", "leftover": {spelling: x}}. NEVER an answer
    where the best and the best model of ANOTHER count are close, the best is poor, there is nothing to compare it with, or the winner has under three clean copies. Pure."""
    from . import letter_molds as LM
    out: Dict[str, Any] = {"n": None, "why": "", "leftover": {}}
    have = [w for w in FAMILIES[family] if w in models]
    if shape is None:
        out["why"] = "its_ink_does_not_fit_a_letter_frame"
        return out
    if len(have) < 2:
        out["why"] = "no_two_models_to_tell_apart"
        return out
    got = {w: _leftover(shape, models[w]) for w in have}
    out["leftover"] = {w: round(got[w][0], 3) for w in have}
    ranked = sorted(have, key=lambda w: got[w][0])
    best = ranked[0]
    rivals = [got[w][0] for w in ranked if w.count(family) != best.count(family)]
    if got[best][0] > MODEL_CEIL or (best.count(family) > 1 and got[best][1] > UNEXPLAINED_MAX):
        out["why"] = "matches_no_model_well"
    elif not rivals:
        out["why"] = "no_two_models_to_tell_apart"
    elif rivals[0] - got[best][0] < MODEL_MARGIN:
        out["why"] = "two_models_fit_it_about_alike"
    elif copies.get(best, 0) < LM.MIN_COPIES:
        out["why"] = "the_model_it_matches_has_under_three_clean_copies"
    else:
        out["n"] = best.count(family)
    return out


def letter_models(copies: Dict[str, List[Tuple[np.ndarray, Any]]]) -> Tuple[Dict[str, np.ndarray], Dict[str, int]]:
    """The score's own models of f, ff, fff, p, pp, ppp from the copier's clean copies (`LetterMoldState.copies`, keys `dyn:*`): (mean shape, number
    of copies) by spelling. A model seen fewer than three times may only stop an answer. Pure."""
    from . import letter_molds as LM
    mine = {w: copies["dyn:" + w] for fam in FAMILIES.values() for w in fam if copies.get("dyn:" + w)}
    return LM._mean_shapes(mine, 1), {w: len(v) for w, v in mine.items()}


def letters_ink(ink: np.ndarray, letters: Sequence[Dict[str, Any]], staves: Dict[Tuple[int, int], Sequence[float]], models: Dict[str, np.ndarray],
                copies: Dict[str, int], sizes: Optional[Dict[str, Any]] = None) -> Dict[str, Dict[str, Any]]:
    """For each f or p letter box (the box only says where to look): which printed letter it stands on. Each mark the boxes point at is compared with
    the score's models (`letter_count`); the answer is n letters, and each box takes the one of the n places along the mark's ink nearest it.
    {key: {"piece": the mark's ink box, "slot": x of its letter's place, "why"}}; two boxes with the same piece and slot are ONE printed letter. No
    entry with a slot where the models cannot tell (`why`). A box round the whole mark takes a place no one-letter box of its bar holds,
    so one box round an ff and one on its second f stay two. Pure."""
    out: Dict[str, Dict[str, Any]] = {}
    for fam in FAMILIES:
        for g in letter_groups(ink, letters, staves, fam, sizes):
            got = letter_count(g["shape"], fam, models, copies)
            x0, x1, n = g["box"][0], g["box"][2], got["n"]
            w = (x1 - x0) / n if n else 0.0
            slots = [x0 + (i + 0.5) * w for i in range(n)] if n else []
            # a box standing over half of two letters' places or more is round the mark, not one letter: it takes a place no other box holds
            over = {k: sum(1 for t in slots if min(g["boxes"][k][2], t + w / 2) - max(g["boxes"][k][0], t - w / 2) >= 0.5 * w) for k in g["keys"]}
            taken: Dict[str, set] = {}          # per bar: each bar's boxes are a reading of the mark of their own, counted by that bar
            for k in sorted(g["keys"], key=lambda k: over[k] > 1):
                bar = k.rsplit("/", 1)[0]
                bx = g["boxes"][k]
                slot = None
                if slots:
                    free = [t for t in slots if t not in taken.get(bar, ())] if over[k] > 1 else []
                    slot = min(free or slots, key=lambda t: abs(t - (bx[0] + bx[2]) / 2))
                    taken.setdefault(bar, set()).add(slot)
                out[k] = {"piece": g["box"], "slot": slot, "why": got["why"], "leftover": got["leftover"], "n": n}
    return out


def letter_piece_boxes(ink: np.ndarray, letters: Sequence[Dict[str, Any]], staves: Dict[Tuple[int, int], Sequence[float]]) -> Dict[str, List[float]]:
    """The printed piece each letter box points at (key -> the piece's ink box): the piece holding most of the box's ink (staff lines, stems and
    barlines lifted). A box on no piece has no entry. The box only says where to look. Pure."""
    sizes = page_sizes(ink, letters, staves)
    sp, th, hf, hp = sizes.get("space_px"), sizes.get("line_thickness_px"), sizes.get("f"), sizes.get("p")
    if sp is None or not hf or not hp:
        return {}
    lines = sorted(y for ys in staves.values() for y in ys)
    best: Dict[str, Tuple[int, List[float]]] = {}
    for rect in zones([L["bbox"] for L in letters], sp, ink.shape):
        B, taken, notes = clean_zone(ink, rect, [y for y in lines if rect[1] - 3 * sp <= y <= rect[3] + 3 * sp], th, sp)
        lab, bodies = _bodies(B, taken, notes, rect, sp, hf, hp)
        for L in letters:
            x0, y0, x1, y1 = [int(round(v)) for v in L["bbox"]]
            sub = lab[max(0, y0 - rect[1]):max(0, y1 - rect[1]), max(0, x0 - rect[0]):max(0, x1 - rect[0])]
            for c in bodies:
                n = int((sub == c["k"]).sum())
                if n and n > best.get(L["key"], (0, []))[0]:
                    ys, xs = np.nonzero(lab == c["k"])
                    best[L["key"]] = (n, [float(rect[0] + xs.min()), float(rect[1] + ys.min()), float(rect[0] + xs.max() + 1), float(rect[1] + ys.max() + 1)])
    return {k: v[1] for k, v in best.items()}


#: ROADMAP 2.757 r2 (Sean 2027-01-01, "only allows for one box per dynamic"; to "the same ink boxed twice is one letter, two separate letters stay two": "Yes your wording
#: is better"). Two boxes hold THE SAME INK where this share of the cleaned ink under either lies under both.
SAME_INK_SHARE_OF_BOTH = 0.9
#: ...and that ink is ONE letter only where it is no wider than the widest single letter, in staff spaces, measured on the INK (a box may reach past it onto empty paper:
#: Brahms p19 bar 364, a 4.0-space box on a 2.5-space f). Marks of the 14 answered pages counted by the score's own letters: one letter at most 2.65 (Breitkopf) / 3.00
#: (Litolff) spaces wide, two at least 3.15 / 3.06. Wider than this: cannot tell from width, the boxes stay as they are (a whole ff boxed twice is left alone).
ONE_LETTER_INK_MAX_SPACES = 2.9
#: a speck under this area (spaces squared) does not widen the ink
SPECK_SPACES2 = 0.15
#: a piece of ink the boxes do not touch belongs to the SAME printed mark where its top and its bottom both stand within this of a piece that does (another letter of
#: one dynamic stands level; the letters of a word beside it do not) and the gap between them is under `MARK_GAP_SPACES`
MARK_LEVEL_SPACES = 0.5
MARK_GAP_SPACES = 0.5
#: how far past the boxes the mark is followed, in spaces (wider than an fff)
MARK_REACH_SPACES = 7.0


def _mark_width(clean: np.ndarray, boxed: np.ndarray, sp: float) -> float:
    """ink: how wide the whole printed mark is that has ink in `boxed` -- that ink's pieces, and every piece standing level beside them. Pure."""
    n, lab, stats, _c = cv2.connectedComponentsWithStats(clean.astype(np.uint8), connectivity=8)
    big = [k for k in range(1, n) if stats[k, 4] >= SPECK_SPACES2 * sp * sp]
    inside = np.bincount(lab[boxed], minlength=n)
    # a piece the boxes only clip (3 px of the u of `più` under a wide box) is not what they hold: half of it boxed, or a quarter of what is boxed
    mine = [k for k in big if inside[k] >= 0.5 * stats[k, 4] or inside[k] >= 0.25 * max(1, int(boxed.sum()))]
    left = [k for k in big if k not in mine]
    grew = True
    while grew and mine:
        grew = False
        for k in list(left):
            x, y, w, h = stats[k, :4]
            for o in mine:
                ox, oy, ow, oh = stats[o, :4]
                if (abs(int(y) - int(oy)) <= MARK_LEVEL_SPACES * sp and abs(int(y + h) - int(oy + oh)) <= MARK_LEVEL_SPACES * sp
                        and max(int(x - (ox + ow)), int(ox - (x + w))) < MARK_GAP_SPACES * sp):
                    mine.append(k)
                    left.remove(k)
                    grew = True
                    break
    if not mine:
        return float("inf")
    return float(max(stats[k, 0] + stats[k, 2] for k in mine) - min(stats[k, 0] for k in mine))


def one_letter_boxed_twice(ink: np.ndarray, letters: Sequence[Dict[str, Any]], staves: Dict[Tuple[int, int], Sequence[float]]) -> Dict[str, List[str]]:
    """key -> the other letter boxes that are the SAME printed letter: both hold the same ink (staff lines, stems and barlines lifted) and the whole printed mark it belongs to (followed past the boxes) is no wider than one letter.
    No score model is needed. NEVER two boxes whose ink differs (two letters each have ink the other lacks), never a mark wider than one letter (an ff's second f boxed twice stays two boxes: its first f may have no box). The boxes only say where to look. Pure."""
    sizes = page_sizes(ink, letters, staves)
    sp, th = sizes.get("space_px"), sizes.get("line_thickness_px")
    if sp is None or th is None:
        return {}
    lines = sorted(y for ys in staves.values() for y in ys)
    out: Dict[str, List[str]] = {}
    ordered = sorted(letters, key=lambda L: L["bbox"][0])
    for i, a in enumerate(ordered):
        A = a["bbox"]
        for b in ordered[i + 1:]:
            B = b["bbox"]
            if B[0] >= A[2]:
                break
            if min(A[3], B[3]) <= max(A[1], B[1]):
                continue
            rect = (max(0, int(min(A[0], B[0]) - MARK_REACH_SPACES * sp)), max(0, int(min(A[1], B[1]) - sp)),
                    min(ink.shape[1], int(max(A[2], B[2]) + MARK_REACH_SPACES * sp) + 1), min(ink.shape[0], int(max(A[3], B[3]) + sp) + 1))
            clean = np.asarray(clean_zone(ink, rect, [y for y in lines if rect[1] - 3 * sp <= y <= rect[3] + 3 * sp], th, sp)[0]) > 0

            def under(q):
                m = np.zeros_like(clean)
                m[max(0, int(round(q[1])) - rect[1]):max(0, int(round(q[3])) - rect[1]), max(0, int(round(q[0])) - rect[0]):max(0, int(round(q[2])) - rect[0])] = True
                return m & clean
            u, v = under(A), under(B)
            either = u | v
            n_either = int(either.sum())
            if not n_either or int((u & v).sum()) < SAME_INK_SHARE_OF_BOTH * n_either:
                continue
            if _mark_width(clean, either, sp) > ONE_LETTER_INK_MAX_SPACES * sp:
                continue
            out.setdefault(a["key"], []).append(b["key"])
            out.setdefault(b["key"], []).append(a["key"])
    return out


def file_letter_ink(log: Any, page: int, ink: np.ndarray, staves: Dict[Tuple[int, int], Sequence[float]], models: Dict[str, np.ndarray],
                    copies: Dict[str, int]) -> int:
    """ROADMAP 2.757 (switch `OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK`, default ON 2027-01-02), STAGED GATHER after the page loop: one `Q.DYNAMIC_LETTER_INK`
    row per f or p letter box of the page -- the ink box of the printed mark it stands on and which of that mark's one, two or three letters it is
    (`letters_ink`) -- or an abstention with its `why` where the score's models cannot tell. Decides nothing. Returns the number told."""
    from . import record as R
    from .record import ABSTAIN, Q, READERS
    psub = R.page(int(page))
    rows = {r.subject.to_key(): r for r in log.rows(Q.DYNAMIC_LETTER, psub, scope=R.Scope.SELF_AND_DESCENDANTS)
            if (r.detail or {}).get("bbox_page_px") and (r.detail or {}).get("staff_spacing_px")}
    letters = [{"key": k, "letter": str(r.detail.get("letter") or ""), "bbox": [float(v) for v in r.detail["bbox_page_px"]],
                "score": float(r.score or 0.0), "sp": float(r.detail["staff_spacing_px"]), "unread": r.detail.get("how") == "unread"}
               for k, r in rows.items()]
    told = 0
    twice = one_letter_boxed_twice(ink, letters, staves)
    got = letters_ink(ink, letters, staves, models, copies)
    for key in sorted(set(got) | set(twice)):
        sub = rows[key].subject
        v = got.get(key)
        same = {"same_ink_as": sorted(twice[key])} if key in twice else {}
        if v is None or v["slot"] is None:
            log.abstain(sub, Q.DYNAMIC_LETTER_INK, reader=READERS.DYNAMIC_MARK, frame="page", reason=ABSTAIN.NO_READING,
                        why=v["why"] if v else "no_letter_model_is_asked_of_this_letter", **same)
            continue
        log.observe(sub, Q.DYNAMIC_LETTER_INK, [float(t) for t in v["piece"]], reader=READERS.DYNAMIC_MARK, frame="page",
                    slot_x_page_px=round(float(v["slot"]), 1), **same)
        told += 1
    return told


# ─────────────────────────────────────────────────────────────────────────────
# GATHER: one row per printed mark (round 3; called from `gather.gather_page_claims` with the switch on)
# ─────────────────────────────────────────────────────────────────────────────

#: a mark refused for one of these is a WORD's letters (the word reader owns them; a tr's letters, the trill's): the bar gets no
#: dynamic from those boxes, and the claims pass files them as a word's (round 4 (a): never silent, so never back to the box rules)
REFUSED_AS_A_WORD = frozenset({"a_letter_of_a_line_of_type", "letters_of_a_word_of_type", "a_tr_its_t_upright_and_its_r",
                               "a_letter_of_a_word_the_word_reader_read"})


def _cell_at(cell_boxes: Dict[Tuple[int, int, int], Sequence[float]], staff: Optional[Tuple[int, int]], cx: float) -> Optional[Tuple[int, int, int]]:
    """The bar of `staff` whose page box holds x `cx` (the bar's box, not the mark's)."""
    if staff is None:
        return None
    for (sy, stf, ce), b in sorted(cell_boxes.items()):
        if (sy, stf) == tuple(staff) and b[0] <= cx < b[2]:
            return (sy, stf, ce)
    return None


def _uprights_through(ink: np.ndarray, r: Dict[str, Any], staves: Dict[Tuple[int, int], Sequence[float]], sp: float
                      ) -> List[List[float]]:
    """ink: each upright run of ink inside the mark's x-extent that crosses its staff's five lines top to bottom (a barline -- or a
    stem; which one, the bar boxes say in `reads_of_marks`), with the mark's own ink left and right of it: [[xa, xb, left_px, right_px]]."""
    ys = staves.get(tuple(r["staff"])) if r.get("staff") else None
    if not ys:
        return []
    x0, y0, x1, y1 = (int(v) for v in r["ink_bbox"])
    band = ink[int(ys[0]):int(ys[-1]) + 1, x0:x1 + 1]
    if not band.size:
        return []
    full = band.mean(axis=0) >= UPRIGHT_FULL_SHARE
    sub = ink[y0:y1 + 1, x0:x1 + 1]
    out, x = [], 0
    while x < full.size:
        if full[x]:
            e = x
            while e + 1 < full.size and full[e + 1]:
                e += 1
            out.append([float(x0 + x), float(x0 + e), int(sub[:, :x].sum()), int(sub[:, e + 1:].sum())])
            x = e + 1
        else:
            x += 1
    return out


def _across_the_barline(m: Dict[str, Any], owner: Tuple[int, int, int], cell_boxes: Dict[Tuple[int, int, int], Sequence[float]]
                        ) -> Optional[Tuple[int, int, int]]:
    """round 5 (page fact, Sean 2026-12-27 "Bar 21"): the bar AFTER a barline the mark's ink runs across. Box: the bar boxes say which
    upright is the barline between the owner's bar and the next (an upright the box edge falls on); ink: the barline's own x and the
    mark's ink on each side. The mark is across it when at least half of one letter's share of its ink stands past it. Never by the
    middle of its ink alone; never past a stem."""
    sy, stf, ce = owner
    nb = cell_boxes.get((sy, stf, ce + 1))
    if nb is None:
        return None
    bb = m["ink_bbox"]
    sp = (bb[3] - bb[1]) / max(0.5, float(m.get("height_spaces") or 1.0))
    for xa, xb, left, right in m["uprights_through_it"]:
        if xa - 0.5 * sp <= nb[0] <= xb + 0.5 * sp and left > 0:
            share = right / max(1, left + right)
            m["past_the_barline_share"] = round(share, 2)
            if share >= 1.0 / (2 * max(1, len(m["spelling"]))):
                return (sy, stf, ce + 1)
    return None


def reads_of_marks(marks: Sequence[Dict[str, Any]], cell_boxes: Dict[Tuple[int, int, int], Sequence[float]]) -> List[Dict[str, Any]]:
    """Each mark as one page read in lane 2.665's shape (`kind` dynamic / word / silent, `letters` = the letter boxes that pointed at
    it, `bbox`, `owner` = the bar of the staff it stands under at its ink centre), carrying this reader's own facts: `level`,
    `candidates`, `staff_above`, `staff_below`, `gap_below` (the bar of the staff below at its centre), `on_staff`. A READ or GUESSED
    mark is a dynamic; a mark refused as a word's letter is a word; an UNREAD mark, or one refused for any other reason, is SILENT
    (the bar is then decided as today: connect, never guess). Marks no letter box pointed at are not reads (nothing to connect).
    Pure."""
    out: List[Dict[str, Any]] = []
    for m in marks:
        keys = list(m.get("pointed_by") or ())
        if not keys:
            continue
        bb = [float(v) for v in m["ink_bbox"]]
        cx = (bb[0] + bb[2]) / 2
        lv = m.get("level")
        r: Dict[str, Any] = {"letters": sorted(keys), "bbox": bb, "place_bbox": bb, "why": m.get("why"), "level": lv,
                             "staff": tuple(m["staff"]) if m.get("staff") else None, "on_staff": bool(m.get("on_staff")),
                             "staff_above": tuple(m["staff_above"]) if m.get("staff_above") else None,
                             "staff_below": tuple(m["staff_below"]) if m.get("staff_below") else None,
                             "boxes_say": m.get("boxes_say"), "strokes": len(m.get("strokes") or ()) if isinstance(m.get("strokes"), list) else m.get("strokes")}
        r["owner"] = _cell_at(cell_boxes, r["staff"], cx)
        if A_DYNAMIC_ACROSS_A_BARLINE_IS_THE_NEXT_BARS and r["owner"] and m.get("uprights_through_it") and m.get("spelling"):
            nxt = _across_the_barline(m, r["owner"], cell_boxes)
            if nxt is not None:
                r.update(owner=nxt, across_the_barline=True)
        r["gap_below"] = _cell_at(cell_boxes, r["staff_below"], cx) if (r["staff_above"] and r["staff_below"] and not r["on_staff"]) else None
        if lv in (READ, GUESSED) and m.get("spelling"):
            r.update(kind="dynamic", spelling=m["spelling"], candidates=list(m.get("candidates") or [m["spelling"]]))
            if r["owner"] is None:
                r.update(kind="silent", why="no_bar_under_it")
        elif lv == REFUSED and m.get("why") in REFUSED_AS_A_WORD:
            r.update(kind="word")
        else:
            r.update(kind="silent")
        out.append(r)
    return out


def file_page(log: Any, page: int, gray: Optional[np.ndarray]) -> List[Dict[str, Any]]:
    """GATHER (switch on): read the page's dynamics once (`page_marks`) and file one `Q.DYNAMIC_PAGE_READ` row per mark on its SYSTEM
    -- a dynamic observed with its spelling, a word observed as `""`, a silence abstained with its why -- in lane 2.665's shape, with
    this reader's level, candidates and gap. Returns the reads (the claims pass uses them). Decides no bar; files nothing when no
    letter is on the page."""
    from . import record as R
    from .record import ABSTAIN, Q, READERS
    psub = R.page(int(page))
    rows = [r for r in log.rows(Q.DYNAMIC_LETTER, psub, scope=R.Scope.SELF_AND_DESCENDANTS)
            if (r.detail or {}).get("bbox_page_px") and (r.detail or {}).get("staff_spacing_px")]
    if not rows:
        return []
    if gray is None:
        for s in sorted({r.subject.system for r in rows}):
            log.abstain(R.system(int(page), s), Q.DYNAMIC_PAGE_READ, reader=READERS.DYNAMIC_MARK, frame="page",
                        reason=ABSTAIN.READER_UNAVAILABLE, note="no page raster")
        return []
    letters = []
    for r in rows:
        d = r.detail or {}
        letters.append({"key": r.subject.to_key(), "letter": str(d.get("letter") or ""), "bbox": [float(v) for v in d["bbox_page_px"]],
                        "score": float(r.score or 0.0), "sp": float(d["staff_spacing_px"]), "unread": d.get("how") == "unread"})
    texts = []
    for w in log.rows(Q.DIRECTION_WORD, psub, scope=R.Scope.SELF_AND_DESCENDANTS):
        d = w.detail or {}
        if d.get("bbox_page_px"):
            texts.append({"key": w.subject.to_key(), "bbox": [float(v) for v in d["bbox_page_px"]], "text": str(w.value or ""),
                          "read": True, "category": d.get("category")})
    for w in log.refusals(Q.DIRECTION_WORD, psub, scope=R.Scope.SELF_AND_DESCENDANTS):
        d = w.detail or {}
        if d.get("bbox_page_px") and getattr(w, "reason", None) == ABSTAIN.NO_READING:
            texts.append({"key": w.subject.to_key(), "bbox": [float(v) for v in d["bbox_page_px"]], "text": d.get("word_there"), "read": False,      # `word_there` (ROADMAP 2.722): the shape of a word stands there
                          "readings": d.get("readings") or []})
    staves: Dict[Tuple[int, int], List[float]] = {}
    for r in log.rows(Q.STAFF_LINES, psub, scope=R.Scope.SELF_AND_DESCENDANTS):
        staves[(r.subject.system, r.subject.staff)] = [float(y) for y in r.value]
    cell_boxes: Dict[Tuple[int, int, int], List[float]] = {}
    for r in log.rows(Q.CELL_BOX, psub, scope=R.Scope.SELF_AND_DESCENDANTS):
        if isinstance(r.value, (list, tuple)) and len(r.value) == 4:
            cell_boxes[(r.subject.system, r.subject.staff, r.subject.cell)] = [float(v) for v in r.value]
    res = page_marks(gray < DLI.INK_BELOW, letters, texts, staves)
    if letter_ink_enabled():                              # ROADMAP 2.757: which printed piece each letter box stands on, for the word reader's rule 5
        pieces = letter_piece_boxes(gray < DLI.INK_BELOW, letters, staves)
        for x in letters:
            x["ink"] = pieces.get(x["key"])
    sys_of_key = {x["key"]: R.Subject.from_key(x["key"]).system for x in letters}
    reads = reads_of_marks(res.get("marks") or (), cell_boxes)
    from . import page_words as _page_words
    if _page_words.enabled():                             # ROADMAP 2.722: what stands inside a known word is the word's
        reads = _page_words.the_words_letters(reads, letters, texts)
    if res.get("silent"):
        for s in sorted(set(sys_of_key.values())):
            log.abstain(R.system(int(page), s), Q.DYNAMIC_PAGE_READ, reader=READERS.DYNAMIC_MARK, frame="page",
                        reason=ABSTAIN.NO_READING, kind="silent", why=res["silent"], letters=sorted(k for k, v in sys_of_key.items() if v == s))
        return []
    for i, r in enumerate(reads):
        s = r["owner"][0] if r.get("owner") else (r["staff"][0] if r.get("staff") else sys_of_key[r["letters"][0]])
        sub = R.system(int(page), s)
        cell = (lambda c: ("cell/%d/%d/%d/%d" % ((int(page),) + tuple(c))) if c else None)
        detail = dict(read=i, kind=r["kind"], level=r.get("level"), letters=r["letters"], bbox_page_px=r.get("bbox"),
                      place_bbox_page_px=r.get("place_bbox"), why=r.get("why"), owner=cell(r.get("owner")), gap_below=cell(r.get("gap_below")),
                      staff=list(r["staff"]) if r.get("staff") else None, staff_above=list(r["staff_above"]) if r.get("staff_above") else None,
                      staff_below=list(r["staff_below"]) if r.get("staff_below") else None, on_staff=r.get("on_staff"),
                      candidates=r.get("candidates"), boxes_say=r.get("boxes_say"), strokes=r.get("strokes"),
                      space_page_px=res.get("space_px"), switch=SWITCH)
        detail = {k: v for k, v in detail.items() if v is not None}
        if r["kind"] == "silent":
            log.abstain(sub, Q.DYNAMIC_PAGE_READ, reader=READERS.DYNAMIC_MARK, frame="page", reason=ABSTAIN.NO_READING, **detail)
            continue
        row = log.observe(sub, Q.DYNAMIC_PAGE_READ, r.get("spelling") if r["kind"] == "dynamic" else "",
                          reader=READERS.DYNAMIC_MARK, frame="page", **detail)
        if r["kind"] == "dynamic" and r.get("gap_below") and r.get("owner"):
            # the domain of the gap rule: the bar of the staff below at the mark's ink centre (ink), the page read it is
            log.observe(R.Subject(R.Kind.CELL, page=int(page), system=r["gap_below"][0], staff=r["gap_below"][1], cell=r["gap_below"][2]),
                        Q.DYNAMIC_IN_A_GAP, r["spelling"], reader=READERS.DYNAMIC_MARK, frame="page", page_read_row=row.id,
                        owner=detail["owner"], bbox_page_px=r["bbox"], level=r.get("level"), space_page_px=res.get("space_px"))
    return reads
