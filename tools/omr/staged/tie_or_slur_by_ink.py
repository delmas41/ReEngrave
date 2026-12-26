"""ROADMAP 2.637 -- TIES AND SLURS JUDGED BY INK. PATH: STAGED, ADJUDICATE only (the page arc pass, `ownership.adjudicate_page_arc_binding`, its
last step `ownership._ties_and_slurs_judged_by_ink`). PURE helpers here (no pipeline import); the record is read by the caller.

Switch `OMR_TIE_OR_SLUR_JUDGED_BY_INK`, LANDED ON 2026-12-24 (deny-list: only 0/false/no/off turns it off; unset and empty are ON). With it off, the record and the written file are what they were.

Sean 2026-12-24: *"We need to get ties and slurs judged by ink!"*

THE CAUSE (lane 2.637 rounds 1-3, `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`): the page binder calls two heads "the same note" when their BOX
CENTRES stand close (`ownership._page_binding._relation`, `SAME_POSITION_SPACES`); an ink place may confirm or raise a conflict, never decide. The ink
readers that would decide were never trusted alone -- and round 1 showed why: read raw, 2.593 puts the two heads of one tie on different lines. Read through
the pipeline's own accessor (`head_place_second.plain_step_of`) they are right almost everywhere a plain place is read; the one wall left is a head boxed
twice or overlapped (Bassoon 243), where the curve's own ink is the second witness.

THE RULE, as a musician says it (each sentence with its never; the numbers stand beside the rule, never in it):
  1. EACH END OF THE CURVE BELONGS TO THE NOTE WHOSE HEAD'S OWN INK THE CURVE'S INK END REACHES (`end_by_ink`). The curve's end is where its own traced
     line stops (`core_ends`); a head's ink is its claimed strokes and the strokes centred in it (2.290 / 2.608's `notes_of_page`, `page_stems.head_ink`),
     the curve's own strokes left out. NEVER by a box's centre, edge or overlap; never an accidental, a stem-less scrap or a beam (they are no head's
     ink); never a head standing wholly on the curve's far side (an arc is OVER its notes); never where two notes' ink stands about equally near
     (`COLUMN_MARGIN_SPACES`, the binder's own margin) or two heads of one chord stand about equally level with the end (`MEMBER_MARGIN_SPACES`). Today's
     binder still FINDS the end; this rule only asks whether the ink names the same head. Where it does not, the curve has no ink ends (rule 6).
  2. EACH HEAD'S LINE OR SPACE IS THE ONE ITS OWN INK READS PLAINLY (`plain_place`): the far-head ledger count where one is filed (page-facts: a far head
     is placed by its ledger lines only -- an unread count is no place), else the half-note place read along its stem (2.614), else the first look at the
     head's own ink where it reads one place and its box agrees (`head_place_second.plain_step_of`). A head boxed twice takes the place its boxes agree on.
     NEVER the raw row of the ink place reader (a reading with two candidates, or one its box disagrees with, is not a place); never the rounded box
     position.
  3. SAME LINE OR SPACE, NEIGHBOURING NOTES, SAME ACCIDENTAL: A TIE. ANOTHER ACCIDENTAL, OR NOTES BETWEEN: A SLUR. DIFFERENT LINES OR SPACES: A SLUR
     (`kind_from_places`). Of two arcs stacked over one pair of notes the farther stays a slur (page-facts, 2.595). NEVER a tie across two places.
  4. THE CURVE IS ASKED ONLY WHEN A HEAD IS IN TROUBLE (`in_trouble`): its box overlaps another head's box by at least a third (`OVERLAP_SHARE` -- a BOX
     test, and it only says WHEN to ask, never the answer), or its place was left between two readings. Then a tie's two ends stand less than one line or
     space apart (`LEVEL_STEPS`) and a slur's between two places do not (`curve_agrees`). If the curve disagrees with the heads: BLUE, never decided. A slur by notes between or by the accidental is not the curve's to witness.
  5. A CURVE TODAY'S BINDER LEAVES UNBOUND (step_conflict, end_unbound and the like) IS NEVER WRITTEN PLAIN BY THIS RULE: this rule judges only the runs
     the binder WRITES; an unbound one stays as it is, drawn as the blue seen curve (2.621).
  6. A HEAD WITH NO PLAIN INK PLACE, OR A CURVE WITH NO INK ENDS (THE INK IS SILENT): THE ARC KEEPS TODAY'S ANSWER AND STAYS PLAIN, AND ITS EVIDENCE SAYS
     SO -- "this arc's kind still comes from the boxes because its ink was silent", with which silence (`no_ink_end` / `no_plain_place`, `SILENCE_OF`) --
     and it is COUNTED (`box_counts`: the page verdict's `kind_from_box`, the written file's `arcs_tie_or_slur_kind_from_box_*`), named `box`, so the
     loss ledger finds every one (Sean 12-16: a fix that still answers from a box is not finished). NEVER decided by this rule from the box, never
     turned blue by silence alone (the manager's decision 12-24, told to Sean: a note whose ink cannot be read keeps today's answer). The blue version is
     kept as ONE NAMED OPTION in the code (`SILENT_IS_BLUE`, no environment variable reaches it): True writes those arcs blue instead.
  BLUE, AS WRITTEN (`guessed_carrier`): the run stays in the file with the kind today's binder gave it, GUESSED -- its element and its notes blue, both
     kinds its candidates, the words `tie or slur: its ink does not say which`. NEVER withdrawn to the 2.621 seen curve: measured on his pages (the build's
     first page reads), a tie taken out lost the accidental it carries into the next bar, and his B4 was written Bb4 with nothing marked.
  7. A DECIDED VERDICT OF TODAY THAT THE INK CONTRADICTS IS REPORTED IN THE RUN'S EVIDENCE (`ink_judged`), never silently overturned; only rules 3-6
     above change it, and only under the switch.

INK OR BOX, per value (as built): the curve's ends -- ink (its traced line); which head -- ink (the head's own strokes against the line's end; today's
binder FINDS the candidate, the ink must name it); the head's line or space -- ink (ledger lines, the stem's half-note read, the first look at the head);
tie or slur -- the places (ink). STILL BOX: the trouble test (box overlap: says when to ask), "notes between" where today's binder had not counted them
(boxes identify the heads between), the accidental reader `ownership._accidental_state` (today's), and THE KIND OF A RUN WHOSE INK IS SILENT (rule 6: today's binder's answer, kept plain,
named `box` in its evidence and counted). The curve's level is measured against the home
staff's five lines at each end in that staff's own half-steps (the staff's tilt between two ends a few spaces apart is not read: no local line row
exists at ADJUDICATE).
"""
from __future__ import annotations

import math
import os
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ENV = "OMR_TIE_OR_SLUR_JUDGED_BY_INK"

#: rule 6, ONE NAMED OPTION (no environment variable reaches it): False, the lane's behaviour -- a head with no plain ink place, or a curve with no ink
#: ends, keeps today's answer and stays plain, its evidence naming `box` (`SILENT_KEPT_BOX`) and counted (`box_counts`). True = written BLUE instead.
SILENT_IS_BLUE = False

#: rule 1: two notes' ink about equally near the curve's end (the binder's own `arc_claim.BIND_COLUMN_MARGIN_SPACES`), in staff spaces
COLUMN_MARGIN_SPACES = 0.5
#: rule 1: two heads of one chord about equally level with the end -- half a line-or-space (a quarter space)
MEMBER_MARGIN_SPACES = 0.25
#: two heads of a column whose levels (rule 2's place on the page) are this close stand on one line or space (a place is half a space; a tenth is one)
SAME_LEVEL_SPACES = 0.1
#: rule 1: a head standing more than this past the end, on the curve's far side, stands wholly on that side (a quarter space)
FAR_SIDE_SPACES = 0.25
#: rule 1: two heads' inks overlap ACROSS by more than this share of the narrower: one column (a chord)
COLUMN_OVERLAP_SHARE = 0.25
#: rule 1: heads looked at for an end, along the line (staff spaces): where to look only
LOOK_SPACES = 12.0
#: rule 4: a head box overlapping another head's box by at least this share of the smaller: in trouble (BOX; it says WHEN to ask the curve)
OVERLAP_SHARE = 1.0 / 3.0
#: rule 4: a tie's two ends stand LESS than this many lines-or-spaces apart (round 2's level)
LEVEL_STEPS = 1.0

# verdicts
TIE, SLUR, BLUE, KEEP = "tie", "slur", "blue", "keep"

# the reason words (the same sentences as the rule)
NO_INK_END = "tie_or_slur_curve_end_reaches_no_heads_ink"
INK_END_ANOTHER_HEAD = "tie_or_slur_curve_end_reaches_another_heads_ink"
NO_PLAIN_PLACE = "tie_or_slur_head_has_no_plain_ink_place"
TWINS_DISAGREE = "tie_or_slur_head_boxed_twice_two_places"
ACCIDENTAL_UNREAD = "tie_or_slur_same_place_accidental_unread"
CURVE_DISAGREES = "tie_or_slur_head_in_trouble_curve_disagrees"
CURVE_UNREAD = "tie_or_slur_head_in_trouble_curve_ends_unread"
SILENT_KEPT_BOX = "tie_or_slur_silent_kept_box"
#: the blue reasons rule 6 owns (the silent branch)
SILENT_REASONS = (NO_INK_END, INK_END_ANOTHER_HEAD, NO_PLAIN_PLACE, TWINS_DISAGREE, ACCIDENTAL_UNREAD)
#: every reason a written run is set BLUE with
BLUE_REASONS = SILENT_REASONS + (CURVE_DISAGREES, CURVE_UNREAD)
#: rule 6: which silence each silent reason is -- the curve has no ink end, or a head (or the accidental between two heads on one place) has no plain read
NO_INK_END_SILENCE, NO_PLAIN_PLACE_SILENCE, ACCIDENTAL_SILENCE = "no_ink_end", "no_plain_place", "accidental_unread"
SILENCE_OF = {NO_INK_END: NO_INK_END_SILENCE, INK_END_ANOTHER_HEAD: NO_INK_END_SILENCE, NO_PLAIN_PLACE: NO_PLAIN_PLACE_SILENCE,
              TWINS_DISAGREE: NO_PLAIN_PLACE_SILENCE, ACCIDENTAL_UNREAD: ACCIDENTAL_SILENCE}
#: rule 6's plain words on a run whose kind still comes from the boxes (the same sentence as the rule)
SILENT_KEPT_BOX_WORDS = {
    NO_INK_END_SILENCE: "this arc's kind still comes from the boxes because its ink was silent: the curve's ink end reaches no head's own ink",
    NO_PLAIN_PLACE_SILENCE: "this arc's kind still comes from the boxes because its ink was silent: a head's own ink reads no plain line or space",
    ACCIDENTAL_SILENCE: "this arc's kind still comes from the boxes because its ink was silent: one line or space, and the accidental is unread",
}
#: the written file's counter names (`export._count_arcs_kind_from_box`): the total, and one per silence
BOX_COUNTER = "arcs_tie_or_slur_kind_from_box"


def box_counts(runs: Iterable[Dict[str, Any]]) -> Dict[str, int]:
    """Rule 6's count: of `runs` (a page verdict's `detail["runs"]`), the WRITTEN runs whose kind still comes from the boxes because their ink was silent
    (`ink_judged.source == "box"`) -- `{total, <silence>: n}`; empty where none (and always empty with the switch off: no run carries `ink_judged`)."""
    out: Dict[str, int] = {}
    for r in runs or ():
        ij = r.get("ink_judged") or {}
        if r.get("status") != "written" or ij.get("source") != "box":
            continue
        out["total"] = out.get("total", 0) + 1
        k = ij.get("silence") or SILENCE_OF.get(ij.get("silent_why"), NO_PLAIN_PLACE_SILENCE)
        out[k] = out.get(k, 0) + 1
    return out
#: the rule name and the blue words a GUESSED run carries (EXPORT writes them at its first note)
GUESS_RULE = "tie_or_slur_by_ink"
GUESS_WORD = "tie or slur: its ink does not say which"


def guessed_carrier(kind: str, why: str) -> Dict[str, Any]:
    """BLUE as written: the run keeps today's kind, written GUESSED -- `{chosen, candidates: [kind, the other], word, rule, why}` (EXPORT's
    `_arc_follows_guess_index` draws the element and its notes blue and files the guess)."""
    other = SLUR if kind == TIE else TIE
    return dict(chosen=kind, candidates=[kind, other], word=GUESS_WORD, rule=GUESS_RULE, why=why)
#: the rules a written TODAY verdict carries whose kind already came from ONE place at both ends (`ownership._page_binding`, 2.595's stacked pair, 2.474's
#: chord twin): with the ink placing both heads at one place too, the kind stands
SAME_PLACE_RULES = ("page_binding_same_pitch_adjacent", "page_binding_same_pitch_restated", "page_binding_pitch_changed_by_accidental",
                    "page_binding_same_pitch_notes_between", "stacked_outer_is_slur")
#: the slur rules by notes between, the accidental or the stack -- the curve is not their witness (rule 4)
SLUR_NOT_THE_CURVES = ("page_binding_pitch_changed_by_accidental", "page_binding_same_pitch_notes_between", "stacked_outer_is_slur", "notes_between",
                       "accidental_changed")


def enabled() -> bool:
    """`OMR_TIE_OR_SLUR_JUDGED_BY_INK` (ROADMAP 2.637), LANDED ON 2026-12-24: on unless 0/false/no/off (deny-list; unset and empty are ON)."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def asked(entry: Dict[str, Any]) -> bool:
    """Rule 5: the only runs this rule judges -- the ones today's binder WROTE as a tie or a slur between two notes. NEVER a run it left unbound
    (`step_conflict`, `end_unbound` ...), a kind-unread run, or one with an end missing: those stay exactly as they are (drawn as the blue seen curve
    by 2.621 where the file holds no other arc there)."""
    return (entry.get("status") == "written" and entry.get("kind") in (TIE, SLUR) and bool(entry.get("start")) and bool(entry.get("stop"))
            and not entry.get("kind_unread"))


# ───────────────────────────── rule 1: which head the curve's ink end reaches ─────────────────────────────

def _dist_box(x: float, y: float, b: Sequence[float]) -> float:
    dx = max(float(b[0]) - x, 0.0, x - float(b[2]))
    dy = max(float(b[1]) - y, 0.0, y - float(b[3]))
    return math.hypot(dx, dy)


def _extent(boxes: Sequence[Sequence[float]]) -> Tuple[float, float, float, float]:
    return (min(float(b[0]) for b in boxes), min(float(b[1]) for b in boxes), max(float(b[2]) for b in boxes), max(float(b[3]) for b in boxes))


def end_by_ink(end: Sequence[float], side: Optional[str], heads: Sequence[Dict[str, Any]], sp: float, stem_side: bool = False
               ) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """Rule 1 for ONE end: the note whose head's own ink the curve's ink end `(x, y)` reaches. `heads`: the staff's read heads, each `{key, group (the
    keys of ONE printed head: its boxes), ink: [ink extents], level_y (optional: the page height of the line or space its ink reads)}` -- a head with no
    ink of its own is not looked at. `side`: `above` (a cap: its notes
    below) / `below` (a cup) / None. Returns `({head, group, d, ...}, None)` or `(None, why)`. Sizes: `sp`, the curve's own page staff space.
    `stem_side` (a SLUR only): a slur printed on the stem side of its notes starts at the stem's end, not at the head (the engraving convention), so a
    head's ink there includes the free end of the stem its ink is joined to (`stem_end`, the last space of the stem away from the head). NEVER for a tie:
    a tie is printed at the head."""
    ex, ey = float(end[0]), float(end[1])
    cands = []
    for h in heads:
        ink = h.get("ink") or ()
        if not ink:
            continue
        x0, y0, x1, y1 = _extent(ink)
        if abs((x0 + x1) / 2.0 - ex) > LOOK_SPACES * sp:
            continue
        d = min(_dist_box(ex, ey, b) for b in ink)
        if stem_side and h.get("stem_end"):
            d = min(d, _dist_box(ex, ey, h["stem_end"]))
        far = (side == "above" and y1 < ey - FAR_SIDE_SPACES * sp) or (side == "below" and y0 > ey + FAR_SIDE_SPACES * sp)
        # a head's level: the line or space its own ink reads (`level_y`, rule 2's place on the page) where one is read -- two heads fused into one piece
        # of ink (Litolff merges) share one extent but not one place; else the middle of its ink
        cy = float(h["level_y"]) if h.get("level_y") is not None else (y0 + y1) / 2.0
        cands.append(dict(key=h["key"], group=tuple(h.get("group") or (h["key"],)), d=d, far=far, xa=x0, xb=x1, cy=cy))
    near = sorted((c for c in cands if not c["far"]), key=lambda c: c["d"])
    if not near:
        return None, ("nearest_head_on_far_side" if cands else "no_head_ink_near")
    best = near[0]

    def overlaps(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
        return min(a["xb"], b["xb"]) - max(a["xa"], b["xa"]) > COLUMN_OVERLAP_SHARE * max(min(a["xb"] - a["xa"], b["xb"] - b["xa"]), 1e-6)
    col = [c for c in near if overlaps(c, best) or set(c["group"]) & set(best["group"])]
    rest = [c for c in near if c not in col]
    if rest and rest[0]["d"] - best["d"] < COLUMN_MARGIN_SPACES * sp:
        return None, "two_notes_about_equally_near"
    # one note per printed head in the column (a head boxed twice is one head)
    notes: List[List[Dict[str, Any]]] = []
    for c in sorted(col, key=lambda c: abs(c["cy"] - ey)):
        for n in notes:
            if set(n[0]["group"]) & set(c["group"]):
                n.append(c)
                break
        else:
            notes.append([c])
    pick = notes[0]
    # two boxes in the column standing on ONE line or space (a head boxed twice and not grouped, or a unison: one place) are one answer to "which line
    # or space does this end reach": the end reaches that place, and every box on it (the binder's head is the end's if it is one of them)
    while len(notes) > 1 and abs(notes[1][0]["cy"] - pick[0]["cy"]) < SAME_LEVEL_SPACES * sp:
        pick = pick + notes.pop(1)
    if len(notes) > 1 and abs(notes[1][0]["cy"] - ey) - abs(pick[0]["cy"] - ey) < MEMBER_MARGIN_SPACES * sp:
        return None, "two_heads_of_a_chord_about_equally_level"
    group = sorted({k for c in pick for k in c["group"]} | {c["key"] for c in pick})
    return dict(head=pick[0]["key"], group=group, d_spaces=round(min(c["d"] for c in pick) / sp, 3), column=len(notes)), None


# ───────────────────────────── rule 2: the head's line or space ─────────────────────────────

def place_of_group(own: Optional[int], others: Iterable[Optional[int]]) -> Tuple[Optional[int], Optional[str]]:
    """Rule 2 over one printed head: the head's own plain place; else the one place its other boxes agree on; two places among them -> None
    (`TWINS_DISAGREE`); none -> None (`NO_PLAIN_PLACE`)."""
    if own is not None:
        return int(own), None
    got = {int(v) for v in others if v is not None}
    if len(got) == 1:
        return got.pop(), None
    return None, (TWINS_DISAGREE if got else NO_PLAIN_PLACE)


# ───────────────────────────── rule 3: tie or slur from the places ─────────────────────────────

def kind_from_places(pa: int, pb: int, today_kind: str, today_rule: Optional[str], between: Optional[int], accidental: Optional[str]
                     ) -> Tuple[Optional[str], str]:
    """Rule 3: `(tie|slur|None, why)`. Different lines or spaces: a slur. One line or space: today's kind where today's binder already read ONE place at
    both ends (its notes-between, accidental and stacked rules were asked there: `SAME_PLACE_RULES`); else asked here -- notes between: a slur; the
    accidental (`none` / `restated` / `changed` / anything else = unread): none or restated a tie, changed a slur, unread None (cannot tell)."""
    if pa != pb:
        return SLUR, "different_places"
    if today_rule in SAME_PLACE_RULES or (today_kind == TIE):
        return today_kind, "one_place_as_today"
    if between:
        return SLUR, "notes_between"
    if accidental in ("none", "restated"):
        return TIE, "one_place_neighbours_same_accidental"
    if accidental == "changed":
        return SLUR, "accidental_changed"
    return None, ACCIDENTAL_UNREAD


# ───────────────────────────── rule 4: the curve, asked only in trouble ─────────────────────────────

def boxes_overlap_a_third(a: Sequence[float], b: Sequence[float]) -> bool:
    """BOX (it only says WHEN to ask the curve): two head boxes overlapping by at least a third of the smaller."""
    w = min(float(a[2]), float(b[2])) - max(float(a[0]), float(b[0]))
    h = min(float(a[3]), float(b[3])) - max(float(a[1]), float(b[1]))
    if w <= 0 or h <= 0:
        return False
    sa = (float(a[2]) - float(a[0])) * (float(a[3]) - float(a[1]))
    sb = (float(b[2]) - float(b[0])) * (float(b[3]) - float(b[1]))
    return w * h >= OVERLAP_SHARE * min(sa, sb)


def curve_steps_apart(tips: Sequence[Sequence[float]], lines: Sequence[float]) -> Optional[float]:
    """How many lines-or-spaces apart the curve's two ends stand, each measured against the home staff's five lines (its own half-step); None where the
    staff has not five lines or the tips are missing."""
    if not tips or len(tips) != 2 or not lines or len(lines) != 5:
        return None
    half = (float(lines[4]) - float(lines[0])) / 8.0
    if half <= 0:
        return None
    h0 = (float(tips[0][1]) - float(lines[0])) / half
    h1 = (float(tips[1][1]) - float(lines[0])) / half
    return abs(h0 - h1)


def curve_agrees(kind: str, apart: Optional[float]) -> Optional[bool]:
    """Rule 4: a tie's ends stand level (less than `LEVEL_STEPS` apart), a slur's between two places do not. None where the curve's ends are unread."""
    if apart is None:
        return None
    return (apart < LEVEL_STEPS) == (kind == TIE)


# ───────────────────────────── the judgement of one written run ─────────────────────────────

def judge(today_kind: str, today_rule: Optional[str], ends_ok: Tuple[Optional[str], Optional[str]], places: Tuple[Optional[int], Optional[int]],
          place_why: Tuple[Optional[str], Optional[str]], trouble: bool, apart: Optional[float], between: Optional[int], accidental: Optional[str]
          ) -> Dict[str, Any]:
    """Rules 1-6 on ONE run today's binder WROTE (rule 5: never asked of any other). `ends_ok`: per end None where the ink names the binder's head, else
    the reason it does not. Returns `{verdict: tie|slur|blue|keep, why, ink_kind}`; `keep` = today's kind stands and is ink's -- or, where the ink is
    silent (rule 6), today's kind stands PLAIN and still comes from the boxes: `{verdict: keep, why: SILENT_KEPT_BOX, source: box, silence, silent_why,
    evidence: the plain words}` (`SILENT_IS_BLUE` True, the kept option: BLUE instead)."""
    def silent(why: str) -> Dict[str, Any]:
        if SILENT_IS_BLUE:
            return dict(verdict=BLUE, why=why, silent=True)
        sil = SILENCE_OF.get(why, NO_PLAIN_PLACE_SILENCE)
        return dict(verdict=KEEP, why=SILENT_KEPT_BOX, silent=True, silent_why=why, source="box", silence=sil, evidence=SILENT_KEPT_BOX_WORDS[sil])
    for e in ends_ok:
        if e is not None:
            return silent(e if e in (NO_INK_END, INK_END_ANOTHER_HEAD) else NO_INK_END)
    pa, pb = places
    if pa is None or pb is None:
        return silent(next(w for w in place_why if w) if any(place_why) else NO_PLAIN_PLACE)
    k, kwhy = kind_from_places(pa, pb, today_kind, today_rule, between, accidental)
    if k is None:
        return silent(kwhy)
    out = dict(ink_kind=k, kind_why=kwhy, places=[pa, pb], trouble=bool(trouble))
    if trouble and not (k == SLUR and (kwhy in SLUR_NOT_THE_CURVES or today_rule in SLUR_NOT_THE_CURVES) and pa == pb):
        a = curve_agrees(k, apart)
        out["curve_steps_apart"] = None if apart is None else round(apart, 3)
        if a is None:
            return dict(out, verdict=BLUE, why=CURVE_UNREAD)
        if not a:
            return dict(out, verdict=BLUE, why=CURVE_DISAGREES)
    if k == today_kind:
        return dict(out, verdict=KEEP, why="ink_agrees")
    return dict(out, verdict=k, why="ink_" + kwhy)
