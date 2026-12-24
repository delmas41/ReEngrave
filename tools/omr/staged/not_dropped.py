"""ROADMAP 2.594 -- NOTHING WE HAD IN HAND IS DROPPED WITHOUT A TRACE. PATH: STAGED (EXPORT). PURE helpers and the switches; no row filed, nothing
decided here. Callers: `export._place_fermatas`, `export._place_arcs` and the two event renderers (MusicXML `export`, `lilypond`). LEGACY reads none
of this. Registered in `reach.STAGE_OF_FILE` as EXPORT.

The owner (2026-10-12): *"I don't want any hidden. I can't fix those."*; (2026-12-16): *"we end up reading a lot more and dropping them later than
we first assume."* Each rule below is ONE switch, default ON since 2026-12-17 (deny-list: only "0"/""/"false"/"no"/"off" turn it off), and each says what the mark IS
and what the RECORD decided -- no number, no plate.

RULE 1 -- `OMR_NOT_DROPPED_FERMATA_ON_ITS_MARK` (a GAP, connected): a fermata hangs over ONE printed mark. Where ADJUDICATE gave the pause to a box
the record itself decided is the SAME printed mark as a written one -- a second box over one head (`Q.MARK_GROUP`, or `notehead_is_a_duplicate_box`
naming the box it copies), or a head box whose ink is a rest's (`claimed_by:rest` / `claimed_by:whole_rest`, the claim rows it names) -- the pause is
written on the box of that mark that IS written. NEVER: a box the record did not join to the written one; two different written marks (then nothing,
counted as before); a pause the record did not decide.
Rests on: the record's own decisions (one mark, two boxes; the rest's claim on the ink) and the engraving convention that a fermata stands over the
one note or rest sounding under it (`adjudicate_fermata_owner`'s docstring). No number.

RULE 1b -- `OMR_NOT_DROPPED_FERMATA_ON_THE_BAR_REST` (a GAP, connected): a fermata read in a bar where no box stands for it to hang on
(`no_carrier`), and the bar's ONE written mark is the whole-bar rest ADJUDICATE DECIDED the empty bar holds (`Q.EMPTY_BAR_WHOLE_REST`): the pause is
written on that rest. NEVER: a bar the record did not decide holds a whole rest; a bar with anything else written in it; a mark not read as a fermata.
Rests on: the convention that a fermata over a bar's only rest is engraved at the bar's middle (`adjudicate_fermata_owner`) and the record's own
decision of the rest. No number.

RULE 2 -- `OMR_NOT_DROPPED_ARC_OPEN_MARKED` (a REFUSAL, marked): a printed arc that the page pass traced and a detector box witnesses, whose binding
ADJUDICATE left open (an end it could not tie to one note: `end_unbound`, `step_conflict`, a system edge), is written as nothing
-- and until now nothing in the file said so. The note at the end it DID bind (else the end's own first candidate) carries the existing red words
`arc: tie or slur unread` (2.343 r2's mark, the same words) -- ONLY if that note carries no slur and no tie on that side in the file (an arc the old
path wrote there, leaving or arriving the same way, is the arc; it is never marked again). NEVER a slur or tie written, a note, a rest or a time; never a run no detector box witnesses (about 4.8
fakes a page, 2.274 step 1).
Rests on: the record's own refusal (the run is filed with its candidates); CLAUDE s4 "nothing uncertain is ever written unmarked". No number.
"""
from __future__ import annotations

import os
from typing import Any, Dict, Iterable, List, Optional, Sequence

FERMATA_ENV = "OMR_NOT_DROPPED_FERMATA_ON_ITS_MARK"
FERMATA_BAR_REST_ENV = "OMR_NOT_DROPPED_FERMATA_ON_THE_BAR_REST"
ARC_OPEN_ENV = "OMR_NOT_DROPPED_ARC_OPEN_MARKED"
#: ROADMAP 2.594 r3: rule 2 marks every note an open run names (`open_run_notes`), not only the first (`open_run_note`)
ARC_BOTH_NOTES_ENV = "OMR_NOT_DROPPED_ARC_BOTH_NOTES"

#: the run refusals RULE 2 marks: an end not tied to one note, two step readings in conflict, a system edge (when no join took it)
ARC_OPEN_WHYS = ("end_unbound", "step_conflict", "step_conflict_one_end_contested", "system_edge")
# ROADMAP 2.637 (`OMR_TIE_OR_SLUR_JUDGED_BY_INK`, built OFF; these reasons are filed only with it on): a written run the ink judged BLUE is open too --
# where 2.621 cannot draw its seen curve (two voices, both ends at one note of ours), its notes still say so; where 2.621 draws it, the words go
from .tie_or_slur_by_ink import BLUE_REASONS as _TSI_BLUE_REASONS
ARC_OPEN_WHYS = ARC_OPEN_WHYS + tuple(_TSI_BLUE_REASONS)

#: the head refusals that name ANOTHER box as the owner of the same printed mark (RULE 1)
_SAME_MARK_REFUSALS = ("notehead_is_a_duplicate_box", "claimed_by:rest", "claimed_by:whole_rest")


def _on(name: str) -> bool:
    """Default ON (landed 2026-12-17): off only when set to 0 / empty / false / no / off."""
    return os.environ.get(name, "1").strip().lower() not in ("0", "", "false", "no", "off")


def fermata_on_its_mark_enabled() -> bool:
    """`OMR_NOT_DROPPED_FERMATA_ON_ITS_MARK` (ROADMAP 2.594 rule 1), default ON (deny-list; landed 2026-12-17). EXPORT only."""
    return _on(FERMATA_ENV)


def fermata_on_the_bar_rest_enabled() -> bool:
    """`OMR_NOT_DROPPED_FERMATA_ON_THE_BAR_REST` (ROADMAP 2.594 rule 1b), default ON (deny-list; landed 2026-12-17). EXPORT only."""
    return _on(FERMATA_BAR_REST_ENV)


def decided_bar_rest(rec: Any, mark: str, carriers: Dict[str, Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """RULE 1b: the written whole-bar rest of the fermata's own bar, where ADJUDICATE DECIDED the bar holds one (`Q.EMPTY_BAR_WHOLE_REST` true) and
    that rest is the ONE thing the file writes in the bar; else None. `mark` = the fermata's glyph subject (its cell is the bar)."""
    from .record import Q
    p = str(mark).split("/")
    if len(p) < 6:
        return None
    cell = "cell/" + "/".join(p[1:5])
    v = rec.verdict(Q.EMPTY_BAR_WHOLE_REST, cell)
    if not v or v.get("outcome") != "decided" or v.get("value") is not True:
        return None
    pre = "glyph/" + "/".join(p[1:5]) + "/"
    in_bar = [d for k, d in carriers.items() if k == cell or k.startswith(pre)]
    if len(in_bar) == 1 and in_bar[0].get("glyph") == cell and in_bar[0].get("category") == "rest":
        return in_bar[0]
    return None


def arc_open_marked_enabled() -> bool:
    """`OMR_NOT_DROPPED_ARC_OPEN_MARKED` (ROADMAP 2.594 rule 2), default ON (deny-list; landed 2026-12-17). EXPORT only."""
    return _on(ARC_OPEN_ENV)


def arc_both_notes_enabled() -> bool:
    """`OMR_NOT_DROPPED_ARC_BOTH_NOTES` (ROADMAP 2.594 r3), default ON (deny-list; landed 2026-12-17). EXPORT only; acts only with `OMR_NOT_DROPPED_ARC_OPEN_MARKED`."""
    return _on(ARC_BOTH_NOTES_ENV)


def _obs_subject(rec: Any, obs_id: str) -> Optional[str]:
    idx = rec.__dict__.get("_nd_obs_by_id")
    if idx is None:
        idx = rec.__dict__["_nd_obs_by_id"] = {o.get("id"): o for o in rec.observations}
    o = idx.get(obs_id)
    return str(o["subject"]) if o is not None else None


def same_mark_boxes(rec: Any, glyph: str) -> List[str]:
    """RULE 1, pure over the record: the OTHER boxes the record decided are the same printed mark as `glyph`, in the order the record names them
    (the group's representative first). Reads `Q.MARK_GROUP` and the head's own `notehead_is_not_a_notehead` refusal; nothing else."""
    from .record import Q
    out: List[str] = []
    for o in rec.obs(Q.MARK_GROUP, glyph):
        d = o.get("detail") or {}
        for m in [d.get("rep")] + list(d.get("members") or ()):
            if m and str(m) != glyph and str(m) not in out:
                out.append(str(m))
    v = rec.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, glyph)
    if v and v.get("outcome") == "decided" and v.get("value") is True and v.get("reason") in _SAME_MARK_REFUSALS:
        ids: List[str] = []
        dup = (v.get("detail") or {}).get("duplicate_of")
        if dup:
            ids.append(str(dup))
        if str(v.get("reason")).startswith("claimed_by:"):
            ids.extend(str(u) for u in (v.get("used") or ())[1:])          # used[0] is the box's own row; the rest are the claim rows
        for i in ids:
            s = _obs_subject(rec, i)
            if s and s != glyph and s.startswith("glyph/") and s not in out:
                out.append(s)
            elif s and s.startswith("cell/"):
                # a claim filed on the CELL (no owner box named): the boxes of that cell whose OWN ink (`Q.GLYPH_STROKES`) is the claim's ink
                for t in _boxes_on_claim_ink(rec, i, s):
                    if t != glyph and t not in out:
                        out.append(t)
    return out


def _page_strokes_of(rec: Any, glyph: str) -> set:
    from .record import Q
    got: set = set()
    for o in rec.obs(Q.GLYPH_STROKES, glyph):
        for e in (o.get("detail") or {}).get("page_ink") or ():
            if isinstance(e, (list, tuple)) and e and int(e[0]) >= 0 and not (len(e) > 2 and e[2]):
                got.add(int(e[0]))
    return got


def _boxes_on_claim_ink(rec: Any, claim_id: str, cell: str) -> List[str]:
    """The glyph boxes of `cell` whose own page strokes include any stroke the claim row `claim_id` names -- joined by INK, never by box."""
    idx = rec.__dict__.get("_nd_obs_by_id") or {}
    claim = idx.get(claim_id) or {}
    strokes = {int(x[0] if isinstance(x, (list, tuple)) else x) for x in ((claim.get("detail") or {}).get("page_strokes") or ())}
    if not strokes:
        return []
    from .record import Q
    pre = "glyph/" + cell[len("cell/"):] + "/"
    out = []
    for o in rec.obs_of(Q.GLYPH_BOX):
        s = str(o["subject"])
        if s.startswith(pre) and s.count("/") == 5 and _page_strokes_of(rec, s) & strokes:
            out.append(s)
    return out


def written_same_mark(rec: Any, glyph: str, carriers: Dict[str, Dict[str, Any]]) -> Optional[str]:
    """RULE 1: the ONE written box of the printed mark `glyph` names, or None. Several written boxes of one group are one mark only when they are one
    event (same cell, same onset is not known here) -- so only a single written box is taken; two or more return None (nothing is chosen)."""
    hits = [s for s in same_mark_boxes(rec, glyph) if s in carriers and s.split("/")[:5] == glyph.split("/")[:5]]
    return hits[0] if len(hits) == 1 else None


#: ROUND 2: an end that CONTINUES IN ANOTHER CURVE is half of an arc another traced piece carries on; its `candidates` are only the staff's
#: closest note measured from the end, however far. Such a note is marked only where it stands in a bar the arc's own mark (a witnessing box)
#: stands in, or the bar beside it (an arc crosses at most one barline to its note). NEVER: a mark on a note bars away from the arc's ink
#: (measured: Brahms p1 Timpani bar 9 was marked for a piece at the system's right edge in bar 12).
ENDS_WITH_NO_NOTE_OF_THEIR_OWN = ("continues_in_another_curve",)


def _cell_of(key: Any) -> Optional[tuple]:
    """`(page, system, cell)` of a `glyph/p/s/st/c/n` key (a cell index restarts per system), else None."""
    parts = str(key).split("/")
    if len(parts) < 6 or parts[0] != "glyph":
        return None
    try:
        return int(parts[1]), int(parts[2]), int(parts[4])
    except ValueError:
        return None


def _in_or_beside_the_arcs_bars(note: str, witnesses: Any) -> bool:
    """The note stands in the bar of one of the run's witnessing boxes, or the bar beside it, on the same system."""
    c = _cell_of(note)
    if c is None:
        return False
    for w in witnesses or ():
        cw = _cell_of(w)
        if cw is not None and cw[:2] == c[:2] and abs(cw[2] - c[2]) <= 1:
            return True
    return False


def _first_glyph(cands: Any) -> Optional[str]:
    """The first `glyph/...` key in a run end's `candidates` (nested lists of keys, or `page_stroke:` strings that are not heads)."""
    stack = list(cands or ())
    while stack:
        c = stack.pop(0)
        if isinstance(c, (list, tuple)):
            stack[0:0] = list(c)
        elif isinstance(c, str) and c.startswith("glyph/"):
            return c
    return None


def _glyphs_of(cands: Any) -> List[str]:
    """Every `glyph/...` key in a run end's `candidates`, in order, once each."""
    out: List[str] = []
    stack = list(cands or ())
    while stack:
        c = stack.pop(0)
        if isinstance(c, (list, tuple)):
            stack[0:0] = list(c)
        elif isinstance(c, str) and c.startswith("glyph/") and c not in out:
            out.append(c)
    return out


OPEN_ARC_CHORD_MEMBERS_ENV = "OMR_OPEN_ARC_CHORD_MEMBERS"


def open_arc_chord_members_enabled() -> bool:
    """ROADMAP 2.593 r6, `OMR_OPEN_ARC_CHORD_MEMBERS`: ON by default (landed 2026-12-19; `0`/empty/`false`/`no`/`off` turns it off). EXPORT only."""
    return os.environ.get(OPEN_ARC_CHORD_MEMBERS_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


def open_run_note(run: Dict[str, Any]) -> Optional[tuple]:
    """RULE 2: `(note, side)` a refused run is marked on -- the head its bound end names, else its left end's first candidate, else its right's.
    `side` is the arc's side OF THAT NOTE: `start` where the note is the arc's left end (the arc leaves it), `stop` where it is the right end."""
    for side, role in (("left", "start"), ("right", "stop")):
        h = (run.get(side) or {}).get("head")
        if h:
            return str(h), role
    if run.get("edge_head"):
        return str(run["edge_head"]), ("stop" if run.get("edge") == "left" else "start")
    for side, role in (("left", "start"), ("right", "stop")):
        end = (run.get(side) or {}) if (run.get(side) or {}).get("candidates") else (((run.get("unbound") or {}).get(side)) or {})
        g = _first_glyph(end.get("candidates"))
        if g and end.get("unbound") in ENDS_WITH_NO_NOTE_OF_THEIR_OWN and not _in_or_beside_the_arcs_bars(g, run.get("witnesses")):
            continue          # round 2 (Brahms p1 Timpani bar 9): half of another curve, and its closest note stands bars from the arc's own mark
        if g:
            return g, role
    return None


def open_run_notes(run: Dict[str, Any]) -> List[tuple]:
    """ROADMAP 2.594 r3: EVERY note a refused run names, `(note, side)` -- each end's bound head, else that end's first candidate (the round-2 check:
    half of another curve names no note bars from the arc's own mark), else the system edge's note. An arc not written is missing at BOTH its notes;
    marking only the bound one hid the open end where one end bound (Litolff p2 Flutes bar 46: with the right end bound at its stem, the tie's start,
    the C6 in bar 46, lost its mark)."""
    out: List[tuple] = []
    for side, role in (("left", "start"), ("right", "stop")):
        h = (run.get(side) or {}).get("head")
        if h:
            out.append((str(h), role))
            continue
        end = (run.get(side) or {}) if (run.get(side) or {}).get("candidates") else (((run.get("unbound") or {}).get(side)) or {})
        g = _first_glyph(end.get("candidates"))
        if g and end.get("unbound") in ENDS_WITH_NO_NOTE_OF_THEIR_OWN and not _in_or_beside_the_arcs_bars(g, run.get("witnesses")):
            continue
        if g:
            out.append((g, role))
            if open_arc_chord_members_enabled():
                # ROADMAP 2.593 r6 (`OMR_OPEN_ARC_CHORD_MEMBERS`, ON since 2026-12-19): an open end whose candidates are several heads of ONE bar names
                # them all -- the arc cannot say which member it leaves, and the first may carry its own tie, which hides the mark (Litolff
                # p3 Clarinets bar 49: the open tie's first candidate was the G4, tied on its own; the E4 it leaves went unmarked)
                for g2 in _glyphs_of(end.get("candidates")):
                    if g2 != g and g2.split("/")[:5] == g.split("/")[:5]:      # the same staff, the same bar
                        out.append((g2, role))
    if not out and run.get("edge_head"):
        out.append((str(run["edge_head"]), ("stop" if run.get("edge") == "left" else "start")))
    return list(dict.fromkeys(out))


def open_runs(runs: Iterable[Dict[str, Any]], joined_edges: Sequence[str] = ()) -> List[Dict[str, Any]]:
    """RULE 2: the refused, WITNESSED runs whose binding was left open (not a kind-unread run: 2.343 r2 marks those already; not an edge a join
    across systems took: `joined_edges` = their run rows)."""
    out = []
    for r in runs or ():
        if r.get("status") != "abstained" or r.get("kind_unread") or not r.get("witnesses"):
            continue
        if str(r.get("why")) not in ARC_OPEN_WHYS:
            continue
        if r.get("row") is not None and str(r.get("row")) in joined_edges:
            continue
        out.append(r)
    return out


def event_has_arc(ev: Dict[str, Any], role: str, head: Optional[Dict[str, Any]] = None) -> bool:
    """RULE 2's never: does the written event carry a slur on the side `role` (`start`: an arc leaving it; `stop`: an arc arriving), or does the
    marked HEAD carry a tie on that side? A tie joins two heads, so another chord member's tie says nothing about this head (Litolff p2 Horns bar 44:
    the E5 of the chord is tied, the C5 is not); a slur hangs on the whole event."""
    for _n, kind in (ev.get("slur_states") or ()):
        if kind == role or kind == "continue":
            return True
    key = "tied_to_next" if role == "start" else "tied_from_prev"
    heads = [head] if head is not None else list(ev.get("noteheads") or ())
    return any(h.get(key) for h in heads)


def arcs_on_side(ev: Dict[str, Any], role: str, head: Dict[str, Any]) -> int:
    """How many arcs the written event carries on the side `role`: its slurs on that side, and the head's tie on that side."""
    n = sum(1 for _n, kind in (ev.get("slur_states") or ()) if kind == role or kind == "continue")
    return n + (1 if head.get("tied_to_next" if role == "start" else "tied_from_prev") else 0)


def open_arc_words(ev: Dict[str, Any]) -> List[str]:
    """RULE 2 at the render: the red words held for this event, each written only where the event (slur) and its head (tie) carry no arc on that side.
    ROADMAP 2.593 r8 (`OMR_OPEN_ARC_CHORD_MEMBERS`, ON since 2026-12-19): an arc the note carries is the OPEN arc only where it is not another run's -- where
    every arc on that side is a run the page wrote at this note (`head["arc_runs_written"][role]`), the open arc is still missing and its words
    stay (Litolff p3 Bassoons bar 67: the written tie to bar 68 hid the open slur of the unboxed G3, and the bar was left with no mark)."""
    out: List[str] = []
    for h in ev.get("noteheads") or ():
        for word, role in (h.get("open_arc_words") or ()):
            if word in out:
                continue
            if open_arc_chord_members_enabled():
                if arcs_on_side(ev, role, h) <= int((h.get("arc_runs_written") or {}).get(role, 0)):
                    out.append(word)
            elif not event_has_arc(ev, role, h):
                out.append(word)
    return out
