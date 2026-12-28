"""ROADMAP 2.274 step 2 -- THE WITNESSED PAGE-INK ARC RUNS BOUND TO NOTES AND WRITTEN, ONE ARC EACH. PATH: STAGED. PURE helpers: no pipeline import, no row filed,
nothing decided by itself. The callers are `adjudicators/ownership.adjudicate_page_arc_binding` (ADJUDICATE, flag ON) and `export._pair_arcs` / `_place_arcs`
(EXPORT, flag ON). Registered in `reach.NOT_A_STAGE`.

Sean 2026-11-08 ("Try 1"): take ONLY the page-ink runs a detector arc box agrees with (WITNESSED: 0 fakes of 20 seeded on the round-4 hold-out), bind each run's two ends to
notes, and write each as ONE arc. A run no detector box witnesses (about 4.8 fakes a page, step 1) is NOT written in this step.

`OMR_PAGE_ARC_WRITE` (default ON since 2.305's landing, deny-list; `=0` opts out). It also turns the step-1 reader on in GATHER (`page_arcs.enabled`): the flag needs the
`Q.PAGE_ARC` rows. Opted out, the decision files nothing and EXPORT reads nothing (the pre-2.274 file; tests + the gates in FINDINGS).

THE RULE THAT OWNS EACH VALUE (CLAUDE §6, "name the rule that owns the value"):
  * the arc and its extent: page-facts "Arcs and hairpins are READ PAGE-WIDE ... a detector box is only a witness" (2026-10-30) -- the run, never the box;
  * END -> NOTE: page-facts "An arc often stops short of its note; it binds to the CLOSEST note" (2026-11-05). `arc_claim.bind_end`: a head inside the 2.166 window binds as
    it always did; an end with none binds to the closest usable head beyond it (`closest_ok=True`, 2.271's code, the staff's own heads, no fixed distance); two columns
    about equally near (`BIND_COLUMN_MARGIN_SPACES`) or a chord end that cannot choose ABSTAIN with both candidates and the signed margin; a run that is HALF of an arc (another run
    BEGINS nearer its end than the closest head stands) leaves that end unbound (`continues_in_another_curve`);
  * KIND: page-facts s1 "A tie joins exactly TWO ADJACENT notes of the SAME pitch; anything else is a slur", same pitch read from POSITION measured locally at each head
    (`ownership._page_binding` with `page_run`: 2.223's body, not a copy). The detector's class is a prior and is not an input (`arc_class` is empty);
  * a run off a system's edge joins the run that picks up on the next system (page-facts, Sean 2026-11-05): 2.271 step 3's `export._across_system_spans`, REUSED, one candidate
    only, fed by this binding's `edge` ends;
  * ONE MARK, ONE ARC: a written run REPLACES the detector arcs of every box that witnesses it (and only a box all of whose witnessed runs are written: a box shared with an
    abstained run keeps its OFF arc, rule 8 -- nothing the old path wrote is lost to an abstention);
  * UNCERTAINTY (CLAUDE §4): an end that cannot bind, a kind that cannot be read, a head in the other voice: abstain and COUNT it; the old path then writes whatever it wrote.

CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: that an arc whose ink a detector arc box agrees with is the arc, and its ends belong to the closest notes; Sean's
blind tiles ("Does the arc start and end on the right notes?") are the judge. NOT CONFIRMED: the witness share (`page_arcs.WITNESS_SHARE`, 0.5 of a box's width) and the closest-head
rule beyond the pages measured; the join across systems beyond 2.271's pages.
"""
from __future__ import annotations

import os
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

ENV_WRITE = "OMR_PAGE_ARC_WRITE"

#: statuses of one run in the verdict's `detail["runs"]`
WRITTEN = "written"
ABSTAINED = "abstained"
NOT_WITNESSED = "not_witnessed"


def _on(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes", "on")


def _flag_on(name: str) -> bool:
    """Default ON, deny-list: off only for an explicit 0 / false / no / off."""
    return os.environ.get(name, "1").strip().lower() not in ("0", "false", "no", "off")


def write_enabled() -> bool:
    """`OMR_PAGE_ARC_WRITE`, default ON since ROADMAP 2.305's landing (deny-list; `=0` opts out)."""
    return _flag_on(ENV_WRITE)


# ── ROADMAP 2.460: TWO ENDS READ TO ONE STEP, AND NOT SHOWN AT TWO POSITIONS, ARE ONE NOTE ──────────────────────────────────────────────────
#
# THE RULE (our wording; page-facts s1: *same pitch is read from POSITION*, Sean 2026-11-03, and *a tie only ever happens between 2 adjacent notes of the same pitch*,
# 2026-10-29): two end heads of one staff that each read to the SAME step, and whose measured positions are NOT shown to be two (closer than `BIND_DIFFERENT_POSITION_SPACES`),
# are one pitch, and an arc between them with no note between is a tie. NEVER: two steps that differ (adjacent steps stay `between` / unread), two heads the positions show apart
# (>= `BIND_DIFFERENT_POSITION_SPACES`), a ledger count that disagrees by one at one height (`conflict` stays refused), a head between the ends (a slur over notes stays a slur).
#
# THE CAUSE (benchmarks/same-pitch-arc-is-a-tie-2026-12, Sean's bar truth on Litolff p2 + p3): the binder compared the two heads' BOX height to `SAME_POSITION_SPACES` (0.25 sp) and
# called an equal-step pair that missed it `conflict`: refused, written as NOTHING (the old tie pairing is retired where the page pass is on) and not even marked. Page-facts record the
# interval between one position (<= 0.168) and two (>= 0.435) as EMPTY; on Litolff the same-step pairs of two consecutive bars sit 0.27-0.42 sp apart (scan tilt, a staff sagging between
# two bars) and every one of them Sean judged a tie. A cut-off here is a measurement (CLAUDE s4): the 0.435 is the binder's own, already measured on both plates.
ENV_EQUAL_STEPS_ONE_POSITION = "OMR_ARC_EQUAL_STEPS_ONE_POSITION"


def equal_steps_one_position_enabled() -> bool:
    """`OMR_ARC_EQUAL_STEPS_ONE_POSITION` (ROADMAP 2.460), default ON since its landing 2026-12-12 (deny-list; 0/false/no/off opts out)."""
    return _flag_on(ENV_EQUAL_STEPS_ONE_POSITION)


def equal_steps_one_position(step_a: Optional[int], step_b: Optional[int], dy_spaces: float, local_dy_spaces: Optional[float], different_spaces: float) -> bool:
    """Both heads read to ONE step and neither measure (the boxes' height difference, the local-position difference where read) shows two positions."""
    if step_a is None or step_b is None or step_a != step_b:
        return False
    if dy_spaces >= different_spaces:
        return False
    return local_dy_spaces is None or local_dy_spaces < different_spaces


# ── ROADMAP 2.465: IN A BAR OF TWO VOICES, THE OTHER VOICE'S NOTE IS NOT A NOTE THE TIE PASSES ─────────────────────────────────────────────────
#
# THE RULE (Sean 2026-12-12, page-facts: *"when there's multiple voices, the tie arc arcs away from the middle, the top voice arcs up and the bottom voice arcs down"*; our
# wording below): where both ends of an arc are heads of ONE voice (their stems point the same way) and the arc is drawn on that voice's side (up stems, arc above; down
# stems, arc below), a head standing between them whose stem points the OTHER way is the other voice's note: the arc does not pass it. NEVER: a between head whose stem points
# the SAME way as the ends (a slur over the voice's own notes stays a slur); a between head with no stem read (it stays counted); ends whose stems differ or are unread; an arc
# on the far side of its ends' stems (no voice is named by it).
# THE CAUSE (Litolff p4 s0 st1 cells 1-2, Sean's tie): the two-note rule counted the lower voice's head between the ends -> `page_binding_same_pitch_notes_between` -> a slur.
ENV_OTHER_VOICE_NOT_BETWEEN = "OMR_ARC_OTHER_VOICE_IS_NOT_BETWEEN"


def other_voice_not_between_enabled() -> bool:
    """`OMR_ARC_OTHER_VOICE_IS_NOT_BETWEEN` (ROADMAP 2.465), default ON since its landing 2026-12-12 (deny-list; 0/false/no/off opts out)."""
    return _flag_on(ENV_OTHER_VOICE_NOT_BETWEEN)


# ── ROADMAP 2.474: EACH NOTE OF A TWO-NOTE CHORD CARRIES ITS OWN TIE: THE UPPER ARC IS THE UPPER NOTE'S, THE LOWER ARC THE LOWER NOTE'S ──────────────────────
#
# THE RULE (Sean 2026-12-13 *"Yes, start both"* on "each note of a chord carries its own tie: two notes, two ties, one above and one below"; page-facts: a tie only ever joins
# two adjacent notes of the same pitch, Sean 10-29 / 11-24; the top voice's tie arcs up and the bottom's down, Sean 12-12; our wording below): where TWO arcs leave one
# two-note chord for the same next two-note chord, one drawn above and one below, the arc above belongs to the upper note at both chords and the arc below to the lower note.
# The other arc's binding is the second witness (a different source: its own ink), so the lower arc's end is the lower note's even where it hangs farther under that note than
# a lone arc's end may (`END_BEYOND_HEAD_SPACES`), meets the next tie of a chain there (`continues_in_another_curve`), or stands between two notes (`two_columns_at_end`).
# The kind then follows Sean's tie rule on the two notes it binds, as for any arc, and the rule WRITES only a tie: a re-bound pair that reads two pitches (or no kind)
# leaves the arc as its own binding left it -- the twin names the note, never the pitch.
# An end that hangs past its note is answered only where it came close (`TWIN_REACH_SPACES`); an end bound to a note far off (by a stem tip, outside the window) is not
# re-read from the twin at all.
# NEVER: one tie for both notes (an arc never binds the note its twin binds: where the chord shows only ONE read note at an end, the other arc there is UNREAD, never a slur
# across the two pitches); a tie joining two pitches (the kind is the binder's own rule); a second tie where only one arc's ink is printed (an arc is bound only where its
# own ink was read: nothing is created); a chord of three notes or more (not named by this rule: unchanged); a slur over two DIFFERENT chords (the twin must span the same two
# chords at both ends); an arc on the same side as its twin (two arcs above one chord are not this case).
# THE CAUSE (benchmarks/chord-notes-own-ties-2026-12; Sean's bar truth Litolff p2/p3, Brahms p0/p1): the binder already sends a two-member chord's cap to the top note and cup to
# the bottom (`closest_binder`, round 2 cause c) -- but it binds each arc ALONE, so the lower tie of a dyad, which hangs under the chord, is measured against the lower head's
# BOX and refused, and a tie chain's lower ties meet each other at the chord and are refused as halves of one arc; and where a second's heads stand side by side the cup takes
# the one note the column holds, which is its twin's, and is written as a slur across the two pitches.
ENV_CHORD_NOTE_OWN_TIE = "OMR_ARC_CHORD_NOTE_OWN_TIE"
#: the refusals the twin's binding answers (each names "which note", never "is there a note"): an end hanging past its note, the meeting of two ties of a chain, two notes about
#: equally near. NOT here: `unread_ink_at_end` (a note nobody read may be the end's: cannot tell, rule 8), `head_on_the_arcs_far_side`, `nearer_note_on_another_staff`, `edge`.
TWIN_ANSWERS = ("end_far_beyond_head", "continues_in_another_curve", "two_columns_at_end")
#: an end refused as hanging past its note is answered by the twin only where it came CLOSE: at most this many spaces past where a lone arc's end may stand (the
#: dyad's lower tie hangs just under the lower note). Farther, the arc is another staff's or another note's (Brahms p1 bar 11: Sean's clarinet slur, glyph/1/0/2/3/26, hangs
#: a space past the bassoon chord under it and would be bound to it). Ours; the cases it lets through refused by 0.03 and 0.10 sp, the ones it keeps out by 0.36 sp and more.
TWIN_REACH_SPACES = 0.25
#: two heads of one chord stand within this many head widths in x (a second's heads stand side by side on the stem, one width apart); the next chord stands 3 spaces and more on.
#: (Ours, from the head's own size; only groups heads of one cell.)
CHORD_DX_WIDTHS = 1.5


#: ROADMAP 2.595 way 2 (Sean 2026-12-16: "it is very common for there to be ties and slurs together"; page-facts: of two stacked arcs the nearer is the tie, ROADMAP
#: 2.75), default ON (landed 2026-12-20): two arcs whose ink is read apart and that are bound to the SAME two notes are two arcs, never one. (a) On the two sides of a two-note chord
#: (a cap and a cup): each note its own tie -- the arc on the side away from its note is re-bound with its twin (`chord_twin`, the 2.474 rule, unchanged).
#: (b) On one side, one over the other with blank paper between them: the nearer the notes is the tie, the farther a slur over the same two notes.
#: NEVER: one curve read twice (two runs whose ink touches anywhere along their common stretch stay as they are); a third arc (three and more: unchanged).
ENV_TWO_AT_ONE_NOTE = "OMR_ARC_TWO_AT_ONE_NOTE"


def two_at_one_note_enabled() -> bool:
    """`OMR_ARC_TWO_AT_ONE_NOTE` (ROADMAP 2.595 way 2), ON by default (landed 2026-12-20): off only when 0/empty/false/no/off."""
    return os.environ.get(ENV_TWO_AT_ONE_NOTE, "1").strip().lower() not in ("", "0", "false", "no", "off")


def stacked_apart(a_pts: Sequence[Sequence[float]], b_pts: Sequence[Sequence[float]], thick_px: float) -> Optional[Tuple[float, float]]:
    """Two traced curves' own ink points (page px, `(x, y, ...)`): over their common stretch of x, the gap between them at each column both cover (interpolated on
    each curve's own points). Returns `(smallest gap, signed mean of b minus a)` where every gap exceeds `thick_px` (blank paper between the two strokes, all
    along), else None: the two touch somewhere -- one curve, or two that cross -- and nothing is told apart."""
    def interp(pts, x):
        for (x0, y0, *_r0), (x1, y1, *_r1) in zip(pts, pts[1:]):
            if x0 <= x <= x1:
                return y0 if x1 == x0 else y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return None
    a = sorted((float(p[0]), float(p[1])) for p in a_pts)
    b = sorted((float(p[0]), float(p[1])) for p in b_pts)
    if len(a) < 2 or len(b) < 2:
        return None
    lo, hi = max(a[0][0], b[0][0]), min(a[-1][0], b[-1][0])
    if hi - lo < 2.0:
        return None
    xs = [lo + (hi - lo) * k / 8.0 for k in range(9)]
    diffs = []
    for x in xs:
        ya, yb = interp(a, x), interp(b, x)
        if ya is None or yb is None:
            return None
        diffs.append(yb - ya)
    if not (all(d_ > thick_px for d_ in diffs) or all(d_ < -thick_px for d_ in diffs)):
        return None
    return min(abs(d_) for d_ in diffs), sum(diffs) / len(diffs)


#: ROADMAP 2.595 r3 (page-facts: "an arc ends at the notes standing where its ink ends"; Sean 2026-12-16: a tie and a slur very often stand together), default OFF:
#: an end the binder refused only because OTHER marks stand near it -- another curve begins there (a chain of ties, a tie inside a slur), head-like ink nobody
#: read, two notes about equally near, the head far from the end's core -- binds to the note its own ink runs into: the traced end, followed on through the
#: claimed head, stands inside exactly one usable head of the staff. NEVER: an end whose ink stops on blank paper or at another curve (inside no head stays open);
#: an end inside two heads (no choice); the system's edge; both ends of one curve on one head.
ENV_WHERE_INK_ENDS = "OMR_ARC_END_WHERE_ITS_INK_ENDS"
#: ROADMAP 2.595 r4: the other end counts as sure when its second-nearest note stands at least this much farther (OURS, one case: Oboes 49 -0.076)
WHERE_OTHER_END_SURE_SPACES = 0.25
def other_end_unsure(o: Dict[str, Any]) -> bool:
    """ROADMAP 2.595 r4: the other end of a curve is unsure -- bound to a note whose second-nearest stands within `WHERE_OTHER_END_SURE_SPACES` of it
    (two chord members equally near), and neither the side-and-height rule nor the ink's own end chose it."""
    m = (o.get("second") or {}).get("margin_spaces")
    return bool(o.get("head")) and not o.get("by_height") and not o.get("where_ink_ends") and m is not None and float(m) < WHERE_OTHER_END_SURE_SPACES


WHERE_INK_ENDS_ASKS = ("continues_in_another_curve", "unread_ink_at_end", "two_columns_at_end", "end_far_beyond_head")


def where_ink_ends_enabled() -> bool:
    """`OMR_ARC_END_WHERE_ITS_INK_ENDS` (ROADMAP 2.595 r3), default OFF: on only for 1/true/yes/on."""
    return os.environ.get(ENV_WHERE_INK_ENDS, "").strip().lower() in ("1", "true", "yes", "on")


#: ROADMAP 2.595 r3 (Sean's idea 1, 2026-12-16; he approved the look), ON by default (landed 2026-12-20): an arc bound at both ends to written notes whose kind
#: is not read (`kind_unread`) is DRAWN -- a slur with its kind left open: dashed, in the unread red (`export.UNREAD_BAR_MARK_COLOR`), beside the words
#: `arc: tie or slur unread` -- never plain, never where an end is open (the red words alone stay), and its kind is never read off any head.
ENV_UNREAD_KIND_DRAWN = "OMR_ARC_UNREAD_KIND_DRAWN"


def unread_kind_drawn_enabled() -> bool:
    """`OMR_ARC_UNREAD_KIND_DRAWN` (ROADMAP 2.595 r3), ON by default (landed 2026-12-20): off only when 0/empty/false/no/off."""
    return os.environ.get(ENV_UNREAD_KIND_DRAWN, "1").strip().lower() not in ("", "0", "false", "no", "off")


#: ROADMAP 2.595 r3 (map entry 1, mark only), ON by default (landed 2026-12-20): two written page-ink runs bound to the same two notes are never merged into one tie in silence --
#: the pair's first note says `arc: tie or slur unread`.
ENV_TWO_RUNS_ONE_PAIR_MARKED = "OMR_ARC_TWO_RUNS_ONE_PAIR_MARKED"


def two_runs_one_pair_marked_enabled() -> bool:
    """`OMR_ARC_TWO_RUNS_ONE_PAIR_MARKED` (ROADMAP 2.595 r3), ON by default (landed 2026-12-20): off only when 0/empty/false/no/off."""
    return os.environ.get(ENV_TWO_RUNS_ONE_PAIR_MARKED, "1").strip().lower() not in ("", "0", "false", "no", "off")


#: ROADMAP 2.595 r7 (group c, mark only), ON by default (landed 2026-12-20): A STROKE THAT TOUCHES NO HEAD, ONLY TWO STEMS, IS NOT READ AS A SLUR. A page-ink run no detector box
#: witnesses, written with BOTH ends bound only by reaching a stem's ink after the end stood far beyond its note (`by_ink` "stem", `was`
#: end_far_beyond_head) -- a curve that comes near no notehead at either end and meets the notes only along their stems, as a beam or a hairpin's leg
#: does -- is drawn as an arc whose kind is unread (dashed, unread red, the words `arc: tie or slur unread`), never plain. NEVER: a run a detector box
#: witnesses (a second reader saw an arc there); a run with an end bound at its head (by distance, height or the ink's own end); a tie run (none on his
#: three pages; not handled). Measured (r7, his pages, all switches ON): 2 written runs carry it, both his "none" (Brahms p1 Flute 18 = the beam under
#: the eighths, Viola 8 = the crescendo hairpin's leg); 0 of his right arcs; 0 runs off his bars.
ENV_STEM_TO_STEM_MARKED = "OMR_ARC_STEM_TO_STEM_MARKED"


def stem_to_stem_marked_enabled() -> bool:
    """`OMR_ARC_STEM_TO_STEM_MARKED` (ROADMAP 2.595 r7), ON by default (landed 2026-12-20): off only when 0/empty/false/no/off."""
    return os.environ.get(ENV_STEM_TO_STEM_MARKED, "1").strip().lower() not in ("", "0", "false", "no", "off")


def touches_only_stems(run: Dict[str, Any]) -> bool:
    """ROADMAP 2.595 r7 (`OMR_ARC_STEM_TO_STEM_MARKED`): the run is unwitnessed by any detector box and BOTH its ends were bound by reaching a stem's ink
    after standing far beyond their notes (see `ENV_STEM_TO_STEM_MARKED`). The ends are ink (the tracer's end, the stem's ink reached); the witness is
    the detector's box list (a box says only that a reader saw an arc there)."""
    if run.get("witnesses"):
        return False
    for s_ in ("left", "right"):
        e = run.get(s_) or {}
        if not e.get("head") or e.get("reached") != "stem" or e.get("was") != "end_far_beyond_head":
            return False
    return True


# ── ROADMAP 2.595 r4 group 1: AN ARC THAT RUNS OFF A SYSTEM ENDS AT THE FIRST NOTE OF ITS STAFF ON THE NEXT ──────────────────────────────────────────
#
# Page fact (docs/page-facts.md, arcs across a break): an arc that runs off one system is ONE arc in two pieces; the second picks up before the first
# note of the same instrument's staff on the next system. The pickup piece is often printed and not traced (2.422, 2.493): EXPORT's join then finds
# `no_pickup` and writes nothing. This rule: the leaving piece, bound to its system's LAST note of its voice, ends at the FIRST note of the same voice
# of the same part on the next system (a chord member by its rank by height). Both notes one pitch at one staff place: a TIE, written plain. Two
# pitches: on Sean's three pages every such case was his TIE with one of the two notes read at the wrong pitch (r4 measure: 0 right of 4 as a slur),
# so it is drawn as an arc whose kind is unread (dashed, unread red, the words) -- never a plain slur and never a guessed tie.
# NEVER: an arc that ends at a note inside its system (not the system's last note of its voice); a staff of another instrument (the part decides);
# a next system whose first bar has no note of the voice, or a rest before it; a chord member the heights do not name.
ENV_EDGE_TO_NEXT_FIRST_NOTE = "OMR_ARC_EDGE_TO_NEXT_FIRST_NOTE"


def edge_to_next_first_note_enabled() -> bool:
    """`OMR_ARC_EDGE_TO_NEXT_FIRST_NOTE` (ROADMAP 2.595 r4), ON by default (landed 2026-12-20): off only when 0/empty/false/no/off."""
    return os.environ.get(ENV_EDGE_TO_NEXT_FIRST_NOTE, "1").strip().lower() not in ("", "0", "false", "no", "off")


def edge_to_first_note(leave: Dict[str, Any], leave_chord: Sequence[Dict[str, Any]], next_chord: Sequence[Dict[str, Any]],
                       by_ink: Optional[bool] = None) -> Dict[str, Any]:
    """ROADMAP 2.595 r4 (the rule above): which first note of the next system a leaving arc ends at, and its kind. Each note is
    `{"key", "pos", "pitch"}` (`pos`: the head's rounded staff place, read from its ink by the place reader; `pitch`: the written pitch).
    `leave_chord`: the notes of the leaving note's chord (itself included); `next_chord`: the first notes of the same voice on the next system.
    Returns `{"to": key, "kind": "tie"}` (one pitch at one place), `{"to": key, "kind": "unread"}` (two pitches: drawn, its kind unread) or
    `{"refused": why}`.

    ROADMAP 2.703 (`OMR_ARC_SYSTEM_END_JOIN_BY_INK`, ON since landing run 13): ON, the places are the heads' own (`edge_to_first_note_by_ink`), never `pos`;
    `by_ink=False` is today's rule whatever the switch (the export's ink join abstained, r2)."""
    if system_end_join_by_ink_enabled() if by_ink is None else by_ink:
        return edge_to_first_note_by_ink(leave, leave_chord, next_chord)
    if not next_chord:
        return {"refused": "no_first_note"}
    if any(n.get("pos") is None for n in list(leave_chord) + list(next_chord)):
        return {"refused": "place_unread"}
    a = sorted(leave_chord, key=lambda n: (-float(n["pos"]), str(n["key"])))
    b = sorted(next_chord, key=lambda n: (-float(n["pos"]), str(n["key"])))
    keys = [str(n["key"]) for n in a]
    if str(leave["key"]) not in keys:
        return {"refused": "not_in_its_chord"}
    if len(a) == len(b):
        tgt = b[keys.index(str(leave["key"]))]
    elif len(b) == 1:
        tgt = b[0]
    else:
        same = [n for n in b if n.get("pitch") and n.get("pitch") == leave.get("pitch") and n["pos"] == leave["pos"]]
        if len(same) != 1:
            return {"refused": "chord_member_by_height_unclear"}
        tgt = same[0]
    one = tgt["pos"] == leave["pos"] and _one_pitch_across_a_break(leave.get("pitch"), tgt.get("pitch"))
    return {"to": tgt["key"], "kind": "tie" if one else "unread"}


# ── ROADMAP 2.703: A TIE OR SLUR BROKEN ACROSS A SYSTEM END IS JOINED BY ITS INK ──────────────────────────────────────────────────────────────────────
#
# Page facts (docs/page-facts.md): an arc across a system break is ONE arc in two pieces (Sean 2026-11-13, "Correct"); an arc ends at the notes standing
# where its ink ends; a tie joins exactly two adjacent notes of the same pitch, same pitch read from POSITION measured locally at each head; of a chord,
# the note on the same line or space (ours, 2026-12-25). THE RULE, as a musician says it: the piece leaving a system belongs to the note its own ink
# ends at; it goes on to the same instrument's FIRST note on the next system -- of a chord there, the note on the same line or space as the note it
# left -- and it is a tie when the two notes are on that same line or space at the same pitch and nothing of that staff stands between them.
# NEVER: a next system whose first note is not in its first bar, or has a rest before it; two heads of the first chord on that line or space; a place
# no reader read (a head with no pitch); tie or slur by the side the curve is on. ABSTAINS (r2, today's reading answers): a note of the staff standing
# after the leaving note, or between the two notes of one pitch -- whether it is the same player's the ink does not read (on a staff two players share,
# one holds a tied note while the other moves on: Brahms p1 Clarinets 14); the ink join never refuses, nor turns a tie into a slur, on such a note.
# INK OR BOX, per value: the note each piece ends at -- the ADJUDICATE binder's, from the piece's own tip (2.608, unchanged here); the note's chord --
# the heads one stem's ink touches (`arc_open_end.notes_of_page`: a second's two heads on one stem are one note), never box centres; first / last of
# the staff -- the heads' own ink strokes along the line (`Q.PAGE_STROKE` owned by the head), never box centres; the line or space -- the place the
# head's pitch was written from (`consequences.restate_pitch` reads the head's ink place, `head_place_ink`), never GATHER's box-rounded
# `notehead_staff_position`. A head with no ink of its own stands where nothing is read: a join that would rest on it is refused, counted.
ENV_SYSTEM_END_JOIN_BY_INK = "OMR_ARC_SYSTEM_END_JOIN_BY_INK"


def system_end_join_by_ink_enabled() -> bool:
    """`OMR_ARC_SYSTEM_END_JOIN_BY_INK` (ROADMAP 2.703), default ON, landed 2026-12-28 (landing run 13): ON unless set to 0, false, no or off."""
    return os.environ.get(ENV_SYSTEM_END_JOIN_BY_INK, "").strip().lower() not in ("0", "false", "no", "off")


_STEP_LETTERS = "CDEFGAB"


def line_or_space_of(pitch: Optional[str]) -> Optional[int]:
    """ROADMAP 2.703: the line or space a written pitch stands on, as one number that rises a step per line or space (C4 = 28), read off the pitch
    the head was written at (letter and octave: the alteration does not move a head). None for no pitch or one that is not a letter, accidental
    and octave."""
    p = str(pitch or "")
    if len(p) < 2 or p[0] not in _STEP_LETTERS or not p[-1].isdigit():
        return None
    return int(p[-1]) * 7 + _STEP_LETTERS.index(p[0])


def edge_to_first_note_by_ink(leave: Dict[str, Any], leave_chord: Sequence[Dict[str, Any]], next_chord: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """ROADMAP 2.703 (the rule above): which head of the next system's first chord a leaving piece ends at, and its kind. Each note is
    `{"key", "pitch"}`; `leave_chord` the heads of the leaving note's chord by ink (itself included), `next_chord` the heads of the first chord of the
    same instrument on the next system, by ink. The head on the SAME line or space as the leaving note is the end: one pitch (or the accidental
    printed again at the new system) a tie, else drawn with its kind unread. None on that line or space: a first chord of one head, or of as many
    heads as the leaving chord (then by rank, top to bottom), is the end with its kind unread. Returns `{"to", "kind"}` or `{"refused": why}`."""
    if not next_chord:
        return {"refused": "no_first_note"}
    if str(leave.get("key")) not in {str(n.get("key")) for n in leave_chord}:
        return {"refused": "not_in_its_chord"}
    place = {str(n["key"]): line_or_space_of(n.get("pitch")) for n in list(leave_chord) + list(next_chord)}
    if any(v is None for v in place.values()):
        return {"refused": "place_unread"}
    mine = place[str(leave["key"])]
    same = [n for n in next_chord if place[str(n["key"])] == mine]
    if len(same) > 1:
        return {"refused": "two_heads_on_its_line_or_space"}          # NEVER: choose between two heads at one place (two voices in unison)
    if same:
        tgt = same[0]
        return {"to": tgt["key"], "kind": "tie" if _one_pitch_across_a_break(leave.get("pitch"), tgt.get("pitch")) else "unread"}
    if len(next_chord) == 1:
        return {"to": next_chord[0]["key"], "kind": "unread"}
    if len(leave_chord) == len(next_chord):
        a = sorted(leave_chord, key=lambda n: (-place[str(n["key"])], str(n["key"])))
        b = sorted(next_chord, key=lambda n: (-place[str(n["key"])], str(n["key"])))
        return {"to": b[[str(n["key"]) for n in a].index(str(leave["key"]))]["key"], "kind": "unread"}
    return {"refused": "chord_member_by_place_unclear"}


def _one_pitch_across_a_break(a: Optional[str], b: Optional[str]) -> bool:
    """Two heads at one staff place are one pitch across a system break when their pitches agree, or when one carries no accidental of its own and
    the other a flat or sharp: the accidental printed again at the start of the new system (Brahms p1 Clarinet 10 -> 11, Sean: Eb4 tied; read 'E4'
    under the key, 'Eb4' with its reprinted flat). A natural on either is never this (OURS: one real case)."""
    if not a or not b:
        return False
    if a == b:
        return True
    la, lb = a[0] + a[-1], b[0] + b[-1]
    acc_a, acc_b = a[1:-1], b[1:-1]
    if la != lb or "n" in acc_a or "n" in acc_b:
        return False
    return (acc_a == "") != (acc_b == "")


def chord_note_own_tie_enabled() -> bool:
    """`OMR_ARC_CHORD_NOTE_OWN_TIE` (ROADMAP 2.474), default ON (landed 2026-12-14): off only for 0/false/no/off/empty."""
    return os.environ.get(ENV_CHORD_NOTE_OWN_TIE, "1").strip().lower() not in ("0", "false", "no", "off", "")


def chord_at(ex: float, heads: Sequence[Dict[str, Any]], usable: Any) -> List[Dict[str, Any]]:
    """The chord an arc end at page x `ex` stands at: the usable read head (not a stem tip) nearest the end in x, and every usable head of its cell within `CHORD_DX_WIDTHS`
    head widths of it; a head boxed twice (`head_id`) counts once. Top to bottom (by ink centre where read)."""
    hs = [h for h in heads if not h.get("tip") and (usable is None or usable(h["key"]))]
    if not hs:
        return []
    near = min(hs, key=lambda h: abs(float(h.get("ink_cx", h["cx"])) - ex))
    out: Dict[str, Dict[str, Any]] = {}
    for h in hs:
        if h.get("cell", 0) != near.get("cell", 0):
            continue
        if abs(float(h.get("ink_cx", h["cx"])) - float(near.get("ink_cx", near["cx"]))) <= CHORD_DX_WIDTHS * max(float(h["w"]), float(near["w"])):
            out.setdefault(h.get("head_id") or h["key"], h)
    return sorted(out.values(), key=lambda h: float(h.get("ink_cy", h["cy"])))


def _member_of(chord: Sequence[Dict[str, Any]], key: Optional[str]) -> Optional[Dict[str, Any]]:
    for h in chord:
        if key is not None and (h["key"] == key or (h.get("head_id") is not None and h.get("head_id") == key)):
            return h
    return None


def chord_twin(me: Dict[str, Any], twin: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """The rule above for ONE arc `me` against ONE candidate twin. Each is `{side, ends: [(x, y), (x, y)], start, stop, heads, usable}` (`start`/`stop` the heads its ends are
    bound to or None; `heads`/`usable` its staff's heads as the binder saw them; `twin` must have both ends bound). Returns None where the rule does not apply, else
    `{"left": key, "right": key}` (the notes `me` binds) or `{"unread": side, "why": ...}` (the arc is the other note's at that end, and that note was not read)."""
    if me.get("side") not in ("above", "below") or twin.get("side") not in ("above", "below") or me["side"] == twin["side"]:
        return None
    if not twin.get("start") or not twin.get("stop"):
        return None
    out: Dict[str, Any] = {}
    unread = None
    for k, s_ in ((0, "left"), (1, "right")):
        ex, ey = float(me["ends"][k][0]), float(me["ends"][k][1])
        ch = chord_at(ex, me["heads"], me.get("usable"))
        tch = chord_at(float(twin["ends"][k][0]), twin["heads"], twin.get("usable"))
        if not ch or {h["key"] for h in ch} != {h["key"] for h in tch}:
            return None          # not the same chord at this end: two different chords stay what they are
        tk = twin["start"] if k == 0 else twin["stop"]
        tm = _member_of(ch, tk)
        if tm is None or len(ch) > 2:
            return None          # the twin is not on this chord's note, or three notes and more: not this rule
        if len(ch) == 1:
            unread = s_          # one note read where the twin stands: this arc's note is the other one, unread
            continue
        top, bot = ch[0], ch[-1]
        if (twin["side"] == "above" and tm is not top) or (twin["side"] == "below" and tm is not bot):
            return None          # the twin is not on its own side's note: the rule names nothing
        mine = bot if me["side"] == "below" else top
        if (me["side"] == "below" and ey < float(top.get("ink_cy", top["cy"]))) or (me["side"] == "above" and ey > float(bot.get("ink_cy", bot["cy"]))):
            return None          # this arc's end does not stand on its own side of the chord: an arc is OVER its notes
        out[s_] = mine["key"]
    if unread is not None:
        # one note read at this end and two at the other: a two-note chord whose second note here nobody read (both ends single notes: not a chord, not this rule)
        return {"unread": unread, "why": "chord_twin_note_unread"} if len(out) == 1 else None
    return {"left": out["left"], "right": out["right"]}


def stem_directions(heads: Sequence[Dict[str, Any]], stems: Sequence[Sequence[float]]) -> Dict[str, int]:
    """`{head key: +1 (stem up) | -1 (stem down)}` for each head a stem box touches (the `arc_claim.stem_tips` touch test); a head no stem touches is absent."""
    out: Dict[str, int] = {}
    for sx0, sy0, sx1, sy1 in stems:
        scx = (sx0 + sx1) / 2.0
        on = [h for h in heads if not h.get("tip") and abs(h["cx"] - scx) <= h["w"] and sy0 - h["h"] / 2.0 <= h["cy"] <= sy1 + h["h"] / 2.0]
        if not on:
            continue
        up = sum(h["cy"] for h in on) / len(on) > (sy0 + sy1) / 2.0
        for h in on:
            out.setdefault(h["key"], 1 if up else -1)
    return out


def drop_other_voice(between: Sequence[str], left_key: str, right_key: str, side: Optional[str], dirs: Dict[str, int],
                     by: Dict[str, Dict[str, Any]], d: Dict[str, Any], sp: float) -> List[str]:
    """`between` without the heads of the other voice (see the rule above). A head whose stem was NOT read is the other voice's only where it stands farther from the
    straight line joining the arc's ends, on the notes' side, than a stem is long (`arc_claim.TIP_MAX_SPACES`): no note of the ends' voice stands so far under its own slur."""
    from . import arc_claim as AC
    dl, dr = dirs.get(left_key), dirs.get(right_key)
    if dl is None or dl != dr or side != ("above" if dl > 0 else "below"):
        return list(between)
    try:
        xl, yl, xr, yr = (float(d[k]) for k in ("x_left_page", "y_left_page", "x_right_page", "y_right_page"))
    except (KeyError, TypeError, ValueError):
        xl = xr = yl = yr = 0.0
    out = []
    for k in between:
        dk = dirs.get(k)
        if dk == -dl:
            continue
        if dk is None and xr > xl and sp > 0 and k in by:
            line_y = yl + (float(by[k]["cx"]) - xl) / (xr - xl) * (yr - yl)
            far = (float(by[k]["cy"]) - line_y) * (1 if dl > 0 else -1) / sp
            if far > AC.TIP_MAX_SPACES:
                continue
        out.append(k)
    return out


# ── ROADMAP 2.338: AN ARC BELONGS TO THE NOTE ITS INK REACHES ─────────────────────────────────────────────────────────────────────────────────
#
# THE RULE (our wording, put to Sean as the lane's brief; it joins page-facts "An arc ends at the notes standing where its ink ends", Sean 2026-11-15, and
# CLAUDE §4 "joining and separating go by ink", Sean 2026-11-18): a slur or tie starts and stops at a note -- its end points at that note's head or, on the
# stem side, at that note's stem. The end belongs to the note whose HEAD INK or STEM INK it reaches. Where two notes are both reached, or neither, we do not
# choose. A tie sits beside the ONE head it ties; an end that reaches a chord member nobody read is no tie's end and reads no kind off another member (unread,
# marked, never a tie). NEVER: an end over blank paper (no head or stem ink at it) binds nothing; another staff's note is never a candidate (the caller's).
#
# THE CAUSE it answers (2026-11-23 small test, FINDINGS): the binder measured how far an end stands from its note's BOX CENTRE (`END_BEYOND_HEAD_SPACES`,
# r2's 2.0) and refused slurs that end at a stem (2-4 spaces from the head's centre, beside the stem's ink) and an end on a chord's outer member when the
# member nearer it was not read (Sean's r8 tile 10, Brahms p0 run 76, 2.017 against 2.0). With the flag ON the refusals of the old binder -- and ONLY those --
# are asked again by ink: an end the old binder bound is never moved (every arc written today stays exactly as written).
ENV_END_BY_INK = "OMR_ARC_END_BY_INK"
#: an end REACHES a note's ink when the gap from where the arc's ink ends to the head's ink box (its page-head ink centre, its box size) or to the line of
#: its stem (head to free end) is at most this many spaces. Both sides measured (FINDINGS 2.338): written-right ends and Sean's judged arcs below it,
#: ends at a barline the tracker stopped at / over blank paper above it. A cut-off: it only ever lets a REFUSED end bind where it holds, never moves a binding.
INK_REACH_SPACES = 1.0


def end_by_ink_enabled() -> bool:
    """`OMR_ARC_END_BY_INK` (ROADMAP 2.338), default OFF."""
    return _on(ENV_END_BY_INK)


# ── ROADMAP 2.369 r2 (b): A SLUR THAT STOPS AT A STEM STOPS AT THAT NOTE ──────────────────────────────────────────────────────────────────────
#
# THE RULE (ours, a musician's words; it is the `end_far_beyond_head` half of 2.338's rule, alone): a slur or tie ends where its ink ends; where that ink touches
# a note's STEM (a slur drawn on the stem side) or its head, the arc ends at that note, however far the stem runs from the head's middle. NEVER: an end over blank
# paper (no stem or head ink at it) binds nothing; never the other half of 2.338 (two notes equally near, unread ink at the end: those refusals stand); a refused end
# says how near the ink came (`reach_spaces`). A tie whose end reached a chord member nobody read stays unwritten (`ownership`, the same hold as 2.338).
#
# THE CAUSE (2.369 r2 step 0, Sean's 48): of the 8 whole arcs refused `end_far_beyond_head`, the ink of 5 ends AT A STEM (0.1-0.8 sp, crop-checked: l1, l4, l10,
# b10, b18) -- the refusal measured from the head's BOX CENTRE (2.0 sp), and a slur on the stem side of a long stem stands 3-4 sp from it. The other 3 stop 1.2-3.2 sp
# from any ink (a trace cut at a dynamic, a stem pair): they stay refused. 2.338 also asked the two-columns and unread-ink refusals again by ink; this flag does not.
ENV_END_AT_STEM_INK = "OMR_ARC_END_AT_STEM_INK"


def end_at_stem_ink_enabled() -> bool:
    """`OMR_ARC_END_AT_STEM_INK` (ROADMAP 2.369 r2 (b)), default ON since 2026-12-01 (deny-list; `=0` opts out)."""
    return _flag_on(ENV_END_AT_STEM_INK)


# ── ROADMAP 2.594 r3: ON THE STEM SIDE AN ARC ENDS AT ITS NOTE'S STEM, WHOEVER WITNESSED IT ─────────────────────────────────────────────────────
#
# THE RULE (Sean's page fact, 2026-12-12: "an end binds to the note whose head OR stem ink it reaches"; a musician's words): a slur or tie drawn on the stem side
# ends over its note's stem, at or near the tip, however far that stem runs from the head; so an end refused only because it stands far beyond its note's head
# (`end_far_beyond_head`) ends at that note where its ink reaches THAT NOTE'S OWN STEM (2.338's measure, `ink_reach`, how = `stem`). The number beside the rule:
# "reaches" is `INK_REACH_SPACES` (2.338's, not a new one). NEVER: an end that reaches only a head's ink or a chord member nobody read (those stay refused here);
# never the two-columns or unread-ink refusals (2.338's other half); never a note other than the one the closest-note rule already named; an end the binder bound
# is never moved. 2.369 r2 (b) did the same only for runs no detector box witnesses (`ink_ends`); its faults on witnessed runs were a head or an unread member
# reached (Litolff p9 run 8, p5 run 58), which this switch never accepts.
# THE CAUSE (2.594 r3 FINDINGS): of the `end_far_beyond_head` ends on Litolff p2-3 and Brahms p1, those on the stem side end at the stem's ink (Brahms 0.07-0.97 sp
# from it, Litolff 0.19-0.92); the binder measured them from the head's box, 2-5 sp away, and every one is a witnessed run, which 2.369 r2 left alone.
ENV_END_AT_ITS_STEM = "OMR_ARC_END_AT_ITS_STEM"


def end_at_its_stem_enabled() -> bool:
    """`OMR_ARC_END_AT_ITS_STEM` (ROADMAP 2.594 r3), default ON (deny-list; landed 2026-12-17): off only when set to 0 / empty / false / no / off."""
    return os.environ.get(ENV_END_AT_ITS_STEM, "1").strip().lower() not in ("0", "", "false", "no", "off")


# ROADMAP 2.369 r2 (d): the `two_columns_at_end` half of 2.338 alone. THE RULE (ours): where an arc's end stands between two notes, it belongs to the one whose head or stem
# ink it touches; if it touches both, or neither, we do not choose. NEVER: a note chosen because it stands a little nearer (the refusal stands unless one note's ink is reached
# and the other's is clearly farther -- `settle_by_ink`, the binder's own 0.5 sp margin). THE CAUSE (step 0, Sean's 48): 4 whole arcs stop at `two_columns_at_end` (Litolff 14, 15,
# 16, Brahms 18 right); the end is measured to each note's head centre, and the two centres stand within 0.5 sp of each other as seen from it. Measured from the ink the
# arc touches ONE of them within 1.0 sp, the other clearly farther, for Brahms 18 only (0.37 sp against 1.65 sp); for the other three no one note stands out so (they stay
# refused) -- one of the 4 whole arcs, and only together with the far-end flag (its left end is `end_far_beyond_head`).
ENV_END_AT_REACHED_COLUMN = "OMR_ARC_END_AT_REACHED_COLUMN"


def end_at_reached_column_enabled() -> bool:
    """`OMR_ARC_END_AT_REACHED_COLUMN` (ROADMAP 2.369 r2 (d)), default ON since 2026-12-01 (deny-list; `=0` opts out)."""
    return _flag_on(ENV_END_AT_REACHED_COLUMN)


def any_end_by_ink() -> bool:
    """An end bound by ink is written under the chord-member hold (`ownership`): any of the three flags."""
    return end_by_ink_enabled() or end_at_stem_ink_enabled() or end_at_reached_column_enabled()


# ── ROADMAP 2.358 (i): AN ARC ENDS AT A NOTE THE PAGE INK READ ───────────────────────────────────────────────────────────────────────────────
#
# THE RULE (ours, put in a musician's words): an arc's end rests on the note it reaches, and a note the file writes is a note an arc may end at --
# also one read from its ink alone at the end of a stem (written blue, GUESSED). NEVER: an arc bound across a separate note nobody read (the unread-ink
# guard for every other ink stands unchanged); never a note refused or held in doubt for any other reason (a key's claim, a duplicate box).
#
# THE CAUSE (step 0, 20261123-night, Litolff 43 / Brahms 13 ends refused `unread_ink_at_end`): the "unread" ink is most often NOT a piece of the tied head
# but a second notehead box, added where the page ink alone read a head at a stem end (`notehead_precision`, NARROWED `stem_end_ink_only`) -- Litolff 20
# of 43, Brahms 2 of 13; EXPORT writes 21 of those 22 (blue). ADJUDICATE's arc binder held such a head "not read" (2.305 r7, `ownership._head_read`) and
# then refused the arc as "cannot tell" -- although the note is in the file and, in most of the 20, IS the arc's note (a chord member it ends on, or the
# next note). Sean's own judged case for the r7 guard (r6 tile 2, Litolff p13 `13/0/3/13/5 -> 13/0/3/14/7`, stop note narrowed `stem_end_ink_only`)
# was answered "half notes with a tie" -- RIGHT: the arc to that note was the true reading. No number.
ENV_END_AT_INK_HEAD = "OMR_ARC_END_AT_INK_HEAD"
#: the ADJUDICATE reason of a head the page ink alone read at a stem end (`notehead_precision`; `export.STEM_END_INK_ONLY_REASON` writes it blue)
STEM_END_INK_ONLY = "stem_end_ink_only"


def end_at_ink_head_enabled() -> bool:
    """`OMR_ARC_END_AT_INK_HEAD` (ROADMAP 2.358 (i)), default ON (landed 2026-11-26)."""
    return _flag_on(ENV_END_AT_INK_HEAD)


# ── ROADMAP 2.358 (iii): THE TWO PIECES OF AN ARC ACROSS A SYSTEM BREAK, BY STAFF AND HEIGHT ─────────────────────────────────────────────────
#
# THE RULE (Sean 2026-11-13, page-facts: "An arc across a system break is ONE arc in two pieces"; 2026-11-05 "Anything that needs to be done to connect
# arc separated by systems is fine"): the piece that leaves a system and the piece that enters the next system on the same instrument's staff, curved the
# same way (both over their notes, or both under) at the same height on the staff, are one arc. Where an instrument has more than one piece on either side
# of the break, each piece is joined to the ONE piece across the break that matches it so, and only where that one matches it alone. NEVER: two pieces
# curved opposite ways; two pieces at different heights; a piece with two equally good partners (stacked arcs) -- not joined, counted. The tie-or-slur
# choice and every other check of the join (`export._across_system_spans`) are unchanged.
#
# THE CAUSE (step 0): the join wrote a pair only where the instrument had EXACTLY ONE piece on each side of the break; two arcs crossing one break on one
# staff (a slur over a tie, two voices) were all "ambiguous" (20261123-night sample: Litolff 2, Brahms 8). Height and curve were never compared.
# MEASURED BOTH SIDES (sample, same staff index across the break, both ends of each piece read): the pieces of one arc stand 0.02-1.43 spaces apart in
# height (18 pairs); pieces curved the same way that are NOT one arc 3.35 spaces and more (the next, 7.2+); a cup against a cap 2.89 and more. The cut
# sits in that gap. NOT CONFIRMED beyond Litolff 984073 / Brahms 317803; it only ever joins where the old rule joined nothing.
ENV_JOIN_BY_HEIGHT = "OMR_ARC_JOIN_BY_HEIGHT"
JOIN_HEIGHT_SPACES = 2.0


def join_by_height_enabled() -> bool:
    """`OMR_ARC_JOIN_BY_HEIGHT` (ROADMAP 2.358 (iii)), default ON (landed 2026-11-26)."""
    return _flag_on(ENV_JOIN_BY_HEIGHT)


# ── ROADMAP 2.422: A PIECE OF ARC THAT RUNS OUT PAST ITS STAFF'S FIRST (OR LAST) NOTE IS HALF OF AN ARC BROKEN BY THE SYSTEM BREAK ──────────────
#
# THE RULE (page-facts, Sean 2026-11-05 "Anything that needs to be done to connect arc separated by systems is fine" and 2026-11-13 "An arc across a
# system break is ONE arc in two pieces": "an arc that runs off the right end of a system continues as a second piece at the left of the SAME
# INSTRUMENT's staff on the next system"; in a musician's words, ours): a piece of tie or slur whose ink runs out past the first note of its staff on a
# system -- no note of that staff stands before it, only the clef and key -- is the second half of an arc from the previous system: that end is the
# system's edge, and the note its ink reaches is its one note. The same at the system's end, past its staff's last note.
# NEVER: an end with a note of its staff beyond it (its head or its stem), or with note-like ink nobody read beyond it outside the clef and key, is never
# the edge; an end the binder already bound to a note is never moved (this reads only ends the binder refused or that named the other end's note).
# The clef and key at a system's start are no notes (CLAUDE s4: "Only a clef stands before the key accidentals").
#
# THE CAUSE (2.422, the 20261210-night sample's no-pickup pieces): the pickup piece at the next system's left IS read, but its left end is not called the
# edge -- the binder's edge test counts a note up to `HEAD_BEHIND_END_SPACES` (1.6 sp) INSIDE the end as "ahead" of it, and a down stem's tip stands at
# its head's left side, about 1.5 sp inside a pickup's left end; or the top of a treble clef, above the staff where the clef's own claim does not reach, is
# read as note-like ink nobody read. The end then binds the first note, which the other end binds too (`one_head_both_ends`) or which stands far below
# it (`end_far_beyond_head`): abstained, and the join across systems finds no pickup.
ENV_PIECE_AT_SYSTEM_EDGE = "OMR_ARC_PIECE_AT_SYSTEM_EDGE"
#: the refusals a piece's outer end is asked again for (each says "this end named no note of its own"): never an end that bound a note
PIECE_EDGE_REFUSALS = ("one_head_both_ends", "end_far_beyond_head", "unread_ink_at_end")
#: `Q.CLAIMED_AREA` owners of a staff's first cell that make up the system's header (`ownership._page_binding` marks unread ink inside it `header`)
HEADER_OWNERS = ("leading_column", "clef", "key_signature", "meter")


def piece_at_system_edge_enabled() -> bool:
    """`OMR_ARC_PIECE_AT_SYSTEM_EDGE` (ROADMAP 2.422), default ON (landed 2026-12-11, Sean "Yes"; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(ENV_PIECE_AT_SYSTEM_EDGE, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _beyond(x0: float, x1: float, ex: float, sgn: int) -> bool:
    """Ink spanning page x `x0..x1` stands BEYOND an end at `ex` on its outer side (`sgn` -1 left, +1 right): any of it lies farther out than the end."""
    return x0 < ex if sgn < 0 else x1 > ex


def nothing_beyond(ex: float, sgn: int, heads: Sequence[Dict[str, Any]], usable: Any, unread: Optional[Sequence[Dict[str, Any]]], sp: float) -> bool:
    """ROADMAP 2.422: no note of the staff stands beyond the end at page x `ex` on its outer side -- no usable head's box and no stem tip lies farther out
    than the end (no look-behind: a READ note standing inside the end, however near, is the piece's own note, not one beyond it); and no note-like ink
    nobody read stands at or beyond the end, by the binder's own edge test (`HEAD_BEHIND_END_SPACES`: r8, Sean's r7b tile 4 -- a note held in doubt at the
    end is a note there, "cannot tell", never the edge). Ink inside the system's header (`header`: the clef and key) is no note; another staff's note
    (`other_staff`) is the binder's guard only, as in its own edge test."""
    for h in heads:
        if usable is not None and not usable(h["key"]):
            continue
        cx, w = float(h["cx"]), (0.0 if h.get("tip") else float(h.get("w") or 0.0))
        if _beyond(cx - w / 2.0, cx + w / 2.0, ex, sgn):
            return False
    for u in unread or ():
        if u.get("other_staff") or u.get("header"):
            continue
        if (float(u["cx"]) - ex) * sgn > -HEAD_BEHIND_END_SPACES * sp:
            return False
    return True


def piece_at_system_edge(b: Dict[str, Any], before: Dict[str, Dict[str, Any]], heads: Sequence[Dict[str, Any]], d: Dict[str, Any], usable: Any,
                         unread: Optional[Sequence[Dict[str, Any]]], sp: float) -> Dict[str, Any]:
    """ROADMAP 2.422 (`OMR_ARC_PIECE_AT_SYSTEM_EDGE`; the rule above): `b` with the ONE end that names no note of its own and has nothing of its staff beyond it
    made the system's edge (`{"edge": True, "piece_at_edge": <the refusal it replaces>}`), the other end bound to its note -- for `one_head_both_ends` the
    end's binding before the two were collapsed (`before`). Unchanged where neither end, or both, qualify, or the other end names no note."""
    open_: List[str] = []
    for s_, sgn, xk in (("left", -1, "x_left_page"), ("right", +1, "x_right_page")):
        if (b.get(s_) or {}).get("unbound") in PIECE_EDGE_REFUSALS and nothing_beyond(float(d[xk]), sgn, heads, usable, unread, sp):
            open_.append(s_)
    if len(open_) != 1:
        return b
    s_ = open_[0]
    o_ = "right" if s_ == "left" else "left"
    other = b.get(o_) or {}
    if other.get("unbound") == "one_head_both_ends":
        other = before.get(o_) or {}
    if not other.get("head"):
        return b
    out = dict(b)
    out[s_] = {"edge": True, "piece_at_edge": b[s_].get("unbound"), "was_candidates": b[s_].get("candidates")}
    out[o_] = other
    return out


# ── ROADMAP 2.369 (1): AN ARC TRACED ON THE PAGE NEEDS NO DETECTOR BOX TO BE WRITTEN ─────────────────────────────────────────────────────────
#
# THE RULE (Sean 2026-11-29: "I feel like we should get rid of the rule that throws them away and find another way to rule out bad arcs - not put
# everything in blue"; page-facts 2026-10-30: a detector box in a cell is only a witness to an arc, never the mark): a tie or slur traced along its own
# ink goes through the same binder whether or not a detector arc box agrees with it, and where the binder joins it to two notes it is written PLAIN,
# like any other arc. NEVER: an arc written in blue because no box agreed (a box is a witness, not a reading); never a run the binder refuses.
#
# THE CAUSE (2.369 step 0, 20261127-night): 2.274 step 2 (2026-11-08) wrote only witnessed runs, on the lane's own look at 50 runs; Sean judged 48
# unwitnessed runs at random: 40 whole ties or slurs, 3 pieces of real arcs, 5 another mark's ink. The 5 are ruled out by what they are
# (`OMR_ARC_NOT_ANOTHER_MARKS_INK`), never by the want of a box.
ENV_NO_DETECTOR_BOX = "OMR_ARC_NEEDS_NO_DETECTOR_BOX"


def needs_no_detector_box() -> bool:
    """`OMR_ARC_NEEDS_NO_DETECTOR_BOX` (ROADMAP 2.369), default ON since 2026-11-30 (an explicit 0/false/no/off/empty disables)."""
    return os.environ.get(ENV_NO_DETECTOR_BOX, "1").strip().lower() not in ("", "0", "false", "no", "off")


# ── ROADMAP 2.369 r3 (a): THE ARC'S OWN END IS THE ARC, NOT A NOTE ───────────────────────────────────────────────────────────────────────────
#
# THE RULE (ours, in a musician's words): ink the arc's own line runs through is the arc -- the thick tip of a tie or slur where it meets a stem or comes
# down beside its note is never "a note nobody read" standing at its end. NEVER: a blob beside the line (a head the arc stops short of, a barline crossing
# a staff line) is set aside by this -- only ink whose centre lies inside the arc's own traced line at that x; never a head a box was drawn on (narrowed
# heads, ledger columns and other staves' notes are not touched).
#
# THE CAUSE (2.369 r3, Sean's 48 scored from the file): 4 of his whole arcs (Brahms 3, 8, 13, 24) stay unwritten at `unread_ink_at_end`, and in all four
# the "unread note" is the arc's own end blob -- its centre 0.05-0.18 spaces from the traced line (line half-width 0.16-0.19), touching a stem. The
# guard (`arc_claim.unread_head_ink`) leaves out ink a CLAIM holds, and an unwitnessed run files no claim on its own strokes: the arc never took its own
# ink, so the next reader took it for a note. The two Litolff cases at the same reason (5, 23) are barline/staff-line junctions 1.3 spaces off the line:
# another cause, untouched. Acts only on runs no detector box witnesses (`ink_ends`, as the r2 flags: no arc the old path wrote is moved).
ENV_OWN_END_NOT_A_NOTE = "OMR_ARC_OWN_END_IS_NOT_A_NOTE"
#: spaces beyond the traced line's own half-width that still count as "inside the line" (the trace is sampled every few px; a tip thickens)
OWN_LINE_SLACK_SPACES = 0.1


def own_end_not_a_note_enabled() -> bool:
    """`OMR_ARC_OWN_END_IS_NOT_A_NOTE` (ROADMAP 2.369 r3 (a)), default ON since 2026-12-01 (deny-list; `=0` opts out)."""
    return _flag_on(ENV_OWN_END_NOT_A_NOTE)


def on_own_line(u: Dict[str, Any], trace: Sequence[Sequence[float]], sp: float) -> bool:
    """Whether the unread blob `u` (`cx`, `cy`) lies inside the arc's own traced line: the trace row nearest its x (within half a space) has its y band
    (`[x, y_top, y_bottom]`, the line's measured thickness) around the blob's centre, give or take `OWN_LINE_SLACK_SPACES`."""
    if not trace or sp <= 0:
        return False
    row = min(trace, key=lambda r: abs(float(r[0]) - float(u["cx"])))
    if abs(float(row[0]) - float(u["cx"])) > 0.5 * sp:
        return False
    slack = OWN_LINE_SLACK_SPACES * sp
    return float(row[1]) - slack <= float(u["cy"]) <= float(row[2]) + slack


def not_own_line(unread: Optional[Sequence[Dict[str, Any]]], trace: Sequence[Sequence[float]], sp: float) -> Optional[List[Dict[str, Any]]]:
    """`unread` without the page-ink blobs that are the arc's own line (`on_own_line`). Another staff's notes, ledger columns and heads held in doubt
    (`narrowed:` items, a box was drawn there) are kept whatever their place."""
    if unread is None:
        return None
    out = []
    for u in unread:
        blob = not u.get("other_staff") and not u.get("ledger") and not str(u.get("ordinal", "")).startswith("narrowed:")
        if blob and on_own_line(u, trace, sp):
            continue
        out.append(u)
    return out


def pair_by_height(rights: Sequence[Dict[str, Any]], lefts: Sequence[Dict[str, Any]]) -> List[Tuple[int, int]]:
    """ROADMAP 2.358 (iii): `(i, j)` for each right-edge piece `rights[i]` and left-edge piece `lefts[j]` that are each other's ONLY match: the same
    `shape` (`above` / `below`, the binder's curve side) and `y_end_spaces` (the end's height below its own staff's top line) within `JOIN_HEIGHT_SPACES`.
    A piece missing either value matches nothing."""
    def ok(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
        sa, sb, ya, yb = a.get("shape"), b.get("shape"), a.get("y_end_spaces"), b.get("y_end_spaces")
        return sa in ("above", "below") and sa == sb and ya is not None and yb is not None and abs(float(ya) - float(yb)) <= JOIN_HEIGHT_SPACES
    m = [[ok(a, b) for b in lefts] for a in rights]
    out = []
    for i in range(len(rights)):
        js = [j for j in range(len(lefts)) if m[i][j]]
        if len(js) == 1 and sum(1 for k in range(len(rights)) if m[k][js[0]]) == 1:
            out.append((i, js[0]))
    return out


def _seg_gap(px: float, py: float, x: float, y0: float, y1: float) -> float:
    lo, hi = min(y0, y1), max(y0, y1)
    dy = 0.0 if lo <= py <= hi else min(abs(py - lo), abs(py - hi))
    return ((px - x) ** 2 + dy ** 2) ** 0.5


def ink_reach(key: str, heads: Sequence[Dict[str, Any]], points: Sequence[Tuple[float, float]], sp: float,
              usable: Any = None) -> Tuple[float, Optional[str], Optional[str]]:
    """ROADMAP 2.338: how near (spaces) the arc's ink end comes to the INK of the note whose head box is `key`: the note is the head's column (every head
    box standing over it, a chord's members; `arc_claim.BIND_COLUMN_DX_WIDTHS`), its ink each member's head ink box (`arc_claim._to_head`: the head's ink
    centre where the page head found one, its box size) and each member's STEM, the line from the head to the stem's free end (the stem-tip entries the
    caller built, `arc_claim.stem_tips`). `points`: where the ink ends -- the run's own end and the traced ink's last point; the nearer counts.
    Returns `(gap_spaces, how, member)`: `how` is `head` (a read head's ink), `stem` (a stem's ink) or `unread_member` (the ink of a member no reader
    read as a note -- the chord is reached, its head is not)."""
    from . import arc_claim as AC
    ok = usable or (lambda _k: True)
    by = {h["key"]: h for h in heads if not h.get("tip")}
    hd = by.get(key)
    if hd is None or sp <= 0:
        return float("inf"), None, None
    col = [h for h in by.values() if abs(h["cx"] - hd["cx"]) <= AC.BIND_COLUMN_DX_WIDTHS * max(h["w"], hd["w"])]
    keys = {h["key"] for h in col}
    best: Tuple[float, Optional[str], Optional[str]] = (float("inf"), None, None)
    for ex, ey in points:
        for h in col:
            g = AC._to_head(h, ex, ey) / sp
            if g < best[0]:
                best = (g, "head" if ok(h["key"]) else "unread_member", h["key"])
        for t in heads:
            if t.get("tip") and t["key"] in keys:
                g = _seg_gap(ex, ey, float(t["cx"]), float(by[t["key"]]["cy"]), float(t["cy"])) / sp
                if g < best[0]:
                    best = (g, "stem", t["key"])
    return best


def _end_points(d: Dict[str, Any], side: str) -> List[Tuple[float, float]]:
    pts = [(float(d["x_%s_page" % side]), float(d["y_%s_page" % side]))]
    if d.get("x_%s_ext" % side) is not None:
        pts.append((float(d["x_%s_ext" % side]), float(d["y_%s_ext" % side])))
    return pts


def settle_by_ink(e: Dict[str, Any], heads: Sequence[Dict[str, Any]], d: Dict[str, Any], side: str, sp: float, usable: Any,
                  unread: Optional[Sequence[Dict[str, Any]]]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.338: an end the binder REFUSED as two notes about equally near (`two_columns_at_end`) or as unread head ink at the end
    (`unread_ink_at_end`), asked again by ink. Two columns: exactly ONE of them reached -> that note (its member nearest the end); both or neither -> None
    (we do not choose). Unread ink: the bound note is reached and the unread ink is NOT -> that note; else None (cannot tell stands). Returns the new
    end, `{"head", "by_ink", "reach_spaces", "reached", "was"}`, or None."""
    from . import arc_claim as AC
    why = e.get("unbound")
    pts = _end_points(d, side)
    ok = usable or (lambda _k: True)

    def pick(col_keys: Sequence[str], r: Tuple[float, Optional[str], Optional[str]]) -> Optional[Dict[str, Any]]:
        by = {h["key"]: h for h in heads if not h.get("tip")}
        mem = [by[k] for k in dict.fromkeys(col_keys) if k in by and ok(k)]
        if not mem:
            return None
        ex, ey = pts[0]
        h = min(mem, key=lambda m: AC._to_head(m, ex, ey))
        return {"head": h["key"], "column": len(mem), "by_rule": True, "by_ink": True, "reach_spaces": round(r[0], 3), "reached": r[1],
                "reached_member": r[2], "was": why}
    if why == "two_columns_at_end":
        cols = [c if isinstance(c, list) else [c] for c in (e.get("candidates") or ())]
        rs = [min((ink_reach(k, heads, pts, sp, usable) for k in c), key=lambda t: t[0]) if c else (float("inf"), None, None) for c in cols]
        hit = [i for i, r in enumerate(rs) if r[0] <= INK_REACH_SPACES]
        # ... and the other note's ink stands clearly farther (the binder's own "about equally near" margin, `BIND_COLUMN_MARGIN_SPACES`, no new number):
        # a reach just inside the cut against one just outside it is still two notes about equally near (Litolff p11 run 26: 0.79 against 1.0)
        if len(hit) == 1 and all(r[0] - rs[hit[0]][0] >= AC.BIND_COLUMN_MARGIN_SPACES for i, r in enumerate(rs) if i != hit[0]):
            got = pick(cols[hit[0]], rs[hit[0]])
            if got is not None:
                got["was_two_columns"] = cols
            return got
        return None
    if why == AC.UNREAD_INK_AT_END:
        cands = e.get("candidates") or ()
        col = cands[0] if cands and isinstance(cands[0], list) else []
        if not col:
            return None
        r = min((ink_reach(k, heads, pts, sp, usable) for k in col), key=lambda t: t[0])
        xy = e.get("unread_xy")
        ub = None
        if xy:
            ub = min((u for u in (unread or ()) if not u.get("other_staff")), key=lambda u: abs(u["cx"] - xy[0]) + abs(u["cy"] - xy[1]), default=None)
        ru = min(AC._to_head(ub, x, y) for x, y in pts) / sp if ub is not None else 0.0
        if r[0] <= INK_REACH_SPACES and ru > INK_REACH_SPACES and ru - r[0] >= AC.BIND_COLUMN_MARGIN_SPACES:
            return pick(col, r)
        return None
    return None


#: ROADMAP 2.274 step 2 round 2 (cause b, measured on the develop pages before this was written; FINDINGS "2.274 step 2 round 2"): the tracker BRIDGES stretches of columns where it saw no
#: ink (a blanked head, a stem, a barline, a dynamic); a run's thinned points then jump in x. Across the 370 written runs the OFF file already wrote whole, the largest bridge is under 2
#: spaces but for one (3.1); a bridge of 2 spaces or more is where two arcs meet at a note (a tie A->B, then an arc B->C) or where a tail of the next arc was carried on through the
#: blanked head. NOT CONFIRMED beyond the pages measured; it only ever shortens a run or abstains, never invents an end.
GAP_SPLIT_SP = 2.0
#: (cause d, FINDINGS) the end stands more than this many spaces on the arc's own side of the head it bound to (Litolff p4 runs 1, 12, 20, 99: the head nearest the ink was never boxed and
#: the bound one stood 4.5-5.2 spaces off). A stem is 3.5 spaces long (Gould; `arc_claim.TIP_MAX_SPACES` 4.5): beyond 3 a stem tip does not reach it. NOT CONFIRMED beyond the develop pages;
#: it only ever DECLINES a binding.
END_BEYOND_HEAD_SPACES = 2.0          # arcs-r2 fix 3: 3.0 -> 2.0 (r2 "what would move it" (ii); a cup's end beside its head sits within ~1.5; Brahms p20 run 18 stands 2.5 below). Only declines.
#: (cause d, FINDINGS) the ink of an arc often ends PAST its note's centre (on the head's far edge, a stem): Brahms p5 runs 14 and 86 ended 1.1 spaces past the centre of the head they belong to, outside
#: 2.166's 0.8-space look-behind, so the binder took the next head 6.5-7.1 spaces on. A head up to this far behind the end is a candidate; the closest by distance still wins.
HEAD_BEHIND_END_SPACES = 1.6
#: (cause c) three or more members: the end's own height may name an inner member only within this many spaces of it.
INNER_MEMBER_DY_SPACES = 1.2
#: a stretch of tracked ink shorter than this (spaces of x) between a bridge and the run's end is a TAIL, not an arc: dropped. Two longer stretches are two arcs (each bound alone).
MIN_PIECE_SP = 3.0
#: arcs-r2 fix 2 (an end binds only a head the ink REACHES): an arc's end stands beside its note; a stem is 3.5 spaces (Gould) and `arc_claim.TIP_MAX_SPACES` 4.5. A head farther than this from the end
#: (measured on the 1552 written ends of the ten pages: 99% stand within 4.02) means the head the ink really ends at was never boxed (Litolff p13 run 80: 6.49; Brahms p11 run 3: 83). The end is
#: `end_far_from_head` (UNREAD, the old path keeps its arc). A number that only ever DECLINES a binding (CLAUDE 4: a cut-off tuned on two plates may only narrow).
#: ⚠️ ROADMAP 2.305 r6: RETIRED from the binder (Sean 2026-11-15: no reach number in the arc rule; `arc_claim.unread_head_ink` guards the failure it stood for). Still
#: read by `ownership.adjudicate_page_arc_binding`'s arcs-r2 fix 4 (`staff_ink_vs_owner`: which STAFF, when the run's own staff and the box owner disagree) -- not this lane's.
END_REACH_SPACES = 4.0
#: (arcs-r2 fix 1's `OWN_BAR_BEHIND_SPACES` own-bar window was retired by 2.305 r6: every note of the staff is a candidate, the closest wins, two about equally near abstain.)


def pieces_of(detail: Dict[str, Any], sp: float) -> List[Dict[str, Any]]:
    """The run cut at every bridged gap of `GAP_SPLIT_SP` or more; stretches under `MIN_PIECE_SP` wide are tails and dropped. Returns one detail per piece (`points`, `ends`,
    `core_ends` = where the piece's own ink stops; an end that is the run's own end keeps the run's `core_ends`), `piece` = its index and `trimmed` = whether anything was cut off.
    A run with no such gap returns itself unchanged (a list of one, `trimmed` False)."""
    pts = detail.get("points") or []
    if len(pts) < 2 or sp <= 0:
        return [dict(detail, piece=0, trimmed=False)]
    cuts = [i + 1 for i in range(len(pts) - 1) if pts[i + 1][0] - pts[i][0] >= GAP_SPLIT_SP * sp]
    if not cuts:
        return [dict(detail, piece=0, trimmed=False)]
    bounds = [0] + cuts + [len(pts)]
    segs = [pts[a:b] for a, b in zip(bounds, bounds[1:])]
    core = detail.get("core_ends") or [pts[0][:2], pts[-1][:2]]
    out: List[Dict[str, Any]] = []
    for k, seg in enumerate(segs):
        if (seg[-1][0] - seg[0][0]) < MIN_PIECE_SP * sp:
            continue
        left = core[0] if k == 0 else [seg[0][0], seg[0][1]]
        right = core[1] if k == len(segs) - 1 else [seg[-1][0], seg[-1][1]]
        out.append(dict(detail, points=seg, core_ends=[[float(left[0]), float(left[1])], [float(right[0]), float(right[1])]],
                        ends=[[float(left[0]), float(left[1]), 0.0], [float(right[0]), float(right[1]), 0.0]], piece=len(out), trimmed=True))
    return out


#: ROADMAP 2.305 r2 (two arcs MEETING at a head, Sean's r1 tile 8 "it's two ties"): how deep (spaces) the traced ink must dip toward its notes at a head between its
#: ends, below the higher hump on EACH side, to be two arcs, and how near (spaces) the dip must come to that head's box. Only ever CUTS a run (each piece binds alone,
#: or abstains); NOT CONFIRMED beyond the real case (Litolff p5 run 76), measured there: dip 0.9 sp, 0.2 sp from the head's top.
MEET_DIP_SPACES = 0.5
MEET_NEAR_HEAD_SPACES = 1.0
#: a meeting head stands at least this far (spaces) inside both ends of the run (an end at a head is the arc's own end, not a meeting)
MEET_INSIDE_SPACES = 2.0


def split_at_meeting_heads(piece: Dict[str, Any], heads: Sequence[Sequence[float]], sp: float) -> List[Dict[str, Any]]:
    """ROADMAP 2.305 r2 (page-facts: an arc is OVER its notes; two arcs that MEET at a note each end there -- 2.281). One traced run that dips to a notehead box
    BETWEEN its ends, the ink on both sides rising at least `MEET_DIP_SPACES` higher (a cap; lower, a cup), is two arcs meeting at that head: cut there, each piece's
    end at the dip (the head then binds both). `heads` = page boxes `[x0, y0, x1, y1]`. A run with no such head returns `[piece]` unchanged."""
    pts = piece.get("points") or []
    if len(pts) < 5 or sp <= 0:
        return [piece]
    xs = [float(p[0]) for p in pts]
    ys = [float(p[1]) for p in pts]
    mid_y = ys[len(ys) // 2]
    cap = mid_y < (ys[0] + ys[-1]) / 2.0          # the ink bows UP: its notes are below it
    cuts = []
    for hb in heads:
        cx = (hb[0] + hb[2]) / 2.0
        if not (xs[0] + MEET_INSIDE_SPACES * sp < cx < xs[-1] - MEET_INSIDE_SPACES * sp):
            continue
        i = min(range(len(xs)), key=lambda k: abs(xs[k] - cx))
        if abs(xs[i] - cx) > 0.5 * sp:
            continue          # the trace has no point over this head
        yi = ys[i]
        near = (hb[1] - yi) if cap else (yi - hb[3])          # the ink stands just over (cap) / under (cup) the head
        if not (-0.5 * sp <= near <= MEET_NEAR_HEAD_SPACES * sp):
            continue
        left, right = ys[:i], ys[i + 1:]
        if not left or not right:
            continue
        if cap:
            depth = min(yi - min(left), yi - min(right))
        else:
            depth = min(max(left) - yi, max(right) - yi)
        if depth >= MEET_DIP_SPACES * sp:
            cuts.append(i)
    if not cuts:
        return [piece]
    cuts = sorted(set(cuts))
    bounds = [0] + cuts + [len(pts) - 1]
    core = piece.get("core_ends") or [pts[0][:2], pts[-1][:2]]
    out = []
    for k, (a, z) in enumerate(zip(bounds, bounds[1:])):
        seg = pts[a:z + 1]
        if (seg[-1][0] - seg[0][0]) < MIN_PIECE_SP * sp:
            continue
        left = core[0] if k == 0 else [seg[0][0], seg[0][1]]
        right = core[1] if k == len(bounds) - 2 else [seg[-1][0], seg[-1][1]]
        out.append(dict(piece, points=seg, core_ends=[[float(left[0]), float(left[1])], [float(right[0]), float(right[1])]],
                        ends=[[float(left[0]), float(left[1]), 0.0], [float(right[0]), float(right[1]), 0.0]], trimmed=True, met_at_head=True))
    return out or [piece]


def inked_witness(box: Sequence[float], runs_points: Sequence[Sequence[Sequence[float]]], sp: float, share: float) -> Optional[int]:
    """ROADMAP 2.305 r2 (`ownership._witness_by_ink`): the index of the ONE run that covers `share` of a detector arc box's INKED width (the union of every run's
    points inside the box, grown 0.5 sp in y), or None. An inked width under `MIN_PIECE_SP` spaces, or two runs that each cover the share, name none."""
    if sp <= 0:
        return None
    x0, y0, x1, y1 = box
    g = 0.5 * sp
    spans: Dict[int, Tuple[float, float]] = {}
    for i, pts in enumerate(runs_points):
        inside = [float(p[0]) for p in pts if x0 <= float(p[0]) <= x1 and y0 - g <= float(p[1]) <= y1 + g]
        if len(inside) >= 2:
            spans[i] = (min(inside), max(inside))
    if not spans:
        return None
    inked, cur = 0.0, None
    for a, z in sorted(spans.values()):
        if cur is None or a > cur[1]:
            if cur is not None:
                inked += cur[1] - cur[0]
            cur = [a, z]
        else:
            cur[1] = max(cur[1], z)
    inked += cur[1] - cur[0]
    if inked < MIN_PIECE_SP * sp:
        return None
    best = [i for i, (a, z) in spans.items() if (z - a) >= share * inked]
    return best[0] if len(best) == 1 else None


def curve_detail(run_detail: Dict[str, Any], sp: float) -> Optional[Dict[str, Any]]:
    """A `Q.SYSTEM_ARC`-shaped detail for one `Q.PAGE_ARC` run (`ownership._page_binding(page_run=...)` reads this shape): `space_page_px`, `x_left_page` / `y_left_page` /
    `x_right_page` / `y_right_page` (the run's two ends, left then right) and `trace` (`[x, y_top, y_bottom]`, one row per filed point). No `pieces`: a run is already one
    arc, so the 2.223 junction guard has nothing to test."""
    ends = run_detail.get("ends")
    pts = run_detail.get("points")
    if not ends or len(ends) != 2 or not pts or sp <= 0:
        return None
    (xl, yl, _tl), (xr, yr, _tr) = ends
    ext = {"x_left_ext": float(xl), "y_left_ext": float(yl), "x_right_ext": float(xr), "y_right_ext": float(yr)}          # r10: where the traced ink itself stops
    core = run_detail.get("core_ends")
    if core and len(core) == 2:
        # where the arc's OWN ink stops (step-1 `core_ends`), not where the extension carried the run on: the extension runs through marks that claim before an arc, up to 4 spaces,
        # and can pass the note the arc stops at (Brahms p0 staff 9: a short tie carried on through an augmentation dot into a ledger stub). Page-facts: an arc often stops SHORT
        # of its note and binds to the closest one -- measured from the ink's own end.
        (xl, yl), (xr, yr) = core
    half = 0.5 * float(run_detail.get("thickness_spaces") or 0.0) * sp
    return {"space_page_px": float(sp), "x_left_page": float(xl), "y_left_page": float(yl), "x_right_page": float(xr), "y_right_page": float(yr),
            "trace": [[float(x), float(y) - half, float(y) + half] for x, y in pts], **ext}


#: ROADMAP 2.305 r2: the gap (spaces) between the traced ink's near side and a head's near edge within which the ink LANDS on that head
LAND_GAP_SPACES = 0.5
#: ... and only in the outer share of the run's width at that end (the landing is the arc's END, not a note it passes over)
LAND_OUTER_SHARE = 0.25


def lands_on(trace: Sequence[Sequence[float]], heads: Sequence[Dict[str, Any]], hd: Dict[str, Any], sgn: int, ex: float, side: str, sp: float,
             usable: Any = None) -> Optional[Dict[str, Any]]:
    """The head INWARD of `hd` (the closest head to the end at `ex`; `sgn` -1 left end, +1 right) that the traced ink lands on within `HEAD_BEHIND_END_SPACES`
    of the end: a trace row over the head's x-span whose near side (bottom of a cap's stroke, top of a cup's) stands 0 .. `LAND_GAP_SPACES` from the head's
    near edge (top for a cap, bottom for a cup). The landed head nearest the end wins; None if there is none."""
    best = None
    # the end already sits OVER the closest head (a cap's end at or above its top, a cup's at or below its bottom, within `LAND_GAP_SPACES`): that head IS its
    # note and nothing is looked for (Brahms p0 run 21, Sean's P247: a long slur whose ink passes low over the 16th before its last note). Only an end that
    # stands beside or under the closest head -- not over it -- may have landed earlier (Litolff p5 run 76: the end 1.3 sp below the chord head's top).
    ey = None
    for t in trace:
        if ey is None or abs(float(t[0]) - ex) < abs(ey[0] - ex):
            ey = (float(t[0]), float(t[1]), float(t[2]))
    if ey is not None:
        over = (hd["cy"] - hd["h"] / 2.0) - ey[2] if side == "above" else ey[1] - (hd["cy"] + hd["h"] / 2.0)
        if over >= -LAND_GAP_SPACES * sp:
            return None
    xs = [float(t[0]) for t in trace]
    width = (max(xs) - min(xs)) if xs else 0.0
    for h in heads:
        if h["key"] == hd["key"] or h.get("tip") or (usable is not None and not usable(h["key"])):
            continue
        if not (0 < (hd["cx"] - h["cx"]) * sgn and 0 <= (ex - h["cx"]) * sgn <= min(HEAD_BEHIND_END_SPACES * sp, LAND_OUTER_SHARE * width)):
            continue          # only the run's OUTER quarter: a head further in is a note the arc passes over (r2: Litolff p15 runs 60, 66, two-note slurs)
        hx0, hx1 = h["cx"] - h["w"] / 2.0, h["cx"] + h["w"] / 2.0
        top, bot = h["cy"] - h["h"] / 2.0, h["cy"] + h["h"] / 2.0
        for t in trace:
            if not (hx0 <= float(t[0]) <= hx1):
                continue
            gap = (top - float(t[2])) if side == "above" else (float(t[1]) - bot)
            if 0 <= gap <= LAND_GAP_SPACES * sp:
                if best is None or abs(h["cx"] - ex) < abs(best["cx"] - ex):
                    best = h
                break
    return best


def ink_ends_on(d: Dict[str, Any], side: str, cands: Sequence[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.305 r10. THE RULE (page-facts, Sean 2026-11-15: "an arc ends at the notes standing where its ink ends"): where two notes are about equally
    near the arc's own end, but the traced ink itself runs ON INTO one of them -- its last traced point lies inside that note's head, and inside no other
    candidate's -- the ink ends at that note. NEVER: a point inside two heads, or inside none (then "we don't choose" stands). No number.
    Evidence: Sean's r9 tile 9, Brahms p0 staff 12: the slur 12/0/4 -> 12/1/1 whose ink runs onto 12/1/1's head (and the next tie starts there) abstained
    `two_columns_at_end` against the chord 12/1/2 / 12/1/15 to its left."""
    x, y = d.get("x_%s_ext" % side), d.get("y_%s_ext" % side)
    if x is None or y is None:
        return None
    inside = [h for h in cands if abs(float(h["cx"]) - float(x)) <= float(h["w"]) / 2.0 and abs(float(h["cy"]) - float(y)) <= float(h["h"]) / 2.0]
    keys = {h.get("head_id") or h["key"] for h in inside}
    return inside[0] if len(keys) == 1 else None


def ink_ends_in_one_column(d: Dict[str, Any], side: str, arc_side: str, cands: Sequence[Dict[str, Any]], sp: float) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.595 r5 (`OMR_ARC_END_WHERE_ITS_INK_ENDS`, the end the binder left `two_columns_at_end`). THE RULE (page-facts: "an arc ends at the notes
    standing where its ink ends"; a slur on the stem side ends at the stem's end): the arc's own ink end (`x/y_<side>_ext`, else the run's end) stands in
    the column of exactly ONE note -- across, no farther from the head's ink centre than the head is wide -- on the notes' side of the arc, no farther
    from that note's nearest head than a stem is long (`arc_claim.TIP_MAX_SPACES`): the arc ends at that note, its head nearest the end (the stem-end
    member, the 2.75 rule). NEVER: an end in no column or in two (the next note; also a chord with a second at the end, its heads side by side --
    Brahms p1 Bassoon 11, refused); a head beyond a stem's length (the shared `TIP_MAX_SPACES`: the beamed chords these slurs end on have no stem
    box, so the page's own stem cannot be read here); a head on the arc's far side. The end is ink; the head's place is its ink centre where the
    page head reader found one, else its box centre (a box answering). Evidence: Brahms p1 Flute 11 (two runs), Bassoon 11, Viola 17-18 -- his
    slurs over a tie, each left `two_columns_at_end` where its ink ends under the beamed chord's stem.
    THE NUMBER'S TWO SIDES (2.595 r6, his slur marks on Litolff p3 and Brahms p1; the gap along the stem from the end's ink to the head's ink, the
    end in that head's ink column): his note 307 ends, median 0.43 sp, 90% 1.98, max 5.94, 2 beyond 4.5; the nearest OTHER note in column where
    his note is in column too, 115 ends, median 0.39, 90% 2.56, max 4.66, 1 beyond 4.5. No empty band: the length does not tell right from wrong
    (the one-column test and the nearest member do the work); 4.5 refuses only the far tail of both. The page's own measures were tried and do not
    separate better (this staff's median stem box length + 0.5: 4 right refused / 5 wrong refused; the staff height: the same) -- 4.5 is kept.
    The COLUMN: in every binding on the two plates the head's place came from its ink centre (none took a box centre); its WIDTH is still the
    box's (the record keeps the head's ink centre and pixel count, not its ink edges -- `page_heads.mark_group_detail`; a gather would be needed)."""
    x, y = d.get("x_%s_ext" % side), d.get("y_%s_ext" % side)
    if x is None or y is None:
        x, y = d.get("x_%s_page" % side), d.get("y_%s_page" % side)
    if x is None or y is None or sp <= 0 or arc_side not in ("above", "below"):
        return None
    from . import arc_claim as AC
    x, y = float(x), float(y)
    def cx(h):
        return float(h.get("ink_cx") if h.get("ink_cx") is not None else h["cx"])
    def cy(h):
        return float(h.get("ink_cy") if h.get("ink_cy") is not None else h["cy"])
    near = [h for h in cands if abs(cx(h) - x) <= float(h["w"])]
    if not near:
        return None
    # one column: every near head within half a head width across of the others (a chord; a second's side-by-side head is two)
    xs = sorted(cx(h) for h in near)
    if xs[-1] - xs[0] > max(float(h["w"]) for h in near) * 0.5:
        return None
    notes_side = [h for h in near if (cy(h) < y if arc_side == "below" else cy(h) > y)]
    if len(notes_side) != len(near):
        return None
    hd = min(near, key=lambda h: abs(cy(h) - y))
    if abs(cy(hd) - y) > AC.TIP_MAX_SPACES * sp:
        return None
    return hd


def far_side_ends(b: Dict[str, Any], d: Dict[str, Any], box_of: Any) -> List[str]:
    """ROADMAP 2.305 r9. THE RULE (page-facts, Sean: "an arc is OVER its notes"; a cup's notes stand above its ends, a cap's below): the ends of one bound run
    (`b`, the binder's result on one staff) that name no note of that staff because its notes stand on the arc's FAR side. An end is such an end when
      * the binder found the closest note wholly on the far side (`head_on_the_arcs_far_side`), or
      * the binder found a note of the neighbouring staff on the arc's OWN side nearer than any of this staff's (`nearer_note_on_another_staff`), or
      * the end was left as "half of another arc" (`continues_in_another_curve`) and the closest note it names stands wholly on the far side of the end
        (a cup: the head's top below the end; a cap: its foot above it).
    NEVER: an end whose closest note stands beside or on the notes' side of the end (a cup under its own note) -- that is this staff's end. No number.
    Where BOTH ends are far-side ends the caller binds the run once more on the neighbouring staff on the arc's own side (`adjudicate_page_arc_binding`).
    Evidence: Brahms p0 staff 5 cups (Sean's ties P184, P186, P195) lie nearer staff 6, whose notes stand below them; staff 9 caps (his slurs P205, P209)
    lie nearer staff 8. `box_of(key)` -> the head's page box `[x0, y0, x1, y1]` or None."""
    side = b.get("side")
    far = [s_ for s_ in ("left", "right") if (b.get(s_) or {}).get("unbound") == "head_on_the_arcs_far_side"]
    if len(far) == 2 or side not in ("above", "below"):
        return far
    for s_ in ("left", "right"):
        e_ = b.get(s_) or {}
        if s_ in far:
            continue
        if e_.get("unbound") == "nearer_note_on_another_staff":
            far.append(s_)
            continue
        if e_.get("unbound") != "continues_in_another_curve" or not e_.get("candidates"):
            continue
        hb = box_of(e_["candidates"][0])
        ey = d.get("y_%s_page" % s_)
        if hb and len(hb) == 4 and ey is not None and (
                (side == "below" and float(hb[1]) > float(ey)) or (side == "above" and float(hb[3]) < float(ey))):
            far.append(s_)
    return far


def closest_binder(others: Dict[str, Sequence[Tuple[float, float]]], cells: Optional[Dict[Any, Tuple[float, float]]] = None, ink_ends: bool = True):
    """The `binder` `ownership._page_binding(page_run=...)` takes. Each end binds by Sean's rule (2026-11-15; `arc_claim._bind_end_by_rule`, ROADMAP 2.305 r6): the CLOSEST
    usable note of the staff, measured from where the ink ends, in either direction and with no reach number; two columns about equally near abstain; head-shaped ink no
    reader has read standing at the end at least about as near -> `unread_ink_at_end`; the half of an arc (`others`: the facing ends of the staff's other runs) stays
    unbound. An end with NO usable head ahead of it anywhere on the staff is the SYSTEM'S EDGE, whatever stands behind it: the arc may run on to the next system, so it is
    not ended at the last note (`{"edge": True}`; EXPORT may join it). `cells` is no longer read (r2's own-bar window retired by r6); kept for the caller's signature."""
    from . import arc_claim as AC
    from .arcs_system import ANCHOR_DY_SPACES, ANCHOR_IN_SPACES, ANCHOR_OUT_SPACES

    def binder(heads: List[Dict[str, Any]], sp: float, usable: Any, end_pitch: bool, alt: Any, d: Dict[str, Any],
               unread: Optional[Sequence[Dict[str, Any]]] = None) -> Dict[str, Any]:
        by_ink = end_by_ink_enabled()          # ROADMAP 2.338
        # ROADMAP 2.369 r2 (b)/(d): the two narrow ink-end flags act only where `ink_ends` (the caller: a run NO detector box witnesses, so no arc the old path wrote is replaced or
        # withdrawn -- measured: on a witnessed run they moved a tie to a chord's other note and held a printed tie's kind unread, Litolff p9 run 8 and p5 run 58). 2.338's flag is unchanged.
        col_ink = ink_ends and end_at_reached_column_enabled()          # the `two_columns_at_end` half
        far_ink = end_by_ink_enabled() or (ink_ends and end_at_stem_ink_enabled())          # ROADMAP 2.338 / 2.369 r2 (b): the `end_far_beyond_head` half
        own_stem = end_at_its_stem_enabled()          # ROADMAP 2.594 r3: the same refusal, its note's own STEM ink only, every run
        side = AC.curve_side(d.get("trace"), sp)
        b = {"left": None, "right": None, "side": side, "by_rule": True}
        width_sp = (float(d.get("x_right_ext", d["x_right_page"])) - float(d.get("x_left_ext", d["x_left_page"]))) / sp if sp > 0 else 0.0
        if ink_ends and own_end_not_a_note_enabled() and unread and width_sp >= MIN_PIECE_SP:
            # ROADMAP 2.369 r3 (a): the arc's own end blob is the arc, not an unread note at its end (a stretch under `MIN_PIECE_SP` is a tail, not an arc:
            # its "own line" may be nothing but the blob -- measured, Litolff p15 run 053314, a 2.7-space stroke under a chord written as a slur)
            kept = not_own_line(unread, d.get("trace") or (), sp)
            if len(kept) != len(unread):
                b["own_line_ink"] = len(unread) - len(kept)
            unread = kept
        for s_, sgn, xk, yk in (("left", -1, "x_left_page", "y_left_page"), ("right", +1, "x_right_page", "y_right_page")):
            ex = float(d[xk])
            if not any((h["cx"] - ex) * sgn > -HEAD_BEHIND_END_SPACES * sp and (usable is None or usable(h["key"])) for h in heads) \
                    and not any((u["cx"] - ex) * sgn > -HEAD_BEHIND_END_SPACES * sp for u in (unread or ()) if not u.get("other_staff")):
                # r8 (Sean's r7b tile 4, Brahms p0 `0/0/9/0/7`: a real note ADJUDICATE narrowed under a word's claim): note-like ink nobody could read standing
                # ahead of the end is a note there, not the system's edge -- the end says "cannot tell", never "edge" (which hands it to the join across systems)
                b[s_] = {"edge": True}
                continue
            # ROADMAP 2.305 r6 (`arc_claim._bind_end_by_rule`; Sean 2026-11-15, "An arc ends at the notes standing where its ink ends"): the closest note of the
            # staff in either direction, with no look-behind, own-bar window or reach number (r2's `OWN_BAR_BEHIND_SPACES` window and `END_REACH_SPACES` reach,
            # both retired here); unread head ink at the end -> cannot tell. The edge test above, the landing, chord and far-side tests below are unchanged.
            b[s_] = AC.bind_end(ex, float(d[yk]), sgn, heads, sp, side, usable, end_pitch, others=others.get(s_), by_rule=True, unread=unread,
                                behind_spaces=HEAD_BEHIND_END_SPACES)          # (`behind_spaces`: 2.281's meeting test only, never which note)
            if b[s_].get("unbound") == "two_columns_at_end" and side in ("above", "below"):
                # two notes about equally near the traced end, and the ink LANDS on one of them (r2's landing rule, Sean's r1 tile 8: the tracker carried the end on
                # past the note the ink came down onto): the ink's own end is at that note -- the closest of the notes standing where its ink ends (Litolff p5 run 76
                # piece 1, Sean's r2 tile 7, a tie). Otherwise the abstention stands.
                cand = {k for c in (b[s_].get("candidates") or ()) for k in (c if isinstance(c, list) else [c])}
                by_k = {h["key"]: h for h in heads}
                outer = max((by_k[k] for k in cand if k in by_k), key=lambda h: (h["cx"] - ex) * sgn, default=None)
                land = lands_on(d.get("trace") or (), heads, outer, sgn, ex, side, sp, usable) if outer is not None else None
                if land is not None and land["key"] in cand:
                    b[s_] = {"head": land["key"], "column": 1, "by_rule": True, "lands_on": True, "was_two_columns": sorted(cand),
                             "distance_spaces": round(AC._to_head(land, ex, float(d[yk])) / sp, 3)}
                else:
                    on = ink_ends_on(d, s_, [by_k[k] for k in cand if k in by_k])
                    if on is not None:
                        b[s_] = {"head": on["key"], "column": 1, "by_rule": True, "ink_ends_on": True, "was_two_columns": sorted(cand),
                                 "distance_spaces": round(AC._to_head(on, ex, float(d[yk])) / sp, 3)}
            if where_ink_ends_enabled() and b[s_].get("unbound") in WHERE_INK_ENDS_ASKS and side in ("above", "below"):
                # ROADMAP 2.595 r3: the curve's own ink, followed on into the note it runs into (`x/y_<side>_ext`, the tracer's extension through the claimed head),
                # ends inside exactly ONE usable head of the staff: the arc ends at that note, however many other curves meet there (a chain, a chord, a tie
                # inside a slur). Box identifies which note; the point is the ink's own end.
                live = [h for h in heads if not h.get("tip") and (usable is None or usable(h["key"]))]
                on = ink_ends_on(d, s_, live)
                if on is not None:
                    b[s_] = {"head": on["key"], "column": 1, "by_rule": True, "ink_ends_on": True, "where_ink_ends": b[s_].get("unbound"),
                             "distance_spaces": round(AC._to_head(on, ex, float(d[yk])) / sp, 3)}
                elif b[s_].get("unbound") == "two_columns_at_end":
                    # ROADMAP 2.595 r5: the ink ends in ONE note's column, at its stem's end (a slur over a tie, ending at the beamed note's stem; Brahms p1
                    # Flute 11, Bassoon 11, Viola 17-18): the arc ends at that note
                    col = ink_ends_in_one_column(d, s_, side, live, sp)
                    if col is not None:
                        b[s_] = {"head": col["key"], "column": 1, "by_rule": True, "ink_ends_in_column": True, "where_ink_ends": b[s_].get("unbound"),
                                 "distance_spaces": round(AC._to_head(col, ex, float(d[yk])) / sp, 3)}
            if (by_ink and b[s_].get("unbound") in ("two_columns_at_end", AC.UNREAD_INK_AT_END)) \
                    or (col_ink and b[s_].get("unbound") == "two_columns_at_end"):
                # ROADMAP 2.338: the refusal asked again by ink -- exactly one note's head or stem ink reached (two columns), or the note reached and the
                # unread ink not (unread ink at the end); otherwise the refusal stands
                got = settle_by_ink(b[s_], heads, d, s_, sp, usable, unread)
                if got is not None:
                    b[s_] = got
            hd = next((h for h in heads if h["key"] == b[s_].get("head")), None)
            if hd is not None and side in ("above", "below") and not hd.get("tip") and not b[s_].get("via_stem_tip") and not b[s_].get("by_ink"):
                # ROADMAP 2.305 r2 (Sean's r1 tile 8, "it goes one extra note too far"; page-facts: an arc ends AT its note): the traced ink LANDS on a head
                # INWARD of the one closest to its end -- it passes within `LAND_GAP_SPACES` of that head's near edge (a cap over its top, a cup under its
                # bottom), within the look-behind of the end -- and the tracker then carried the end on to the next note. The head the ink lands on is the end's.
                land = lands_on(d.get("trace") or (), heads, hd, sgn, ex, side, sp, usable)
                if land is not None:
                    b[s_] = dict(b[s_], head=land["key"], lands_on=True, was=hd["key"])
                    hd = land
            if hd is not None:
                ey = float(d[yk])
                # round 2 (cause c): a CHORD end. Page-facts: an arc is OVER its notes, and of stacked arcs the nearer is the tie -- the arc's side names the member: a cap (`above`) ends on the
                # TOP head of the chord, a cup (`below`) on the BOTTOM one. Measured: the end's own height picked the wrong member where the ink end rises or falls past the chord
                # (stacked arcs; a tail). Two members: the arc's side decides. Three or more: the end's own height decides only where it stands within `INNER_MEMBER_DY_SPACES` of that member,
                # else the end abstains (the middle of a stack is not read from the side).
                col_ = {}
                # ROADMAP 2.305: a head boxed twice is ONE member (`head_id`, 2.290's one identity, set by `ownership._page_head_groups`); the bound box stands for its head
                col_[hd.get("head_id") or hd["key"]] = hd
                for h in heads:
                    if h.get("tip") or abs(h["cx"] - hd["cx"]) > 0.5 * max(h["w"], hd["w"]) or (usable is not None and not usable(h["key"])):
                        continue
                    col_.setdefault(h.get("head_id") or h["key"], h)
                col_ = list(col_.values())
                if len(col_) > 1 and side in ("above", "below") and not b[s_].get("via_stem_tip") and not hd.get("tip"):
                    outer = min(col_, key=lambda h: h["cy"]) if side == "above" else max(col_, key=lambda h: h["cy"])
                    b[s_]["chord"] = len(col_)
                    b[s_]["outer_on_side"] = outer["key"] == hd["key"]
                    if outer["key"] != hd["key"]:
                        if len(col_) == 2:
                            b[s_] = dict(b[s_], head=outer["key"], chord_by_side=True, was=hd["key"], distance_spaces=round((abs(outer["cx"] - ex) + abs(outer["cy"] - ey)) / sp, 3))
                            hd = outer
                        elif abs(hd["cy"] - ey) > INNER_MEMBER_DY_SPACES * sp:
                            b[s_] = {"unbound": "chord_member_unclear", "candidates": [h["key"] for h in col_], "margin_spaces": round(INNER_MEMBER_DY_SPACES - abs(hd["cy"] - ey) / sp, 3)}
                            continue
                out_by = (hd["cx"] - ex) * sgn
                b[s_]["out_by_spaces"] = round(out_by / sp, 2)          # round 2 (cause d): how far past the ink's own end the bound head stands (negative: behind it)
                # round 2 (cause d): the end stands far on the arc's own side of the head it bound to: a nearer head was never boxed (or is another member). An arc's end sits beside its note;
                # a stem's tip (the 2.75 rule) is a candidate in its own right and is exempt.
                beyond = ((ey - hd["cy"]) if side == "below" else (hd["cy"] - ey) if side == "above" else abs(ey - hd["cy"])) / sp
                if beyond > END_BEYOND_HEAD_SPACES and not hd.get("tip") and not b[s_].get("via_stem_tip") and not b[s_].get("ink_ends_in_column"):
                    # (2.595 r5: an end `ink_ends_in_one_column` bound already stands within a stem's length of its note -- the stem's end, not far beyond it)
                    reach = ink_reach(hd["key"], heads, _end_points(d, s_), sp, usable) if (by_ink or far_ink or own_stem) else None
                    at_stem = own_stem and not (by_ink or far_ink) and reach is not None and reach[1] == "stem"
                    if reach is not None and reach[0] <= INK_REACH_SPACES and (by_ink or far_ink or at_stem):
                        # ROADMAP 2.338: far from the head's box centre, but the ink reaches the note -- its stem (a slur at the stem side), its head's ink,
                        # or a member of its chord nobody read (the chord is reached; `adjudicate_page_arc_binding` never lets such an end make a tie)
                        b[s_] = dict(b[s_], by_ink=True, reach_spaces=round(reach[0], 3), reached=reach[1], reached_member=reach[2], was="end_far_beyond_head",
                                     beyond_spaces=round(beyond, 3))
                        if at_stem:
                            b[s_]["at_its_stem"] = True          # ROADMAP 2.594 r3
                    else:
                        b[s_] = {"unbound": "end_far_beyond_head", "candidates": [hd["key"]], "margin_spaces": round(END_BEYOND_HEAD_SPACES - beyond, 3)}
                        if reach is not None:
                            b[s_]["reach_spaces"] = round(reach[0], 3) if reach[0] != float("inf") else None
                        continue
                # ROADMAP 2.305 (page-facts: an arc is OVER its notes -- a cap stands above the heads it joins, a cup below): the head stands on the arc's FAR side of
                # its end, as far as `END_BEYOND_HEAD_SPACES` (r2's own number, only declines): the ink is not this head's arc (Litolff p5 run 99: a cap over the lower
                # staff bound to the upper staff's heads 5 sp above its ends). A stem tip, which stands on the far side by design, is exempt.
                if side in ("above", "below") and -beyond > END_BEYOND_HEAD_SPACES and not hd.get("tip") and not b[s_].get("via_stem_tip"):
                    b[s_] = {"unbound": "head_on_the_arcs_far_side", "candidates": [hd["key"]], "margin_spaces": round(END_BEYOND_HEAD_SPACES + beyond, 3)}
                    continue
                if out_by > ANCHOR_OUT_SPACES * sp or out_by < -ANCHOR_IN_SPACES * sp or abs(hd["cy"] - float(d[yk])) > ANCHOR_DY_SPACES * sp:
                    b[s_]["outside_window"] = True          # the head stands outside 2.166's window: the end "stops short" (or overshoots) and the closest-note rule bound it
        before = {"left": b["left"], "right": b["right"]}
        if b["left"].get("head") is not None and b["left"].get("head") == b["right"].get("head"):
            b["left"] = b["right"] = {"unbound": "one_head_both_ends", "candidates": [b["left"]["head"]], "margin_spaces": None}
        if piece_at_system_edge_enabled():
            # ROADMAP 2.422: a piece whose outer end names no note of its own, with nothing of its staff beyond it, is half of an arc broken by the
            # system break -- that end is the system's edge (EXPORT's join across systems picks it up); the rule above `piece_at_system_edge`
            b = piece_at_system_edge(b, before, heads, d, usable, unread, sp)
        if b.get("own_line_ink"):
            # ROADMAP 2.369 r3 (a), its hold: the guard this rule relaxes also kept the run from binding its OTHER end; where an end then binds a note farther from
            # the ink than the ink's reach (`END_REACH_SPACES`, arcs-r2 fix 4's own hold) the note it would end at was not read -- cannot tell, never the far note
            # (measured: Brahms p16 run 072942, Sean's slur tile 13, the stop bound 9.7 spaces past the ink to the next bar's note; its own note is fused to a barline)
            for s_ in ("left", "right"):
                # (an end the ink itself reaches -- `by_ink`, its stem or head touched -- is at its note however far the head's centre stands)
                if b[s_].get("head") is not None and not b[s_].get("by_ink") and float(b[s_].get("distance_spaces") or 0.0) > END_REACH_SPACES:
                    b[s_] = {"unbound": "far_note_after_own_line", "candidates": [b[s_]["head"]],
                             "margin_spaces": round(END_REACH_SPACES - float(b[s_]["distance_spaces"]), 3)}
        if where_ink_ends_enabled():
            hl, hr = (b["left"] or {}).get("head"), (b["right"] or {}).get("head")
            by_k = {h["key"]: h for h in heads}
            if hl and hr and (by_k.get(hl, {}).get("head_id") or hl) == (by_k.get(hr, {}).get("head_id") or hr):
                # never both ends of one curve on one head: an end THIS rule bound goes back to its refusal
                for s_ in ("left", "right"):
                    if b[s_].get("where_ink_ends"):
                        b[s_] = {"unbound": b[s_]["where_ink_ends"], "candidates": [b[s_]["head"]], "margin_spaces": None}
            for s_, o_ in (("left", "right"), ("right", "left")):
                # ROADMAP 2.595 r4 (Litolff p3 Oboes 49): never where the OTHER end is itself unsure -- bound to one of two chord members standing
                # equally near (its second within WHERE_OTHER_END_SURE_SPACES) without the side-and-height rule choosing it; this end keeps its refusal
                if b[s_].get("where_ink_ends") and other_end_unsure(b[o_] or {}):
                    b[s_] = {"unbound": b[s_]["where_ink_ends"], "candidates": [b[s_]["head"]], "margin_spaces": None, "other_end_unsure": True}
        if d.get("open_ends"):
            # ROADMAP 2.608 (`OMR_ARC_OPEN_END_FROM_ITS_LINE`, default ON (landed 2026-12-22); the rule is `arc_open_end`'s): an end EVERY rule above left OPEN is read from the
            # arc's own line -- its tip touching or standing over one note's ink (head, stem, beam), else its curve carried on. An end bound above, or the
            # system's edge, is never touched; never both ends on one note (`fill_open_ends`).
            from . import arc_open_end as _AOE
            if _AOE.enabled():
                b = _AOE.fill_open_ends(b, d, heads, usable)
        return b
    return binder


def facing_ends(runs: Sequence[Dict[str, Any]], mine: int, staff: Sequence[int]) -> Dict[str, List[Tuple[float, float]]]:
    """For `closest_binder`: `left` = the RIGHT ends of the other runs of this staff (an arc ending near this one's left end), `right` = their LEFT ends -- exactly the
    shape 2.271's `_closest_sides` builds from the detector curves."""
    out: Dict[str, List[Tuple[float, float]]] = {"left": [], "right": []}
    for i, r in enumerate(runs):
        if i == mine or list(r.get("staff") or ()) != list(staff):
            continue
        e = r.get("ends")
        if not e or len(e) != 2:
            continue
        out["left"].append((float(e[1][0]), float(e[1][1])))
        out["right"].append((float(e[0][0]), float(e[0][1])))
    return out


# ───────────────────────────── EXPORT side: read the verdict ─────────────────────────────

def plan_of(details: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
    """The export's plan from the standing verdicts' `detail["runs"]` (one verdict per page): `written` (`[{kind, start, stop, witnesses, ...}]`), `replaced` (the detector
    arc-box subjects a written run replaces: a box all of whose witnessed runs are written), `shared_kept` (boxes that witness a written and an unwritten run: kept),
    `edges` (the ends a join across systems may pick up) and the counts by status."""
    runs: List[Dict[str, Any]] = []
    for d in details:
        runs.extend(d.get("runs") or ())
    box_runs: Dict[str, List[Dict[str, Any]]] = {}
    for r in runs:
        for w in r.get("witnesses") or ():
            box_runs.setdefault(str(w), []).append(r)
    written = [r for r in runs if r.get("status") == WRITTEN]
    replaced: Set[str] = set()
    shared_kept: Set[str] = set()

    def settled(r):
        # ROADMAP 2.305 r3 (ink is read and claimed ONCE; Sean's r2 tile 10, Litolff p5: boxes 5/0/5/3/0 and 4/11 witnessed both pieces of a cut run -- one written as a
        # tie, one abstained -- so they were "shared" and their old-path slur was written over the tie, one note too late): a box whose ink the page pass has
        # BOUND (a written run, or a run whose two heads are bound and whose kind is unread) writes nothing through the fallback, whatever else it witnesses.
        # MEASURED (2305 r3, the 8 pages): the wider rule -- a box of ANY decided run, abstentions included -- removed 43 fallback arcs a plate and 11 of Sean's
        # 98 Brahms p0 arcs that were right; a box that only witnesses abstained runs keeps its old arc until the fallback is retired (Sean's call).
        return r.get("status") == WRITTEN or bool(r.get("kind_unread"))

    for box, rs in box_runs.items():
        if any(settled(r) for r in rs):
            replaced.add(box)
    edges = [r for r in runs if r.get("status") == ABSTAINED and r.get("edge")]
    counts: Dict[str, int] = {}
    for r in runs:
        counts[str(r.get("status"))] = counts.get(str(r.get("status")), 0) + 1
        if r.get("kind_unread"):
            counts["kind_unread"] = counts.get("kind_unread", 0) + 1
    return {"written": written, "replaced": replaced, "shared_kept": shared_kept, "edges": edges, "counts": counts, "runs": runs}
