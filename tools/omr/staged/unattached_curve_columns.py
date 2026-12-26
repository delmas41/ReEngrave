"""ROADMAP 2.670 -- A CURVE NOTHING ATTACHED IS PLACED BY WHERE ITS ENDS STAND IN THE BAR, THEN JOINED TO THE NOTES THERE. PATH: STAGED.
PURE helpers (no pipeline import); the one caller in the pipeline is ADJUDICATE `adjudicators/curve_columns.adjudicate_unattached_curve_by_columns`
(`Q.UNATTACHED_CURVE_BY_COLUMNS`), placed after `Q.ONSET_COLUMN` and `Q.VOICES`; EXPORT writes what it decides (`export._unattached_curve_ties`,
read by `export._arc_reading`, and the blue marking in `export._arc_follows_guess_index`). Switch `OMR_UNATTACHED_CURVE_BY_ITS_COLUMNS`, built
OFF (allow-list: 1/true/yes/on); unset, nothing is filed and the file is byte for byte what it was.

SEAN'S PROPOSAL (2026-12-25, DECISIONS "HIS PROPOSAL FOR CURVES"): *"What if for arcs, instead of trying to connect them to notes, the starting point
is a location in the bar? ... An arc starts at that rhythmic point and ends at another ... then we try to connect it to the heads and then address the
specific pitches last?"* Told the small clean version: *"Start small clean version"* (DECISIONS 2026-12-25 20:23). His 2026-10-09 rule owns the KIND:
*"If an arc only goes from one note to the next and they are both on the same pitch it can only be a tie - never a slur."* His 2026-11-15 words own
every refusal here: *"Where two notes are about equally close, we don't choose."*

THE CAUSE (Probe DC, ledger FINDINGS "PROBE DC, ROUND 1/2"): in ADJUDICATE each end of a traced curve is given to a head BEFORE any note has a place in
its bar (`Q.PAGE_ARC_BINDING` runs before `Q.ONSET_COLUMN`), and the binder (`page_arc_bind.closest_binder`) has only distance to heads, so it refuses
where two heads are about equally near, at chords, and where the traced end ran a little past its note; those curves reach the file blue and dashed,
kind open. Inside ADJUDICATE a note has a COLUMN of page x in its bar (`Q.EVENT`), not a beat number: this rule names columns of the curve's own staff.

THE RULE, as a musician says it (the numbers stand beside it, never in it):
  A traced curve that today's binder left unattached, whose two ends each stand over ONE note-column of its own staff in its bar, on two notes that
  stand on the same line or space at neighbouring columns of one voice, is a TIE between those two notes. It is written GUESSED (blue), its
  candidates tie / not joined kept: the margin and the offsets were measured on two plates and may only narrow until another publisher confirms them
  (CLAUDE.md 4.7). Where the rule is silent the curve stays exactly as today.
  NEVER (each its own refusal word, with its candidates and signed margin, CLAUDE.md 4.7):
  * where two columns both fit an end (`TWO_COLUMNS_FIT`; "we don't choose") -- within `MARGIN_SPACES` of each other's fit;
  * where no column of its bar stands near an end (`NO_COLUMN_NEAR`), or the column there holds only a rest (`END_OVER_A_REST`) or nothing
    (`END_OVER_NO_NOTE`): a note is never invented because a curve ends over an empty column;
  * in a bar whose notes and rests do not add up to the bar, or whose sum cannot be read (`BAR_DOES_NOT_ADD_UP`, `BAR_SUM_UNREAD`): its columns
    cannot be trusted;
  * on a curve today's binder attached, on one the older box reader already ties (`OLD_READER_TIES_IT`), or on two notes another written curve
    already joins (`NOTES_ALREADY_JOINED`) -- this rule only ADDS; it never changes `closest_binder`'s answer, and where the binder bound one end the
    column must name that same note (`BINDER_BOUND_THIS_END_ELSEWHERE`);
  * where both ends name one column (`BOTH_ENDS_ONE_COLUMN`), or the two columns are not neighbours in one voice (`NOT_NEIGHBOURS_IN_ONE_VOICE`,
    `VOICES_UNREAD`), or more than one bar apart;
  * where the two notes do not stand on one line or space (`NOT_ONE_LINE_OR_SPACE`: that is a slur's question, left as today), where either
    place is guessed or unread (`PLACE_GUESSED_OR_UNREAD`), or where two notes of a chord could both be the tied one (`TWO_NOTES_COULD_BE_TIED`);
  * when the second note prints an accidental that is not the first note's own sign restated (`SECOND_NOTE_PRINTS_A_SIGN`): under his 10-09 words a
    changed pitch is a slur -- left as today;
  * across the end of a system (`OMR_ARC_EDGE_TO_NEXT_FIRST_NOTE`, Probe DA, owns that: such runs are never this rule's);
  * from the whole system's columns -- the curve's own staff only;
  * on a page with too few curves today's binder attached to measure the offsets from (`TOO_FEW_ATTACHED_TIES`): abstain on that page, counted.

INK OR BOX, per value:
  * the curve's ends: INK -- the traced run's `tip_ends`, else `core_ends`, cut to the run's piece (`arc_seen_not_joined.line_ink`, the same choice
    the seen-not-joined drawing makes; never the outermost trace points, which hold the carried extension -- round 1's mistake);
  * the bar: the barlines read on the page (GATHER `Q.CELL_BOX` x-range of the curve's own staff);
  * a note's column: INK -- the mean of its heads' own ink centres (`Q.HEAD_INK` `trimmed`); a head with no ink extent on file falls back to its
    BOX centre and is counted (`box_x_heads`);
  * the offsets (a tie's ink starts a little after its first head and stops a little before the second): INK, measured PER PAGE from that page's
    own ties today's binder attached (their tips against their heads' ink columns) -- never carried from another plate, never his truth;
  * staff space: the cell's own (`Q.CELL_STAFF_SPACE` of the bar the end stands in), local to the curve's own staff;
  * same line or space: each head's step as ADJUDICATE holds it at this point (`ownership._head_step`: the far head's ledger reading, a half note's
    place read along its stem, else its place against its own bar's lines -- ink where the ink place was filed), with `ownership._guessed_steps`
    (a guessed place abstains); both are decided BEFORE this step;
  * the second note's sign: `ownership._accidental_state` / `_printed_alteration` (the decided owner of each printed sign; an unowned sign near the
    head's BOX makes it unknown -- the box only says where to look).
"""
from __future__ import annotations

import os
import statistics
from typing import Any, Dict, List, Optional, Sequence, Tuple

ENV = "OMR_UNATTACHED_CURVE_BY_ITS_COLUMNS"

#: the rule's name in the guess the two notes carry, and its blue words (a musician's)
RULE = "unattached_curve_by_its_columns"
WORD = "tie: read from where its ends stand in the bar"
KIND_TIE = "tie"
#: the other candidate the guess carries: the curve as it was before this rule, seen and not joined
NOT_JOINED = "not_joined"

#: two columns whose fits to one end lie within this many staff spaces of each other both fit it (Probe DC round 1-2, two plates: it may only narrow)
MARGIN_SPACES = 0.5
#: an end whose best column lies farther than this many spaces from where its head should stand names no column (Probe DC)
REACH_SPACES = 2.0
#: the fewest ties today's binder attached on a page that its offsets are measured from
MIN_PAGE_TIES = 5
#: how near its note a tie's end stands in height: no farther than nine in ten of the page's own attached ties stand from theirs (this share, measured
#: per page; the attached ties of the five fresh reads stand 0.2 to 2.9 spaces from their heads' ink centres, nine in ten within about 1.9)
BESIDE_SHARE = 0.9

# the binder's refusal this rule answers: an end it left unattached (the others are not this rule's -- a kind unread, a system edge)
UNATTACHED_WHY = "end_unbound"
#: ROUND 2 (dry runs only; no switch): which bar test guards a reading -- "sum" (the bar's notes and rests add up, and the two columns are
#: neighbours in a decided voice), "none" (neighbours in a decided voice, no sum), "between" (nothing of the curve's voice stands in ink between
#: the two columns: the heads and rests on the page between them, never the bar's sum)
BAR_TEST = "sum"
SOMETHING_BETWEEN = "a_note_or_rest_stands_between"
#: ROUND 2 (dry runs only): how an end finds its note -- "column" (the column nearest the tip less the page offset, then the chord member by height)
#: or "head" (the ONE head whose own ink stands nearest the tip, measured from the head's edge on the curve's side, in x and y at once)
END_PICK = "column"

# outcomes per run
TIE = "tie"
# refusals (each a plain word; the run stays exactly as today)
TOO_FEW_ATTACHED_TIES = "too_few_attached_ties_on_the_page"
NOT_UNATTACHED = "not_left_unattached_by_the_binder"
NO_INK_ENDS = "no_ink_ends"
NO_STAFF = "no_staff_of_its_own"
OLD_READER_TIES_IT = "the_old_reader_already_ties_it"
NO_COLUMN_NEAR = "no_column_near_an_end"
TWO_COLUMNS_FIT = "two_columns_fit_an_end"
END_OVER_A_REST = "an_end_over_a_rest"
END_OVER_NO_NOTE = "an_end_over_no_note"
BOTH_ENDS_ONE_COLUMN = "both_ends_one_column"
TOO_FAR_APART = "ends_more_than_one_bar_apart"
BAR_DOES_NOT_ADD_UP = "bar_does_not_add_up"
BAR_SUM_UNREAD = "bar_sum_unread"
VOICES_UNREAD = "voices_unread"
NOT_NEIGHBOURS = "not_neighbours_in_one_voice"
PLACE_GUESSED_OR_UNREAD = "a_place_guessed_or_unread"
NOT_ONE_LINE_OR_SPACE = "not_one_line_or_space"
TWO_NOTES_COULD_BE_TIED = "two_notes_could_be_the_tied_one"
SECOND_NOTE_PRINTS_A_SIGN = "second_note_prints_a_sign"
BINDER_BOUND_ELSEWHERE = "binder_bound_this_end_elsewhere"
NOTES_ALREADY_JOINED = "notes_already_joined"
NO_BAR = "end_in_no_bar"
NOT_BESIDE = "an_end_not_beside_its_note"

REASONS = (TIE, TOO_FEW_ATTACHED_TIES, NO_INK_ENDS, NO_STAFF, OLD_READER_TIES_IT, NO_COLUMN_NEAR, TWO_COLUMNS_FIT, END_OVER_A_REST,
           END_OVER_NO_NOTE, BOTH_ENDS_ONE_COLUMN, TOO_FAR_APART, BAR_DOES_NOT_ADD_UP, BAR_SUM_UNREAD, VOICES_UNREAD, NOT_NEIGHBOURS,
           PLACE_GUESSED_OR_UNREAD, NOT_ONE_LINE_OR_SPACE, TWO_NOTES_COULD_BE_TIED, SECOND_NOTE_PRINTS_A_SIGN, BINDER_BOUND_ELSEWHERE,
           NOTES_ALREADY_JOINED, NO_BAR, NOT_BESIDE)


def enabled() -> bool:
    """`OMR_UNATTACHED_CURVE_BY_ITS_COLUMNS` (ROADMAP 2.670), built OFF: only 1/true/yes/on turns it on (allow-list)."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def is_unattached(entry: Dict[str, Any]) -> bool:
    """A run today's binder left unattached: abstained for an end it could not bind -- never a run whose kind is unread (both ends bound), never one
    at the system's edge (Probe DA's), never a written one."""
    return (entry.get("status") == "abstained" and entry.get("why") == UNATTACHED_WHY and not entry.get("kind_unread")
            and not entry.get("edge") and entry.get("row") is not None)


# ───────────────────────────── the page's offsets, from its own attached ties ─────────────────────────────

def page_offsets(attached: Sequence[Tuple[float, float, float, float, float]], heights: Sequence[float] = ()) -> Optional[Dict[str, Any]]:
    """The page's tie offsets in staff spaces from its own attached ties: each `(tip_start_x, tip_stop_x, start_column_x, stop_column_x, space)`.
    `start`: how far the tie's ink starts after its first note's column; `stop`: how far before its second note's column it stops (medians). None
    with fewer than `MIN_PAGE_TIES` usable ties (the page is not measured from another page's numbers)."""
    s, e = [], []
    for x0, x1, ca, cb, sp in attached:
        if sp <= 0 or not (ca < cb):
            continue
        s.append((x0 - ca) / sp)
        e.append((cb - x1) / sp)
    if len(s) < MIN_PAGE_TIES:
        return None
    out = {"start": round(statistics.median(s), 3), "stop": round(statistics.median(e), 3), "n": len(s)}
    hs = sorted(float(h) for h in heights)
    if len(hs) >= MIN_PAGE_TIES:
        out["beside"] = round(hs[min(len(hs) - 1, int(BESIDE_SHARE * len(hs)))], 3)
    return out


# ───────────────────────────── one end, one column ─────────────────────────────

def column_at_end(tip_x: float, offset: float, side: str, columns: Sequence[Dict[str, Any]], sp: float) -> Dict[str, Any]:
    """The ONE column an end stands over: where its head should stand is the tip less the page's offset (a start: `tip - offset * sp`; a stop:
    `tip + offset * sp`), and the nearest column of the end's own staff in its bar(s) to that place is the end's -- unless another column fits within
    `MARGIN_SPACES` of it (two fit: abstain) or none stands within `REACH_SPACES`. Returns `{"column": i | None, "why", "fit_spaces",
    "margin_spaces" (signed: second fit less first, less the margin; negative = refused), "candidates"}`."""
    want = tip_x - offset * sp if side == "start" else tip_x + offset * sp
    fits = sorted((abs(float(c["x"]) - want) / sp, i) for i, c in enumerate(columns))
    if not fits:
        return {"column": None, "why": NO_COLUMN_NEAR, "want_x": round(want, 1)}
    best = fits[0]
    out: Dict[str, Any] = {"want_x": round(want, 1), "fit_spaces": round(best[0], 3),
                           "candidates": [[columns[i].get("key"), round(f, 3)] for f, i in fits[:3]]}
    if best[0] > REACH_SPACES:
        out.update(column=None, why=NO_COLUMN_NEAR, margin_spaces=round(REACH_SPACES - best[0], 3))
        return out
    if len(fits) > 1:
        m = fits[1][0] - best[0] - MARGIN_SPACES
        out["margin_spaces"] = round(m, 3)
        if m < 0:
            out.update(column=None, why=TWO_COLUMNS_FIT)
            return out
    out.update(column=best[1], why=None)
    return out


def head_at_end(tip_x: float, tip_y: float, side: str, heads: Sequence[Dict[str, Any]], sp: float) -> Dict[str, Any]:
    """ROUND 2 variant "head": the ONE head an end stands beside -- the head whose ink box stands nearest the tip, the distance taken from its
    edge on the curve's side (a start leaves a head's RIGHT edge, a stop arrives at a head's LEFT edge; inside the head's width counts 0 across) and
    from its centre in height. Heads on one line or space of one column are one note (twins). Another note within `MARGIN_SPACES`: abstain; the
    nearest farther than `REACH_SPACES`: abstain. Each head `{"glyph", "column", "step", "box": [x0, y0, x1, y1]}`."""
    best: Dict[Any, Tuple[float, Dict[str, Any]]] = {}
    for h in heads:
        x0, y0, x1, y1 = h["box"]
        edge = x1 if side == "start" else x0
        dx = tip_x - edge if side == "start" else edge - tip_x
        dx = 0.0 if (x0 <= tip_x <= x1) else abs(dx)
        dy = tip_y - (y0 + y1) / 2.0
        d = (dx * dx + dy * dy) ** 0.5 / sp
        k = (h["column"], h.get("step"))
        if k not in best or d < best[k][0]:
            best[k] = (d, h)
    ranked = sorted(best.values(), key=lambda t: (t[0], t[1]["glyph"]))
    if not ranked:
        return {"head": None, "why": NO_COLUMN_NEAR}
    out: Dict[str, Any] = {"fit_spaces": round(ranked[0][0], 3), "candidates": [[t[1]["glyph"], round(t[0], 3)] for t in ranked[:3]]}
    if ranked[0][0] > REACH_SPACES:
        out.update(head=None, why=NO_COLUMN_NEAR)
        return out
    if len(ranked) > 1:
        m = ranked[1][0] - ranked[0][0] - MARGIN_SPACES
        out["margin_spaces"] = round(m, 3)
        if m < 0:
            same_col = ranked[1][1]["column"] == ranked[0][1]["column"]
            out.update(head=None, why=TWO_NOTES_COULD_BE_TIED if same_col else TWO_COLUMNS_FIT)
            return out
    out.update(head=ranked[0][1], why=None)
    return out


# ───────────────────────────── the bar adds up ─────────────────────────────

def bar_adds_up(voice_events: Sequence[Sequence[Dict[str, Any]]], bar_beats: Optional[float]) -> Tuple[Optional[bool], Optional[str]]:
    """Do this bar's notes and rests add up to the bar, in every voice? `voice_events`: per voice, its events in order, each `{"beats": float | None,
    "whole_rest": bool}`. A voice that is one whole rest fills the bar whatever the meter (page-facts: a whole rest means the BAR). `(True, None)`,
    `(False, BAR_DOES_NOT_ADD_UP)`, or `(None, BAR_SUM_UNREAD)` where a length or the meter is not read."""
    if bar_beats is None or bar_beats <= 0:
        return None, BAR_SUM_UNREAD
    for evs in voice_events:
        if not evs:
            continue
        if len(evs) == 1 and evs[0].get("whole_rest"):
            continue
        if any(e.get("beats") is None for e in evs):
            return None, BAR_SUM_UNREAD
        if abs(sum(float(e["beats"]) for e in evs) - bar_beats) > 1e-6:
            return False, BAR_DOES_NOT_ADD_UP
    return True, None


# ───────────────────────────── the two notes ─────────────────────────────

def end_note(heads: Sequence[Dict[str, Any]], tip_y: float, sp: float, beside: Optional[float] = None
             ) -> Tuple[Optional[Dict[str, Any]], Optional[str], Dict[str, Any]]:
    """Which note of a column an end stands beside: the head whose own ink stands nearest the end's tip in height (a tie stands level with the ONE
    head it ties, just outside it). Heads at one line or space in one column are one note (a twin box). Two notes about equally near -- within
    `MARGIN_SPACES` -- abstain ("we don't choose"). Each head `{"glyph", "step", "guessed", "y"}`; a head with no height cannot be measured."""
    by_step: Dict[Any, List[Dict[str, Any]]] = {}
    for h in heads:
        by_step.setdefault(h.get("step"), []).append(h)
    ranked = []
    for st, hs in by_step.items():
        ys = [float(h["y"]) for h in hs if h.get("y") is not None]
        if not ys:
            return None, PLACE_GUESSED_OR_UNREAD, {"no_height": [h["glyph"] for h in hs]}
        ranked.append((min(abs(y - tip_y) for y in ys) / sp, st, hs))
    ranked.sort(key=lambda t: t[0])
    det: Dict[str, Any] = {"near_spaces": [[r[1], round(r[0], 3)] for r in ranked[:3]]}
    if len(ranked) > 1:
        m = ranked[1][0] - ranked[0][0] - MARGIN_SPACES
        det["margin_spaces"] = round(m, 3)
        if m < 0:
            det["candidates"] = [[h["glyph"] for h in r[2]] for r in ranked[:2]]
            return None, TWO_NOTES_COULD_BE_TIED, det
    if beside is None:
        return None, NOT_BESIDE, det
    det["beside_margin_spaces"] = round(beside - ranked[0][0], 3)
    if ranked[0][0] > beside:
        return None, NOT_BESIDE, det
    hs = sorted(ranked[0][2], key=lambda h: h["glyph"])
    if len(hs) > 1:
        det["twins"] = [h["glyph"] for h in hs]
    return hs[0], None, det


def tied_pair(heads_a: Sequence[Dict[str, Any]], heads_b: Sequence[Dict[str, Any]], tip_ya: float, tip_yb: float, sp: float,
              beside: Optional[float] = None) -> Tuple[Optional[Tuple[str, str]], str, Dict[str, Any]]:
    """The tie's two notes: the note each end stands beside (`end_note`), and they must stand on ONE line or space. A place guessed or unread on
    either abstains (its step cannot say); two places is not a tie (a slur's question, left as today). Returns `(pair | None, why, detail)`."""
    det: Dict[str, Any] = {"steps_a": [h.get("step") for h in heads_a], "steps_b": [h.get("step") for h in heads_b]}
    a, why, da = end_note(heads_a, tip_ya, sp, beside)
    det["start_note"] = da
    if a is None:
        return None, why, det
    b, why, db = end_note(heads_b, tip_yb, sp, beside)
    det["stop_note"] = db
    if b is None:
        return None, why, det
    if a.get("step") is None or b.get("step") is None or a.get("guessed") or b.get("guessed"):
        return None, PLACE_GUESSED_OR_UNREAD, det
    if int(a["step"]) != int(b["step"]):
        return None, NOT_ONE_LINE_OR_SPACE, det
    return (a["glyph"], b["glyph"]), TIE, det


def sign_allows_tie(stop_state: str, start_state: str, stop_alt: Optional[str], start_alt: Optional[str]) -> bool:
    """The second note prints no sign, or prints the very sign the first note prints (restated): a tie may stand. Any other sign on the second
    note -- or one whose reading is unknown -- changes or may change its pitch: under Sean's 10-09 words that is not a tie, and it is left as today."""
    if stop_state == "none":
        return True
    return stop_state == "printed" and start_state == "printed" and stop_alt is not None and stop_alt == start_alt


def neighbours_in_voice(order: Sequence[str], a: str, b: str) -> bool:
    """Are columns `a` and `b` next to each other in this voice's order of events (no note or rest of the voice between)? `order`: the voice's
    event keys across the two bars, in time order."""
    try:
        ia, ib = order.index(a), order.index(b)
    except ValueError:
        return False
    return ib == ia + 1
