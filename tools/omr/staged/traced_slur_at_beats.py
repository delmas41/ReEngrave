"""ROADMAP 2.709 -- A TRACED SLUR THE BINDER LEFT UNWRITTEN OR OPEN IS WRITTEN AT ITS BEATS. PATH: STAGED, EXPORT only.
PURE helpers (numpy only, no pipeline import); the one caller is `export._traced_slurs_at_beats`, run by `export._pair_arcs` before the
parts' arcs are paired (the writer, `export._page_bound_slur_spans`, then writes each decided curve after every slur the binder bound).
Switch `OMR_TRACED_SLUR_WRITTEN_AT_ITS_BEATS`, default ON, landed 2026-12-28 (landing run 12; deny-list: 0/false/no/off turns it off);
off, the file is byte for byte what it was before 2.709.

THE CAUSE (Probe DX, ROADMAP 2.708; `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md` "PROBE DX"): about a third of the slurs we lose are
curves the page reader TRACED whose ends the binder could not put on one head -- two head columns at the tip, a chord, a pitch conflict
on two neighbouring notes -- so it wrote nothing, a red unread arc, or a blue dashed arc with its kind open. Sean, 2026-12-27 (page facts,
"A slur is right when its ends land on the right BEATS"): *"then a slur could be fine even if it's pitches are off. that also makes it
easier for me to change later because I only have to move a note not alos track down a missing slur"*; to the lane: *"Build it. The only
reason I would want it to be Blue is if it were giving us potentially wrong answers but if it's giving Wright answers, it should be plain."*

THE RULE, as a musician says it (Probe DX line 2, ours; the numbers stand beside it, never in it):
  Where we traced a curve but wrote no slur, or drew it only as an arc whose kind is open, write a SLUR from the note standing at its
  left tip's beat to the note standing at its right tip's beat -- on any note of the chord there; it is written plain.
  NEVER:
  * a tie: two neighbouring notes of one pitch are left alone (`TWO_NEIGHBOURING_NOTES_OF_ONE_PITCH`, page facts: a tie joins exactly two
    adjacent notes of the same pitch);
  * a straight stroke -- a beam, a run of ledger lines, a hairpin's arm: a slur BENDS, and a stroke whose own traced points do not bend
    is not one (`NOT_BENT`: its sagitta under `BEND_MIN_SPACES`, ours, tuned on two plates: it only narrows). Probe DX's two straight
    inventions (Litolff p3 Violin bar 103, ledger lines joined into one stroke through the heads; Brahms p1 Violin bar 16, a diminuendo's
    arms) are claimed by NO reader in the record (the hairpin reader did not claim those arms): what tells them is their own straightness;
  * a piece of a longer curve: an end the binder found continuing in another traced curve (`A_PIECE_OF_A_LONGER_CURVE`);
  * a slur already written on those two beats (the writer's `ALREADY_ON_THESE_BEATS`; by the FILE's notes); nor beside the slur the old
    path wrote from this curve's own detector box -- a box witnessing the curve kept its arc and the file has a slur from or to one of
    its beats (`ITS_BOX_ARC_IS_WRITTEN`): that slur IS this curve, its wrong end is a person's move, never a second slur;
  * a move of a slur the binder wrote: a run the binder WROTE is never touched (`WRITTEN_BY_THE_BINDER`), and a curve lying on the same
    ink as a written run is that run's second trace (`ON_A_WRITTEN_RUNS_INK`, the seen rule's own share);
  * an end the join across systems owns (`AN_END_OFF_THE_SYSTEM`);
  * a tip with no beat within reach, two beats about equally near, or a written note there whose ink cannot be measured -- abstain,
    counted (`NOTHING_WITHIN_REACH`, `TWO_BEATS_EQUALLY_NEAR`, `A_NOTE_THERE_HAS_NO_INK`); both tips at one beat (`BOTH_TIPS_AT_ONE_BEAT`).
  Every curve not written is counted by its reason (`traced_slur_at_beats_not_written:<reason>`); a curve it does not write keeps what it
  had before (nothing, its red arc, its blue dashed arc).

INK OR BOX, per value:
  * the curve, its tips and its bend: INK -- the traced line's own points and tips (`Q.PAGE_ARC` `points`, `tip_ends` else `core_ends`, cut
    to the run's piece: `arc_seen_not_joined.line_ink`) and its `sagitta_spaces` (measured on those points);
  * the beat at a tip: INK -- the horizontal gap from the tip to the written heads' own ink (`own_ink_extents`: `page_stems.head_ink` on
    the page stroke map, `Q.PAGE_STROKE` extents, the head claims). The detector box only says where to look for a head's ink; a written
    head with no ink of its own is never measured to, and its box only REFUSES (a note there we cannot measure: abstain), never answers;
  * which note of the chord: INK -- the head whose own strokes stand nearest the tip; the writer takes the first pair in one voice;
  * the tie test: the FILE's written pitches at the two beats, and whether a written beat stands between them;
  * the guard by beats: the FILE's notes and their slur numbers -- neither ink nor box.

CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: that the beat a curve's tip stands at is the beat of the note it ends on (Sean,
2026-12-20: a slur ends on the last note its ink stands over, even a little past it); a curve whose tip stands well out in a gap (more than
`REACH_SPACES` from any head) is left as it was. The two cut-offs (`REACH_SPACES`, `BEAT_MARGIN_SPACES`) and `BEND_MIN_SPACES` are ours,
tuned on Litolff and Brahms; they only narrow (CLAUDE [4.7]).
"""
from __future__ import annotations

import math
import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

ENV = "OMR_TRACED_SLUR_WRITTEN_AT_ITS_BEATS"

#: a tip's beat is the written beat whose heads' own ink stands within this many spaces of it, horizontally (Probe DX; ours, tuned)
REACH_SPACES = 1.25
#: the nearest beat must stand at least this much nearer than the next (spaces; Probe DX; ours, tuned)
BEAT_MARGIN_SPACES = 0.3
#: a curve bends: its sagitta is at least this many spaces (Probe DX; ours, tuned; only narrows)
BEND_MIN_SPACES = 0.3
#: two written events of one staff whose head centres stand within this share of a head's width are one beat (the seen rule's `same_note`)
SAME_BEAT_WIDTH_SHARE = 0.6

COUNT_PREFIX = "traced_slur_at_beats_not_written:"

# why a curve is not decided (counted, never silent)
NO_ROW = "no_row"
WRITTEN_BY_THE_BINDER = "written_by_the_binder"
AN_END_OFF_THE_SYSTEM = "an_end_off_the_system"
A_PIECE_OF_A_LONGER_CURVE = "a_piece_of_a_longer_curve"
NO_HOME_STAFF = "no_home_staff"
NO_INK = "line_has_no_points_in_the_record"
NOT_BENT = "not_bent"
ON_A_WRITTEN_RUNS_INK = "on_a_written_runs_ink"
NO_WRITTEN_NOTE_ON_THE_STAFF = "no_written_note_on_its_staff"
NOTHING_WITHIN_REACH = "nothing_within_reach"
TWO_BEATS_EQUALLY_NEAR = "two_beats_equally_near"
A_NOTE_THERE_HAS_NO_INK = "a_note_there_has_no_ink_to_measure"
BOTH_TIPS_AT_ONE_BEAT = "both_tips_at_one_beat"
TWO_NEIGHBOURING_NOTES_OF_ONE_PITCH = "two_neighbouring_notes_of_one_pitch"
NO_PART_HOLDS_BOTH_BEATS = "no_part_holds_both_beats"
SAME_BEATS_AS_ANOTHER_TRACE = "same_beats_as_another_trace"
# the writer's refusals (export._page_bound_slur_spans)
ALREADY_ON_THESE_BEATS = "a_slur_is_already_written_on_these_beats"
#: a detector box that witnesses the curve kept its own arc and the file has a slur from or to one of its beats: the old path wrote this curve
ITS_BOX_ARC_IS_WRITTEN = "the_old_path_wrote_this_curve_from_its_box"
NO_PAIR_IN_ONE_VOICE = "no_pair_of_notes_in_one_voice"


def enabled() -> bool:
    """`OMR_TRACED_SLUR_WRITTEN_AT_ITS_BEATS` (ROADMAP 2.709), default ON, landed 2026-12-28 (landing run 12): ON unless set to 0, false, no or off."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


# ───────────────────────────── which runs ─────────────────────────────

def not_eligible(run: Dict[str, Any]) -> Optional[str]:
    """None where the run is one this rule may write -- left unwritten by the binder, or bound at both ends with its kind unread (drawn red) --
    else the reason it is not. A run the binder WROTE is never touched; an edge run belongs to the join across systems; an end the binder found
    continuing in another curve is a piece of a longer curve."""
    if run.get("row") is None:
        return NO_ROW
    if run.get("status") == "written" and not run.get("kind_unread"):
        return WRITTEN_BY_THE_BINDER
    if run.get("edge"):
        return AN_END_OFF_THE_SYSTEM
    for side in ("left", "right"):
        if (run.get(side) or {}).get("unbound") == "continues_in_another_curve":
            return A_PIECE_OF_A_LONGER_CURVE
    return None


def home_staff(run: Dict[str, Any]) -> Optional[Tuple[int, int, int]]:
    q = str(run.get("home") or "").split("/")
    try:
        return int(q[1]), int(q[2]), int(q[3])
    except (IndexError, ValueError):
        return None


# ───────────────────────────── the notes' own ink ─────────────────────────────

def own_ink_extents(heads: Sequence[Dict[str, Any]], strokes: Dict[int, Dict[str, Any]]) -> Dict[Any, Optional[Tuple[float, float, float, float]]]:
    """INK: each written head's OWN ink extent `(x0, x1, y0, y1)` on its page -- `page_stems.head_ink` (the strokes its head claim holds, and
    every stroke that is not an upright and is centred inside the head's place; a stroke merely crossing it, a beam or a slur, is not the
    head's). A stroke two heads both take (Litolff merges) is used only by a head with no stroke of its own. `heads`: `[{id, box (x0, y0,
    x1, y1), strokes (claimed ordinals)}]`; `strokes`: `{ordinal: {kind, box}}` of the page. None where a head has no ink."""
    from .page_stems import head_ink           # pure
    ink = head_ink(heads, strokes, {})
    owners: Dict[int, int] = {}
    for mine in ink.values():
        for o in mine:
            owners[o] = owners.get(o, 0) + 1
    out: Dict[Any, Optional[Tuple[float, float, float, float]]] = {}
    for h in heads:
        mine = ink.get(h["id"]) or set()
        use = [o for o in mine if owners.get(o) == 1] or list(mine)
        bs = [strokes[o]["box"] for o in use if o in strokes]
        out[h["id"]] = (min(b[0] for b in bs), max(b[2] for b in bs), min(b[1] for b in bs), max(b[3] for b in bs)) if bs else None
    return out


def beats_of(heads: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The written BEATS of one staff, left to right. `heads`: `{glyph, ev, cx, w, ink, box, pitch, part}` -- `ev` the written event
    (part, bar, event), `cx`/`w` the head's centre and width (its box: only to group events), `ink` its own ink extent or None. One event is one
    beat; two events (two voices, two parts) whose heads stand within `SAME_BEAT_WIDTH_SHARE` of a head's width are one beat. Each beat:
    `{heads, x0, x1}` (the INK extent of its measured heads; None where none is measured), `unmeasured` (box spans of heads without ink), `cx`."""
    evs: Dict[Any, List[Dict[str, Any]]] = {}
    for h in heads:
        evs.setdefault(h["ev"], []).append(h)
    groups = [list(v) for v in evs.values()]
    groups.sort(key=lambda g: min(h["cx"] for h in g))
    merged: List[List[Dict[str, Any]]] = []
    for g in groups:
        if merged:
            last = merged[-1]
            if any(abs(a["cx"] - b["cx"]) <= SAME_BEAT_WIDTH_SHARE * max(a["w"], b["w"]) for a in last for b in g):
                last.extend(g)
                continue
        merged.append(list(g))
    out = []
    for g in merged:
        inks = [h["ink"] for h in g if h.get("ink")]
        out.append(dict(heads=g, x0=min(i[0] for i in inks) if inks else None, x1=max(i[1] for i in inks) if inks else None,
                        unmeasured=[h["box"] for h in g if not h.get("ink") and h.get("box")],
                        cx=sum(h["cx"] for h in g) / len(g)))
    out.sort(key=lambda b: b["cx"])
    return out


def _gap(x: float, x0: float, x1: float) -> float:
    return max(0.0, x0 - x, x - x1)


def beat_at(x: float, beats: Sequence[Dict[str, Any]], sp: float) -> Tuple[Optional[int], Optional[float], str]:
    """The beat a tip at page x stands at: `(index, distance in spaces, why)`. The nearest beat by its heads' own INK must be within
    `REACH_SPACES` and at least `BEAT_MARGIN_SPACES` nearer than the next; a beat whose heads have no ink to measure, standing (by box) no
    farther than that, refuses (a box never answers)."""
    meas = sorted(((_gap(x, b["x0"], b["x1"]) / sp, i) for i, b in enumerate(beats) if b["x0"] is not None))
    if not meas:
        return None, None, NOTHING_WITHIN_REACH
    d0, i0 = meas[0]
    if d0 > REACH_SPACES:
        return None, d0, NOTHING_WITHIN_REACH
    if len(meas) > 1 and meas[1][0] - d0 < BEAT_MARGIN_SPACES:
        return None, d0, TWO_BEATS_EQUALLY_NEAR
    for i, b in enumerate(beats):
        if i == i0:
            continue
        for bx in b["unmeasured"]:
            if _gap(x, bx[0], bx[1]) / sp < d0 + BEAT_MARGIN_SPACES:
                return None, d0, A_NOTE_THERE_HAS_NO_INK
    return i0, d0, "ok"


def _dist_to(tip: Sequence[float], ink: Sequence[float]) -> float:
    dx = max(ink[0] - tip[0], 0.0, tip[0] - ink[1])
    dy = max(ink[2] - tip[1], 0.0, tip[1] - ink[3])
    return math.hypot(dx, dy)


def heads_by_nearness(beat: Dict[str, Any], tip: Sequence[float], part: Any) -> List[str]:
    """The glyphs of `part`'s measured heads at `beat`, nearest the tip first (by their own ink); then its unmeasured heads (any note of the
    chord may carry the slur: an unmeasured head is only a later choice, never a reason)."""
    hs = [h for h in beat["heads"] if h["part"] == part]
    meas = sorted((h for h in hs if h.get("ink")), key=lambda h: _dist_to(tip, h["ink"]))
    return [str(h["glyph"]) for h in meas] + [str(h["glyph"]) for h in hs if not h.get("ink")]


def _pitches(beat: Dict[str, Any]) -> set:
    return {str(h["pitch"]) for h in beat["heads"] if h.get("pitch")}


# ───────────────────────────── the rule ─────────────────────────────

def decide(run: Dict[str, Any], ink: Optional[Dict[str, Any]], beats: Optional[Sequence[Dict[str, Any]]], *,
           sagitta_spaces: Optional[float], on_written_ink: bool) -> Dict[str, Any]:
    """THE RULE for one run. `ink`: `arc_seen_not_joined.line_ink` (points, tips, sp) or None; `beats`: `beats_of` its home staff (None: no
    written note there); `sagitta_spaces`: the line's bend (`Q.PAGE_ARC`); `on_written_ink`: the line lies on a written run's ink. Returns `{row, decided, why, part, starts, stops,
    start_beat, stop_beat, d}` -- `starts`/`stops` the glyphs to try at each beat (nearest the tip first), `*_beat` every written glyph there
    (the writer's guard by beats)."""
    dec: Dict[str, Any] = dict(row=str(run.get("row")), decided=False, why=None)
    why = not_eligible(run)
    if why:
        dec["why"] = why
        return dec
    if ink is None:
        dec["why"] = NO_INK
        return dec
    if on_written_ink:
        dec["why"] = ON_A_WRITTEN_RUNS_INK
        return dec
    if sagitta_spaces is None or abs(float(sagitta_spaces)) < BEND_MIN_SPACES:
        dec["why"] = NOT_BENT
        return dec
    if not beats:
        dec["why"] = NO_WRITTEN_NOTE_ON_THE_STAFF
        return dec
    sp = float(ink["sp"])
    tips = sorted(ink["tips"], key=lambda t: t[0])
    ends = [beat_at(float(t[0]), beats, sp) for t in tips]
    dec["d"] = [None if e[1] is None else round(e[1], 3) for e in ends]
    for e in ends:
        if e[0] is None:
            dec["why"] = e[2]
            return dec
    b0, b1 = ends[0][0], ends[1][0]
    if b0 == b1:
        dec["why"] = BOTH_TIPS_AT_ONE_BEAT
        return dec
    lo, hi = sorted((beats[b0]["cx"], beats[b1]["cx"]))
    between = [b for i, b in enumerate(beats) if i not in (b0, b1) and lo < b["cx"] < hi]
    if not between and _pitches(beats[b0]) & _pitches(beats[b1]):
        dec["why"] = TWO_NEIGHBOURING_NOTES_OF_ONE_PITCH
        return dec
    parts0 = {h["part"] for h in beats[b0]["heads"]}
    parts1 = {h["part"] for h in beats[b1]["heads"]}
    both = sorted(parts0 & parts1, key=lambda p: (str(type(p)), p))
    if not both:
        dec["why"] = NO_PART_HOLDS_BOTH_BEATS
        return dec
    part = both[0]
    dec.update(decided=True, why=None, part=part, starts=heads_by_nearness(beats[b0], tips[0], part),
               stops=heads_by_nearness(beats[b1], tips[1], part),
               start_beat=[str(h["glyph"]) for h in beats[b0]["heads"]], stop_beat=[str(h["glyph"]) for h in beats[b1]["heads"]],
               beats=(b0, b1))
    return dec


def refused_at_write(start_beat: set, stop_beat: set, pairs: set, box_pairs: set, kept_witness: bool) -> Optional[str]:
    """The two nevers the part's written slurs decide, by NOTES (ids of the written heads): `pairs` every slur the part holds so far, `box_pairs`
    the ones the old box path wrote. ALREADY_ON_THESE_BEATS: a slur already joins a note of the start beat to a note of the stop beat.
    ITS_BOX_ARC_IS_WRITTEN: the curve's box still witnesses an arc the old path wrote (`kept_witness`) and an old-path slur stands on either of
    its beats -- that slur is this curve's ink written once already; a second slur beside it would be the curve twice. None: neither."""
    if any((a in start_beat and b in stop_beat) or (a in stop_beat and b in start_beat) for a, b in pairs):
        return ALREADY_ON_THESE_BEATS
    if kept_witness and any(a in start_beat or a in stop_beat or b in start_beat or b in stop_beat for a, b in box_pairs):
        return ITS_BOX_ARC_IS_WRITTEN
    return None


def choose(decisions: List[Dict[str, Any]]) -> None:
    """Two traces of one curve decided onto the same two beats of one part are one slur: the later is refused (`SAME_BEATS_AS_ANOTHER_TRACE`)."""
    taken = set()
    for d in decisions:
        if not d.get("decided"):
            continue
        key = (d["part"], frozenset(d["start_beat"]), frozenset(d["stop_beat"]))
        if key in taken:
            d.update(decided=False, why=SAME_BEATS_AS_ANOTHER_TRACE)
            continue
        taken.add(key)
