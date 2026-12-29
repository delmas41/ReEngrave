"""ROADMAP 2.386 (flag `OMR_STEM_GROUP_BY_INK`, default ON since 2026-12-06): THE HEADS A STEM CARRIES ARE THE HEADS ITS INK TOUCHES, NOT THE HEADS ITS BOX OVERLAPS.
STAGED ADJUDICATE (`Q.STEM_DIRECTION`, `rhythm.adjudicate_stem_direction`). LEGACY is untouched.

THE CAUSE (step 0 of 2.386, 22 heads of the 142 that got no stem): the direction verdict says one way and the head's only stem by ink runs the other,
so the beam count (which looks only the verdict's way) finds no stem. The verdict is worked out from the stem group by `_project`: the CV finder's
stem BOX against every notehead BOX it overlaps. A box the detector drew wider than any head (456 px against a head's 148: Litolff p6 0/7/0, glyph 18,
which a down stem's foot grazes) or a neighbour's head the box merely overlaps joins the group, the group's extent runs past the stem's foot, and a
stem hanging from its head's left reads "up". The rule "stems join heads by ink, never by box" (CLAUDE section 4, Sean 2026-11-18) was not applied
to the group.

THE RULE, as a musician says it: a stem carries the heads its ink touches -- the head it hangs from or rises from, and the chord mates it runs through.
A head only the stem's BOX overlaps is not on it, so it does not tell which way the stem runs. The stem's direction is where it runs past the heads
on it.
NEVER: a head whose ink the stem touches is never dropped (a chord keeps every head on its stem); a head whose stem cannot be told (two stems fit,
several_stems) is kept, not dropped; this head is never dropped, and where its own ink holds no stem the group is left as the boxes made it; and
nothing here writes a value -- it can only move a direction, and only where the box group and the ink group disagree.

Pure functions; the wiring and the flag are in `rhythm.adjudicate_stem_direction`.
"""
from __future__ import annotations

import os
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import beam_strokes as BS

ENV = "OMR_STEM_GROUP_BY_INK"


def enabled() -> bool:
    """`OMR_STEM_GROUP_BY_INK` (ROADMAP 2.386), default ON since 2026-12-06 (Sean: "Land stems now."); 0/false/no/off disables. ADJUDICATE (`Q.STEM_DIRECTION`)."""
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


#: ROADMAP 2.386 r8: the `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` reasons that say the box's ink is NOT a head's (the end of a beam, a fragment cut by the crop). A refusal that says
#: the ink IS a head's but another box already carries it (`stacked_head_duplicate`, `same_side_second`, `head_cut_piece`) is not in the list.
NOT_HEAD_INK_REASONS = frozenset({"is_a_beam_piece", "clipped_fragment", "is_the_beam_at_a_stems_end", "is_the_flag_at_a_stems_end", "less_than_half_a_heads_ink", "is_a_blot_at_a_stems_end"})      # 2.687 r5: the beam's ink at a stem's end


#: ROADMAP 2.386 r9: the refusals that say "another box already holds this same head". Such a box is left out of a stem's group only where the head it duplicates stands in the
#: group itself (`holds_a_head_of_its_own`): the head is then counted once, and the duplicate's taller box (a head box that also took the stem and the flag) no longer
#: stretches the group. A duplicate with no head of its own beside it IS the head (Litolff 12/0/3/2) and stays.
DUPLICATE_REASONS = frozenset({"stacked_head_duplicate"})


def holds_a_head_of_its_own(box: Sequence[float], others: Sequence[Sequence[float]]) -> bool:
    """Does the (x, y, w, h) `box` hold, wholly, the box of one of `others`? (A duplicate's box takes in the head it doubles.)"""
    x, y, w, h = (float(v) for v in box[:4])
    for o in others:
        ox, oy, ow, oh = (float(v) for v in o[:4])
        if ox >= x - 0.1 * ow and oy >= y - 0.1 * oh and ox + ow <= x + w + 0.1 * ow and oy + oh <= y + h + 0.1 * oh:
            return True
    return False


def _stems_of(strokes: Sequence[BS.StrokeView], head_box: Sequence[float]) -> Tuple[Set[int], str]:
    """(ordinals of the strokes `stems_by_ink` finds for this head with no direction given, why-none). `why` is "" where one was found."""
    got = BS.stems_by_ink(strokes, head_box, None)
    return {o for st, _sd in got["stems"] for o in _pieces_of(strokes, st)}, str(got.get("why") or "")


def _pieces_of(strokes: Sequence[BS.StrokeView], stem: BS.StrokeView) -> Set[int]:
    """The ordinals of every stroke that is part of this stem's ink. `stems_by_ink` follows a stem across a crossing to its far end and hands back ONE
    view (the union box, the far piece's ordinal), so two heads on one stem can be given two different ordinals (2.386 r7, Litolff p6 6/1/7/6: the
    stem of glyph 1 is stroke 9; glyph 15 finds the same stem followed up through glyph 1's head to stroke 12). A stem is told apart from another by
    the ink pieces it holds, never by the one ordinal its chain happens to end on. A vertical piece inside the union box is part of it; the test errs
    toward 'the same stem', which keeps a head -- never drops one."""
    x, y, w, h = stem.box
    sp = stem.space_px if stem.space_px > 0 else 1.0
    out = {stem.ordinal}
    for s in strokes:
        if s.kind != "vertical" or s.length > BS.STEM_MAX_SPACES:
            continue
        if s.box[0] >= x - 0.1 * sp and s.box[0] + s.box[2] <= x + w + 0.1 * sp and s.box[1] >= y - 0.1 * sp and s.box[1] + s.box[3] <= y + h + 0.1 * sp:
            out.add(s.ordinal)
    return out


def _claimed_upright_touches(strokes: Sequence[BS.StrokeView], head_box: Sequence[float]) -> bool:
    """An upright another mark has claimed (an accidental's box over a chord mate's stem) touches this head's ink: its stem is held, not absent, so
    the head is not shown to be off this stem (rule 8: cannot tell is not 'not on it')."""
    reach = BS._head_reach(strokes, head_box)
    return any(v.kind in ("owned", "contested") and v.length >= BS.SHORT_STEM_SPACES and any(j in reach for j, _c in v.touches) for v in strokes)


# ── ROADMAP 2.386 r10 (flag `OMR_STEM_GROUP_KEEPS_A_HEAD_BESIDE_ITS_STEM`, default ON since 2026-12-07): A HEAD A HAIR FROM THE STEM IS NOT SHOWN TO BE OFF IT ───────────
#
# CAUSE (Litolff p16 16/1/8/8, glyph 0, the bottom head of a three-note chord on ledger lines, a real G3 by the crop; found by the frozen read after r9's
# landing): the printed head and the printed stem are ONE piece of ink on the page (checked on the page's binary: one connected component). The stroke map
# cuts a merged Litolff head from its stem and leaves a 1-2 px sliver between the head's body (stroke 6, 0.12 sp from the stem) and the stem's own stroke
# (stroke 7), so the two do not "touch" in the map. `beam_strokes.stems_by_ink` bridges a hair of paper like that (0.35 sp) -- but not for a stroke longer
# than a stem's usual 8 sp ("only the ink's own contact with the head makes it one, never a bridge"), and this chord's stem is 8.125 sp (G3 to C5 on one
# stem). So the head's ink finds no stem, `heads_on_this_stem` read "no upright touches its ink" as "not on this stem" and dropped it; the group (the chord's
# two other heads) then ran past its foot the other way ("down" for a stem that rises), the chord split in two voices, and the bottom head took no stem value.
# Process lesson: `heads_on_this_stem` took the stroke map's "no contact" for a measurement of the ink, and a map that cuts a head from its stem by a sliver
# cannot say that; the drop test needs the same hair `stems_by_ink` allows, with the length guard (which is about FINDING a stem, not about whether a head
# stands on one) left out.
#
# THE RULE, as a musician says it: a head that stands against the stem, a hair from its ink, is on that stem. It is not shown to be off it because the
# scan left a thread of paper between them.
# NEVER: not over blank paper (a head whose ink stands further than a hair from the stem, or not level with it, is dropped as before); nothing is added to
# any group a head's own ink or the stem's has not already put there (it only keeps a head the r9 rule would drop); it writes no value and moves no direction
# by itself -- it only leaves the box group as the boxes made it, where the ink search could not tell. The 0.35 sp is `beam_strokes.ONE_STEM_BRIDGE_MAX_GAP_SPACES`
# (two plates: it NARROWS ONLY, i.e. here keeps a head, never drops one).
ENV_HAIR = "OMR_STEM_GROUP_KEEPS_A_HEAD_BESIDE_ITS_STEM"


def hair_enabled() -> bool:
    """`OMR_STEM_GROUP_KEEPS_A_HEAD_BESIDE_ITS_STEM` (ROADMAP 2.386 r10), default ON since 2026-12-07 (Sean: "Land it"); 0/false/no/off disables. ADJUDICATE (`Q.STEM_DIRECTION`)."""
    return os.environ.get(ENV_HAIR, "1").strip().lower() not in ("0", "", "false", "no", "off")


def stands_a_hair_from_the_stem(strokes: Sequence[BS.StrokeView], head_box: Sequence[float], stem_pieces: Set[int]) -> bool:
    """Does the ink of the head at `head_box` (its own strokes, `beam_strokes._head_ink_ordinals`) stand within a hair of one of the stem's pieces, level
    with it? The same hair and the same 'level' `beam_strokes._bridged` uses to find a stem; no stroke length guard."""
    own = BS._head_ink_ordinals(strokes, head_box)
    ink = [s.box for s in strokes if s.ordinal in own]
    if not ink:
        return False
    hh = float(head_box[3])
    for s in strokes:
        if s.ordinal not in stem_pieces or s.kind != "vertical":
            continue
        sp = s.space_px if s.space_px > 0 else 1.0
        for b in ink:
            if min(s.box[1] + s.box[3], b[1] + b[3]) - max(s.box[1], b[1]) < 0.4 * min(hh, b[3]):
                continue                                    # not level with the head's ink
            gap = max(0.0, max(s.box[0], b[0]) - min(s.box[0] + s.box[2], b[0] + b[2]))
            if gap <= BS.ONE_STEM_BRIDGE_MAX_GAP_SPACES * sp:
                return True
    return False


def heads_on_this_stem(strokes: Sequence[BS.StrokeView], head_box: Sequence[float],
                       group: Sequence[Tuple[object, Sequence[float]]]) -> Optional[List[object]]:
    """Of `group` ([(key, head box)], the heads the finder's stem box overlaps, this head among them), the keys of those whose ink holds THIS head's
    stem; None where nothing can be said (this head's own ink holds no stem, or nobody would be dropped).

    A head is dropped only on a positive answer: its ink holds a stem of its own and not this one, or no upright touches its ink at all. A head whose
    stems the ink search cannot tell apart (`several_stems`) stays."""
    mine, why = _stems_of(strokes, head_box)
    if not mine:
        return None
    keep: List[object] = []
    dropped = False
    for key, box in group:
        if tuple(float(v) for v in box[:4]) == tuple(float(v) for v in head_box[:4]):
            keep.append(key)
            continue
        theirs, why_g = _stems_of(strokes, box)
        if theirs & mine or (not theirs and why_g == "several_stems") or (not theirs and _claimed_upright_touches(strokes, box)) \
                or (not theirs and hair_enabled() and stands_a_hair_from_the_stem(strokes, box, mine)):
            keep.append(key)
        else:
            dropped = True
    return keep if dropped else None


def direction_by_ink(stem_box: Sequence[float], boxes: Sequence[Sequence[float]]) -> str:
    """The stem's direction from the heads on it: up where it runs further above them than below (the same comparison `transcribe._stem_direction`
    makes -- never a second rule for direction). `stem_box` and `boxes` are (x, y, w, h)."""
    if not boxes:
        return ""      # a stem with no head on it tells no direction (rule 8); never "up"/"down" by default
    sy, sh = float(stem_box[1]), float(stem_box[3])
    top = min(float(b[1]) for b in boxes)
    bottom = max(float(b[1]) + float(b[3]) for b in boxes)
    return "up" if (top - sy) > ((sy + sh) - bottom) else "down"


# ── ROADMAP 2.386 r3 (flag `OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG`, default OFF): A STEM THAT ENDS WITHIN ITS HEADS TELLS NO DIRECTION ─────────────────
#
# CAUSE (the 25 heads whose verdict and ink disagree, 15 left after the group-by-ink rule): the finder's stem box stops at the end heads of its chord (or
# double stop) -- it runs from the top head's top to the bottom head's bottom and no further, Brahms p16 0/10/2/5: above the group -0.01 sp, below
# -0.23 sp. `transcribe._stem_direction` compares "above" with "below" and answers up where above is the larger, so two numbers that are both zero
# within the scan's noise still give an answer ("up", whichever is the less negative): a fallback that turns "cannot tell" into an answer (rule 8).
# MEASURED on the step-0 rows, in staff spaces past the group's extent: ties (both ends) -0.65..+0.03 on 15 heads (up to 0.55 on one); a stem that
# really leaves its heads runs past them by 0.90 sp or more on every other head (0.90, 0.93, 1.13, 1.20, ...). Nothing between 0.55 and 0.90; the cut
# sits between them and NARROWS ONLY (this is a number from two plates, CLAUDE section 4).
#
# THE RULE, as a musician says it: a stem tells which way it runs by where it goes past the heads on it. A stem that ends where its heads end tells
# nothing -- the head's stem is then found by its ink, whichever end the free tip is.
# NEVER: where the stem runs a clear space past its heads either way, the old answer stands unchanged; this only ever turns an answer into "cannot tell",
# never "cannot tell" into an answer, and it writes no value.
ENV_OVERHANG = "OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG"
#: staff spaces a stem must run past the heads on it (either end) to tell its direction; between the measured tie (<= 0.55) and real overhang (>= 0.90).
OVERHANG_MIN_SPACES = 0.7


def overhang_enabled() -> bool:
    """`OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG` (ROADMAP 2.386 r3), default OFF (1/true/yes/on). ADJUDICATE (`Q.STEM_DIRECTION`)."""
    return os.environ.get(ENV_OVERHANG, "").strip().lower() in ("1", "true", "yes", "on")


def space_of(strokes: Sequence[BS.StrokeView]) -> float:
    """The cell's staff space in canonical px (the median over its strokes' own); 0.0 where none is filed."""
    sp = sorted(s.space_px for s in strokes if s.space_px > 0)
    return sp[len(sp) // 2] if sp else 0.0


def runs_past(stem_box: Sequence[float], boxes: Sequence[Sequence[float]], space_px: float) -> bool:
    """Does the stem run past the heads on it, at either end, by at least `OVERHANG_MIN_SPACES`? (x, y, w, h) boxes."""
    sy, sh = float(stem_box[1]), float(stem_box[3])
    top = min(float(b[1]) for b in boxes)
    bottom = max(float(b[1]) + float(b[3]) for b in boxes)
    above, below = (top - sy) / space_px, ((sy + sh) - bottom) / space_px
    return max(above, below) >= OVERHANG_MIN_SPACES


# ── ROADMAP 2.386 r4: ...EXCEPT WHERE A BEAM SITS AT ONE END OF THE STEM ───────────────────────────────────────────────────────────────────────────
#
# CAUSE (Sean's 24 tiles, 2026-12-03: six real notes lost, Litolff p6 6/1/7/6, 6/1/7/4, 6/0/6/11 ...): in a beamed group the stem ENDS AT ITS BEAM, and on
# a chord whose lower head sits at that end the stem box stops where the beam starts -- no clear space past the heads, though the stem has a plain tip.
# Withdrawing the direction left each head of the stem to find the stem on its own: the upper head still read its beam (eighth), the lower found the
# stem running the other way with no beam there (quarter), and a stem whose heads disagree writes no chord at all (`chord_value_undecided`).
# THE RULE, as a musician says it: a stem that ends at a beam has its tip there, whatever the heads do at its ends; the beam says which way it runs.
# NEVER: not where beams stand at both ends or neither (nothing tells); not over a different old answer (a beam that disagrees with it withdraws the
# answer, as before); it moves no value, it only keeps a direction the ink already supports.
def _beam_tip(strokes: Sequence[BS.StrokeView], head_box: Sequence[float]):
    """(side, tip_y, space_px) where the one stem the head's ink holds ends at a beam at exactly one of its two ends; None otherwise."""
    got = BS.stems_by_ink(strokes, head_box, None)
    ords = {st.ordinal: st for st, _sd in got["stems"]}
    if len(ords) != 1:
        return None
    v = next(iter(ords.values()))
    at = []
    for sd in ("up", "down"):
        far = BS._chain(strokes, v, sd)
        y = BS._far_end(far, sd)[1]
        if BS._ends_at_a_beam(strokes, far, y):
            at.append((sd, y, far.space_px if far.space_px > 0 else 1.0))
    return at[0] if len(at) == 1 else None


def tip_by_beam(strokes: Sequence[BS.StrokeView], head_box: Sequence[float]) -> Optional[str]:
    """"up" / "down" where the one stem the head's ink holds ends at a beam at exactly one of its two ends; None otherwise (no stem, several, none or both)."""
    got = _beam_tip(strokes, head_box)
    return got[0] if got else None


# ── ROADMAP 2.386 r5: ...AND THE FLAT INK AT A STEM'S FOOT IS NOT A BEAM WHERE IT SPANS TWO STEMS CLOSER THAN A HEAD IS WIDE ──────────────────────────
#
# CAUSE (Sean's tile 2, Brahms p16 0/11/2, head glyph 12: "a dotted quarter"; the overhang flag wrote a dotted eighth, off wrote it right): the stem
# hangs from head 12 and ends at the lower head of a second voice whose own stem stands 0.35 sp beside it (strokes 29 and 30). That head's ink (stroke 27,
# flat, 0.6 sp thick, 1.5 sp long, touching both stems) is read as a BEAM at the foot (`_ends_at_a_beam`: a flat stroke of beam thickness the stem
# touches). The boxed direction said "up" (the group's extent runs the other way: two voices, one box), the beam said "down", they disagreed, the
# answer was withdrawn, and each head then searched its stem by ink and counted that head ink as a beam: an eighth. Off, the wrong "up" sent the beam
# search to the free top, where there is none: a quarter, right by accident.
# THE RULE, as a musician says it: flat ink that spans two stems standing closer together than a head is wide is a head's ink, not a beam (beamed
# notes stand a head's width or more apart). A stem whose only "beam" is that ink has no beam tip, so the withdrawal has nothing to stand on and the
# old answer stands as it did before this flag.
# NEVER: not where the flat ink joins stems a head's width or more apart (a beam); it does not tell the direction (the old answer stands, right or
# wrong) and it writes no value; the head ink's own claim (`stroke_owner`) and the beam reader's refusal of it are not touched here.
#: staff spaces: two stems nearer than this are one chord's (two voices on one head column), never two notes of a beamed group.
TWO_STEMS_ONE_HEAD_SPACES = 1.0
#: staff spaces: the flat ink counts as at the stem's end when the end is within a head's height of it (the head's ink sits at the foot, not on the tip).
HEAD_HEIGHT_SPACES = 1.0


def _centre_x(v: BS.StrokeView) -> float:
    return v.box[0] + v.box[2] / 2.0


def flat_ink_spans_close_stems(strokes: Sequence[BS.StrokeView], stem: BS.StrokeView, end_y: float) -> bool:
    """Does the flat ink at `stem`'s end (the stroke `_ends_at_a_beam` takes for a beam) also touch another upright standing nearer than a head is wide?"""
    sp = stem.space_px if stem.space_px > 0 else 1.0
    touching = {j for j, _c in stem.touches}
    by_o = {s.ordinal: s for s in strokes}
    for s in strokes:
        if not (s.ordinal in touching and s.kind == "horizontal" and BS.BEAM_MIN_THICKNESS_SP <= s.thickness <= BS.BEAM_ONE_MAX_THICKNESS_SPACES
                and s.box[1] - HEAD_HEIGHT_SPACES * sp <= end_y <= s.box[1] + s.box[3] + HEAD_HEIGHT_SPACES * sp):
            continue
        for j, _c in s.touches:
            o = by_o.get(j)
            if o is None or o.ordinal == stem.ordinal or o.kind != "vertical" or o.length < 1.5:        # a stem, not a tick
                continue
            if abs(_centre_x(o) - _centre_x(stem)) < TWO_STEMS_ONE_HEAD_SPACES * sp:
                return True
    return False


def tip_ink_is_a_head(strokes: Sequence[BS.StrokeView], head_box: Sequence[float]) -> bool:
    """True where the one stem the head's ink holds ends, at exactly one end, at flat ink that spans two close stems (a head's, not a beam)."""
    got = BS.stems_by_ink(strokes, head_box, None)
    ords = {st.ordinal: st for st, _sd in got["stems"]}
    if len(ords) != 1:
        return False
    v = next(iter(ords.values()))
    for sd in ("up", "down"):
        far = BS._chain(strokes, v, sd)
        if flat_ink_spans_close_stems(strokes, far, BS._far_end(far, sd)[1]):
            return True
    return False


# ── ROADMAP 2.409 (flag `OMR_SWITCH_BOUNDARIES_KEEP_REAL_NOTES`, default ON): A NEIGHBOUR'S STEM BESIDE A HEAD TELLS THIS HEAD NO DIRECTION, AND TAKES NONE AWAY ─────────────────
#
# CAUSE (Litolff p7 `glyph/7/0/7/4/4`, a real eighth D5 in an octave group, lost since `OMR_STEM_GROUP_BY_INK` went ON; STAGED ADJUDICATE `Q.STEM_DIRECTION`; read on the
# 20261208-night slices): the head stands between two stems -- its own, flush at its left edge (045839), and the stem of the head to its right (045838), which lies wholly past this
# head's box. The finder's box-stems list BOTH for the head. 2.386 r6 asks of each: does a head whose ink holds THIS head's stem stand on it? For the neighbour's stem the answer is no,
# correctly ("a stem with no head on it tells no direction"), but the caller took that "" as the head's OWN answer, so `Q.STEM_DIRECTION` abstained `stem_has_no_head`,
# `stem_by_side` could not use a direction and narrowed `two_stems`, the beam count looked at both ends of the long stem (the octave chord's ledger rungs read as beam stubs) and
# the note was not written (duration `beams_ambiguous`).
# THE RULE, as a musician says it: a stem stands on the head whose ink it touches; a neighbour's stem beside a head is the neighbour's, and it neither gives this head a direction nor
# takes away the one its own stem gives it. NEVER the head's only stem: where every stem of the head is one that no head on it holds, the head still tells no direction.
# CONVENTION ASSUMED (Sean 2026-11-18: stems join the head whose ink they touch): the stem past a head whose own stem stands at its edge belongs to the next head;
# WHAT WOULD FALSIFY IT: a head with two real stems (a divisi unison) where one of them has no other head on it. NOT CONFIRMED beyond Litolff p7.
ENV_KEEP_REAL = "OMR_SWITCH_BOUNDARIES_KEEP_REAL_NOTES"


def keep_real_notes_enabled() -> bool:
    """`OMR_SWITCH_BOUNDARIES_KEEP_REAL_NOTES` (ROADMAP 2.409), default ON (Sean 2026-12-08 "Land on"; unset = ON, 0/false/no/off/empty disables). ADJUDICATE (`Q.STEM_DIRECTION`)."""
    return os.environ.get(ENV_KEEP_REAL, "1").strip().lower() not in ("0", "", "false", "no", "off")
