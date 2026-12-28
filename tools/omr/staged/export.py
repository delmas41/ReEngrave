"""EXPORT — a MusicXML file, and a record of what did not reach it.

⚠️ **THIS IS NOT A PORT OF `tools/omr/export.py`.** It takes that module's
POSITIONS — nine "detected then dropped on the way out" bugs were paid for
there and each is a rule stated below — and it reuses its pure renderers
(`_mxl_note`, `_mxl_attributes_block`, `_mxl_measure_rest`, `_score_partwise`,
`voicing.group_chords_in_measure`), because those ARE the positions in
executable form. What it does not take is the structure: the legacy exporter
walks nested page dicts and infers what it can; this reads a record in which
every fact was decided by a named decision that also recorded its evidence.

⚠️⚠️ **AND IT EMITS A COVERAGE RECORD BESIDE THE FILE, WHICH IS THE POINT.**
The bug class this project has paid for nine times is a signal recognised and
then lost between the reader and the file. `export_coverage.py` catches it
after the fact by comparing our output against a truth file. Here the exporter
says it itself: for every notation family MusicXML can carry, `coverage()`
reports how many were written and — when that is zero — WHICH of four
different things is true.

    emitted       we wrote them
    abstained     the decision ran and declined, with its reasons
    stub          the decision is declared `stub=True`
    starved       ...and its input is never gathered either
    NO_QUANTITY   ⚠️ the staged vocabulary has no such quantity AT ALL

⚠️⚠️⚠️ **`NO_QUANTITY` IS THE ONE THAT MATTERS AND RESTS ARE IN IT.** There is
no `Q.REST`, no rest adjudicator, no rest stub and no `wants` naming one —
`grep -rn 'rest' tools/omr/staged/record.py` finds three matches and all three
are the word "rest" inside `*rest` unpacking and "rests on". Meanwhile the
detector puts them in the log: **228 rest glyphs on Beethoven 5 / Litolff p.3,
350 on Brahms 1 p.2, 118 on Mahler 5 p.2**, every one of them in `glyph_box`
and read by nothing. That is the detected-then-dropped family occurring inside
the architecture built to stop it, and it is worse than the four starved
stubs, because a stub at least abstains 2,728 times and says
`not_implemented`. Nothing anywhere declares the rests.

So `coverage()` counts the DETECTIONS for each unrepresented family and prints
them beside the zero — a zero is a suspect, not a result, and this is its
positive control.

    python3 -m tools.omr.staged.export staged.json --out score.musicxml
    python3 -m tools.omr.staged.export staged.json --coverage-only
"""

from __future__ import annotations

import argparse
import collections
import copy
import os
import statistics
import json
import pathlib
import re
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from .. import export as _legacy
from . import export_unison as _export_unison
from ..voicing import group_chords_in_measure, split_events_into_voices
from . import one_chord
from . import note_stems as _NSTEMS
from . import red_bar_reasons as _RBR
from . import adjudicate as A
from . import arc_claim as _arc_claim
from . import page_arc_bind as _page_arc_bind
from . import head_place_ink as _hpi_words
from . import arc_seen_not_joined as _arc_seen     # ROADMAP 2.621 (ON): an arc we see is drawn blue where we cannot join it
from . import traced_slur_at_beats as _tsb       # ROADMAP 2.709 (ON): a traced slur the binder left unwritten or open is written at its beats
from . import not_dropped as _not_dropped        # ROADMAP 2.594: the switches (default ON since 2026-12-17) of 'nothing we had in hand is dropped without a trace'
# ⚠️ Imported as a bare module name, not through the dotted module path:
# `wiring.details` matches a detail key by bare substring, and a dot followed
# by the module's first three letters reads as a consumer of
# `Q.GLYPH_BAND_DISTANCE`'s home-staff flag that nothing is (CLAUDE.md §4d's
# third blind spot).
from .adjudicators import ownership as _ownership_rules
_OWNER_NOT_READ_REASONS = _ownership_rules.OWNER_NOT_READ_REASONS
from .adjudicators.rhythm import (METER_RETURN_NOT_READ_REASON, PLAYERS_APART_AT_A_REST, wind_bars_keep_two_lines_enabled,
                                  wind_players_keep_their_lines_enabled)
from .record import Q, meter_at
from . import staccato_ink as _staccato_ink        # ROADMAP 2.629 rule C (one printed dot written once)
from . import mark_ends as _ME                      # ROADMAP 2.656 r2: what this module files of every mark, bar and decision of its own (no byte of the file depends on it)
from . import seen_not_written as _snw              # ROADMAP 2.640 (LANDED ON 2026-12-24): a mark seen and not written gets a red word at its spot


#: `OMR_HOLD_OUT_UNIDENTIFIED` and `OMR_METER_SEGMENTS` — PROMOTED at roadmap
#: 0.2b (docs/flags-2026-09.md §1, "promote — remove now"): both were
#: default-ON and unconditionally measured better, so the flags are gone and
#: what follows is the behaviour they always defaulted to.
#:
#: **A staff the join could not NAME is held out of the file** rather than
#: emitted as a part of its own (Sean, 2026-09-17: *"hold out - I want
#: truth"*). Emitting a part is a positive claim — a `<part>` says *"here is
#: an instrument"*; what we know about an unnamed staff is *"this music
#: belongs to a part we could not name"* — and on Litolff Beethoven 5 pp.1-4
#: the old behaviour invented 25 instruments on top of the 12 the page
#: prints. The music is counted, never swallowed: every note on a held-out
#: staff is dropped under `staff_not_identified` and the accounting control
#: stays an EQUALITY. Scoped to the `slot` join: on the `fragments` fallback
#: nothing is named, so holding out the unidentified would hold out the
#: whole document; there, one part per staff remains the honest answer.
#:
#: **The meter in force is read PER BAR** (`record.meter_at`, `Q.METER`'s
#: `segments`), not once per staff-run, so a printed mid-system meter change
#: reaches the file at the bar it is actually printed on. Measured strictly
#: better on every ENGRAVED fixture (Brahms 1 iv's `¢`: 0 of 24 parts to all
#: 24; Beethoven 5 / Litolff's printed `3/4`: moved from bar 1 to bar 9,
#: where the hand-read truth puts it) — see
#: `benchmarks/omr-staged-meter-segments-2026-09/FINDINGS.md`.
WHOLE_REST_INK_ENV = "OMR_WHOLE_REST_INK"
#: ROADMAP 2.58. Write a head whose decided owner is ANOTHER staff, and which
#: that staff holds no copy of, on the owner staff (Sean 2026-10-06:
#: *"All note heads should be found and written on their staff"*). ON since
#: 2026-11-23 (Sean, after ROADMAP 2.337; `out/print/mark_identity_relocate.png`).
RELOCATE_AT_EXPORT_ENV = "OMR_RELOCATE_AT_EXPORT"
#: A relocated head within this many staff spaces (page pixels, both axes) of
#: a head the owner's cell already holds is the SAME ink, not a second note.
RELOCATE_COLLISION_SPACES = 0.75


def _ink_place_on() -> bool:
    """ROADMAP 2.593 r10: whether a reader in `head_place_ink.INK_READERS` reads the head\'s place from its ink (`Q.NOTEHEAD_STAFF_POSITION_INK`)."""
    from . import head_place_ink as _hpi_seam
    return _hpi_seam.enabled()


def relocate_at_export_enabled() -> bool:
    """`OMR_RELOCATE_AT_EXPORT` -- DEFAULT ON (Sean 2026-11-23, after ROADMAP 2.337);
    "0"/"false"/"no"/"off" restores the pre-2.58 exporter (which DROPS the head).
    Read ONCE per export, never per notehead."""
    return os.environ.get(RELOCATE_AT_EXPORT_ENV, "").strip().lower() not in (
        "0", "false", "no", "off")


#: ROADMAP 2.117 (Sean, 2026-10-14: *"I want to make sure that the measure
#: math isn't keeping us from getting info. If we have a bar and know that
#: there is a quarter note in the measure on beat 1, I don't want that [lost]
#: because we can't figure out beat 3."*). A bar whose voices do not sum to
#: the meter keeps what was read on either side of its unread span.
#: `1`/`true`/`yes`/`on` writes it; `measure` PLANS it and reports what it
#: would have written but writes the file exactly as OFF does (the
#: measurement-first step of the item); anything else is OFF.
PARTIAL_BARS_ENV = "OMR_PARTIAL_BARS"


def partial_bars_mode() -> str:
    """`"on"` (DEFAULT, Sean 2026-10-14: *"Land 2.117 on"*), `"measure"` (plans
    and reports only) or `"off"` (`0`/`off`/`false`/`no`). Read once per part,
    never per bar. Unset means on; a value that is set but unknown is OFF (an
    allow-list, like every flag here)."""
    v = os.environ.get(PARTIAL_BARS_ENV, "").strip().lower()
    if v == "":
        return "on"
    if v in ("1", "true", "yes", "on"):
        return "on"
    if v == "measure":
        return "measure"
    return "off"


#: ROADMAP 2.374 (a), flag `OMR_GAP_UNREAD_ONLY`, default ON since 2026-12-01 (an explicit 0/false/no/off/empty disables). STAGED EXPORT. THE RULE, as a musician says
#: it: "a red gap marks the unread ink; a note that was read stays written beside it." The partial-bar planner's gap used to run over the
#: boxes' CENTRES plus 0.6 of a head width each side, and every read head inside was dropped (counted, no raise): 25 of 31 judged notes
#: Sean said were real were lost that way. With the flag the gap is the unread boxes' own span (their edges, no margin); a scrap box
#: (a sliver, a clipped fragment, a rest piece: not a mark) does not stretch it where a real unread box stands in the bar; a read head is
#: dropped only where its onset is truly unknowable -- BETWEEN two real unread boxes, or after a value that was only guessed -- and each is
#: counted under its own reason, never `unread_gap_in_partial_bar`. Never a head written twice, never one moved to another onset.
GAP_UNREAD_ONLY_ENV = "OMR_GAP_UNREAD_ONLY"


def gap_unread_only_enabled() -> bool:
    """ROADMAP 2.374 (a). Default ON since 2026-12-01; an explicit 0/false/no/off/empty disables."""
    return os.environ.get(GAP_UNREAD_ONLY_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


#: ROADMAP 2.374 r2 (a2), default ON since 2026-12-01, read only together with `OMR_GAP_UNREAD_ONLY`: an unread box standing straight above or below a read head
#: is marked red beside that head and never stretches the gap over it.
GAP_MATE_MARKED_ENV = "OMR_GAP_MATE_MARKED"


def gap_mate_marked_enabled() -> bool:
    """ROADMAP 2.374 r2 (a2). Default ON since 2026-12-01; an explicit 0/false/no/off/empty disables."""
    return os.environ.get(GAP_MATE_MARKED_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


#: ROADMAP 2.173 (Sean, 2026-10-19: *"Written in red instead of held out is
#: the way to go"*). A bar whose durations do not add up to the meter is
#: WRITTEN with exactly what was read -- each event at its own read value and
#: its own READ/GUESSED status, nothing invented, no padding rest -- and the
#: whole bar is drawn red with one bar-level marking, "does not add up:
#: should hold X, counted Y". DEFAULT OFF (an allow-list, like every flag
#: here): OFF is byte-identical to the 2.8 hold-out. Applies to the bars
#: `_bar_holds_out` refuses AND the 2.117 partial-bar planner could not place
#: (a partial bar is not a held bar and keeps its own path).
RED_BARS_ENV = "OMR_RED_BARS"
RED_BAR_WORD_PREFIX = "does not add up"


def red_bars_enabled() -> bool:
    """`OMR_RED_BARS` -- DEFAULT ON (Sean 2026-10-19/20); `0`/`false`/`no`/`off` disables."""
    return os.environ.get(RED_BARS_ENV, "").strip().lower() not in (
        "0", "false", "no", "off")


def _quarters_text(q: float) -> str:
    """6 -> "6", 2.5 -> "2.5", 1/3 -> "0.333" (quarters, never rounded to fit)."""
    q = round(float(q), 3)
    return ("%d" % q) if q == int(q) else ("%g" % q)


def _red_bar_quarters(held: Dict[str, Any]) -> List[float]:
    return [round(v["units"] / held["divisions"], 6) for v in held["voices"]]


def _red_bar_words(held: Dict[str, Any]) -> str:
    """The bar-level marking, off the held detail: want vs counted, in quarters.
    Two voices that count differently are both named."""
    counted = _red_bar_quarters(held)
    c = (_quarters_text(counted[0]) if len(set(counted)) == 1
         else " / ".join(_quarters_text(x) for x in counted))
    return "%s: should hold %s, counted %s (quarters)" % (
        RED_BAR_WORD_PREFIX, _quarters_text(held["want_quarters"]), c)


def _red_bar_applies(held: Optional[Dict[str, Any]]) -> bool:
    """A held bar is written red unless a lone WHOLE-BAR REST disagrees with
    the meter: that rest means the bar, two parts of the system disagree about
    how long the bar is, and it has no value of its own to keep (it stays
    held, counted, as 2.79 left it)."""
    return (held is not None and red_bars_enabled()
            and not any(v.get("measure_rest_length_disagrees")
                        for v in held["voices"]))


def _red_bar_rows(events: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """What the bar holds, per event, with its READ/GUESSED status, so the
    coverage keeps what the red drawing hides."""
    rows: List[Dict[str, Any]] = []
    for ev in events:
        if ev.get("kind") == "rest":
            r = ev.get("rest") or {}
            rows.append({"kind": "rest", "beats": ev.get("duration_beats"),
                         "measure_rest": bool(r.get("measure_rest")),
                         "status": "GUESSED" if r.get("guess") else "READ",
                         "glyph": r.get("glyph") or ev.get("glyph")})
            continue
        for h in ev.get("noteheads") or ():
            rows.append({"kind": "note", "pitch": h.get("pitch"),
                         "beats": h.get("duration_beats"),
                         "type": h.get("duration_type"),
                         "status": "GUESSED" if h.get("guess") else "READ",
                         "glyph": h.get("glyph")})
    return rows


def whole_rest_ink_enabled() -> bool:
    """`OMR_WHOLE_REST_INK` — refuse to write a NOTE where the record says the
    ink is a whole rest (`Q.NOTEHEAD_IS_A_WHOLE_REST`).

    **DEFAULT ON, which is the behaviour that shipped on 2026-09-15.** The flag
    exists so the decision to keep it is Sean's and reversible in one word, not
    because anything measured against it. Off restores the pre-2026-09-15
    exporter exactly: the verdict is still DECIDED and still on the record, and
    only the refusal — and its `ink_is_a_whole_rest` count — goes away.

    ⚠️⚠️ **WHY IT IS FLAGGED AT ALL WHEN NOTHING ELSE IN THIS FAMILY IS: IT
    DELETES NOTES.** Every other staged repair adds an element or withholds one
    the record never decided; this one removes 22 pitched `<note>` elements
    from a file a human would otherwise clean up by hand. The evidence for it
    is strong and it is the right kind — 25 of 25 fires cropped and read
    against the print, zero of them a real note — but it is **one document, one
    publisher, four pages of ~16**, on the *low-res bitonal* end of the corpus,
    and `benchmarks/omr-note-where-silence-2026-09/FINDINGS.md` §3 records that
    **two of the six cuts sit on a plateau one step wide or less**. A
    behaviour that deletes music on evidence that thin belongs behind a switch.

    ⚠️ **THE CUTS ARE A DERIVATION, NOT A FIT, AND THAT IS NOT THE SAME AS
    GENERALISING.** They are the p05/p95 of the document's OWN 395 correctly
    detected `restWhole` glyphs, so they were not chosen to fit the suspects —
    but they are percentiles of one plate's rests. A print whose whole rests
    are thinner, or whose staves are cleaner, gives a different band, and two
    of the cuts have no plateau to absorb it. **Breitkopf Brahms 1 p0-3 is
    where this should be re-measured**, the same second document the meter
    floors and the dotted rest both need.

    ⚠️ **NO OMR-NED FIGURE CAN SETTLE IT.** The metric is symmetric and rewards
    under-prediction, so it would pay for these deletions whether or not they
    were right — which is why the evidence is crops, and why a score must never
    be quoted as the reason to leave this on.

    ⚠️ **A DENY-LIST, BECAUSE THE DEFAULT IS ON.** With an allow-list
    (`in ("1", "true", "yes", "on")`) an empty value or a typo would silently
    restore the pre-flag behaviour — here that means silently putting the
    phantom notes back — and `tools/omr/tests/test_flag_default_direction.py`
    derives this from the source and fails on the wrong direction. Only an
    explicit off word turns it off. ⚠️ `""` counts as OFF, matching
    `OMR_METER_SEGMENTS` and `OMR_LEFT_EDGE_SPLIT`, the repo's idiom for a
    `"1"`-defaulted flag.

    See `benchmarks/omr-note-where-silence-2026-09/FINDINGS.md`.
    """
    return os.environ.get(WHOLE_REST_INK_ENV, "1").strip().lower() not in (
        "0", "", "false", "no", "off")


# ─────────────────────────────────────────────────────────────────────────────
# Reading the record
# ─────────────────────────────────────────────────────────────────────────────


def _parse_subject(key: str) -> Dict[str, Optional[int]]:
    """`"glyph/2/0/1/4/9"` -> page/system/staff/cell/glyph.

    Mirrors `record.Subject.from_key`'s field order without importing a Log:
    the exporter's input is the SERIALISED record, so it works equally on a
    live run and on a file somebody saved a week ago.
    """
    head, *rest = key.split("/")
    fields = ("page", "system", "staff", "cell", "glyph")
    out: Dict[str, Optional[int]] = {f: None for f in fields}
    out["kind"] = head                                    # type: ignore[assignment]
    for name, value in zip(fields, rest):
        out[name] = int(value)
    return out


class Unbalanced(RuntimeError):
    """A notehead the log holds reached neither the file nor the drop count.

    ⚠️ An exception rather than a flag, because the flag has been tried:
    `symbol_ledger.coverage_check` computed this same control, wrote
    `balanced=False` on 9 of 20 rows, and nothing read it.
    """


class Record:
    """An index over one `run_staged` result. No opinions, just lookups."""

    def __init__(self, result: Dict[str, Any]):
        self.result = result
        rec = result["record"]
        self.observations = rec["observations"]
        self.verdicts = rec["verdicts"]
        self.abstentions = rec["abstentions"]

        # ⚠️ THE STANDING VERDICT, resolved the way `Log.verdict` resolves
        # it: drop every row a later one SUPERSEDES, then take the last of
        # what is left, falling back to the last row when everything was
        # superseded. A consequence may RESTATE a value (`move_glyph`
        # re-pitches a glyph whose owner changed), so taking the first would
        # export what a later decision overturned.
        #
        # On an append-only log this is the same answer as "last wins", and
        # it is written out anyway: the rule lives in `record.py` and a second
        # spelling of it here is how the two drift.
        superseded = {v["supersedes"] for v in self.verdicts if v.get("supersedes")}
        self._v: Dict[Tuple[str, str], Dict[str, Any]] = {}
        _fallback: Dict[Tuple[str, str], Dict[str, Any]] = {}
        for v in self.verdicts:
            key = (v["quantity"], v["subject"])
            _fallback[key] = v
            if v["id"] not in superseded:
                self._v[key] = v
        for key, v in _fallback.items():
            self._v.setdefault(key, v)

        self._o: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
        for o in self.observations:
            self._o.setdefault((o["quantity"], o["subject"]), []).append(o)

        self._by_q: Dict[str, List[Dict[str, Any]]] = {}
        for v in self.verdicts:
            self._by_q.setdefault(v["quantity"], []).append(v)

    def verdict(self, quantity: str, subject: str) -> Optional[Dict[str, Any]]:
        return self._v.get((quantity, subject))

    def value(self, quantity: str, subject: str) -> Any:
        v = self._v.get((quantity, subject))
        if v is None or v["outcome"] != "decided":
            return None
        return v["value"]

    def obs(self, quantity: str, subject: str) -> List[Dict[str, Any]]:
        return self._o.get((quantity, subject), [])

    def obs_of(self, quantity: str) -> List[Dict[str, Any]]:
        return [o for o in self.observations if o["quantity"] == quantity]

    def verdicts_of(self, quantity: str) -> List[Dict[str, Any]]:
        return self._by_q.get(quantity, [])

    def verdict_by_id(self, vid: str) -> Optional[Dict[str, Any]]:
        idx = self.__dict__.get("_by_id")
        if idx is None:
            idx = self.__dict__["_by_id"] = {v["id"]: v for v in self.verdicts}
        return idx.get(vid)


# ─────────────────────────────────────────────────────────────────────────────
# READ / GUESSED  (ROADMAP 2.103; Sean 2026-10-12: "I don't want any hidden.")
# ─────────────────────────────────────────────────────────────────────────────

#: The colour a GUESSED note or rest is drawn in, in MusicXML (`color=` on
#: `<note>`, a standard print-style attribute) and in LilyPond
#: (`GUESS_COLOR_LILY`, the same blue). Sean 2026-10-12 ("Just blue"; orange
#: "looks too much like red"): ONE blue for every guess, distinct from the
#: unread-bar red (`#D00000`).
GUESS_COLOR = "#1F6FEB"
GUESS_COLOR_LILY = "(rgb-color 0.12 0.435 0.92)"

#: EVALUATE consequences whose DECIDED duration rests on the BAR'S ARITHMETIC
#: and not on a convention or on ink. Everything else EVALUATE writes into a
#: duration is classed READ, each for its own reason:
#:   * `size_measure_rest`   -- a lone whole rest IS the bar (a convention);
#:   * `share_stem_value`, `reconcile_chord_duration` -- a stem-mate's own
#:     decided ink (one stem, one value) FOLLOWS, no bar is consulted;
#:     `reconcile_chord_duration` only picks the candidate the mate's beam
#:     count admits, and refuses when more than one fits;
#:   * `size_reinstated_rest`, `size_unboxed_rest` -- the rest's own shape;
#:   * `reinstate_rest_between_staves` -- a rest's presence read off ink.
#: `reconcile_duration` searches the bar for the re-reading that lands the
#: meter: the bar-sum is the only witness for the value, so it is a guess.
EVALUATE_GUESSERS = ("reconcile_duration",)
BAR_DISAGREES_REASON = "bar_disagrees_with_decided"  # == consequences.BAR_DISAGREES_REASON (ROADMAP 2.168)
BAR_CORRECTS_REASON = "bar_corrects_one_note"  # == one_note.CORRECTS_REASON (ROADMAP 2.165)
#: ROADMAP 2.372 rule 1: a rest re-valued by its ink height (rhythm `_rest_value_from_ink_height`), written GUESSED
REST_VALUE_FROM_INK_HEIGHT_REASON = "rest_value_from_ink_height"

_CAND_KEYS = ("beats", "written", "dots", "beam_levels", "is_rest")


def _guess_candidates(v: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out = []
    for c in (v or {}).get("candidates") or ():
        val = c.get("value")
        row = ({k: val[k] for k in _CAND_KEYS if k in val}
               if isinstance(val, dict) else {"value": val})
        row["support"] = c.get("support")
        out.append(row)
    return out


def _guess_in_chain(rec: "Record", v: Optional[Dict[str, Any]]
                    ) -> Optional[Dict[str, Any]]:
    """The deciding GUESS in `v`'s supersession chain (newest first), with the
    candidates of the NARROWING it settled, or None when the chain is READ."""
    seen = set()
    guess = None
    cands: List[Dict[str, Any]] = []
    while v is not None and v["id"] not in seen:
        seen.add(v["id"])
        d = v.get("decider") or ""
        if guess is None:
            if d.startswith("infer:"):
                guess = {"stage": "INFER", "rule": d[len("infer:"):]}
            elif d in EVALUATE_GUESSERS:
                # ROADMAP 2.168: the bar DISPUTES a decided note it did not move -- same value, marked blue, the bar's
                # alternative carried as the second candidate. Its own rule name so the count shows it apart.
                guess = {"stage": "EVALUATE",
                         "rule": v["reason"] if v.get("reason") in (BAR_DISAGREES_REASON, BAR_CORRECTS_REASON) else d}
        if guess is not None and not cands:
            cands = _guess_candidates(v)
        if guess is not None and cands:
            break
        v = rec.verdict_by_id(v["supersedes"]) if v.get("supersedes") else None
    if guess is None:
        return None
    guess["candidates"] = cands
    return guess


#: ROADMAP 2.628 (flag `OMR_FILLED_CLEF_ONLY_CLEF_BLUE`, default ON, landed 2026-12-23, DENY-list: 0, empty, false, no or off disables). Sean 2026-12-22 (DECISIONS):
#: *"Just the clef in blue - I know that will impact everything on that line, but if the other notes are on the right spaces or line that I
#: don't wanna lose that information to a Blue reading"* -- said of a clef guessed from the instrument's name. OURS: the same holds for a clef INFER
#: filled in from the other systems of the staff (`fill_clef_gap`). As a musician says it: a note whose place on the staff was read plainly keeps a
#: plain pitch when the clef above it was filled in; the CLEF carries the blue (written blue, the word "clef" over the line's first bar, as 2.481).
#: NEVER a note after an unread clef-like mark (`carry_clef_past_unread_mark`), never a note with a doubt of its own: only the reason "the clef
#: was filled" is lifted; every other reason on the note stands.
FILLED_CLEF_ONLY_CLEF_BLUE_ENV = "OMR_FILLED_CLEF_ONLY_CLEF_BLUE"
FILLED_CLEF_INFER_DECIDER = "infer:fill_clef_gap"


def filled_clef_only_clef_blue_enabled() -> bool:
    """ROADMAP 2.628, default ON (landed 2026-12-23; unset = ON; 0 / empty / false / no / off disables = today's old behaviour)."""
    return os.environ.get(FILLED_CLEF_ONLY_CLEF_BLUE_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


#: ROADMAP 2.628 round 2 (flag `OMR_FILLED_KEY_ONLY_KEY_BLUE`, default ON, landed 2026-12-23, DENY-list: 0, false, no or off disables; unset and empty = ON). Sean 2026-12-23, asked whether
#: under a key we filled in for the part only the key should be blue and the plainly read notes black: *"Yes, just the key in blue"*. As a musician says
#: it (ours): where the part's key signature was filled in and not read, the KEY SIGNATURE carries the blue (the key written blue, the word "key" over the
#: line's first bar, as the clef's word of 2.481/2.628); a note whose place on the staff was read plainly and that carries no accidental doubt of its own
#: is written black. NEVER a note with a doubt of its own (only the reason "the key was filled" is lifted; every other reason on the note stands); never
#: the key written plain. Only a DECIDED INFER key is lifted (`fill_part_key`): a key still narrowed to candidates is no verdict here and is not touched.
FILLED_KEY_ONLY_KEY_BLUE_ENV = "OMR_FILLED_KEY_ONLY_KEY_BLUE"
FILLED_KEY_INFER_DECIDER = "infer:fill_part_key"


def filled_key_only_key_blue_enabled() -> bool:
    """ROADMAP 2.628 round 2, LANDED ON 2026-12-23 (deny-list: unset and empty = ON; 0 / false / no / off disables = the old behaviour)."""
    return os.environ.get(FILLED_KEY_ONLY_KEY_BLUE_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """READ -> None. GUESSED -> `{rule, stage, quantity, candidates, chosen}`.

    ⚠️ DERIVED FROM THE VERDICT'S OWN `decider` CHAIN, never from a side
    table: the same `infer.is_inferred` primitive `_inferred_clefs` uses. The
    DURATION chain is asked first (it is the shape every INFER duration rule
    and `reconcile_duration` write). A PITCH read through an INFERRED clef or
    part key (`fill_clef_gap`, `fill_part_key`) is a guess too: the head's
    position was read, but the pitch name exists only because a clef/key was
    inferred, and the verdicts the pitch rests on say so in their `basis`.
    """
    dur = rec.verdict(Q.DURATION, sub)
    if dur is not None and dur["outcome"] == "decided":
        g = _guess_in_chain(rec, dur)
        if g is None and dur.get("reason") in (BAR_DISAGREES_REASON, BAR_CORRECTS_REASON):
            raise RuntimeError("2.168/2.165: a note the bar disputes or corrects would be written unmarked: %s" % sub)
        if g is not None:
            g["quantity"] = Q.DURATION
            if g["rule"] in (BAR_DISAGREES_REASON, BAR_CORRECTS_REASON) and len(g["candidates"]) < 2:
                raise RuntimeError("2.168/2.165: a note the bar disputes or corrects carries no alternative candidate: %s" % sub)
            g["chosen"] = {k: dur["value"][k] for k in _CAND_KEYS
                           if isinstance(dur["value"], dict) and k in dur["value"]}
            return g
        if dur.get("reason") == REST_VALUE_FROM_INK_HEIGHT_REASON:
            # ROADMAP 2.372 rule 1 (flag `OMR_REST_VALUE_BY_INK_HEIGHT`): the rest's value from its ink height, against its class --
            # bands measured on one plate, so GUESSED (blue) with both candidates (CLAUDE §4)
            rih = (dur.get("detail") or {}).get("rest_ink_height") or {}
            return {"stage": "ADJUDICATE", "rule": REST_VALUE_FROM_INK_HEIGHT_REASON, "quantity": Q.DURATION,
                    "candidates": [{**{k: c["value"][k] for k in _CAND_KEYS if k in c.get("value", {})}, "support": c.get("support")}
                                   for c in rih.get("candidates") or ()],
                    "chosen": {k: dur["value"][k] for k in _CAND_KEYS if isinstance(dur["value"], dict) and k in dur["value"]},
                    "margin": rih.get("margin_sp")}
    for q in (Q.PITCH, Q.ACCIDENTAL):
        v = rec.verdict(q, sub)
        if v is None or v["outcome"] != "decided":
            continue
        for bid in v.get("basis") or ():
            b = rec.verdict_by_id(bid)
            if b is not None and b["outcome"] == "decided" \
                    and (b.get("decider") or "").startswith("infer:"):
                if filled_clef_only_clef_blue_enabled() and b.get("decider") == FILLED_CLEF_INFER_DECIDER:
                    continue    # ROADMAP 2.628: the clef carries this doubt (blue, `clef_unseen`); every other reason on the note stands
                if filled_key_only_key_blue_enabled() and b.get("decider") == FILLED_KEY_INFER_DECIDER:
                    continue    # ROADMAP 2.628 r2: the key carries this doubt (blue, `key_filled`); every other reason on the note stands
                return {"stage": "INFER",
                        "rule": b["decider"][len("infer:"):],
                        "quantity": b["quantity"],
                        "candidates": _guess_candidates(b),
                        "chosen": {"value": b.get("value")}}
    return None


#: ROADMAP 2.181: a head/rest box a claim holds but cannot refuse is NARROWED {itself, the owner's ink}; written, it is GUESSED.
CLAIM_NARROWED_PREFIX = "claim_narrowed:"
WHOLE_REST_NARROWED_REASONS = ("whole_rest_hangs",)
#: lane-stem-end-head round 2: the ink-only stem-end head, NARROWED {a head, not one} by `notehead_precision`
STEM_END_INK_ONLY_REASON = "stem_end_ink_only"
#: ROADMAP 2.688: a head whose refusal test measured its own note's other ink, NARROWED {a head, not one} by `notehead_precision`
HEAD_JOINED_TO_ITS_NOTES_INK_REASON = "head_joined_to_its_notes_own_ink"
#: ROADMAP 2.238: a rest box holding a note's stem that the old rules kept, NARROWED by `family_precision` (written blue)
REST_HOLDS_A_STEM_REASON = "rest_holds_a_stem"
#: ROADMAP 2.240 step 3: a head whose page owner is GUESSED (written blue, both staves carried)
PAGE_OWNER_GUESSED_REASON = "page_owner_guessed"


def claim_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.181: the register's NARROWED head/rest precision verdict as a guess (the box is written, blue, both readings
    carried), or None. Only a verdict whose reason is `claim_narrowed:<owner>` counts -- none is filed with the flag OFF."""
    v = rec.verdict(Q.REST_IS_NOT_A_REST, sub)
    if v is not None and v.get("outcome") == "narrowed" and v.get("reason") in WHOLE_REST_NARROWED_REASONS:
        # ROADMAP 2.230 m1: a whole rest the old refusal took, kept GUESSED (flag OMR_WHOLE_REST_HANGS) -- READ (plain) under m2's
        # OMR_WHOLE_REST_PLAIN when no other head or rest box stands in its bar.
        if whole_rest_plain_enabled() and not _bar_has_other_head_or_rest_box(rec, sub):
            return None
        return {"stage": "ADJUDICATE", "rule": v["reason"], "quantity": Q.REST_IS_NOT_A_REST,
                "candidates": [{"value": "whole_rest", "support": 1.0}, {"value": "not_a_rest", "support": 0.5}],
                "chosen": {"value": "whole_rest"}}
    if v is not None and v.get("outcome") == "narrowed" and v.get("reason") == REST_HOLDS_A_STEM_REASON:
        # ROADMAP 2.238 (`OMR_OWNER_SHAPE`): a rest box whose ink holds a stroke no rest prints, kept by the old rules -- GUESSED (blue)
        return {"stage": "ADJUDICATE", "rule": v["reason"], "quantity": Q.REST_IS_NOT_A_REST,
                "candidates": [{"value": "symbol", "support": 1.0}, {"value": "stem_ink", "support": 1.0}],
                "chosen": {"value": "symbol"}}
    v = rec.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub)
    if v is not None and v.get("outcome") == "narrowed" and v.get("reason") in (STEM_END_INK_ONLY_REASON, HEAD_JOINED_TO_ITS_NOTES_INK_REASON):
        # lane-stem-end-head round 2 (flag OMR_STEM_END_HEAD_INK): a head the page ink alone read at a stem end -- GUESSED (blue)
        # until Sean's tiles earn it plain; none is filed with the flag OFF
        # ROADMAP 2.688 (switch OMR_REFUSAL_MEASURES_ONE_HEADS_INK, ON since landing run 11, 2026-12-27; set OFF none is filed): a head whose refusal test measured its own
        # note's other ink -- the test neither refused nor accepted it: GUESSED (blue)
        return {"stage": "ADJUDICATE", "rule": v["reason"], "quantity": Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,
                "candidates": [{"value": "symbol", "support": 1.0}, {"value": "not_a_head", "support": 1.0}],
                "chosen": {"value": "symbol"}}
    v = rec.verdict(Q.GLYPH_OWNER, sub)
    if v is not None and v.get("outcome") == "decided" and v.get("reason") == PAGE_OWNER_GUESSED_REASON:
        # ROADMAP 2.240 step 3 (flag OMR_PAGE_OWNER_READ): the page owner GUESSED (two witnesses name two staves) -- written on the
        # chosen staff, blue, with both staves carried (CLAUDE.md §4)
        return {"stage": "ADJUDICATE", "rule": PAGE_OWNER_GUESSED_REASON, "quantity": Q.GLYPH_OWNER,
                "candidates": [{"value": c.get("value"), "support": c.get("support")} for c in (v.get("candidates") or [])],
                "chosen": {"value": v.get("value")}}
    v = rec.verdict(Q.HEAD_STEM, sub)
    if v is not None and v.get("outcome") == "decided" and v.get("reason") == "stem_of_a_second":
        # ROADMAP 2.300 (flag `OMR_ONE_CHORD_ONE_EVENT`): this head touches no stem; it is put on its neighbour's stem by the geometry of a
        # second (a step off, one head width over, the stem between). Two beamed notes whose first stem was missed look the same
        # (2.300 step 1), so the head is written GUESSED (blue) with both readings. None is filed with the flag OFF.
        return {"stage": "ADJUDICATE", "rule": "stem_of_a_second", "quantity": Q.HEAD_STEM,
                "candidates": [{"value": "on_the_neighbours_stem", "support": 1.0}, {"value": "a_note_of_its_own", "support": 1.0}],
                "chosen": {"value": "on_the_neighbours_stem"}}
    for q in (Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.REST_IS_NOT_A_REST):
        v = rec.verdict(q, sub)
        if v is not None and v.get("outcome") == "narrowed" and str(v.get("reason") or "").startswith(CLAIM_NARROWED_PREFIX):
            return {"stage": "ADJUDICATE", "rule": v["reason"], "quantity": q,
                    "candidates": [{"value": "symbol", "support": 1.0},
                                   {"value": v["reason"][len(CLAIM_NARROWED_PREFIX):] + "_ink", "support": 1.0}],
                    "chosen": {"value": "symbol"}}
    return None


ONE_INK_RULE = "one_ink_merged"


def one_ink_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.186 (flag `OMR_ONE_INK_ONE_MARK`): a symbol whose detector box absorbed another class of its family on one ink, written
    GUESSED unless the margin clears the READ bar (`one_ink.reads`; unset, nothing does). Two shapes, both with the classes carried and the
    chosen (stronger) one first: a REST (NARROWED `one_ink_merged`), and a NOTE whose printed accidental came from a merged glyph (the
    `Q.ACCIDENTAL` verdict's basis names the `accidental_owner` verdict whose detail carries `one_ink`). None with the flag OFF."""
    from . import one_ink as _oi
    v = rec.verdict(Q.REST_IS_NOT_A_REST, sub)
    if v is not None and v.get("outcome") == "narrowed" and v.get("reason") == ONE_INK_RULE:
        oi = (v.get("detail") or {}).get("one_ink")
        if oi:
            return {"stage": "ADJUDICATE", "rule": ONE_INK_RULE, "quantity": Q.REST_IS_NOT_A_REST,
                    "candidates": _oi.candidates_of(oi), "chosen": {"value": (oi.get("winner") or {}).get("class")},
                    "margin": oi.get("margin")}
    a = rec.verdict(Q.ACCIDENTAL, sub)
    if a is not None and a.get("outcome") == "decided":
        for bid in a.get("basis") or ():
            b = rec.verdict_by_id(bid)
            if b is None or b.get("quantity") != Q.ACCIDENTAL_OWNER or b.get("outcome") != "decided":
                continue
            # ROADMAP 2.201 (flag `OMR_ACCIDENTAL_FAMILY`; `family` is on the owner verdict only then): the accidental's TYPE came from its own strokes
            from . import accidental_family as _af
            fam = (b.get("detail") or {}).get("family")
            fg = _af.guess_of(fam) if fam else None
            if fg is not None and not _af.reads(fg.get("margin"), (fam or {}).get("type")):
                return {"stage": "ADJUDICATE", "rule": _af.REASON, "quantity": Q.ACCIDENTAL, "candidates": fg["candidates"],
                        "chosen": fg["chosen"], "margin": fg.get("margin")}
            if fam and (fam or {}).get("type") in _af.TYPES and _af.accidental_read_once_enabled():
                # ROADMAP 2.266b (flag `OMR_ACCIDENTAL_READ_ONCE`): the family reader named a kind and its own doubt (READ, or the guess above) has
                # decided; that ink is claimed once, so the 2.186 one-ink guess is never asked about it (CLAUDE section 4)
                continue
            oi = (b.get("detail") or {}).get("one_ink")
            if oi and not _oi.reads(oi.get("margin")):
                return {"stage": "ADJUDICATE", "rule": ONE_INK_RULE, "quantity": Q.ACCIDENTAL,
                        "candidates": _oi.candidates_of(oi), "chosen": {"value": (oi.get("winner") or {}).get("class")},
                        "margin": oi.get("margin")}
    return None


def sign_by_its_ink_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.638 (flag `OMR_SIGN_READ_BY_ITS_INK_GOES_WITH_ITS_NOTE`, LANDED ON 2026-12-24; no verdict is filed switched off): a sign seen and not tied to a note,
    whose own ink reads a sharp, flat or natural, goes with the note level with it, just after it (ADJUDICATE, NARROWED). That note is written
    GUESSED (blue) carrying both readings -- as written (without the sign) first, with the sign's kind second -- and its pitch is NOT moved
    (EXPORT never argmaxes a narrowing). NEVER where the sign's kind already gives the written pitch (it agrees: the note stays plain)."""
    idx = getattr(rec, "_sign_by_its_ink_idx", None)
    if idx is None:
        idx = {}
        for v in rec._by_q.get(Q.SIGN_BY_ITS_INK, ()):
            if v.get("outcome") != "narrowed" or rec.verdict(Q.SIGN_BY_ITS_INK, v["subject"]) is not v:
                continue
            for t in (v.get("detail") or {}).get("ties") or ():
                idx.setdefault(str(t.get("note")), (v, t))
        rec._sign_by_its_ink_idx = idx
    got = idx.get(sub)
    if got is None:
        return None
    v, t = got
    pitch = rec.value(Q.PITCH, sub)
    if not isinstance(pitch, str):
        return None
    alt = rec.value(Q.ACCIDENTAL, sub)
    written = _sounding_pitch(pitch, alt) if alt else pitch
    with_sign = pitch if t.get("alteration") == "natural" else _sounding_pitch(pitch, str(t.get("alteration")))
    if with_sign == written:
        return None
    return {"stage": "ADJUDICATE", "rule": v.get("reason"), "quantity": Q.SIGN_BY_ITS_INK,
            "candidates": [{"value": written, "support": 1.0}, {"value": with_sign, "support": 1.0, "sign": v["subject"], "kind": t.get("kind")}],
            "chosen": {"value": written}}


SIGNED_SPELLING_INFER_DECIDER = "infer:choose_signed_spelling"


OTHER_STAFF_SIGN_INFER_DECIDER = "infer:choose_other_staff_sign"


SIGN_TWO_READINGS_INFER_DECIDER = "infer:choose_sign_two_readings"
FLAT_BOWL_TOO_TALL_INFER_DECIDER = "infer:choose_flat_bowl_too_tall"
SHARP_UPRIGHTS_TOO_SHORT_INFER_DECIDER = "infer:choose_sharp_uprights_too_short"


def sign_two_readings_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.690 rules 1, 2 and 3 (switches `OMR_SIGN_TWO_READINGS`, `OMR_FLAT_BOWL_TOO_TALL`, `OMR_SHARP_UPRIGHTS_TOO_SHORT`, ON since landing run 11, 2026-12-27;
    nothing is filed switched off). Rule 3: a note INFER wrote with the detector's sign where the strokes' sharp rests on uprights too short.
    Rule 2: a note INFER wrote with the detector's sign where the strokes' flat rests on a bowl taller than a flat's. Rule 1: a note INFER wrote with the sign its
    one boxed sign's whole shape on the page and the detector's class both name, where the sign's strokes named another. Written GUESSED
    (blue) carrying both spellings -- the two readings' first (the one written), the strokes' second.
    ⚠️ RAISES on a narrowed alteration of this rule left standing: EXPORT never argmaxes a narrowing."""
    from . import sign_two_readings as _ST
    v = rec.verdict(Q.ACCIDENTAL, sub)
    if v is None:
        return None
    if v.get("outcome") == "narrowed" and v.get("decider") in _ST.DECIDERS:
        raise RuntimeError("2.690: an alteration left open between two readings of one sign reached EXPORT unchosen (INFER's "
                           "`choose_sign_two_readings` / `choose_flat_bowl_too_tall` / `choose_sharp_uprights_too_short` did not run): %s" % sub)
    if v.get("outcome") != "decided" or v.get("decider") not in (SIGN_TWO_READINGS_INFER_DECIDER, FLAT_BOWL_TOO_TALL_INFER_DECIDER,
                                                                 SHARP_UPRIGHTS_TOO_SHORT_INFER_DECIDER):
        return None
    pitch = rec.value(Q.PITCH, sub)
    if not isinstance(pitch, str):
        return None
    det = v.get("detail") or {}
    written = _sounding_pitch(pitch, str(v.get("value")))
    first = "the sign's whole shape and its class" if v.get("decider") == SIGN_TWO_READINGS_INFER_DECIDER else "the detector's class of the sign"
    cands = [{"value": written, "support": 1.0, "from": first, "sign": det.get("accidental_glyph")}]
    if det.get("strokes_alteration"):
        strokes = _sounding_pitch(pitch, str(det.get("strokes_alteration")))
        if strokes != written:
            cands.append({"value": strokes, "support": 1.0, "from": "the sign's strokes"})
    return {"stage": "INFER", "rule": v["decider"][len("infer:"):], "quantity": Q.ACCIDENTAL, "candidates": cands,
            "chosen": {"value": written}}


def other_staff_sign_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.669 rule 2 (switch `OMR_OTHER_STAFF_SIGN`, ON since landing run 11, 2026-12-27; nothing is filed switched off): a note INFER wrote with the sign another
    staff plainly prints on the same sounding note (same beat; same bar where the note's own ink left its sign open), where this staff's page
    shows none we could read. Written GUESSED (blue) carrying both spellings -- the other staff's first (the one written), this staff's own
    reading second, with the notes that printed it.
    ⚠️ RAISES on a narrowed alteration of this rule left standing: EXPORT never argmaxes a narrowing."""
    from . import other_staff_sign as _OS
    v = rec.verdict(Q.ACCIDENTAL, sub)
    if v is None:
        return None
    if v.get("outcome") == "narrowed" and v.get("decider") == _OS.DECIDER:
        raise RuntimeError("2.669: an alteration left open between this staff's spelling and another staff's printed sign reached EXPORT "
                           "unchosen (INFER's `choose_other_staff_sign` did not run): %s" % sub)
    if v.get("outcome") != "decided" or v.get("decider") != OTHER_STAFF_SIGN_INFER_DECIDER:
        return None
    pitch = rec.value(Q.PITCH, sub)
    if not isinstance(pitch, str):
        return None
    det = v.get("detail") or {}
    written = _sounding_pitch(pitch, str(v.get("value")))
    own = _sounding_pitch(pitch, str(det.get("written_alteration"))) if det.get("written_alteration") else pitch
    cands = [{"value": written, "support": 1.0, "from": "another staff's sign", "notes": list(det.get("witness_notes") or ())}]
    if own != written:
        cands.append({"value": own, "support": 1.0, "from": "this staff's own reading"})
    return {"stage": "INFER", "rule": v["decider"][len("infer:"):], "quantity": Q.ACCIDENTAL, "candidates": cands,
            "chosen": {"value": written}}


def signed_spelling_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.669 rule 1 (switch `OMR_SIGNED_SPELLING_FIRST`, ON since landing run 11, 2026-12-27; nothing is filed switched off): a note INFER wrote with the sign read
    by its own ink before it (or before an earlier note of its bar at that letter and octave), where the key's spelling no longer followed. Written
    GUESSED (blue) carrying both spellings -- the signed one first (the one written), the key's second (Sean 2026-12-26 "With the signs").
    ⚠️ RAISES on a narrowed alteration of this rule left standing: EXPORT never argmaxes a narrowing, and writing the bare letter would write one
    of its two candidates unmarked."""
    from . import signed_spelling as _SS
    v = rec.verdict(Q.ACCIDENTAL, sub)
    if v is None:
        return None
    if v.get("outcome") == "narrowed" and v.get("decider") == "respell_accidental" and v.get("reason") in _SS.REASONS:
        raise RuntimeError("2.669: an alteration left open between the key's spelling and a sign read before the note reached EXPORT "
                           "unchosen (INFER's `choose_signed_spelling` did not run): %s" % sub)
    if v.get("outcome") != "decided" or v.get("decider") != SIGNED_SPELLING_INFER_DECIDER:
        return None
    pitch = rec.value(Q.PITCH, sub)
    if not isinstance(pitch, str):
        return None
    det = v.get("detail") or {}
    written = _sounding_pitch(pitch, str(v.get("value")))
    keyed = _sounding_pitch(pitch, str(det.get("key_alteration"))) if det.get("key_alteration") else pitch
    cands = [{"value": written, "support": 1.0, "sign": det.get("sign_before"), "kind": det.get("signed_kind")}]
    if keyed != written:
        cands.append({"value": keyed, "support": 1.0, "from": "the key signature"})
    return {"stage": "INFER", "rule": v["decider"][len("infer:"):], "quantity": Q.ACCIDENTAL, "candidates": cands,
            "chosen": {"value": written}}


def sign_before_note_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.653 (switch `OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK`, LANDED ON 2026-12-25; no verdict is filed switched off): the sign before a note, read from the
    page's own ink and NARROWED at ADJUDICATE (joined to other ink, two shapes both fit, a page lacking one sign's shape, another reader naming
    another kind, the ink tied to another note). That note is written GUESSED (blue) carrying every reading -- as written (without the sign)
    first, then with each kind the ink carries -- and its pitch is NOT moved (EXPORT never argmaxes a narrowing). NEVER a candidate that already
    gives the written pitch (it agrees; where every one agrees the note stays plain). A PLAIN read is EVALUATE's to apply
    (`apply_sign_read_before_its_note`); one it could not apply (no decided pitch on the note) is marked here the same way, never dropped."""
    v = rec.verdict(Q.SIGN_BEFORE_NOTE, sub)
    if v is None or v.get("outcome") not in ("narrowed", "decided"):
        return None
    pitch = rec.value(Q.PITCH, sub)
    if not isinstance(pitch, str):
        return None
    det = v.get("detail") or {}
    alt = rec.value(Q.ACCIDENTAL, sub)
    written = _sounding_pitch(pitch, alt) if alt else pitch
    pairs = (list(zip(det.get("kinds") or (), det.get("alterations") or ())) if v.get("outcome") == "narrowed"
             else [(v.get("value"), det.get("alteration"))])
    cands = [{"value": written, "support": 1.0}]
    for kind, alteration in pairs:
        with_sign = pitch if alteration == "natural" else _sounding_pitch(pitch, str(alteration))
        if all(c["value"] != with_sign for c in cands):          # `written` is the first candidate: a reading that gives it adds nothing
            cands.append({"value": with_sign, "support": 1.0, "sign": "read from the page's ink before this note", "kind": kind})
    if len(cands) < 2:
        return None
    return {"stage": "ADJUDICATE", "rule": v.get("reason"), "quantity": Q.SIGN_BEFORE_NOTE, "candidates": cands, "chosen": {"value": written}}


def head_ink_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.220 m2 (flag `OMR_FILL_FROM_STROKES`): a decided duration the head's own trimmed ink disputes (`adjudicate_duration`'s
    `detail.head_ink_guess`), written GUESSED with its candidates -- only while the written value is still the one the guess chose (a
    later EVALUATE / INFER move is its own guess, `guess_of`). None with the flag OFF (no such detail is filed)."""
    dur = rec.verdict(Q.DURATION, sub)
    if dur is None or dur.get("outcome") != "decided" or not isinstance(dur.get("value"), dict):
        return None
    v, seen = dur, set()
    while v is not None and v["id"] not in seen:
        seen.add(v["id"])
        if (v.get("detail") or {}).get("head_ink_guess_withdrawn"):
            return None            # ROADMAP 2.409 (`OMR_SWITCH_BOUNDARIES_KEEP_REAL_NOTES`): the stem's decided value settled this head's white-inside guess
        g = (v.get("detail") or {}).get("head_ink_guess")
        if g:
            # Sean 2026-10-28 (m2 tiles): `not_one_head` stays on the record (filed under the head's identity, never duration: a
            # duration guess made partial bars drop 7 Litolff chord-mates) but marks NOTHING blue (`marks_blue` False).
            if not g.get("marks_blue", g["rule"] != "head_ink_not_one_head"):
                return None
            if g["chosen"].get("written") != dur["value"].get("written"):
                return _stem_gave_a_guessed_head_its_length(dur, g)

            return {"stage": "ADJUDICATE", "rule": g["rule"], "quantity": Q.DURATION,
                    "candidates": list(g["candidates"]), "chosen": dict(g["chosen"])}
        v = rec.verdict_by_id(v["supersedes"]) if v.get("supersedes") else None
    return None


def _stem_gave_a_guessed_head_its_length(dur: Dict[str, Any], g: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.663 rule B round 2 (switch `OMR_HAIR_OF_WHITE_IS_NOT_A_HALF`, default ON since landing run 9; no flag of its own). THE RULE, as a musician says it:
    a note whose own head reading was a guess stays marked as a guess when its stem then gives it a length -- the stem may supply the value; it
    does not remove the doubt the head's own ink raised. A head rule B called black with a hair of white, standing on a stem whose other heads
    are open halves, is a head that disagrees with its own stem: that disagreement is itself the doubt. Written GUESSED (blue) with the stem's
    value chosen and the head's own readings beside it. NEVER: a head no guess was filed on (a plain, confidently read head is never turned
    blue by this); never a value changed (the stem's value, as `consequences.share_stem_value` wrote it, is what is written); never a guess of
    any other rule (each keeps its own discipline). CAUSE: `share_stem_value` writes the stem's value over rule B's guess; the guess's chosen
    value then no longer matches the written one and this reader dropped it -- an invented head (Litolff full size p5 `glyph/5/1/8/11/2`, a
    tremolo slash boxed as a head) went from blue to plain."""
    from .adjudicators import rhythm as _R
    if not _R.hair_of_white_enabled() or g.get("rule") != _R.HAIR_OF_WHITE_RULE or dur.get("decider") != "share_stem_value":
        return None
    keys = ("beats", "written", "dots", "beam_levels")
    chosen = {k: dur["value"].get(k) for k in keys}
    cands = [dict(chosen, support=1.0)]
    for c in g.get("candidates") or ():
        if isinstance(c, dict) and all((c.get("written"), c.get("dots")) != (x.get("written"), x.get("dots")) for x in cands):
            cands.append(dict(c))       # the head's own readings (rule B's black value, and the half it held beside it), once each
    return {"stage": "ADJUDICATE", "rule": _R.HAIR_OF_WHITE_RULE, "quantity": Q.DURATION, "candidates": cands, "chosen": chosen,
            "given_by": "the stem's value (share_stem_value)"}


def no_stem_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.399 (flag `OMR_NO_STEM_SEEN_IS_NOT_READ`, default ON): a decided quarter of a BLACK head whose stem reader (`head_stem`) abstained
    (no stem found for the head) is written GUESSED (blue, the eighth beside it), value unchanged -- the pure rule is `rhythm.no_stem_found_guess`.
    Applied here because the stem verdict is filed after the duration. None with the flag OFF."""
    from .adjudicators import rhythm as _R
    if not _R.no_stem_seen_enabled():
        return None
    g = _R.no_stem_found_guess(rec.verdict(Q.DURATION, sub), rec.verdict(Q.HEAD_STEM, sub))
    if g is None:
        return None
    return {"stage": "ADJUDICATE", "rule": g["rule"], "quantity": Q.DURATION, "candidates": list(g["candidates"]), "chosen": dict(g["chosen"])}


def far_unread_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.248 r3 (flag `OMR_FARHEAD_UNREAD_GUESSED`): a far head whose ledger count ABSTAINED -- its pitch is the box centre's step,
    carried by `consequences.restate_pitch` with the box- and ink-centre steps as candidates -- written GUESSED (blue). Only a PITCH verdict
    whose reason is `position_and_clef_ledger_unread` counts (none is filed with the flag OFF). Guessing is labelled here (CLAUDE.md
    section 4); a later INFER / `move_glyph` pitch supersedes it and is its own matter."""
    from . import head_extent as _he
    v = rec.verdict(Q.PITCH, sub)
    if v is None or v.get("outcome") != "decided" or v.get("reason") != _he.FAR_GUESS_PITCH_REASON:
        return None
    src = list((v.get("detail") or {}).get("candidate_sources") or ())
    cands = []
    for i, c in enumerate(v.get("candidates") or ()):
        cands.append({"value": c.get("value"), "support": c.get("support"), "source": src[i] if i < len(src) else None})
    return {"stage": "ADJUDICATE", "rule": _he.FAR_GUESS_REASON, "quantity": Q.PITCH, "candidates": cands,
            "chosen": {"value": v.get("value")}}


def stacked_upper_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.516 (flag `OMR_STACKED_UPPER_SHARES_INK`): the upper of two stacked heads whose position the whole-head middle moved and no hole
    confirmed -- pitched by `consequences.restate_pitch` at that step with the box's step beside it -- written GUESSED (blue). Only a PITCH
    verdict whose reason is `position_and_clef_stacked_upper` counts (none is filed with the flag OFF); a later INFER / `move_glyph` pitch
    supersedes it and is its own matter."""
    from . import stacked_upper as _su
    from . import head_place_ink as _hpi
    from . import head_place_second as _hps
    from . import half_note_heads_along_stem as _hnas
    v = rec.verdict(Q.PITCH, sub)
    # ROADMAP 2.593 r2: a head whose own ink allows two steps (`head_place_candidates`) is the same kind of guess, from its own reader
    rules = {_su.GUESS_PITCH_REASON: _su.GUESS_REASON, _hpi.GUESS_PITCH_REASON: _hpi.GUESS_REASON,
             # r13: a passed ink reading whose step differs from the box's (main's today): both steps, the ink's first
             _hpi.DISAGREE_PITCH_REASON: _hpi.DISAGREE_REASON,
             # r15: the second look chose which carried step is written first; or the ink's near steps carried (`head_place_second`)
             _hps.PITCH_REASON: _hps.REASON, _hps.NEAR_PITCH_REASON: _hps.NEAR_REASON,
             # 2.610 (`OMR_BOXED_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`): the page's own half-note pictures chose which carried step is first
             _hps.PICTURES_PITCH_REASON: _hps.PICTURES_REASON,
             # 2.626 r3 (`OMR_HALF_NOTE_PLACE_UNDECIDED_IS_BLUE`): a half-note place read along its stem, not decided, another name than the box's
             _hnas.UNDECIDED_PITCH_REASON: _hnas.UNDECIDED_REASON}
    if v is None or v.get("outcome") != "decided" or v.get("reason") not in rules:
        return None
    src = list((v.get("detail") or {}).get("candidate_sources") or ())
    cands = []
    for i, c in enumerate(v.get("candidates") or ()):
        cands.append({"value": c.get("value"), "support": c.get("support"), "source": src[i] if i < len(src) else None})
    return {"stage": "ADJUDICATE", "rule": rules[v.get("reason")], "quantity": Q.PITCH, "candidates": cands, "chosen": {"value": v.get("value")}}


_ARC_GUESS_INDEX: Dict[int, Tuple[Any, Dict[str, List[Dict[str, Any]]]]] = {}


#: ROADMAP 2.637: the element ids of the tie/slur guesses `tie_or_slur_by_ink` filed (empty with its switch off) -- an arc of these whose kind is also
#: unread (2.595) is drawn in the unread red, never left in the guess blue (`_dashed_unread_slurs`: the stronger mark stands)
_INK_GUESS_IDS: Set[str] = set()


def _held_chord_tie_pairs(rec: "Record") -> List[Tuple[Tuple[str, str], Dict[str, Any], str]]:
    """ROADMAP 2.672 (`OMR_HELD_CHORD_ON_ONE_STEM_TIES_BOTH`, default ON, landed 2026-12-26; nothing is filed with it off): THE ONE EXPORT READER of `Q.HELD_CHORD_TIE` --
    `[((start, stop), entry, why)]` for every guessed tie of a held chord on one stem, `why` "" where it is written and the word it is not written
    for (the record names no tie pair at all, so ties are paired the old way; the page pass is off; the two notes are not written at one pitch --
    never a pitch changed by the tie carry). `_arc_reading` adds the written ones to the file's ties; `_arc_follows_guess_index` makes them blue."""
    from . import held_chord_ties as _hct
    from . import chord_tie_pair as _ctp
    # ROADMAP 2.697 (`OMR_CHORD_TWO_TIES_READ_AS_A_PAIR`, ON since landing run 11, 2026-12-27; no entry carries `rule` with it off): an entry of rule ONE (one tied note on a
    # stem ties its partner) is read as 2.672's own -- written only where its two notes are written at one pitch, on whichever boxes of the two
    # printed heads the file wrote (`start_keys` / `stop_keys`); an entry marked `run_written` names a run the page binding itself wrote as a tie
    # (`chord_pair_tie`), so it is never refused for a pitch here: the guess goes wherever that run is written (never a guessed tie left plain)
    on = {None: _hct.enabled(), _ctp.RULE_ONE: _ctp.one_enabled(), _ctp.RULE_TWO: _ctp.two_enabled()}
    if not any(on.values()):
        return []
    standing = [v for v in rec.verdicts_of(Q.HELD_CHORD_TIE) if rec.verdict(Q.HELD_CHORD_TIE, v["subject"]) is v]
    if not standing:
        return []
    has_pairs = any(rec.verdict(Q.TIE_PAIR, v["subject"]) is v for v in rec.verdicts_of(Q.TIE_PAIR))
    out: List[Tuple[Tuple[str, str], Dict[str, Any], str]] = []
    decided: Optional[set] = None
    for v in standing:
        for e in (v.get("detail") or {}).get("ties") or ():
            pair = _hct.entry_pair(e)
            if pair is None or not on.get(e.get("rule")):
                continue
            if e.get("run_written"):
                # ROADMAP 2.697, NEVER A DECIDED TIE MADE A GUESS: where a standing `Q.TIE_PAIR` whose curve was bound at both ends
                # (`paired_by_page_binding`, the one reason EXPORT keeps) already names these very two notes, the tie was written plain before this
                # rule and stays plain -- the run the pair rule wrote only says the same thing again (Litolff p3 Flute 102 Bb5, Bassoon 90-91 C4,
                # p9 Flute 292-293 D6 went from plain to blue without this). Asked here because EVALUATE restates the pairing after ADJUDICATE.
                if decided is None:
                    decided = {(str(t["value"]["start"]), str(t["value"]["stop"])) for t in rec.verdicts_of(Q.TIE_PAIR)
                               if rec.verdict(Q.TIE_PAIR, t["subject"]) is t and t.get("reason") == "paired_by_page_binding"
                               and str(getattr(t.get("outcome"), "value", t.get("outcome"))) == "decided"
                               and isinstance(t.get("value"), dict) and t["value"].get("start") and t["value"].get("stop")}
                if (str(pair[0]), str(pair[1])) in decided:
                    continue
            p0, p1 = rec.value(Q.PITCH, pair[0]), rec.value(Q.PITCH, pair[1])
            if e.get("rule") and not e.get("run_written") and (p0 is None or p0 != p1):
                for a_ in e.get("start_keys") or ():
                    for b_ in e.get("stop_keys") or ():
                        pa_, pb_ = rec.value(Q.PITCH, a_), rec.value(Q.PITCH, b_)
                        if pa_ is not None and pa_ == pb_ and (p0 is None or p0 != p1):
                            pair, p0, p1 = (str(a_), str(b_)), pa_, pb_
            why = ("held_chord_tie_page_pass_off" if not _page_arc_bind.write_enabled() else
                   "" if e.get("run_written") else
                   "held_chord_tie_no_record_pairing" if not has_pairs else
                   "held_chord_tie_pitches_differ" if (p0 is None or p0 != p1) else "")
            out.append((tuple(pair), e, why))
    return out


def _arc_follows_guess_index(rec: "Record") -> Dict[str, List[Dict[str, Any]]]:
    """ROADMAP 2.593 r7: `{head: [guess, ...]}` for every WRITTEN page run whose kind follows a guessed head (`kind_follows_guessed_head`, filed by
    `ownership._page_binding` with `OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD`), read from the standing `Q.PAGE_ARC_BINDING` verdicts once per record."""
    from . import head_place_ink as _hpi
    hit = _ARC_GUESS_INDEX.get(id(rec))
    if hit is not None and hit[0] is rec:
        return hit[1]
    idx: Dict[str, List[Dict[str, Any]]] = {}
    if _hpi.arc_follows_guess_enabled():
        for v in rec.verdicts_of(Q.PAGE_ARC_BINDING):
            if rec.verdict(Q.PAGE_ARC_BINDING, v["subject"]) is not v:
                continue
            for r_ in (v.get("detail") or {}).get("runs") or ():
                fg = r_.get("kind_follows_guessed_head")
                if not fg or r_.get("status") != _page_arc_bind.WRITTEN or not r_.get("start") or not r_.get("stop"):
                    continue
                for role in ("start", "stop"):
                    idx.setdefault(str(r_[role]), []).append({
                        "stage": "ADJUDICATE", "rule": _hpi.ARC_FOLLOWS_GUESS_RULE, "quantity": Q.ARC_KIND, "role": role,
                        "word": _hpi.ARC_FOLLOWS_GUESS_WORD, "run": str(r_.get("row")),
                        "candidates": [{"value": k, "support": 1.0} for k in fg.get("candidates") or ()],
                        "chosen": {"value": fg.get("chosen")}})
    from . import arc_open_end as _aoe
    if _aoe.enabled():
        # ROADMAP 2.608 (`OMR_ARC_OPEN_END_FROM_ITS_LINE`, default ON (landed 2026-12-22)): a WRITTEN run an end of which only the carried curve, or (round 4) the tip just
        # past its note, bound is GUESSED -- its two notes carry the guess (the note bound, and the next note or the end left open as before) and the arc's
        # own element is drawn blue, by 2.593's marking, with its own words (`og["word"]`)
        for v in rec.verdicts_of(Q.PAGE_ARC_BINDING):
            if rec.verdict(Q.PAGE_ARC_BINDING, v["subject"]) is not v:
                continue
            for r_ in (v.get("detail") or {}).get("runs") or ():
                og = r_.get("open_end_guessed")
                if not og or r_.get("status") != _page_arc_bind.WRITTEN or not r_.get("start") or not r_.get("stop"):
                    continue
                for role in ("start", "stop"):
                    idx.setdefault(str(r_[role]), []).append({
                        "stage": "ADJUDICATE", "rule": _aoe.GUESS_RULE, "quantity": Q.ARC_KIND, "role": role, "word": og.get("word") or _aoe.GUESS_WORD,
                        "run": str(r_.get("row")), "ends": list(og.get("sides") or ()),
                        "candidates": [{"value": k, "support": 1.0} for k in og.get("candidates") or ()],
                        "chosen": {"value": r_.get("kind")}})
    # ROADMAP 2.637 (`OMR_TIE_OR_SLUR_JUDGED_BY_INK`, LANDED ON 2026-12-24; the key is filed only with it on): a WRITTEN run whose ink could not say tie or slur
    # (`tie_or_slur_by_ink`: no ink end, no plain place, a troubled head the curve disagrees with) is GUESSED -- written, its element and notes blue,
    # carrying both kinds as candidates, with its own words. Written, not withdrawn: a tie still carries its note's accidental into the next bar
    _INK_GUESS_IDS.clear()
    for v in rec.verdicts_of(Q.PAGE_ARC_BINDING):
        if rec.verdict(Q.PAGE_ARC_BINDING, v["subject"]) is not v:
            continue
        for r_ in (v.get("detail") or {}).get("runs") or ():
            ig = r_.get("ink_judged_guessed")
            if not ig or r_.get("status") != _page_arc_bind.WRITTEN or not r_.get("start") or not r_.get("stop"):
                continue
            for role in ("start", "stop"):
                _INK_GUESS_IDS.add(arc_guess_element_id(str(r_.get("row")), role))
                idx.setdefault(str(r_[role]), []).append({
                    "stage": "ADJUDICATE", "rule": ig.get("rule"), "quantity": Q.ARC_KIND, "role": role, "word": ig.get("word"),
                    "run": str(r_.get("row")), "candidates": [{"value": k, "support": 1.0} for k in ig.get("candidates") or ()],
                    "chosen": {"value": r_.get("kind")}, "why": ig.get("why")})
    # ROADMAP 2.672 (`OMR_HELD_CHORD_ON_ONE_STEM_TIES_BOTH`, default ON, landed 2026-12-26): the other note of a held chord on one stem, tied by Sean's rule -- GUESSED: its tie
    # element and its two notes blue, carrying the rule, its witness tie and the stem evidence (`_held_chord_tie_pairs`, the written ones only)
    from . import held_chord_ties as _hct
    for (s_, t_), e_, why_ in _held_chord_tie_pairs(rec):
        if why_:
            continue
        run_ = "held_chord/%s" % s_
        for role, key_ in (("start", s_), ("stop", t_)):
            idx.setdefault(key_, []).append({
                "stage": "ADJUDICATE", "rule": _hct.RULE, "quantity": Q.ARC_KIND, "role": role, "word": _hct.WORD, "run": run_,
                "candidates": [{"value": "tie", "support": 1.0}, {"value": "no tie", "support": 0.0}], "chosen": {"value": "tie"},
                "witness": e_.get("witness"), "stem": {k: (e_.get("stem") or {}).get(k) for k in ("first", "second")}})
    if idx:
        # r8: an end named by one box of a head several boxes read (`Q.MARK_GROUP`) is written on whichever of them reached the file -- the
        # arc already moves there (`export_unison.written_member`); its guess goes with it (Litolff p3 Horns bar 73: the runs name 8/5, the
        # file writes 8/4, and the slurs there were left plain)
        groups: Dict[str, List[str]] = {}
        for o in (rec.obs_of(Q.MARK_GROUP) if hasattr(rec, "obs_of") else ()):
            groups.setdefault(str(o["value"]), []).append(str(o["subject"]))
        for subs in groups.values():
            gs_ = [g_ for s_ in subs for g_ in idx.get(s_, ())]
            if gs_:
                for s_ in subs:
                    if s_ not in idx:
                        idx[s_] = list(gs_)
    _ARC_GUESS_INDEX.clear()
    _ARC_GUESS_INDEX[id(rec)] = (rec, idx)
    return idx


def _count_arcs_kind_from_box(rec: "Record", counters: Dict[str, int]) -> None:
    """ROADMAP 2.637 rule 6 (`OMR_TIE_OR_SLUR_JUDGED_BY_INK`, LANDED ON 2026-12-24; nothing is filed with it off): every WRITTEN page run whose kind still comes from
    the boxes because its ink was silent -- no ink end, or no plain place (`tie_or_slur_by_ink.box_counts`) -- is COUNTED in the run's counters,
    `arcs_tie_or_slur_kind_from_box` and one `arcs_tie_or_slur_kind_from_box_<silence>` per silence, so the loss ledger finds every arc still read from a box.
    The run is written plain, as today; this counts it and changes nothing in the file."""
    from . import tie_or_slur_by_ink as _tsi
    for v in rec.verdicts_of(Q.PAGE_ARC_BINDING):
        if rec.verdict(Q.PAGE_ARC_BINDING, v["subject"]) is not v:
            continue
        for k, n in _tsi.box_counts((v.get("detail") or {}).get("runs") or ()).items():
            counters[_tsi.BOX_COUNTER if k == "total" else "%s_%s" % (_tsi.BOX_COUNTER, k)] += n


def arc_follows_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.593 r7 (flag `OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD`, ON since 2026-12-19): a note at either end of a tie or slur whose kind was read from a guessed
    head's FIRST candidate (the pitch the file writes, in blue) -- the note is written GUESSED (blue), carrying the arc's kind and the other kind as
    candidates, with the reason words `tie or slur: follows a guessed note`. The kind is the run's, read from the record: never a second copy."""
    gs = _arc_follows_guess_index(rec).get(str(sub))
    if not gs:
        return None
    g = dict(gs[0])
    if len(gs) > 1:
        g["arcs"] = [{"role": x["role"], "run": x["run"], "chosen": x["chosen"]} for x in gs]
    return g


def arc_guess_kinds(guess: Optional[Dict[str, Any]]) -> List[str]:
    """ROADMAP 2.593 r7: the arc kinds (tie / slur) a note's guesses say follow a guessed head -- the arcs drawn blue on that note."""
    if not guess:
        return []
    out = []
    for g in [guess] + [x for x in (guess.get("also") or ()) if isinstance(x, dict)]:
        if g.get("quantity") == Q.ARC_KIND:
            for a in g.get("arcs") or [g]:
                k = (a.get("chosen") or {}).get("value")
                if k in ("tie", "slur") and k not in out:
                    out.append(k)
    return out


def arc_guess_ends(guess: Optional[Dict[str, Any]]) -> List[Tuple[str, str, str]]:
    """ROADMAP 2.593 r8: every arc end on this note whose kind follows a guessed head, `(kind, role, run)` -- the elements drawn blue, each
    named by its run so the `<tied>`/`<slur>` element itself carries the guess (`arc_guess_element_id`)."""
    if not guess:
        return []
    out: List[Tuple[str, str, str]] = []
    for g in [guess] + [x for x in (guess.get("also") or ()) if isinstance(x, dict)]:
        if g.get("quantity") == Q.ARC_KIND:
            for a in g.get("arcs") or [g]:
                k = (a.get("chosen") or {}).get("value")
                e = (k, str(a.get("role")), str(a.get("run")))
                if k in ("tie", "slur") and e not in out:
                    out.append(e)
    return out


def arc_guess_element_id(run: str, role: str) -> str:
    """ROADMAP 2.593 r8: the `id=` a guessed tie or slur element carries -- its run and side, so a reader goes from the element to its guess
    (the `reengrave:guessed` record on the note names the same run and role). Unique: a run has one start and one stop."""
    return "rg-arc-guess-%s-%s" % (re.sub(r"[^A-Za-z0-9_.-]", "", run), role)


def arc_guess_starts(guess: Optional[Dict[str, Any]]) -> bool:
    """ROADMAP 2.593 r7: this note STARTS an arc whose kind follows a guessed head (its reason words are written once, at the start)."""
    if not guess:
        return False
    for g in [guess] + [x for x in (guess.get("also") or ()) if isinstance(x, dict)]:
        if g.get("quantity") == Q.ARC_KIND and any(a.get("role") == "start" for a in (g.get("arcs") or [g])):
            return True
    return False


def arc_guess_start_words(guesses: Iterable[Optional[Dict[str, Any]]]) -> List[str]:
    """The blue reason words of the arcs that START on these notes and whose ends are guessed, once each, in order: 2.593's `tie or slur: follows a
    guessed note`, and ROADMAP 2.608's `arc_open_end.GUESS_WORD` (an end only its carried curve bound). A guess with no word of its own is 2.593's."""
    from . import head_place_ink as _hpi_w
    out: List[str] = []
    for guess in guesses:
        if not guess:
            continue
        for g in [guess] + [x for x in (guess.get("also") or ()) if isinstance(x, dict)]:
            if g.get("quantity") != Q.ARC_KIND:
                continue
            arcs = g.get("arcs") or [g]
            if any(a.get("role") == "start" for a in arcs):
                w = str(g.get("word") or _hpi_w.ARC_FOLLOWS_GUESS_WORD)
                if w not in out:
                    out.append(w)
    return out


#: ROADMAP 2.685: the INFER decider of a far chord's third by the walk along its stem (heads apart)
FAR_CHORD_WALK_INFER_DECIDER = "infer:far_chord_third_by_stem_walk"


def far_chord_walk_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.685 (switch `OMR_FAR_CHORD_STEM_WALK`, ON since landing run 11, 2026-12-27): a far chord head the walk along its stem moved -- EVALUATE's touching third
    (`position_and_clef_far_chord_third_by_stem_walk`) or INFER's third where the heads stand apart -- is GUESSED (blue), the walk's pitch
    first and the readers' beside it. None for any other pitch (none is filed with the switch off)."""
    from . import far_chord_stem_walk as _FW
    v = rec.verdict(Q.PITCH, sub)
    if v is None or v.get("outcome") != "decided":
        return None
    if v.get("reason") == _FW.THIRD_PITCH_REASON:
        stage, rule = "EVALUATE", _FW.THIRD_GUESS_REASON
    elif v.get("decider") == FAR_CHORD_WALK_INFER_DECIDER:
        stage, rule = "INFER", _FW.THIRD_GUESS_REASON
        if not v.get("candidates") and v.get("supersedes"):
            v = dict(v, candidates=(rec.verdict_by_id(v["supersedes"]) or {}).get("candidates") or ())
    else:
        return None
    src = list(_FW.SOURCES)
    cands = [{"value": c.get("value"), "support": c.get("support"), "source": src[i] if i < len(src) else None}
             for i, c in enumerate(v.get("candidates") or ())]
    return {"stage": stage, "rule": rule, "quantity": Q.PITCH, "candidates": cands, "chosen": {"value": v.get("value")}}


UNREAD_CARRY_INFER_DECIDER = "infer:carry_clef_past_unread_mark"


def unread_carry_guess_of(rec: "Record", sub: str) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.374 (b) (flag `OMR_CLEF_UNREAD_CARRY`): a pitch INFER wrote under the clef READ last before an unread clef-shaped mark is GUESSED
    (blue), carrying the pitch under each clef the mark may be (`candidate_clefs`). None for any other pitch. Guessing is labelled here."""
    v = rec.verdict(Q.PITCH, sub)
    if v is None or v.get("outcome") != "decided" or v.get("decider") != UNREAD_CARRY_INFER_DECIDER:
        return None
    clefs = (v.get("detail") or {}).get("candidate_clefs") or {}
    cands = [{"value": c.get("value"), "support": c.get("support"), "clefs": list(clefs.get(c.get("value")) or ())}
             for c in (v.get("candidates") or ())]
    det = v.get("detail") or {}
    clef_chosen = det.get("mark_kind") if det.get("pick") in ("mark_read_below_the_bar", "mark_family_prior") else det.get("carried_clef")
    return {"stage": "INFER", "rule": v["decider"][len("infer:"):], "quantity": Q.PITCH, "candidates": cands,
            "chosen": {"value": v.get("value"), "clef": clef_chosen, "pick": det.get("pick")}}


#: ROADMAP 2.410 (flag `OMR_EVERY_GUESS_SHOWN`, default ON since 2026-12-08, Sean "Now"): a written note shows EVERY guess on it, not only the first. As a musician says it: a
#: blue note lists everything we are unsure of on it -- its length AND its pitch, whatever label came first -- so fixing one doubt never hides
#: another. The first guess stays `guess` (its rule is the blue's rule, counted as before); the others ride on it as `guess["also"]`, each a whole
#: guess (stage, rule, quantity, candidates, chosen). Never a guess dropped, never a READ note turned blue (a note with no guess gets no field).
EVERY_GUESS_ENV = "OMR_EVERY_GUESS_SHOWN"


def every_guess_shown_enabled() -> bool:
    """ROADMAP 2.410, default ON (Sean 2026-12-08 "Now"; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(EVERY_GUESS_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _all_guesses_of(rec: "Record", sub: str) -> List[Dict[str, Any]]:
    """Every reader's guess for one head/rest, in the order `_guess_fields` has always asked them (the first is the one that has always won)."""
    out: List[Dict[str, Any]] = []
    for reader in (guess_of, claim_guess_of, one_ink_guess_of, head_ink_guess_of, far_unread_guess_of, stacked_upper_guess_of, unread_carry_guess_of, no_stem_guess_of,
                   far_chord_walk_guess_of, arc_follows_guess_of, other_staff_sign_guess_of, signed_spelling_guess_of, sign_two_readings_guess_of,
                   sign_by_its_ink_guess_of,
                   sign_before_note_guess_of):
        g = reader(rec, sub)
        if g:
            out.append(g)
    return out


def _guess_fields(rec: "Record", sub: str) -> Dict[str, Any]:
    if every_guess_shown_enabled():
        gs = _all_guesses_of(rec, sub)
        if not gs:
            return {}
        first = dict(gs[0])
        if len(gs) > 1:
            first["also"] = [dict(x) for x in gs[1:]]
        return {"guess": first}
    g = (guess_of(rec, sub) or claim_guess_of(rec, sub) or one_ink_guess_of(rec, sub) or head_ink_guess_of(rec, sub)
         or far_unread_guess_of(rec, sub) or stacked_upper_guess_of(rec, sub) or unread_carry_guess_of(rec, sub) or no_stem_guess_of(rec, sub)
         or far_chord_walk_guess_of(rec, sub) or arc_follows_guess_of(rec, sub) or other_staff_sign_guess_of(rec, sub) or signed_spelling_guess_of(rec, sub)
         or sign_two_readings_guess_of(rec, sub) or sign_by_its_ink_guess_of(rec, sub) or sign_before_note_guess_of(rec, sub))
    return {"guess": g} if g else {}


#: ROADMAP 2.412 (flag `OMR_GUESSES_KEPT_AT_EVERY_WRITE`, default ON, Sean 2026-12-09 "On for 2.412"; deny-list: unset = ON, 0/false/no/off/empty disables): every later step that writes a guess onto a note keeps the guesses already on it.
#: As a musician says it: a blue note lists everything we are unsure of on it, whichever step found the doubt -- a doubt found later is listed beside the first,
#: never hidden because the note was already blue. Never a guess dropped, never a READ note turned blue (a note with no guess still gets only its own).
KEEP_GUESSES_ENV = "OMR_GUESSES_KEPT_AT_EVERY_WRITE"


def guesses_kept_at_every_write_enabled() -> bool:
    """ROADMAP 2.412, default ON (Sean 2026-12-09 "On for 2.412"; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(KEEP_GUESSES_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


#: every place a later step met a note that already carried a guess and had one of its own to add (counted whether or not the flag is on, so the OFF arm
#: says how many written notes each guard touches); reset at each `to_musicxml`.
GUARD_HITS: Dict[str, int] = collections.Counter()
GUARD_LOG: List[Dict[str, Any]] = []

#: ROADMAP 2.656 r2 -- the filing of the `to_musicxml` call now running (`mark_ends.Filing`); None outside one (a direct call of `build` or of a
#: placer, as `lilypond` makes, files nothing). `LAST_FILING` is the filing of the last call that returned and `LAST_REPORT` the very report object that
#: call returned: `filing_of(report)` hands the filing to whoever holds THAT report, and to nobody else.
_FILED: Optional["_ME.Filing"] = None
LAST_FILING: Optional["_ME.Filing"] = None
LAST_REPORT: Optional[Dict[str, Any]] = None


def filing_of(report: Any) -> Optional["_ME.Filing"]:
    """What the exporter filed while it wrote the file `report` belongs to (ROADMAP 2.656 r2) -- only for the report object the last
    `to_musicxml` call returned. None for any other report (an older call's, one read back from disk): never another read's filing."""
    if report is None or LAST_REPORT is None:
        return None
    if report is LAST_REPORT:
        return LAST_FILING
    # a caller's own copy of that report still carries the very `filed` summary object that call made
    try:
        mine = report.get("filed")
    except AttributeError:
        return None
    return LAST_FILING if (mine is not None and mine is LAST_REPORT.get("filed")) else None


def _file(sub: Any, what: str, why: Any = "", by: str = "", to: Any = None) -> None:
    """File what the exporter did with the mark `sub` (ROADMAP 2.656 r2; see `mark_ends`). Changes nothing."""
    if _FILED is not None:
        _FILED.mark(sub, what, why, by, to)


def _decided(rule: str, about: Any, value: Any = None, was: Any = None, why: Any = "") -> None:
    """File one decision the exporter itself made (ROADMAP 2.656 r2): `rule` = the function that made it, `about` = the mark or bar. Changes nothing."""
    if _FILED is not None:
        _FILED.decision(rule, about, value, was, why)


def _filed_export(fn):
    """`to_musicxml` with a filing open for the length of the call (ROADMAP 2.656 r2): `filing=` receives every row; the report gains only the
    small `filed` summary. The file written is the same with or without a reader of the filing."""
    import functools

    @functools.wraps(fn)
    def run(result: Dict[str, Any], filing: Optional["_ME.Filing"] = None) -> Tuple[str, Dict[str, Any]]:
        global _FILED, LAST_FILING, LAST_REPORT
        prev, _FILED = _FILED, (filing if filing is not None else _ME.Filing())
        try:
            xml, report = fn(result)
            if ' rf="' in xml and _ME.strip(xml) != xml:      # a stamp no bar took off: never in the file
                _FILED.problem("stamp_left_in_the_file")
                xml = _ME.strip(xml)
            _FILED.problems.update(_FILED.check_against(xml))    # the control: every note, bar and red mark of the file was filed by the bar that wrote it
            _file_report_decisions(report)
            report["filed"] = _FILED.summary()
            LAST_FILING, LAST_REPORT = _FILED, report
            return xml, report
        finally:
            _FILED = prev
    return run


def _file_report_decisions(report: Dict[str, Any]) -> None:
    """ROADMAP 2.656 r2: one row for each bar the exporter decided to write another way than plain, and for each time two guesses met on one
    note -- read from the lists the report already keeps (the bar's own place and the words written in it). Changes nothing."""
    def bars(rule: str, lst: Any, say: Any) -> None:
        for b in lst or ():
            if all(k in b for k in ("page", "system", "staff", "cell")):
                _decided(rule, "cell/%s/%s/%s/%s" % (b["page"], b["system"], b["staff"], b["cell"]), say(b), None, b.get("why") or "")
    bars("_bar_holds_out", (report.get("bars_written_red") or {}).get("bars_list"), lambda b: "bar written red: %s" % b.get("words"))
    bars("_bar_holds_out", (report.get("bars_held_out_sum") or {}).get("held"), lambda b: "bar held out: %s" % (b.get("words") or b.get("reason") or "does not add up"))
    bars("_partial_bar_plan", (report.get("partial_bars") or {}).get("bars"), lambda b: "partial bar: %s" % b.get("status"))
    bars("_part_xml", (report.get("possibly_unread_mark") or {}).get("marked"), lambda b: "bar marked: possibly an unread mark (%s)" % (b.get("reason") or b.get("words") or ""))
    bars("_part_xml", (report.get("unread_empty_bars") or {}).get("list"), lambda b: "empty bar written unread (%s)" % (b.get("why") or b.get("reason") or ""))
    bars("_file_dropped_heads", (report.get("dropped_head_marks") or {}).get("list"), lambda b: "bar marked: %s" % b.get("words"))
    for g in (report.get("guess_guard_hits") or {}).get("log") or ():
        _decided("guess guard: %s" % g.get("guard"), g.get("glyph"),
                 ("plain" if g["plain"] else "not plain: the bar holds other ink (%s)" % ", ".join(sorted({str(b[2]) for b in g.get("boxes") or () if len(b) > 2}) or ["not said"]))
                 if "plain" in g else
                 "kept %s%s" % (g.get("kept"), "; replaced by %s" % g.get("added") if g.get("replace") else "; %s added beside it" % g.get("added")),
                 None, "two guesses met on one mark" if "plain" not in g else "a whole rest alone in its bar")


def _glyphs_of_events(events: Sequence[Dict[str, Any]]) -> List[Optional[str]]:
    """The key of the mark each `<note>` of `_measure_events_xml(events)` is written from, in the order written (a not-printed unison copy
    carries its printed mark's key). ROADMAP 2.656 r2; the order is `lane_report.traced_export`'s."""
    glyphs: List[Optional[str]] = []
    for ev in events:
        take = None
        if ev.get("kind") == UNISON_COPY_KIND:
            take = ev.get("take")
            ev = ev["of"]
        if ev.get("kind") == "rest":
            glyphs.append(ev.get("glyph") or (ev.get("rest") or {}).get("glyph"))
        elif take:
            heads = _chord_head_order(ev)
            glyphs.extend(h.get("glyph") for h in (heads[:1] if take == "lower" else heads[-1:]))
        else:
            glyphs.extend(h.get("glyph") for h in (ev.get("noteheads") or []))
    return glyphs


def _rules_on(guess: Optional[Dict[str, Any]]) -> List[str]:
    if not guess:
        return []
    return [guess.get("rule")] + [x.get("rule") for x in (guess.get("also") or ()) if isinstance(x, dict)]


def _add_guess(det: Dict[str, Any], g: Dict[str, Any], guard: str, *, replace: bool = False) -> bool:
    """Put guess `g` on `det` (a head or a rest detection) for a step called `guard`. No guess on it: it becomes the guess, as every guard has always done.
    One already on it: the old guards left `det` as it was (the new doubt hidden; `replace=True` guards overwrote the old one); with the flag on the new guess
    rides as `also` (never twice for one rule, never changing the first guess, which stays the blue's rule). Returns True when `g` is now on `det`."""
    have = det.get("guess")
    if not have:
        det["guess"] = g
        return True
    if g.get("rule") in _rules_on(have):
        return False
    GUARD_HITS[guard] += 1
    GUARD_LOG.append({"guard": guard, "glyph": det.get("glyph"), "kept": have.get("rule"), "added": g.get("rule"),
                      "replace": bool(replace)})
    if not guesses_kept_at_every_write_enabled():
        if replace:
            det["guess"] = g
        return replace
    det["guess"] = dict(have, also=[dict(x) for x in (have.get("also") or ())] + [dict(g)])    # a copy: the old guess dict may be shared with another note
    return True


def _guess_quantities(guess: Optional[Dict[str, Any]]) -> List[Any]:
    """The quantity of the first guess and of each `also`: with the flag on a guess found later may be a duration beside a first guess that is a pitch."""
    if not guess:
        return []
    return [guess.get("quantity")] + [x.get("quantity") for x in (guess.get("also") or ()) if isinstance(x, dict)]


def _count_guess(counters: Dict[str, int], guess: Optional[Dict[str, Any]],
                 is_rest: bool) -> None:
    """The ONE place a written symbol's flag is counted (MusicXML and LilyPond
    both call it), by family and by deciding rule."""
    if not guess:
        return
    counters["guessed_rests" if is_rest else "guessed_notes"] += 1
    counters["guessed_by_rule:" + guess["rule"]] += 1
    for extra in guess.get("also") or ():       # ROADMAP 2.410: the note is counted once, each rule that guessed on it is counted
        counters["guessed_by_rule:" + extra["rule"]] += 1


def guessed_report(counters: Dict[str, int]) -> Dict[str, Any]:
    by_rule = {k.split(":", 1)[1]: int(n) for k, n in counters.items()
               if k.startswith("guessed_by_rule:") and n}
    notes = int(counters.get("guessed_notes", 0))
    rests = int(counters.get("guessed_rests", 0))
    dyns = int(counters.get("guessed_dynamics", 0))
    return {"notes": notes, "rests": rests, "dynamics": dyns,
            "total": notes + rests + dyns,
            "by_rule": dict(sorted(by_rule.items()))}


def _tag_slur_run_number(number: int, first: Dict[str, Any], last: Dict[str, Any]) -> None:
    """ROADMAP 2.608 r5 fix: the number a written page run's slur was given, kept on both its notes -- so a mark that follows the ARC (blue for a guessed end)
    is put on that arc's own `<slur>` and not on the first slur of its side (`mark_guessed_note_xml`). Any other slur: nothing kept."""
    run = (first.get("slur_run_of") or {}).get(id(last))
    if run is not None:
        first.setdefault("slur_run_numbers", []).append(("start", run, number))
        last.setdefault("slur_run_numbers", []).append(("stop", run, number))


def note_slur_runs(ev: Optional[Dict[str, Any]], heads: Iterable[Dict[str, Any]] = ()) -> Dict[Tuple[str, str], int]:
    """`{(role, run): slur number}` for the slurs this note's event starts or stops that are written page runs (`_pair_arcs` keeps it on the two notes a
    run joins) -- the number is the arc's own, so a mark that follows an arc finds that arc's `<slur>` and not the first one on its side."""
    out: Dict[Tuple[str, str], int] = {}
    for d in [ev or {}] + [h for h in (heads or ()) if isinstance(h, dict)] + [h for h in ((ev or {}).get("noteheads") or ()) if isinstance(h, dict)]:
        for role, run, number in (d.get("slur_run_numbers") or ()):
            out.setdefault((str(role), str(run)), int(number))
    return out


def mark_guessed_note_xml(xml: str, guess: Optional[Dict[str, Any]], slur_runs: Optional[Dict[Tuple[str, str], int]] = None) -> str:
    """Flag one rendered `<note>` as GUESSED.

    TWO CARRIERS, EACH FOR ONE READER. `color=` on `<note>` is what a person
    sees (a standard print-style attribute: Verovio and MuseScore both draw
    it). `<notations><other-notation type="single">` is what a program reads:
    the schema's own extension point for a notation it has no element for,
    valid MusicXML 4.0 and ignored by every importer that does not know it,
    so a file with the flag opens exactly like a file without. Its text is
    `reengrave:guessed <json>` with the rule, stage, quantity, chosen value
    and every candidate with its support -- the suggest-and-choose UI's input.
    """
    if not guess:
        return xml
    body = json.dumps(guess, sort_keys=True, separators=(",", ":"))
    body = (body.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    carrier = ('<other-notation type="single">reengrave:guessed '
               + body + "</other-notation>")
    m = re.match(r"(\s*)<note>", xml)
    if not m:
        return xml
    ind = m.group(1)
    xml = xml.replace("<note>", f'<note color="{GUESS_COLOR}">', 1)
    for k_, role_, run_ in arc_guess_ends(guess):
        # ROADMAP 2.593 r7/r8: the tie or slur whose kind follows a guessed head is drawn blue, and the ELEMENT itself carries the guess: its
        # colour, and an id naming its run and side (the same run and role the `reengrave:guessed` record lists). Only that arc's own element:
        # the first not yet marked of its kind on its side -- another tie or slur on the note keeps its own colour.
        tag = "tied" if k_ == "tie" else "slur"
        num_ = (slur_runs or {}).get((role_, run_)) if tag == "slur" else None
        if num_ is not None:
            # a slur that is a written page run: the element carrying THAT run's number (two arcs may start, or stop, on one note)
            pat = re.compile(r'<slur (?![^>]*\bcolor=)(?=[^>]*\bnumber="%d")([^>]*\btype="%s")' % (num_, role_))
            if not pat.search(xml):
                pat = re.compile(r'<%s (?![^>]*\bcolor=)([^>]*\btype="%s")' % (tag, role_))
        else:
            pat = re.compile(r'<%s (?![^>]*\bcolor=)([^>]*\btype="%s")' % (tag, role_))
        xml = pat.sub(lambda m_: '<%s color="%s" id="%s" %s' % (tag, GUESS_COLOR, arc_guess_element_id(run_, role_), m_.group(1)), xml, count=1)
    if "</notations>" in xml:
        return xml.replace("</notations>",
                           f"  {carrier}\n{ind}  </notations>", 1)
    end = xml.rindex("</note>")
    return (xml[:end].rstrip("\n") + f"\n{ind}  <notations>\n{ind}    "
            + carrier + f"\n{ind}  </notations>\n{ind}" + xml[end:])


# ─────────────────────────────────────────────────────────────────────────────
# The score model
# ─────────────────────────────────────────────────────────────────────────────


@dataclass
class Cell:
    """One measure of one staff, and the notes decided into it."""
    page: int
    system: int
    staff: int
    index: int
    detections: List[Dict[str, Any]] = field(default_factory=list)
    #: `(x_page, kind, text)` -- EXACTLY the shape `_mxl_empty_measure` and
    #: `_mxl_direction` already take, so the renderers are reused rather than
    #: re-spelled. `kind` is "dynamics" or "words".
    directions: List[Tuple[float, str, str]] = field(default_factory=list)
    #: `(kind, [x, y, w, h])` per arc this bar holds, in PAGE pixels and in
    #: the WIDTH form `_merge_arcs_across_barlines` reads -- see `_place_arcs`
    #: for why the record's own corner form is converted here and not there.
    arcs: List[Tuple[str, List[float]]] = field(default_factory=list)
    #: ROADMAP 2.117. Glyphs of THIS bar that `_place_notes` refused to write
    #: and that may be a real symbol of this staff (`_attach_unplaced`): each
    #: `{"sub", "reason", "x", "w"}` with `x` the box centre in the same
    #: canonical frame as an event's `x_position`. EMPTY unless
    #: `OMR_PARTIAL_BARS` is on or `measure`; nothing else reads it.
    unplaced: List[Dict[str, Any]] = field(default_factory=list)
    #: ROADMAP 2.277 (flag `OMR_CLAIM_FINAL`): glyphs of THIS bar refused BY a barline's / a layer's claimed ink (`_CLAIM_GAP_REASONS`): not a gap (the ink is
    #: another mark's), but a bar that stops adding up when the false gap goes keeps what the gap gave it -- its notes stay GUESSED (`_mark_claimed_gap_events`).
    claimed_slivers: List[Dict[str, Any]] = field(default_factory=list)
    #: ROADMAP 2.333 (flag `OMR_DROPPED_HEAD_MARKS`, default `spot`): heads of THIS bar refused on the way out that may be real notes
    #: (`_file_dropped_heads`), `{"sub", "reason", "x", "w"}`. EMPTY unless the flag is `bar` or `spot`.
    dropped_heads: List[Dict[str, Any]] = field(default_factory=list)


def _clef_change_cells(rec: Any) -> Dict[str, set]:
    """`{clef change row id: {cell of each head pitched from it}}` (the `Q.PITCH` verdicts citing the change; `restate_pitch`), once per record."""
    cited = rec.__dict__.get("_clef_change_cells")
    if cited is None:
        cited = {}
        for v in rec.verdicts_of(Q.PITCH):
            if v.get("reason") != "position_and_clef_change" and (v.get("detail") or {}).get("reason") != "position_and_clef_change":
                continue
            s = _parse_subject(v["subject"])
            for b in v.get("basis") or ():
                cited.setdefault(b, set()).add(s.get("cell"))
        rec.__dict__["_clef_change_cells"] = cited
    return cited


def _clef_changes_by_bar(rec: Any, staff_key: str) -> Dict[int, str]:
    """ROADMAP 2.251 step 2 (flag `OMR_CLEF_CARRY`, default ON): the clefs printed INSIDE this staff whose kind was READ (step 1's
    `Q.CLAIMED_AREA` rows, source `clef_pagewide`, `change`), keyed by the bar from which the file writes them. A change governs from
    its OWN bar where a head of that bar was pitched from it (a `Q.PITCH` verdict citing the change row: `restate_pitch`), else from the
    next bar (it stands at the bar's end, before the barline). A change whose kind is unread writes no clef (its notes carry no pitch).
    ⚠️ A change inside a bar is written at that bar's start: MusicXML's mid-bar `<clef>` is not built (display only -- the pitches
    are the restated ones either way)."""
    from . import clef_pagewide as _CP
    if not _CP.carry_enabled():
        return {}
    rows = [o for o in rec.obs(Q.CLAIMED_AREA, staff_key)
            if (o.get("detail") or {}).get("source") == _CP.SOURCE and (o.get("detail") or {}).get("change")]
    if not rows:
        return {}
    cited = _clef_change_cells(rec)
    out: Dict[int, str] = {}
    for o in sorted(rows, key=lambda o: float((o.get("value") or [0])[0])):
        d = o.get("detail") or {}
        kind = d.get("kind")
        if not kind:
            continue
        k = int(d.get("cell") or 0)
        if clef_bar_from_ink_enabled():
            # ROADMAP 2.593 r6 (`OMR_CLEF_CHANGE_BAR_FROM_ITS_INK`, ON since 2026-12-19): a clef change stands in the bar where ITS OWN INK stands -- the
            # row's `cell` is the bar its claimed ink's left edge falls in (`gather`, `cell_at(area[0])`, against the staff's barlines) --
            # never a bar chosen by which heads were pitched from it (Brahms p1 Bassoon bar 19: two barline boxes that are no notes had
            # carried the clef into its own bar; with their positions refused it moved to bar 20)
            # r7: and at its place AMONG the bar's marks (`ink_left_of_clef`, filed at GATHER from each mark's own ink): marks left of its ink keep
            # the old clef -- the clef is written after the last of them (`_clef_mid_bars`) and governs whole bars from the next one
            if d.get("ink_left_of_clef"):
                out[k + 1] = str(kind)
            else:
                out[k] = str(kind)
            continue
        out[k if k in cited.get(o.get("id"), set()) else k + 1] = str(kind)
    return out


def _clef_mid_bars(rec: Any, staff_key: str) -> Dict[int, Tuple[str, List[str]]]:
    """ROADMAP 2.593 r7 (`OMR_CLEF_CHANGE_BAR_FROM_ITS_INK`, ON since 2026-12-19): `{bar: (kind, marks left of its ink)}` for each READ clef change printed
    after some mark of its own bar -- as a musician reads it, a clef before a barline announces the NEXT bar's notes and one inside a bar the notes
    after it; the marks before it keep the old clef. The marks are those whose own ink stands left of the clef's ink (GATHER `ink_left_of_clef`)."""
    from . import clef_pagewide as _CP
    if not clef_bar_from_ink_enabled() or not _CP.carry_enabled():
        return {}
    out: Dict[int, Tuple[str, List[str]]] = {}
    for o in rec.obs(Q.CLAIMED_AREA, staff_key):
        d = o.get("detail") or {}
        if d.get("source") != _CP.SOURCE or not d.get("change") or not d.get("kind") or not d.get("ink_left_of_clef"):
            continue
        k = int(d.get("cell") or 0)
        # r10: whether a head of this bar was pitched from the change (it stands inside the bar, before notes of its own bar)
        out[k] = (str(d["kind"]), [str(x) for x in d["ink_left_of_clef"]], k in _clef_change_cells(rec).get(o.get("id"), set()))
    return out


def _event_marks(ev: Dict[str, Any]) -> set:
    keys = {str(h.get("glyph")) for h in (ev.get("noteheads") or ()) if h.get("glyph")}
    for g in (ev.get("glyph"), (ev.get("rest") or {}).get("glyph")):
        if g:
            keys.add(str(g))
    return keys


def mark_clef_after(events: Sequence[Dict[str, Any]], mid: Optional[Tuple[str, List[str]]]) -> bool:
    """ROADMAP 2.593 r7: put a mid-bar clef change on the LAST event (in the bar's time order) holding a mark whose ink stands left of the clef's
    ink (`ev["clef_after"]`); both renderers write the clef right after that event. False where no written event holds such a mark."""
    if not mid:
        return False
    left = set(mid[1])
    hit = [ev for ev in events if _event_marks(ev) & left]
    if not hit:
        return False
    last = max(hit, key=lambda ev: float(ev.get("x_position") or 0.0))
    last["clef_after"] = mid[0]
    return True


#: ROADMAP 2.593 r6: the clef change's bar from its own ink (ON since 2026-12-19; `0`/empty/`false`/`no`/`off` turns it off)
CLEF_BAR_FROM_INK_ENV = "OMR_CLEF_CHANGE_BAR_FROM_ITS_INK"


def clef_bar_from_ink_enabled() -> bool:
    # ON by default (landed 2026-12-19, ROADMAP 2.593): off only when 0/empty/false/no/off.
    return os.environ.get(CLEF_BAR_FROM_INK_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


def _after_unread_clef(rec: Any, s: Dict[str, Any], box_obs: Dict[str, Any]) -> bool:
    """ROADMAP 2.251 (flag `OMR_CLEF_CARRY`): whether the head (`box_obs`, its `Q.GLYPH_BOX` row) stands after a clef printed inside
    its staff whose kind was NOT read -- the clef printed last before its x (`clef_pagewide.clef_in_force`) has `kind: None`."""
    from . import clef_pagewide as _CP
    if not _CP.carry_enabled():
        return False
    bp = (box_obs.get("detail") or {}).get("bbox_page_px")
    if not (isinstance(bp, (list, tuple)) and len(bp) == 4):
        return False
    skey = "staff/%s/%s/%s" % (s["page"], s["system"], s["staff"])
    rows = rec.obs(Q.CLAIMED_AREA, skey)

    class _Row:
        def __init__(self, o: Dict[str, Any]) -> None:
            self.value, self.detail = o.get("value"), o.get("detail") or {}
    changes = _CP.changes_of([_Row(o) for o in rows])
    # 2.251 carry (b): the clef-shaped candidates step 1 did not read (its abstentions), indexed once per record
    cand_idx = rec.__dict__.get("_clef_candidates")
    if cand_idx is None:
        cand_idx = {}
        for a in rec.abstentions or ():
            if a.get("quantity") == Q.CLAIMED_AREA and (a.get("detail") or {}).get("candidate"):
                cand_idx.setdefault(a.get("subject"), []).append(_Row(a))
        rec.__dict__["_clef_candidates"] = cand_idx
    cands = _CP.candidates_of(cand_idx.get(skey, []))
    if not changes and not _CP.any_strong(cands):
        return False
    got = _CP.clef_in_force((float(bp[0]) + float(bp[2])) / 2.0, changes, cands, rec.value(Q.CLEF, skey))
    return got is not None and got[0] is None


def _key_changes_by_bar(rec: Any, run: Any) -> Tuple[Dict[int, Optional[int]], Dict[int, str]]:
    """ROADMAP 2.380 (flag `OMR_KEY_CHANGE_MIDLINE`): the keys printed INSIDE this staff's line (`Q.KEY_CHANGE`, its system's verdict),
    keyed by the bar they govern from (the bar whose opening they stand in). A read key is written there; a guessed one is written and
    flagged blue; an unread one writes no key and every bar after it carries a red "key?" -- never the header's key silently. A staff
    that prints nothing where the system changes keeps its own key (a key holds until a printed change; horns, trumpets, timpani,
    and on Brahms p10 the B clarinet). A change at the line's end governs nothing here."""
    from . import key_change as _KC
    if not _KC.enabled():
        return {}, {}
    v = rec.verdict(Q.KEY_CHANGE, "system/%s/%s" % (run.page, run.system))
    if not v or v.get("outcome") != "decided":
        return {}, {}
    keys: Dict[int, Optional[int]] = {}
    marks: Dict[int, str] = {}
    for ch in _KC.changes_for_staff(v.get("value"), run.staff):
        if ch.get("cautionary"):
            continue
        k, state = int(ch["cell"]), ch.get("state")
        if state in ("read", "guessed"):
            keys[k] = int(ch["fifths"])
            if state == "guessed":
                marks[k] = "guessed"
        elif state == "unread":
            keys[k] = None
            marks[k] = "unread"
    return keys, marks


def _key_at_bar(run: Any, i: int) -> Tuple[Optional[int], Optional[str]]:
    """ROADMAP 2.380: (the fifths the file writes for bar `i` of `run`, the mark in force there: None | "unread" | "guessed")."""
    got, mark = run.fifths, None
    for b in sorted(getattr(run, "key_from_bar", None) or {}):
        if b <= i:
            got, mark = run.key_from_bar[b], (run.key_mark_from_bar or {}).get(b)
    return got, mark


def clef_unseen(rec: Any, staff_key: str) -> bool:
    """ROADMAP 2.481: is this staff's header clef a GUESS that no clef mark supports? Read off the verdict's own reason
    word (`adjudicators.clef.CLEF_UNSEEN_REASON`), never a side table; None is filed with the flag OFF."""
    from .adjudicators.clef import CLEF_UNSEEN_REASON
    v = rec.verdict(Q.CLEF, staff_key)
    if bool(v) and v.get("outcome") == "decided" and v.get("reason") == CLEF_UNSEEN_REASON:
        return True
    # ROADMAP 2.628 (`OMR_FILLED_CLEF_ONLY_CLEF_BLUE`): a clef INFER filled in (other systems / the instrument's convention) is the same kind of guess --
    # the notes under it lose their blue, so the clef itself must be written blue and said once over each line it governs
    return bool(v) and filled_clef_only_clef_blue_enabled() and v.get("outcome") == "decided" and v.get("decider") == FILLED_CLEF_INFER_DECIDER


def key_filled(rec: Any, staff_key: str) -> bool:
    """ROADMAP 2.628 r2 (`OMR_FILLED_KEY_ONLY_KEY_BLUE`): is this staff's header key one INFER filled in for the part (`fill_part_key`: the document's
    majority, the part's other systems, or the staff's own earlier printed key kept) and not read off this staff's ink? Read off the verdict's own decider."""
    v = rec.verdict(Q.KEY_SIGNATURE, staff_key)
    return bool(v) and filled_key_only_key_blue_enabled() and v.get("outcome") == "decided" and v.get("decider") == FILLED_KEY_INFER_DECIDER


def header_key_filled_at(run: Any, i: int) -> bool:
    """ROADMAP 2.628 r2: bar `i` of `run` stands under its FILLED header key (no key change read or guessed inside the line at or before it)."""
    return bool(getattr(run, "key_filled", False)) and run.fifths is not None and not any(b <= i for b in (run.key_from_bar or {}))


def header_clef_guessed_at(run: Any, i: int) -> bool:
    """ROADMAP 2.481: bar `i` of `run` stands under its GUESSED header clef (no clef change read at or before it)."""
    return bool(getattr(run, "clef_unseen", False)) and not any(b <= i for b in (run.clef_from_bar or {}))


def _clef_at_bar(run: Any, i: int) -> Optional[str]:
    """The clef the file writes for bar `i` of `run`: the last READ change at or before it (`clef_from_bar`), else the header clef.
    ROADMAP 2.593 r10: a change printed INSIDE bar `i` after marks the file does not write (`clef_mid_at_bar_start`) is written at bar `i`'s
    start -- never later than its ink."""
    got = run.clef
    for b in sorted(run.clef_from_bar or {}):
        if b <= i:
            got = run.clef_from_bar[b]
    if clef_mid_at_bar_start(run, i):
        got = run.clef_mid_bar[i][0]
    return got


def clef_mid_at_bar_start(run: Any, i: int) -> bool:
    """ROADMAP 2.593 r10 (`OMR_CLEF_CHANGE_BAR_FROM_ITS_INK`, ON since 2026-12-19). As a musician says it: a clef is never written LATER than its ink. A
    clef printed inside bar `i` after some of its marks is written after them (`mark_clef_after`); where none of those marks is a written event
    of the bar (Litolff p11 Bassoons bar 202: the rest before the clef is written from another box), its place inside the bar cannot be
    written, so it is written at the bar's START -- what the flag OFF does -- and marked (blue), never at the next bar. Only where a head of the
    bar was pitched from it (notes of its own bar follow it); a clef with no note of its bar after it stands before the barline and is written
    at the next bar, as with the flag OFF (Litolff p11 Bassoons bar 221)."""
    mid = (getattr(run, "clef_mid_bar", None) or {}).get(i)
    if not mid or not (len(mid) > 2 and mid[2]):
        return False            # no head of the bar is pitched from it: it stands at the bar's end and governs the next bar (as OFF)
    left = set(mid[1])
    return not any(_event_marks(ev) & left for ev in _events(run.cells.get(i)))


@dataclass
class StaffRun:
    """One staff of one system: its header facts and its measures."""
    key: str
    page: int
    system: int
    staff: int
    clef: Optional[str] = None
    fifths: Optional[int] = None
    meter: Optional[Dict[str, Any]] = None
    n_measures: int = 0
    #: Whether `measure_partition` DECIDED this staff's bar count, as opposed
    #: to abstaining. ⚠️ `n_measures` collapses the two — an abstention and a
    #: decided zero both read 0 — and the document-wide numbering needs them
    #: apart: an abstaining staff says NOTHING about its system's bar count
    #: and must not be counted as a dissenting vote for zero, while a system
    #: on which NO staff decided is a system whose length we cannot tell.
    n_measures_decided: bool = False
    name: Optional[str] = None
    cells: Dict[int, Cell] = field(default_factory=dict)
    #: ROADMAP 2.251 step 2 (flag `OMR_CLEF_CARRY`): bar index -> the clef READ inside this staff that is in force from that bar on
    #: (the clef change written where it is printed; empty with the flag off or no change on the staff).
    clef_from_bar: Dict[int, str] = field(default_factory=dict)
    #: ROADMAP 2.593 r7: `{bar: (kind, marks left of its ink)}` -- a clef change written after the last of those marks (`_clef_mid_bars`)
    clef_mid_bar: Dict[int, Tuple[str, List[str]]] = field(default_factory=dict)
    #: ROADMAP 2.481: the header clef rests on priors only (no clef mark read; `adjudicators.clef.CLEF_UNSEEN_REASON`,
    #: filed only with `OMR_CLEF_UNSEEN_GUESS` on) -- written as it was, in blue, with a blue "clef" over the run's first bar.
    clef_unseen: bool = False
    #: ROADMAP 2.628 r2 (`OMR_FILLED_KEY_ONLY_KEY_BLUE`): the header key was filled in by INFER, not read -- written in blue with a blue "key" over the run's first bar.
    key_filled: bool = False
    #: ROADMAP 2.251 (CLAUDE §4): bars holding a head that stands after a clef printed inside this staff whose KIND was not read --
    #: the head has no pitch and is not written; the bar carries a red "clef?" mark so it is never silently short.
    unread_clef_bars: set = field(default_factory=set)
    #: ROADMAP 2.380 (flag `OMR_KEY_CHANGE_MIDLINE`): bar index -> the fifths in force from that bar on, for a key printed INSIDE this
    #: staff's line (None = a key stands there that was not read); `key_mark_from_bar`: bar -> "unread" (red "key?") | "guessed" (blue)
    key_from_bar: Dict[int, Optional[int]] = field(default_factory=dict)
    key_mark_from_bar: Dict[int, str] = field(default_factory=dict)
    #: This staff's own page geometry, read for the arc merge. ⚠️ BOTH ARE
    #: PER STAFF AND NOT PER PAGE: a part spans systems, and the staff it is
    #: printed on in system 0 is not the same object as the one in system 1.
    #: A height is only comparable across a system break once it is relative
    #: to each staff's OWN top line, which is why `tops` exists at all.
    spacing: Optional[float] = None
    top_line: Optional[float] = None
    #: `{cell index: [x0, y0, x1, y1]}` -- each bar's own page rectangle,
    #: CORNERS. Absent where `Q.CELL_BOX` abstained, and that absence BREAKS
    #: the merge chain rather than being skipped over (see `_flatten_part`).
    cell_boxes: Dict[int, List[float]] = field(default_factory=dict)
    #: The staff key this run DOUBLES, or `None` for a run built the usual
    #: way from `Q.MEASURE_PARTITION`.
    #:
    #: ⚠️⚠️ ROADMAP 2.1b. Sean, 2026-09-22, on a condensed `Violoncello e
    #: Basso` staff narrowed to exactly [Cello, Contrabass]: "the string
    #: family always includes all five; if there are only four lines the
    #: bass is doubling the celli or it comes in later." `_condensed_double`
    #: builds this run from the CELLO copy's own cells, once, at the join --
    #: the record holds the staff's music ONCE, this field is what says the
    #: file writes it twice. See `docs/DECISIONS.md` 2026-09-22 and
    #: `benchmarks/omr-cello-bass-convention-2026-09/FINDINGS.md`.
    condensed_from: Optional[str] = None
    #: ROADMAP 2.521 (flag `OMR_STAFF_KIND_FROM_ITS_PART`, default OFF): the family (`staff_family` word) of a staff that has NO name of its
    #: own, taken from the part it continues (`_connect_unnamed_staff_kind`); None with the flag off, for a named staff, or where the part
    #: does not settle it. Never a name: `<part-name>` and every reader of `name` are untouched.
    kind_from_part: Optional[str] = None
    #: ROADMAP 2.671 (switch `OMR_PART_TRANSPOSITION_FROM_ITS_NAME`, default ON, landed 2026-12-26): `(diatonic, chromatic, octave change)` this staff's
    #: `Q.PART_TRANSPOSITION` writes as `<transpose>` (None: unknown, as written, or the switch off); `transposition_mark`: the reason a
    #: red "transposition?" stands over its first bar (name and key disagree, a pitch printed and not read ...), else None.
    transposition: Optional[Tuple[int, int, int]] = None
    transposition_mark: Optional[str] = None


def _staff_key(page: int, system: int, staff: int) -> str:
    return f"staff/{page}/{system}/{staff}"


#: Detail keys stripped off a doubled copy's noteheads and rests, because
#: each names a mark this staff carries ONCE and the print does not repeat
#: it for the second section reading the line -- `Q.ARTICULATION_MARK`,
#: `Q.FERMATA_MARK` and `Q.ORNAMENT_MARK` are all filed against the
#: notehead's OWN glyph, so a copy that kept them would be a second decided
#: mark the log never recorded. `glyph` is stripped too, and for a sharper
#: reason: `_place_wedges` and `_pair_arcs` (in `to_musicxml`, after the
#: join) find a note by scanning EVERY part for `det["glyph"]` -- keeping it
#: would let a wedge or slur anchored to the Cello copy be found a second
#: time through the doubled one, in whichever part the scan visits last.
#: Stripping it makes the doubled copy invisible to that scan by
#: construction, which is what keeps `wedge_balance` and `arcs_not_written`
#: an EQUALITY over the Cello copy alone.
_CONDENSED_STRIP_KEYS = ("glyph", "articulations", "fermata", "ornaments")


def _condensed_double(source: StaffRun) -> StaffRun:
    """The staff's own music, a second time, for the Contrabass slot.

    ⚠️⚠️ ROADMAP 2.1b -- ONE STAFF'S INK, WRITTEN TWICE, NEVER READ TWICE.
    Sean's rule (`docs/DECISIONS.md` 2026-09-22) is that a condensed
    `Violoncello e Basso` staff is not a guess between two instruments, it is
    the line BOTH play -- so this is not a placement, it is a COPY, taken
    once the Cello slot's own cells hold every note `_place_notes` decided
    for this staff. It runs LAST in the join, after `_place_notes`,
    `_place_articulations`, `_place_fermatas` and `_place_ornaments` have all
    already mutated `source`'s own detections in place, and BEFORE the
    post-join arc and wedge passes in `to_musicxml` -- so what it copies is
    exactly the note/rest content those four functions decided, and none of
    what the two after it have not yet written.
    #
    ⚠️ `directions` AND `arcs` ARE LEFT EMPTY, DELIBERATELY. A direction word
    or a hairpin printed once over a condensed staff is one mark on one line,
    not two; doubling it would need a second, independent accounting for
    every family that already has one over the Cello copy, for a case this
    plate does not exercise (`benchmarks/omr-cello-bass-convention-2026-09/
    FINDINGS.md` §2: neither held plate prints one on a condensed system).
    ⚠️ `_CONDENSED_STRIP_KEYS` says why the notes themselves are stripped of
    marks and a glyph reference.
    """
    cells: Dict[int, Cell] = {}
    for idx, cell in source.cells.items():
        dets = []
        for det in cell.detections:
            copied = copy.deepcopy(det)
            if det.get("glyph"):
                copied["beam_ink_of"] = det["glyph"]    # 2.319: the copy hangs on the same beam ink (read by `_beam_ink_of_event` only)
            for k in _CONDENSED_STRIP_KEYS:
                copied.pop(k, None)
            dets.append(copied)
        cells[idx] = Cell(source.page, source.system, source.staff, idx,
                          detections=dets)
    _decided("_condensed_double", source.key, "written a second time as the part it is condensed with", None, "one printed staff serves two parts (condensed)")
    return StaffRun(
        key=source.key, page=source.page, system=source.system,
        staff=source.staff, clef=source.clef, fifths=source.fifths,
        meter=source.meter, n_measures=source.n_measures,
        n_measures_decided=source.n_measures_decided,
        # ⚠️ NO NAME OF ITS OWN. The Contrabass part is named from whichever
        # of its runs DOES carry one (`next((r.name for r in part if
        # r.name), None)`, `to_musicxml`'s own rule) -- a system where the
        # plate prints the two apart, or the catalog roster, if either
        # exists anywhere in the document. Stamping a name here would be
        # this rule inventing evidence the page did not give it.
        name=None, cells=cells, spacing=source.spacing,
        top_line=source.top_line, cell_boxes=dict(source.cell_boxes),
        condensed_from=source.key)


#: `<transpose><diatonic>0</diatonic><chromatic>0</chromatic>
#: <octave-change>-1</octave-change></transpose>` -- the double bass's own
#: convention, never written (`benchmarks/omr-cello-bass-convention-2026-09/
#: FINDINGS.md` §1): the WRITTEN pitch is the Cello's, and this is the one
#: MusicXML element that says so sounds an octave lower.
#:
#: ⚠️⚠️ TWO DRAFTS OF THIS BLOCK EACH RAISED IN music21'S OWN READER, AND
#: THE SECOND FAILURE IS THE MORE INSTRUCTIVE ONE. Draft 1 wrote
#: `<octave-change>` alone; the MusicXML 3.1 schema makes `<chromatic>` a
#: REQUIRED child of `<transpose>`, so that was invalid on its own terms.
#: Draft 2 added `<chromatic>0</chromatic>` and STILL raised the identical
#: `TypeError` -- `music21.musicxml.xmlToM21.MeasureParser.
#: xmlTransposeToInterval` seeds `diatonicStep = None` and only ever sets it
#: from a `<diatonic>` element, never from `<chromatic>`, then does
#: `diatonicStep += 7 * octave_change` unconditionally whenever
#: `<octave-change>` is present -- so an octave-only transpose needs
#: `<diatonic>0</diatonic>` too, or that reader cannot compute it, however
#: schema-valid the file is without it. Its own doctest literally names this
#: shape ("doubled one octave down ... mixed cello / bass parts in
#: orchestral literature") and still requires the field. Found by parsing
#: the export back with music21 both times, not by validating the XML
#: against nothing.
#:
#: ⚠️ TEXT SURGERY ON PURPOSE, NEVER A NEW PARAMETER ON THE REUSED RENDERER.
#: `_legacy._mxl_attributes_block` (`tools/omr/export.py`) is LEGACY and
#: FROZEN -- bug fixes only, no new mechanisms (CLAUDE.md §3) -- and this is
#: the one call site in the whole staged path that ever needs `<transpose>`.
#: Widening the shared renderer would make every OTHER caller pass a `None`
#: it will never use.
#:
#: ⚠️ THE INSERTION POINT IS SCHEMA-CORRECT, NOT INCIDENTAL: MusicXML orders
#: `<attributes>` children divisions, key, time, staves, part-symbol,
#: instruments, clef, staff-details, THEN transpose -- and the renderer's own
#: last line before `</attributes>` is always the clef block (or nothing, for
#: a staff whose clef abstained), so appending immediately before the closing
#: tag lands transpose exactly where clef leaves off.
def _insert_transpose(attrs_xml: str, indent: str) -> str:
    closing = f"{indent}</attributes>"
    block = (f"{indent}  <transpose>\n"
             f"{indent}    <diatonic>0</diatonic>\n"
             f"{indent}    <chromatic>0</chromatic>\n"
             f"{indent}    <octave-change>-1</octave-change>\n"
             f"{indent}  </transpose>\n")
    if attrs_xml.endswith(closing):
        return attrs_xml[:-len(closing)] + block + closing
    # ⚠️ Never reached by `_mxl_attributes_block`'s own two return paths, but
    # a fallback that raises on a future third path would fail loud where a
    # silent no-op would fail quiet -- and quiet is what let ten hairpins go
    # uncounted for a day (CLAUDE.md's own `wedge_balance` history).
    return attrs_xml + "\n" + block.rstrip("\n")


def part_transposition_enabled() -> bool:
    """ROADMAP 2.671: `OMR_PART_TRANSPOSITION_FROM_ITS_NAME`, default ON, landed 2026-12-26 (`part_transposition.enabled`, one predicate)."""
    from . import part_transposition as _PT
    return _PT.enabled()


def part_transposition_of(rec: Any, staff_key: str) -> Tuple[Optional[Tuple[int, int, int]], Optional[str]]:
    """ROADMAP 2.671: `(block to write or None, mark reason or None)` from the staff's standing `Q.PART_TRANSPOSITION` -- read off the
    verdict (EVALUATE `carry_part_transposition`), never re-decided here."""
    from . import part_transposition as _PT
    v = rec.verdict(Q.PART_TRANSPOSITION, staff_key)
    if not v:
        return None, None
    if v.get("outcome") == "decided":
        note = (v.get("value") or {}).get("note") if v.get("reason") in _PT.NOTED else None
        return _PT.written_block(v.get("value")), ("NOTE:" + str(note) if note else None)
    return None, (v.get("reason") if v.get("reason") in _PT.MARKED else None)


def part_transposition_words(reason: str) -> Tuple[str, str]:
    """ROADMAP 2.671: `(colour, words)` of the part's mark -- red "transposition? <reason>" where nothing could be written, blue
    the range step's note where an octave was written by default or turned by the range (CLAUDE section 4: nothing uncertain is written unmarked)."""
    if reason.startswith("NOTE:"):
        return GUESS_COLOR, reason[len("NOTE:"):]
    return UNREAD_BAR_MARK_COLOR, "transposition? " + reason.replace("interval_", "").replace("_", " ")


def part_transposition_report(rec: Any, parts: Sequence[Sequence["StaffRun"]]) -> Dict[str, Any]:
    """ROADMAP 2.671: what did not make it. Per staff of every part, the standing `Q.PART_TRANSPOSITION`: written, as written (no block
    needed), or abstained BY REASON; per part, the transposition its staves write (or why none), and the staves whose named pitch is
    STORED but not written (the rows that wait)."""
    staves: collections.Counter = collections.Counter()
    by_part: Dict[str, Any] = {}
    stored_not_written: collections.Counter = collections.Counter()
    ranges: List[Dict[str, Any]] = []
    for pi, part in enumerate(parts):
        got = collections.Counter()
        for run in part:
            v = rec.verdict(Q.PART_TRANSPOSITION, run.key)
            if not v:
                staves["no_verdict"] += 1
                got["no_verdict"] += 1
                continue
            if v.get("outcome") == "decided":
                word = "written" if run.transposition is not None else "as_written"
            else:
                word = "abstained:" + str(v.get("reason"))
                if (v.get("detail") or {}).get("pitch"):
                    stored_not_written[str(v.get("reason"))] += 1
            staves[word] += 1
            got[word] += 1
            rt = (v.get("detail") or {}).get("range_test")
            if rt is not None:
                ranges.append({"staff": run.key, "reason": v.get("reason"), "witnesses": rt.get("witnesses"), "range": rt.get("range"),
                               "default": rt.get("default"), "readings": rt.get("readings"), "fits": rt.get("fits")})
        by_part[str(pi)] = {"name": next((r.name for r in part if r.name), None), "staves": dict(got),
                            "written": sorted({str(r.transposition) for r in part if r.transposition is not None})}
    return {"flag": "OMR_PART_TRANSPOSITION_FROM_ITS_NAME", "staves": dict(staves), "parts": by_part,
            "pitch_stored_interval_not_written": dict(stored_not_written), "octave_by_range": ranges}


def _insert_part_transpose(attrs_xml: str, indent: str, block: Tuple[int, int, int]) -> str:
    """ROADMAP 2.671: `<transpose>` for a part's own transposition -- `<diatonic>` ALWAYS (music21's reader needs it, see the comment
    above `_insert_transpose`), `<chromatic>`, `<octave-change>` only when not 0; placed where `_insert_transpose` places the double
    bass's (after the clef, before `</attributes>`)."""
    d, c, o = block
    closing = f"{indent}</attributes>"
    body = (f"{indent}  <transpose>\n"
            f"{indent}    <diatonic>{d}</diatonic>\n"
            f"{indent}    <chromatic>{c}</chromatic>\n"
            + (f"{indent}    <octave-change>{o}</octave-change>\n" if o else "")
            + f"{indent}  </transpose>\n")
    if attrs_xml.endswith(closing):
        return attrs_xml[:-len(closing)] + body + closing
    return attrs_xml + "\n" + body.rstrip("\n")


#: ROADMAP 2.527: the part join survives one short system (default OFF; 1/true/yes/on turns it on).
JOIN_BY_FIRST_LINEUP_ENV = "OMR_JOIN_BY_FIRST_LINEUP"


def join_by_first_lineup_enabled() -> bool:
    """`OMR_JOIN_BY_FIRST_LINEUP` -- default OFF (allow-list: 1, true, yes, on)."""
    return os.environ.get(JOIN_BY_FIRST_LINEUP_ENV, "").strip().lower() in ("1", "true", "yes", "on")


#: ROADMAP 2.551: a staff we hold out is written as unread, never dropped (default ON since 2026-12-15; deny-list: 0/false/no/off/empty turns it off).
HELD_OUT_IS_MARKED_ENV = "OMR_HELD_OUT_IS_MARKED"


def held_out_is_marked_enabled() -> bool:
    """`OMR_HELD_OUT_IS_MARKED` -- default ON (landed 2026-12-15; deny-list: unset = ON, 0, false, no, off or empty turns it off)."""
    return os.environ.get(HELD_OUT_IS_MARKED_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _held_out_marked(rec: Record, runs: Dict[str, "StaffRun"], parts: Sequence[Sequence["StaffRun"]], unidentified: set,
                     notes_dropped_by_system: Dict[Tuple[int, int], Any]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.551. STAGED EXPORT. Every printed system gives every part of the score its bars. Where the join held a staff out
    (no part could be named for it: `Q.SLOT_INDEX` abstained or narrowed, a refused join), we do not know whose music it is, so every
    named part that has NO staff of its own on that system may be the one: its bars there are written UNREAD (red, `_held_out_span`,
    the product's one unread mark), never a tacet whole rest (that would assert silence) and never dropped. The held staff's own notes
    are written into no part (they stay counted `staff_not_identified`), and each held system is listed here with its staves, the
    reason and the notes it holds. A part that HAS a staff on that system is not touched. A system whose every staff is held out still
    stands on the number line: its held staves vote its length (`_number_line_held_runs`). A part the join itself could not name
    (`unidentified`, the fragment path) is not padded and not marked: that is 2.527's fault, not this one.
    None with the flag turned off (the file and its report are as before)."""
    if not held_out_is_marked_enabled():
        return None
    in_part = {r.key for p in parts for r in p}
    held = [runs[k] for k in sorted(runs) if k not in in_part]
    by_sys: Dict[Tuple[int, int], List[StaffRun]] = collections.defaultdict(list)
    for r in held:
        by_sys[(r.page, r.system)].append(r)
    staves_on = collections.Counter((r.page, r.system) for r in runs.values())
    held_places: Dict[int, List[Tuple[int, int]]] = {}
    for pi, part in enumerate(parts):
        if pi in unidentified:
            continue
        here = {(r.page, r.system) for r in part}
        miss = [k for k in sorted(by_sys) if k not in here]
        if miss:
            held_places[pi] = miss
    systems: Dict[str, Any] = {}
    for k in sorted(by_sys):
        why: "collections.Counter[str]" = collections.Counter()
        for r in by_sys[k]:
            sv = rec.verdict(Q.SLOT_INDEX, r.key)
            why["no_slot_verdict" if sv is None else "%s:%s" % (sv.get("outcome"), sv.get("reason"))] += 1
        marked = [pi for pi in sorted(held_places) if k in held_places[pi]]
        systems["%d/%d" % k] = {
            "staves_held": [r.staff for r in sorted(by_sys[k], key=lambda r: r.staff)],
            "staves_on_system": int(staves_on[k]),
            "every_staff_held": len(by_sys[k]) == staves_on[k],
            "why": dict(why),
            "notes_held": int((notes_dropped_by_system.get(k) or {}).get("staff_not_identified", 0)),
            "parts_marked_unread": ["P%d" % (pi + 1) for pi in marked],
        }
    rec.__dict__["_held_out_marked_runs"] = held
    if _FILED is not None:      # ROADMAP 2.656 r2: a staff the join held out; its bars are written red (unread) in the part that lacks it
        for _hr in held:
            _FILED.staff(_hr.page, _hr.system, _hr.staff, "the join held this staff out: its bars are written red (unread), its notes into no part")
    return {
        "flag": HELD_OUT_IS_MARKED_ENV,
        "systems": systems,
        # a held system no part could carry a mark for (every part has its own staff there): counted here, and nowhere visible
        "systems_no_part_marked": sorted(s for s, v in systems.items() if not v["parts_marked_unread"]),
        "held_places": {str(pi): ["%d/%d" % k for k in v] for pi, v in held_places.items()},
    }


def _number_line_held_runs(rec: Record) -> List["StaffRun"]:
    """The held-out staves that vote a system's length on the number line (`_document_bar_offsets`' `held_runs`): 2.527's and 2.551's,
    each staff once. Empty with both flags off."""
    out: Dict[str, StaffRun] = {}
    for r in list(rec.__dict__.get("_first_lineup_held_runs") or ()) + list(rec.__dict__.get("_held_out_marked_runs") or ()):
        out.setdefault(r.key, r)
    return [out[k] for k in sorted(out)]


def _held_places_by_part(provenance: Dict[str, Any]) -> Dict[int, set]:
    """Per part index, the systems where the join held a staff out and this part has none of its own -- written UNREAD, never
    tacet. 2.527's first-lineup places and 2.551's together (each empty when its flag is off). Read by both exporters."""
    out: Dict[int, set] = collections.defaultdict(set)
    for src in ((provenance.get("first_lineup") or {}).get("held_places") or {},
                (provenance.get("held_out_marked") or {}).get("held_places") or {}):
        for i, ks in src.items():
            out[int(i)] |= {tuple(int(x) for x in k.split("/")) for k in ks}
    return dict(out)


def _first_lineup_join(rec: Record, runs: Dict[str, "StaffRun"]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.527. STAGED EXPORT. Where the record's join is the ORDINAL one (`adjudicate_part_partition`: `ordinal`, or
    `deduced_anchor` because the slots are the positions) and the systems print DIFFERENT numbers of staves, the file used to fall
    to one part per staff per system (Mozart 40, Baerenreiter: names printed on page 0 only, one system with a staff not found, 395
    parts for 9). With the flag on, the join is made system by system by `identity.first_lineup_plan` from what the record already
    decided per staff -- the decided `Q.SLOT_INDEX`, the own `Q.INSTRUMENT`, the clef READ off its mark (`scored`, never an inferred
    or prior-only clef) and the `Q.STAFF_GROUP` bracket block. None (today's behaviour) with the flag off, where the record's join is
    the slot join, where the counts agree, or where there is no lineup. Reads; decides nothing the plan does not."""
    if not join_by_first_lineup_enabled():
        return None
    part = rec.value(Q.PART_PARTITION, "document") or {}
    if part.get("join") == "slot":
        return None
    by_system: Dict[Tuple[int, int], List[StaffRun]] = collections.defaultdict(list)
    for r in runs.values():
        by_system[(r.page, r.system)].append(r)
    if len({len(v) for v in by_system.values()}) < 2:
        return None
    from .adjudicators.identity import first_lineup_plan

    def staff_row(r: StaffRun) -> Dict[str, Any]:
        sv = rec.verdict(Q.SLOT_INDEX, r.key)
        slot = sv["value"] if sv and sv["outcome"] == "decided" and isinstance(sv["value"], int) else None
        iv = rec.value(Q.INSTRUMENT, r.key)
        cv = rec.verdict(Q.CLEF, r.key)
        clef = (cv["value"] if cv and cv["outcome"] == "decided" and cv.get("reason") == "scored"
                and not (cv.get("detail") or {}).get("inferred") else None)
        g = rec.value(Q.STAFF_GROUP, r.key)
        return {"slot": slot, "slot_reason": sv.get("reason") if sv else None,
                "name": iv.get("name") if isinstance(iv, dict) else None,
                "clef": clef if isinstance(clef, str) else None, "group": g if isinstance(g, int) else None}

    systems = []
    for key in sorted(by_system):
        staves = sorted(by_system[key], key=lambda r: r.staff)
        if [r.staff for r in staves] != list(range(len(staves))):
            return None             # a gap in the staff numbering: the record's own subjects disagree; nothing to join on
        systems.append((key, [staff_row(r) for r in staves]))
    return first_lineup_plan(systems)


def build(rec: Record) -> Tuple[List[List[StaffRun]], Dict[str, Any],
                               Dict[str, int], Dict[str, int]]:
    """The staged record -> parts, each a list of staff-runs in reading order.

    ⚠️ A PART IS THE SAME STAFF ON EVERY SYSTEM, and `part_partition` is the
    decision that says so. The legacy exporter re-derives this in
    `_stitch_slots` and REFUSES when systems disagree about staff count,
    because joining by position would graft one instrument's music onto
    another; here the refusal already happened, upstream, with its reasons
    recorded — `join: "ordinal"` when the counts agree, `deduced_anchor` when
    the slots were excluded as circular. This function consumes the verdict
    and adds no join of its own.
    """
    runs: Dict[str, StaffRun] = {}
    for v in rec.verdicts_of(Q.MEASURE_PARTITION):
        s = _parse_subject(v["subject"])
        key = v["subject"]
        run = runs.setdefault(key, StaffRun(
            key=key, page=s["page"] or 0, system=s["system"] or 0,
            staff=s["staff"] or 0))
        run.n_measures = int(v["value"]) if v["outcome"] == "decided" else 0
        run.n_measures_decided = v["outcome"] == "decided"

    for key, run in runs.items():
        run.clef = rec.value(Q.CLEF, key)
        run.clef_unseen = clef_unseen(rec, key)
        run.clef_from_bar = _clef_changes_by_bar(rec, key)
        run.clef_mid_bar = _clef_mid_bars(rec, key)          # ROADMAP 2.593 r7
        ks = rec.value(Q.KEY_SIGNATURE, key)
        run.fifths = int(ks) if isinstance(ks, int) else None
        run.key_from_bar, run.key_mark_from_bar = _key_changes_by_bar(rec, run)
        run.key_filled = key_filled(rec, key)
        if part_transposition_enabled():
            run.transposition, run.transposition_mark = part_transposition_of(rec, key)    # ROADMAP 2.671 (unset: never read)
        run.meter = rec.value(Q.METER, f"system/{run.page}/{run.system}")
        name = rec.value(Q.PART_NAME, key)
        run.name = name if isinstance(name, str) else None
        # ⚠️ `obs`, NOT `value`. Both are MEASUREMENTS -- a staff's lines and
        # its spacing come off the raster in GATHER and no decision adjudicates
        # them -- so `rec.value`, which reads VERDICTS, returns None for both.
        # It did, silently, and the merge then saw a spacing of 0 and refused
        # every bar: a rule that needs a unit, handed no unit, correctly
        # declining to guess. The tests caught it; nothing in the shape of the
        # output would have.
        sp_rows = rec.obs(Q.STAFF_SPACING, key)
        sp = sp_rows[-1]["value"] if sp_rows else None
        run.spacing = float(sp) if isinstance(sp, (int, float)) else None
        line_rows = rec.obs(Q.STAFF_LINES, key)
        lines = line_rows[-1]["value"] if line_rows else None
        # ⚠️ `min`, not `lines[0]`. The five y positions are a MEASUREMENT and
        # nothing in `Q.STAFF_LINES`'s contract promises they arrive sorted;
        # asking for the smallest says what "the top line" means.
        if isinstance(lines, (list, tuple)) and lines:
            try:
                run.top_line = min(float(y) for y in lines)
            except (TypeError, ValueError):
                run.top_line = None

    # ⚠️ INDEXED ONCE, not re-scanned per staff. `obs_of` is a linear filter
    # over every observation on the record, so asking it inside the loop above
    # makes this quadratic in a page's detections -- ~10,500 of them on three
    # scanned pages.
    for o in rec.obs_of(Q.CELL_BOX):
        cs = _parse_subject(o["subject"])
        if cs["cell"] is None:
            continue
        run = runs.get(_staff_key(cs["page"] or 0, cs["system"] or 0,
                                  cs["staff"] or 0))
        box = o["value"]
        if (run is not None and isinstance(box, (list, tuple))
                and len(box) == 4):
            run.cell_boxes[cs["cell"]] = [float(v) for v in box]

    # ⚠️ PER-SYSTEM AS WELL AS PER-REASON, because the cleanup artefact asks
    # its question one PRINTED SYSTEM at a time and used to re-derive these
    # refusals itself. See `_place_notes._drop`.
    notes_dropped_by_system: Dict[Tuple[int, int], Any] = {}
    # ⚠️⚠️ COMPUTED HERE, BEFORE PLACEMENT, AND ONCE. `build` places notes
    # before it joins parts, so the hold-out set cannot be a by-product of the
    # join loop below -- and deriving it twice is the duplicated-rule fault
    # this file spent 2026-09-17 removing four copies of. The join loop
    # CONSUMES this set rather than re-asking.
    held_out_runs: set = set()
    if (rec.value(Q.PART_PARTITION, "document") or {}).get("join") \
            == "slot":
        for _k in runs:
            if not isinstance(rec.value(Q.SLOT_INDEX, _k), int):
                held_out_runs.add(_k)
    # ROADMAP 2.527 (flag OFF: None, nothing below changes): the join the record refused for want of equal counts, made system by system.
    lineup_plan = _first_lineup_join(rec, runs)
    if lineup_plan is not None:
        held_out_runs.update(_staff_key(p, s, i) for (p, s), i in lineup_plan["held"])
        # the held staves still say how many bars their system prints: the number line keeps a wholly held-out system
        rec.__dict__["_first_lineup_held_runs"] = [runs[k] for k in sorted(held_out_runs) if k in runs]
        if _FILED is not None:      # ROADMAP 2.656 r2
            for _hr in rec.__dict__["_first_lineup_held_runs"]:
                _FILED.staff(_hr.page, _hr.system, _hr.staff, "held out by the first-lineup join: its bars are written red (unread)")
    relocated_out: Dict[str, int] = {}
    divisi_out: Dict[str, int] = {}
    reinstated_out: Dict[str, Dict[str, int]] = {"seen": {},
                                                 "dropped_after": {}}
    fates: Dict[str, str] = {}
    _connect_unnamed_staff_kind(rec, runs)     # ROADMAP 2.521 (flag OFF: sets nothing)
    dropped = _place_notes(rec, runs, by_system=notes_dropped_by_system,
                           held_out=held_out_runs, relocated=relocated_out,
                           fates=fates, divisi=divisi_out,
                           reinstated=reinstated_out)
    if partial_bars_mode() != "off":
        _attach_unplaced(rec, runs, fates)
    if wind_notes_together_are_voices_enabled():
        _decide_wind_voice_bars(rec, runs, divisi_out)       # ROADMAP 2.519: AFTER `_attach_unplaced` (a refused glyph stops the voices being placed in time)
    if _FILED is not None:          # ROADMAP 2.656 r2: the placer's own word for every head and rest box it walked
        for _fs, _fr in fates.items():
            _file(_fs, _ME.PLACED if _fr in ("written", "written_relocated") else _ME.REFUSED, _fr, "_place_notes")
    rec.__dict__["_dropped_heads_filed"] = _file_dropped_heads(rec, runs, fates)     # ROADMAP 2.333: files nothing while the flag is off
    if _snw.enabled():
        rec.__dict__["_snw_fates"] = dict(fates)       # ROADMAP 2.640 (LANDED ON 2026-12-24): the rests' fates, read after the wedges are placed
    rec.__dict__["_place_refused"] = _RBR.refused_fates(fates)     # ROADMAP 2.464: the boxes placement did not write, for the red-bar reasons (read only)
    # ⚠️ AN EQUALITY, and it is not decoration: it is the only thing that
    # catches a refusal added later at one call site and not the other, which
    # is precisely how the arm's copy went stale in the first place.
    _by_sys_total = sum(sum(c.values())
                        for c in notes_dropped_by_system.values())
    if _by_sys_total != sum(dropped.values()):
        raise Unbalanced(
            "notes refused per system (%d) do not sum to the per-reason total "
            "(%d) -- a refusal reaches one counter and not the other"
            % (_by_sys_total, sum(dropped.values())))
    _file_signs(rec, runs)          # ROADMAP 2.656 r2 (files only)
    _place_directions(rec, runs)
    # ⚠️⚠️ THE ARC SHORTFALL IS KEPT APART FROM `dropped`, AND THIS IS NOT
    # TIDINESS. `dropped` feeds `notes_not_written`, which feeds the ACCOUNTING
    # CONTROL: every notehead and rest in the log is either written or counted
    # here, and the two must sum to the log's own rows exactly. Folding arc
    # drops into it would inflate that total by symbols the control does not
    # count on the other side, so `to_musicxml` would raise `Unbalanced` for a
    # reason that has nothing to do with notes -- a control reporting a defect
    # it was not built to see, which is worse than one that stays silent.
    arcs_dropped = collections.Counter(_place_arcs(rec, runs))
    # ⚠️ AFTER `_place_notes`, because a mark hangs on a notehead that has
    # already reached a cell -- and reported in its OWN bucket for the same
    # reason the arcs are: an articulation is not a note, and folding it into
    # `dropped` would make the note balance raise on a different family.
    artics_dropped = _place_articulations(rec, runs)
    # ⚠️ ROADMAP 2.12c, AND ITS OWN BUCKET FOR THE SAME REASON: `Q.AUG_DOT`
    # is not `Q.ARTICULATION_MARK`, so folding it into `artics_dropped` would
    # make `articulation_balance` raise about a population it never counted.
    # See `_place_dot_role_marks` and `_merged_articulations`.
    dot_role_report = _place_dot_role_marks(rec, runs)
    # ⚠️ ITS OWN BUCKET, for the same reason the arcs and articulations have
    # one: a fermata is not a note, and folding its shortfall into `dropped`
    # would make the note-accounting control raise about a different family.
    fermatas_dropped = _place_fermatas(rec, runs)
    ornaments_dropped = _place_ornaments(rec, runs)
    slash_tremolos = _place_slash_tremolos(rec, runs)          # ROADMAP 2.458 (flag OFF: nothing placed, the file is as before)

    # ── the join ────────────────────────────────────────────────────────────
    join = rec.value(Q.PART_PARTITION, "document") or {}
    systems = sorted({(r.page, r.system) for r in runs.values()})
    by_system: Dict[Tuple[int, int], List[StaffRun]] = collections.defaultdict(list)
    for run in runs.values():
        by_system[(run.page, run.system)].append(run)
    for group in by_system.values():
        group.sort(key=lambda r: r.staff)

    counts = {len(by_system[s]) for s in systems}
    kind = join.get("join")
    ordinal_ok = kind == "ordinal" and len(counts) == 1

    parts: List[List[StaffRun]] = []
    # ⚠️⚠️ THE PARTS WE COULD NOT NAME. A part built from a run with no
    # `Q.SLOT_INDEX` is a staff the join REFUSED to identify, not an
    # instrument. The distinction is invisible in the finished `<part>` list
    # and is load-bearing for the tacet padding: padding a fragment asserts
    # *"this instrument is silent on that system"* when what we actually know
    # is *"we could not identify this staff"* -- a fallback converting CANNOT
    # TELL into a definite answer, which this file forbids at four other
    # sites. Measured on Litolff Beethoven 5 pp.1-4: 30 of 37 parts are on
    # exactly ONE system, and padding them wrote 2,924 empty bars and put 25
    # blank staves under every printed system of the artefact a human then
    # could not count.
    unidentified: set = set()
    provenance_extra: Dict[str, Any] = {}
    used = kind
    if ordinal_ok and systems:
        width = len(by_system[systems[0]])
        for i in range(width):
            parts.append([by_system[s][i] for s in systems])
    elif kind == "slot":
        # ⚠️ THE SLOT JOIN IS THE VERDICT'S, AND HONOURING IT IS THE WHOLE
        # POINT OF READING A RECORD. `adjudicate_part_partition` reaches this
        # branch only where the ordinal join REFUSED — systems printing
        # different staff counts — and only where the slot verdicts survived
        # the circularity filter; where they were excluded as a deduced
        # identity it returns `deduced_anchor` instead and this exporter takes
        # the fragment path below.
        #
        # ⚠️ AND THE VERDICT IS KNOWN TO BE WRONG ON 3 OF 27 STAVES ON THE
        # ONE PAGE IT IS MEASURED ON. `adjudicate_part_partition`'s own
        # docstring records it: the slot join fails to continue "4 Hörner in
        # Es" across a tacet break and grafts the tacet "2 Trompeten in C"
        # slot onto the horn. That is not a reason for the EXPORTER to
        # second-guess it — an exporter that overrides a decision it does not
        # like is how a measured judgement goes missing — it is a reason the
        # provenance block says which join was used, so a reader of the FILE
        # can find out without reading this code.
        by_slot: Dict[int, List[StaffRun]] = collections.defaultdict(list)
        stranded = 0
        # ⚠️⚠️ ROADMAP 2.1b. One entry per condensed staff DOUBLED, never per
        # note -- `to_musicxml`'s `Unbalanced` control counts the individual
        # notes under `notes_doubled_to_condensed_slot`; this is the human
        # -readable side of the same fact, kept in `provenance` so a reader
        # of the FILE's report finds it without reading this code.
        condensed_doubling: List[Dict[str, Any]] = []
        for s in systems:
            for run in by_system[s]:
                slot_v = rec.verdict(Q.SLOT_INDEX, run.key)
                slot = slot_v["value"] if slot_v and slot_v["outcome"] == "decided" else None
                if not isinstance(slot, int):
                    stranded += 1
                    if run.key in held_out_runs:
                        # ⚠️ NO PART. The staff is held out and its music
                        # counted, rather than asserted to be an instrument
                        # of its own (roadmap 0.2b promoted this default-on
                        # behaviour; formerly `OMR_HOLD_OUT_UNIDENTIFIED`).
                        held_out_runs.add(run.key)
                        continue
                    # ⚠️⚠️ THE `fragments` FALLBACK, where nothing is named
                    # and `held_out_runs` is never populated (see its
                    # definition above): the part is emitted, and the tacet
                    # padding must still not write silence for it on systems
                    # it is absent from.
                    unidentified.add(len(parts))
                    parts.append([run])
                    continue
                by_slot[slot].append(run)
                # ⚠️ `condensed_with_slot` IS `collapse_slot_index_to_
                # family_block`'s OWN DETAIL (`inferences.py`), read here and
                # nowhere earlier -- this is the ONE place a Cello-slot
                # placement is turned into a SECOND part, and it is EXPORT's
                # act, not INFER's: the record still holds this staff's music
                # once. A staff placed WITHOUT the detail (named normally, or
                # printed apart from its neighbour) is untouched.
                cwslot = (slot_v.get("detail") or {}).get("condensed_with_slot")
                if isinstance(cwslot, int):
                    by_slot[cwslot].append(_condensed_double(run))
                    condensed_doubling.append({
                        "condensed_from": run.key,
                        "cello_slot": slot,
                        "contrabass_slot": cwslot,
                    })
        for slot in sorted(by_slot):
            parts.append(by_slot[slot])
        provenance_extra = {"slots": sorted(by_slot), "stranded": stranded,
                            "condensed_doubling": condensed_doubling}
    elif lineup_plan is not None:
        # ROADMAP 2.527: one part per slot of the first page's lineup, each system joined by `identity.first_lineup_plan`; a staff it
        # held out is in `held_out_runs` (its notes counted `staff_not_identified`), and its part writes that system's bars UNREAD.
        used = "first_lineup"
        slot_runs: Dict[int, List[StaffRun]] = collections.defaultdict(list)
        for s in systems:
            for run in by_system[s]:
                slot = lineup_plan["slot_of"].get((s, run.staff))
                if slot is not None:
                    slot_runs[slot].append(run)
        held_places: Dict[int, List[str]] = {}
        for slot in range(lineup_plan["lineup"]["size"]):
            if not slot_runs.get(slot):
                continue
            here = {(r.page, r.system) for r in slot_runs[slot]}
            held_places[len(parts)] = ["%d/%d" % k for k in systems if k not in here]
            parts.append(slot_runs[slot])
        sysrows = lineup_plan["systems"]
        provenance_extra = {"first_lineup": {
            "lineup": lineup_plan["lineup"],
            "systems_joined_full": sum(1 for v in sysrows.values() if v["how"] == "full"),
            "systems_joined_one_staff_left_out": {"%d/%d" % k: v for k, v in sysrows.items() if v["how"] == "one_staff_left_out"},
            "systems_held_out": {"%d/%d" % k: v for k, v in sysrows.items() if v["how"] == "held_out"},
            "staves_held_out_on_full_systems": {"%d/%d/%d" % (k[0], k[1], i): why for k, v in sysrows.items()
                                                if v["how"] == "full" for i, why in v["held_staves"].items()},
            "held_places": {str(i): v for i, v in held_places.items() if v}}}
    else:
        # ⚠️ THE FRAGMENT FALLBACK IS THE LEGACY BEHAVIOUR AND IS KEPT.
        # One part per system-staff. It pairs with nothing in a reference and
        # scores badly, and it is still right: the alternative is grafting.
        used = "fragments"
        for s in systems:
            for run in by_system[s]:
                # ⚠️ EVERY part on this path is an unidentified staff, by the
                # definition of the fallback: the join refused, so no part
                # here is known to be an instrument that is merely silent
                # elsewhere.
                unidentified.add(len(parts))
                parts.append([run])

    provenance = {
        # ⚠️ THE PART INDICES WE COULD NOT NAME, carried so the tacet padding
        # can decline them. It is on `provenance` rather than a new return
        # value because a reader of the FILE's coverage report should be able
        # to see which parts are fragments without reading this code.
        "unidentified_parts": sorted(unidentified),
        "held_out_staves": len(held_out_runs),
        "relocated_at_export": int(relocated_out.get("heads", 0)),
        # ROADMAP 2.99: rests read off unboxed ink and placed in a bar. They
        # are in no `notehead_class`/`rest` row, so the accounting equality
        # adds them to its left-hand side BY NAME.
        "unboxed_rests_placed": int(relocated_out.get("unboxed_rests", 0)),
        "divisi_at_export": dict(divisi_out),
        "refusals_reinstated": _reinstated_ledger(reinstated_out),
        "marks_census": marks_census(rec, fates),
        "join_decided": kind,
        "join_used": used,
        "join_reason": (rec.verdict(Q.PART_PARTITION, "document") or {}).get("reason"),
        "systems": [f"{p}/{s}" for p, s in systems],
        "staves_per_system": sorted(counts),
        "parts": len(parts),
        "fragmented": used == "fragments",
        **provenance_extra,
        **({"slash_tremolos": slash_tremolos} if slash_tremolos else {}),       # ROADMAP 2.458 (absent with the flag OFF)
    }
    # ROADMAP 2.551 (flag turned off: None, the key is absent and nothing below changes): the held-out staves' systems, marked unread
    held_marked = _held_out_marked(rec, runs, parts, unidentified, notes_dropped_by_system)
    if held_marked is not None:
        provenance["held_out_marked"] = held_marked
    # ⚠️ ITS OWN SLOT, not folded into `arcs_dropped`. Two families' drops in
    # one counter is the shape `_claims` was made longest-prefix-wins to
    # prevent: a hairpin claimed by both `dynamic` and `wedge` was counted
    # twice, and a reader cannot unpick one number into two afterwards.
    return (parts, provenance, dropped, arcs_dropped, artics_dropped,
            fermatas_dropped, ornaments_dropped, notes_dropped_by_system,
            dot_role_report)


#: The alterations `respell_accidental` can write, and what each does to a
#: pitch STRING. ⚠️ Derived-checked against the legacy parser rather than
#: restated: `_legacy._parse_pitch` accepts `#`/`b` runs and
#: `_legacy._mxl_pitch_block` maps them to `<alter>`, so a spelling this table
#: invents that the parser cannot read would silently produce a note with no
#: `<pitch>` block at all. `test_sounding_pitch.py` asserts the round trip.
#:
#: ⚠️ THE DOUBLES ARRIVED WITH ROADMAP 2.7 AND ARE NOT DECORATION.
#: `respell_accidental` can never write one -- a key signature alters by a
#: single semitone -- but `apply_printed_accidental` can, because the detector
#: spells `accidentalDoubleSharp` and `accidentalDoubleFlat` and the page
#: prints them (85 and 3 on the Litolff movement, 378 and 28 on the
#: Breitkopf one). `_legacy._parse_pitch` accepts a RUN of `#`/`b` and
#: `_mxl_pitch_block` maps `##`/`bb` to `<alter>2`/`-2`, so the spelling below
#: is the one the parser already reads. ⚠️ `natural` is deliberately ABSENT:
#: a natural is `<alter>0</alter>`, i.e. the BARE letter, so it must fall
#: through this table unchanged and must not be counted as an alteration.
_ALTERATION_SPELLING: Dict[str, str] = {"#": "#", "b": "b",
                                        "##": "##", "bb": "bb"}


def _sounding_pitch(pitch: str, alteration: str) -> str:
    """Fold a key-derived alteration into a pitch string: `E4` + `b` -> `Eb4`.

    ⚠️ WHY A STRING AND NOT AN `<alter>` ARGUMENT. `_legacy._mxl_note` takes
    ONE pitch and derives `<alter>` inside `_mxl_pitch_block` by parsing it,
    which is also how the legacy path has always carried an alteration. Adding
    a second, parallel channel would give the two paths different spellings of
    one fact and leave nothing forcing them to agree.

    ⚠️ IT REFUSES RATHER THAN GUESSES. `_pitch_from_position` -- the only
    producer of `Q.PITCH` -- returns a BARE letter+octave, so a pitch that
    already carries an accidental is not a pitch this function has ever been
    handed, and doubling one (`Eb4` + `b` -> `Ebb4`) would quietly lower a
    note a whole tone. An unparseable pitch, an unknown alteration, or a pitch
    that is already altered is returned UNCHANGED: the caller then writes the
    note it read, which is wrong in the way it was already wrong rather than
    wrong in a new way this function invented.
    """
    spelled = _ALTERATION_SPELLING.get(alteration)
    if spelled is None:
        return pitch
    parsed = _legacy._parse_pitch(pitch)
    if parsed is None:
        return pitch
    letter, existing, octave = parsed
    if existing:
        # Already altered -- an inline accidental would have to come from a
        # reader that does not exist yet. Leave it alone rather than stack.
        return pitch
    return f"{letter}{spelled}{octave}"


#: ROADMAP 2.687 round 4 change 3: the detection key of a head whose `Q.HEAD_STEM` is narrowed to one stem ({stem, reason}), and the GUESSED rule word
#: it is written under when it joins its chord.
NARROWED_STEM_KEY = "narrowed_to_one_stem"
NARROWED_STEM_RULE = "head_on_its_chord_mates_stem"


def _join_narrowed_heads_to_their_stem(runs: Dict[str, Any]) -> int:
    """ROADMAP 2.687 round 4, change 3 (`OMR_HEAD_STEM_FROM_THE_NOTE_STEM`, built OFF). A head whose stem is only NARROWED to one stem -- the stem
    meets it by a weaker sign than a full touch, or stands beside a sign's leg that was set aside -- is written in the chord of the heads DECIDED on
    that same stem, GUESSED (blue), carrying the stem as its one candidate.  Never where no chord-mate is decided on that stem (then the head keeps
    no stem, as before: held, never guessed into a chord nobody read); never a head that two stems touch; never a DECIDED head moved.  The head's
    own value is untouched: the chord's value rules (2.375) judge it beside its mates as any head on the stem.  Returns the heads joined."""
    from . import note_stems as _NS_
    if not _NS_.join_enabled():
        return 0
    n = 0
    for run in runs.values():
        for cell in run.cells.values():
            decided = {d.get("stem_id") for d in cell.detections if d.get("stem_id")}
            for d in cell.detections:
                ns = d.get(NARROWED_STEM_KEY)
                if not ns or d.get("stem_id") or ns["stem"] not in decided:
                    continue
                d["stem_id"] = ns["stem"]
                _add_guess(d, {"stage": "EXPORT", "rule": NARROWED_STEM_RULE, "quantity": Q.HEAD_STEM,
                               "candidates": [{"value": ns["stem"], "support": 1.0}], "chosen": {"stem": ns["stem"]}, "why": ns["reason"]},
                           NARROWED_STEM_RULE)
                n += 1
    return n


def _stem_facts_of(rec: Record, sub: str) -> Dict[str, Any]:
    """ROADMAP 2.90. A head's DECIDED stem direction and stem identity, for
    `voicing.group_chords_in_measure`'s divisi guard (STAGED export only).

    ⚠️ DECIDED ONLY. `stem_direction` is `"up"`/`"down"` where
    `Q.STEM_DIRECTION` is decided, else `None`; `stem_id` is the canonical
    `Q.STEM` row id of `Q.HEAD_STEM` where that is decided, else `None`.
    A narrowed or abstained verdict is "cannot tell", and `None` is how the
    guard hears it (unknown never blocks a merge).
    """
    out: Dict[str, Any] = {"stem_direction": None, "stem_id": None}
    if sub in _page_own_heads(rec) or sub in _kept_by_ledger_ink_heads(rec):
        # ROADMAP 2.603 r3: its arcs are written blue (`_with_found_head_arcs`). ROADMAP 2.604 r2: the one rule for a head GUESSED TO EXIST --
        # a stem-end head kept by its printed ledger ink is one too (its existence a guess, written blue), so every tie and slur on its note is
        # a guess, in MusicXML and LilyPond alike (the same carrier)
        out[FOUND_BY_THE_PAGE] = True
    mate = _found_head_stem_mates(rec).get(sub)
    if mate:
        out[FOUND_STEM_MATE] = mate          # ROADMAP 2.603 r3: a found head a second from this read head, on the stem whose ink both touch
    d = rec.verdict(Q.STEM_DIRECTION, sub)
    if d and d.get("outcome") == "decided" and d.get("value") in ("up", "down"):
        out["stem_direction"] = d["value"]
        # ROADMAP 2.314 r5: the direction as READ, kept apart from `stem_direction` (which 2.90's `_settle_divisi_pairs` may take off a
        # bar) so the two-stems rule can still tell "both stems point the same way" (never two players) from "cannot tell"
        out["stem_direction_read"] = d["value"]
    h = rec.verdict(Q.HEAD_STEM, sub)
    if h and h.get("outcome") == "decided" and h.get("value"):
        from . import note_stems as _NS_
        dd = d if d and d.get("outcome") == "decided" else {}
        out["stem_id"] = _NS_.stem_name_of(str(h["value"]), dd.get("reason"), dd.get("value"))      # ROADMAP 2.687 r5: two stems in one line
    elif h and _NSTEMS.join_enabled():
        # ROADMAP 2.687 round 4 change 3: a head narrowed to ONE stem (it meets the stem by a weaker sign, or beside a sign's leg) carries that one
        # stem; `_join_narrowed_heads_to_their_stem` writes it into its chord, GUESSED, only where a chord-mate is DECIDED on that stem.  The
        # record keeps a single survivor as an abstention (`adjudicate.run`: "a single survivor is not a narrowing"), so the one stem is the
        # ruling's own `detail.stem` (the cell row the head's ink join named) -- never a stem the ruling did not name (`note_stems.one_narrowed_stem`,
        # the one reading INFER's `head_takes_its_chord_mates_stem_value` makes too).
        one = _NSTEMS.one_narrowed_stem(h.get("outcome"), h.get("reason"),
                                        [c.get("value") for c in (h.get("candidates") or ()) if isinstance(c, dict)], h.get("detail"))
        if one:
            out[NARROWED_STEM_KEY] = {"stem": one, "reason": h.get("reason")}
    if second_touching_one_stem_one_beat_enabled():
        # ROADMAP 2.581: every stem the stem reader found touching this head -- its decided stem, or each candidate of a narrowed
        # `Q.HEAD_STEM` (two stems touch it). Read by `_join_seconds_touching_one_stem` only.
        touched: Tuple[str, ...] = ()
        if h and h.get("outcome") == "decided" and h.get("value"):
            touched = (str(h["value"]),)
        elif h and h.get("outcome") == "narrowed":
            touched = tuple(sorted(str(c.get("value")) for c in (h.get("candidates") or ()) if isinstance(c, dict) and c.get("value")))
        out[STEMS_TOUCHED] = touched
    from . import second_on_one_stem as _S1
    if _S1.enabled():
        # ROADMAP 2.625: the one-stem second this head is a head of, read along the stem's ink (`Q.HALF_NOTE_HEAD_PLACE`), and whether it is
        # the LOWER head (by the walk's steps, never the box): read by `_group_chords`, `_wind_columns` and `_wind_lower_events` only
        sec = _ink_seconds_of(rec).get(sub)
        if sec is not None:
            out[_S1.INK_SECOND] = sec[0]
            out[INK_SECOND_LOWER] = sec[1]
    # ROADMAP 2.306 / 2.78 (`OMR_STRING_STOPS_OWN_VALUE`): ADJUDICATE found this head on a STRING staff's stem whose heads each READ their own
    # length; "read" or "dot_not_seen" (written GUESSED), read by `_chords_whose_value_would_be_voted` and `_order_string_stops`
    sv = rec.verdict(Q.STEM_VALUE, sub)
    if sv and sv.get("outcome") == "decided" and sv.get("reason") == "string_stop_own_value":
        d = sv.get("detail") or {}
        out["string_stop"] = {"status": (d.get("status") or {}).get(sub), "candidates": d.get("candidates"),
                              "family_source": (d.get("family") or {}).get("source")}
    return out


#: ROADMAP 2.230 m1 (flag `OMR_FOUND_WHOLE_REST`, default ON since 2026-10-29; `0/false/no/off` or empty disables).
FOUND_WHOLE_REST_ENV = "OMR_FOUND_WHOLE_REST"
FOUND_WHOLE_REST_RULE = "empty_bar_whole_rest_found"


#: ROADMAP 2.230 m2 (flag `OMR_WHOLE_REST_PLAIN`, default ON since 2026-10-29; effective only with `OMR_FOUND_WHOLE_REST` / `OMR_WHOLE_REST_HANGS`, each for
#: its own rest): the found-by-search rest and the ink-rescued restWhole are written READ (plain), not GUESSED (Sean 2026-10-29 "close to
#: landing without blue"), UNLESS the bar holds any other head or rest box (detected, kept or refused): that is the confusion case and
#: stays blue.
WHOLE_REST_PLAIN_ENV = "OMR_WHOLE_REST_PLAIN"


def whole_rest_plain_enabled() -> bool:
    return os.environ.get(WHOLE_REST_PLAIN_ENV, "1").strip().lower() not in ("0", "false", "no", "off", "")


def _bar_has_other_head_or_rest_box(rec: "Record", sub: str) -> bool:
    """True when a detector box of a head or rest class other than `sub` stands in `sub`'s bar (page, system, staff, cell)."""
    idx = rec.__dict__.get("_head_rest_boxes_by_bar")
    if idx is None:
        idx = {}
        for o in rec.obs_of(Q.GLYPH_BOX):
            val = o.get("value")
            lc = str(val[0] if isinstance(val, (list, tuple)) and val else "").lower()
            if lc.startswith("notehead") or lc.startswith("rest"):
                s = _parse_subject(o["subject"])
                idx.setdefault((s["page"], s["system"], s["staff"], s["cell"]), set()).add(o["subject"])
        rec.__dict__["_head_rest_boxes_by_bar"] = idx
    s = _parse_subject(sub)
    return bool(idx.get((s["page"], s["system"], s["staff"], s["cell"]), set()) - {sub})


#: ROADMAP 2.270 (flag `OMR_WHOLE_REST_FROM_INK`, default ON since 2026-11-05; == rhythm.WHOLE_REST_FROM_INK_ENV).
WHOLE_REST_FROM_INK_ENV = "OMR_WHOLE_REST_FROM_INK"
WHOLE_REST_FROM_INK_RULE = "whole_rest_from_ink"


def whole_rest_from_ink_enabled() -> bool:
    # default ON since 2026-11-05 (ROADMAP 2.270 landed): deny-list -- off only for 0/false/no/off
    return os.environ.get(WHOLE_REST_FROM_INK_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _rest_twin_in_bar(rec: "Record", sub: str, o: Dict[str, Any]) -> bool:
    """ROADMAP 2.270: True when the detector ALSO boxed this ink as a rest (a `rest*` GLYPH_BOX in the same bar whose page box overlaps
    this one): the same mark twice, which the rest box already writes -- converting the head box too would put two rests in the bar
    (Litolff: 40 of 108 refused boxes are such twins; first run, +44 bars that no longer added up)."""
    idx = rec.__dict__.get("_rest_boxes_by_bar")
    if idx is None:
        idx = {}
        for r in rec.obs_of(Q.GLYPH_BOX):
            val = r.get("value")
            lc = str(val[0] if isinstance(val, (list, tuple)) and val else "").lower()
            if lc.startswith("rest"):
                p = _parse_subject(r["subject"])
                pb = _page_box_of(r)
                if pb:
                    idx.setdefault((p["page"], p["system"], p["staff"], p["cell"]), []).append(pb)
        rec.__dict__["_rest_boxes_by_bar"] = idx
    s = _parse_subject(sub)
    mine = _page_box_of(o)
    if not mine:
        return False
    for b in idx.get((s["page"], s["system"], s["staff"], s["cell"]), ()):
        if b[0] < mine[2] and mine[0] < b[2] and b[1] < mine[3] and mine[1] < b[3]:
            return True
    return False


def _whole_rest_ink_was_read(rec: "Record", sub: str) -> bool:
    """ROADMAP 2.270: the DECIDED whole-rest verdict says its ink was measured and passed (`detail.ink.ink_read`)."""
    v = rec.verdict(Q.NOTEHEAD_IS_A_WHOLE_REST, sub) or {}
    return bool(v.get("outcome") == "decided" and ((v.get("detail") or {}).get("ink") or {}).get("ink_read"))


def found_whole_rest_enabled() -> bool:
    return os.environ.get(FOUND_WHOLE_REST_ENV, "1").strip().lower() not in ("0", "false", "no", "off", "")


#: ROADMAP 2.315 (flag `OMR_WHOLE_REST_SEARCH_OWN_BAR`, default ON since the 2026-11-17 landing; == gather.WHOLE_REST_SEARCH_OWN_BAR_ENV). With it on the 2.52 search also looked in bars
#: whose cell holds boxes; a found rest is then written only where EVERY head/rest box in the bar is positively not this bar's own mark (owned by another
#: staff, a barline's / word's / clef's ink, a duplicate: `_NOT_A_GAP_REASONS`), never beside a refusal that may be a real note (rule 8).
WHOLE_REST_SEARCH_OWN_BAR_ENV = "OMR_WHOLE_REST_SEARCH_OWN_BAR"


def whole_rest_search_own_bar_enabled() -> bool:
    return os.environ.get(WHOLE_REST_SEARCH_OWN_BAR_ENV, "1").strip().lower() not in ("0", "false", "no", "off")


def _bar_head_rest_subjects(rec: "Record", sub: str) -> set:
    """The subjects of every head- or rest-classed detector box in `sub`'s bar (page, system, staff, cell)."""
    idx = rec.__dict__.get("_head_rest_boxes_by_bar")
    if idx is None:
        _bar_has_other_head_or_rest_box(rec, sub)
        idx = rec.__dict__["_head_rest_boxes_by_bar"]
    s = _parse_subject(sub)
    return set(idx.get((s["page"], s["system"], s["staff"], s["cell"]), set()))


#: ROADMAP 2.315 (Litolff p1 m51). A piece of a head cut off at the edge of the bar's cell, standing three spaces or more beyond this staff
#: with no ledger line between it and this staff, is the next staff's note (its own ledger line lies on the far side), not a mark of this bar.
#: Measured on Litolff (the lane's saved ON record): 181 refused `clipped_fragment` boxes in searched bars, every one 3.4 to 5.7 spaces beyond
#: the staff (none nearer); 168 have no ledger-line box beyond the staff in their bar, 13 have one and stay unread-making. Never within three spaces.
_CLIPPED_PIECE_OF_NEXT_STAFF_MIN_SP = 3.0


def _clipped_piece_of_the_next_staff(rec: "Record", box_sub: str, fate: Optional[str],
                                     fates: Tuple[str, ...] = ("not_a_notehead:clipped_fragment",)) -> bool:
    if fate not in fates:
        return False
    s = _parse_subject(box_sub)
    rows = rec.obs(Q.GLYPH_BOX, box_sub)
    pb = _page_box_of(rows[-1]) if rows else None
    lr = rec.obs(Q.STAFF_LINES, _staff_key(s["page"] or 0, s["system"] or 0, s["staff"] or 0))
    lines = lr[-1]["value"] if lr else None
    if not pb or not isinstance(lines, (list, tuple)) or len(lines) < 5:
        return False
    try:
        ys = sorted(float(y) for y in lines)
    except (TypeError, ValueError):
        return False
    sp = (ys[-1] - ys[0]) / 4.0
    if sp <= 0:
        return False
    below = pb[1] > ys[-1]
    above = pb[3] < ys[0]
    if not (below or above):
        return False
    gap = (pb[1] - ys[-1]) if below else (ys[0] - pb[3])
    if gap < _CLIPPED_PIECE_OF_NEXT_STAFF_MIN_SP * sp:
        return False
    idx = rec.__dict__.get("_ledger_boxes_by_bar")
    if idx is None:
        idx = {}
        for o in rec.obs_of(Q.GLYPH_BOX):
            val = o.get("value")
            if str(val[0] if isinstance(val, (list, tuple)) and val else "").lower().startswith("ledger"):
                p = _parse_subject(o["subject"])
                b = _page_box_of(o)
                if b:
                    idx.setdefault((p["page"], p["system"], p["staff"], p["cell"]), []).append(b)
        rec.__dict__["_ledger_boxes_by_bar"] = idx
    for lb in idx.get((s["page"], s["system"], s["staff"], s["cell"]), []):
        if (lb[1] > ys[-1] + 0.5 * sp) if below else (lb[3] < ys[0] - 0.5 * sp):
            return False
    return True


#: ROADMAP 2.445 (flag `OMR_FOUND_REST_PAST_REST_BOXES`, default ON, landed 2026-12-12). THE RULE, as a musician says it: a whole rest found in a bar that holds
#: no note is written even where the detector also boxed a rest there -- that rest box is the same block seen twice (its own length left
#: whole-or-half by its box), or the next staff's rest seen in the margin of the cut (refused as clipped at the cell's edge, three spaces or
#: more beyond this staff with no ledger line between, or as standing outside this staff). Sean 2026-11-17 (page-facts §1): two whole-rest
#: readings in one bar are one printed rest seen twice. NEVER: a head box, a rest box refused as a notehead's ink, a second rest of another
#: length, or a whole/half block that is not the found ink keeps the bar unread, as before. Cause (20261210-night, both whole movements):
#: of the whole rests the search found and ADJUDICATE decided that never reached the file (Litolff 15 bars, Brahms 16), every blocker but
#: two was such a rest box (Litolff 11 the rest's own block narrowed whole|half by its box on the page-wide lines; Brahms 11 clipped by the
#: crop, 5 outside its staff). ROADMAP 2.445 row.
FOUND_REST_PAST_REST_BOXES_ENV = "OMR_FOUND_REST_PAST_REST_BOXES"


def found_rest_past_rest_boxes_enabled() -> bool:
    return os.environ.get(FOUND_REST_PAST_REST_BOXES_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


#: the whole rest's own block, its length left whole-or-half by its box: the two lengths one filled block can be
_WHOLE_OR_HALF_BLOCK = ("restwhole", "resthalf")


def _rest_box_is_the_found_rest_or_the_next_staffs(rec: "Record", box_sub: str, fate: Optional[str],
                                                   found_page_box: Optional[Sequence[float]]) -> bool:
    """ROADMAP 2.445: True when a refused REST box in a bar where the search found a whole rest cannot be a mark the rest would hide.
    Only rest-classed boxes, only three fates: `not_a_rest:rest_outside_its_staff` (beyond the staff band farther than its kind ever goes);
    `not_a_rest:rest_clipped_by_crop` (cut at the cell's edge; tested as a clipped head piece is, by `_clipped_piece_of_the_next_staff`); and
    `rest_duration_narrowed` on a whole/half block whose box holds the found rest's ink (the same block, seen twice)."""
    rows = rec.obs(Q.GLYPH_BOX, box_sub)
    val = rows[-1].get("value") if rows else None
    cls = str(val[0] if isinstance(val, (list, tuple)) and val else "").lower()
    if not cls.startswith("rest"):
        return False
    if fate == "not_a_rest:rest_outside_its_staff":
        return True
    if fate == "not_a_rest:rest_clipped_by_crop":
        return _clipped_piece_of_the_next_staff(rec, box_sub, fate, fates=("not_a_rest:rest_clipped_by_crop",))
    if fate == "rest_duration_narrowed" and cls in _WHOLE_OR_HALF_BLOCK and found_page_box and len(found_page_box) == 4:
        pb = _page_box_of(rows[-1])
        if not pb:
            return False
        cx = (float(found_page_box[0]) + float(found_page_box[2])) / 2.0
        cy = (float(found_page_box[1]) + float(found_page_box[3])) / 2.0
        return pb[0] <= cx <= pb[2] and pb[1] <= cy <= pb[3]
    return False


#: ROADMAP 2.636 (flag `OMR_WHOLE_REST_ALONE_IN_ITS_BAR_IS_PLAIN`; LANDED ON 2026-12-24 (Sean 2026-12-14: land anything finished that meets the general criteria): default ON, a deny-list; 0/false/no/off turns it off). THE RULE, as a
#: musician says it (Sean 2026-12-24 *"Yes plain"*; the words after "when" are ours, page-facts section 1): a whole rest found standing alone in its
#: bar is written as read, not as a guess, when every other note in that strip of the page belongs to the staff above or below -- and we know whose
#: a note is only from its own ink: it stands on the other staff's lines (or in the space just outside them), or it hangs from it by its ledger lines
#: and its stem, or another mark's ink has claimed it. NEVER: a bar that holds a note or rest of this staff's own, read or unread (his whole-rest m2
#: tile 2, Brahms p12 m88, "no"); a note given to the other staff only because it stands nearer; a note placed by the middle of its box; a cut-off
#: scrap of a rest at the bar's edge (whose it is is not yet asked of him) -- each of those keeps the rest a guess (blue). Cause (ledger FINDINGS
#: 'Probe CA'): since 2.315 a found rest is written at all only when every other box in its bar is already named someone else's, so the 2.230 m2
#: blue test (`_bar_has_other_head_or_rest_box`, a bare count of boxes) kept 18 right rests on his pages blue and none wrong.
WHOLE_REST_ALONE_ENV = "OMR_WHOLE_REST_ALONE_IN_ITS_BAR_IS_PLAIN"
#: the reason word a found rest written plain under 2.636 carries (in the report's `guess_guard_hits`)
WHOLE_REST_ALONE_RULE = "whole_rest_alone_the_other_notes_the_neighbours_by_their_own_ink"
#: the page owner's reasons that come from the note's own ink: its ledger lines and its stem (`page_owner._ledger_stem_owner`); never
#: `inside_staff` (the box's middle against the lines), never a hairpin alone (another mark), never nearness (`ownership` "distance")
_OWNER_FROM_THE_NOTES_OWN_INK = ("ledger", "ledger_and_stem", "ledger_over_stem", "stem")
#: a box the export left to another staff (its owner verdict names the staff)
_OWNED_ELSEWHERE_FATES = ("owned_by_another_staff", "relocation_inside_owner_view", "relocation_not_a_head_by_ink",
                          "relocation_on_another_mark", "relocation_collides")
#: a scrap of a REST cut off at the bar's edge or standing outside the staff: whose it is stays an open question to Sean (2.636) -- blue
_REST_SCRAP_FATES = ("not_a_rest:rest_outside_its_staff", "not_a_rest:rest_clipped_by_crop")
#: the places, in half-steps from the top line, of a head standing on a staff's lines or in the space just outside them
_ON_ITS_STAFFS_LINES = (-1, 9)


def whole_rest_alone_in_its_bar_is_plain_enabled() -> bool:
    """ROADMAP 2.636, LANDED ON 2026-12-24; a deny-list: unset = ON, 0/false/no/off is the old reader."""
    return os.environ.get(WHOLE_REST_ALONE_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _staff_of_subject(sub: str) -> str:
    s = _parse_subject(sub)
    return _staff_key(s["page"] or 0, s["system"] or 0, s["staff"] or 0)


def _stands_on_that_staffs_lines_by_its_ink(rec: "Record", box_sub: str, owner: str) -> bool:
    """ROADMAP 2.636: True when the same printed head (`Q.PAGE_MARK`: boxes joined by the ink they share) was also boxed in `owner`'s own bar
    and that box's place was read FROM ITS INK on `owner`'s lines, measured at the head's own x (2.593 `head_place_from_ink`, filed on
    `Q.NOTEHEAD_STAFF_POSITION_INK`): one step, or every step the ink allows, on those lines or in the space just outside them. The box only
    says where to look; no box centre is read. With 2.593's switch off (`head_place_ink.enabled`) no reader takes a place from ink, nor this."""
    if not _hpi_words.enabled():
        return False
    rows = rec.obs(Q.PAGE_MARK, box_sub)
    members = list(((rows[-1].get("detail") or {}).get("members") or ())) if rows else []
    lo, hi = _ON_ITS_STAFFS_LINES
    for m in members:
        if m == box_sub or _staff_of_subject(m) != owner:
            continue
        pr = rec.obs(Q.NOTEHEAD_STAFF_POSITION_INK, m)
        d = (pr[-1].get("detail") or {}) if pr else {}
        step = d.get("head_place_from_ink")
        cands = d.get("head_place_candidates")
        try:
            if step is not None and lo <= int(step) <= hi:
                return True
            if cands and all(lo <= int(v) <= hi for v in cands):
                return True
        except (TypeError, ValueError):
            continue
    return False


def _whose_by_its_own_ink(rec: "Record", box_sub: str, fate: Optional[str], rest_staff: str) -> Tuple[Optional[str], str]:
    """ROADMAP 2.636: (the ink fact that shows the box in a found rest's bar is NOT a note or rest of the rest's own staff, or None; a word).
    Only three facts, each read from the mark's own ink: another mark's ink claimed it (`claimed_by:*`); its owner, another staff, was read
    from its ledger lines and stem (the page owner's witnesses); or the same head was placed by its ink on that staff's lines. Anything else
    -- an owner by nearness or by the box's middle, a written or unread note of this bar, a rest scrap, a fate we do not know -- is None."""
    f = fate or ""
    if f.startswith(("not_a_notehead:claimed_by:", "not_a_rest:claimed_by:")):
        return f.split(":", 1)[1], "claimed"
    if f in _REST_SCRAP_FATES:
        return None, "rest_scrap"
    if f not in _OWNED_ELSEWHERE_FATES and f != "not_a_notehead:clipped_fragment":
        return None, "not_shown_another_staffs:" + (f or "no_fate")
    v = rec.verdict(Q.GLYPH_OWNER, box_sub)
    if v is None or v.get("outcome") != "decided" or v.get("reason") != "page_owner":
        return None, "owner_not_by_the_page_owner:" + str((v or {}).get("reason"))
    owner = v.get("value")
    if not owner or owner == rest_staff:
        return None, "owner_is_this_staff"
    po = str((v.get("detail") or {}).get("page_owner") or "")
    base = po.split("+")[0].split(":")[0]
    if base in _OWNER_FROM_THE_NOTES_OWN_INK:
        return "owner_by_" + base, "ink"
    if base == "inside_staff" and _stands_on_that_staffs_lines_by_its_ink(rec, box_sub, owner):
        return "on_the_other_staffs_lines_by_its_ink", "ink"
    return None, "owner_by_" + (base or "nothing") + "_not_ink"


def _found_rest_alone_by_ink(rec: "Record", sub: str, fates: Optional[Dict[str, str]]) -> Tuple[bool, List[Tuple[str, Optional[str], str]]]:
    """ROADMAP 2.636: True when EVERY other head or rest box in the found rest's bar is shown by its own ink to be another staff's mark or
    another mark's ink (`_whose_by_its_own_ink`); with the per-box words. A bar with no other box is not this rule's (2.230 m2 already plain)."""
    rest_staff = _staff_of_subject(sub)
    words = []
    for b in sorted(_bar_head_rest_subjects(rec, sub) - {sub}):
        fact, why = _whose_by_its_own_ink(rec, b, (fates or {}).get(b), rest_staff)
        words.append((b, fact, why))
    return bool(words) and all(fact is not None for _b, fact, _w in words), words


#: ROADMAP 2.600: the rule name a GUESSED (blue) other player's whole rest carries
OTHER_PLAYERS_WHOLE_REST_RULE = "other_players_whole_rest_hangs_from_a_lower_line"


def _place_other_players_whole_rest(run: "StaffRun", ci: int, sub: str, d: Dict[str, Any],
                                    relocated: Optional[Dict[str, int]]) -> bool:
    """ROADMAP 2.600 (OMR_OTHER_PLAYERS_WHOLE_REST): write the decided block as a whole rest in bar `ci`, GUESSED (blue), unless a rest already
    written in the bar stands on the same block (its page box holds the block's centre). True when written."""
    box, pb = d.get("ink_bbox_canonical"), d.get("bbox_page_px")
    if not box or len(box) != 4 or not pb or len(pb) != 4:
        return False
    cx, cy = (float(pb[0]) + float(pb[2])) / 2.0, (float(pb[1]) + float(pb[3])) / 2.0
    cell = run.cells.setdefault(ci, Cell(run.page, run.system, run.staff, ci))
    for det in cell.detections:
        if det.get("category") != "rest":
            continue
        b = det.get("bbox_page")
        if b and len(b) == 4 and float(b[0]) <= cx <= float(b[0]) + float(b[2]) and float(b[1]) <= cy <= float(b[1]) + float(b[3]):
            return False
    guess = {"stage": "ADJUDICATE", "rule": OTHER_PLAYERS_WHOLE_REST_RULE, "quantity": Q.EMPTY_BAR_WHOLE_REST,
             "candidates": [{"value": "whole_rest_of_the_other_player", "support": 1.0}, {"value": "unread", "support": 0.0}],
             "chosen": {"value": "whole_rest_of_the_other_player"}}
    cell.detections.append({
        "category": "rest", "class": "restWhole",
        "bbox": [int(box[0]), int(box[1]), int(box[2] - box[0]), int(box[3] - box[1])],
        "duration_beats": 4.0, "duration_type": "whole", "dots": 0,
        "beam_levels": 0, "key_alteration": None, "printed_accidental": None, "tuplet": None,
        "glyph": sub, "bbox_page": _corners_to_wh(pb),
        "unboxed_rest": True, "found_whole_rest": True, "whole_rest_from_ink": True, "other_players_whole_rest": True,
        "guess": guess,
    })
    _file(sub, _ME.PLACED, "whole rest of the other player, written blue", "_place_other_players_whole_rest")
    _decided("_place_other_players_whole_rest", sub, "a whole rest, blue", None, OTHER_PLAYERS_WHOLE_REST_RULE)
    if relocated is not None:
        relocated["unboxed_rests"] = relocated.get("unboxed_rests", 0) + 1
        relocated["other_players_whole_rests"] = relocated.get("other_players_whole_rests", 0) + 1
    return True


def _place_found_whole_rests(rec: "Record", runs: Dict[str, "StaffRun"], held_out: Optional[set],
                             relocated: Optional[Dict[str, int]], fates: Optional[Dict[str, str]] = None) -> None:
    """ROADMAP 2.230 m1 (flag `OMR_FOUND_WHOLE_REST`): a bar the 2.52 search FOUND a whole rest in and ADJUDICATE DECIDED
    (`Q.EMPTY_BAR_WHOLE_REST` `whole_rest_found_by_search`; Sean 2026-10-01 "If it finds it then the bar is complete") is written
    as that rest, GUESSED (blue, both readings carried). A CONNECTION to a decided verdict nothing read (rule 6), not a new guess.
    Only a bar that holds NO other event once every box is placed (the search ran on boxless bars; a rescue that later found heads
    leaves them to speak). It is a restWhole detection, so `_lone_whole_rest_is_the_bar` sizes it to the meter in force and
    `_bar_holds_out` judges it as any lone rest; no meter -> written at the 4.0 default, as any detected restWhole is. A not-found
    search stays unread (rule 8). Like 2.99's unboxed rests it joins the balance by name (`unboxed_rests_placed`)."""
    if not found_whole_rest_enabled():
        return
    from .adjudicators import rest_search as _rs
    other_players = _rs.other_players_whole_rest_enabled()          # ROADMAP 2.600 (OMR_OTHER_PLAYERS_WHOLE_REST, default ON since 2026-12-18)
    for o in rec.obs_of(Q.EMPTY_BAR_REST_SEARCH):
        v = rec.verdict(Q.EMPTY_BAR_WHOLE_REST, o["subject"])
        lower = bool(other_players and v is not None and v.get("reason") == _rs.OTHER_PLAYERS_WHOLE_REST_REASON)
        if v is None or v["outcome"] != "decided" or v.get("value") is not True \
                or (v.get("reason") != "whole_rest_found_by_search" and not lower):
            continue
        s = _parse_subject(o["subject"])
        home = _staff_key(s["page"] or 0, s["system"] or 0, s["staff"] or 0)
        if held_out and home in held_out:
            continue
        run = runs.get(home)
        ci = s["cell"] or 0
        if run is None or ci >= run.n_measures:
            continue
        cell = run.cells.get(ci)
        if lower:
            # ROADMAP 2.600: the other player's whole rest, read from its own ink hanging from a lower line, goes into the bar beside the
            # notes as the whole rest a head box was read to be (2.270 `whole_rest_from_ink`): 2.257's `_own_voice_from_written_events`
            # then gives it its own voice where the other events fill the meter alone, or the bar stays marked. Never a second rest on a
            # block a written rest already stands on.
            _place_other_players_whole_rest(run, ci, o["subject"], v.get("detail") or {}, relocated)
            continue
        if cell is not None and cell.detections:
            continue
        if whole_rest_search_own_bar_enabled():
            # ROADMAP 2.315: a bar whose cell holds boxes keeps a found rest only when none of them may be this bar's own mark
            # (no fate ledger -> no way to say, so the bar stays unread)
            past_rests = found_rest_past_rest_boxes_enabled()       # ROADMAP 2.445
            found_pb = (o.get("detail") or {}).get("bbox_page_px")
            if any((fates or {}).get(b) not in _NOT_A_GAP_REASONS and not _clipped_piece_of_the_next_staff(rec, b, (fates or {}).get(b))
                   and not (past_rests and _rest_box_is_the_found_rest_or_the_next_staffs(rec, b, (fates or {}).get(b), found_pb))
                   for b in _bar_head_rest_subjects(rec, o["subject"])):
                continue
        d = o.get("detail") or {}
        box = d.get("ink_bbox_canonical")
        if not box or len(box) != 4:
            continue
        cell = run.cells.setdefault(ci, Cell(run.page, run.system, run.staff, ci))
        guess = {"stage": "ADJUDICATE", "rule": FOUND_WHOLE_REST_RULE, "quantity": Q.EMPTY_BAR_WHOLE_REST,
                 "candidates": [{"value": "whole_bar_rest", "support": 1.0}, {"value": "unread", "support": 0.0}],
                 "chosen": {"value": "whole_bar_rest"}}
        pb = d.get("bbox_page_px")
        plain = whole_rest_plain_enabled() and not _bar_has_other_head_or_rest_box(rec, o["subject"])
        if not plain and whole_rest_plain_enabled() and whole_rest_alone_in_its_bar_is_plain_enabled():
            # ROADMAP 2.636: the other boxes are all the neighbouring staff's (or another mark's) by their own ink -> the rest is read
            alone, words = _found_rest_alone_by_ink(rec, o["subject"], fates)
            plain = alone
            GUARD_HITS[WHOLE_REST_ALONE_RULE if alone else "whole_rest_alone_kept_blue"] += 1
            GUARD_LOG.append({"guard": WHOLE_REST_ALONE_RULE, "glyph": o["subject"], "plain": bool(alone),
                              "boxes": [[b, fact, why] for b, fact, why in words]})
        cell.detections.append({
            "category": "rest", "class": "restWhole",
            "bbox": [int(box[0]), int(box[1]), int(box[2] - box[0]), int(box[3] - box[1])],
            "duration_beats": 4.0, "duration_type": "whole", "dots": 0,
            "beam_levels": 0, "key_alteration": None, "printed_accidental": None, "tuplet": None,
            "glyph": o["subject"], "bbox_page": _corners_to_wh(pb) if pb else None,
            "unboxed_rest": True, "found_whole_rest": True,
            "guess": None if plain else guess,
        })
        _file(o["subject"], _ME.PLACED, "whole rest found by the search, written %s" % ("plain" if plain else "blue"), "_place_found_whole_rests")
        _decided("_place_found_whole_rests", o["subject"], "a whole-bar rest, %s" % ("plain" if plain else "blue"), None,
                 "the bar holds no other head or rest box" if plain else FOUND_WHOLE_REST_RULE)
        if relocated is not None:
            relocated["unboxed_rests"] = relocated.get("unboxed_rests", 0) + 1
            relocated["found_whole_rests"] = relocated.get("found_whole_rests", 0) + 1


def _place_notes(rec: Record, runs: Dict[str, StaffRun],
                 by_system: Optional[Dict[Tuple[int, int], Any]] = None,
                 held_out: Optional[set] = None,
                 relocated: Optional[Dict[str, int]] = None,
                 fates: Optional[Dict[str, str]] = None,
                 divisi: Optional[Dict[str, int]] = None,
                 reinstated: Optional[Dict[str, Dict[str, int]]] = None
                 ) -> Dict[str, int]:
    """Every decided note, ONCE PER PIECE OF INK.

    ⚠️ ROADMAP 2.122. `reinstated` (out-param) is the LEDGER LINE for a box
    the record REFUSED as a notehead and that this function nevertheless
    wrote: 2.80b's `too_narrow` box read, on its own ink, as an eighth rest.
    It was in no ledger -- not `dropped` (it is not dropped), not a written
    notehead -- so on Brahms 1 the record's 3,407 `too_narrow` refusals and
    the exporter's 3,315 differed by exactly those 92. `seen` counts them by
    the refusal they overturn; `dropped_after` ("refusal -> reason") the ones
    a LATER reason then dropped (counted in `dropped` under that reason, so
    never lost twice and never counted as placed).

    ROADMAP 2.58 (`OMR_RELOCATE_AT_EXPORT`, default ON, 0/false/no/off disables): the one exception to
    the paragraph below. Sean, 2026-10-06 -- *"All note heads should be found
    and written on their staff"* -- ruled that a head whose decided owner is
    another staff, and which that staff holds NO copy of, is RELOCATED rather
    than dropped. The claim "the owner holds a twin" is then CHECKED (a page
    box of the same ink on the owner staff, IoU over 0.3) instead of assumed
    from the domain of `glyph_owner`; where it holds the drop below is
    unchanged. `relocated` (out-param) counts what moved.

    ROADMAP 2.58b: where the record carries `Q.MARK_GROUP` rows (gathered with
    `OMR_MARK_GROUPS`), each group is written ONCE -- its most confident
    member that would otherwise be written -- and every other member is
    counted under `mark_group_duplicate`. `fates` (out-param) records, per
    glyph subject, `written` or the refusal reason, which is what
    `marks_census` partitions.

    ⚠️ A measure cell is cut with padding above and below so ledger notes are
    not sliced off, so on a conductor's page the same ink is detected once per
    staff and `glyph_owner` arbitrates. The subject coordinate records where
    the glyph was FOUND; the verdict records whose it IS.

    ⚠️⚠️ AND UNTIL 2026-09-11 THIS FUNCTION HONOURED THAT VERDICT BY MOVING
    THE COPY, WHICH DOUBLED IT. Both members of a contest name the same owner
    (measured: 245 of 248 cross-staff notehead pairs on Litolff Beethoven 5
    p1-4), so relocating each of them put two `<note>` elements at one pitch
    into one bar — 688 relocations on four pages. The legacy
    `_dedupe_cross_staff_detections` DELETES the loser; the staged path had
    the same decision and consumed it as a move. It is now a refusal, counted
    under `owned_by_another_staff`; see `A.is_relocated_copy` for why dropping
    can never lose ink the owner's staff does not already hold, and for the
    one exception (a swap) that it can.

    ⚠️ THE OLD DOCSTRING'S WARNING STILL STANDS AND IS EASY TO LOSE HERE.
    It read: *exporting by SUBJECT would put Violin 1's high A on the timpani
    — the documented failure that cost 263 edits.* That is still true of
    placing by subject ALONE. This places by subject AND REFUSES the copy the
    owner disowns, so the timpani's copy is never written and Violin 1's own
    copy — which a contest guarantees exists — is. Delete the refusal and keep
    the subject placement and the 263-edit failure comes straight back.
    """
    dropped: Dict[str, int] = collections.Counter()

    def _drop(reason: str, s: Dict[str, Any]) -> None:
        """Count one refused note, BY REASON and BY SYSTEM at once.

        ⚠️⚠️ `by_system` EXISTS BECAUSE A SECOND COPY OF THESE REFUSALS WENT
        STALE. `benchmarks/omr-cleanup-count-2026-09/build_sheet.py` held its
        own decomposition -- its docstring said *"mirrors `_place_notes`' three
        refusals in order"* -- and by 2026-09-17 there were FIVE: it had never
        heard of `ink_is_a_whole_rest` (2026-09-15) or `owned_by_another_staff`
        (2026-09-11), so it reported 542 held-back notes where this function
        refuses 738. Its own control caught it and refused to write, which is
        the control working; the repair is to stop holding the rule twice, the
        same move `system_map` already made for `_document_bar_offsets`.

        ⚠️ ONE CALL SITE PER REFUSAL, so a refusal added later cannot reach
        the flat total and miss the per-system one. Asserted by the caller:
        the per-system counts must SUM to this function's own return.
        """
        dropped[reason] += 1
        if reinstated is not None and s.get("_reinstated"):
            _ak = "%s -> %s" % (s["_reinstated"], reason)
            reinstated["dropped_after"][_ak] = (
                reinstated["dropped_after"].get(_ak, 0) + 1)
        if fates is not None and "_sub" in s:
            fates[s["_sub"]] = reason
        if by_system is not None:
            key = (s["page"], s["system"])
            by_system.setdefault(key, collections.Counter())[reason] += 1

    # ⚠️ READ ONCE, NOT PER NOTEHEAD. It is 2,347 environment lookups on a
    # four-page record, and a flag re-read inside the loop could in principle
    # split one export between two behaviours — which is exactly the kind of
    # half-applied change no count would show.
    refuse_whole_rest_ink = whole_rest_ink_enabled()
    relocate = relocate_at_export_enabled()
    pending_relocations: List[Tuple[StaffRun, int, Dict[str, Any],
                                    Dict[str, Any], Optional[str], str,
                                    float]] = []
    twin_index = _notehead_page_boxes(rec) if relocate else {}
    other_marks = _other_mark_boxes(rec) if relocate else {}
    # ⚠️ ROADMAP 2.58b. EMPTY unless the record was gathered with
    # `OMR_MARK_GROUPS`, and then every placement below is QUEUED and replayed
    # in record order so one group is written once.
    group_of: Dict[str, str] = {o["subject"]: o["value"]
                                for o in rec.obs_of(Q.MARK_GROUP)}
    queued: List[Tuple[Optional[str], float, str, StaffRun, int,
                       Dict[str, Any], Dict[str, Any]]] = []

    seen_again = _kept_heads_seen_again(rec)          # ROADMAP 2.604 r2: a kept head that is a read head of its stem seen again
    seen_again.update(_one_head_boxed_twice(rec))     # ROADMAP 2.610 r2 (ON) / 2.614 (OFF): one head boxed twice is written once

    def _emit(run: StaffRun, ci: int, det: Dict[str, Any],
              s: Dict[str, Any], sub: str, conf: float) -> None:
        if sub in seen_again:
            _drop("mark_group_duplicate", s)
            return
        if not group_of:
            run.cells.setdefault(
                ci, Cell(run.page, run.system, run.staff, ci)
            ).detections.append(det)
            if fates is not None:
                fates[sub] = "written"
            return
        queued.append((group_of.get(sub), conf, sub, run, ci, det, s))

    for o in rec.obs_of(Q.GLYPH_BOX):
        sub = o["subject"]
        s = _parse_subject(sub)
        s["_sub"] = sub
        if s["glyph"] is None:
            continue
        is_rest = bool(rec.obs(Q.REST, sub))
        whole_rest_conv = False         # ROADMAP 2.270: a head-boxed whole rest the ink reader passed, written as restWhole
        # ⚠️ ROADMAP 2.80b. A narrow box refused `too_narrow` as a head that
        # ADJUDICATE read, on its OWN ink, as an eighth rest (Sean, Brahms
        # Contrabass bar 13: *"It is an 8th note rest"*) is WRITTEN AS A REST
        # of the length EVALUATE gave it. It is no longer refused as a head:
        # the refusal said it is not one, and that stands.
        reinstated_rest = (not is_rest
                           and rec.value(Q.NOTEHEAD_IS_AN_EIGHTH_REST, sub)
                           is True)
        if reinstated_rest:
            is_rest = True
            # ⚠️ ROADMAP 2.122: THE REFUSAL IT OVERTURNS IS COUNTED, by name,
            # so the record's refusals = dropped + reinstated.
            _rv = rec.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub) or {}
            _rk = "not_a_notehead:%s" % (_rv.get("reason") or "?")
            s["_reinstated"] = _rk
            if reinstated is not None:
                reinstated["seen"][_rk] = reinstated["seen"].get(_rk, 0) + 1
        if not is_rest and not rec.obs(Q.NOTEHEAD_CLASS, sub):
            continue                 # neither a notehead nor a rest
        nearer_staff_claim = False
        if not is_rest:
            # ⚠️⚠️ ROADMAP 2.4a. FIRST, before the whole-rest question and
            # everything after it, for the same reason `ink_is_a_whole_rest`
            # is checked before pitch and duration: the count should say the
            # load-bearing thing about the row -- *this is not a notehead at
            # all* -- rather than a downstream reason that happens to also be
            # true. `adjudicate_notehead_is_not_a_notehead` ports the legacy
            # path's two notehead-precision filters
            # (`transcribe._drop_clipped_notehead_fragments`,
            # `transcribe._drop_unladdered_noteheads`, neither called from
            # `staged/`) plus the measured-and-never-shipped width floor
            # (`benchmarks/omr-notehead-width-2026-09/FINDINGS.md`).
            #
            # ⚠️ REFUSED, NOT DELETED. The legacy filters call `dets.remove`;
            # this leaves the `Q.GLYPH_BOX` row on the record and refuses to
            # WRITE it, counted under `not_a_notehead:<reason>` so the reason
            # a human would want -- "this box is a barline sliver, not a
            # note" -- survives to the report rather than reading as a
            # generic `no_pitch` or `duration_narrowed` shortfall.
            npv = rec.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub)
            if (npv is not None and npv["outcome"] != "decided"
                    and npv.get("reason") == "wide_box_unread"):
                # ROADMAP 2.245 round 4 (flag `OMR_BOX_KIND_SIZE`, Sean's r3 tile 1: a real half inside an unread wide box): never written
                # as a note, never a silent gap -- dropped under its own name, which is NOT in `_NOT_A_GAP_REASONS`, so
                # `_attach_unplaced` files it as an UNREAD glyph of its bar and the bar's red marking (2.117 / 2.173) covers it
                _drop("unread:wide_box_unread", s)
                continue
            if (npv is not None and npv["outcome"] != "decided"
                    and npv.get("reason") == "taller_than_one_head"):
                # ROADMAP 2.372 rule 2 (flag `OMR_ONE_HEAD_SIZE`): a box twice a head's height is not ONE head -- held, written as an
                # UNREAD glyph of its bar (red), never as one note; the same path as `wide_box_unread` above
                _drop("unread:taller_than_one_head", s)
                continue
            if (npv is not None and npv["outcome"] == "decided"
                    and npv["value"] is True):
                # ⚠️ ROADMAP 2.58. `belongs_to_a_nearer_staff` is itself an
                # OWNERSHIP claim (the ledgers point to another staff), not a
                # statement that the ink is not a head -- so under
                # `OMR_RELOCATE_AT_EXPORT` it goes on to the owner stage below,
                # where a twin on the owner still drops it (under THIS name)
                # and no twin relocates it. Every other `not_a_notehead`
                # reason (a clipped fragment, a too-narrow box, a duplicate
                # box) is about the BOX and still drops here.
                if not (relocate
                        and npv.get("reason") == "belongs_to_a_nearer_staff"
                        and A.is_relocated_copy(
                            sub, rec.value(Q.GLYPH_OWNER, sub))):
                    _drop(f"not_a_notehead:{npv.get('reason', '?')}", s)
                    continue
                nearer_staff_claim = True
        else:
            # ⚠️⚠️ ROADMAP 3.4g, AND IT IS THE REST'S OWN VERSION OF THE LINE
            # ABOVE. `adjudicate_rest_is_not_a_rest` asks of rest ink the
            # question `..._is_not_a_notehead` asks of a notehead, and until
            # 2026-09-23 the pipeline asked it of noteheads ALONE — so one of
            # Sean's eighteen unread *nothing* marks was a `restQuarter` and
            # there was nowhere for it to land. FIRST, before the duration
            # and the placement, for the same reason the notehead test is
            # first: the count should say *this is not a rest at all* rather
            # than a downstream reason that happens also to be true.
            rnv = rec.verdict(Q.REST_IS_NOT_A_REST, sub)
            if (rnv is not None and rnv["outcome"] == "decided"
                    and rnv["value"] is True):
                _drop(f"not_a_rest:{rnv.get('reason', '?')}", s)
                continue
        if (not is_rest and refuse_whole_rest_ink
                and rec.value(Q.NOTEHEAD_IS_A_WHOLE_REST, sub) is True):
            # ⚠️⚠️ SEAN'S OWN OBSERVATION, AND THE ASYMMETRY IS THE REASON.
            # *"in bars where it should be just whole note rest in two four.
            # It's showing an actual quarter note, not a quarter note rest."*
            # `adjudicate_notehead_is_a_whole_rest` has two witnesses saying
            # this ink is a whole rest -- its outline, and the slot an
            # engraver is obliged to hang one in (or a neighbouring bar of
            # this same staff holding one at the same height). Writing a
            # PITCHED NOTE here puts music where the page prints silence, and
            # a wrong note has to be hunted down while a missing one is
            # visible as a gap.
            #
            # ⚠️ REFUSED, NOT CONVERTED. No `<rest>` is written from here: the
            # bar falls to `_mxl_empty_measure`'s padded measure rest, which
            # says *we read nothing in this bar* rather than *we read
            # silence*. Claiming the second needs a `Q.REST` row, and what ink
            # is on the page is a GATHER fact this stage may not manufacture.
            #
            # ⚠️ FIRST, before the pitch and duration tests, so the count says
            # the load-bearing thing about the row -- *this is not a note* --
            # rather than filing it under `no_pitch`, which would be true and
            # beside the point.
            #
            # ⚠️ AND IT IS THE ONE STAGED REPAIR BEHIND A FLAG, because it is
            # the one that DELETES music: `OMR_WHOLE_REST_INK=0` restores the
            # pre-2026-09-15 exporter exactly, leaving the verdict decided and
            # on the record. See `whole_rest_ink_enabled` for why the evidence
            # is strong and still thin -- n = 1 document, and two of the six
            # cuts have no plateau.
            #
            # ROADMAP 2.270 (flag `OMR_WHOLE_REST_FROM_INK`, default ON since 2026-11-05): the verdict now rests on the head's own INK (height, fill, stem;
            # `rhythm._whole_rest_ink_read`), and a box whose ink was MEASURED and passed is WRITTEN AS THE REST it is (Sean 2026-11-05,
            # "Fix the reader"; his 10-29 "Improve the reader first"). A box whose ink was not measured stays refused, not converted.
            if (whole_rest_from_ink_enabled() and _whole_rest_ink_was_read(rec, sub)
                    and not _rest_twin_in_bar(rec, sub, o)):
                is_rest = True
                whole_rest_conv = True
            else:
                _drop("ink_is_a_whole_rest", s)
                continue
        if not is_rest and whole_rest_from_ink_enabled():
            _sv = rec.verdict(Q.NOTEHEAD_IS_A_WHOLE_REST, sub) or {}
            if _sv.get("outcome") == "decided" and _sv.get("reason") in ("straddles_a_stem", "ink_not_head_shaped"):
                # ROADMAP 2.270: ink across a stem on both sides is a slash (tremolo); ink narrower than a head is a piece of a sign
                # (Sean's tile 12, half a sharp): neither a head nor a rest -- refused, counted under its own name
                _drop("ink_straddles_a_stem" if _sv["reason"] == "straddles_a_stem" else "ink_not_head_shaped", s)
                continue
        # ⚠️ A REST HAS NO PITCH AND MUST NOT BE ASKED FOR ONE. Requiring a
        # pitch is what kept rests out of the file for as long as they had no
        # quantity at all; asking for one now would keep them out for a
        # second, subtler reason.
        pitch = None if is_rest else rec.value(Q.PITCH, sub)
        if pitch is not None and unread_carry_guess_of(rec, sub) is not None:
            # ROADMAP 2.374 (b): a head pitched under the clef read BEFORE an unread clef-shaped mark is written blue, and the mark is never
            # hidden: the bar carries the same red "clef?" a bar of unpitched heads carries
            _ru = runs.get("staff/%s/%s/%s" % (s["page"], s["system"], s["staff"]))
            if _ru is not None and s.get("cell") is not None:
                _ru.unread_clef_bars.add(int(s["cell"]))
        # ⚠️⚠️ THE ALTERATION IS PART OF THE PITCH, NOT A GLYPH ON IT, AND
        # ROUTING IT TO THE GLYPH WAS THIS EXPORTER'S LARGEST SILENT FAULT.
        # `Q.ACCIDENTAL` is declared "respelled when the key settles" and its
        # ONLY producer is `consequences.respell_accidental`, which reads the
        # key signature -- so the row says *this note is altered by the key*,
        # a fact about what SOUNDS. It was handed to `_mxl_note(accidental=)`,
        # which renders `<accidental>`, the glyph the engraver DREW. The
        # renderer's own comment in `export.py` states the distinction and
        # this path inverted it.
        #
        # Measured on Litolff Beethoven 5 pp.1-4: `<alter>` 0, `<accidental>`
        # 334, and all 269 `Q.ACCIDENTAL` verdicts key-derived. Put through
        # Verovio (`probe/renderer_semantics.py`) an E in three flats written
        # that way carries NO `accid.ges` -- it sounds E natural -- AND draws
        # a redundant flat on the note, 4 glyphs where the page prints 3.
        # Wrong in both directions at once.
        #
        # ⚠️ `applied` is set only where the spelling actually MOVED the
        # pitch, so the counter downstream means *notes the key altered* and
        # not *notes that carried a row*. The distinction is real and already
        # has a fixture: `test_staged_duration` injects a `"natural"`
        # accidental to exercise the override guard, and a natural is alter 0
        # -- the bare letter -- so it must fall through here AND must not be
        # counted as an alteration.
        alteration = None if is_rest else rec.value(Q.ACCIDENTAL, sub)
        applied = None
        if pitch is not None and alteration:
            sounding = _sounding_pitch(pitch, alteration)
            if sounding != pitch:
                pitch, applied = sounding, alteration
        # ⚠️⚠️ THE GLYPH THE ENGRAVER DREW, AND IT IS A SECOND FACT OFF THE
        # SAME ROW -- ROADMAP 2.7. `<alter>` above says what the note SOUNDS
        # and takes it from `Q.ACCIDENTAL` whatever wrote it; `<accidental>`
        # says what is PRINTED and may be written ONLY where a printed glyph
        # was adjudicated onto this very note. `apply_printed_accidental`
        # marks that with `detail.printed`, which is True on the head the
        # glyph stands before and False on the later notes of the bar it
        # carries to -- because the engraver drew nothing on those.
        #
        # ⚠️ IT IS THE ROW'S OWN FLAG AND NOT THE DECIDER'S NAME. Asking
        # `decider == "apply_printed_accidental"` would put a glyph on every
        # carried note too, which is `e8cf5b26`'s bug in a new costume: 334
        # `<accidental>` elements against a page printing far fewer.
        printed = None
        if not is_rest and alteration:
            acc_v = rec.verdict(Q.ACCIDENTAL, sub) or {}
            if (acc_v.get("detail") or {}).get("printed"):
                printed = alteration
        dur_v = rec.verdict(Q.DURATION, sub)
        dur = dur_v["value"] if dur_v and dur_v["outcome"] == "decided" else None
        if whole_rest_conv:
            # 4 beats, sized to the bar by `_lone_whole_rest_is_the_bar` when alone in it (as every detected restWhole)
            dur = {"beats": 4.0, "written": 4.0, "dots": 0, "beam_levels": 0}

        if pitch is None and not is_rest:
            # ⚠️ NO POSITIONAL DEFAULT. A staff whose clef abstained produces
            # no pitches at all (`consequences.restate_pitch`), deliberately,
            # and the exporter must not undo that by writing treble.
            # ROADMAP 2.251: a head after a clef change whose kind is unread is one of these; its bar is MARKED (CLAUDE §4).
            if _after_unread_clef(rec, s, o):
                _ru = runs.get("staff/%s/%s/%s" % (s["page"], s["system"], s["staff"]))
                if _ru is not None and s.get("cell") is not None:
                    _ru.unread_clef_bars.add(int(s["cell"]))
            _drop("no_pitch", s)
            continue
        if not isinstance(dur, dict):
            # ⚠️⚠️ THE EXPORTER DOES NOT DECIDE, AND THIS IS THE PLACE IT
            # WOULD BE TEMPTING TO. A NARROWED duration carries its
            # candidates and each candidate's `support`, so collapsing by
            # argmax is one line away — and it would overturn, in the
            # exporter and silently, a decision `adjudicate_duration`
            # explicitly declined to make. That is an argmax with no floor,
            # which is exactly what `Mode.COMPETITIVE`'s mandatory
            # `margin_floor` exists to forbid one stage earlier.
            #
            # A `<note>` needs ONE duration, so a note whose duration is
            # narrowed cannot be written. It is dropped and COUNTED: the
            # shortfall belongs in the record, not in the silence.
            #
            # ⚠️ ROADMAP 2.77b: a contest's LOSING copy abstains its duration
            # (`adjudicate_duration`, `owned_by_another_staff`) because its marks
            # lie in the owner's cell. It is still the loser and still counted
            # under the name EXPORT has always given it -- not folded into the
            # `duration_abstained` shortfall, which would read as a reading gap.
            if (dur_v and dur_v["outcome"] == "abstained"
                    and dur_v.get("reason") == "owned_by_another_staff"):
                _drop("owned_by_another_staff", s)
                continue
            if (relocate and not is_rest
                    and A.is_relocated_copy(sub, rec.value(Q.GLYPH_OWNER, sub))):
                # 2026-11-22: a box another staff owns that is not a head by its own ink, or is another mark's ink, is
                # named as such -- never counted as an unread duration (which would mark the bar that merely saw it)
                _why = _not_a_head_owned_elsewhere(rec, sub, _page_box_of(o), s["page"] or 0, other_marks)
                if _why is not None:
                    _drop(_why, s)
                    continue
            if is_rest and dur_v and dur_v["outcome"] == "abstained" and dur_v.get("reason") == "taller_than_one_rest":
                # ROADMAP 2.372 rule 1 (flag `OMR_REST_VALUE_BY_INK_HEIGHT`): a quarter-rest box that is a stem is held, written as an
                # UNREAD glyph of its bar (red) -- never as a rest, never a silent gap
                _drop("unread:taller_than_one_rest", s)
                continue
            _drop(("rest_" if is_rest else "") + "duration_"
                  + (dur_v["outcome"] if dur_v else "absent"), s)
            continue

        owner = rec.value(Q.GLYPH_OWNER, sub)
        plan = None
        if (relocate and not is_rest
                and A.is_relocated_copy(sub, owner)):
            plan = _plan_relocation(rec, runs, o, s, sub, owner, twin_index,
                                    other_marks)
            if isinstance(plan, str):
                _drop(plan, s)       # a NAMED refusal, never a silent one
                continue
        if plan is not None:
            # ⚠️ THE PITCH IS RE-DERIVED BY `move_glyph` (EVALUATE) AND ONLY
            # ASKED OF IT HERE -- `_plan_relocation` has already refused a
            # head whose PITCH verdict is not move_glyph's. The sounding
            # alteration was derived from the HOME staff's key by
            # `respell_accidental`, against a letter that has since changed,
            # so it is re-derived from the OWNER's key; a PRINTED accidental
            # is the page's own mark and is kept.
            pitch = rec.value(Q.PITCH, sub)
            acc_v = rec.verdict(Q.ACCIDENTAL, sub) or {}
            printed = None
            if (acc_v.get("detail") or {}).get("printed") \
                    and acc_v.get("outcome") == "decided":
                printed = acc_v.get("value")
            _owner_fifths = rec.value(Q.KEY_SIGNATURE, plan["owner"])
            _orun = runs.get(plan["owner"])
            if _orun is not None and getattr(_orun, "key_from_bar", None) and plan.get("cell") is not None:
                # ROADMAP 2.380: the OWNER's key in force at the bar the head lands in (a key printed inside the line governs from its bar;
                # an unread one gives no alteration, and that bar carries the red "key?")
                _owner_fifths, _ = _key_at_bar(_orun, int(plan["cell"]))
            alteration = printed or _key_alteration_for(pitch, _owner_fifths)
            applied = None
            if pitch is not None and alteration:
                sounding = _sounding_pitch(pitch, alteration)
                if sounding != pitch:
                    pitch, applied = sounding, alteration
        elif A.is_relocated_copy(sub, owner):
            # ⚠️⚠️ THE CONTEST IS RESOLVED BY REFUSING THE COPY, NOT BY
            # MOVING IT. See `A.is_relocated_copy`: `glyph_owner`'s domain is
            # the CONTESTED population, so a verdict naming another staff
            # means that staff holds this ink too — and writing this row as
            # well put BOTH copies in the owner's bar, at one pitch, on one
            # stem. That is Sean's *"2 of the same note next to each other
            # connected to the same stem"*, and it is what the legacy
            # `_dedupe_cross_staff_detections` achieves by DELETING the loser
            # rather than relocating it.
            _drop("not_a_notehead:belongs_to_a_nearer_staff"
                  if nearer_staff_claim else "owned_by_another_staff", s)
            continue
        own_v = rec.verdict(Q.GLYPH_OWNER, sub)
        if (own_v and own_v.get("outcome") == "abstained"
                and own_v.get("reason") in _OWNER_NOT_READ_REASONS):
            # ⚠️⚠️ ROADMAP 2.6c. `is_relocated_copy(None)` is False, so an
            # ABSTAINED owner used to fall through and be written on the staff
            # its cell was cut from -- a guess at exactly the question the
            # contest said it could not answer (CLAUDE.md rule 8). A far note
            # with no ledger rung toward any staff (`far_no_rungs`) is a
            # reading gap: COUNTED here, never written.
            _drop("owner_not_read", s)
            continue
        home = (plan["owner"] if plan is not None else
                _staff_key(s["page"] or 0, s["system"] or 0, s["staff"] or 0))
        if held_out and home in held_out:
            # ⚠️ THE STAFF IS HELD OUT, so this note has no part to go in.
            # COUNTED, never swallowed -- the shortfall belongs in the record.
            _drop("staff_not_identified", s)
            continue
        run = runs.get(home)
        if run is None:
            # The owner names a staff with no `measure_partition` verdict, so
            # there is no bar to put the note in. Counted, not swallowed.
            _drop("owner_staff_has_no_measures", s)
            continue

        cell_index = plan["cell"] if plan is not None else (s["cell"] or 0)
        # ⚠️⚠️ A BAR THE FILE DOES NOT HAVE. The renderer walks
        # `range(run.n_measures)`, so a head filed into a cell at or past the
        # staff's bar count was `written` here and appeared nowhere: whole
        # Brahms (night 10-07) held six, all page 0 / system 0 cell 7 on staves
        # whose `measure_partition` says SEVEN bars, and `to_musicxml` raised
        # `Unbalanced` -- with every flag off as well as on, because this is
        # the partition against the detector's cell cut, not the relocation or
        # the mark groups. COUNTED under its own name, never written into a
        # bar we do not hold and never folded into a catch-all. A staff whose
        # bar count ABSTAINED has `n_measures == 0` and is the same loss with a
        # different cause, so it gets its own reason: the repair for one is
        # the partition, for the other the cell cut.
        if cell_index >= run.n_measures:
            _drop("cell_past_the_last_bar" if run.n_measures_decided
                  else "bar_count_not_decided", s)
            continue
        cell = run.cells.setdefault(
            cell_index, Cell(run.page, run.system, run.staff, cell_index))

        name, x, y, w, h = o["value"]
        if plan is not None:
            x, y, w, h = plan["bbox"]
        if reinstated_rest:
            name = "rest8th"        # what ADJUDICATE read it as, not the head
        if whole_rest_conv:
            name = "restWhole"      # ROADMAP 2.270: what the ink read it as, not the head the detector boxed
        written = float(dur.get("written") or dur.get("beats") or 0.0)
        # ⚠️ A MEASURE REST NEEDS NO NOTE VALUE, and demanding one would
        # refuse the bar the convention exists for. `<rest measure="yes"/>`
        # carries NO `<type>` at all -- there is no note value to name -- so a
        # bar length that reduces to nothing (5/4, 7/8) is exportable here
        # while the same number on a NOTE is not.
        if dur.get("measure_rest"):
            _emit(run, cell_index, {
                "category": "rest", "class": name,
                "bbox": [int(x), int(y), int(w), int(h)],
                "duration_beats": written, "duration_type": "whole", "dots": 0,
                "measure_rest": True, "glyph": sub,
                **_guess_fields(rec, sub),
            }, s, sub, float(o.get("score") or 0.0))
            continue
        fit = _legacy._dotted_duration_for_beats(written)
        if fit is None:
            # ⚠️ NO GUESS. A written value that reduces to no note value is
            # not a note we read; emitting a nearest match would put a wrong
            # rhythm in the file and call it a reading.
            _drop("written_value_fits_no_note", s)
            continue
        dtype, derived_dots = fit
        _det = {
            "category": "rest" if is_rest else "notehead",
            "class": name,
            "bbox": [int(x), int(y), int(w), int(h)],
            **({} if is_rest else {"pitch": pitch}),
            # ⚠️ THE DOTS ARE ONE FACT, NOT TWO. `_duration_to_lily_xml`
            # takes `max` of the type's prefix and the dot count for exactly
            # this reason: summing them wrote a double-dotted quarter for
            # every single-dotted one, 82 edits on one fixture. The staged
            # `duration` verdict carries both, so the same `max` applies.
            "duration_beats": float(dur.get("beats") or written),
            "duration_type": dtype,
            "dots": max(int(dur.get("dots") or 0), derived_dots),
            # ⚠️ THE BEAM LEVEL IS ALREADY ON THE RECORD and was read by
            # nothing on this path -- `adjudicate_duration` puts it in the
            # verdict's own VALUE, beside the beats it derived FROM it. It is
            # carried here under the name `annotate_beams` expects, so the
            # legacy grouping rule can be called rather than restated. A rest
            # carries 0 and is never beamed.
            "beam_levels": int(dur.get("beam_levels") or 0),
            # ⚠️ THE ALTERATION IS CARRIED, AND IT IS NOT THE DRAWN GLYPH.
            # It has already been folded into `pitch` above, so this entry
            # exists only so the counter can report how many notes the key
            # altered. It is deliberately NOT named `accidental` any more:
            # the old key wrote `<accidental>`, and a name that still says
            # "glyph" is how the next reader re-wires it back.
            "key_alteration": applied,
            # ⚠️ THE DRAWN GLYPH, CARRIED SEPARATELY FROM THE SOUND, and the
            # two names say which is which. `None` here with `key_alteration`
            # set is a note the key altered and the page did not mark -- the
            # commonest case and a correct one.
            "printed_accidental": printed,
            # ⚠️ THE RATIO NAMES ITS MEMBERS, AND ONLY THEY ARE SCALED. A
            # tuplet is a fact of a GROUP inside the bar, not of the bar:
            # `adjudicate_tuplet` records `members` (the glyph indices its
            # marker covers) precisely so a consumer need not re-derive the
            # span from the beam box. Scaling every note in the cell would
            # shorten every untupleted note in it by a third.
            "tuplet": _tuplet_for(rec, run, cell_index, s["glyph"]),
            "glyph": sub,
            # ⚠️ ROADMAP 2.103: READ carries no key at all; GUESSED carries
            # the rule and the candidates it was chosen from.
            **_guess_fields(rec, sub),
            # ⚠️⚠️ ROADMAP 2.90 -- THE HEAD'S DECIDED STEM, CARRIED. The value
            # existed on the record (`Q.STEM_DIRECTION`, `Q.HEAD_STEM`) and
            # nothing here read it, so `voicing.group_chords_in_measure`'s own
            # divisi guard (opposite stem directions never merge) could not
            # fire on this path: two voices at one x arrived at the voice split
            # already fused into ONE chord. Only a DECIDED verdict is carried;
            # a narrowed or abstained one is ABSENT (`None`), and absence never
            # blocks a merge -- that is rule 8 applied to the guard, not a new
            # guess.
            **_stem_facts_of(rec, sub),
            # ⚠️⚠️ THE PAGE BOX, IN THE *WIDTH* FORM, AND THE TWO FRAMES HERE
            # ARE A RECORDED TRAP. `bbox` above is CANONICAL -- measured
            # inside one cell, rescaled so the staff span is constant -- and
            # is the right frame for everything that stays inside a bar.
            # An arc is cut in two by the barline and rejoined in PAGE pixels,
            # the only frame two cells share, so `_noteheads_under` needs this
            # one. ⚠️ The record spells a page box in CORNERS
            # (`[x0, y0, x1, y1]`, as `_page_box` builds it and `arc_owner`
            # reads it); every legacy DETECTION box is `(x, y, w, h)`. The two
            # are indistinguishable on a fixture whose boxes start at 0, which
            # is how this project has already paid for the confusion once.
            "bbox_page": _corners_to_wh(_page_box_of(o)),
        }
        if whole_rest_conv:
            # CLAUDE §4: READ (plain) only when the rest stands alone in its bar's boxes; a bar that also holds a head or rest box is the
            # confusion case (or a second voice) and is written GUESSED (blue), as 2.230 m2's found whole rest.
            _prior_guess = _det.pop("guess", None)
            if _prior_guess:
                GUARD_HITS["whole_rest_from_ink_replaces"] += 1       # ROADMAP 2.412: the step has always replaced a guess already on this rest
                GUARD_LOG.append({"guard": "whole_rest_from_ink_replaces", "glyph": sub, "kept": None, "added": _prior_guess.get("rule"), "replace": True})
            if not (whole_rest_plain_enabled() and not _bar_has_other_head_or_rest_box(rec, sub)):
                _det["guess"] = {"stage": "ADJUDICATE", "rule": WHOLE_REST_FROM_INK_RULE, "quantity": Q.NOTEHEAD_IS_A_WHOLE_REST,
                                 "candidates": [{"value": "whole_rest", "support": 1.0}, {"value": "unread", "support": 0.0}],
                                 "chosen": {"value": "whole_rest"}}
            # ROADMAP 2.412 r1: counted only, NOT kept with the flag on. The page read (Litolff 13) showed the guess replaced is `length_read_without_a_stem`
            # on a whole rest; a whole rest means the bar whatever its length (page-facts, Sean 2026-09), so that doubt is moot and keeping it made 4 plain
            # rests blue that were rightly READ.
            _det["whole_rest_from_ink"] = True
            if relocated is not None:
                relocated["whole_rests_from_ink"] = relocated.get("whole_rests_from_ink", 0) + 1
        if not is_rest and plan is None:
            # ROADMAP 2.175 (flag `OMR_UNISON_TWO_NOTES`, ON): a head with a stem each way is two notes; see export_unison.
            _export_unison.split(rec, sub, _det)
        if plan is None:
            _emit(run, cell_index, _det, s, sub, float(o.get("score") or 0.0))
        else:
            pending_relocations.append(
                (run, cell_index, _det, s, group_of.get(sub), sub,
                 float(o.get("score") or 0.0)))
    # ⚠️ ROADMAP 2.99. Rest-sized INK the detector never boxed that ADJUDICATE
    # read, on its own shape and place, as an eighth or a quarter rest
    # (`Q.UNBOXED_INK_IS_A_REST`) and EVALUATE sized (`size_unboxed_rest`) is
    # WRITTEN AS A REST. It is not a gathered notehead, so it is outside the
    # accounting equality on purpose (nothing was detected to count); a rest
    # whose staff is held out, or whose bar the file does not have, is simply
    # not written, as every rest in that position is.
    for o in rec.obs_of(Q.UNBOXED_REST_SHAPE):
        sub = o["subject"]
        v = rec.verdict(Q.UNBOXED_INK_IS_A_REST, sub)
        if (v is None or v["outcome"] != "decided"
                or v["value"] not in ("eighth", "quarter")):
            # ROADMAP 2.145 (flag `OMR_HEAD_INK_IS_A_REST`): ink a refused stemless head box stood on
            v = rec.verdict(Q.HEAD_INK_IS_A_REST, sub)
        if (v is None or v["outcome"] != "decided"
                or v["value"] not in ("eighth", "quarter")):
            continue
        s = _parse_subject(sub)
        dur_v = rec.verdict(Q.DURATION, sub)
        dur = dur_v["value"] if dur_v and dur_v["outcome"] == "decided" else None
        if not isinstance(dur, dict) or not dur.get("unboxed_rest"):
            continue
        home = _staff_key(s["page"] or 0, s["system"] or 0, s["staff"] or 0)
        if held_out and home in held_out:
            continue
        run = runs.get(home)
        cell_index = s["cell"] or 0
        if run is None or cell_index >= run.n_measures:
            continue
        box = (o.get("detail") or {}).get("bbox_canonical")
        if not box or len(box) != 4:
            continue
        written = float(dur.get("written") or dur.get("beats") or 0.0)
        fit = _legacy._dotted_duration_for_beats(written)
        if fit is None:
            continue
        dtype, derived_dots = fit
        cell = run.cells.setdefault(
            cell_index, Cell(run.page, run.system, run.staff, cell_index))
        cell.detections.append({
            "category": "rest",
            "class": "rest8th" if v["value"] == "eighth" else "restQuarter",
            "bbox": [int(box[0]), int(box[1]), int(box[2] - box[0]),
                     int(box[3] - box[1])],
            "duration_beats": float(dur.get("beats") or written),
            "duration_type": dtype, "dots": max(0, derived_dots),
            "beam_levels": 0, "key_alteration": None,
            "printed_accidental": None, "tuplet": None, "glyph": sub,
            "bbox_page": _corners_to_wh(_page_box_of(o)),
            "unboxed_rest": True,
        })
        # ROADMAP 2.339: a quarter rest read from ink another box stood on is written GUESSED (blue) -- one real sharp's ink passes
        # the quarter windows on our plates, so the shape alone does not settle it (CLAUDE §4).
        bao = (v.get("detail") or {}).get("boxed_as_other") or {}
        if bao.get("guessed"):
            _add_guess(cell.detections[-1], {
                "stage": "ADJUDICATE", "rule": "quarter_rest_boxed_as_other", "quantity": Q.UNBOXED_INK_IS_A_REST,
                "candidates": [{"value": v["value"], "support": 1.0}, {"value": "not_a_rest", "support": 0.0}],
                "chosen": {"value": v["value"]}}, "unboxed_rest_boxed_as_other", replace=True)
        # ROADMAP 2.405 (OMR_EIGHTH_REST_TALL_TAIL): an eighth rest whose tail stands above the 0.92 column cap is written GUESSED
        # (blue) -- the cap was fitted on our two plates, so lifting it may only narrow.
        if ((v.get("detail") or {}).get("tall_tail") or {}).get("guessed"):
            _add_guess(cell.detections[-1], {
                "stage": "ADJUDICATE", "rule": "eighth_rest_tall_tail", "quantity": Q.UNBOXED_INK_IS_A_REST,
                "candidates": [{"value": v["value"], "support": 1.0}, {"value": "not_a_rest", "support": 0.0}],
                "chosen": {"value": v["value"]}}, "unboxed_rest_tall_tail", replace=True)
        if relocated is not None:
            relocated["unboxed_rests"] = relocated.get("unboxed_rests", 0) + 1
        if fates is not None:
            fates[sub] = "written"
    # ⚠️ ROADMAP 2.58b: THE ONE-MARK-ONE-NOTE RULE. Of the members of a group
    # that would be written, the most confident is (ties: the lowest subject),
    # and the rest are COUNTED. Replayed in record order so a cell's detection
    # order is what it always was.
    def _again(sub: str) -> Dict[str, Any]:
        """The subject's own parse, FRESH -- see the note in `_plan_relocation`:
        a probe attributes a refusal to the last subject parsed, and these are
        refusals made after the loop has moved on."""
        s2 = _parse_subject(sub)
        s2["_sub"] = sub
        return s2

    won: Dict[str, str] = {}
    if queued:
        best: Dict[str, Tuple[float, str]] = {}
        for gid, conf, sub, *_r in queued:
            if gid is not None:
                cur = best.get(gid)
                if cur is None or (-conf, sub) < (-cur[0], cur[1]):
                    best[gid] = (conf, sub)
        if accidental_follows_written_twin_enabled():
            _written_twin_takes_accidental(rec, queued, best)   # ROADMAP 2.390 r2: the accidental of a fold stands on the box that is written
        _settle_folded_pitches(rec, queued, best)           # ROADMAP 2.290 r4: ONE position per folded head, never the more confident box's
        for gid, conf, sub, run, ci, det, s in queued:
            if gid is not None and best[gid][1] != sub:
                _drop("mark_group_duplicate", _again(sub))
                continue
            if gid is not None:
                won[gid] = sub
            run.cells.setdefault(
                ci, Cell(run.page, run.system, run.staff, ci)
            ).detections.append(det)
            if fates is not None:
                fates[sub] = "written"
    # ⚠️ AFTER EVERY OWN HEAD IS PLACED, so the collision test sees the owner's
    # cell whole and does not depend on which row came first. A relocated
    # head within `RELOCATE_COLLISION_SPACES` of a head the cell already holds
    # is the same ink (a page box that overlapped too little to be called a
    # twin): COUNTED, never written a second time -- one mark, one note.
    rbest: Dict[str, Tuple[float, str]] = {}
    for run, cell_index, det, s, gid, sub, conf in pending_relocations:
        if gid is not None:
            cur = rbest.get(gid)
            if cur is None or (-conf, sub) < (-cur[0], cur[1]):
                rbest[gid] = (conf, sub)
    for run, cell_index, det, s, gid, sub, conf in pending_relocations:
        if gid is not None and (gid in won or rbest[gid][1] != sub):
            # the mark is already written (by a member that stayed home or a
            # more confident relocated one): this is the same ink.
            _drop("mark_group_duplicate", _again(sub))
            continue
        cell = run.cells.setdefault(
            cell_index, Cell(run.page, run.system, run.staff, cell_index))
        if _near_existing_head(cell, det, run.spacing):
            _drop("relocation_collides", _again(sub))
            continue
        if _relocated_value_disagrees(cell, det, run.spacing):
            # 2026-11-22 (lane-owner-writes): every note on one stem shares one written value. A head that would join a chord on
            # the owner staff whose notes were read with another value is HELD (and its bar marked, on the staff that saw it):
            # writing it would make 2.89 refuse the whole chord -- the owner's own, rightly read notes with it.
            _drop("relocation_value_disagrees_with_its_chord", _again(sub))
            continue
        cell.detections.append(det)
        if gid is not None:
            won[gid] = sub
        if fates is not None:
            fates[sub] = "written_relocated"
        _decided("_place_notes", sub, "written on its owner's staff (%s)" % getattr(run, "key", None), None, "relocated: the head was boxed in another staff's strip")
        if relocated is not None:
            relocated["heads"] = relocated.get("heads", 0) + 1
    _place_found_whole_rests(rec, runs, held_out, relocated, fates)
    _join_narrowed_heads_to_their_stem(runs)      # ROADMAP 2.687 round 4 change 3 (`OMR_HEAD_STEM_FROM_THE_NOTE_STEM`, built OFF: sets nothing)
    # ⚠️ ROADMAP 2.90, AFTER relocation (a relocated head joins a chord too) and
    # BEFORE 2.89's refusal: which bars keep the heads' decided stem directions.
    _export_unison.expand(runs)           # ROADMAP 2.175: the second voice's note joins its bar
    _settle_divisi_pairs(runs, divisi, rec)
    _export_unison.settle(runs, divisi if divisi is not None else {})
    # ⚠️ ROADMAP 2.89, LAST, after relocation, because a relocated head joins
    # a chord too. See `_chords_whose_value_would_be_voted`.
    _settle_string_stems_first(rec, runs, divisi)     # ROADMAP 2.449 (`OMR_STRING_CHORD_REPRINT`): BEFORE the bar decisions, which time it
    _decide_two_stems_bars(rec, runs)     # ROADMAP 2.314 r4: BEFORE 2.89, which must see a declined bar's heads as flag OFF groups them
    for _det in _chords_whose_value_would_be_voted(runs, rec=rec, stats=divisi):
        _sub = _det.get("glyph")
        if _sub is None:
            continue
        _drop("chord_value_undecided", _again(_sub))
    return dict(dropped)


def _settle_divisi_pairs(runs: Dict[str, "StaffRun"],
                         divisi: Optional[Dict[str, int]] = None,
                         rec: Optional[Record] = None,
                         only_cells: Optional[Set[Tuple[str, int]]] = None) -> None:
    """ROADMAP 2.90. Per bar: keep the heads' decided stem directions (so two
    voices at one onset stay two events) only where the bar can then be
    written as two voices; otherwise take them off, and the bar is exactly
    what 2.89 left it.

    ⚠️ WHY NOT ALWAYS KEEP THEM. Measured on Litolff (whole movement, 24 bars
    with a divisi pair): splitting every pair held out five bars that were
    written before, because the second voice then carried only the notes whose
    stem was DECIDED down and was short -- `split_events_into_voices` puts an
    unknown-direction event in voice 1, which is a guess about a stem we did
    not read (rule 8). So a pair is kept apart only where (1) EVERY chord of
    the bar has a decided direction (no event's voice is a guess) and (2) the
    two streams `split_events_into_voices` makes carry the SAME total time (a
    necessary condition for both to fill the bar; the meter itself is judged
    where it is known, by `_bar_holds_out`). Otherwise the directions come off
    the bar's heads and the chord grouping is the one 2.89 refuses on.

    ⚠️ NOTHING IS DECIDED HERE. Taking the directions off is "cannot tell" kept
    as cannot-tell; the split uses only what ADJUDICATE decided.
    """
    stats = divisi if divisi is not None else {}
    if only_cells is None and wind_notes_together_are_voices_enabled():
        _tag_wind_voice_cells(runs, rec, stats)           # ROADMAP 2.519: a tagged bar is two voices by its heads, never settled by stems
    for run in runs.values():
        for cell_index, cell in run.cells.items():
            if only_cells is not None and (run.key, cell_index) not in only_cells:
                continue            # ROADMAP 2.519: the second call settles only the bars `_decide_wind_voice_bars` gave back
            if any(d.get("wind_split") for d in cell.detections):
                continue
            if not any(d.get("stem_direction") for d in cell.detections):
                continue
            # ⚠️ ONE STEM IS ONE DIRECTION (2.78: heads on one stem are one
            # chord). `Q.STEM_DIRECTION` is decided per head from the whole
            # group on the stem so this cannot happen on a record the reader
            # made; if a record says it, the direction is "cannot tell" for
            # those heads and they stay one chord rather than become two voices.
            by_stem: Dict[str, set] = {}
            for d in cell.detections:
                if d.get("stem_id") and d.get("stem_direction"):
                    by_stem.setdefault(d["stem_id"], set()).add(d["stem_direction"])
            clash = {k for k, v in by_stem.items() if len(v) > 1}
            if clash:
                for d in cell.detections:
                    if d.get("stem_id") in clash:
                        d["stem_direction"] = None
                stats["stems_with_two_directions_taken_off"] = (
                    stats.get("stems_with_two_directions_taken_off", 0) + len(clash))
            events = _group_chords(cell.detections)
            pairs = _divisi_pairs(events)
            if not pairs:
                continue
            chords = [e for e in events if e.get("kind") == "chord"]
            reason = None
            if any(e.get("stem_direction") not in ("up", "down") for e in chords):
                reason = "an_undecided_direction_in_the_bar"
            else:
                streams = split_events_into_voices(events)
                if len(streams) != 2 or any(not st for st in streams):
                    reason = "a_stream_is_empty"
                elif (sum(_event_units(e, 720) for e in streams[0])
                      != sum(_event_units(e, 720) for e in streams[1])):
                    reason = "streams_carry_unequal_time"
                    # ROADMAP 2.370 r2 (`OMR_DECIDED_VOICES_STAND`, default ON): the bar's two streams as the RECORD decided them
                    if (rec is not None and decided_voices_stand_enabled()
                            and _recorded_streams_carry_equal_time(rec, run, cell_index, events)):
                        reason = None
                        stats["bars_kept_two_voices_by_the_record"] = stats.get("bars_kept_two_voices_by_the_record", 0) + 1
            # ROADMAP 2.175 (Sean 2026-10-20 "Yes"): a unison bar whose voices do not both add up (unequal streams, or a
            # note whose stem direction is unread, which `split_events_into_voices` puts in voice 1) is written with BOTH
            # voices as a red bar (2.173), each note in its own colour -- not fused to one note.
            if (reason in ("streams_carry_unequal_time", "an_undecided_direction_in_the_bar") and red_bars_enabled()
                    and any(d.get("unison_twin") for d in cell.detections)):
                stats["unison_bars_kept_two_voices_" + reason] = stats.get("unison_bars_kept_two_voices_" + reason, 0) + 1
                reason = None
            if reason is None:
                stats["bars_kept_as_two_voices"] = stats.get("bars_kept_as_two_voices", 0) + 1
                continue
            for d in cell.detections:
                d["stem_direction"] = None
            stats["bars_left_fused_" + reason] = stats.get("bars_left_fused_" + reason, 0) + 1


WIND_VOICES_ENV = "OMR_WIND_NOTES_TOGETHER_ARE_VOICES"
WIND_VOICES_WHY = "wind_notes_together_are_voices"


def wind_notes_together_are_voices_enabled() -> bool:
    """ROADMAP 2.519, `OMR_WIND_NOTES_TOGETHER_ARE_VOICES`, default ON since 2026-12-14 (deny-list: unset = ON; 0/false/no/off/empty disables).

    CONVENTION (Sean 2026-12-14, page-facts / DECISIONS): *"Woodwinds and brass can only play one note at a time. So whenever there are
    multiple notes, it has to be a different voice."* On a staff KNOWN to be woodwind or brass, heads sounding at one beat are never one chord,
    one stem or two: the upper head is the first voice, the lower the second (OURS, from his 2026-11-14 stem rule). A string staff's chord stays
    one chord (2026-12-12). FALSIFIED IF a wind staff's printed chord is one player (a multiphonic) -- not met on the plates. NEVER: on a staff
    whose instrument is not known, on a string / timpani / harp / piano staff, where a column holds three heads or more (no design for it:
    the bar is written as before), where a head's page owner is another staff, where the meter is unknown, where the bar with its voices does not
    add up but the bar as written today does (it is written as today); never invents a rest, never moves a decided value."""
    return os.environ.get(WIND_VOICES_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _wind_columns(events: Sequence[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
    """The chord events of a bar grouped into columns -- events standing within one head's width of the column's first (`_divisi_pairs`' own
    tolerance), left to right."""
    chords = sorted((e for e in events if e.get("kind") == "chord" and e.get("noteheads")), key=lambda e: float(e["x_position"]))
    widths = [h["bbox"][2] for e in chords for h in e["noteheads"] if h.get("bbox")]
    tol = (sum(widths) / len(widths)) if widths else 30.0
    cols: List[List[Dict[str, Any]]] = []
    for e in chords:
        if cols and float(e["x_position"]) - float(cols[-1][0]["x_position"]) <= tol:
            cols[-1].append(e)
        elif cols and _same_ink_second(e, cols[-1]):
            # ROADMAP 2.625 (`OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER`, LANDED ON 2026-12-23, default ON): the other head of a second found along ONE stem's ink on
            # opposite sides of it stands at its mate's onset whatever its box's centre -- on a wind or brass staff two voices at one onset
            # (Sean 2026-12-14: "whenever there are multiple notes, it has to be a different voice")
            cols[-1].append(e)
        else:
            cols.append([e])
    return cols


def _column_top(col: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """The upper event of a wind column: by the walk's steps (ink) where the column is the two heads of one one-stem second (ROADMAP 2.625),
    else by the boxes' height as before."""
    if len(col) == 2:
        a, b = col
        uid = _ink_second_id(a)
        la, lb = a["noteheads"][0].get(INK_SECOND_LOWER), b["noteheads"][0].get(INK_SECOND_LOWER)
        if uid is not None and uid == _ink_second_id(b) and la != lb:
            return b if la else a
    return min(col, key=lambda e: _head_y(e["noteheads"][0]))


def _same_ink_second(e: Dict[str, Any], col: Sequence[Dict[str, Any]]) -> bool:
    """ROADMAP 2.625: `e` is one head of a one-stem second whose other head stands alone in `col` (the unit id on both, by the ink). None
    with the switch off (no head carries the id)."""
    uid = _ink_second_id(e)
    return uid is not None and len(col) == 1 and _ink_second_id(col[0]) == uid


def _tag_wind_voice_cells(runs: Dict[str, "StaffRun"], rec: Optional[Record], stats: Dict[str, int]) -> None:
    """ROADMAP 2.519. Mark (`wind_split` on each head's detection) every bar of a KNOWN woodwind / brass staff where two heads stand at one
    beat, so `_group_chords` keeps each head its own event and `_voice_split` parts them (`_wind_column_streams`). Never a bar with a column of
    three heads or more, never where a head of the column is another staff's by `Q.GLYPH_OWNER` (decided to another staff), never a unison
    bar (2.175's own handling). Counted under `wind_voices_*`. Whether the bar may be written so is `_decide_wind_voice_bars`'."""
    def count(word: str) -> None:
        stats["wind_voices_" + word] = stats.get("wind_voices_" + word, 0) + 1

    for run in runs.values():
        if run_unison_family(run) != FAMILY_WIND:      # ROADMAP 2.530: the staff's part where it prints no name (flag OFF: its own name)
            continue
        for cell_index, cell in run.cells.items():
            if not cell.detections:
                continue
            for d in cell.detections:
                d.pop("wind_split", None)
            if any(d.get("unison_head") or d.get("unison_twin") for d in cell.detections):
                continue
            cols = _wind_columns(_group_chords(cell.detections))
            multi = [c for c in cols if sum(len(e["noteheads"]) for e in c) >= 2]
            if not multi:
                # ROADMAP 2.572 (`OMR_WIND_PLAYERS_KEEP_THEIR_LINES`, ON): a bar ADJUDICATE found holding one player's note at the other
                # player's printed rest (`Q.VOICES` players_apart_at_a_rest) is two players though no two heads stand at one beat
                if (wind_players_keep_their_lines_enabled() and rec is not None
                        and _recorded_reason(rec, run, cell_index) == PLAYERS_APART_AT_A_REST):
                    for d in cell.detections:
                        d["wind_split"] = True
                    count("bar_tagged_players_apart_at_a_rest")
                continue
            if any(sum(len(e["noteheads"]) for e in c) >= 3 for c in multi):
                count("bar_left_three_heads_in_a_column")
                continue
            foreign = False
            if rec is not None:
                here = f"staff/{run.page}/{run.system}/{run.staff}"
                for c in multi:
                    for e in c:
                        for h in e["noteheads"]:
                            v = rec.verdict(Q.GLYPH_OWNER, h.get("glyph") or "")
                            if v and v.get("outcome") == "decided" and v.get("value") and v.get("value") != here:
                                foreign = True
            if foreign:
                count("bar_left_a_head_is_another_staffs")
                continue
            doubtful = False
            for c in multi:
                heads = [h for e in c for h in e["noteheads"]]
                if len({(h.get("duration_beats"), h.get("duration_type"), h.get("dots")) for h in heads}) < 2:
                    continue
                # two heads of one column whose written values DIFFER are two players only where each stands on its OWN stem (2.314 already parts those);
                # a head with no stem joined is not known to be a second note and one stem has one value (2.375): the bar is left as today (held)
                if any(not h.get("stem_id") for h in heads) or len({h.get("stem_id") for h in heads}) < 2:
                    doubtful = True
            if doubtful:
                count("bar_left_values_differ_without_two_stems")
                continue
            for d in cell.detections:
                d["wind_split"] = True
            count("bar_tagged")


def _wind_voice_bar_tagged(events: Sequence[Dict[str, Any]]) -> bool:
    return any(h.get("wind_split") for e in events for h in (e.get("noteheads") or ()))


def _wind_column_streams(events: Sequence[Dict[str, Any]],
                         players: Optional[Dict[int, int]] = None) -> Optional[List[List[Dict[str, Any]]]]:
    """ROADMAP 2.519. A tagged bar's two voices: where two heads stand at one column the UPPER stays in voice 1 and the LOWER goes to voice 2
    (Sean 2026-11-14: upper head first); every other note stays in voice 1 and a rest stands in both, as `_stem_pair_streams` returns them --
    `_place_voices_in_time` then gives each rest to the one voice free at its place and carries a lone mark for the other. None where no column
    holds two heads, or one holds three or more (no design: the caller falls through to what it did before). Never invents.

    ROADMAP 2.572 (`players`, flag `OMR_WIND_PLAYERS_KEEP_THEIR_LINES`): each player keeps their own line -- a note standing alone at its
    beat at the other player's printed rest goes to that note's player (`_recorded_players`), not to line 1; any other lone note takes the
    line free at its place (`PLAYER_NOT_NAMED`); a bar the record found holding
    one player's note at the other's printed rest is two voices though no column holds two heads."""
    lower = _wind_lower_events(events, players)
    if lower is None:
        return None
    rests = [e for e in events if e.get("kind") == "rest"]
    v1 = [e for e in events if not any(e is x for x in lower)]
    v2 = sorted(lower + rests, key=lambda e: float(e["x_position"]))
    return [v1, v2]


def _wind_lower_events(events: Sequence[Dict[str, Any]],
                       players: Optional[Dict[int, int]] = None) -> Optional[List[Dict[str, Any]]]:
    """The events of a tagged wind bar that are the LOWER player's (`_wind_column_streams`' voice 2): the lower of two heads at one column;
    with `players` (ROADMAP 2.572) also every other note whose heads the record put in its second stream. None where `_wind_column_streams`
    has no split (no column of two heads and no player named; a column of three heads)."""
    lower: List[Dict[str, Any]] = []
    found = False
    in_cols: List[Dict[str, Any]] = []
    for col in _wind_columns(events):
        if len(col) >= 3:
            return None
        if len(col) == 2:
            found = True
            a, b = col
            in_cols += [a, b]
            uid = _ink_second_id(a)
            if uid is not None and uid == _ink_second_id(b) and a["noteheads"][0].get(INK_SECOND_LOWER) != b["noteheads"][0].get(INK_SECOND_LOWER):
                # ROADMAP 2.625: which head of a one-stem second is the lower is the walk's step (ink), never the box's height
                lower.append(a if a["noteheads"][0].get(INK_SECOND_LOWER) else b)
            else:
                lower.append(a if _head_y(a["noteheads"][0]) > _head_y(b["noteheads"][0]) else b)
    if players is not None:
        for e in events:
            if e.get("kind") != "chord" or not e.get("noteheads") or any(e is x for x in in_cols):
                continue
            sides = {players.get(_glyph_index(h.get("glyph") or "")) for h in e["noteheads"]}
            if sides == {1}:
                lower.append(e)
            elif sides != {0}:
                e[PLAYER_NOT_NAMED] = True
        found = found or bool(players)
    if not found:
        return None
    return lower


def _players_named_apart(rec: Optional[Record], run: "StaffRun", cell_index: int, events: Sequence[Dict[str, Any]]) -> bool:
    """ROADMAP 2.572 (flag `OMR_WIND_PLAYERS_KEEP_THEIR_LINES`; False with it off). Does the bar keep two lines where they cannot be placed in
    time? Only where ADJUDICATE decided it is two players (`_recorded_players` not None) AND every note standing alone at its beat has its
    player named by the page (the other's rest printed there): laid out on its own, each line then holds only its own player's marks. A bar the
    record could not part (a direction not read: Q.VOICES abstained), a bar of chords on one stem (one voice), and a bar holding a lone note
    whose player only time could tell (unison or a divided line) are written as before."""
    players = _recorded_players(rec, run, cell_index)
    if players is None:
        return False
    in_cols = {id(e) for col in _wind_columns(events) if len(col) >= 2 for e in col}
    for e in events:
        if e.get("kind") != "chord" or not e.get("noteheads") or id(e) in in_cols:
            continue
        if {players.get(_glyph_index(h.get("glyph") or "")) for h in e["noteheads"]} - {0, 1}:
            return False
    return True


def _recorded_reason(rec: Optional[Record], run: "StaffRun", cell_index: int) -> Optional[str]:
    """The reason of this bar's DECIDED `Q.VOICES` verdict, else None."""
    if rec is None:
        return None
    v = rec.verdict(Q.VOICES, R_cell_key(run, cell_index))
    return v.get("reason") if v and v.get("outcome") == "decided" else None


def _recorded_players(rec: Optional[Record], run: "StaffRun", cell_index: int) -> Optional[Dict[int, int]]:
    """ROADMAP 2.572 (flag `OMR_WIND_PLAYERS_KEEP_THEIR_LINES`): the notes whose player the PAGE names -- each stands at the other player's
    printed rest -- as ADJUDICATE recorded them (`Q.VOICES` `players_at_a_rest`, glyph index -> 0 the upper player, 1 the lower; its stem's
    player). Read, never re-split here. `{}` where the verdict is a decided two-player split naming none (two voices, players at one beat);
    None where the flag is off, the verdict is not a decided two-voice split, or it is the displaced whole rest's (2.257).
    Every OTHER lone note is not given a player by its stem: where the two divide it takes the line free at its place, where both are free it
    is the players' unison (Sean 2026-12-16: back to one line is implied unison unless "a1" / "1." is printed)."""
    keep = wind_bars_keep_two_lines_enabled()
    if not (wind_players_keep_their_lines_enabled() or keep) or rec is None:
        return None
    v = rec.verdict(Q.VOICES, R_cell_key(run, cell_index))
    if not v or v.get("outcome") != "decided":
        return None
    value = v.get("value") or {}
    if int(value.get("n_voices") or 1) != 2 or value.get("rest_own_voice"):
        return None
    out: Dict[int, int] = {}
    if keep:
        # `OMR_WIND_BARS_KEEP_TWO_LINES` (2.572 r2 form): every note the record put in exactly one stream is that stream's player
        streams = [set(int(g) for g in vs) for vs in (value.get("voices") or [])]
        if len(streams) == 2:
            for k, st in enumerate(streams):
                for g in st - streams[1 - k]:
                    out[g] = k
    out.update({int(g): int(k) for g, k in (value.get("players_at_a_rest") or {}).items()})
    return out


#: ROADMAP 2.572: on an event of a bar whose players the record names, a lone note whose player the page does not name (no rest of the
#: other player printed at its beat): placed in time it takes the line free at its place, a mark alone where both are free speaking for both.
PLAYER_NOT_NAMED = "player_not_named"


def _decide_wind_voice_bars(rec: Record, runs: Dict[str, "StaffRun"], stats: Dict[str, int]) -> None:
    """ROADMAP 2.519, once per tagged bar and BEFORE 2.89: keep the tag only where the bar written as two voices comes to the meter, or where the
    bar as written today is held out too (red either way; the voices are then the better red). A bar that adds up today and would not with its
    voices, or one no meter judges, is written as today (the tag is taken off). Counted under `wind_voices_*`."""
    divs = _divisions([list(runs.values())])
    back: Set[Tuple[str, int]] = set()
    for run in runs.values():
        in_force = None
        for idx in range(run.n_measures):
            meter = _meter_dict(meter_at(run.meter, idx))
            if meter is not None:
                in_force = meter
            cell = run.cells.get(idx)
            if cell is None or not any(d.get("wind_split") for d in cell.detections):
                continue
            if in_force is None:
                if _untag(cell, stats, "bar_untagged_no_meter"):
                    back.add((run.key, idx))
                continue
            family = run_unison_family(run)        # ROADMAP 2.530

            def held(tagged: bool) -> Any:
                for d in cell.detections:
                    if tagged:
                        d["wind_split"] = True
                    else:
                        d.pop("wind_split", None)
                one_chord.bar_declines(False)
                one_chord.bar_declines(not _two_stems_bar_adds_up(rec, run, idx, cell, in_force, divs))
                events = _events(cell)
                streams = _voice_split(rec, run, idx, events, [])
                if streams is not None and (tagged or one_chord.stems_apart_enabled()):
                    streams = _two_stems_streams(streams, in_force, divs, cell.unplaced, collections.Counter(), family=family)
                one_chord.bar_declines(False)
                return _bar_holds_out(events, streams, divs, in_force)

            on = held(True)
            # a voice is written where the page puts it or not at all: the rule keeps a bar only where `_place_voices_in_time` placed both voices by
            # their columns (Litolff p2 Flutes 18: placement refused, the lower voice was written from the bar's first beat, two beats early)
            _ev = _events(cell)
            _sp = _voice_split(rec, run, idx, _ev, [])
            if on is None:
                _sp = [[]]                 # both voices fill the bar: written in sequence they stand where the page puts them
            elif _sp is not None:
                _ev, _sp = _size_rest_alone_in_its_voice(rec, run, idx, _ev, _sp, in_force, collections.Counter(), divs)      # as the writer does
            if on is not None and (_sp is None or _place_voices_in_time(_sp, in_force, divs, cell.unplaced, collections.Counter(), family=family) is None):
                # `OMR_WIND_BARS_KEEP_TWO_LINES` (2.572 r2 form): every tagged bar the column split parts (two heads at one beat, 2.519,
                # or the record's rest rule) is kept as two lines, whether or not a printed rest names each lone note's player
                if _sp is not None and (wind_bars_keep_two_lines_enabled() or _players_named_apart(rec, run, idx, _ev)):
                    # ROADMAP 2.572: each player's line is laid out on its own and a bar whose two lines do not both add up is written as TWO
                    # lines and marked -- never folded into one (the one-line fallback below still stands where the bar adds up today)
                    stats["wind_voices_bar_kept_two_lines_not_placeable_in_time"] = (
                        stats.get("wind_voices_bar_kept_two_lines_not_placeable_in_time", 0) + 1)
                elif _untag(cell, stats, "bar_untagged_voices_not_placeable_in_time"):
                    back.add((run.key, idx))
                    continue
            if on is None:
                stats["wind_voices_bar_adds_up"] = stats.get("wind_voices_bar_adds_up", 0) + 1
            else:
                off = held(False)
                if off is None:
                    if _untag(cell, stats, "bar_untagged_adds_up_today_not_with_voices"):
                        back.add((run.key, idx))
                        continue
                    stats["wind_voices_bar_red_either_way"] = stats.get("wind_voices_bar_red_either_way", 0) + 1
                    cell.two_stems_declined = not _two_stems_bar_adds_up(rec, run, idx, cell, in_force, divs)
                    continue
                for d in cell.detections:
                    d["wind_split"] = True
                stats["wind_voices_bar_red_either_way"] = stats.get("wind_voices_bar_red_either_way", 0) + 1
            cell.two_stems_declined = not _two_stems_bar_adds_up(rec, run, idx, cell, in_force, divs)
    one_chord.bar_declines(False)
    # a tie or slur whose two ends would stand in two different voices is refused by `voice_of` (Litolff p2 Clarinets 46, p3 Trumpets 52: a tied note lost its
    # tie): a tagged bar holding such an end is given back, repeated until none is stranded (giving one back can strand its neighbour)
    # ROADMAP 2.536: the ties and slurs as the one reader gives them (`_arc_reading`)
    reading = _arc_reading(rec)
    pairs = (reading["record_ties"] or {}).get("pairs") or {}
    kept_anyway: Set[Tuple[str, int]] = set()
    partner: Dict[str, List[str]] = {}
    for (a_, b_) in pairs:
        partner.setdefault(a_, []).append(b_)
        partner.setdefault(b_, []).append(a_)
    index = {str(d["glyph"]): (0, d) for run in runs.values() for c in run.cells.values() for d in c.detections
             if d.get("glyph") and d.get("category") == "notehead"}
    alias: Dict[str, str] = {}
    if _page_arc_bind.write_enabled():
        from . import page_heads as _PH_
        if _PH_.one_enabled():
            alias = _export_unison.written_member(rec, index)
    _pa = reading["plan"]
    for r_ in (_pa["written"] if _pa is not None else ()):       # the page pass's own slurs and ties (2.274), as `_pair_arcs` adds them
        a_, b_ = str(r_["start"]), str(r_["stop"])
        if alias:
            a_, b_ = alias.get(a_, a_), alias.get(b_, b_)
        partner.setdefault(a_, []).append(b_)
        partner.setdefault(b_, []).append(a_)
    for curve, sl in reading["slurs"].items():      # a slur is paired within one voice too (`_page_bound_slur_spans`), ends as the pairing moves them
        if sl.get("drawn_only"):
            # ROADMAP 2.595 r10: an arc drawn only because its kind is unread (`OMR_ARC_UNREAD_KIND_DRAWN`) is a mark: the bar's voices are decided as
            # with the switch off (Litolff p11 Oboe 220, p9 Bassoon 150, p10 Horn 194: a dashed arc from the lower voice folded two voices into one chord)
            continue
        a_, b_ = sl["start"], sl["stop"]
        if alias and str(curve).startswith("page_arc/"):
            a_, b_ = alias.get(a_, a_), alias.get(b_, b_)
        partner.setdefault(a_, []).append(b_)
        partner.setdefault(b_, []).append(a_)

    def voice_map() -> Dict[str, int]:
        vm: Dict[str, int] = {}
        for run in runs.values():
            for idx, cell in run.cells.items():
                if not any(d.get("wind_split") for d in cell.detections):
                    continue
                low = set()
                for col in _wind_columns(_group_chords(cell.detections)):
                    if len(col) >= 2:
                        top = _column_top(col)
                        low |= {id(h) for e in col if e is not top for h in e["noteheads"]}
                _pl = _recorded_players(rec, run, idx)          # ROADMAP 2.572: a lone note in the line of its player (flag OFF: None)
                if _pl:
                    for e in (_wind_lower_events(_group_chords(cell.detections), _pl) or ()):
                        low |= {id(h) for h in e.get("noteheads") or ()}
                for d in cell.detections:
                    if d.get("glyph"):
                        vm[str(d["glyph"])] = 2 if id(d) in low else 1
        return vm
    changed = bool(partner)
    while changed:
        changed = False
        vm = voice_map()
        for g, v in vm.items():
            if any(vm.get(o, 1) != v for o in partner.get(g, ())):
                sp = _parse_subject(g)
                run = runs.get(_staff_key(sp["page"] or 0, sp["system"] or 0, sp["staff"] or 0))
                cell = run.cells.get(sp["cell"] or 0) if run is not None else None
                ck = (run.key, sp["cell"] or 0) if run is not None else None
                if cell is not None and ck not in kept_anyway and any(d.get("wind_split") for d in cell.detections):
                    if _untag(cell, stats, "bar_untagged_a_tie_or_slur_would_join_two_voices"):
                        back.add(ck)
                        changed = True
                        break
                    kept_anyway.add(ck)
    if back:
        # the bars given back were never settled by 2.90 (a tagged bar is skipped there): settle them now, as flag OFF does
        _settle_divisi_pairs(runs, stats, rec, only_cells=back)
        for run in runs.values():
            in_force = None
            for idx in range(run.n_measures):
                meter = _meter_dict(meter_at(run.meter, idx))
                if meter is not None:
                    in_force = meter
                cell = run.cells.get(idx)
                if cell is not None and (run.key, idx) in back:
                    one_chord.bar_declines(False)
                    cell.two_stems_declined = not _two_stems_bar_adds_up(rec, run, idx, cell, in_force, divs)
        one_chord.bar_declines(False)


def _untag(cell: Cell, stats: Dict[str, int], word: str) -> bool:
    """Give the bar back to flag OFF's writing -- unless its heads would then group into a chord of differing values, which 2.89's refusal
    (already run, on the tagged bar) never saw: such a bar stays two voices (counted), never a vote. True where it was given back."""
    for d in cell.detections:
        d.pop("wind_split", None)
    for e in _group_chords(cell.detections):
        hs = e.get("noteheads") or []
        if len(hs) >= 2 and len({(h.get("duration_beats"), h.get("duration_type"), h.get("dots")) for h in hs}) > 1:
            for d in cell.detections:
                d["wind_split"] = True
            stats["wind_voices_bar_kept_not_to_vote_a_chord"] = stats.get("wind_voices_bar_kept_not_to_vote_a_chord", 0) + 1
            return False
    stats["wind_voices_" + word] = stats.get("wind_voices_" + word, 0) + 1
    return True


DECIDED_VOICES_STAND_ENV = "OMR_DECIDED_VOICES_STAND"


def decided_voices_stand_enabled() -> bool:
    """ROADMAP 2.370 r2, `OMR_DECIDED_VOICES_STAND`, default ON since 2026-12-01 (an explicit 0/false/no/off/empty disables)."""
    return os.environ.get(DECIDED_VOICES_STAND_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


def _recorded_streams_carry_equal_time(rec: Record, run: StaffRun, cell_index: int,
                                       events: List[Dict[str, Any]]) -> bool:
    """ROADMAP 2.370 r2. Two voices the page has already decided stay two voices when each fills the same time.

    CONVENTION ASSUMED: a rest belongs to the voice it is printed for; a rest the record names as shared by both voices
    (`rests_in_every_voice`) is counted once for each. FALSIFIED IF a bar this keeps as two voices is one voice on the page.
    NOT CONFIRMED by Sean beyond judged over-full Brahms tile 12.

    ⚠️ WHY THE SETTLE STEP'S OWN COUNT CANNOT BE TRUSTED HERE. `voicing.split_events_into_voices` puts EVERY rest in BOTH streams
    (a V1 rendering convenience of the legacy writer, so each voice sums on its own bar): a workaround, not an engraving convention.
    Sean's 2026-11-17 ruling is that a rest printed once is written once. `Q.VOICES` has already said which stream each rest stands in
    and which few are shared (`rests_in_every_voice`); counting every rest in both overruled the record and made two equal voices
    look unequal.

    ⚠️ NEVER: only a DECIDED two-voice verdict acts; no note event may stand in two recorded streams (that straddle is the accounting
    control's refusal in `_recorded_voice_split` and stays); an event the verdict does not place, an empty stream or streams of
    unequal time keep today's behaviour. Nothing is decided here: the verdict was; this only stops the settle step undoing it.
    """
    v = rec.verdict(Q.VOICES, R_cell_key(run, cell_index))
    if not v or v["outcome"] != "decided":
        return False
    value = v["value"] or {}
    if int(value.get("n_voices") or 1) != 2:
        return False
    streams = [set(vs) for vs in (value.get("voices") or [])]
    if len(streams) != 2:
        return False
    in_both = set(value.get("rests_in_every_voice") or ())
    totals = [0, 0]
    seen = [0, 0]
    for ev in events:
        glyphs = {d.get("glyph") for d in (ev.get("noteheads") or [])}
        rest = ev.get("rest") or {}
        if rest.get("glyph"):
            glyphs.add(rest["glyph"])
        indices = {_glyph_index(g) for g in glyphs if g}
        hit = [i for i, st in enumerate(streams) if indices & st]
        if not hit or (len(hit) > 1 and not indices <= in_both):
            return False
        for i in hit:
            totals[i] += _event_units(ev, 720)
            seen[i] += 1
    return seen[0] > 0 and seen[1] > 0 and totals[0] == totals[1]


def _chords_whose_value_would_be_voted(
        runs: Dict[str, "StaffRun"], rec: Optional[Record] = None,
        stats: Optional[Dict[str, int]] = None) -> List[Dict[str, Any]]:
    """ROADMAP 2.89. REMOVE from every cell each notehead of a chord whose
    heads were written with DIFFERENT values, and return the removed heads.

    ⚠️⚠️ `voicing.group_chords_in_measure` gives a chord ONE value, the MODE
    of its members' (beats, type, dots) -- an argmax over a disagreement, which
    is "cannot tell" converted into an answer (CLAUDE.md rule 8, §4c: EXPORT
    refuses to argmax a narrowing). It was left open by 2.78: where
    `Q.STEM_VALUE` is DECIDED, `share_stem_value` has already restated every
    member to it (Sean: "no exceptions") and the members AGREE, so this finds
    nothing there; where the stem value is NARROWED the heads keep their own
    readings, and a decided whole on a stem (2.78 tile 9) was out-voted into
    whatever its stem-mates read, or out-voted them.

    ⚠️ NOTHING IS CHOSEN HERE EITHER. Every member of a disagreeing group is
    refused, none kept as "the majority's" -- a two-against-one vote is still
    a vote. The caller counts each under `chord_value_undecided`, so the
    accounting equality holds and the bar the heads leave is short, which the
    bar checks hold exactly as they hold any other unread content.

    ⚠️ AGREEMENT IS ON (beats, type, dots), the same triple the vote counts, so
    a group this leaves alone is a group the vote would have decided
    unanimously: it changes nothing for them.

    ROADMAP 2.375 (flag `OMR_CHORD_BY_STEM_INK`, default ON since 2026-12-01; `_settle_by_stem`): A CHORD IS THE HEADS ON ONE STEM. Which heads must share a
    value is decided by the stem they stand on, never by their place across the page; see `_settle_by_stem`.
    """
    from . import stem_ink_join as _SIJ
    by_stem = _SIJ.enabled()
    families: Dict[str, Dict[str, Any]] = {}
    if by_stem and rec is not None:
        from . import staff_family as _SF
        families = _SF.families_of_record(rec, [r.key for r in runs.values()])
    removed: List[Dict[str, Any]] = []
    for run in runs.values():
        for cell in run.cells.values():
            if not cell.detections:
                continue
            doomed: List[int] = []
            one_chord.bar_declines(bool(getattr(cell, "two_stems_declined", False)))
            for ev in _group_chords(cell.detections):
                heads = ev.get("noteheads") or ()
                if len(heads) < 2:
                    continue
                values = {(h.get("duration_beats"), h.get("duration_type"),
                           h.get("dots")) for h in heads}
                if len(values) > 1 and _is_string_stop(heads):
                    # ROADMAP 2.306 / 2.78 (`OMR_STRING_STOPS_OWN_VALUE`, Sean 2026-11-21): a string staff's stem whose heads each READ their
                    # own length -- written sounding together, each with its own length (`_order_string_stops`), never held, never voted
                    _mark_string_stop_guesses(heads)
                    continue
                if len(values) > 1 and by_stem:
                    doomed.extend(_settle_by_stem(heads, (families.get(run.key) or {}).get("family"), stats))
                    continue
                if len(values) > 1:
                    doomed.extend(id(h) for h in heads)
            if not doomed:
                continue
            gone = set(doomed)
            # ROADMAP 2.306 two-voice piece: a unison head and its second voice (`export_unison`'s twin) are ONE printed head. Where either
            # voice stands in a group whose values disagree, both are held -- never one voice written and the other held -- and the head is
            # returned once (the twin is no row of the log).
            pair_of = {}
            for d in cell.detections:
                if d.get("unison_head") or d.get("unison_twin"):
                    pair_of.setdefault(d.get("glyph"), []).append(id(d))
            for ids in pair_of.values():
                if gone & set(ids):
                    gone |= set(ids)
            kept = [d for d in cell.detections if id(d) not in gone]
            removed.extend(d for d in cell.detections if id(d) in gone and not d.get("unison_twin"))
            cell.detections[:] = kept
    one_chord.bar_declines(False)
    return removed


#: ROADMAP 2.375: the GUESSED rule word of a head on a string staff's stem, written with its own value, that shows no dot while a stem-mate of the
#: same head value shows one (Sean 2026-11-30, "Not necessarily": the dot is never given to it; the dotted reading stays a candidate).
STEM_CHORD_DOT_RULE = "string_stem_mate_dotted"


def _beam_levels_of(h: Dict[str, Any]) -> int:
    """How many beams or flag hooks a head's written value carries (eighth 1, sixteenth 2; a quarter or longer 0), from its type."""
    return {"eighth": 1, "16th": 2, "32nd": 3, "64th": 4}.get(str(h.get("duration_type")), 0)


def _settle_by_stem(heads: Sequence[Dict[str, Any]], family: Optional[str], stats: Optional[Dict[str, int]] = None) -> List[int]:
    """ROADMAP 2.375 (`OMR_CHORD_BY_STEM_INK`). `heads`: one x-group of a bar whose written values differ. Returns the ids of the heads to HOLD
    (counted `chord_value_undecided` by the caller, exactly as 2.89); every other head is written.

    A CHORD IS THE HEADS ON ONE STEM (`stem_id`, the head's DECIDED `Q.HEAD_STEM`):
      * a head whose stem is not known is not known to be in the chord: it is held (as 2.89 holds it), and only it -- the heads that do stand on
        a stem are judged by their stem below, each on its OWN reading (a guessed value beside a held head is held too);
      * heads on DIFFERENT stems are two voices, never one chord: `group_chords_in_measure` (2.314 `keep_stems_apart`) already parts two stems
        whose values differ, so a group still holding two stems is held whole (nothing forced here);
      * ONE stem on a STRING staff (page-facts 2026-11-21: notes printed together may differ in length): each head is written with its own
        decided value, the chord lasting as long as its longest note (`_order_string_stops`). A dot-less head whose stem-mate of the same head
        value has a dot keeps its own reading, written GUESSED with the dotted one as a candidate -- never given the dot (Sean 2026-11-30).
        Heads that differ in beams or flags are held: those hang at the stem's tip and are the stem's;
      * ONE stem on a woodwind or brass staff, or a staff whose family is not known: the stem's one value is `Q.STEM_VALUE`'s to decide, and
        where it did not the heads still differ -- held, as today (the abstention counted by family).
    """
    st = stats if stats is not None else {}

    def count(word: str, n: int = 1) -> None:
        st["stem_chord_" + word] = st.get("stem_chord_" + word, 0) + n

    unknown = [h for h in heads if not h.get("stem_id")]
    known = [h for h in heads if h.get("stem_id")]
    hold: List[int] = [id(h) for h in unknown]
    if unknown:
        count("held_stem_not_known", len(unknown))
        # beside a held head, a head is written only on its OWN reading: a value that is a guess (written blue; e.g. lent by its stem from a
        # hollow partner, Litolff p12 0/2/5/3, Sean: a quarter) is held with it, as 2.89 held the whole group
        lent = [h for h in known if h.get("guess")]
        if lent:
            count("held_guess_beside_an_unknown_stem", len(lent))
            hold += [id(h) for h in lent]
            known = [h for h in known if not h.get("guess")]
    if len(known) < 2:
        return hold
    stems = {h["stem_id"] for h in known}
    vals = {(h.get("duration_beats"), h.get("duration_type"), h.get("dots")) for h in known}
    if len(vals) < 2:
        count("written_one_stem_agrees", len(known))
        return hold
    if len(stems) > 1:
        count("held_two_stems_differ", len(known))
        return hold + [id(h) for h in known]
    from . import staff_family as _SF
    if family != _SF.STRINGS:
        count("held_one_stem_differs_" + (family or _SF.UNKNOWN), len(known))
        return hold + [id(h) for h in known]
    if len({_beam_levels_of(h) for h in known}) > 1:
        # the beams and flags hang at the stem's TIP: they are the stem's, never one note's (Brahms p2 1/10/0, Sean: four eighths; one head
        # read an eighth, three read quarters with the flag unread). Held, never written as different lengths.
        count("held_string_stem_levels_differ", len(known))
        return hold + [id(h) for h in known]
    for h in known:
        h["stem_chord_own_value"] = True
        _decided("_settle_by_stem", h.get("glyph"), "keeps its own value (%s)" % h.get("duration_type"), None, "a string staff: the notes on one stem may differ in value")
        if int(h.get("dots") or 0):
            continue
        dotted = [m for m in known if m is not h and int(m.get("dots") or 0) > 0 and m.get("duration_type") == h.get("duration_type")]
        if dotted:
            m = dotted[0]
            if _add_guess(h, {"stage": "EXPORT", "rule": STEM_CHORD_DOT_RULE, "quantity": Q.DURATION,
                              "candidates": [{"beats": h.get("duration_beats"), "dots": 0, "support": 2.0},
                                             {"beats": m.get("duration_beats"), "dots": m.get("dots"), "support": 1.0}],
                              "chosen": {"beats": h.get("duration_beats"), "dots": 0}}, "stem_chord_dot"):
                count("written_dot_not_shared_guessed")
    count("written_string_own_values", len(known))
    return hold


#: ROADMAP 2.449 (`OMR_STRING_CHORD_REPRINT`, default ON since 2026-12-12, Sean "Land both"; deny-list: unset = ON, 0/false/no/off/empty disables). Sean 2026-12-12 (page-facts, stem / string staff entry):
#: a string chord whose printed notes differ in length is REPRINTED AS PRINTED -- ONE chord on one stem lasting its longest printed note (a
#: double/triple/quadruple stop); the shorter notes keep their printed look (a black head on the chord's longer value, no dot where none is
#: printed); never a second voice, never an invented rest.
STRING_CHORD_REPRINT_ENV = "OMR_STRING_CHORD_REPRINT"


def string_chord_reprint_enabled() -> bool:
    """ROADMAP 2.449, `OMR_STRING_CHORD_REPRINT`, default ON since 2026-12-12."""
    return os.environ.get(STRING_CHORD_REPRINT_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _string_stem_writes_own_values(heads: Sequence[Dict[str, Any]], family: Optional[str]) -> bool:
    """True where `_settle_by_stem` WRITES this group as one string stop whose notes differ in length: every head on one known stem, the staff
    a string staff, the values differing, the beams and flags the same (they hang at the stem's tip). Pure."""
    from . import staff_family as _SF
    if len(heads) < 2 or family != _SF.STRINGS:
        return False
    if any(not h.get("stem_id") for h in heads) or len({h["stem_id"] for h in heads}) != 1:
        return False
    if len({(h.get("duration_beats"), h.get("duration_type"), h.get("dots")) for h in heads}) < 2:
        return False
    return len({_beam_levels_of(h) for h in heads}) == 1


def _settle_string_stems_first(rec: Record, runs: Dict[str, "StaffRun"], stats: Optional[Dict[str, int]] = None) -> None:
    """ROADMAP 2.449 (`OMR_STRING_CHORD_REPRINT`). A STRING CHORD LASTS AS LONG AS ITS LONGEST PRINTED NOTE, and every step that times the bar
    must know it.

    Cause (2.449): `_settle_by_stem` (2.375) marks a string stem whose notes differ in length, and `_order_string_stops` then times the chord by
    its longest note -- but only inside 2.89's refusal, which runs AFTER `_decide_two_stems_bars` has already timed every bar. Until then the
    chord was timed by its LOWEST note (`_event_units` reads the chord's first head, and the chord is grouped lowest first), so a bar holding a
    triple stop whose undotted bottom note stands first came up short (Brahms 5/1/10/6: the two-voice bar was declined and written as the old
    split, its two eighth rests in both voices). Here the same marking is done once, before any bar is timed. Never on a wind, brass or unknown
    staff, never where a head's stem is not known, never where beams or flags differ (held, as 2.375 holds them)."""
    if not string_chord_reprint_enabled():
        return
    from . import stem_ink_join as _SIJ
    if not _SIJ.enabled():
        return
    from . import staff_family as _SF
    st = stats if stats is not None else {}
    families = _SF.families_of_record(rec, [r.key for r in runs.values()])
    one_chord.bar_declines(False)
    for run in runs.values():
        family = (families.get(run.key) or {}).get("family")
        if family != _SF.STRINGS:
            continue
        for cell in run.cells.values():
            if not cell.detections:
                continue
            for ev in _group_chords(cell.detections):
                heads = list(ev.get("noteheads") or ())
                if _string_stem_writes_own_values(heads, family):
                    st["string_chord_settled_before_the_bar_is_timed"] = st.get("string_chord_settled_before_the_bar_is_timed", 0) + 1
                    _settle_by_stem(heads, family, st)


#: a value whose printed head is black (filled): a quarter or shorter
_BLACK_HEAD_TYPES = ("quarter", "eighth", "16th", "32nd", "64th", "128th")


def _string_chord_reprint(ev: Dict[str, Any], head: Dict[str, Any]) -> Optional[Tuple[str, bool]]:
    """ROADMAP 2.449: where `head` is a shorter note of a string chord written as printed, (the chord's `<type>`, whether its head needs
    `<notehead filled="yes">`), else None. Its `<duration>` is the chord's; its dots stay its own."""
    if not (string_chord_reprint_enabled() and ev.get("string_stop_mixed")):
        return None
    if float(head.get("duration_beats") or 0) >= float(ev.get("duration_beats") or 0):
        return None
    chord_type = ev.get("duration_type") or head.get("duration_type")
    return chord_type, str(head.get("duration_type")) in _BLACK_HEAD_TYPES      # its printed head is black: said so, whatever the chord's type


_NOTEHEAD_BEFORE = re.compile(r"\n(\s*)(<beam |<notations>|</note>)")


def _with_filled_notehead(xml: str) -> str:
    """Put `<notehead filled="yes">normal</notehead>` in its schema place: after type/dot/accidental/time-modification, before beam/notations."""
    return _NOTEHEAD_BEFORE.sub(lambda m: "\n" + m.group(1) + ("  " if m.group(2) == "</note>" else "")
                                + '<notehead filled="yes">normal</notehead>\n' + m.group(1) + m.group(2), xml, count=1)


def _decide_two_stems_bars(rec: Record, runs: Dict[str, "StaffRun"]) -> None:
    """ROADMAP 2.314 r4: decide ONCE per bar, on the bar's full heads, whether `OMR_TWO_STEMS_TWO_NOTES` may write it
    (`_two_stems_bar_adds_up`), and keep the answer on the cell (`two_stems_declined`). Decided BEFORE 2.89's value refusal, because that
    refusal groups the heads too: a declined bar must lose exactly the heads flag OFF loses, or it is not written as OFF writes it. The meter is
    the run's own, carried bar to bar as the writer carries it. Flag off: nothing is set."""
    if not one_chord.stems_apart_enabled():
        return
    one_chord.bar_declines(False)
    divs = _divisions([list(runs.values())])
    for run in runs.values():
        in_force = None
        for idx in range(run.n_measures):
            meter = _meter_dict(meter_at(run.meter, idx))
            if meter is not None:
                in_force = meter
            cell = run.cells.get(idx)
            if cell is None or not cell.detections:
                continue
            cell.two_stems_declined = not _two_stems_bar_adds_up(rec, run, idx, cell, in_force, divs)


def _two_stems_declined(rec: Record, run: StaffRun, cell_index: int, cell: Optional[Cell],
                        judged: Optional[Dict[str, Any]], divisions: int) -> bool:
    """The bar's decline as `_decide_two_stems_bars` kept it; a cell it never saw (no heads then) is asked now."""
    if cell is not None and getattr(cell, "two_stems_declined", None) is not None:
        return bool(cell.two_stems_declined)
    return not _two_stems_bar_adds_up(rec, run, cell_index, cell, judged, divisions)


def marks_census(rec: Record, fates: Dict[str, str]) -> Dict[str, Any]:
    """ROADMAP 2.58b: per family, how many PHYSICAL MARKS (`Q.MARK_GROUP`
    groups) were written once, counted under a reason, or written more than
    once -- with an `unaccounted` bucket a test requires EMPTY.

    ⚠️ ONLY FAMILIES `_place_notes` PLACES (notehead, rest) HAVE A PER-MARK
    FATE; accidentals are folded into the note they stand before in another
    function, so for them this reports the gathered marks and how many were
    detected more than once and says plainly that the export fate is not
    tracked per mark. Empty when the record carries no `Q.MARK_GROUP` rows.
    """
    members: Dict[str, List[str]] = {}
    family: Dict[str, str] = {}
    for o in rec.obs_of(Q.MARK_GROUP):
        members.setdefault(o["value"], []).append(o["subject"])
        family[o["value"]] = (o.get("detail") or {}).get("family", "?")
    out: Dict[str, Dict[str, Any]] = {}
    for gid, subs in members.items():
        fam = family[gid]
        row = out.setdefault(fam, {
            "marks": 0, "detected_more_than_once": 0, "written_once": 0,
            "counted_under_a_reason": 0, "written_more_than_once": 0,
            "unaccounted": 0, "reasons": collections.Counter(),
            "export_fate_tracked": fam in ("notehead", "rest")})
        row["marks"] += 1
        if len(subs) > 1:
            row["detected_more_than_once"] += 1
        if not row["export_fate_tracked"]:
            continue
        got = [fates.get(sub) for sub in subs]
        if any(g is None for g in got):
            row["unaccounted"] += 1
            continue
        w = sum(1 for g in got if g.startswith("written"))
        if w == 1:
            row["written_once"] += 1
        elif w == 0:
            row["counted_under_a_reason"] += 1
            row["reasons"][collections.Counter(got).most_common(1)[0][0]] += 1
        else:
            row["written_more_than_once"] += 1
    for row in out.values():
        row["reasons"] = dict(row["reasons"])
    return out


def _box_iou(a: Sequence[float], b: Sequence[float]) -> float:
    ix0, iy0 = max(a[0], b[0]), max(a[1], b[1])
    ix1, iy1 = min(a[2], b[2]), min(a[3], b[3])
    if ix1 <= ix0 or iy1 <= iy0:
        return 0.0
    inter = (ix1 - ix0) * (iy1 - iy0)
    ua = ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1])
          - inter)
    return inter / ua if ua > 0 else 0.0


#: The overlap above which two boxes of one family are ONE physical mark
#: (the same figure `gather` groups on for ROADMAP 2.58b).
SAME_INK_IOU = 0.3


def _notehead_page_boxes(rec: Record) -> Dict[Tuple[int, int, int],
                                              List[List[float]]]:
    """Every notehead's page box, by (page, system, staff) it was FOUND on."""
    out: Dict[Tuple[int, int, int], List[List[float]]] = {}
    for o in rec.obs_of(Q.GLYPH_BOX):
        sub = o["subject"]
        s = _parse_subject(sub)
        if s["glyph"] is None or not rec.obs(Q.NOTEHEAD_CLASS, sub):
            continue
        box = _page_box_of(o)
        if box is None:
            continue
        out.setdefault((s["page"] or 0, s["system"] or 0, s["staff"] or 0),
                       []).append(box)
    return out


_SHARPS_ORDER = ("F", "C", "G", "D", "A", "E", "B")


def _key_alteration_for(pitch: Optional[str], fifths: Any) -> Optional[str]:
    """The key signature's alteration of this letter, or None.

    The same rule `consequences.respell_accidental` applies, spelled for a
    pitch that is already on the staff whose key is `fifths`."""
    if not pitch or not isinstance(fifths, int) or not fifths:
        return None
    altered = set(_SHARPS_ORDER[:fifths] if fifths > 0
                  else list(reversed(_SHARPS_ORDER))[:abs(fifths)])
    return ("#" if fifths > 0 else "b") if pitch[0] in altered else None


#: Detector classes whose box, holding a relocation candidate's centre, says the ink is THAT mark, not a head owned elsewhere.
_OTHER_MARK_PREFIXES = ("clef", "key", "accidental", "flag", "tremolo", "dynamic")


def _other_mark_boxes(rec: Record) -> Dict[int, List[Tuple[str, List[float]]]]:
    """Per page, the page boxes of marks that are not heads (`_OTHER_MARK_PREFIXES`) and of every printed word
    (`Q.DIRECTION_WORD`). Read once per export, only with `OMR_RELOCATE_AT_EXPORT` on."""
    out: Dict[int, List[Tuple[str, List[float]]]] = {}
    for o in rec.obs_of(Q.GLYPH_BOX):
        v = o.get("value")
        name = str(v[0] if isinstance(v, (list, tuple)) and v else v or "")
        kind = ("mark" if name.startswith(_OTHER_MARK_PREFIXES)
                else "ledger" if name.startswith("ledgerLine") else None)
        if kind is None:
            continue
        box = _page_box_of(o)
        if box is not None:
            out.setdefault(_parse_subject(o["subject"])["page"] or 0, []).append((kind, box))
    # a READ word is printed text. A word BLOCK the text reader found but could not read (an abstention) is loose -- on
    # Litolff p8 one holds a real far head and its ledger lines beside "sempre" -- so it names the ink text only where no
    # ledger line touches the head (Brahms p14: the "se" of an unread "sempre" boxed as a head, no ledger line near it).
    for o in rec.obs_of(Q.DIRECTION_WORD):
        box = _page_box_of(o)
        m = re.match(r"^[a-z_]+/(\d+)", str(o.get("subject") or ""))
        if box is not None and m:
            out.setdefault(int(m.group(1)), []).append(("mark", box))
    for o in (rec.abstentions or ()):
        if o.get("quantity") != Q.DIRECTION_WORD:
            continue
        box = _page_box_of(o)
        m = re.match(r"^[a-z_]+/(\d+)", str(o.get("subject") or ""))
        if box is not None and m:
            out.setdefault(int(m.group(1)), []).append(("unread_word", box))
    return out


def _inside_another_mark(box: Sequence[float], page: int,
                         other_marks: Dict[int, List[Tuple[str, List[float]]]]) -> bool:
    """Is the head's centre inside another named mark (or a READ word), or inside an unread word block with no ledger line
    touching the head?"""
    cx, cy = (box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0
    marks = other_marks.get(page, ())
    if any(k == "mark" and b[0] <= cx <= b[2] and b[1] <= cy <= b[3] for k, b in marks):
        return True
    if not any(k == "unread_word" and b[0] <= cx <= b[2] and b[1] <= cy <= b[3] for k, b in marks):
        return False
    return not any(k == "ledger" and b[0] <= box[2] + 2 and b[2] >= box[0] - 2 and b[1] <= box[3] + 2 and b[3] >= box[1] - 2
                   for k, b in marks)


def _not_a_head_owned_elsewhere(rec: Record, sub: str, box: Optional[Sequence[float]], page: int,
                                other_marks: Dict[int, List[Tuple[str, List[float]]]]) -> Optional[str]:
    """Why a box another staff owns is not a note at all, or None. (2) A notehead by its OWN ink: `Q.HEAD_INK` read hollow or
    filled (one head-sized oval), never a box that only looks like one -- on the frozen sample the boxes owned elsewhere
    include clef parts, slashes, flags, key flats and letters. (3) Its ink is not a mark another reader has named: its centre
    inside a clef, key-signature, accidental, flag, tremolo or dynamic box, or a printed word (Brahms p5 the bass clef's dot,
    p12 a Fag. key flat, p14 the e of "sempre")."""
    hi = rec.obs(Q.HEAD_INK, sub)
    if not hi or hi[-1].get("value") not in ("hollow", "filled"):
        return "relocation_not_a_head_by_ink"
    if box is not None and _inside_another_mark(box, page, other_marks):
        return "relocation_on_another_mark"
    return None


def _beyond_owner_view(rec: Record, owner: str, seen_on: str, box: Sequence[float],
                       spacing: Optional[float]) -> Optional[bool]:
    """Does the head's centre lie past the reach of the owner's own bar view? The reach is `measure_extractor`'s own rule
    (`_build_measure_cell.grown`): `PAD_*_STAFF_LINES` (4) spaces past the outer line, `PAD_MAX_STAFF_LINES` (6) where the
    gap to the staff that saw the head, less `CELL_NEIGHBOUR_CLEARANCE_SPACES`, leaves room for 6. None where a staff's lines
    or spacing are not on the record."""
    from .. import measure_extractor as ME

    def lines(key):
        rows = rec.obs(Q.STAFF_LINES, key)
        v = rows[-1]["value"] if rows else None
        try:
            return (min(float(y) for y in v), max(float(y) for y in v)) if v else None
        except (TypeError, ValueError):
            return None
    own, nb = lines(owner), lines(seen_on)
    if own is None or nb is None or not spacing:
        return None
    cy = (box[1] + box[3]) / 2.0
    below = cy > own[1]
    gap = ((nb[0] - own[1]) if below else (own[0] - nb[1])) / spacing
    reach = (ME.PAD_MAX_STAFF_LINES if gap - ME.CELL_NEIGHBOUR_CLEARANCE_SPACES >= ME.PAD_MAX_STAFF_LINES
             else (ME.PAD_BELOW_STAFF_LINES if below else ME.PAD_ABOVE_STAFF_LINES))
    out = ((cy - own[1]) if below else (own[0] - cy)) / spacing
    return out > reach


def _owner_in_mark_group(rec: Record, sub: str, owner: str) -> bool:
    """Does this mark's own group (`Q.MARK_GROUP`, the same ink seen from two cells) hold a member filed on `owner`?"""
    for g in rec.obs(Q.MARK_GROUP, sub):
        for m in (g.get("detail") or {}).get("members") or ():
            if m != sub and isinstance(m, str) and m.startswith("glyph/") \
                    and "staff/" + "/".join(m.split("/")[1:4]) == owner:
                return True
    return False


def _relocated_value_disagrees(cell: "Cell", det: Dict[str, Any], spacing: Optional[float] = None) -> bool:
    """Would `det`, put in `cell`, join a chord whose other heads were written with a different (beats, type, dots)?
    The same grouping and the same triple 2.89 uses (`_group_chords`), asked BEFORE the head is added. And, because the
    grouping keeps two stem directions apart: does a head of the owner's stand in the same column (page x within
    `RELOCATE_COLLISION_SPACES`) with another value? (Brahms p4 m27: the far head of a horn chord read a quarter from the
    neighbour's view, its stem mate an eighth from its flag; written, the two were split into two voices.)"""
    mine = (det.get("duration_beats"), det.get("duration_type"), det.get("dots"))
    b = det.get("bbox_page")
    if b is not None and spacing:
        cx = b[0] + b[2] / 2.0
        for d in cell.detections:
            e = d.get("bbox_page")
            if (d.get("category") == "notehead" and e is not None
                    and abs(e[0] + e[2] / 2.0 - cx) < RELOCATE_COLLISION_SPACES * spacing
                    and (d.get("duration_beats"), d.get("duration_type"), d.get("dots")) != mine):
                return True
    trial = list(cell.detections) + [det]
    for ev in _group_chords(trial):
        heads = ev.get("noteheads") or ()
        if not any(h is det for h in heads):
            continue
        return any(h is not det and (h.get("duration_beats"), h.get("duration_type"), h.get("dots")) != mine
                   for h in heads)
    return False


def _plan_relocation(rec: Record, runs: Dict[str, StaffRun],
                     o: Dict[str, Any], s: Dict[str, Optional[int]],
                     sub: str, owner: str,
                     twin_index: Dict[Tuple[int, int, int], List[List[float]]],
                     other_marks: Optional[Dict[int, List[Tuple[str, List[float]]]]] = None
                     ) -> Any:
    """Where a head owned by another staff would be written.

    Returns None when the owner HOLDS a copy (the classic refusal stands), a
    reason string when the head cannot be placed (a named refusal), or
    `{"owner", "cell", "bbox"}`.

    ⚠️ EVERY STEP THAT CANNOT BE ANSWERED IS A NAMED REFUSAL, NEVER A GUESS:
    no page box, no cell on the owner staff at that x, no frame to re-express
    the box in, and -- the one that matters -- a PITCH verdict that is not
    `move_glyph`'s, because a pitch still on the staff the head was CUT from is
    the documented 263-edit failure.
    """
    box = _page_box_of(o)
    if box is None or not isinstance(owner, str):
        return "relocation_no_page_box"
    # ⚠️ NOT `_parse_subject`: the stage-review probes wrap it to learn WHICH
    # subject a refusal belongs to ("the last one parsed"), and parsing the
    # OWNER here would hand them the wrong row.
    pg, sy, st = (int(v) for v in owner.split("/")[1:4])
    own = {"page": pg, "system": sy, "staff": st}
    okey = (pg, sy, st)
    for twin in twin_index.get(okey, ()):
        if _box_iou(box, twin) > SAME_INK_IOU:
            return None                      # the owner holds it: classic drop
    # 2026-11-22 (lane-owner-writes). THE RULE, as a musician says it: a note belongs to the staff its ledger lines climb from,
    # and it is written there once, with the chord on its stem. Four tests, in this order:
    # (1) the owner holds this ink already when the mark's own group (`Q.MARK_GROUP`, the same ink seen by two cells) has a
    #     member filed on the owner -- a box that overlaps too little for the IoU test above is still the same mark;
    if _owner_in_mark_group(rec, sub, owner):
        return None
    # (2) it is a notehead by its OWN ink, and (3) its ink is not a mark another reader has named (`_not_a_head_owned_elsewhere`)
    why = _not_a_head_owned_elsewhere(rec, sub, box, s.get("page") or 0, other_marks or {})
    if why is not None:
        return why
    run = runs.get(owner)
    if run is None or not run.cell_boxes:
        return "owner_staff_has_no_measures"
    # (3b) THE CAUSE: each bar is read from a view that reaches a fixed distance past its own staff
    #     (`measure_extractor._build_measure_cell`: 4 spaces, 6 where the gap to the neighbour leaves room), so a head farther
    #     out was never shown to its owner and only the neighbour's view saw it. A head INSIDE the owner's own view that the
    #     owner drew no box for is a different case (on the frozen sample all six such Litolff boxes were a ledger stroke or a
    #     tie end beside a head the owner wrote, or a head read a step off) -- it stays dropped, counted under its own name.
    reach = _beyond_owner_view(rec, owner, _staff_key(s["page"] or 0, s["system"] or 0, s["staff"] or 0), box, run.spacing)
    if reach is None:
        return "relocation_no_frame"
    if not reach:
        return "relocation_inside_owner_view"
    pv = rec.verdict(Q.PITCH, sub)
    if pv is None or pv.get("decider") != "move_glyph":
        return "relocation_not_repitched"
    # (4) the ledger lines name the owner and place the head (page-facts: a far head's position is its ledger lines only,
    #     "there is no far note without one"): `move_glyph` pitched it from the ledger reading toward the owner. A head the
    #     ledger lines do not place is HELD and its bar marked on the staff that saw it -- never written from a geometry step.
    if pv.get("reason") != "reowned_by_ledger_reading":
        return "relocation_owner_not_by_ledgers"
    cx = (box[0] + box[2]) / 2.0
    hits = [(abs((cb[0] + cb[2]) / 2.0 - cx), ci, cb)
            for ci, cb in run.cell_boxes.items() if cb[0] <= cx <= cb[2]]
    if not hits:
        return "relocation_no_cell_at_x"
    _, ci, cb = min(hits)
    css = rec.obs(Q.CELL_STAFF_SPACE,
                  f"cell/{own['page'] or 0}/{own['system'] or 0}/"
                  f"{own['staff'] or 0}/{ci}")
    unit = css[-1]["value"] if css else None
    if (not run.spacing or not isinstance(unit, (int, float))
            or unit <= 0):
        return "relocation_no_frame"
    up = float(unit) / float(run.spacing)
    return {"owner": owner, "cell": ci,
            "bbox": [(box[0] - cb[0]) * up, (box[1] - cb[1]) * up,
                     (box[2] - box[0]) * up, (box[3] - box[1]) * up]}


def _near_existing_head(cell: "Cell", det: Dict[str, Any],
                        spacing: Optional[float]) -> bool:
    """Is a notehead the cell already holds within `RELOCATE_COLLISION_SPACES`
    staff spaces of `det`, in page pixels, on BOTH axes?"""
    b = det.get("bbox_page")
    if b is None or not spacing:
        return False
    cx, cy = b[0] + b[2] / 2.0, b[1] + b[3] / 2.0
    lim = RELOCATE_COLLISION_SPACES * spacing
    for d in cell.detections:
        if d.get("category") != "notehead" or not d.get("bbox_page"):
            continue
        e = d["bbox_page"]
        if (abs(e[0] + e[2] / 2.0 - cx) < lim
                and abs(e[1] + e[3] / 2.0 - cy) < lim):
            return True
    return False


def _page_box_of(o: Dict[str, Any]) -> Optional[List[float]]:
    """One observation's page rectangle, CORNERS, or None.

    ⚠️ None is a real answer and must stay one: `gather` DECLINES a page box
    for a cell it cannot place (`frame_note`) rather than defaulting to the
    cell frame, and a consumer that substituted a canonical box here would be
    comparing lengths that were never in the same units -- the fault that made
    `Q.ONSET_COLUMN` report 1,062 columns of nothing.
    """
    box = (o.get("detail") or {}).get("bbox_page_px")
    if not box or len(box) != 4:
        return None
    return [float(v) for v in box]


def _corners_to_wh(box: Optional[Sequence[float]]) -> Optional[List[float]]:
    """`[x0, y0, x1, y1]` -> `[x, y, w, h]`. The one place the two spellings
    of a rectangle meet, so no second reader can get the conversion wrong."""
    if box is None:
        return None
    x0, y0, x1, y1 = (float(v) for v in box)
    return [x0, y0, x1 - x0, y1 - y0]


def _page_arc_plan(rec: Record) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.274 step 2 (`OMR_PAGE_ARC_WRITE`, default ON): the witnessed page-ink runs the record's `Q.PAGE_ARC_BINDING` verdicts bound (`page_arc_bind.plan_of`), or
    None with the flag OFF or a record that holds none. Reads the record only, through the one reader (`_arc_reading`, ROADMAP 2.536)."""
    return _arc_reading(rec)["plan"]


def _arc_reading(rec: Record) -> Dict[str, Any]:
    """ROADMAP 2.536: THE ONE EXPORT READER OF 'TIE OR SLUR, AND BETWEEN WHICH HEADS'. The old path (`Q.TIE_PAIR`, `Q.ARC_KIND`'s page binding) and the new one
    (`Q.PAGE_ARC_BINDING`'s page-ink runs) meet HERE and nowhere else; `_place_arcs`, `_page_bound_slurs`, `_pair_arcs` and `_decide_wind_voice_bars` read the
    answer through this function, so no two of them can combine the two paths differently (2.530's lesson: a value decided once is asked for through one function).

    Returns, read fresh on every call (the caller may change what it is given):
    - `plan`: the page-ink runs (`page_arc_bind.plan_of`), or None with `OMR_PAGE_ARC_WRITE` off or no `Q.PAGE_ARC_BINDING` verdict;
    - `record_ties`: the tie links the RECORD names (`Q.TIE_PAIR`, as `_record_tie_pairs`), or None where it names none;
    - `ties`: the links the FILE is to write -- `record_ties` less a pair whose box a written run replaced and an old box pairing (2.305 r9), plus each
      written page-ink tie -- or None where the record names none (the caller pairs the old way);
    - `pa_ties`: `{(start, stop): run row}` of the page-ink ties added to `ties`;
    - `slurs`: every slur curve bound at both ends -- the detector curves' (`_page_bound_slurs`) then the written page-ink runs' (`page_arc/<row>`);
    - `counts`: `(counter, n)` in the order `_pair_arcs` files them."""
    plan = None
    if _page_arc_bind.write_enabled():
        standing_runs = [v for v in rec.verdicts_of(Q.PAGE_ARC_BINDING) if rec.verdict(Q.PAGE_ARC_BINDING, v["subject"]) is v]
        if standing_runs:
            details = [v.get("detail") or {} for v in standing_runs]
            if _arc_claim.tie_same_sounding_enabled():
                details = [_kind_unread_same_pitch_runs(rec, d) for d in details]
            plan = _page_arc_bind.plan_of(details)
    standing_pairs = [v for v in rec.verdicts_of(Q.TIE_PAIR) if rec.verdict(Q.TIE_PAIR, v["subject"]) is v]
    record_ties = _tie_pairs_from(standing_pairs)
    ties = _tie_pairs_from(standing_pairs)
    slurs = _page_bound_slurs(rec, plan)
    pa_ties: Dict[Tuple[str, str], str] = {}
    counts: List[Tuple[str, int]] = []
    if plan is not None:
        if ties is not None:
            n = 0
            for key in list(ties["pairs"]):
                if any(a in plan["replaced"] for a in ties["pairs"][key]):
                    if _slur_over_this_tie_only(plan, key, ties["pairs"][key]):
                        counts.append(("tie_kept_under_its_slur", 1))
                        continue
                    del ties["pairs"][key]
                    n += 1
            counts.append(("page_arc_tie_pairs_replaced", n))
            counts.append(("old_tie_pairing_retired", _retire_old_tie_pairs(ties)))
        n = 0
        n_merged = 0
        for r_ in plan["written"]:
            if r_["kind"] == "slur":
                slurs["page_arc/%s" % r_["row"]] = {"start": str(r_["start"]), "stop": str(r_["stop"]), "pieces": 1}
                if _page_arc_bind.stem_to_stem_marked_enabled() and _page_arc_bind.touches_only_stems(r_):
                    # ROADMAP 2.595 r7 (`OMR_ARC_STEM_TO_STEM_MARKED`): a stroke that touches no head, only two stems (a beam, a hairpin's leg) -- drawn with
                    # its kind unread, never plain
                    slurs["page_arc/%s" % r_["row"]].update(unread_kind=True, unread_words=True)
                    counts.append(("page_arc_stem_to_stem_drawn_unread", 1))
            elif ties is None:
                n += 1                    # a record with no `Q.TIE_PAIR` verdict pairs ties the old way: not ours to add to
            else:
                key = (str(r_["start"]), str(r_["stop"]))
                if key in pa_ties:
                    # ROADMAP 2.595 r3 (map entry 1): a SECOND written page-ink run on the same two notes -- two printed arcs (a chord's two ties on a unison head,
                    # a tie and a slur) or one curve traced twice -- merged into one tie. Counted always; with `OMR_ARC_TWO_RUNS_ONE_PAIR_MARKED` its first note says
                    # `arc: tie or slur unread` (never silent; which it is, is not read here)
                    ties.setdefault("merged_runs", {})[key] = ties.get("merged_runs", {}).get(key, 1) + 1
                    n_merged += 1
                ties["pairs"].setdefault(key, []).extend(r_["witnesses"])
                pa_ties[key] = str(r_["row"])
        counts.append(("page_arc_tie_no_record_pairing", n))
        counts.append(("page_arc_two_runs_one_note_pair", n_merged))
        if _page_arc_bind.unread_kind_drawn_enabled():
            # ROADMAP 2.595 r3 (`OMR_ARC_UNREAD_KIND_DRAWN`): a run bound at both ends whose kind is unread is drawn as an arc with its kind open (dashed, unread
            # red: `_dashed_unread_slurs`); its first note keeps the words `arc: tie or slur unread` (2.343). Only where both ends are bound notes.
            n = 0
            for r_ in plan["runs"]:
                if r_.get("kind_unread") and r_.get("start") and r_.get("stop") and r_.get("row") is not None and str(r_["start"]) != str(r_["stop"]):
                    # `drawn_only`: a MARK added by this switch -- it never moves a note (r10: `_decide_wind_voice_bars` does not let it give a bar back)
                    slurs["page_arc/%s" % r_["row"]] = {"start": str(r_["start"]), "stop": str(r_["stop"]), "pieces": 1, "unread_kind": True,
                                                         "drawn_only": True}
                    n += 1
            counts.append(("page_arc_kind_unread_runs_to_draw", n))
    hct = _held_chord_tie_pairs(rec)
    if hct:
        # ROADMAP 2.672 (`OMR_HELD_CHORD_ON_ONE_STEM_TIES_BOTH`, default ON, landed 2026-12-26): the guessed tie of a held chord's other note joins the file's ties (blue through
        # `_arc_follows_guess_index`); never over a pair already named; each one not written counted by its word
        n = 0
        for key, _e, why in hct:
            if why:
                counts.append((why, 1))
            elif ties is not None and key not in ties["pairs"]:
                ties["pairs"][key] = []
                n += 1
        counts.append(("held_chord_tie_pairs_added", n))
    return {"plan": plan, "record_ties": record_ties, "ties": ties, "pa_ties": pa_ties, "slurs": slurs, "counts": counts}


def _slur_over_this_tie_only(plan: Dict[str, Any], key: Tuple[str, str], boxes: Sequence[str]) -> bool:
    """ROADMAP 2.595 r5 (`OMR_ARC_END_WHERE_ITS_INK_ENDS`). THE RULE (page-facts: of stacked arcs the nearer is the tie; Sean 2026-12-17: "it is very common
    for there to be ties and slurs together"): a tie box that lies under the ink of a written SLUR which starts at the tie's first note and ends at another note
    (one bound where its ink ends, `ink_ends_in_column`) is the tie under that slur, not the slur's own ink: the record's tie stays. NEVER: a run that joins the
    tie's own two notes (the same curve); a run bound any other way (2.305 r3's replacement stands). Evidence: Brahms p1 Viola 17-18 (his tie F3~F3 and his
    slur F3 -> D4 from one note; the slur's run claimed the tie's box and the tie was lost)."""
    if not _page_arc_bind.where_ink_ends_enabled():
        return False
    rs = [r for r in plan.get("runs") or () if r.get("status") == _page_arc_bind.WRITTEN and any(str(w) in set(map(str, boxes)) for w in r.get("witnesses") or ())]
    if not rs:
        return False
    for r in rs:
        ends = (r.get("left") or {}, r.get("right") or {})
        if r.get("kind") != "slur" or not any(e.get("ink_ends_in_column") for e in ends):
            return False
        if str(r.get("start")) != key[0] or str(r.get("stop")) == key[1]:
            return False
    return True


def _kind_unread_same_pitch_runs(rec: Record, detail: Dict[str, Any]) -> Dict[str, Any]:
    """ROADMAP 2.344 r2 (STAGED EXPORT; rides `OMR_ARC_TIE_SAME_SOUNDING`): a page run bound at BOTH ends to two heads at ONE position whose kind ADJUDICATE refused for an accidental
    (`same_pitch_awaits_sounding`, `same_pitch_accidental_printed/unknown/unread`) and that EVALUATE (`settle_arc_by_sounding`) could not settle -- none of the boxes that witness it
    holds a DECIDED tie or slur -- is a kind-unread run: nothing is written for it and its first note says `arc: tie or slur unread` (2.343). Before this the detector's class of a
    witnessing box was written unmarked. A run any witness of which is decided keeps its old path (the box writes it). Reads the record only; returns the detail unchanged where nothing applies."""
    runs = detail.get("runs") or ()
    changed = []
    for r in runs:
        why = str(r.get("why") or "")
        ke = r.get("kind_evidence") or {}
        if (r.get("status") != _page_arc_bind.ABSTAINED or r.get("kind_unread") or not why.startswith(("same_pitch_accidental", "same_pitch_awaits"))
                or not ke.get("start") or not ke.get("stop") or r.get("row") is None):
            changed.append(r)
            continue
        decided = False
        for w in r.get("witnesses") or ():
            kv = rec.verdict(Q.ARC_KIND, str(w))
            if kv and kv.get("outcome") == "decided" and kv.get("value") in ("tie", "slur"):
                decided = True
                break
        changed.append(r if decided else dict(r, kind_unread=True, start=ke["start"], stop=ke["stop"]))
    return dict(detail, runs=changed)


def _place_arcs(rec: Record, runs: Dict[str, StaffRun]) -> Dict[str, int]:
    """Every decided arc, in the cell its OWNER puts it in.

    ⚠️ THE OWNER, NOT THE SUBJECT -- the same rule `_place_notes` states and
    for a sharper reason. A notehead detected on the wrong staff is at least
    detected twice, so a duplicate rule can see the contest; an arc need not
    be. Where two staves sit far apart the upper cell reaches ink the lower
    one does not, so on `brahms-sym1-mvt1` the Timpani exported 4 slurs and 1
    tie against a truth of ZERO and every one of them was Violin 1's, drawn
    over ITS ledger notes in the gap between the two staves.
    `adjudicate_arc_owner` has already settled this; the exporter honours it.

    ⚠️ AND IT WAS DECIDING FOR A DAY WITH NO ROUTE TO A FILE. `arc_kind` and
    `arc_owner` decide 199 arcs on one page, `arc_owner` moves 12 of them, and
    `grep '<slur' staged/export.py` returned ZERO -- the value existed and
    nothing read it, inside the architecture built to stop exactly that.
    """
    dropped: Dict[str, int] = collections.Counter()
    pa_plan = _arc_reading(rec)["plan"]          # ROADMAP 2.536: through the one reader
    for o in rec.obs_of(Q.ARC_BOX):
        sub = o["subject"]
        s = _parse_subject(sub)
        if s["glyph"] is None:
            continue
        if pa_plan is not None and sub in pa_plan["replaced"]:
            # ROADMAP 2.274 step 2 (`OMR_PAGE_ARC_WRITE`): ONE MARK, ONE ARC -- a detector box that witnesses a page-ink run which was bound and written
            # is replaced by that run's arc (every box of it, whatever the box's own kind); counted
            dropped["replaced_by_page_arc"] += 1
            _file(sub, _ME.REFUSED, "replaced_by_page_arc", "_place_arcs")
            continue
        # ⚠️ ROADMAP 3.4g, AND BEFORE THE KIND: *slur or tie* and *a symbol
        # at all* are different questions, and a box a human said is nothing
        # must not be reported under a reason about which arc it is.
        anv = rec.verdict(Q.ARC_IS_NOT_AN_ARC, sub)
        if anv is not None and anv["outcome"] == "decided" \
                and anv["value"] is True:
            dropped[f"not_an_arc:{anv.get('reason', '?')}"] += 1
            _file(sub, _ME.REFUSED, f"not_an_arc:{anv.get('reason', '?')}", "_place_arcs")
            continue
        kind_v = rec.verdict(Q.ARC_KIND, sub)
        if not kind_v or kind_v["outcome"] != "decided":
            # ⚠️ COUNTED BY ITS REASON, not lumped together. "I could not read
            # this arc" and "there was no page box to read it in" send the
            # next reader to different places.
            dropped["kind_" + (kind_v["reason"] if kind_v else "absent")] += 1
            _file(sub, _ME.REFUSED, "kind_" + (kind_v["reason"] if kind_v else "absent"), "_place_arcs")
            continue
        kind = str(kind_v["value"])
        if kind not in ("slur", "tie"):
            dropped["kind_not_an_arc"] += 1
            _file(sub, _ME.REFUSED, "kind_not_an_arc", "_place_arcs")
            continue
        if kind == "slur" and _page_bound_slur(kind_v) is not None:
            # ROADMAP 2.223: a slur whose CURVE was bound at both ends is written once per curve on those heads
            # (`_page_bound_slur_spans`), never piece by piece by box coverage.
            continue
        if pa_plan is not None:
            # ROADMAP 2.305 r9 (Sean 2026-11-13 NO OLD READER BESIDE THE NEW ONE): with the page pass ON, a detector box no reader of ours traced to two notes
            # writes nothing through the old box path (on Sean's swept Brahms p0 cells that path wrote 4 right slurs and 10 wrong, incl. second arcs on
            # notes the page pass had already joined). Its ink stays the page pass's to read or to leave unread; counted.
            dropped["old_box_path_retired"] += 1
            _file(sub, _ME.REFUSED, "old_box_path_retired", "_place_arcs")
            continue

        page_box = _corners_to_wh(_page_box_of(o))
        if page_box is None:
            # An arc with no page rectangle cannot be merged across a barline
            # and cannot be compared with a notehead: both happen in page
            # pixels. Dropped rather than placed in the wrong frame.
            dropped["arc_no_page_frame"] += 1
            _file(sub, _ME.REFUSED, "arc_no_page_frame", "_place_arcs")
            continue

        owner = rec.value(Q.ARC_OWNER, sub)
        home = owner if isinstance(owner, str) else _staff_key(
            s["page"] or 0, s["system"] or 0, s["staff"] or 0)
        run = runs.get(home)
        if run is None:
            dropped["arc_owner_staff_has_no_measures"] += 1
            _file(sub, _ME.REFUSED, "arc_owner_staff_has_no_measures", "_place_arcs")
            continue
        cell_index = s["cell"] or 0
        cell = run.cells.setdefault(
            cell_index, Cell(run.page, run.system, run.staff, cell_index))
        cell.arcs.append((kind, page_box))
        _file(sub, _ME.PLACED, "%s box handed to its bar for pairing (the old box path)" % kind, "_place_arcs")
    return dict(dropped)


def _written_as_one_voice(rec: Record, run: StaffRun, cell_index: int, cell) -> bool:
    """ROADMAP 2.687 round 5 (`OMR_HEAD_STEM_FROM_THE_NOTE_STEM`, built OFF). The record reads two voices, but the writer cannot part the bar
    (`_settle_divisi_pairs` took its directions off: the two streams carry unequal time) and writes every note `<voice>1`: its notes are numbered as
    they are WRITTEN, so a tie or slur into the next bar is not refused as crossing voices the file does not have. Brahms p1 Bassoon 15 -> 16 (his
    F-flat 3 tied over the barline). Never where the writer does part the bar: a tie across two written voices is still refused."""
    from . import note_stems as _NS_
    one = _NS_.join_enabled() and _voice_split(rec, run, cell_index, _events(cell), []) is None
    for d in cell.detections if one else ():
        d["written_one_voice"] = True               # both players' notes: read by `_either_voice`
    return one


def _either_voice(first: Any, last: Any) -> bool:
    """ROADMAP 2.687 round 5: A BAR WRITTEN AS ONE VOICE HOLDS BOTH PLAYERS' NOTES, so a tie or slur between it and either voice of a neighbour bar
    does not cross voices (Brahms p1: Bassoon 14 -> 15, his D-flat 3 tied out of the lower voice; Flute 11 -> 12, his slur into the upper).
    NEVER where both bars are written in two voices, and never inside one bar: `written_one_voice` is set on a whole bar, only by
    `_written_as_one_voice`."""
    return bool(first.get("written_one_voice")) != bool(last.get("written_one_voice"))


def _voice_of_notehead(rec: Record, part: Sequence[StaffRun]
                       ) -> Dict[int, int]:
    """`id(detection) -> voice number`, for every note of this part.

    ⚠️⚠️ THE STAGED EXPORTER PASSED `_paired_spans` AN EMPTY DICT UNTIL
    2026-09-10, so its one-voice rule was inert -- and an inert rule is
    indistinguishable from one that ran and found nothing. MusicXML pairs
    `<slur>` WITHIN a `<voice>`, so an arc whose ends land in different
    streams is unpaired at BOTH and makes the file invalid rather than merely
    wrong; the legacy rule prefers the longest run the curve covers inside one
    voice over dropping it, and that preference cannot operate without this
    map.

    ⚠️ KEYED BY `id()`, which is what `_paired_spans` looks up, and safe only
    because `_flatten_part` passes the exporter's OWN detection dicts by
    reference. Keying by glyph would need a second lookup inside the legacy
    function.

    ⚠️ A NOTE THE VERDICT DOES NOT MENTION IS VOICE 0, the same default
    `_paired_spans` already applies to an unmapped note -- so a bar whose
    voices were never decided behaves exactly as it did before.
    """
    out: Dict[int, int] = {}
    for run in part:
        for cell_index, cell in run.cells.items():
            # ⚠️ ROADMAP 2.90. A bar the exporter parts itself (two voices at
            # one onset, opposite decided stems) is numbered by the SAME split
            # `_voice_split` writes, or a slur would be paired across streams
            # the file keeps apart.
            if wind_notes_together_are_voices_enabled() and any(d.get("wind_split") for d in cell.detections):
                evs = _events(cell)
                streams = _voice_split(rec, run, cell_index, evs)
                if streams is not None:
                    for number, st in enumerate(streams, start=1):
                        for ev in st:
                            for det in ev.get("noteheads") or ():
                                out[id(det)] = number
                    continue
            if one_chord.stems_apart_enabled() and not _two_stems_declined(
                    rec, run, cell_index, cell, _meter_dict(meter_at(run.meter, cell_index)), _divisions([part])):
                evs = _events(cell)
                streams = _voice_split(rec, run, cell_index, evs) if _stem_pair_streams(evs) else None
                if streams is not None:
                    for number, st in enumerate(streams, start=1):
                        for ev in st:
                            for det in ev.get("noteheads") or ():
                                out[id(det)] = number
                    continue
            if any(d.get("stem_direction") for d in cell.detections):
                evs = _events(cell)
                if _divisi_pairs(evs):
                    streams = _voice_split(rec, run, cell_index, evs)
                    if streams is not None:
                        for number, st in enumerate(streams, start=1):
                            for ev in st:
                                for det in ev.get("noteheads") or ():
                                    out[id(det)] = number
                        continue
            v = rec.verdict(Q.VOICES, R_cell_key(run, cell_index))
            if not v or v["outcome"] != "decided":
                continue
            value = v["value"] or {}
            if int(value.get("n_voices") or 1) < 2:
                continue
            if v.get("reason") == PLAYERS_APART_AT_A_REST:
                continue        # ROADMAP 2.572: an untagged bar is written as before the rule (`_recorded_voice_split`), so numbered as before
            if _written_as_one_voice(rec, run, cell_index, cell):
                continue
            # ⚠️ A REST IS IN EVERY STREAM and is deliberately NOT given a
            # voice here: this map exists to refuse an arc crossing streams,
            # and a rest binds no arc. Assigning it one would make it look
            # like a member of whichever stream was listed last.
            in_both = set(value.get("rests_in_every_voice") or ())
            for number, glyphs in enumerate(value.get("voices") or (), start=1):
                wanted = set(glyphs) - in_both
                for det in cell.detections:
                    idx = _glyph_index(det.get("glyph") or "")
                    if idx is not None and idx in wanted:
                        out[id(det)] = number
    return out


def _stem_boxes_by_cell(rec: Record) -> Dict[str, List[Tuple[float, ...]]]:
    """`cell subject -> [(x, y, w, h)]`, in the CELL's own canonical frame.

    ⚠️ `Q.STEM` is filed on the CELL, in canonical coordinates, and carries NO
    page box -- `gather_cv_lines` reads an ERASED cell image and never
    converts. That is the *gathered in a frame that cannot answer* shape this
    file already records for `gather_glyph_families`, and it is why
    `_stem_probes` converts through the HEAD rather than asking for a page box
    that is not there.
    """
    out: Dict[str, List[Tuple[float, ...]]] = collections.defaultdict(list)
    from . import page_stems as _PS
    views_on = _PS.enabled()
    for o in rec.obs_of(Q.STEM):
        v = o["value"]
        if o.get("reader") == "cv_page_stems" and not views_on:      # ROADMAP 2.306: a page stem view counts only with its flag on
            continue
        if isinstance(v, (list, tuple)) and len(v) >= 4:
            out[o["subject"]].append(tuple(float(x) for x in v[:4]))
    return dict(out)


def _stem_probes(rec: Record, part: Sequence[StaffRun],
                 stems: Dict[str, List[Tuple[float, ...]]]
                 ) -> Dict[int, List[float]]:
    """`id(detection) -> [the page x of this note's STEM]`.

    ⚠️⚠️ AN ARC OVER STEMMED NOTES IS DRAWN FROM STEM TOP TO STEM TOP, AND A
    STEM STANDS AT THE SIDE OF ITS NOTEHEAD -- so the curve's ink stops about
    half a notehead width INSIDE both outer head CENTRES, which is the only
    position `_noteheads_under` measures. This project has already paid for
    exactly this mechanism once, one family over: `_beam_levels` tested a
    head's centre against a beam stroke that *"runs from the FIRST stem it
    joins to the LAST"*, the overshoot clustered at **0.35-0.47 notehead
    widths**, and the repair was not a tolerance -- it was to join the note to
    the beam BY ITS STEM. Measured here on Litolff Beethoven 5 p1-4 the same
    quantity has median **0.52** notehead widths.

    ⚠️ AND THE OBVIOUS ALTERNATIVE -- WIDENING THE PAD -- IS MEASURED AND
    REFUSED. `_SLUR_ARC_PAD_NOTEHEADS` sits in an interval the Brahms engraved
    fixture left EMPTY (54 of 75 within 0.19, the next at 0.32). On this
    document the same distribution is a smooth slope with no gap anywhere
    (`probe/pad_gap.py`), so a pad chosen here would be fitted to a wish
    rather than read off the ink. The stem is not a wider tolerance; it is the
    position the arc is actually drawn to.

    ⚠️ ADDITIVE, NEVER SUBTRACTIVE, in the shape `_stem_joined` and the ledger
    ladder already have: a probe can only make a head REACHABLE, so a page
    whose stems the CV never read behaves exactly as before, and the span's
    own endpoints stay the notehead centres.

    ⚠️ THE FRAME CONVERSION USES THE HEAD AS ITS OWN RULER and needs no fit.
    The head carries BOTH boxes -- canonical (`Q.GLYPH_BOX`) and page
    (`bbox_page`, which `_place_notes` already put on the detection) -- so the
    stem's canonical offset from the head scales by that head's own
    width ratio. A per-cell affine fit over the glyph rows gives the identical
    answer (residual 0.00 px, `probe/stem_reach.py`); this is the same number
    without a second reader that could drift.

    ⚠️ THE ATTACHMENT RULE IS `_stem_joined`'S, IMPORTED. A head takes the
    stem whose box overlaps its own -- measured, not chosen: 819 heads take
    exactly one stem and the nearest miss is 94 px.
    """
    from .adjudicators.rhythm import _boxes_overlap
    probes: Dict[int, List[float]] = {}
    for run in part:
        for cell_index, cell in run.cells.items():
            key = f"cell/{run.page}/{run.system}/{run.staff}/{cell_index}"
            pool = stems.get(key)
            if not pool:
                continue
            for det in cell.detections:
                if det.get("category") != "notehead":
                    continue
                page = det.get("bbox_page")
                canon = det.get("bbox")
                if not page or not canon or len(page) != 4 or len(canon) != 4:
                    continue
                hw = float(canon[2])
                if hw <= 0:
                    continue
                head_box = tuple(float(v) for v in canon)
                mine = [s for s in pool if _boxes_overlap(s, head_box)]
                if not mine:
                    continue
                scale = float(page[2]) / hw
                head_cx_canon = float(canon[0]) + hw / 2.0
                head_cx_page = float(page[0]) + float(page[2]) / 2.0
                probes[id(det)] = [
                    head_cx_page + (s[0] + s[2] / 2.0 - head_cx_canon) * scale
                    for s in mine]
    return probes


#: `Q.TIE_PAIR` abstentions that are ALREADY counted elsewhere in
#: `arcs_not_written`, so they are not counted a second time under a
#: `tie_pair_*` name: a slur is the slur family's (`not_a_tie`), and
#: `_place_arcs` counts a refused arc and an arc with no page box itself.
_TIE_PAIR_COUNTED_ELSEWHERE = frozenset(
    {"not_a_tie", "not_an_arc", "no_page_frame"})


FOLD_PITCH_RULE = "folded_head_pitch_disagrees"
#: a box this much taller / this much shorter than a head (staff spaces) is no witness of where the head sits (`page_heads.CLAIM_MAX_H_SP`, `head_ink.MIN_SPACES`)
_FOLD_BOX_MAX_SP, _FOLD_BOX_MIN_SP = 1.6, 0.6


#: ROADMAP 2.331 fix B: default ON (Sean 2026-11-23, after ROADMAP 2.337; "0"/"false"/"no"/"off" turns it off)
FOLD_FAR_ENV = "OMR_FOLD_FAR_BY_LEDGER"
#: `_fold_far_positions`: a far fold that is NOT decided (marked blue)
_FAR_HELD = ("far_fold_held",)


def fold_far_by_ledger_enabled() -> bool:
    return os.environ.get(FOLD_FAR_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _fold_far_positions(rec: "Record", heads: List[Any], rounded: Dict[str, Any]) -> Any:
    """ROADMAP 2.331 fix B. None when no member of the fold is a far head (outside the staff and its first space either side: position < -1 or > 9).
    Otherwise the member to write PLAIN -- only where every member stands on one step (a far member by its DECIDED ledger count `Q.NOTEHEAD_POSITION`,
    a member in the staff by its own position) and exactly one alteration among the boxes is carried by a printed accidental (`Q.ACCIDENTAL_OWNER`
    decided on that box) -- or `_FAR_HELD` (written GUESSED). PURE over the record."""
    pos: Dict[str, Optional[int]] = {}
    far = False
    for q in heads:
        r = rounded.get(q[2])
        r = int(r) if isinstance(r, (int, float)) else None
        v = rec.verdict(Q.NOTEHEAD_POSITION, q[2])
        ledger = int(v["value"]) if v is not None and v.get("outcome") == "decided" and isinstance(v.get("value"), (int, float)) else None
        p = ledger if ledger is not None else r
        if p is not None and (p < -1 or p > 9):
            far = True
            if ledger is None:
                p = None                                        # a far head with no ledger reading has no position the page gives
        pos[q[2]] = p
    if not far:
        return None
    steps = set(pos.values())
    if None in steps or len(steps) != 1:
        return _FAR_HELD
    printed = [q for q in heads if _has_printed_accidental(rec, q[2])]
    if printed and len({q[5]["pitch"] for q in printed}) == 1:
        return max(printed, key=lambda q: (q[1], q[2]))
    return _FAR_HELD


#: the detection keys that carry a head's pitch (its step and alteration) and nothing else of it
_PITCH_KEYS = ("pitch", "key_alteration", "printed_accidental")


def _take_pitch(det: Dict[str, Any], src: Dict[str, Any], src_sub: str) -> None:
    """ROADMAP 2.331 fix B r2: `det` (the written box of a fold) takes the pitch of `src` (the fold's box carrying the printed accidental) -- and so does
    its two-voice unison copy (`_unison_twin`, attached by `export_unison.split` before the settle). Value, voice, stem stay `det`'s own."""
    for d in (det, det.get("_unison_twin")):
        if not isinstance(d, dict):
            continue
        for k in _PITCH_KEYS:
            if k in src:
                d[k] = src[k]
            else:
                d.pop(k, None)
        d["pitch_from_fold_member"] = src_sub
        _decided("_take_pitch", d.get("glyph"), "pitch %s" % d.get("pitch"), None, "takes the pitch of the box of the same head that carries the printed sign (%s)" % src_sub)


#: ROADMAP 2.390 round 2 (flag `OMR_ACCIDENTAL_FOLLOWS_THE_WRITTEN_TWIN`, default ON, Sean 2026-12-08; "0"/"false"/"no"/"off" turns it off): the sharp, flat or natural
#: printed before a notehead belongs to the notehead we WRITE. THE CAUSE: `adjudicate_accidental_owner` names one of the head's boxes (the nearer in height; two
#: boxes of one head tie, and it takes either), and the one-mark-one-note write keeps the more confident box -- two choices made by two stages on two different
#: tie-breaks, so the accidental sometimes stands on the box the file never writes (Litolff p8 bar 31: the page-read sharp owned by the half-head box, the file
#: writes the black-head box, C natural). It is general to every accidental whose note has a twin box, detector-boxed or page-read alike.
ACCIDENTAL_TWIN_ENV = "OMR_ACCIDENTAL_FOLLOWS_THE_WRITTEN_TWIN"


def accidental_follows_written_twin_enabled() -> bool:
    return os.environ.get(ACCIDENTAL_TWIN_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _step_of(rec: "Record", sub: str) -> Optional[int]:
    """The staff step a head stands on: its DECIDED ledger count where it has one (a far head, page-facts), else its own rounded position. None where neither is filed."""
    v = rec.verdict(Q.NOTEHEAD_POSITION, sub)
    if v is not None and v.get("outcome") == "decided" and isinstance(v.get("value"), (int, float)):
        return int(v["value"])
    rows = rec.obs(Q.NOTEHEAD_STAFF_POSITION, sub)
    r = (rows[-1].get("detail") or {}).get("rounded") if rows else None
    return int(r) if isinstance(r, (int, float)) else None


def _letter_octave_of(pitch: Any) -> Optional[Tuple[str, int]]:
    parsed = _legacy._parse_pitch(pitch) if isinstance(pitch, str) else None
    return (parsed[0], parsed[2]) if parsed else None


def _retag_guess_pitch(guess: Dict[str, Any], old: str, new: str) -> None:
    """The written head's own pitch guess names `old`; once the page's printed accidental is on it the same candidate reads `new` (the alteration is the page's, the step stays as unsure as it was)."""
    for c in guess.get("candidates") or ():
        if isinstance(c, dict) and c.get("value") == old:
            c["value"] = new
    ch = guess.get("chosen")
    if isinstance(ch, dict) and ch.get("value") == old:
        ch["value"] = new
    for extra in guess.get("also") or ():       # ROADMAP 2.410: a second guess on the head names the same step
        if isinstance(extra, dict):
            _retag_guess_pitch(extra, old, new)


def _written_twin_takes_accidental(rec: "Record", queued: List[Any], best: Dict[str, Tuple[float, str]]) -> int:
    """ROADMAP 2.390 round 2 (flag `OMR_ACCIDENTAL_FOLLOWS_THE_WRITTEN_TWIN`). THE RULE, as a musician says it: an accidental belongs to the notehead it stands in
    front of, on that notehead's own line or space; where we hold two boxes for one notehead, it belongs to the one we write. NEVER an accidental moved to another
    notehead (another step, another staff, another bar), never written twice, never plain where it was a guess.

    Of a fold (`Q.MARK_GROUP`: the boxes of one head) the box the file writes is `best[gid]`. Where it carries no printed accidental of its own and exactly one other
    box of the fold, on the SAME staff and bar and standing on the SAME step with the SAME letter and octave, is the owner of one printed accidental, the written
    box takes that box's pitch (the alteration) and printed glyph, and its guess where the accidental was one (`_take_pitch`). The box that owns the glyph is dropped
    by the one-mark-one-note rule as before. Returns the number of written heads changed. Reads the record and the queue; the queue's written dets are the only
    thing it touches."""
    by_gid: Dict[str, List[Any]] = {}
    for q in queued:
        gid, conf, sub, run, ci, det, s = q
        if gid is None or det.get("category") != "notehead" or not det.get("pitch"):
            continue
        by_gid.setdefault(gid, []).append(q)
    changed = 0
    for gid, members in by_gid.items():
        if len(members) < 2 or gid not in best:
            continue
        held = next((q for q in members if q[2] == best[gid][1]), None)
        if held is None or held[5].get("printed_accidental") or _has_printed_accidental(rec, held[2]):
            continue
        mine = _letter_octave_of(held[5]["pitch"])
        step = _step_of(rec, held[2])
        if mine is None or step is None:
            continue
        srcs = [q for q in members if q is not held and q[3] is held[3] and q[4] == held[4] and q[5].get("printed_accidental")
                and _has_printed_accidental(rec, q[2]) and _letter_octave_of(q[5]["pitch"]) == mine and _step_of(rec, q[2]) == step]
        if not srcs or len({q[5]["printed_accidental"] for q in srcs}) != 1:
            continue                                            # none, or two boxes of the fold printing different accidentals: nothing follows
        src = max(srcs, key=lambda q: (q[1], q[2]))
        old = held[5]["pitch"]
        _take_pitch(held[5], src[5], src[2])
        if isinstance(held[5].get("guess"), dict):
            _retag_guess_pitch(held[5]["guess"], old, src[5]["pitch"])
            sg = src[5].get("guess")
            if sg and sg.get("quantity") not in _guess_quantities(held[5]["guess"]):
                _add_guess(held[5], dict(sg), "fold_accidental")     # ROADMAP 2.412: the carried accidental's doubt is not the doubt the head already carried
        elif src[5].get("guess"):
            held[5]["guess"] = src[5]["guess"]                  # a guessed accidental stays blue on the head that carries it
        changed += 1
    return changed


def _settle_folded_pitches(rec: "Record", queued: List[Any], best: Dict[str, Tuple[float, str]]) -> None:
    """ROADMAP 2.290 round 4 (the one head identity, `OMR_PAGE_HEAD_ONE`): a head the identity folds from boxes that WRITE DIFFERENT PITCHES is one head with ONE
    position -- measured from the head's own ink, never inherited from whichever box scored higher (Litolff p2 m7: boxes at 7.04 and 8.28 steps, the hole of the
    head at 7.81; the more confident box wrote G3, the page and the tie say F3). Of the group's head-sized boxes on ONE staff (a tall box or a sliver of a box
    is no witness), when their pitches differ: the ink witness is the head's hole position (`hole_ink_position`) else its ink-centre position
    (`ink_centre_position_float`) off `Q.NOTEHEAD_STAFF_POSITION`; the member whose ROUNDED position is the step the witness rounds to is the one written (decided,
    no flag). With no witness, or none/two members on it, the most confident member stands and is written GUESSED (blue) with every pitch as a candidate.
    Page-facts: measure against the staff locally; never silently one of two. Flag OFF (no `page_head` identity on the group): untouched."""
    by_gid: Dict[str, List[Any]] = {}
    for q in queued:
        gid, conf, sub, run, ci, det, s = q
        if gid is None or det.get("category") != "notehead" or not det.get("pitch"):
            continue
        by_gid.setdefault(gid, []).append(q)
    for gid, members in by_gid.items():
        if len(members) < 2:
            continue
        ident = rec.obs(Q.MARK_GROUP, members[0][2])
        if not ident or (ident[-1].get("detail") or {}).get("identity") != "page_head":
            continue
        run0 = members[0][3]
        heads = []
        for q in members:
            _gid, conf, sub, run, ci, det, s = q
            sp = float(getattr(run, "spacing", 0) or 0)
            gb = rec.obs(Q.GLYPH_BOX, sub)
            pb = ((gb[-1].get("detail") or {}).get("bbox_page_px") if gb else None)          # the box in PAGE px, as the staff space is
            if run is not run0 or sp <= 0 or not pb:
                continue
            bw, bh = float(pb[2]) - float(pb[0]), float(pb[3]) - float(pb[1])
            if bh > _FOLD_BOX_MAX_SP * sp or min(bw, bh) < _FOLD_BOX_MIN_SP * sp:
                continue
            heads.append(q)
        if len({q[5]["pitch"] for q in heads}) < 2:
            continue
        wit, rounded = [], {}
        for q in heads:
            rows = rec.obs(Q.NOTEHEAD_STAFF_POSITION, q[2])
            if not rows:
                continue
            d = rows[-1].get("detail") or {}
            rounded[q[2]] = d.get("rounded")
            for k in ("hole_ink_position", "ink_centre_position_float"):
                if isinstance(d.get(k), (int, float)):
                    wit.append(float(d[k]))
                    break
        pick = None
        far = _fold_far_positions(rec, heads, rounded) if fold_far_by_ledger_enabled() else None
        if far is not None:
            # ROADMAP 2.331 fix B (flag OMR_FOLD_FAR_BY_LEDGER): a fold with a FAR member is never placed by its ink position (page-facts: a far head is
            # placed by its ledger lines only; 2.216 option B). Where every member stands on ONE step (ledger lines for the far ones, DECIDED) and the boxes
            # differ only by the alteration, the member carrying the PRINTED accidental is the head's pitch (the natural printed before an A in A-flat major);
            # anything else -- ledger readings that disagree or are missing -- is GUESSED (blue, every pitch a candidate). Never plain on ink.
            pick = far
            if pick is not _FAR_HELD:
                # the box that was going to be written STAYS written (its voices, its stem, a two-voice unison's second copy go with it); only the
                # pitch -- the one step and the printed alteration -- comes from the box that carries the accidental (2.331 r2: Litolff p8 mg/8/0/38
                # lost its voice-2 copy when the written box was swapped)
                held = next((q for q in members if q[2] == best[gid][1]), None)
                if held is not None and held is not pick:
                    _take_pitch(held[5], pick[5], pick[2])
                continue
        elif wit:
            step = int(round(sum(wit) / len(wit)))
            on = [q for q in heads if rounded.get(q[2]) == step]
            if len(on) == 1:
                pick = on[0]
        if pick is not None and pick is not _FAR_HELD:
            best[gid] = (pick[1], pick[2])
            continue
        win = next((q for q in heads if q[2] == best[gid][1]), None)
        if win is None and pick is _FAR_HELD:
            # the written box was no head-sized witness (a tall box): it still stands for a far fold whose pitches disagree, so it is the one marked
            win = next((q for q in members if q[2] == best[gid][1]), None)
            heads = heads + ([win] if win is not None else [])
        if win is not None:
            cands = [{"value": q[5]["pitch"], "support": q[1], "source": q[2]} for q in heads]
            _add_guess(win[5], {"stage": "EXPORT", "rule": FOLD_PITCH_RULE, "quantity": Q.PITCH, "candidates": cands, "chosen": {"value": win[5]["pitch"]}}, "fold_pitch")


def _record_tie_pairs(rec: Record) -> Optional[Dict[str, Any]]:
    """The tie links the RECORD names (`Q.TIE_PAIR`), or None if it names none.

    ⚠️⚠️ ROADMAP 3.2b: ONE PAIRING, AND IT IS THE RECORD'S. Until this
    quantity existed the exporter paired ties itself with SLUR coverage
    (`_paired_spans` -> `_noteheads_under`, the heads UNDER an arc) -- the
    wrong question for a tie, which FLANKS its heads -- and bound 1 of 22
    decided ties on the engraved acceptance page. `adjudicate_tie_pair` now
    answers it in ADJUDICATE, where it can abstain and be traced.

    ⚠️ None -- NOT an empty result -- for a record that carries NO
    `Q.TIE_PAIR` verdict at all: such a record predates the decision (every
    shared record gathered before 3.2b), and "no reader ran" must not export
    as "every tie abstained". The caller then keeps the exporter's own
    pairing and the report NAMES which one ran (`tie_pairing`). One record is
    never paired both ways.
    """
    return _tie_pairs_from([v for v in rec.verdicts_of(Q.TIE_PAIR)
                            if rec.verdict(Q.TIE_PAIR, v["subject"]) is v])


def _tie_pairs_from(standing: Sequence[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """`_record_tie_pairs` over the standing `Q.TIE_PAIR` verdicts given (ROADMAP 2.536: `_arc_reading` reads them once)."""
    if not standing:
        return None
    pairs: Dict[Tuple[str, str], List[str]] = {}
    reasons: Dict[Tuple[str, str], set] = {}
    refused: Dict[str, int] = collections.Counter()
    for v in standing:
        if v["outcome"] == "decided" and isinstance(v.get("value"), dict):
            key = (str(v["value"]["start"]), str(v["value"]["stop"]))
            pairs.setdefault(key, []).append(v["subject"])
            reasons.setdefault(key, set()).add(str(v.get("reason")))
        elif v["outcome"] == "narrowed":
            refused["tie_pair_narrowed"] += 1
        elif v.get("reason") not in _TIE_PAIR_COUNTED_ELSEWHERE:
            refused["tie_pair_" + str(v.get("reason"))] += 1
    return {"pairs": pairs, "reasons": reasons, "refused": refused, "consumed": set(),
            "contradictions": [], "linked": []}


#: ROADMAP 2.252 r4 (default ON since 2026-11-03; an explicit 0/false/no/off disables): a tie carries its accidental across the barline (page-facts).
TIE_CARRY_ENV = "OMR_TIE_CARRIES_ACCIDENTAL"


def tie_carry_enabled() -> bool:
    return os.environ.get(TIE_CARRY_ENV, "").strip().lower() not in ("0", "false", "no", "off")


#: ROADMAP 2.611 (default ON since 2026-12-22; an explicit 0/empty/false/no/off disables): a tie carries its accidental within the bar too.
TIE_CARRY_WITHIN_BAR_ENV = "OMR_TIE_CARRIES_ACCIDENTAL_WITHIN_BAR"


def tie_carry_within_bar_enabled() -> bool:
    """ROADMAP 2.611 (`OMR_TIE_CARRIES_ACCIDENTAL_WITHIN_BAR`, default ON; STAGED EXPORT). THE RULE, as a musician would say it: a note tied from
    another is the same note -- it keeps the first note's pitch whether the tie crosses a barline or stays inside the bar, however many ties in a row
    (page-facts, Sean 2026-10-30 "A tie carries an accidental even across a bar line"; 2026-11-24 "The rule should be as simple as the same notes").
    NEVER where the tied-to note prints an accidental of its own (that disagreement is EVALUATE's `settle_arc_by_sounding`); NEVER through an arc that is
    not a decided tie (only `Q.TIE_PAIR` verdicts reach `_record_tie_spans`); NEVER by changing the first note; never a pitch invented -- the carried
    pitch is the first note's own, connected. It rides `OMR_TIE_CARRIES_ACCIDENTAL` (the cross-barline carry): off there, off here."""
    return os.environ.get(TIE_CARRY_WITHIN_BAR_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _tie_pairs_in_chain_order(pairs: Dict[Tuple[str, str], Any], alias: Dict[str, str]) -> List[Tuple[Tuple[str, str], Any]]:
    """ROADMAP 2.611: the decided tie pairs, each pair AFTER the pair whose stop is its start -- a chain of ties carries link by link, so the first
    link's carried pitch is what the second link carries on. Enforced by the chain, not by the clock: a pair's depth is the number of pairs before it
    along its chain; pairs sort by depth, ties kept in the order the record gave them (stable). A cycle (never seen) stops at the pair that closes it."""
    key = [(alias.get(a, a), alias.get(b, b)) for (a, b) in pairs]
    stop_of: Dict[str, str] = {}
    for a, b in key:
        stop_of.setdefault(b, a)                    # note -> the start of the pair that ENDS at it
    depth: Dict[str, int] = {}

    def depth_of(note: str, path: Tuple[str, ...] = ()) -> int:
        if note in depth:
            return depth[note]
        before = stop_of.get(note)
        if before is None or before in path or before == note:
            depth[note] = 0
        else:
            depth[note] = 1 + depth_of(before, path + (note,))
        return depth[note]

    items = list(pairs.items())
    order = sorted(range(len(items)), key=lambda i: (depth_of(key[i][1]), i))
    return [items[i] for i in order]


#: ROADMAP 2.536 step 2 (default OFF; "1"/"true"/"yes"/"on" turns it on): a tie the record decides follows its heads into whatever voices they are written in.
TIE_FOLLOWS_HEAD_ENV = "OMR_TIE_FOLLOWS_ITS_HEAD"


def tie_follows_its_head_enabled() -> bool:
    """ROADMAP 2.536 step 2 (`OMR_TIE_FOLLOWS_ITS_HEAD`, default OFF). THE RULE, as a musician would say it: a tie the record decides between two notes
    of one pitch is written on both notes, whichever voice each note is written in -- a held note tied into a bar where the staff divides into two
    voices keeps its tie. Never a tie between notes of two pitches (refused before this, `tie_pitch_contradiction`); never a tie the record does not
    hold; never one end alone (both heads are in the file, or nothing is written and the half-written mark of 2.343 stands)."""
    return os.environ.get(TIE_FOLLOWS_HEAD_ENV, "").strip().lower() in ("1", "true", "yes", "on")


def _has_printed_accidental(rec: Record, head: str) -> bool:
    """True where a standing DECIDED `Q.ACCIDENTAL_OWNER` names `head`: an accidental printed on it (its pitch is its own)."""
    for v in rec.verdicts_of(Q.ACCIDENTAL_OWNER):
        if (v.get("outcome") == "decided" and str(v.get("value")) == str(head)
                and rec.verdict(Q.ACCIDENTAL_OWNER, v["subject"]) is v):
            return True
    return False


def _fold_has_printed_accidental(rec: Record, head: str) -> bool:
    """`_has_printed_accidental` for ANY box of `head`'s page head on its own staff (ROADMAP 2.290 r4: the one identity writes one of a fold's boxes; the accidental
    may be owned by the box that was not written)."""
    if _has_printed_accidental(rec, head):
        return True
    rows = rec.obs(Q.MARK_GROUP, head)
    if not rows:
        return False
    gid = rows[-1].get("value")
    for o in rec.obs_of(Q.MARK_GROUP):
        m = str(o["subject"])
        if o.get("value") == gid and m != head and m.split("/")[1:4] == str(head).split("/")[1:4] and _has_printed_accidental(rec, m):
            return True
    return False


def _tie_end_unsure(rec: Record, start: str, stop: str) -> List[Dict[str, Any]]:
    """ROADMAP 2.252 r6: which end of a refused tie has an unsure position -- `[{end, why, ...}]`. A far head whose ledger count was not
    DECIDED (`Q.NOTEHEAD_POSITION` filed and not decided: the written pitch is the box's extrapolation), or a head whose own single hole
    stands one step from its written position (`head_hole_position.contested_position`). Reads the record only; moves nothing."""
    from . import head_hole_position as _hhp
    out: List[Dict[str, Any]] = []
    for end in (start, stop):
        v = rec.verdict(Q.NOTEHEAD_POSITION, end)
        if v is not None and (v.get("outcome") != "decided" or v.get("value") is None):
            out.append({"end": end, "why": "far_head_ledger_unread"})
            continue
        rows = _hpi_words.place_rows(rec.obs(Q.NOTEHEAD_STAFF_POSITION_INK, end), rec.obs(Q.NOTEHEAD_STAFF_POSITION, end))
        if rows:
            c = _hhp.contested_position(rows[-1].get("detail"), rows[-1].get("value"))
            if c is not None:
                out.append(dict(c, end=end))
            continue
        # ROADMAP 2.593 (flag `OMR_HEAD_PLACE_FROM_INK`): no reading of this head's own ink fit -- the end is unsure, and says how close it came
        ab = _head_place_refusals(rec).get(end)
        if ab is not None:
            out.append({"end": end, "why": "head_place_no_reading", "margin": ab.get("head_place_margin")})
    return out


def _head_place_refusals(rec: Record) -> Dict[str, Dict[str, Any]]:
    """ROADMAP 2.593: `{head subject: abstention detail}` of the heads whose position the ink measure refused (`head_place_no_reading`),
    indexed once per record."""
    idx = rec.__dict__.get("_head_place_refusals")
    if idx is None:
        idx = {}
        # the landing's one rule (`head_place_ink.place_rows`): a head with no ink place on the record is read as with the flag OFF
        inked = ({str(o.get("subject")) for o in rec.obs_of(Q.NOTEHEAD_STAFF_POSITION_INK)}
                 | {str(a.get("subject")) for a in rec.abstentions or () if a.get("quantity") == Q.NOTEHEAD_STAFF_POSITION_INK}
                 ) if _ink_place_on() else set()
        for a in rec.abstentions or ():
            if (a.get("quantity") == _hpi_words.place_refusals_quantity_of(str(a.get("subject")) in inked)
                    and a.get("reason") == "head_place_no_reading"):
                idx[str(a.get("subject"))] = a.get("detail") or {}
        rec.__dict__["_head_place_refusals"] = idx
    return idx


#: ROADMAP 2.343 r2 (Sean 2026-11-24: "Yes, change the wording"; `unread note` is the 2.333 spot mark's own term, `DROPPED_HEAD_SPOT_WORD`, spelled the same).
#: The mark says only what we know: `tie` / `slur` where the arc's kind is DECIDED and the unwritten end's own position and pitch were read, else `arc`.
TIE_FROM_UNREAD_NOTE_WORD = "tie from unread note"
TIE_TO_UNREAD_NOTE_WORD = "tie to unread note"
SLUR_FROM_UNREAD_NOTE_WORD = "slur from unread note"
SLUR_TO_UNREAD_NOTE_WORD = "slur to unread note"
ARC_FROM_UNREAD_NOTE_WORD = "arc from unread note"
ARC_TO_UNREAD_NOTE_WORD = "arc to unread note"
#: both notes written, the arc between them read but its kind not (`page_arc_bind` `kind_unread`): nothing is written for it, so its first note says so
ARC_KIND_UNREAD_WORD = "arc: tie or slur unread"
_ARC_WORDS = {("tie", "from"): TIE_FROM_UNREAD_NOTE_WORD, ("tie", "to"): TIE_TO_UNREAD_NOTE_WORD,
              ("slur", "from"): SLUR_FROM_UNREAD_NOTE_WORD, ("slur", "to"): SLUR_TO_UNREAD_NOTE_WORD,
              ("arc", "from"): ARC_FROM_UNREAD_NOTE_WORD, ("arc", "to"): ARC_TO_UNREAD_NOTE_WORD}


def _unwritten_end_read(rec: Optional[Record], glyph: str) -> bool:
    """ROADMAP 2.343 r2: were the unwritten end's POSITION and PITCH actually read? A tie or slur kind is decided from the two heads' staff positions
    (`adjudicate_tie_pair`, the page binder) whether or not the note is then written; a head whose pitch was not decided, or whose far-head ledger
    count / own hole position is unsure, gave the kind nothing read to stand on -- the mark then says `arc`. Reads the record only."""
    if rec is None:
        return False
    v = rec.verdict(Q.PITCH, glyph)
    if v is None or v.get("outcome") != "decided" or v.get("value") is None:
        return False
    return not _tie_end_unsure(rec, glyph, glyph)


def _arc_filing_key(k: Any) -> str:
    """ROADMAP 2.656 r2 (filing only): the key a half-written curve is filed under -- a slur box's own key, `page_arc/<row>` for a curve the page
    pass traced, `tie_pair/<end>|<end>` for a tie pair of the record. A key of any other shape is filed under its own words: NEVER raises (a
    filing line must not be able to stop a read: the Litolff f0259 read stopped here on 2026-12-25, on a curve read between two heads whose key
    is not a row number)."""
    try:
        if isinstance(k, (list, tuple)) and len(k) == 2:
            if k[0] == "slur":
                return str(k[1])
            if k[0] == "run":
                if isinstance(k[1], (str, int)):
                    return "page_arc/%s" % (k[1],)
                # a curve the exporter read between two written heads itself (`("step_head_arc", kind, ...)`): no row of the page pass names
                # it. Named by its words only -- the rest of that key is the address of an object in memory, never the same twice
                return "arc_with_no_row/" + "/".join(x for x in k[1] if isinstance(x, str))
            if k[0] == "tie":
                ends = k[1] if isinstance(k[1], (list, tuple)) else (k[1],)
                return "tie_pair/" + "|".join(str(e) for e in ends)
    except Exception:      # noqa: BLE001 -- the key is only a name in the filing
        pass
    return str(k)


def _mark_half_written_arcs(halves: Sequence[Dict[str, Any]], unwritten: set, rec: Optional[Record], counters: Dict[str, int]) -> None:
    """ROADMAP 2.343 (STAGED EXPORT; no flag: it only adds a red mark where the file was silent -- CLAUDE.md section 4, "nothing uncertain is
    ever written unmarked"; rule 8).

    THE CAUSE: a tie or slur the record DECIDED, with one end a note EXPORT did not write (its value, owner or pitch unread), was skipped --
    counted in a total (`tie_end_not_in_file`, `slur_bound_end_not_in_file`) but nothing in the FILE said so: the surviving note was written plain
    (Litolff p2 staff 7, bars 9-11, a half-note F4 tied through a half note whose box was `wide_box_unread`). The same for an arc the page
    pass bound at both ends whose kind it could not read: written as nothing, counted only.

    THE RULE, as a musician would say it: where the page prints an arc and only one of its notes is in the file, the note that IS there says so,
    in red -- `tie from unread note` on the second note, `tie to unread note` on the first (`slur ...` likewise) -- and says `arc` where the kind is
    not known. The arc is never written, because there is nothing to write it on. Never on a note that already carries a tie on that side; never
    a note, a rest or a time invented. A pair with BOTH ends unwritten leaves no note to mark; it is only counted (`<kind>_both_ends_unwritten`).

    `halves`: `{key, kind, which, det, missing}` from every part (`which` is the written end, `start`/`stop`, or `both` for a kind-unread arc whose
    two notes are written); `unwritten`: the keys no part wrote."""
    marked = set()
    seen_keys = set()
    for h in halves:
        if h["key"] not in unwritten:
            continue
        seen_keys.add(h["key"])
        det, which, kind = h["det"], h["which"], h["kind"]
        if which == "both":
            word, tag = ARC_KIND_UNREAD_WORD, "arc_kind_unread"
        else:
            side = "from" if which == "stop" else "to"
            if kind in ("tie", "slur") and not _unwritten_end_read(rec, str(h.get("missing"))):
                kind = "arc"
            if kind == "tie" and det.get("tied_from_prev" if which == "stop" else "tied_to_next"):
                continue
            word, tag = _ARC_WORDS[(kind, side)], "%s_%s_unread_note" % (kind, side)
        if (id(det), word) in marked:
            continue
        marked.add((id(det), word))
        det.setdefault("unread_arc_words", []).append(word)
        counters[tag + "_marked"] = counters.get(tag + "_marked", 0) + 1
        if _FILED is not None:      # ROADMAP 2.656 r2: the arc is not written; these red words stand on the note that is
            _file(_arc_filing_key(h.get("key")), _ME.SPOT, word, "_mark_half_written_arcs", to=det.get("glyph"))
    for k in unwritten:
        if k not in seen_keys and k[0] in ("tie", "slur"):
            counters[k[0] + "_both_ends_unwritten"] = counters.get(k[0] + "_both_ends_unwritten", 0) + 1


def _register_unread_kind_runs(measures: Sequence[Dict[str, Any]], runs: Sequence[Dict[str, Any]], halves: List[Dict[str, Any]]) -> None:
    """ROADMAP 2.343 r2: per part, the written ends of each page run whose kind was not read (`page_arc_bind` `kind_unread`: both ends bound, tie or
    slur not told). Both notes here: `which="both"`, marked on the START note; one here: `start`/`stop` like a tie, kind `arc`."""
    if not runs:
        return
    index: Dict[str, Dict[str, Any]] = {}
    for m in measures:
        for det in m["detections"] or ():
            key = det.get("glyph")
            if key and det.get("category") == "notehead" and not det.get("unison_twin"):
                index.setdefault(str(key), det)
    for r_ in runs:
        s_, t_ = str(r_["start"]), str(r_["stop"])
        if s_ in index and t_ in index:
            halves.append({"key": ("run", r_["row"]), "kind": "arc", "which": "both", "det": index[s_], "missing": None})
            if r_.get("guessed_end"):
                # ROADMAP 2.593 r5: a run left unread because an end's place is GUESSED marks its STOP too -- what that note sounds rests on the arc
                # (a tie carries the start's accidental across the barline: page-facts, Sean 2026-10-30), so its bar is never written plain
                halves.append({"key": ("run", r_["row"]), "kind": "arc", "which": "both", "det": index[t_], "missing": None})
        elif (s_ in index) != (t_ in index):
            halves.append({"key": ("run", r_["row"]), "kind": "arc", "which": "start" if s_ in index else "stop",
                           "det": index[s_ if s_ in index else t_], "missing": t_ if s_ in index else s_})


def _mark_open_runs(measures: Sequence[Dict[str, Any]], runs: Sequence[Dict[str, Any]], counters: Dict[str, int],
                    written: Sequence[Dict[str, Any]] = ()) -> None:
    """ROADMAP 2.594 rule 2 (`OMR_NOT_DROPPED_ARC_OPEN_MARKED`, default ON since 2026-12-17; `not_dropped` states the rule): the note each open run is marked on holds the
    existing red words `arc: tie or slur unread`; the renderer writes them only where that note's event carries no slur and no tie on the arc's side."""
    index: Dict[str, Dict[str, Any]] = {}
    for m in measures:
        for det in m["detections"] or ():
            key = det.get("glyph")
            if key and det.get("category") == "notehead" and not det.get("unison_twin"):
                index.setdefault(str(key), det)
    if _not_dropped.open_arc_chord_members_enabled():
        # ROADMAP 2.593 r8: the runs the page WROTE at each note, per side -- an arc the note carries is one of them before it is the open one
        for w_ in written:
            for g_, role_ in ((w_.get("start"), "start"), (w_.get("stop"), "stop")):
                det = index.get(str(g_)) if g_ else None
                if det is not None:
                    det.setdefault("arc_runs_written", {})
                    det["arc_runs_written"][role_] = det["arc_runs_written"].get(role_, 0) + 1
    for r_ in runs:
        # ROADMAP 2.594 r3 (`OMR_NOT_DROPPED_ARC_BOTH_NOTES`, default ON since 2026-12-17): every note the run names, not only the first
        gots = _not_dropped.open_run_notes(r_) if _not_dropped.arc_both_notes_enabled() else [g_ for g_ in [_not_dropped.open_run_note(r_)] if g_]
        held = False
        for got in gots:
            det = index.get(str(got[0]))
            if det is None:
                continue
            if (ARC_KIND_UNREAD_WORD, got[1]) not in (det.get("open_arc_words") or ()):
                det.setdefault("open_arc_words", []).append((ARC_KIND_UNREAD_WORD, got[1]))
            if r_.get("row") is not None:
                _file("page_arc/%s" % r_["row"], _ME.SPOT, "%s (held for the note; written only where the note carries no arc on that side)" % ARC_KIND_UNREAD_WORD,
                      "_mark_open_runs", to=got[0])
            held = True
        if held:
            counters["open_arc_runs_held_for_a_mark"] = counters.get("open_arc_runs_held_for_a_mark", 0) + 1


def _record_tie_spans(measures: Sequence[Dict[str, Any]],
                      ties: Dict[str, Any], voice_of: Dict[int, int],
                      dropped: Dict[str, int], rec: Optional[Record] = None,
                      counters: Optional[Dict[str, int]] = None) -> List[tuple]:
    """This part's tie spans, in `_paired_spans`' shape, from the record.

    ROADMAP 2.252 r3 (`OMR_UNISON_TIE_VOICE`, default OFF; needs `rec`): a pair whose ends are unisons written as
    two voices is written on the voice on each arc's side (`export_unison.tie_ends`).

    ⚠️ A TIE'S TWO HEADS SOUND ONE PITCH, and this is the one place a pitch
    reading can be CHECKED with no truth file (`record.Checkable`: *"C vs C#
    IS checkable at a tie and nowhere else"*). A pair whose two placed pitches
    differ after EVALUATE is a contradiction: the tie is NOT written and the
    pair is REPORTED (`tie_contradictions`) -- it is evidence one of the two
    pitches, or the pair, is wrong, and says which heads to look at. Same
    STEP with a different spelling (`F#4 -> F4`: the far head of a
    cross-barline tie does not restate its accidental) is counted apart
    (`tie_spelling_differs`), because it names a pitch fix and not a pairing
    fault.
    """
    index: Dict[str, Tuple[int, Dict[str, Any]]] = {}
    twins: Dict[str, Dict[str, Any]] = {}
    for m_idx, m in enumerate(measures):
        for det in m["detections"] or ():
            key = det.get("glyph")
            if key and det.get("category") == "notehead":
                if det.get("unison_twin"):
                    twins.setdefault(str(key), det)     # 2.175's down-voice note of a unison head
                    continue
                index.setdefault(str(key), (m_idx, det))
    voice_on = rec is not None and _export_unison.tie_voice_enabled()
    from . import page_heads as _PH_
    _one_id = rec is not None and _PH_.one_enabled()
    alias = _export_unison.written_member(rec, index) if (voice_on or _one_id) else {}
    seen_spans: set = set()
    spans = []
    within_bar = rec is not None and tie_carry_enabled() and tie_carry_within_bar_enabled()
    for (start, stop), arcs in (_tie_pairs_in_chain_order(ties["pairs"], alias) if within_bar else ties["pairs"].items()):
        orig = (start, stop)
        if voice_on or _one_id:
            # ROADMAP 2.252 r3 (and 2.290 r4: under the one head identity always): an end bound to a box the one-mark-one-note rule (2.58b) did not write is the mark
            # its group DID write (the same ink); counted.
            for end in (start, stop):
                if end not in index and end in alias:
                    counters_ = counters if counters is not None else {}
                    counters_["tie_end_moved_to_its_marks_written_box"] = counters_.get(
                        "tie_end_moved_to_its_marks_written_box", 0) + 1
            if not voice_on:
                # the one identity's alias only moves an end to the written member of its OWN staff (a cross-staff copy of the ink is another staff's note)
                alias = {k: v for k, v in alias.items() if str(k).split("/")[1:4] == str(v).split("/")[1:4]}
            start, stop = alias.get(start, start), alias.get(stop, stop)
        if start not in index or stop not in index:
            # ROADMAP 2.343: a tie with ONE end written is not dropped silently -- the written end is remembered here and, if no part holds
            # both ends of the pair (`_mark_half_written_arcs`, once every part has run), it is MARKED. Nothing is invented: no tie is
            # written onto a note that is not there.
            if (start in index) != (stop in index):
                ties.setdefault("half_written", []).append({
                    "key": ("tie", orig), "kind": "tie", "which": "start" if start in index else "stop",
                    "det": index[start if start in index else stop][1], "missing": stop if start in index else start})
            continue
        ties["consumed"].add(orig)
        (sm, first), (tm, last) = index[start], index[stop]
        if orig in (ties.get("merged_runs") or {}) and _page_arc_bind.two_runs_one_pair_marked_enabled() \
                and ARC_KIND_UNREAD_WORD not in (first.get("unread_arc_words") or ()):
            first.setdefault("unread_arc_words", []).append(ARC_KIND_UNREAD_WORD)          # ROADMAP 2.595 r3: the second arc on this pair, MARKED
            if counters is not None:
                counters["tie_pair_second_run_marked"] = counters.get("tie_pair_second_run_marked", 0) + 1
        if first is last:
            dropped["tie_pair_names_one_note"] += 1
            continue
        p0, p1 = first.get("pitch"), last.get("pitch")
        if (p0 != p1 and rec is not None and tie_carry_enabled() and (sm != tm or within_bar) and p0 and p1
                and _legacy._pitch_step(p0) == _legacy._pitch_step(p1)
                and str(p0)[-1:] == str(p1)[-1:] and not _fold_has_printed_accidental(rec, stop)):
            # ROADMAP 2.252 r4 (`OMR_TIE_CARRIES_ACCIDENTAL`, default ON; page-facts, Sean 2026-10-30, general: "A tie carries an
            # accidental even across a bar line"): the stop of a cross-barline tie that prints no accidental of its own keeps the
            # start's pitch; counted, and the stop's own reading kept on the note.
            # The head's unison twin (2.175: one head, two voices) is the same head: it carries too. Undone below where no link
            # of this pair is written (the carry exists only through a written tie).
            # ROADMAP 2.611 (`OMR_TIE_CARRIES_ACCIDENTAL_WITHIN_BAR`, default ON): the same carry where both notes stand in ONE bar -- the first note's
            # pitch came through an earlier tie, so no sign of THIS bar reached the second note at EVALUATE. Pairs run chain by chain
            # (`_tie_pairs_in_chain_order`), so `first`'s pitch is already its own carried one. Counted apart below.
            carried = [d for d in (last, twins.get(stop)) if d is not None and d.get("pitch") == p1]
            for d in carried:
                d["pitch_before_tie_carry"] = p1
                d["pitch"] = p0
                _decided("_record_tie_spans", d.get("glyph"), "pitch %s" % p0, p1, "a tie carries the accidental: the second note keeps the first note's pitch")
            from . import half_note_heads_along_stem as _HN
            if _HN.enabled() and carried:
                # ROADMAP 2.614 (OFF; the carry itself is 2.252's): an alteration that came from a GUESS stays a guess wherever a tie carries it
                g0 = one_ink_guess_of(rec, start)
                if g0 is None or g0.get("quantity") != Q.ACCIDENTAL:
                    # a chain of ties: the start's alteration was itself carried from a guess (on its note, not in the record)
                    g0 = next((dict(x, carried_from=x.get("carried_from")) for x in ([first.get("guess")] + list((first.get("guess") or {}).get("also") or ()))
                               if isinstance(x, dict) and x.get("rule") == "tie_carries_a_guessed_alteration"), None)
                if g0 is not None and g0.get("quantity") == Q.ACCIDENTAL:
                    for d in carried:
                        if _add_guess(d, dict(g0, stage="EXPORT", rule="tie_carries_a_guessed_alteration", carried_from=start), "tie_carry"):
                            if counters is not None:
                                counters["tie_carried_a_guessed_alteration"] = counters.get("tie_carried_a_guessed_alteration", 0) + 1
            p1 = p0
        else:
            carried = []
        n_spans_before = len(spans)
        if p0 != p1:
            same_step = (_legacy._pitch_step(p0) == _legacy._pitch_step(p1))
            reason = ("tie_spelling_differs" if same_step
                      else "tie_pitch_contradiction")
            dropped[reason] += 1
            entry = {"start": start, "stop": stop, "pitches": [p0, p1],
                     "kind": reason, "arcs": list(arcs)}
            if rec is not None and reason == "tie_pitch_contradiction":
                from . import head_hole_position as _hhp
                if _hhp.r6_enabled():
                    # ROADMAP 2.252 r6 (rides `OMR_HEAD_HOLE_POSITION`): a tie never forces its two heads to one position -- the
                    # refusal NAMES the end whose own position is unsure (its own readings disagree, or a far head whose ledgers were
                    # not read: page-facts, a far head's position is its ledger lines only), so the fix is looked for at that head
                    unsure = _tie_end_unsure(rec, start, stop)
                    if unsure:
                        entry["unsure_ends"] = unsure
                        key_ = "tie_pitch_contradiction_one_end_unsure" if len(unsure) == 1 else "tie_pitch_contradiction_both_ends_unsure"
                        if counters is not None:
                            counters[key_] = counters.get(key_, 0) + 1
            ties["contradictions"].append(entry)
            continue
        ends = [(first, last)]
        if rec is not None and _export_unison.tie_voice_enabled():
            # ROADMAP 2.252 r3 (`OMR_UNISON_TIE_VOICE`): at a unison each voice carries its own tie, by the arc's side
            ends = _export_unison.tie_ends(rec, arcs, first, last, twins.get(start), twins.get(stop),
                                           dropped, counters if counters is not None else {})
        for f_det, l_det in ends:
            # ⚠️ The one-voice rule `_paired_spans` states for every span: the two
            # ends of a tie split across `<voice>` streams are each unpaired.
            # A note `voice_of` does not map (0: its bar was not split) is WRITTEN as `<voice>1`, so it is stream 1 here:
            # Brahms p5 Vl.II bars 42-43 (`5/1/10/6/3` F#5 -> `5/1/10/7/0`), a tie from the upper stream of a split bar into a
            # one-voice bar, was refused as two voices though both ends are written `<voice>1` -- and with it the tie's carried
            # accidental (page-facts, Sean 2026-10-30), writing F5/Ab4 under a printed tie from F#5/A4.
            if (voice_of.get(id(f_det), 0) or 1) != (voice_of.get(id(l_det), 0) or 1) and not (_either_voice(f_det, l_det) and abs(tm - sm) <= 1):
                if not tie_follows_its_head_enabled() or abs(tm - sm) > 1:
                    # with the flag on, still never a tie whose notes stand more than one barline apart (page-facts: a tie joins two ADJACENT
                    # notes of one pitch; Mozart 40 p13 bars 177 -> 179, a whole bar between, was the one such pair on the three movements)
                    dropped["tie_ends_in_two_voices"] += 1
                    continue
                # ROADMAP 2.536 step 2 (`OMR_TIE_FOLLOWS_ITS_HEAD`): the tie follows each head into the voice it is written in (MusicXML's `<tie>` /
                # `<tied>` name the note, not the voice); counted
                if counters is not None:
                    counters["tie_written_across_two_voices"] = counters.get("tie_written_across_two_voices", 0) + 1
            if voice_on:
                if (id(f_det), id(l_det)) in seen_spans:
                    continue                    # two pairs (a mark's two boxes) name one written link: written once
                seen_spans.add((id(f_det), id(l_det)))
            spans.append(((sm, None), (tm, None), f_det, l_det))
        if carried:
            if len(spans) == n_spans_before:            # 2.252 r4: no link written -- the stop keeps its own reading
                for d in carried:
                    d["pitch"] = d.pop("pitch_before_tie_carry")
                key_ = "tie_carry_undone_not_written"
                if sm == tm:
                    key_ = "tie_carry_within_a_bar_undone_not_written"
            else:
                key_ = "tie_carries_the_accidental"
                if sm == tm:
                    key_ = "tie_carries_the_accidental_within_a_bar"       # ROADMAP 2.611, beside the cross-barline count
            if counters is not None:
                counters[key_] = counters.get(key_, 0) + 1
        ties["linked"].append({"start": start, "stop": stop,
                               "pitch": p0, "arcs": list(arcs)})
    return spans


def _head_x_centre(det: Dict[str, Any]) -> Optional[float]:
    """Page-x centre of a notehead detection from its `bbox_page`, or None when the box is missing or malformed."""
    box = det.get("bbox_page")
    try:
        return float(box[0]) + float(box[2]) / 2.0
    except (TypeError, ValueError, IndexError):
        return None


def _anchored_slur_spans(rec: Record, measures, pools, spacings, tops, breaks, voice_of, x_probes, spans: List[tuple],
                         dropped: Dict[str, int], counters: Dict[str, int]) -> List[tuple]:
    """lane-arcs-claim-1029 (`OMR_SLUR_FROM_ANCHORS`, default OFF): the slur spans `Q.SYSTEM_ARC`'s anchors name for the slur GROUPS (one printed
    curve, joined across barlines) that the box-count pairing (`_paired_spans` -> `_noteheads_under`, two notes minimum) bound to fewer than two.

    The curve's two ends were anchored on page pixels to the head beside each (`anchor_left` / `anchor_right`, 2.166): a slur whose BOTH ends are anchored
    on two different heads binds exactly those two (the same end anchors a tie uses). A group the legacy pairing DID bind is left as it is. An end
    head that is not in the file, two heads in two voices, or one head at both ends, is counted, not guessed. Returns the NEW spans only."""
    boxsub: Dict[tuple, List[str]] = collections.defaultdict(list)
    for o in rec.obs_of(Q.ARC_BOX):
        pb = _corners_to_wh(_page_box_of(o))
        if pb is not None:
            boxsub[tuple(pb)].append(o["subject"])
    sysarc: Dict[str, Dict[str, Any]] = {}
    for o in rec.obs_of(Q.SYSTEM_ARC):
        d = o.get("detail") or {}
        if d.get("anchor_left") and d.get("anchor_right"):
            for k in d.get("pieces") or ():
                sysarc[k] = d
    if not sysarc:
        return []
    index: Dict[str, Tuple[int, Dict[str, Any]]] = {}
    for m_idx, m in enumerate(measures):
        for det in m["detections"] or ():
            key = det.get("glyph")
            if key and det.get("category") == "notehead":
                index.setdefault(str(key), (m_idx, det))
    have = {(id(s[2]), id(s[3])) for s in spans}
    out: List[tuple] = []
    seen_pairs = set()
    for segs in _legacy._merge_arcs_across_barlines(measures, pools, spacings, tops, breaks):
        one = [[] for _ in measures]
        for m, b in segs:
            one[m].append(b)
        if _legacy._paired_spans(measures, one, spacings, tops, breaks, voice_of, x_probes=x_probes):
            continue
        ds = [sysarc[s] for _m, b in segs for s in boxsub.get(tuple(b), []) if s in sysarc]
        if not ds:
            counters["slur_group_unanchored"] += 1
            continue
        d = ds[0]
        a, z = str(d["anchor_left"]), str(d["anchor_right"])
        if a not in index or z not in index:
            dropped["slur_anchor_head_not_in_file"] += 1
            continue
        (sm, first), (tm, last) = index[a], index[z]
        if first is last:
            dropped["slur_anchors_one_note"] += 1
            continue
        if not _slur_in_one_voice(voice_of, first, last):
            dropped["slur_anchors_in_two_voices"] += 1
            continue
        if (id(first), id(last)) in have or (a, z) in seen_pairs:
            continue
        # The span keys are (measure, page-x) like the legacy pairing's; `_number_spans` compares them, so a None x would crash it. An unknown x is
        # a counted drop with a reason, never a guessed key.
        xa, xz = _head_x_centre(first), _head_x_centre(last)
        if xa is None or xz is None:
            dropped["slur_anchor_head_x_unknown"] += 1
            continue
        seen_pairs.add((a, z))
        out.append(((sm, xa), (tm, xz), first, last))
        counters["slur_spans_from_anchors"] += 1
    return out


def _drop_unison_same_pitch_slurs(spans: List[tuple], counters: Dict[str, int]) -> List[tuple]:
    """ROADMAP 2.290 gate r3 (the one head identity on; Sean on Litolff p8 m69-70: "a unison half note TIED to a unison eighth note ... in both voices"): an arc between
    two notes of the SAME written pitch whose start is a UNISON head (one head, two voices: `export_unison`'s twin) is, on the page, the unison's two TIES (one per
    voice), not a slur: the detector's class said slur, the voices are not told apart, and the binding is undecided -- so NOTHING is written (counted, named), never a
    slur on voice 1. Flag OFF: untouched (the fold that makes the head a unison head is the one identity's)."""
    from . import page_heads as _PH_
    if not _PH_.one_enabled():
        return spans
    out = []
    for sp in spans:
        first, last = sp[2], sp[3]
        if isinstance(first, dict) and isinstance(last, dict) and (first.get("unison_head") or last.get("unison_head")) and first.get("pitch") and first.get("pitch") == last.get("pitch"):
            counters["slur_unison_same_pitch_binding_undecided"] = counters.get("slur_unison_same_pitch_binding_undecided", 0) + 1
            continue
        out.append(sp)
    return out


def _slur_in_one_voice(voice_of: Dict[int, int], first: Any, last: Any) -> bool:
    """Whether a slur's two ends stand in one voice. A note `voice_of` does not map (0: its bar was not split) is written `<voice>1`, as the ties say
    (`_record_tie_spans`): with `OMR_WIND_NOTES_TOGETHER_ARE_VOICES` on, a slur between such a note and the FIRST voice of a bar THIS RULE split
    (`wind_split`) is one voice. Only that: a bar another rule split (a unison pair, Litolff p2 Bassoons 48) keeps the refusal flag OFF writes
    (ROADMAP 2.519 round 2)."""
    a, b = voice_of.get(id(first), 0), voice_of.get(id(last), 0)
    if a == b or _either_voice(first, last):
        return True
    if not wind_notes_together_are_voices_enabled():
        return False
    for mapped, other, d in ((a, b, first), (b, a, last)):
        if mapped == 1 and other == 0 and d.get("wind_split"):
            return True
    return False


def _page_bound_slur(kind_v: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.223 (`OMR_ARC_BIND_PAGEWIDE`): the `page_binding` of a DECIDED `slur` verdict whose curve was bound at both ends, or None."""
    if not _arc_claim.bind_enabled() or not kind_v or kind_v.get("outcome") != "decided" or kind_v.get("value") != "slur":
        return None
    pb = (kind_v.get("detail") or {}).get("page_binding")
    if not isinstance(pb, dict) or pb.get("kind") != "slur" or not pb.get("start") or not pb.get("stop"):
        return None
    return pb


def _page_bound_slurs(rec: Record, pa_plan: Optional[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """`{curve key: {start, stop, pieces}}` -- every slur CURVE bound at both ends (one entry per printed curve, however many boxes), less the boxes a written
    page-ink run of `pa_plan` replaced. Called by `_arc_reading` (ROADMAP 2.536); every other reader takes its `slurs`."""
    out: Dict[str, Dict[str, Any]] = {}
    if not _arc_claim.bind_enabled():
        return out
    for o in rec.obs_of(Q.ARC_BOX):
        sub = o["subject"]
        if pa_plan is not None and sub in pa_plan["replaced"]:
            continue                # ROADMAP 2.274 step 2: replaced by the page-ink run's arc
        anv = rec.verdict(Q.ARC_IS_NOT_AN_ARC, sub)
        if anv is not None and anv["outcome"] == "decided" and anv["value"] is True:
            continue
        pb = _page_bound_slur(rec.verdict(Q.ARC_KIND, sub))
        if pb is None:
            continue
        c = out.setdefault(str(pb.get("curve") or sub), {"start": str(pb["start"]), "stop": str(pb["stop"]), "pieces": 0})
        c["pieces"] += 1
    return out


def _page_bound_slur_spans(measures, bound: Dict[str, Dict[str, Any]], voice_of: Dict[int, int], have: set, written: set,
                           counters: Dict[str, int], rec: Optional[Record] = None, halves: Optional[List[Dict[str, Any]]] = None,
                           beat: Optional[Dict[str, Dict[str, Any]]] = None, part_i: Optional[int] = None,
                           dropped: Optional[Dict[str, int]] = None) -> List[tuple]:
    """This part's slur spans for the page-bound curves whose two heads are both in the part (`_paired_spans`' shape, keyed by page x like
    `_anchored_slur_spans`). A curve is written ONCE (`written` holds its key across parts); two heads in two voices are counted, never
    written (MusicXML pairs a slur within a voice).

    ROADMAP 2.709 (`OMR_TRACED_SLUR_WRITTEN_AT_ITS_BEATS`, ON; `beat` empty or None: nothing below changes): `beat` holds the curves
    `_traced_slurs_at_beats` decided at their beats, for the part `part_i`. They are written AFTER every curve the binder bound (they only fill),
    each on the first pair of its beats' notes in one voice, nearest its tips first; NEVER where the file already writes a slur from one beat to
    the other (box spans and the binder's, by the file's notes), never in two voices. A kind-unread curve refused here goes back to its red arc."""
    out = _page_bound_slur_spans_binder(measures, bound, voice_of, have, written, counters, rec=rec, halves=halves)
    if beat and part_i is not None:
        out = out + _traced_slur_spans_at_beats(measures, bound, voice_of, have, written, counters, out, beat, part_i, dropped, rec=rec,
                                                halves=halves)
    return out


def _traced_slur_spans_at_beats(measures, bound: Dict[str, Dict[str, Any]], voice_of: Dict[int, int], have: set, written: set,
                                counters: Dict[str, int], out: List[tuple], beat: Dict[str, Dict[str, Any]], part_i: int,
                                dropped: Optional[Dict[str, int]], rec: Optional[Record] = None,
                                halves: Optional[List[Dict[str, Any]]] = None) -> List[tuple]:
    """ROADMAP 2.709: this part's spans for the curves decided at their beats (`_page_bound_slur_spans`' docstring states the rule)."""
    index: Dict[str, Tuple[int, Dict[str, Any]]] = {}
    for m_idx, m in enumerate(measures):
        for det in m["detections"] or ():
            key = det.get("glyph")
            if key and det.get("category") == "notehead":
                index.setdefault(str(key), (m_idx, det))
    pairs = {(a, b) for a, b in have} | {(id(s[2]), id(s[3])) for s in out}
    new: List[tuple] = []
    back: Dict[str, Dict[str, Any]] = {}
    for curve, c in sorted(beat.items()):
        if c.get("part") != part_i or curve in written:
            continue
        d = c["beat"]
        sb = {id(index[g][1]) for g in d["start_beat"] if g in index}
        tb = {id(index[g][1]) for g in d["stop_beat"] if g in index}
        why = _tsb.refused_at_write(sb, tb, pairs, have, bool(d.get("kept_witness")))
        if why is None:
            why = _tsb.NO_PAIR_IN_ONE_VOICE
            for ga in d["starts"]:
                if ga not in index:
                    continue
                for gb in d["stops"]:
                    if gb not in index:
                        continue
                    (sm, first), (tm, last) = index[ga], index[gb]
                    xa, xz = _head_x_centre(first), _head_x_centre(last)
                    if xa is None or xz is None or not _slur_in_one_voice(voice_of, first, last):
                        continue
                    if (sm, xa) > (tm, xz):
                        (sm, xa, first), (tm, xz, last) = (tm, xz, last), (sm, xa, first)
                    new.append(((sm, xa), (tm, xz), first, last))
                    pairs.add((id(first), id(last)))
                    written.add(curve)
                    first.setdefault("slur_run_of", {})[id(last)] = str(curve)[len("page_arc/"):]
                    counters["traced_slur_at_beats_written"] += 1
                    why = None
                    break
                if why is None:
                    break
        if why is not None:
            if dropped is not None:
                dropped[_tsb.COUNT_PREFIX + why] += 1
            if c.get("was") is not None:
                back[curve] = c["was"]                 # its red arc stands, written the binder's way below and in later parts
    if back:
        bound.update(back)
        new = new + _page_bound_slur_spans_binder(measures, back, voice_of, have | pairs, written, counters, rec=rec, halves=halves)
    return new


def _page_bound_slur_spans_binder(measures, bound: Dict[str, Dict[str, Any]], voice_of: Dict[int, int], have: set, written: set,
                                  counters: Dict[str, int], rec: Optional[Record] = None,
                                  halves: Optional[List[Dict[str, Any]]] = None) -> List[tuple]:
    """The page-bound curves the binder (and the detector's bound curves) joined: `_page_bound_slur_spans`' body before ROADMAP 2.709."""
    index: Dict[str, Tuple[int, Dict[str, Any]]] = {}
    for m_idx, m in enumerate(measures):
        for det in m["detections"] or ():
            key = det.get("glyph")
            if key and det.get("category") == "notehead":
                index.setdefault(str(key), (m_idx, det))
    out: List[tuple] = []
    alias: Dict[str, str] = {}
    if rec is not None and _page_arc_bind.write_enabled():
        from . import page_heads as _PH_
        if _PH_.one_enabled():
            alias = _export_unison.written_member(rec, index)
    for curve, c in sorted(bound.items()):
        start, stop = c["start"], c["stop"]
        if alias and str(curve).startswith("page_arc/"):
            # ROADMAP 2.305: the page pass binds a HEAD; where the box it names is one the one-mark-one-note rule did not write, the end is the box its head
            # DID write (the same ink) -- as the tie pairs already do (2.252 r3 / 2.290 r4). Counted.
            for end in (start, stop):
                if end not in index and end in alias:
                    counters["slur_end_moved_to_its_heads_written_box"] += 1
            start, stop = alias.get(start, start), alias.get(stop, stop)
        if curve not in written and halves is not None and (start in index) != (stop in index):
            # ROADMAP 2.343 r2: one end written -- remembered, and MARKED after every part ran if no part wrote the curve (`_mark_half_written_arcs`)
            halves.append({"key": ("slur", curve), "kind": "slur", "which": "start" if start in index else "stop",
                           "det": index[start if start in index else stop][1], "missing": stop if start in index else start})
        if curve in written or start not in index or stop not in index:
            continue
        written.add(curve)
        (sm, first), (tm, last) = index[start], index[stop]
        if not _slur_in_one_voice(voice_of, first, last):
            counters["slur_bound_ends_in_two_voices"] += 1
            written.discard(curve)                      # ROADMAP 2.389 (a): refused is NOT written -- counted not-in-file, with this reason beside it
            continue
        xa, xz = _head_x_centre(first), _head_x_centre(last)
        if xa is None or xz is None:
            counters["slur_bound_head_x_unknown"] += 1
            written.discard(curve)                      # ROADMAP 2.389 (a)
            continue
        if (id(first), id(last)) in have:
            counters["slur_bound_same_as_box_span"] += 1
            continue
        if _page_arc_bind.write_enabled() and any({id(first), id(last)} == {id(s[2]), id(s[3])} for s in out):
            # ROADMAP 2.305 r9 (north star: all ink accounted for one time; Sean's P162, Brahms p0 staff 1: one printed slur read by two detector curves from
            # two staves' cells, both bound to the same two notes and written twice): two readings that join the SAME two notes are one printed slur, written once
            counters["slur_bound_same_two_notes_as_another_reading"] += 1
            continue
        if (sm, xa) > (tm, xz):
            (sm, xa, first), (tm, xz, last) = (tm, xz, last), (sm, xa, first)
        out.append(((sm, xa), (tm, xz), first, last))
        counters["slur_spans_from_page_binding"] += 1
        if str(curve).startswith("page_arc/"):
            # which printed arc this span is, for the arc's own mark (`_note_slur_runs`): its run's row, kept by the two notes it joins
            first.setdefault("slur_run_of", {})[id(last)] = str(curve)[len("page_arc/"):]
        if c.get("unread_kind"):
            first.setdefault("unread_kind_arc_to", []).append(id(last))          # ROADMAP 2.595 r3: numbered in `_pair_arcs`, drawn dashed red
            counters["arc_kind_unread_drawn"] += 1
            if c.get("unread_words") and ARC_KIND_UNREAD_WORD not in (first.get("unread_arc_words") or ()):
                first.setdefault("unread_arc_words", []).append(ARC_KIND_UNREAD_WORD)          # ROADMAP 2.595 r7: its words beside it
    return out


#: ROADMAP 2.271 step 3: an arc's trace end this close (spaces) to its run's own edge (the last cell's right edge / the first cell's left edge) is
#: "at the system's edge". The binder's `edge` (no usable head beyond the end) holds for a curve ending mid-system on a detector miss too; the run's
#: edge is the second witness. NOT CONFIRMED beyond Litolff 984073 / Brahms 317803.
ACROSS_SYSTEMS_EDGE_SPACES = 4.0


def _edge_curves(rec: Record) -> List[Dict[str, Any]]:
    """ROADMAP 2.271 step 3 (`OMR_ARC_ACROSS_SYSTEMS`): one entry per arc CURVE the page binder left at a system's edge with its other end bound to a note --
    `{curve, side, head, x_end, page, system, home}`; `side` is the end that ran off the system ('right': the arc continues on the next system,
    'left': it picked up from the previous one). Read from the binder's own `page_binding` (the ONE traced curve's ends), never from boxes.
    A curve with both ends at an edge, or one end unbound, is no entry (nothing to join from)."""
    out: List[Dict[str, Any]] = []
    seen: set = set()
    sysd: Dict[str, Dict[str, Any]] = {}
    for o in rec.obs_of(Q.SYSTEM_ARC):
        d = o.get("detail") or {}
        for k in d.get("pieces") or ():
            sysd[k] = d
    for o in rec.obs_of(Q.ARC_BOX):
        sub = o["subject"]
        anv = rec.verdict(Q.ARC_IS_NOT_AN_ARC, sub)
        if anv is not None and anv["outcome"] == "decided" and anv["value"] is True:
            continue
        kv = rec.verdict(Q.ARC_KIND, sub)
        det = (kv or {}).get("detail") or {}
        pb = (det.get("grammar") or {}).get("page_binding") or det.get("page_binding")
        if not isinstance(pb, dict) or pb.get("why") != "system_edge":
            continue
        curve = str(pb.get("curve") or sub)
        if curve in seen:
            continue
        seen.add(curve)
        left, right = pb.get("left") or {}, pb.get("right") or {}
        d = sysd.get(sub) or {}
        for side, e, other in (("right", right, left), ("left", left, right)):
            if e.get("edge") and other.get("head"):
                x = d.get("x_%s_page" % side)
                p = _parse_subject(sub)
                tr = d.get("trace") or ()
                box = ([min(t[0] for t in tr), min(t[1] for t in tr), max(t[0] for t in tr), max(t[2] for t in tr)] if tr else None)
                out.append({"curve": curve, "side": side, "head": str(other["head"]), "x_end": None if x is None else float(x),
                            "sp": float(d.get("space_page_px") or 0.0), "page": p["page"], "system": p["system"], "home": pb.get("home"),
                            "pieces": len(d.get("pieces") or ()), "trace_box": box})
    return out


def _across_system_spans(rec: Record, part: Sequence[StaffRun], measures, breaks, voice_of: Dict[int, int], edges: List[Dict[str, Any]],
                         positions: Dict[str, Any], taken: set, counters: Dict[str, int]) -> Tuple[List[tuple], List[tuple]]:
    """ROADMAP 2.271 step 3 (`OMR_ARC_ACROSS_SYSTEMS`, default OFF; Sean 2026-11-05 "Anything that needs to be done to connect arc separated by systems is
    fine"): `(slur_spans, tie_spans)` in `_paired_spans`' shape for this part -- an arc that ran off one run's right edge joined to the piece that picks
    up at the left edge of the NEXT run of the same part, from the first arc's last note to the second's first note.

    EVIDENCE ONLY. Both pieces are the binder's own curves (`_edge_curves`), their notes both in this part, the second run the next one in reading order,
    each piece's end within `ACROSS_SYSTEMS_EDGE_SPACES` of its run's edge, and EXACTLY ONE edge piece on each side of the break in this part: two
    candidates is not written (`arc_across_systems_ambiguous`). A TIE only where the two notes are written at one pitch AND one rounded staff position
    (page-facts: same pitch is read from position) and no note of the voice follows the first in its run or precedes the second in its own; anything
    else is a slur. A note that already starts or ends a span of the part, or two notes in two voices, is counted and not written."""
    index: Dict[str, Tuple[int, Dict[str, Any]]] = {}
    for m_idx, m in enumerate(measures):
        for det in m["detections"] or ():
            key = det.get("glyph")
            if key and det.get("category") == "notehead" and not det.get("unison_twin"):
                index.setdefault(str(key), (m_idx, det))
    starts = sorted(set(breaks))
    run_of = lambda m: sum(1 for b in starts if b <= m)                      # noqa: E731
    first_m = {r: ([0] + starts)[r] for r in range(len(starts) + 1)}
    last_m = {r: (starts + [len(measures)])[r] - 1 for r in range(len(starts) + 1)}
    mine = [c for c in edges if c["head"] in index]
    counters["arc_across_systems_edge_pieces_in_a_part"] += len(mine)
    right = collections.defaultdict(list)
    left = collections.defaultdict(list)
    for c in mine:
        m = index[c["head"]][0]
        r = run_of(m)
        # the second witness: the trace end stands at its run's own edge
        box = measures[last_m[r]]["bbox_page_px"]
        if c["x_end"] is None or c["sp"] <= 0 or (c["side"] == "right" and not box):
            counters["arc_across_systems_edge_unverified"] += 1
            continue
        if c["side"] == "right":
            gap = float(box[2]) - c["x_end"]
        else:
            # the first cell of a run holds the header (clef, key, meter), so the left witness is the run's FIRST NOTE: the piece begins no farther
            # before it than the same distance
            xs_ = [_head_x_centre(d) for m in range(first_m[r], last_m[r] + 1) for d in (measures[m]["detections"] or ())
                   if d.get("category") == "notehead"]
            xs_ = [x for x in xs_ if x is not None]
            if not xs_:
                counters["arc_across_systems_edge_unverified"] += 1
                continue
            gap = min(xs_) - c["x_end"]
        if gap < 0 and c["side"] == "left":
            counters["arc_across_systems_end_inside_its_run"] += 1
            continue
        if gap > ACROSS_SYSTEMS_EDGE_SPACES * c["sp"]:
            counters["arc_across_systems_end_inside_its_run"] += 1
            continue
        (right if c["side"] == "right" else left)[r].append((c, m))
    slurs: List[tuple] = []
    ties: List[tuple] = []
    for r, rs in sorted(right.items()):
        ls = left.get(r + 1) or []
        if not ls:
            counters["arc_across_systems_no_pickup"] += len(rs)
            if _page_arc_bind.edge_to_next_first_note_enabled():
                # ROADMAP 2.595 r4 (`OMR_ARC_EDGE_TO_NEXT_FIRST_NOTE`, default ON): no pickup piece traced -- the leaving piece ends at the first note
                for c, ma in rs:
                    _x_slur, _x_tie = _edge_to_next_first_note(c, ma, r, index, voice_of, taken, positions, measures, first_m, last_m, counters)
                    if _x_slur is not None:
                        slurs.append(_x_slur)
                    if _x_tie is not None:
                        ties.append(_x_tie)
            continue
        if len(rs) == 1 and len(ls) == 1:
            pairs_ = [(rs[0], ls[0])]
        elif _page_arc_bind.join_by_height_enabled():
            # ROADMAP 2.358 (iii) (`OMR_ARC_JOIN_BY_HEIGHT`): more than one piece on a side of the break -- each joins the ONE piece across it curved the
            # same way at the same height on the staff (`page_arc_bind.pair_by_height`); a piece with none or two is not joined, counted
            ij = _page_arc_bind.pair_by_height([c for c, _m in rs], [c for c, _m in ls])
            pairs_ = [(rs[i], ls[j]) for i, j in ij]
            counters["arc_across_systems_joined_by_height"] += len(pairs_)
            counters["arc_across_systems_ambiguous"] += len(rs) - len(pairs_)
        else:
            pairs_ = []
            counters["arc_across_systems_ambiguous"] += len(rs)
        for (a, ma), (b, mb) in pairs_:
            _x_slur, _x_tie = _join_one_pair(a, ma, b, mb, r, index, voice_of, taken, positions, measures, first_m, last_m, counters)
            if _x_slur is not None:
                slurs.append(_x_slur)
            if _x_tie is not None:
                ties.append(_x_tie)
        if _page_arc_bind.edge_to_next_first_note_enabled():
            # ROADMAP 2.595 r4: a leaving piece no pickup piece was paired with (the traced pickups belong to its neighbours) ends at its first note too
            paired = {id(a) for (a, _ma), _b in pairs_}
            # r10: a traced pickup left UNPAIRED (two candidates, or none of its height) is a reading we could not decide; where it stands at the very
            # note this rule would take, the pair stays refused as before (counted `edge_to_first_note_pickup_unpaired_there`), never answered here
            held = {str(b.get("head")) for b, _mb in ls if id(b) not in {id(b_) for _a, (b_, _m) in pairs_}}
            for c, ma in rs:
                if id(c) in paired:
                    continue
                _x_slur, _x_tie = _edge_to_next_first_note(c, ma, r, index, voice_of, taken, positions, measures, first_m, last_m, counters,
                                                           held=held)
                if _x_slur is not None:
                    slurs.append(_x_slur)
                if _x_tie is not None:
                    ties.append(_x_tie)
    return slurs, ties


#: ROADMAP 2.595 r4: heads of one chord stand within this many spaces of each other across (a second's head beside its neighbour, ~1.4 sp on Litolff
#: Horns 48); OURS, not a convention
EDGE_CHORD_SPACES = 1.8


def _edge_to_next_first_note(c, ma, r, index, voice_of, taken, positions, measures, first_m, last_m, counters,
                             held: Optional[set] = None) -> Tuple[Optional[tuple], Optional[tuple]]:
    """ROADMAP 2.595 r4 (`OMR_ARC_EDGE_TO_NEXT_FIRST_NOTE`; `page_arc_bind.edge_to_first_note` decides): a right-edge piece `c` with no pickup piece on
    the next run of its part ends at that run's first note of its voice. `(slur_span, None)` -- the arc drawn with its kind unread (dashed, the words) --
    `(None, tie_span)`, or `(None, None)` with the refusal counted (`edge_to_first_note_<why>`). Every value: the notes are the record's written heads
    (their boxes name them), their places the place reader's (`positions`, read from the head's ink), the part the instrument."""
    def cnt(why):
        counters["edge_to_first_note_" + why] += 1
        return None, None
    if (r + 1) not in first_m:
        return cnt("no_next_system")
    first = index[c["head"]][1]
    xa = _head_x_centre(first)
    sp = float(c.get("sp") or 0.0)
    if xa is None or sp <= 0:
        return cnt("head_x_unknown")
    v = voice_of.get(id(first), 0)
    heads = lambda rr: [(m, d) for m in range(first_m[rr], last_m[rr] + 1) for d in (measures[m]["detections"] or ())          # noqa: E731
                        if d.get("category") == "notehead" and not d.get("unison_twin") and _head_x_centre(d) is not None]
    mine = [(m, d) for m, d in heads(r) if voice_of.get(id(d), 0) == v]
    # a chord's heads stand within one head's width of each other (a second sits beside its neighbour): EDGE_CHORD_SPACES
    if any(_head_x_centre(d) > xa + EDGE_CHORD_SPACES * sp for _m, d in mine):
        return cnt("not_the_last_note")          # NEVER: an arc that ends at a note inside its system
    leave_chord = [d for _m, d in mine if abs(_head_x_centre(d) - xa) <= EDGE_CHORD_SPACES * sp]
    nxt = [(m, d) for m, d in heads(r + 1) if voice_of.get(id(d), 0) == v] or [(m, d) for m, d in heads(r + 1) if voice_of.get(id(d), 0) == 0]
    if not nxt:
        return cnt("no_first_note")
    x0 = min(_head_x_centre(d) for _m, d in nxt)
    mb = min(m for m, d in nxt if _head_x_centre(d) - x0 <= EDGE_CHORD_SPACES * sp)
    if mb != first_m[r + 1]:
        return cnt("first_note_not_in_first_bar")          # NEVER: the next system's first bar holds no note of the voice
    if any(str(d.get("category") or "").startswith("rest") and (_head_x_centre(d) or 1e9) < x0 for d in (measures[mb]["detections"] or ())):
        return cnt("rest_before_first_note")
    next_chord = [d for _m, d in nxt if _head_x_centre(d) - x0 <= EDGE_CHORD_SPACES * sp]
    try:
        pa_, sa_ = (int(v_) for v_ in str(first.get("glyph")).split("/")[1:3])
        pb_, sb_ = (int(v_) for v_ in str(next_chord[0].get("glyph")).split("/")[1:3])
    except (TypeError, ValueError):
        return cnt("place_unknown")
    if not ((pb_ == pa_ and sb_ == sa_ + 1) or (pb_ == pa_ + 1 and sb_ == 0)):
        return cnt("partner_page_not_in_record")
    item = lambda d: {"key": str(d.get("glyph")), "pos": positions.get(str(d.get("glyph"))), "pitch": d.get("pitch")}          # noqa: E731
    dec = _page_arc_bind.edge_to_first_note(item(first), [item(d) for d in leave_chord], [item(d) for d in next_chord])
    if "refused" in dec:
        return cnt(dec["refused"])
    last = next(d for d in next_chord if str(d.get("glyph")) == dec["to"])
    if held and dec["to"] in held:
        return cnt("pickup_unpaired_there")          # NEVER: answer a pair the join across the break could not tell (r10)
    if id(first) in taken or id(last) in taken:
        return cnt("end_already_spanned")
    if not _slur_in_one_voice(voice_of, first, last):
        return cnt("two_voices")
    taken.add(id(first)); taken.add(id(last))
    span = ((ma, xa), (mb, _head_x_centre(last)), first, last)
    if dec["kind"] == "tie":
        counters["edge_to_first_note_tie"] += 1
        counters["tie_spans_across_systems"] += 1
        return None, span
    # two pitches: one arc whose kind is unread -- drawn dashed in the unread red (numbered in `_pair_arcs`), the words on its first note
    first.setdefault("unread_kind_arc_to", []).append(id(last))
    if ARC_KIND_UNREAD_WORD not in (first.get("unread_arc_words") or ()):
        first.setdefault("unread_arc_words", []).append(ARC_KIND_UNREAD_WORD)
    counters["edge_to_first_note_unread_kind_drawn"] += 1
    counters["slur_spans_across_systems"] += 1
    return span, None


def _join_one_pair(a, ma, b, mb, r, index, voice_of, taken, positions, measures, first_m, last_m, counters) -> Tuple[Optional[tuple], Optional[tuple]]:
    """ROADMAP 2.271 step 3's body for ONE right-edge piece `a` (bar `ma`) and left-edge piece `b` (bar `mb`) across the break after run `r`, unchanged
    (moved out of `_across_system_spans` by 2.358 (iii) so several pairs of one part can each be joined): `(slur_span, None)`, `(None, tie_span)` or
    `(None, None)` with the refusal counted."""
    if str(a.get("curve", "")).startswith("page_arc/") or str(b.get("curve", "")).startswith("page_arc/"):
        # ROADMAP 2.305 r4: the next RUN of the part is not always the next SYSTEM of the page: a record that holds pages 0 and 11 only puts page 11's first
        # system right after page 0's last (2305 r4 measured: a slur written from Brahms p0 to p11). The two halves must stand on physically consecutive
        # systems -- the same page's next system, or the next page's first; otherwise the partner page is not in the record (counted, nothing written).
        pa_, sa_ = (int(v) for v in str(a["head"]).split("/")[1:3])
        pb_, sb_ = (int(v) for v in str(b["head"]).split("/")[1:3])
        if not ((pb_ == pa_ and sb_ == sa_ + 1) or (pb_ == pa_ + 1 and sb_ == 0)):
            counters["arc_across_systems_partner_page_not_in_record"] += 1
            return None, None
    first, last = index[a["head"]][1], index[b["head"]][1]
    if first is last or not _slur_in_one_voice(voice_of, first, last):
        counters["arc_across_systems_two_voices"] += 1
        return None, None
    if id(first) in taken or id(last) in taken:
        counters["arc_across_systems_end_already_spanned"] += 1
        return None, None
    xa, xz = _head_x_centre(first), _head_x_centre(last)
    if xa is None or xz is None:
        counters["arc_across_systems_head_x_unknown"] += 1
        return None, None
    v = voice_of.get(id(first), 0)
    # nothing of the voice after the first note in its run, nothing before the second in its own: the two are adjacent in the part
    after = any(d is not first and voice_of.get(id(d), 0) == v and (_head_x_centre(d) or -1e9) > xa + 1.0
                for m in range(first_m[r], last_m[r] + 1) for d in (measures[m]["detections"] or ()) if d.get("category") == "notehead")
    before = any(d is not last and voice_of.get(id(d), 0) == v and (_head_x_centre(d) or 1e9) < xz - 1.0
                 for m in range(first_m[r + 1], last_m[r + 1] + 1) for d in (measures[m]["detections"] or ()) if d.get("category") == "notehead")
    pa, pz = positions.get(a["head"]), positions.get(b["head"])
    is_tie = (not after and not before and first.get("pitch") and first.get("pitch") == last.get("pitch")
              and pa is not None and pa == pz)
    span = ((ma, xa), (mb, xz), first, last)
    taken.add(id(first)); taken.add(id(last))
    if is_tie:
        counters["tie_spans_across_systems"] += 1
        return None, span
    from . import half_note_heads_along_stem as _HN
    if _HN.enabled() and not after and not before and pa is not None and pa == pz and first.get("pitch") and last.get("pitch"):
        # ROADMAP 2.614 (OFF): two adjacent notes at ONE place whose written pitches differ (round 6: only by an alteration -- a guessed accidental,
        # a carried one; round 7: in any way -- a head whose place was read along its stem while its written pitch is still its box's): tie or
        # slur is not read from the two pitches -- drawn with its kind unread, the words on its first note; never a plain slur (full-size p1
        # Bassoons 48 D3 -> p2 49, his tie: the p2 head read at D3, written Eb3 from its box)
        first.setdefault("unread_kind_arc_to", []).append(id(last))
        if ARC_KIND_UNREAD_WORD not in (first.get("unread_arc_words") or ()):
            first.setdefault("unread_arc_words", []).append(ARC_KIND_UNREAD_WORD)
        counters["arc_across_systems_one_place_two_alterations_unread"] += 1
    counters["slur_spans_across_systems"] += 1
    return span, None


def _with_across_system_joins(kind: str, spans: Sequence[tuple], x_slurs: Sequence[tuple], x_ties: Sequence[tuple],
                              counters: Dict[str, int]) -> List[tuple]:
    """ROADMAP 2.271 step 3 / 2.305 r5: this kind's spans with the part's arcs joined across a system break (`_across_system_spans`) added.

    A note that already STARTS a span of this kind is not the start of a join, and one that already ENDS one is not its end (counted,
    `arc_across_systems_end_already_spanned`). For a TIE only the same end counts: a tie chain's middle note ends one tie and starts the next
    (2.305 r5, Sean's r4 tile 4: Brahms p11 Fag. F#4 tied bar 9 -> 10 -> over the break; the join's tie was refused because the note
    already ENDED the bar-9 tie). A slur keeps the older rule (either end held refuses), not measured here.
    A span of this kind on the SAME two notes as a join of the OTHER kind is the same arc read a second time (the older box pairing
    merges the two pieces across the break too) -- the join decides the kind from the two notes, so that span is dropped
    (`arc_across_systems_other_kind_span_replaced`)."""
    joins = x_slurs if kind == "slur" else x_ties if kind == "tie" else ()
    other = x_ties if kind == "slur" else x_slurs if kind == "tie" else ()
    out = list(spans)
    if other:
        pairs = {(id(s[2]), id(s[3])) for s in other}
        kept = [s for s in out if (id(s[2]), id(s[3])) not in pairs]
        counters["arc_across_systems_other_kind_span_replaced"] += len(out) - len(kept)
        out = kept
    if not joins:
        return out
    starts = {id(s[2]) for s in out}
    ends = {id(s[3]) for s in out}
    for s in joins:
        if kind == "tie":
            held = id(s[2]) in starts or id(s[3]) in ends
        else:
            held = bool({id(s[2]), id(s[3])} & (starts | ends))
        if held:
            counters["arc_across_systems_end_already_spanned"] += 1
            counters[kind + "_spans_across_systems"] -= 1
            continue
        out.append(s)
    return out


def _retire_old_tie_pairs(record_ties: Dict[str, Any]) -> int:
    """ROADMAP 2.305 r9 (Sean 2026-11-13 NO OLD READER BESIDE THE NEW ONE; north star: all ink accounted for one time). Called with the page pass ON only:
    a tie is written only from ink a reader of ours traced to its two notes -- a page-ink run (added after this) or a detector curve bound at both ends
    (`Q.TIE_PAIR` reason `paired_by_page_binding`). A pair the old rule made from a box and the heads flanking it is dropped here. Returns how many."""
    n = 0
    reasons = record_ties.get("reasons") or {}
    for key in list(record_ties["pairs"]):
        if "paired_by_page_binding" not in reasons.get(key, ()):
            del record_ties["pairs"][key]
            n += 1
    return n


def _step_rule_heads(rec: Record) -> set:
    """ROADMAP 2.469 round 4 (STAGED EXPORT; only with `OMR_CHORD_HEAD_AT_ITS_STEP` on, its default): the glyph keys of the heads the chord-head-at-its-step
    rule wrote (`dyad_head_rescue.STEP_SOURCE_READ` in the box's `read_as`). Empty with the flag off."""
    from . import dyad_head_rescue as _DHR
    if not _DHR.step_enabled():
        return set()
    return {o["subject"] for o in rec.obs_of(Q.GLYPH_BOX) if (o.get("detail") or {}).get("read_as") == _DHR.STEP_SOURCE_READ}


def _hold_arcs_on_guessed_step_heads(spans: Sequence[tuple], step_heads: set, kind: str, halves: List[Dict[str, Any]], held: set,
                                     counters: Dict[str, int]) -> List[tuple]:
    """ROADMAP 2.469 round 4 (only with `OMR_CHORD_HEAD_AT_ITS_STEP` on, its default; CLAUDE.md section 4 "nothing uncertain is ever written unmarked").

    THE RULE, as a musician would say it: never a plain slur or tie on a note we guessed. A SLUR with a head this rule wrote at
    either end is NOT written (ties: see below); the arc is held unread and its first note says so in red (`arc: tie or slur unread`, the word a both-ends-written arc
    of unread kind already uses) -- the exporter draws no blue arc (a `<slur>` carries no colour), so held-and-marked is the honest form. Which of
    slur or tie it is stays the binder's question, not decided here. Counted `arc_held_on_a_guessed_step_head_<kind>`. Returns the spans kept."""
    if kind != "slur":
        # A TIE joins two heads of ONE pitch: the record's pairing already needs the same pitch read at both ends, a second witness a slur
        # (two pitches) has not. Measured 2026-12-14 (Litolff p2 + p3): holding ties as well turned two RIGHT ties of Sean's bars (Oboes 36,
        # Clarinets 53) into marked-unread ones, the note being the one OFF wrote. Ties stay as the record's verdict.
        return list(spans)
    kept: List[tuple] = []
    for sp in spans:
        first, last = sp[2], sp[3]
        if str(first.get("glyph")) in step_heads or str(last.get("glyph")) in step_heads:
            key = ("run", ("step_head_arc", kind, id(first), id(last)))
            halves.append({"key": key, "kind": "arc", "which": "both", "det": first, "missing": None})
            held.add(key)
            counters["arc_held_on_a_guessed_step_head_" + kind] += 1
            continue
        kept.append(sp)
    return kept


def _mark_slur_over_its_own_tie(slurs: Sequence[Tuple[int, Any, Any, Any]], ties: Sequence[Tuple[Any, Any]], counters: Dict[str, int]) -> None:
    """ROADMAP 2.595 r5 (`OMR_ARC_UNREAD_KIND_DRAWN`). THE RULE (page-facts: "of stacked arcs the nearer is the tie"; a slur over a tie STARTS where the tie
    starts): a written slur that ENDS at the note a written tie ends at, where the slur begins at the same pitch earlier than the tie does -- the slur
    stands over a tie it does not start with, on one held pitch -- is the chain of ties read as one curve (Litolff p3 Horns 62-64: his ties 62~63~64,
    one traced curve through the bar-63 head, written a slur 62->64). We cannot tell it from a portato slur over repeated notes, so it is drawn dashed,
    unread red, never plain. NEVER: a slur that starts with the tie (his slur over a tie, Brahms p1); different pitches at its two ends; a tie that is not
    written. The pitches are the written notes'."""
    into = {id(b): a for a, b in ties}
    for number, first, last, _a in slurs:
        a = into.get(id(last))
        if a is None or a is first or not first.get("pitch") or first.get("pitch") != last.get("pitch") or a.get("pitch") != last.get("pitch"):
            continue
        if number in (first.get("unread_slur_numbers") or ()):
            continue
        first.setdefault("unread_slur_numbers", []).append(number)
        last.setdefault("unread_slur_stop_numbers", []).append(number)
        if ARC_KIND_UNREAD_WORD not in (first.get("unread_arc_words") or ()):
            first.setdefault("unread_arc_words", []).append(ARC_KIND_UNREAD_WORD)
        counters["slur_over_its_own_tie_drawn_unread"] = counters.get("slur_over_its_own_tie_drawn_unread", 0) + 1


def _seen_line_in_file(run: Dict[str, Any], marks: Dict[str, Dict[str, bool]], runs: Sequence[Dict[str, Any]]) -> bool:
    """ROADMAP 2.621: does the FILE already draw this traced run (round 1's `drawn`)? A written run whose kind's mark is on its notes (a tie: its first note
    tied on or its second tied from; a slur: its first note's chord starts or ends a slur; or both notes carry an arc and another written run of the kind
    shares a note); a kind-unread run bound at both ends (2.595 r3 draws it dashed red); an edge run whose note carries an arc. `marks` is the file's arcs
    per written note BEFORE this rule draws anything."""
    st, sp = marks.get(str(run.get("start"))), marks.get(str(run.get("stop")))
    if run.get("status") == _page_arc_bind.WRITTEN:
        k = run.get("kind")
        ok = bool(st and sp and ((k == "tie" and (st["tie_start"] or sp["tie_stop"])) or (k == "slur" and st["slur"])))
        if not ok and st and sp and (st["tie"] or st["slur"]) and (sp["tie"] or sp["slur"]):
            ok = any(o is not run and o.get("status") == _page_arc_bind.WRITTEN and o.get("kind") == k
                     and {o.get("start"), o.get("stop")} & {run.get("start"), run.get("stop")} for o in runs)
        return ok
    if run.get("kind_unread") and run.get("start") and run.get("stop"):
        return True
    if run.get("edge"):
        eh = marks.get(str(run.get("edge_head") or ""))
        if eh and (eh["slur"] or eh["tie"]):
            return True
    return False


def _traced_slurs_at_beats(rec: Record, parts: Sequence[Sequence[StaffRun]], pa_plan: Dict[str, Any], bound_slurs: Dict[str, Dict[str, Any]],
                           dropped: Dict[str, int], counters: Dict[str, int],
                           report: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Dict[str, Any]]:
    """ROADMAP 2.709 (`OMR_TRACED_SLUR_WRITTEN_AT_ITS_BEATS`, default ON; the rule, its nevers and ink-or-box per value are
    `traced_slur_at_beats`'). STAGED EXPORT, before the parts' arcs are paired: every traced page-arc run the binder left unwritten, or bound
    with its kind unread, is decided at its BEATS -- the written beat its own left tip stands at and the one its right tip stands at, on the
    run's own staff -- and returned `{page_arc/<row>: {start, stop, pieces, part, beat, was}}` for `_page_bound_slur_spans` to write AFTER the
    binder's slurs, plain. A kind-unread run decided here leaves `bound_slurs` (its red arc) and keeps it in `was`: the writer gives it back where
    it refuses. Each run not decided is counted in `dropped` by its reason; nothing else is touched (no note, voice, chord, length, accidental)."""
    index = _arc_seen.ink_index(list(rec.obs_of(Q.PAGE_ARC)) + list(rec.obs_of(Q.PAGE_STROKE)))
    claimed: Dict[str, List[int]] = {}
    for o in rec.obs_of(Q.CLAIMED_AREA):
        d = o.get("detail") or {}
        if d.get("owner") == "head" and d.get("page_strokes"):
            for g in d.get("members") or ():
                claimed.setdefault(str(g), []).extend(int(s_) for s_ in d["page_strokes"])
    staff_heads: Dict[Tuple[int, int, int], List[Dict[str, Any]]] = {}
    for pi, part in enumerate(parts):
        measures = _flatten_part(part)[0]
        for m_idx, m in enumerate(measures):
            dets = m["detections"] or []
            if not any(d.get("category") == "notehead" for d in dets):
                continue
            for e_i, ev in enumerate(_group_chords(dets)):
                for d in ev.get("noteheads") or ():
                    g = d.get("glyph")
                    if not g or d.get("unison_twin"):
                        continue
                    st = _arc_seen.staff_of_glyph(str(g))
                    box = d.get("bbox_page")
                    try:
                        x, w = float(box[0]), float(box[2])
                    except (TypeError, ValueError, IndexError):
                        continue
                    if st is None:
                        continue
                    staff_heads.setdefault(st, []).append(dict(glyph=str(g), ev=(pi, m_idx, e_i), cx=x + w / 2.0, w=w, box=(x, x + w),
                                                               page_box=(x, float(box[1]), x + w, float(box[1]) + float(box[3])),
                                                               ink=None, pitch=d.get("pitch"), part=pi))
    # each written head's own ink, page by page (the box only says where to look)
    by_page: Dict[int, Dict[str, Tuple[float, float, float, float]]] = {}
    for st, hs in staff_heads.items():
        by_page.setdefault(st[0], {}).update({h["glyph"]: h["page_box"] for h in hs})
    own: Dict[str, Any] = {}
    for page, boxes in by_page.items():
        strokes = index["strokes"].get(page, {})
        own.update(_tsb.own_ink_extents([dict(id=g, box=b, strokes=claimed.get(g, ())) for g, b in sorted(boxes.items())], strokes))
    for hs in staff_heads.values():
        for h in hs:
            h["ink"] = own.get(h["glyph"])
    beats_by_staff = {st: _tsb.beats_of(hs) for st, hs in staff_heads.items()}
    runs: List[Dict[str, Any]] = []
    keys = set()
    for r_ in pa_plan["runs"]:
        key = (r_.get("row"), r_.get("piece"))
        if r_.get("row") is None or key in keys:
            continue
        keys.add(key)
        runs.append(r_)
    inks = {id(r_): _arc_seen.line_ink(index, r_) for r_ in runs}
    written_lines = [(_tsb.home_staff(r_), inks[id(r_)]) for r_ in runs
                     if r_.get("status") == _page_arc_bind.WRITTEN and not r_.get("kind_unread") and inks[id(r_)] is not None]
    decisions: List[Dict[str, Any]] = []
    for r_ in runs:
        ik = inks[id(r_)]
        home = _tsb.home_staff(r_)
        if ik is None or _tsb.not_eligible(r_):
            dec = _tsb.decide(r_, ik, None, sagitta_spaces=None, on_written_ink=False)
        elif home is None:
            dec = dict(row=str(r_.get("row")), decided=False, why=_tsb.NO_HOME_STAFF)
        else:
            on_written = any(h == home and _arc_seen.same_ink_share(ik, o) >= _arc_seen.SAME_INK_SHARE for h, o in written_lines)
            line = index["lines"].get(str(r_.get("row"))) or {}
            dec = _tsb.decide(r_, ik, beats_by_staff.get(home), sagitta_spaces=line.get("sagitta_spaces"), on_written_ink=on_written)
        if dec.get("decided"):
            # a detector box that witnesses this curve and keeps its own arc (no settled run replaced it): the old path may write this curve from it
            dec["kept_witness"] = any(str(w) not in pa_plan["replaced"] for w in r_.get("witnesses") or ())
        dec["run"] = r_
        decisions.append(dec)
    _tsb.choose(decisions)
    out: Dict[str, Dict[str, Any]] = {}
    for dec in decisions:
        r_ = dec.pop("run")
        if report is not None:
            report.append({k: v for k, v in dec.items()})
        if not dec["decided"]:
            if dec["why"] not in (_tsb.WRITTEN_BY_THE_BINDER, _tsb.NO_ROW):
                dropped[_tsb.COUNT_PREFIX + str(dec["why"])] += 1
            continue
        curve = "page_arc/%s" % r_["row"]
        out[curve] = {"start": dec["starts"][0] if dec["starts"] else None, "stop": dec["stops"][0] if dec["stops"] else None, "pieces": 1,
                      "part": dec["part"], "beat": dec, "was": bound_slurs.pop(curve, None) if r_.get("kind_unread") else None}
        counters["traced_slur_at_beats_decided"] += 1
    return out


def _drop_open_words_of_written_runs(parts: Sequence[Sequence[StaffRun]], open_runs: Sequence[Dict[str, Any]], rows: set,
                                     counters: Dict[str, int]) -> None:
    """ROADMAP 2.709: an open run now written plain at its beats -- its own red words go (the slur stands for it); another open run's words at
    that note stay. The same rule `_draw_seen_not_joined` applies to a run it draws blue."""
    if not rows or not open_runs:
        return
    heads: Dict[str, List[Dict[str, Any]]] = {}
    for part in parts:
        for m in _flatten_part(part)[0]:
            for d in m["detections"] or ():
                if d.get("glyph") and d.get("category") == "notehead":
                    heads.setdefault(str(d["glyph"]), []).append(d)
    still: Dict[Tuple[str, str], int] = collections.Counter()
    for r_ in open_runs:
        if str(r_.get("row")) not in rows:
            for g_, role_ in _not_dropped.open_run_notes(r_):
                still[(str(g_), role_)] += 1
    for r_ in open_runs:
        if str(r_.get("row")) not in rows:
            continue
        for g_, role_ in _not_dropped.open_run_notes(r_):
            if still[(str(g_), role_)]:
                continue
            for d in heads.get(str(g_), ()):
                w_ = d.get("open_arc_words")
                if w_ and (ARC_KIND_UNREAD_WORD, role_) in w_:
                    w_.remove((ARC_KIND_UNREAD_WORD, role_))
                    counters["traced_slur_at_beats_red_words_replaced_by_its_slur"] += 1


def _draw_seen_not_joined(rec: Record, parts: Sequence[Sequence[StaffRun]], pa_plan: Dict[str, Any],
                          slur_spans: Dict[int, List[Tuple[int, Any, Any]]], voice_maps: Dict[int, Dict[int, int]],
                          open_runs: Sequence[Dict[str, Any]], dropped: Dict[str, int], counters: Dict[str, int],
                          tie_report: Optional[Dict[str, Any]] = None, beat_rows: Optional[set] = None) -> None:
    """ROADMAP 2.621 (`OMR_ARC_SEEN_NOT_JOINED_DRAWN`, default ON; the rule and its nevers are `arc_seen_not_joined`'s). STAGED EXPORT, after every part's
    arcs: each traced page-arc line the file draws in no arc is drawn ONCE as a blue dashed slur (`seen_slur_numbers`, written by `_dashed_seen_slurs`; the
    LilyPond twin in `lilypond._lily_event_marked`) with blue words on its first note (`seen_arc_words`, `_seen_arc_word_xml`), its kind open. Only
    `slur_states` and these marks are added to the two notes: no note, voice, chord, length or accidental is touched, and nothing here is read by
    `_decide_wind_voice_bars` (2.595 r10: a mark never gives a bar's voices back). Every line not drawn is counted in `arcs_not_written` by its reason."""
    index = _arc_seen.ink_index(list(rec.obs_of(Q.PAGE_ARC)) + list(rec.obs_of(Q.GLYPH_STROKES)) + list(rec.obs_of(Q.PAGE_STROKE))
                                + list(rec.obs_of(Q.CLAIMED_AREA)))
    # the WRITTEN notes, by glyph: each copy (a staff written in two parts has two), its part, bar, event
    heads: Dict[str, List[Dict[str, Any]]] = {}
    ev_dets: Dict[Tuple[int, int, int], List[Dict[str, Any]]] = {}
    for pi, part in enumerate(parts):
        measures = _flatten_part(part)[0]
        for m_idx, m in enumerate(measures):
            dets = m["detections"] or []
            if not any(d.get("category") == "notehead" for d in dets):
                continue
            for e_i, ev in enumerate(_group_chords(dets)):
                hs = [d for d in (ev.get("noteheads") or ()) if d.get("glyph") and not d.get("unison_twin")]
                ev_dets[(pi, m_idx, e_i)] = list(ev.get("noteheads") or ())
                for d in hs:
                    heads.setdefault(str(d["glyph"]), []).append(dict(pi=pi, m=m_idx, det=d, ev=(pi, m_idx, e_i)))
    # the file's own arcs per written note, before anything is drawn here (a slur hangs on the chord; a tie on its head)
    marks: Dict[str, Dict[str, bool]] = {}
    for g, copies in heads.items():
        mk = dict(slur=False, tie=False, tie_start=False, tie_stop=False)
        for c in copies:
            if any(x.get("slur_states") for x in ev_dets[c["ev"]]):
                mk["slur"] = True
            mk["tie_start"] |= bool(c["det"].get("tied_to_next"))
            mk["tie_stop"] |= bool(c["det"].get("tied_from_prev"))
        mk["tie"] = mk["tie_start"] or mk["tie_stop"]
        marks[g] = mk
    notes = {g: dict(staff=_arc_seen.staff_of_glyph(g), boxes=_arc_seen.note_ink_boxes(index, g)) for g in heads}
    runs: List[Dict[str, Any]] = []
    seen_keys = set()
    for r_ in pa_plan["runs"]:
        key = (r_.get("row"), r_.get("piece"))
        if r_.get("row") is None or key in seen_keys:
            continue
        seen_keys.add(key)
        runs.append(r_)
    lines = []
    for r_ in runs:
        ik = _arc_seen.line_ink(index, r_)
        home = _arc_seen.staff_of_glyph(str(r_.get("home") or "").replace("staff/", "glyph/"))
        if ik is None or home is None:
            if not _seen_line_in_file(r_, marks, runs):
                dropped[_arc_seen.COUNT_PREFIX + "line_has_no_points_in_the_record"] += 1
            continue
        in_file = _seen_line_in_file(r_, marks, runs) or (beat_rows is not None and str(r_.get("row")) in beat_rows)     # 2.709: written at its beats
        lines.append(dict(key=(r_.get("row"), r_.get("piece")), run=r_, page=home[0], home=home, ink=ik, in_file=in_file))

    def _x(d: Dict[str, Any]) -> float:
        x = _head_x_centre(d)
        return float(x) if x is not None else 0.0

    def same_note(a: str, b: str) -> bool:
        if {c["ev"] for c in heads[a]} & {c["ev"] for c in heads[b]}:
            return True
        # two voices at one beat (a bar the wind rule split) are written as two events: still one place in time
        ga, gb = a.split("/"), b.split("/")
        if ga[:5] != gb[:5]:
            return False
        da, db = heads[a][0]["det"], heads[b][0]["det"]
        try:
            w = max(float(da["bbox_page"][2]), float(db["bbox_page"][2]))
        except (KeyError, TypeError, ValueError, IndexError):
            return False
        return abs(_x(da) - _x(db)) <= 0.6 * w

    def order(g: str) -> Tuple[int, float]:
        q = g.split("/")
        return (int(q[4]) if len(q) > 4 and q[4].isdigit() else 0, _x(heads[g][0]["det"]))

    def curve_on(a: str, b: str) -> bool:
        """BY NOTES: one curve of the file joins a's note to b's note -- a slur number started at a's chord and stopped at b's in one part, or a tie
        from a head of a's chord to a head of b's."""
        for ca in heads[a]:
            for cb in heads[b]:
                if ca["pi"] != cb["pi"]:
                    continue
                da, db = ev_dets[ca["ev"]], ev_dets[cb["ev"]]
                starts = {s_[0] for x in da for s_ in (x.get("slur_states") or ()) if s_[1] == "start"}
                stops = {s_[0] for x in db for s_ in (x.get("slur_states") or ()) if s_[1] == "stop"}
                if starts & stops:
                    return True
                if any(x.get("tied_to_next") for x in da) and any(x.get("tied_from_prev") for x in db):
                    return True
        return False

    def loose(a: str, b: str) -> bool:
        return (any(x.get("slur_states") or x.get("tied_to_next") for c in heads[a] for x in ev_dets[c["ev"]])
                and any(x.get("slur_states") or x.get("tied_from_prev") for c in heads[b] for x in ev_dets[c["ev"]]))

    def draw(dec: Dict[str, Any]) -> Optional[str]:
        a, b = dec["first"], dec["last"]
        both = sorted({c["pi"] for c in heads[a]} & {c["pi"] for c in heads[b]})
        if not both:
            return _arc_seen.NO_PART_HOLDS_BOTH_NOTES
        why = None
        for pi in both:
            ca = next(c for c in heads[a] if c["pi"] == pi)
            cb = next(c for c in heads[b] if c["pi"] == pi)
            first, last = ca["det"], cb["det"]
            vm = voice_maps.get(pi)
            if vm is None:
                vm = voice_maps[pi] = _voice_of_notehead(rec, parts[pi])
            if not _slur_in_one_voice(vm, first, last):
                why = _arc_seen.ENDS_IN_TWO_VOICES
                continue
            xa, xz = _head_x_centre(first), _head_x_centre(last)
            if xa is None or xz is None:
                why = _arc_seen.HEAD_X_UNKNOWN
                continue
            if (first.get("unison_head") or last.get("unison_head")) and first.get("pitch") and first.get("pitch") == last.get("pitch"):
                why = _arc_seen.UNISON_SAME_PITCH          # as `_drop_unison_same_pitch_slurs`: the unison's two ties, never a slur on voice 1
                continue
            p0, p1 = (ca["m"], xa), (cb["m"], xz)
            if p0 > p1:
                p0, p1, first, last = p1, p0, last, first
            busy = {n for n, s0, s1 in slur_spans.get(pi, ()) if not (s1 < p0 or p1 < s0)}
            # a number already on either chord, whichever x its own head stands at: one number starting and stopping on one chord is dropped as a
            # curve to nowhere (`voicing._chord_span_states`), taking the other slur's end with it (Litolff p2 Flute bar 5)
            busy |= {int(st_[0]) for c_ in (ca, cb) for x_ in ev_dets[c_["ev"]] for st_ in (x_.get("slur_states") or ())}
            number = next((n for n in range(1, _legacy._MAX_SLUR_NUMBER + 1) if n not in busy), None)
            if number is None:
                why = _arc_seen.PAST_THE_SLUR_NUMBER_CEILING
                continue
            slur_spans.setdefault(pi, []).append((number, p0, p1))
            first.setdefault("slur_states", []).append((number, "start"))
            last.setdefault("slur_states", []).append((number, "stop"))
            first.setdefault("seen_slur_numbers", []).append((number, dec["row"]))
            last.setdefault("seen_slur_stop_numbers", []).append((number, dec["row"]))
            first.setdefault("seen_arc_words", []).append(_arc_seen.guess_of(dec))
            for c_, role_ in ((ca, "start"), (cb, "stop")) if ca["det"] is first else ((cb, "start"), (ca, "stop")):
                # a curve drawn here is one the page wrote at this note: another open arc's red words on it stay (`not_dropped.open_arc_words`
                # counts the chord's slurs against each head's written runs, so every head of the chord counts it)
                for d_ in ev_dets[c_["ev"]]:
                    d_.setdefault("arc_runs_written", {})
                    d_["arc_runs_written"][role_] = d_["arc_runs_written"].get(role_, 0) + 1
            dec["part"] = pi
            return None
        return why

    decisions = _arc_seen.choose(lines, notes, same_note=same_note, order=order, curve_on=curve_on, draw=draw, index=index, loose=loose)
    drawn_rows = {d["row"] for d in decisions if d["drawn"]}
    # an open run now drawn blue: its own red words go (the blue curve and its words stand for it); another open run's words at that note stay
    if drawn_rows and open_runs:
        still: Dict[Tuple[str, str], int] = collections.Counter()
        for r_ in open_runs:
            if str(r_.get("row")) not in drawn_rows:
                for g_, role_ in _not_dropped.open_run_notes(r_):
                    still[(str(g_), role_)] += 1
        for r_ in open_runs:
            if str(r_.get("row")) not in drawn_rows:
                continue
            for g_, role_ in _not_dropped.open_run_notes(r_):
                if still[(str(g_), role_)]:
                    continue
                for c in heads.get(str(g_), ()):
                    w_ = c["det"].get("open_arc_words")
                    if w_ and (ARC_KIND_UNREAD_WORD, role_) in w_:
                        w_.remove((ARC_KIND_UNREAD_WORD, role_))
                        counters["seen_arc_red_words_replaced_by_its_blue_curve"] += 1
    for d in decisions:
        if d["drawn"]:
            counters["arc_seen_not_joined_drawn"] += 1
            counters["slur_spans_marked"] += 1          # a slur span marked like any other: `arcs_not_written`'s "marked less written" stays a partition
            _file("page_arc/%s" % d.get("row"), _ME.SPOT, "drawn as a dashed blue curve, tie or slur left open", "_draw_seen_not_joined", to=d.get("first"))
            _decided("_draw_seen_not_joined", "page_arc/%s" % d.get("row"), "dashed blue curve %s -> %s" % (d.get("first"), d.get("last")), None,
                     "a curve seen and not joined is drawn, its kind left open")
        else:
            dropped[_arc_seen.COUNT_PREFIX + str(d["why"])] += 1
            _file("page_arc/%s" % d.get("row"), _ME.REFUSED, _arc_seen.COUNT_PREFIX + str(d["why"]), "_draw_seen_not_joined")
    if tie_report is not None:
        tie_report["seen_not_joined"] = decisions


def _file_arcs(pa_plan: Optional[Dict[str, Any]], bound_slurs: Dict[Any, Dict[str, Any]], bound_written: set,
               record_ties: Optional[Dict[str, Any]], pa_ties: Dict[Tuple[str, str], str], beat_rows: Optional[set] = None) -> None:
    """ROADMAP 2.656 r2: file what `_pair_arcs` did with every curve -- each slur the page bound (a curve of the page pass, `page_arc/<row>`, or
    an arc box), each tie pair the record names (under each box that names it and under its page curve), and each curve the page pass left
    open (its own reason, restated). Reads only what `_pair_arcs` already holds; changes nothing."""
    by = "_pair_arcs"
    for curve, c in bound_slurs.items():
        if curve in bound_written:
            _file(curve, _ME.GIVEN, "slur start", by, to=c.get("start"))
            _file(curve, _ME.GIVEN, "slur stop", by, to=c.get("stop"))
        else:
            _file(curve, _ME.REFUSED, "slur_bound_end_not_in_file", by, to=c.get("start"))
    if record_ties is not None:
        for pair, arcs in record_ties["pairs"].items():
            keys = list(arcs) + (["page_arc/%s" % pa_ties[pair]] if pair in pa_ties else [])
            for k in keys:
                if pair in record_ties["consumed"]:
                    _file(k, _ME.GIVEN, "tie start", by, to=pair[0])
                    _file(k, _ME.GIVEN, "tie stop", by, to=pair[1])
                else:
                    _file(k, _ME.REFUSED, "tie_end_not_in_file", by, to=pair[0])
    if pa_plan is not None:
        for r_ in pa_plan["runs"]:
            if r_.get("row") is None:
                continue
            key = "page_arc/%s" % r_["row"]
            if beat_rows and str(r_["row"]) in beat_rows:
                continue                    # ROADMAP 2.709: written at its beats (filed GIVEN above)
            if r_.get("status") != "written":
                _file(key, _ME.REFUSED, "page_arc_%s:%s" % (r_.get("status"), r_.get("why")), by)
            elif r_.get("kind_unread"):
                _file(key, _ME.REFUSED, "page_arc_kind_unread", by, to=r_.get("start"))
            elif _FILED is not None and key not in _FILED.marks and r_.get("kind") == "tie":
                # a written tie run no row above speaks of: a second curve on the same two notes (`pa_ties` keeps one row a pair), or a pair the file did not take
                pair = (str(r_.get("start")), str(r_.get("stop")))
                if record_ties is None:
                    _file(key, _ME.REFUSED, "page_arc_tie_no_record_pairing", by, to=pair[0])
                elif pair in record_ties["consumed"]:
                    _file(key, _ME.GIVEN, "tie start (a second curve read on the same two notes)", by, to=pair[0])
                    _file(key, _ME.GIVEN, "tie stop (a second curve read on the same two notes)", by, to=pair[1])
                elif pair in record_ties["pairs"]:
                    _file(key, _ME.REFUSED, "tie_end_not_in_file", by, to=pair[0])
                else:
                    _file(key, _ME.REFUSED, "page_arc_tie_pair_not_among_the_files_ties", by, to=pair[0])


def _pair_arcs(rec: Record, parts: Sequence[Sequence[StaffRun]],
               counters: Dict[str, int],
               tie_report: Optional[Dict[str, Any]] = None
               ) -> Dict[str, int]:
    """Join each part's arcs across its barlines and mark the notes they bind.

    ⚠️⚠️ THIS IS A PART PASS AND NOT A MEASURE ONE, AND THE NUMBER SAYS WHY.
    Cells are cut per measure, so an arc crossing a barline is DETECTED AS TWO
    -- **32 of 199 arcs on one page (16.1%) begin at their cell's left edge**,
    the cross-barline signature. Emitting each half as its own `<slur>` writes
    two where the music has one, which is what kept an implemented and tested
    `annotate_slurs` out of the LEGACY exporter until 2026-09-01.

    ⚠️ AND OMR-NED WOULD NOT HAVE CAUGHT IT. The metric is symmetric, so
    emitting MORE symbols is rewarded: the legacy slur work's first cut
    LOWERED pooled OMR-NED while RAISING the edit count. That is why this
    lands with the merge rather than after it.

    ⚠️ `_merge_arcs_across_barlines`, `_noteheads_under` and `_number_spans`
    are IMPORTED AND CALLED, not ported. Their three measured constants
    (`_SLUR_BOUNDARY_SPACES` 0.5, `_SLUR_CONTINUATION_DY_SPACES` 2.0,
    `_SLUR_ARC_PAD_NOTEHEADS` 0.25) each sit in a gap the measurement found,
    and each is a PLATEAU rather than a peak. Restating them here would give
    this project two copies of a number it paid to measure once -- the drift
    `LETTER_METERS` and the arc-attribution constants are both imported to
    prevent.
    """
    dropped: Dict[str, int] = collections.Counter()
    stems = _stem_boxes_by_cell(rec)
    # ROADMAP 2.536: 'tie or slur, and between which heads' is read through the one reader. With the page pass on (2.274 step 2, `OMR_PAGE_ARC_WRITE`) a written
    # page-ink run is ONE arc on its two heads and REPLACES the detector arcs of the boxes that witness it (there: the tie pairs and the bound slurs); a run off a
    # system's edge is offered to 2.271's join across systems below.
    reading = _arc_reading(rec)
    record_ties = reading["ties"]
    bound_slurs = reading["slurs"]          # ROADMAP 2.223; {} with the flag off
    bound_written: set = set()
    # ROADMAP 2.271 step 3 (`OMR_ARC_ACROSS_SYSTEMS`, default OFF): the arcs that run off one system and pick up on the next
    across_edges = _edge_curves(rec) if _arc_claim.across_systems_enabled() else []
    pa_plan = reading["plan"]
    pa_ties: Dict[Tuple[str, str], str] = reading["pa_ties"]
    if pa_plan is not None:
        counters["page_arc_runs"] += len(pa_plan["runs"])
        counters["page_arc_runs_not_witnessed"] += pa_plan["counts"].get(_page_arc_bind.NOT_WITNESSED, 0)
        counters["page_arc_runs_abstained"] += pa_plan["counts"].get(_page_arc_bind.ABSTAINED, 0)
        counters["page_arc_runs_kind_unread_nothing_written"] += pa_plan["counts"].get("kind_unread", 0)          # ROADMAP 2.305 r2
        counters["page_arc_boxes_replaced"] += len(pa_plan["replaced"])
        counters["page_arc_boxes_shared_with_an_unwritten_run_kept"] += len(pa_plan["shared_kept"])
        for name, n in reading["counts"]:
            if n or name == "old_tie_pairing_retired":
                counters[name] += n
        for r_ in pa_plan["edges"]:
            across_edges.append({"curve": "page_arc/%s" % r_["row"], "side": r_["edge"], "head": r_["edge_head"], "x_end": r_["x_end"], "sp": r_["sp"],
                                 "home": r_.get("staff_key"), "shape": r_.get("shape"), "y_end_spaces": r_.get("y_end_spaces")})
    halves: List[Dict[str, Any]] = []              # ROADMAP 2.343: an arc with one written end, per part
    step_heads = _step_rule_heads(rec)               # ROADMAP 2.469 r4 (flag OMR_CHORD_HEAD_AT_ITS_STEP): the heads that rule wrote
    step_held: set = set()
    # ROADMAP 2.343 r2: a page run bound at both ends whose KIND was not read is written as nothing (counted above); its written note says so
    unread_runs = [r_ for r_ in (pa_plan["runs"] if pa_plan is not None else ())
                   if r_.get("kind_unread") and r_.get("start") and r_.get("stop") and r_.get("row") is not None]
    # ROADMAP 2.594 rule 2 (`OMR_NOT_DROPPED_ARC_OPEN_MARKED`, default ON since 2026-12-17): a witnessed run whose binding ADJUDICATE left open is marked on its note (render: only a note with no arc)
    open_runs = (_not_dropped.open_runs(pa_plan["runs"])        # an edge run the join across systems wrote carries its arc on that side: the renderer leaves it
                 if pa_plan is not None and _not_dropped.arc_open_marked_enabled() else [])
    across_positions: Dict[str, Any] = {}
    if across_edges:
        for o in rec.obs_of(Q.NOTEHEAD_STAFF_POSITION):
            r_ = (o.get("detail") or {}).get("rounded")
            if r_ is not None:
                across_positions[o["subject"]] = r_
        # ROADMAP 2.614 (OFF): a half-note head's place read along its stem is the place its pitch is written at -- an arc across the break asks that one
        from .adjudicators.position import half_note_place_for_arcs as _hn_place
        for v in rec.verdicts_of(Q.HALF_NOTE_HEAD_PLACE):
            if rec.verdict(Q.HALF_NOTE_HEAD_PLACE, v["subject"]) is not v:
                continue
            place = _hn_place(v.get("outcome"), v.get("value"), v.get("reason"), v.get("detail"))
            if place is not None:
                across_positions[str(v["subject"])] = place
    seen_slur_spans: Dict[int, List[Tuple[int, Any, Any]]] = {}       # ROADMAP 2.621: each part's numbered slurs, (number, from, to)
    seen_voice_maps: Dict[int, Dict[int, int]] = {}
    # ROADMAP 2.709 (`OMR_TRACED_SLUR_WRITTEN_AT_ITS_BEATS`, default ON): the traced runs the binder left unwritten or open, decided at their beats;
    # written by `_page_bound_slur_spans` after the binder's slurs (fill only)
    beat_slurs: Dict[str, Dict[str, Any]] = {}
    if pa_plan is not None and _tsb.enabled():
        beat_slurs = _traced_slurs_at_beats(rec, parts, pa_plan, bound_slurs, dropped, counters,
                                            report=tie_report.setdefault("traced_slur_at_beats", []) if tie_report is not None else None)
    for part_i, part in enumerate(parts):
        measures, per_measure_arcs, kinds, spacings, tops, breaks = \
            _flatten_part(part)
        if not measures or not (any(per_measure_arcs) or bound_slurs or beat_slurs or across_edges or pa_ties or unread_runs or open_runs):
            continue
        _register_unread_kind_runs(measures, unread_runs, halves)
        if open_runs:
            _mark_open_runs(measures, open_runs, counters,
                            written=[r_ for r_ in (pa_plan["runs"] if pa_plan is not None else ()) if r_.get("status") == "written"])
        voice_of = _voice_of_notehead(rec, part)
        seen_voice_maps[part_i] = voice_of
        # ⚠️ An arc is drawn to a note's STEM, not to its head. See
        # `_stem_probes`: this is the `_beam_levels` fault one family over,
        # and the pad that would otherwise have to grow sits in an interval
        # this document leaves FULL.
        x_probes = _stem_probes(rec, part, stems)
        counters["arc_notes_reachable_at_a_stem"] += len(x_probes)
        # ⚠️⚠️ A BAR WHOSE GEOMETRY IS MISSING SWALLOWS ITS ARCS SILENTLY, and
        # counting them is the whole difference between a gap and a hole.
        # `_merge_arcs_across_barlines` opens each bar with "no box, or no
        # spacing, then break the chain and move on" -- which is right, since
        # there is no unit to measure a boundary in -- but its `continue`
        # skips that bar's arcs entirely. They are not merged, not emitted,
        # and without this line not counted either: the exact shape of
        # `measure_dynamics` discarding a letter run, or the eventless-measure
        # branch computing directions and never using them.
        for i, cell_arcs in enumerate(per_measure_arcs):
            if cell_arcs and not (measures[i]["bbox_page_px"] and spacings[i]):
                dropped["arc_bar_has_no_geometry"] += len(cell_arcs)
        # ⚠️⚠️ THE ARCS ARE PARTITIONED BY KIND AND EACH POOL IS PAIRED ON ITS
        # OWN, and the first cut did NOT do this -- it paired everything at
        # once and then asked each span's first notehead which kind it was.
        # That is wrong wherever two spans share a note: a tie and a slur
        # starting on the same head are one entry in a head-keyed map, so the
        # later one silently renames the earlier. Overlapping spans are not
        # exotic -- `_number_spans` exists precisely because they happen.
        #
        # ⚠️ THE PARTITION IS EXACT, WHICH IS WHY IT IS SAFE. The merge is
        # GEOMETRIC and knows nothing about kind, so a group's arcs all carry
        # one kind into one pool, and the merge inside `_paired_spans`
        # re-derives that group exactly. Nothing is split by moving it.
        groups_by_kind: Dict[str, int] = collections.Counter()
        by_kind, merged = _arcs_by_kind(measures, per_measure_arcs, kinds,
                                        spacings, tops, breaks,
                                        groups_by_kind=groups_by_kind)
        if (bound_slurs or beat_slurs) and "slur" not in by_kind:
            by_kind["slur"] = [[] for _ in measures]      # ROADMAP 2.223: a part whose only slurs are page-bound curves (2.709: or curves at their beats)
        if pa_ties and "tie" not in by_kind:
            by_kind["tie"] = [[] for _ in measures]       # ROADMAP 2.274 step 2: a part whose only ties are page-ink runs
        x_slurs: List[tuple] = []
        x_ties: List[tuple] = []
        if across_edges:
            x_slurs, x_ties = _across_system_spans(rec, part, measures, breaks, voice_of, across_edges, across_positions, set(), counters)
            if x_slurs and "slur" not in by_kind:
                by_kind["slur"] = [[] for _ in measures]
            if x_ties and "tie" not in by_kind:
                by_kind["tie"] = [[] for _ in measures]
        n_spans = 0
        part_slurs: List[Tuple[int, Any, Any, Any]] = []          # ROADMAP 2.595 r5: (number, first, last, start measure) of this part's slurs
        part_ties: List[Tuple[Any, Any]] = []
        for kind, pools in by_kind.items():
            if kind == "tie" and record_ties is not None:
                # ⚠️ ROADMAP 3.2b. The record's pairs, not the tie POOL's
                # coverage: a tie arc that paired nothing is accounted by its
                # own `Q.TIE_PAIR` reason below, never as
                # `arc_binds_fewer_than_two_notes`, so the tie groups leave
                # the merge's arithmetic here.
                spans = _record_tie_spans(measures, record_ties, voice_of,
                                          dropped, rec=rec, counters=counters)
                merged -= groups_by_kind.get("tie", 0)
            else:
                spans = _legacy._paired_spans(measures, pools, spacings,
                                              tops, breaks, voice_of,
                                              x_probes=x_probes)
                if kind == "slur" and _arc_claim.slur_enabled():
                    spans = list(spans) + _anchored_slur_spans(
                        rec, measures, pools, spacings, tops, breaks, voice_of, x_probes, list(spans), dropped, counters)
                n_spans += len(spans)
                if kind == "slur" and (bound_slurs or beat_slurs):
                    # ROADMAP 2.223: the page-bound curves, AFTER `n_spans` (they are not groups of the box merge above); 2.709: then the curves at their beats
                    spans = list(spans) + _page_bound_slur_spans(
                        measures, bound_slurs, voice_of, {(id(s[2]), id(s[3])) for s in spans}, bound_written, counters, rec=rec, halves=halves,
                        beat=beat_slurs, part_i=part_i, dropped=dropped)
            if x_slurs or x_ties:
                spans = _with_across_system_joins(kind, spans, x_slurs, x_ties, counters)
            if kind == "slur":
                # main 2.290: after the joins too
                spans = _drop_unison_same_pitch_slurs(spans, counters)
            if step_heads:
                spans = _hold_arcs_on_guessed_step_heads(spans, step_heads, kind, halves, step_held, counters)
            if kind == "tie":
                # ⚠️⚠️ THE CHAIN IS COUNTED HERE BECAUSE THIS IS THE ONLY
                # PLACE THAT KNOWS IT. Since ROADMAP 3.2b the record names each
                # LINK (`Q.TIE_PAIR`, within a system); a CHAIN is the union
                # of links along a PART, and the part is built HERE, after
                # `Q.PART_PARTITION` is read -- so the chain is still the
                # exporter's to count, and until this counter it did not.
                #
                # ⚠️ A CHAIN IS NOT A LINK AND THE NUMBERS DIFFER: on
                # Breitkopf Brahms 1 p0-3 632 links make 275 chains, 82 of
                # them longer than two notes. A report quoting links as
                # "ties" over-counts every chain of three or more.
                links: List[Tuple[int, int]] = []
                for (sm, _sx), (tm, _tx), first, last in spans:
                    counters["tie_links_marked"] += 1
                    if sm != tm:
                        counters["tie_links_crossing_a_barline"] += 1
                    if any(b in range(sm + 1, tm + 1) for b in breaks):
                        counters["tie_links_crossing_a_system_break"] += 1
                    links.append((id(first), id(last)))
                for n in _chain_sizes(links).values():
                    counters["tie_chains_marked"] += 1
                    if n > 2:
                        counters["tie_chains_over_two_notes"] += 1
                part_ties.extend((sp[2], sp[3]) for sp in spans)
                for (_a, _b, first, last) in spans:
                    # ⚠️ A TIE IS NOT NUMBERED. MusicXML `<tie>`/`<tied>` join
                    # the two notes they name and carry no `number=`, so there
                    # is nothing to allocate and no ceiling to drop past -- the
                    # one place a tie and a slur are genuinely different
                    # spanners rather than the same one under two names.
                    first["tied_to_next"] = True
                    last["tied_from_prev"] = True
                    counters["tie_spans_marked"] += 1
                continue
            # ⚠️ THE THIRD PLACE AN ARC CAN VANISH. `_number_spans` DROPS a
            # span past the level ceiling rather than renumbering it -- six
            # open at once is already pathological and a seventh would have to
            # reuse a live number, which is worse than silence. Silence in the
            # FILE; not silence in the report.
            numbered = _legacy._number_spans(spans, _legacy._MAX_SLUR_NUMBER)
            if len(numbered) < len(spans):
                dropped["arc_past_the_slur_number_ceiling"] += (
                    len(spans) - len(numbered))
            for number, (_a, _b, first, last) in numbered:
                first.setdefault("slur_states", []).append((number, "start"))
                last.setdefault("slur_states", []).append((number, "stop"))
                if id(last) in (first.get("unread_kind_arc_to") or ()):
                    first.setdefault("unread_slur_numbers", []).append(number)          # ROADMAP 2.595 r3: this number's slur is drawn dashed, unread red
                    last.setdefault("unread_slur_stop_numbers", []).append(number)
                _tag_slur_run_number(number, first, last)
                part_slurs.append((number, first, last, _a))
                seen_slur_spans.setdefault(part_i, []).append((number, _a, _b))
                counters["slur_spans_marked"] += 1
        if part_slurs and part_ties and _page_arc_bind.unread_kind_drawn_enabled():
            _mark_slur_over_its_own_tie(part_slurs, part_ties, counters)
        # ⚠️ A merged arc that binds fewer than two noteheads of one voice is
        # REFUSED by `_paired_spans` -- one end leaves an unpaired
        # `<slur type="start">` and an INVALID file. On a scan the usual cause
        # is that the notes under the arc were never detected, which is a
        # READING shortfall and belongs in the record, not in the silence.
        if merged > n_spans:
            dropped["arc_binds_fewer_than_two_notes"] += merged - n_spans
    beat_rows: Optional[set] = None
    if beat_slurs:
        # ROADMAP 2.709: a curve written at its beats -- and not given back to its red arc -- is in the file: the seen rule draws no blue curve for it,
        # its open red words go, and a kind-unread run's words are not marked
        beat_rows = {c[len("page_arc/"):] for c in beat_slurs if c in bound_written and c not in bound_slurs}
        _drop_open_words_of_written_runs(parts, open_runs, beat_rows, counters)
    if pa_plan is not None and _arc_seen.enabled():
        # ROADMAP 2.621 (`OMR_ARC_SEEN_NOT_JOINED_DRAWN`, default ON): a traced arc line whose ink is in no arc of the file is drawn once, blue, its kind
        # open -- AFTER every part's arcs, so the file's own curves are known (the guard by notes) and no note, voice or chord is touched
        _draw_seen_not_joined(rec, parts, pa_plan, seen_slur_spans, seen_voice_maps, open_runs, dropped, counters, tie_report, beat_rows=beat_rows)
    if across_edges:
        counters["arc_across_systems_edge_pieces"] = len(across_edges)
    for curve, c in bound_slurs.items():
        if curve not in bound_written:
            # ROADMAP 2.223: a bound curve whose two heads no one part holds (a head refused on the way to the file), counted per box
            dropped["slur_bound_end_not_in_file"] += c["pieces"]
    if pa_plan is not None:
        # ROADMAP 2.274 step 2: what of the written runs reached the file (a run whose head is not in the file, or whose ends sit in two voices, is counted, never moved)
        counters["page_arc_slurs_in_file"] += sum(1 for k in bound_written if str(k).startswith("page_arc/"))
        counters["page_arc_slurs_not_in_file"] += sum(1 for k in bound_slurs if str(k).startswith("page_arc/") and k not in bound_written)
        if record_ties is not None:
            counters["page_arc_ties_in_file"] += sum(1 for lk in record_ties["linked"] if (lk["start"], lk["stop"]) in pa_ties)
            counters["page_arc_ties_not_in_file"] += sum(1 for k in pa_ties if k not in record_ties["consumed"])
    if record_ties is not None:
        for reason, n in record_ties["refused"].items():
            dropped[reason] += n
        # ⚠️ A PAIR THE RECORD NAMED AND NO PART HOLDS BOTH ENDS OF -- a head
        # refused on the way to the file (no pitch, a held-out staff, an
        # owner not read). Counted, so a named tie never vanishes silently.
        lost = [k for k in record_ties["pairs"]
                if k not in record_ties["consumed"]]
        if lost:
            dropped["tie_end_not_in_file"] += len(lost)
        # ⚠️ Both halves of a tie a barline cut name the SAME pair; the file
        # writes it once. Counted as written information, not as a drop.
        counters["tie_arcs_naming_an_already_named_pair"] += sum(
            max(0, len(arcs) - 1) for arcs in record_ties["pairs"].values())          # 2.369: a page run no box witnessed names its pair with no box
    # ROADMAP 2.343 (r2: slurs, the word `arc` where the kind is unread): every arc the file did not write that has a written note to stand on is marked there
    _halves = list(halves) + list((record_ties or {}).get("half_written", ()))
    _unwritten = {("slur", c) for c in bound_slurs if c not in bound_written}
    if record_ties is not None:
        _unwritten |= {("tie", k) for k in record_ties["pairs"] if k not in record_ties["consumed"]}
    _unwritten |= {("run", r_["row"]) for r_ in unread_runs if not (beat_rows and str(r_["row"]) in beat_rows)}
    _unwritten |= step_held
    _mark_half_written_arcs(_halves, _unwritten, rec, counters)
    if _FILED is not None:
        _file_arcs(pa_plan, dict(bound_slurs, **{c: v for c, v in beat_slurs.items() if c not in bound_slurs}) if beat_slurs else bound_slurs,
                   bound_written, record_ties, pa_ties, beat_rows=beat_rows)
    if tie_report is not None:
        tie_report["tie_pairing"] = ("record" if record_ties is not None
                                     else "exporter")
        # ⚠️ The links MARKED, by their two heads: what a print check crops.
        # A marked link can still fail to reach the file inside one chord
        # (`arc_ends_in_one_chord`), so this is marked, not written.
        tie_report["tie_links"] = (
            record_ties["linked"] if record_ties is not None else [])
        tie_report["tie_contradictions"] = (
            record_ties["contradictions"] if record_ties is not None else [])
    return dict(dropped)


def _part_cells_in_order(part: Sequence[StaffRun]
                         ) -> List[Tuple[StaffRun, int]]:
    """`(run, cell_index)` for each bar of a part, in `_flatten_part`'s order.

    ⚠️ IT EXISTS TO GIVE A BAR A PART-WIDE ORDINAL, which a cell index is
    NOT: a cell index RESTARTS AT 0 on every system, so system 0's third bar
    and system 1's third bar share the number 3. That is not a hypothetical --
    it is the defect that made the duration arm's bar-level figures wrong when
    first published (`(page, cell)` merged two bars into one pseudo-bar), and
    a wedge numbered against it would let a hairpin in system 1 close a
    hairpin still open in system 0.

    ⚠️ THE ORDER MUST MATCH `_flatten_part`'S AND IS ASSERTED TO, rather than
    trusted: `test_staged_wedges` checks that this list is exactly as long as
    that function's measure sequence, so the two cannot drift apart silently.
    """
    out: List[Tuple[StaffRun, int]] = []
    for run in part:
        for i in range(run.n_measures):
            out.append((run, i))
    return out


def _place_wedges(rec: Record, parts: Sequence[Sequence[StaffRun]],
                  counters: Dict[str, int]) -> Dict[str, int]:
    """Every decided hairpin, onto the two notes its ANCHOR names.

    ⚠️⚠️ IT LANDS WITH THE ADJUDICATOR, NEVER AFTER IT, which is now this
    file's own repeated lesson rather than a preference: `adjudicate_dynamic`
    and `arc_kind` each spent a day deciding into no file, and the day
    `articulation_owner`'s docstring called its repair "write the
    adjudicator" the tree said THREE — adjudicator, emission, counter.

    ⚠️ NO GEOMETRY HERE, UNLIKE `_pair_arcs`, AND THE READER IS WHY. An arc is
    cut in two by the per-measure crop, so the exporter has to merge it across
    barlines before it can be paired; `hairpin_detection` reads the whole page
    one staff-band at a time, so a CV hairpin is never cut and
    `adjudicate_wedge_anchor` has already named both ends. What is left here
    is serialisation: give each hairpin a `number=` and mark its two notes.

    ⚠️ A PART PASS, NOT A MEASURE ONE, because `number=` is allocated against
    what else is OPEN — two hairpins overlapping in one part need two levels,
    and a per-measure pass cannot see the overlap.

    ⚠️ `_number_spans` IS IMPORTED AND CALLED, with `_MAX_WEDGE_NUMBER` rather
    than the slur ceiling: a `<slur number="1">` and a `<wedge number="1">`
    name different things, so the two families are numbered independently and
    that function's docstring says so.

    ⚠️ NOTHING IS COUNTED HERE. The count happens where the ELEMENT is
    written, in `_measure_events_xml` — the `FAMILIES` rule, and the one the
    arc export learned by reporting 55 slurs into a file holding 23. A mark
    set on a note that `voicing` then folds into a chord is set and not
    necessarily written.

    ⚠️⚠️ THE HEAD INDEX IS BUILT OVER EVERY PART AT ONCE, AND THE FIRST CUT
    BUILT IT PER PART AND LOST TEN HAIRPINS SILENTLY. Inside a per-part loop,
    "this anchor is not in `heads`" has two meanings — *it belongs to another
    part* and *`_place_notes` never wrote it* — and a hairpin whose BOTH ends
    were unwritten looked like the first to EVERY part, so no part counted it
    and none reported it. Measured on Breitkopf Brahms 1 p0-3: 46 decided, 20
    written, 16 counted as dropped and **10 accounted for nowhere**, sitting in
    `wedge_balance`'s `absorbed_by_a_shared_event` residue while its `<=`
    stayed True. Indexing globally collapses the two meanings into one, so a
    hairpin is accounted for exactly once — *a shortfall that is not counted is
    indistinguishable from ink that was never read*, and this file says so in
    three other places.
    """
    dropped: Dict[str, int] = collections.Counter()
    heads: Dict[str, Tuple[Dict[str, Any], int, int]] = {}
    for pi, part in enumerate(parts):
        for n, (run, i) in enumerate(_part_cells_in_order(part)):
            cell = run.cells.get(i)
            if cell is None:
                continue
            for det in cell.detections:
                if det.get("category") == "notehead" and det.get("glyph"):
                    heads[str(det["glyph"])] = (det, n, pi)

    by_part: Dict[int, List[Tuple[Any, ...]]] = collections.defaultdict(list)
    _wedge_subs: Dict[Tuple[int, int, str], List[Tuple[str, str, str]]] = {}
    for o in rec.obs_of(Q.WEDGE_BOX):
        sub = o["subject"]
        v = rec.verdict(Q.WEDGE_ANCHOR, sub)
        if not v or v["outcome"] != "decided":
            _file(sub, _ME.REFUSED, "wedge_anchor_" + ((v.get("reason") or v["outcome"]) if v else "absent"), "_place_wedges")
            continue
        value = v["value"] or []
        if len(value) != 2:
            dropped["wedge_verdict_names_no_pair"] += 1
            _file(sub, _ME.REFUSED, "wedge_verdict_names_no_pair", "_place_wedges")
            continue
        first = heads.get(str(value[0]))
        last = heads.get(str(value[1]))
        if first is None and last is None:
            # ⚠️ THE TEN. Both anchors are notes `_place_notes` never wrote —
            # no pitch, or a duration `adjudicate_duration` narrowed and the
            # exporter refuses to argmax. The hairpin was READ and DECIDED and
            # has nothing left to hang on; reported under its own name rather
            # than the one-end case, because the repairs differ.
            dropped["wedge_neither_anchor_written"] += 1
            _file(sub, _ME.REFUSED, "wedge_neither_anchor_written", "_place_wedges", to=value[0])
            continue
        if first is None or last is None:
            dropped["wedge_anchor_note_not_written"] += 1
            _file(sub, _ME.REFUSED, "wedge_anchor_note_not_written", "_place_wedges", to=value[0] if first is None else value[1])
            continue
        if first[2] != last[2]:
            # ⚠️ A hairpin cannot open in one `<part>` and close in another:
            # MusicXML pairs it within one part's stream. Counted, not bent.
            dropped["wedge_ends_in_two_parts"] += 1
            _file(sub, _ME.REFUSED, "wedge_ends_in_two_parts", "_place_wedges", to=value[0])
            continue
        detail = v.get("detail") or {}
        kind = detail.get("kind")
        if kind not in ("crescendo", "diminuendo"):
            dropped["wedge_verdict_names_no_kind"] += 1
            _file(sub, _ME.REFUSED, "wedge_verdict_names_no_kind", "_place_wedges", to=value[0])
            continue
        by_part[first[2]].append((
            (first[1], float(detail.get("start_x_page") or 0.0)),
            (last[1], float(detail.get("stop_x_page") or 0.0)),
            first[0], last[0], str(kind)))
        if _FILED is not None:      # ROADMAP 2.656 r2: which box each span came from (the span itself is left as it was), filed once it is numbered
            _wedge_subs.setdefault((id(first[0]), id(last[0]), str(kind)), []).append((sub, str(value[0]), str(value[1])))

    for pi in sorted(by_part):
        spans = by_part[pi]

        # ⚠️ NO IDEMPOTENCE GUARD HERE, UNLIKE `annotate_wedges_in_staff`, and
        # the difference is whose dicts these are. The legacy pass mutates the
        # PIPELINE'S OWN result, so it clears `wedge_states` first or a second
        # run stacks marks; `build()` constructs fresh `Cell` objects and
        # fresh detection dicts on every call, so there is nothing to clear.
        # A clearing loop was written here, a mutation arm DELETED it and the
        # suite stayed green — the rule could not fire, so the code went
        # rather than acquiring a test that could not reach it. Idempotence is
        # still asserted, at the level where it is real: two exports of one
        # record are byte-identical.
        numbered = _legacy._number_spans(spans, _legacy._MAX_WEDGE_NUMBER)
        if len(numbered) < len(spans):
            # ⚠️ The third place a spanner can vanish, and it is SILENCE IN
            # THE FILE, not silence in the report: `_number_spans` DROPS a
            # span past the ceiling rather than reusing a live number.
            dropped["wedge_past_the_number_ceiling"] += len(spans) - len(numbered)
        for number, (_a, _b, first_det, last_det, kind) in numbered:
            # ⚠️ THE OPENING MARK CARRIES THE KIND AND THE CLOSING ONE THE
            # WORD "stop" — MusicXML's own spelling, and what
            # `voicing._chord_span_states` tests for when it decides which
            # marks a chord carries ("an opening mark is anything that is not
            # a stop").
            first_det.setdefault("wedge_states", []).append((number, kind))
            last_det.setdefault("wedge_states", []).append((number, "stop"))
            _got = _wedge_subs.get((id(first_det), id(last_det), kind))
            if _got:
                _ws, _wa, _wb = _got.pop(0)
                _file(_ws, _ME.GIVEN, kind, "_place_wedges", to=_wa)
                _file(_ws, _ME.GIVEN, "stop", "_place_wedges", to=_wb)
    for _left in _wedge_subs.values():      # ROADMAP 2.656 r2: a span the numbering did not keep
        for _ws, _wa, _wb in _left:
            _file(_ws, _ME.REFUSED, "wedge_past_the_number_ceiling", "_place_wedges", to=_wa)
    return dict(dropped)
def _chain_sizes(links: Sequence[Tuple[int, int]]) -> Dict[int, int]:
    """`{chain root: how many NOTES it joins}` — union-find over shared ends.

    ⚠️ NOT A `start -> stop` DICT, AND THE DIFFERENCE IS MEASURABLE. A
    notehead can begin two links — a chord member tied onward in one voice
    while the head beside it starts another — so keying on the start silently
    drops the second and reports every chain as a pair. The first cut of the
    reach probe did exactly that and read `{2: 50}` on a page whose chains run
    to four notes.

    ⚠️ A chain of N notes is N-1 links, so the value is the member COUNT and
    never the link count; the two differ by one per chain and quoting the
    wrong one is how "ties" and "tie links" drift apart.
    """
    parent: Dict[int, int] = {}

    def find(x: int) -> int:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in links:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    return dict(collections.Counter(find(x) for x in parent))


def _flatten_part(part: Sequence[StaffRun]):
    """One measure sequence for a whole part, with each measure's geometry.

    Returns `(measures, arcs, kinds, spacings, tops, breaks)` -- the shape
    `_legacy._paired_spans` takes, plus `kinds`, which is this path's own.

    ⚠️ A BAR WITH NO PAGE RECTANGLE IS PASSED THROUGH AS `None`, NOT SKIPPED,
    AND THE BREAKING IS `_merge_arcs_across_barlines`'S — said here because
    that is where a reader will look for it and it is not in this function.
    Keeping the bar in the sequence is what makes the merge break the chain
    there (it clears `pending` on a bar it cannot measure); DROPPING the bar
    would close the gap and let an arc pair with one two measures away that
    happens to line up. `annotate_slurs_in_slot` reaches the same outcome from
    the other side, splitting a slot into contiguous runs where a staff has no
    line spacing.

    ⚠️ The geometry travels BESIDE the measures and not on them. These shim
    dicts hold the exporter's OWN detection dicts by reference -- that is how
    a mark set on a span's first note reaches `group_chords_in_measure` -- so
    anything stashed on them would be stashed on the pipeline's output.
    """
    measures: List[Dict[str, Any]] = []
    arcs: List[List[List[float]]] = []
    kinds: Dict[int, str] = {}
    spacings: List[float] = []
    tops: List[Optional[float]] = []
    breaks = set()
    for run in part:
        # ⚠️ `if measures`, NOT `if run.n_measures` -- the FIRST staff's
        # opening bar is not a system BREAK, it is the beginning. The legacy
        # `_flatten_run` spells it the same way and the two must agree: a
        # spurious break at index 0 sends bar 0 down `_resumes_after_system_
        # break` instead of the cell-edge test, which is a different reading
        # of the same ink.
        if measures:
            breaks.add(len(measures))
        for i in range(run.n_measures):
            cell = run.cells.get(i)
            dets = cell.detections if cell else []
            measures.append({"bbox_page_px": run.cell_boxes.get(i),
                             "detections": dets})
            cell_arcs = []
            for kind, box in (cell.arcs if cell else []):
                cell_arcs.append(box)
                kinds[id(box)] = kind
            arcs.append(cell_arcs)
            spacings.append(run.spacing or 0.0)
            tops.append(run.top_line)
    return measures, arcs, kinds, spacings, tops, frozenset(breaks)


def _arcs_by_kind(measures, arcs, kinds, spacings, tops, breaks,
                  groups_by_kind: Optional[Dict[str, int]] = None
                  ) -> Tuple[Dict[str, List[List[List[float]]]], int]:
    """`({"slur" | "tie": per-measure arc lists}, n merged arcs)`.

    ⚠️ THE KIND BELONGS TO AN ARC AND THE MERGE JOINS TWO OF THEM, so the
    split has to happen after merging: before it, the two halves of one
    cross-barline curve are two arcs, and half a curve is not a thing that has
    a kind. The merge is pure and cheap, so it runs here to learn which arcs
    became one group and again inside `_paired_spans` for the spans -- cheaper
    than a second copy of the merge that could drift from the first.

    ⚠️ A MERGED ARC CAN HOLD BOTH KINDS -- one half read `tie`, the other
    `slur` -- and `tie` wins, deliberately. The halves are ONE printed curve,
    so a disagreement is a reading error whichever way it is taken; the tie
    keeps the pair joined at one pitch, where the slur would emit a span the
    grammar could then contradict. ⚠️ It is NOT re-litigated here:
    `OMR_ARC_RECLASS` measured the position grammar on both families and was
    REFUSED (scan +130 edits), and `arc_kind` RECORDS the grammar's opinion
    rather than acting on it. This picks between two readings we already have;
    it does not form a third.
    """
    out: Dict[str, List[List[List[float]]]] = {}
    # ⚠️ THE GROUP COUNT IS RETURNED, NOT DERIVED FROM `out`. `out[kind]` is a
    # list per MEASURE, so `len()` on it is the number of bars and not the
    # number of merged arcs -- which is what the first version summed, making
    # the accounting control read 2 of 3 on a two-bar fixture. The control
    # caught it; nothing in the exported file would have.
    n_groups = 0
    for segments in _legacy._merge_arcs_across_barlines(
            measures, arcs, spacings, tops, breaks):
        n_groups += 1
        seen = {kinds.get(id(box)) for _m, box in segments}
        kind = "tie" if "tie" in seen else "slur"
        if groups_by_kind is not None:
            groups_by_kind[kind] += 1
        pool = out.setdefault(kind, [[] for _ in measures])
        for m_idx, box in segments:
            pool[m_idx].append(box)
    return out, n_groups


def _merged_articulations(head: Dict[str, Any]) -> Optional[List[str]]:
    """A note's articulations for THE FILE: the real ones `_place_
    articulations` set, plus a ROADMAP 2.12c staccato-role dot `_place_
    dot_role_marks` set, if either did.

    ⚠️ KEPT IN TWO LISTS, MERGED ONLY HERE, and the reason is the balance
    controls. `counters["articulations"]` at the render site is what
    `articulation_balance` compares against `len(rec.obs_of(Q.
    ARTICULATION_MARK))` -- a population that does NOT include a 2.12c mark,
    since `gather_glyph_families` no longer files a staccato-classed box into
    that quantity at all. Writing a 2.12c mark into the SAME list would
    inflate that counter with ink the population side never counted, and
    `articulation_balance.balanced` would go False for CORRECT behaviour --
    the exact `wedge_balance` fault CLAUDE.md already records this file
    committing once. `dot_role_articulations` is counted under its own key
    (`dot_role_balance`, an equality over `Q.AUG_DOT`) and merged into ONE
    `<articulations>` element only at the point the FILE is written, where
    MusicXML does not care which Python list a mark came from.
    """
    merged = list(head.get("articulations") or ()) + list(
        head.get("dot_role_articulations") or ())
    return merged or None


def _file_signs(rec: Record, runs: Dict[str, StaffRun]) -> None:
    """ROADMAP 2.656 r2: file what became of every boxed sign (sharp, flat, natural) that `accidental_owner` ruled on -- printed on the note
    it was given to, given to a note that is placed with no sign printed on it, given to a note that was not placed, or left with no note
    (the owner verdict's own reason). The join is the head's subject key, as `_place_articulations` joins. Files only; places nothing."""
    if _FILED is None:
        return
    heads: Dict[str, Dict[str, Any]] = {}
    for run in runs.values():
        for cell in run.cells.values():
            for det in cell.detections:
                if det.get("category") == "notehead" and det.get("glyph"):
                    heads[str(det["glyph"])] = det
    by = "_place_notes"
    for v in rec.verdicts_of(Q.ACCIDENTAL_OWNER):
        sub = v["subject"]
        if rec.verdict(Q.ACCIDENTAL_OWNER, sub) is not v:
            continue
        if v.get("outcome") != "decided" or not isinstance(v.get("value"), str):
            _file(sub, _ME.REFUSED, "accidental_owner_" + str(v.get("reason") or v.get("outcome")), by)
            continue
        det = heads.get(v["value"])
        if det is None:
            _file(sub, _ME.REFUSED, "accidental_owning_notehead_not_written", by, to=v["value"])
        elif det.get("printed_accidental"):
            _file(sub, _ME.GIVEN, "sign printed on its note (%s)" % det.get("printed_accidental"), by, to=v["value"])
        else:
            _file(sub, _ME.REFUSED, "accidental_owner_decided_and_no_sign_printed_on_its_note", by, to=v["value"])


def _place_articulations(rec: Record, runs: Dict[str, StaffRun]) -> Dict[str, int]:
    """Every decided articulation, onto the notehead its OWNER names.

    ⚠️⚠️ THIS FUNCTION LANDS WITH THE ADJUDICATOR, NOT AFTER IT, AND THAT IS
    THE WHOLE POINT. `adjudicate_dynamic` stopped being a stub and nothing read
    it for a day; `arc_kind` decided 199 arcs a page with `grep '<slur'`
    returning zero. Both were found by forensics inside the architecture built
    to stop exactly that. A stub whose adjudicator lands alone is not progress,
    it is a fresh `decided_and_unwritten` row.

    ⚠️ THE JOIN IS THE NOTEHEAD'S SUBJECT KEY, which `_place_notes` already
    stamps on every detection as `glyph`. Joining on canonical coordinates
    instead would re-derive, approximately, a fact the record states exactly.

    ⚠️ A MARK WHOSE OWNING NOTEHEAD NEVER REACHED A CELL IS COUNTED, not
    swallowed -- a note can be decided and still be dropped by `_place_notes`
    (no pitch, a narrowed duration), and the mark then has nothing to hang on.
    That is a shortfall, and a shortfall that is not counted is
    indistinguishable from ink that was never read.
    """
    dropped: Dict[str, int] = collections.Counter()
    heads: Dict[str, Dict[str, Any]] = {}
    for run in runs.values():
        for cell in run.cells.values():
            for det in cell.detections:
                if det.get("category") == "notehead" and det.get("glyph"):
                    heads[str(det["glyph"])] = det
    for o in rec.obs_of(Q.ARTICULATION_MARK):
        sub = o["subject"]
        # ⚠️ ROADMAP 3.4g, AND BEFORE THE OWNER: *whose mark is this* assumes
        # there is a mark, and that assumption is what this refusal answers.
        anv = rec.verdict(Q.ARTICULATION_IS_NOT_AN_ARTICULATION, sub)
        if anv is not None and anv["outcome"] == "decided" \
                and anv["value"] is True:
            dropped[f"not_an_articulation:{anv.get('reason', '?')}"] += 1
            _file(sub, _ME.REFUSED, f"not_an_articulation:{anv.get('reason', '?')}", "_place_articulations")
            continue
        v = rec.verdict(Q.ARTICULATION_OWNER, sub)
        if not v or v["outcome"] != "decided":
            dropped["artic_" + (v["reason"] if v else "absent")] += 1
            _file(sub, _ME.REFUSED, "artic_" + (v["reason"] if v else "absent"), "_place_articulations")
            continue
        head = heads.get(str(v["value"]))
        if head is None:
            dropped["artic_owning_notehead_not_written"] += 1
            _file(sub, _ME.REFUSED, "artic_owning_notehead_not_written", "_place_articulations", to=v["value"])
            continue
        name = (v.get("detail") or {}).get("articulation")
        if not name:
            dropped["artic_verdict_names_no_kind"] += 1
            _file(sub, _ME.REFUSED, "artic_verdict_names_no_kind", "_place_articulations", to=v["value"])
            continue
        head.setdefault("articulations", []).append(str(name))
        _file(sub, _ME.GIVEN, str(name), "_place_articulations", to=v["value"])
    return dict(dropped)


#: ROADMAP 2.452 -- what became of an augmentation dot no note's duration took. Names, in the order they are tried:
DOT_SAME_INK_CARRIED = "augmentation_same_dot_carried_by_its_other_box"
DOT_HEAD_NOT_WRITTEN = "augmentation_head_not_written"
DOT_NOTE_ALREADY_DOTTED = "augmentation_note_already_dotted"
DOT_UNATTACHED = "augmentation_unattached"


def _unattached_dot_fate(rec: Record, o: Dict[str, Any], v: Dict[str, Any], used_by_duration: set,
                         carriers: set, dots_by_cell: Dict[str, List[Dict[str, Any]]]) -> str:
    """Why a DECIDED augmentation dot reached no note's duration -- ROADMAP 2.452 (the old single name,
    `augmentation_decided_but_unattached`, misled 2.127, 2.234, 2.435 and 2.437: it counted mostly bookkeeping).

    1. `DOT_SAME_INK_CARRIED`: the same printed dot was boxed again -- from the neighbour staff's cell (one `Q.PAGE_MARK`, joined by
       shared ink, `page_marks.py`) or twice in its own cell (both boxes on the same stroke of the cell's stroke map,
       `Q.GLYPH_STROKES`; 2.127's Brahms `0/0/11/0/15` + `/24`) -- and THAT box lengthens its note. One dot, counted once in the
       file: bookkeeping. Joined by the ink both boxes hold, never by box nearness.
    2. `DOT_HEAD_NOT_WRITTEN`: the note the dot was decided for is not in the file at all (held out, another staff's ghost head,
       a narrowed value). The loss, if any, is the note's, counted where the note is.
    3. `DOT_NOTE_ALREADY_DOTTED`: the note it names is written, and its value already carries a dot from another row (a box of
       the same dot the page-mark step did not join, or a dot shared along its stem).
    4. `DOT_UNATTACHED`: none of these -- the dot names a note the file holds plain (or names none), and no copy of the dot
       lengthens anything. The only one that can be a dotted note written plain; 2.452's look found it is also where a flag's
       curled tip, read as a dot beside an eighth, lands.
    """
    pm = rec.obs(Q.PAGE_MARK, o["subject"])
    for member in ((pm[-1].get("detail") or {}).get("members") or ()) if pm else ():
        if member == o["subject"]:
            continue
        if any(x["id"] in used_by_duration for x in rec.obs(Q.AUG_DOT, member)):
            return DOT_SAME_INK_CARRIED
    mine = rec.obs(Q.GLYPH_STROKES, o["subject"])
    strokes = set(mine[-1].get("value") or ()) if mine else set()
    if strokes:
        for x in dots_by_cell.get(o["subject"].rsplit("/", 1)[0], ()):
            if x["subject"] == o["subject"] or x["id"] not in used_by_duration:
                continue
            other = rec.obs(Q.GLYPH_STROKES, x["subject"])
            if other and strokes & set(other[-1].get("value") or ()):
                return DOT_SAME_INK_CARRIED
    head = (v.get("detail") or {}).get("head")
    if head and str(head) not in carriers:
        return DOT_HEAD_NOT_WRITTEN
    dur = rec.verdict(Q.DURATION, str(head)) if head else None
    if dur and isinstance(dur.get("value"), dict) and (dur["value"].get("dots") or 0) >= 1:
        return DOT_NOTE_ALREADY_DOTTED
    return DOT_UNATTACHED


def _place_dot_role_marks(rec: Record, runs: Dict[str, StaffRun]
                          ) -> Dict[str, Any]:
    """Every `Q.AUG_DOT` glyph, partitioned by what its ROLE verdict did with
    it -- ROADMAP 2.12c.

    ⚠️⚠️ A THIRD FAMILY, NOT A SUBSET OF THE ARTICULATION ONE. `Q.AUG_DOT`
    now pools two detector classes (`augmentationDot` and `articStaccato*`),
    and `adjudicate_dot_role` decides which of two DIFFERENT consumers each
    row belongs to: `"augmentation"` feeds `adjudicate_duration` (counted
    there, in `n_dots`/`dots_attached` -- never as an element of its own, so
    the check here is whether the OBSERVATION's own id reached some
    duration's `used`), `"staccato"` feeds THIS function, writing
    `head["dot_role_articulations"]` (never `head["articulations"]` --
    `_merged_articulations` says why). Every row lands in exactly one bucket
    below, which is the partition `status_census` asks of every family.

    ⚠️ THE JOIN IS THE OWNER'S SUBJECT KEY, exactly as `_place_articulations`
    joins on `Q.ARTICULATION_OWNER`'s value -- `adjudicate_dot_role` carries
    it in `detail["owner"]` for the `"staccato"` case for the identical
    reason: re-deriving nearest-notehead here from raw pixels would be a
    second, possibly divergent, spelling of a fact the record already states.
    """
    dropped: Dict[str, int] = collections.Counter()
    heads: Dict[str, Dict[str, Any]] = {}
    carriers = set()            # ROADMAP 2.452: every written note or rest, by glyph
    for run in runs.values():
        for cell in run.cells.values():
            for det in cell.detections:
                if det.get("glyph"):
                    carriers.add(str(det["glyph"]))
                if det.get("category") == "notehead" and det.get("glyph"):
                    heads[str(det["glyph"])] = det

    # ⚠️ BUILT ONCE, NOT PER GLYPH. `adjudicate_duration`'s `used` names every
    # row it actually composed the value from, `Q.AUG_DOT` rows included --
    # so a dot-role row reaching THIS set is the file's own record of having
    # been attached, not a re-derivation of the geometry test that decided it
    # (CLAUDE.md rule 6, "connect, never guess").
    used_by_duration = set()
    for v in rec.verdicts_of(Q.DURATION):
        used_by_duration.update(v.get("used") or ())

    attached_augmentation = 0
    written_staccato = 0
    written_staccatissimo = 0
    dots_by_cell: Dict[str, List[Dict[str, Any]]] = {}      # ROADMAP 2.452: a cell's dot rows, for the same-ink test
    for o in rec.obs_of(Q.AUG_DOT):
        dots_by_cell.setdefault(o["subject"].rsplit("/", 1)[0], []).append(o)
    for o in rec.obs_of(Q.AUG_DOT):
        sub = o["subject"]
        v = rec.verdict(Q.DOT_ROLE, sub)
        if not v or v["outcome"] != "decided":
            dropped["abstained_" + (v["reason"] if v else "absent")] += 1
            _file(sub, _ME.REFUSED, "abstained_" + (v["reason"] if v else "absent"), "_place_dot_role_marks")
            continue
        if v["value"] == "augmentation":
            if o["id"] in used_by_duration:
                attached_augmentation += 1
                _file(sub, _ME.USED, "augmentation: lengthens its note", "_place_dot_role_marks", to=(v.get("detail") or {}).get("head"))
            else:
                _dot_fate = _unattached_dot_fate(rec, o, v, used_by_duration, carriers, dots_by_cell)
                dropped[_dot_fate] += 1
                _file(sub, _ME.REFUSED, _dot_fate, "_place_dot_role_marks", to=(v.get("detail") or {}).get("head"))
            continue
        if v["value"] not in ("staccato", "staccatissimo"):
            dropped["dot_role_names_an_unknown_value"] += 1
            _file(sub, _ME.REFUSED, "dot_role_names_an_unknown_value", "_place_dot_role_marks")
            continue
        owner = (v.get("detail") or {}).get("owner")
        head = heads.get(str(owner)) if owner else None
        if head is None:
            dropped["staccato_owning_notehead_not_written"] += 1
            _file(sub, _ME.REFUSED, "staccato_owning_notehead_not_written", "_place_dot_role_marks", to=owner)
            continue
        # ROADMAP 2.629 rule C (`OMR_STACCATO_DOT_ON_ITS_OWN`, LANDED ON 2026-12-23, default ON): one printed dot, boxed in two strips, is two rows naming the same head
        # (`staccato_ink` rule B sends both copies to the nearest head); a note carries one staccato, so the second copy is counted, never written.
        if _staccato_ink.enabled() and v["value"] in (head.get("dot_role_articulations") or ()):
            dropped["one_printed_dot_written_once"] += 1
            _file(sub, _ME.REFUSED, "one_printed_dot_written_once", "_place_dot_role_marks", to=owner)
            continue
        # ROADMAP 2.131: a wedge-shaped mark is a staccatissimo
        # (`<staccatissimo/>` / `-!`); counted with the staccatos -- one
        # population, one equality -- and reported apart below.
        head.setdefault("dot_role_articulations", []).append(v["value"])
        _file(sub, _ME.GIVEN, v["value"], "_place_dot_role_marks", to=owner)
        written_staccato += 1
        if v["value"] == "staccatissimo":
            written_staccatissimo += 1
    return {"attached_augmentation": attached_augmentation,
           "written_staccato": written_staccato,
           "written_staccatissimo": written_staccatissimo,
           "dropped": dict(dropped)}


def _place_fermatas(rec: Record, runs: Dict[str, StaffRun]) -> Dict[str, int]:
    """Every decided fermata, onto the notehead or rest its OWNER names.

    ⚠️⚠️ IT LANDS WITH THE ADJUDICATOR, NEVER AFTER IT. `articulation_owner`
    established the cost of the other order in this file's own history: the
    stub's docstring called the repair "write the adjudicator" and the tree
    said THREE -- adjudicator, emission, and the `FAMILIES` counter -- so an
    adjudicator alone would have produced a fresh `decided_and_unwritten` row,
    the bucket the arc session had just emptied. `adjudicate_dynamic` and
    `arc_kind` both spent a day deciding into no file.

    ⚠️ THE JOIN IS THE SUBJECT KEY, which `_place_notes` stamps on every
    detection -- rests included -- as `glyph`. Joining on coordinates would
    re-derive, approximately, a fact the record states exactly.

    ⚠️ A MARK IS SET ON THE CARRIER, NOT COUNTED HERE. The count happens where
    the ELEMENT is written, which is the rule `FAMILIES` states and the arc
    export learned by reporting 55 slurs into a file holding 23: a fermata set
    on the third member of a chord is HOISTED to that chord's first note, so
    marks set and elements written are genuinely different numbers.
    """
    dropped: Dict[str, int] = collections.Counter()
    carriers: Dict[str, Dict[str, Any]] = {}
    for run in runs.values():
        for cell in run.cells.values():
            for det in cell.detections:
                if det.get("glyph"):
                    carriers[str(det["glyph"])] = det
    for o in rec.obs_of(Q.FERMATA_MARK):
        sub = o["subject"]
        v = rec.verdict(Q.FERMATA_OWNER, sub)
        if (v and v["outcome"] != "decided" and v.get("reason") == "no_carrier" and _not_dropped.fermata_on_the_bar_rest_enabled()):
            # ROADMAP 2.594 rule 1b (`OMR_NOT_DROPPED_FERMATA_ON_THE_BAR_REST`, default ON since 2026-12-17): no box in the bar to hang on, and the bar's one written mark is the
            # whole-bar rest ADJUDICATE decided (`Q.EMPTY_BAR_WHOLE_REST`): the pause stands over that rest.
            bar_rest = _not_dropped.decided_bar_rest(rec, sub, carriers)
            if bar_rest is not None:
                bar_rest["fermata"] = True
                rec.__dict__.setdefault("_nd_fermata_on_the_bar_rest", []).append({"mark": sub, "written_on": bar_rest.get("glyph")})
                _file(sub, _ME.GIVEN, "fermata: no box in the bar to hang on, set on the bar's whole rest", "_place_fermatas", to=bar_rest.get("glyph"))
                _decided("_place_fermatas", sub, "on the bar's whole rest %s" % bar_rest.get("glyph"), None, "fermata_owner left open (no_carrier); the bar's one written mark is its whole rest")
                continue
        if not v or v["outcome"] != "decided":
            dropped["fermata_" + (v["reason"] if v else "absent")] += 1
            _file(sub, _ME.REFUSED, "fermata_" + (v["reason"] if v else "absent"), "_place_fermatas")
            continue
        carrier = carriers.get(str(v["value"]))
        if carrier is None and _not_dropped.fermata_on_its_mark_enabled():
            # ROADMAP 2.594 rule 1 (`OMR_NOT_DROPPED_FERMATA_ON_ITS_MARK`, default ON since 2026-12-17): the owner is a box the record decided is the SAME printed mark as a
            # written box (a second box over one head, a head box on a rest's ink) -- the pause goes on the box of that mark that is written.
            other = _not_dropped.written_same_mark(rec, str(v["value"]), carriers)
            if other is not None:
                carrier = carriers[other]
                rec.__dict__.setdefault("_nd_fermata_on_its_mark", []).append({"mark": sub, "decided": str(v["value"]), "written_on": other})
                _decided("_place_fermatas", sub, "on %s" % other, str(v["value"]), "its owner is another box of the same printed mark; the pause goes on the box that is written")
        if carrier is None:
            # The owner names a glyph `_place_notes` never wrote — no pitch, a
            # narrowed duration — so the pause has nothing to hang on. A
            # shortfall that is not counted is indistinguishable from ink that
            # was never read.
            dropped["fermata_owning_glyph_not_written"] += 1
            _file(sub, _ME.REFUSED, "fermata_owning_glyph_not_written", "_place_fermatas", to=v["value"])
            continue
        carrier["fermata"] = True
        _file(sub, _ME.GIVEN, "fermata", "_place_fermatas", to=carrier.get("glyph"))
    return dict(dropped)


def _place_ornaments(rec: Record, runs: Dict[str, StaffRun]) -> Dict[str, int]:
    """Every decided ornament, onto the notehead its OWNER names.

    ⚠️ PER HEAD, LIKE AN ARTICULATION AND UNLIKE A FERMATA -- and the split is
    the engraving's. One pause hangs over a whole chord, so a fermata is
    HOISTED to the chord's first `<note>`; a trill is played on a NOTE, and a
    chord can carry one on any subset of its members. `_mxl_note` takes
    `ornaments=` per note for exactly that reason.

    ⚠️ THE SHAPE IS `_place_articulations`'s and the shortfalls are counted the
    same way: a mark whose owning notehead never reached a cell is COUNTED, not
    swallowed, because a shortfall that is not counted is indistinguishable
    from ink that was never read.
    """
    dropped: Dict[str, int] = collections.Counter()
    heads: Dict[str, Dict[str, Any]] = {}
    for run in runs.values():
        for cell in run.cells.values():
            for det in cell.detections:
                if det.get("category") == "notehead" and det.get("glyph"):
                    heads[str(det["glyph"])] = det
    for o in rec.obs_of(Q.ORNAMENT_MARK):
        sub = o["subject"]
        v = rec.verdict(Q.ORNAMENT_OWNER, sub)
        if not v or v["outcome"] != "decided":
            dropped["ornament_" + (v["reason"] if v else "absent")] += 1
            _file(sub, _ME.REFUSED, "ornament_" + (v["reason"] if v else "absent"), "_place_ornaments")
            continue
        head = heads.get(str(v["value"]))
        if head is None:
            dropped["ornament_owning_notehead_not_written"] += 1
            _file(sub, _ME.REFUSED, "ornament_owning_notehead_not_written", "_place_ornaments", to=v["value"])
            continue
        detail = v.get("detail") or {}
        kind = detail.get("ornament")
        if not kind:
            dropped["ornament_verdict_names_no_kind"] += 1
            _file(sub, _ME.REFUSED, "ornament_verdict_names_no_kind", "_place_ornaments", to=v["value"])
            continue
        _file(sub, _ME.GIVEN, str(kind), "_place_ornaments", to=v["value"])
        entry: Dict[str, Any] = {"kind": str(kind)}
        # ⚠️ A TREMOLO'S STROKE COUNT, AND ONLY A TREMOLO'S. The legacy entry
        # omits the key entirely for every other mark rather than writing a
        # null, and `_mxl_ornament_elements` reads it that way.
        if detail.get("strokes") is not None:
            entry["strokes"] = int(detail["strokes"])
        head.setdefault("ornaments", []).append(entry)
    return dict(dropped)


def _place_slash_tremolos(rec: Record, runs: Dict[str, StaffRun]) -> Dict[str, int]:
    """ROADMAP 2.458 (flag `OMR_SLASH_TREMOLO_ON_ITS_NOTE`, default ON): every tremolo slash ADJUDICATE bound to its note (`Q.TREMOLO_BINDING`, rule in
    `tremolo_note`) onto that notehead as `slash_tremolo` = the number of slashes on its stem; `_head_ornaments` writes it as `<tremolo type="single">N</tremolo>`.
    Its OWN key, not `ornaments`: `ornament_balance` is an equality over `Q.ORNAMENT_MARK` rows, which a page claim is not. A bound note that never reached a cell is
    COUNTED (`head_not_written`), never swallowed. Returns the counts for the report's `slash_tremolo_balance`."""
    from . import tremolo_note as _tn
    out: Dict[str, int] = collections.Counter()
    if not _tn.enabled():
        return dict(out)
    standing = [v for v in rec.verdicts_of(Q.TREMOLO_BINDING) if rec.verdict(Q.TREMOLO_BINDING, v["subject"]) is v]
    plan = _tn.plan_of(v.get("detail") or {} for v in standing if v.get("outcome") == "decided")
    if not plan:
        return dict(out)
    heads: Dict[str, Dict[str, Any]] = {}
    for run in runs.values():
        for cell in run.cells.values():
            for det in cell.detections:
                if det.get("category") == "notehead" and det.get("glyph"):
                    heads[str(det["glyph"])] = det
    for keys, n in plan:
        out["bound"] += 1
        head = next((heads[k] for k in keys if k in heads), None)
        if head is None:
            out["head_not_written"] += 1
            continue
        if head.get("slash_tremolo"):
            out["same_head_as_another_stem"] += 1          # one head, one `<tremolo>`: counted, never written twice
        else:
            out["attached"] += 1
        _decided("_place_slash_tremolos", head.get("glyph"), "tremolo of %d slash(es) on this note" % int(n), None, "the slashes ADJUDICATE bound to its stem")
        head["slash_tremolo"] = max(int(n), int(head.get("slash_tremolo") or 0))
    return dict(out)


def _head_ornaments(head: Dict[str, Any]) -> List[Dict[str, Any]]:
    """The head's `<ornaments>` entries: its decided ornaments, then (ROADMAP 2.458) the tremolo its stem's slashes make (`_place_slash_tremolos`). Pure."""
    out = list(head.get("ornaments") or ())
    if head.get("slash_tremolo"):
        out.append({"kind": "tremolo", "strokes": int(head["slash_tremolo"])})
    return out


def _count_directions(counters: Dict[str, int],
                      directions: Sequence[Tuple[float, str, str]]) -> None:
    """One counter per KIND, at the place the element is written.

    ⚠️⚠️ IT WAS ONE COUNTER AND THAT WOULD HAVE MIS-REPORTED BOTH FAMILIES THE
    DAY WORDS ARRIVED. `counters["dynamics"] += len(directions)` counted every
    entry of the list -- so a `<words>` would have been billed to the
    `dynamic` family, `dynamic` would have read as emitting more than it does,
    and `direction` would have read `decided_but_unwritten` while its elements
    were in the file. `FAMILIES`'s own rule is that only the counter says what
    reached the FILE; a counter that cannot tell two families apart says it of
    neither.

    ⚠️ `_mxl_direction` takes `(kind, text)` and `kind` is already the
    MusicXML child name (`dynamics` / `words`), so the key is DERIVED from the
    kind rather than from a second hand-written table that could drift from
    it.
    """
    for _x, kind, text in directions:
        if kind == "dynamics_guess":
            # ROADMAP 2.107: a GUESSED dynamic (a NARROWED one written as the
            # ink's closest candidate, or as `dyn.`) is a dynamic that reached
            # the file, and a guess: counted in BOTH places, by deciding rule.
            counters["dynamics"] += 1
            counters["guessed_dynamics"] += 1
            counters["guessed_by_rule:" + json.loads(text)["guess"]["rule"]] += 1
            continue
        if kind == "words_guess":
            # ROADMAP 2.303 PART 1: a GUESSED direction word, counted by deciding rule
            counters["direction_words"] += 1
            counters["guessed_words"] += 1
            counters["guessed_by_rule:" + json.loads(text)["guess"]["rule"]] += 1
            continue
        if kind == "marking":
            # ROADMAP 2.68: one `<direction>`, but a `<words>` AND its
            # `<dynamics>` reached the file -- each family counts its own.
            counters["direction_words"] += 1
            counters["dynamics"] += len(json.loads(text).get("dynamics") or ())
            continue
        counters["dynamics" if kind == "dynamics" else "direction_words"] += 1


def _place_directions(rec: Record, runs: Dict[str, StaffRun]) -> None:
    """Every decided dynamic word, in the cell its DECISION filed it on.

    ⚠️⚠️ THIS FUNCTION EXISTS BECAUSE `adjudicate_dynamic` STOPPED BEING A
    STUB AND NOTHING READ IT. The decision landed 2026-09-09, decides, and
    files a verdict per cell — and `grep '<dynamics' staged/export.py`
    returned ZERO, as did the same grep for every other `<notations>` and
    `<direction>` child. *The value existed and nothing read it*, this
    project's highest-yield pattern, occurring inside the architecture built
    to stop it.

    ⚠️ AND THE COVERAGE HEADLINE HID IT RATHER THAN SHOWING IT.
    `detected_and_unrepresented_total` counts only NO_QUANTITY / starved /
    stub, so the day `dynamic` started deciding, ~284 glyphs (beet5-p3) and
    ~205 (brahms-p2) LEFT the headline with nothing reaching a file. The
    status that carried them is `decided_but_unwritten`, which `coverage()`
    already computes. A headline that improves when the file does not change
    is the shape this repo has paid for repeatedly; read that status beside
    it.

    ⚠️ OWNERSHIP IS NOT RE-ASKED HERE, unlike `_place_notes`.
    `adjudicate_dynamic` queries `Q.GLYPH_OWNER` across the system and keeps a
    letter only where the owner names this staff AND the letter was cut from
    it — so the CELL the verdict is filed on is already the answer, and asking
    again would be a second, differently spelled ownership rule. The two
    decisions apply ONE rule (`A.is_relocated_copy`) at two stages, which is
    why the rule and its argument live in `adjudicate.py` rather than twice.

    ⚠️ A NARROWED VERDICT IS WRITTEN AS A GUESS (ROADMAP 2.107, Sean
    2026-10-13, which replaces this paragraph's earlier "writes nothing"). An
    unspellable run -- letters seen, not all read -- is written BLUE: as the
    candidate the ink scores closest where INFER's `collapse_dynamic_by_ink`
    chose one, as `dyn.` where it did not, carrying every candidate
    (`_dynamic_guess`). The earlier `OMR_PARTIAL_DYNAMICS` experiment (an
    unmarked partial word, +15/+30 edits, refused) is a different thing: that
    wrote the agreed prefix PLAIN; this is never plain.
    """
    for key, run in runs.items():
        for cell_index in range(run.n_measures):
            sub = f"cell/{run.page}/{run.system}/{run.staff}/{cell_index}"
            words = rec.value(Q.DYNAMIC, sub)
            verdict = rec.verdict(Q.DYNAMIC, sub) or {}
            # ⚠️ ROADMAP 2.107 (Sean 2026-10-13: *"maybe the closest dynamic we
            # can guess with the info that we have?"* / *"can it just say dyn.
            # in blue"*). A dynamic whose letters were seen and not all read
            # is NEVER written plain: INFER's `collapse_dynamic_by_ink` made it
            # the candidate the ink scores closest (value is one word, a
            # string), or it is still NARROWED and is written `dyn.`; either
            # way blue, carrying every candidate.
            guessed = _dynamic_guess(rec, verdict, words)
            if guessed is not None:
                x, shown, guess = guessed
                _file_dynamic_letters(rec, sub, _dynamic_words_read(rec, verdict), shown, ", written blue: %s" % guess.get("rule"))
                cell = run.cells.setdefault(
                    cell_index, Cell(run.page, run.system, run.staff, cell_index))
                cell.directions.append((x, "dynamics_guess", json.dumps(
                    {"text": shown, "guess": guess}, sort_keys=True,
                    ensure_ascii=False)))
                cell.directions.sort()
                continue
            if not isinstance(words, list) or not words:
                continue
            detail = verdict.get("detail") or {}
            # ⚠️ THE X IS THE DECISION'S OWN, IN PAGE PIXELS, and it is only
            # used to ORDER marks within one bar. It is NOT compared against a
            # notehead box: `Q.GLYPH_BOX` carries a CANONICAL x, measured
            # inside one cell rescaled so the staff span is constant, and
            # mixing the two frames is exactly the fault that made
            # `Q.ONSET_COLUMN` unreachable until a page frame was added.
            by_text = {w.get("text"): w for w in (detail.get("words") or [])
                       if isinstance(w, dict)}
            cell = run.cells.setdefault(
                cell_index, Cell(run.page, run.system, run.staff, cell_index))
            for text in words:
                w = by_text.get(text) or {}
                x = w.get("x_page")
                _file_dynamic_letters(rec, sub, [w], str(text), ", written blue: spelled from its own ink" if w.get("ink_guess") else "")
                if w.get("ink_guess"):
                    # ROADMAP 2.644 (switch OMR_DYNAMIC_SPELLED_FROM_ITS_LETTERS_INK): a word spelled from the dynamic's own ink where the boxes
                    # spelled another -- GUESSED, written blue carrying both candidates (`adjudicate_dynamic`'s `ink_guess`)
                    cell.directions.append((float(x) if x is not None else 0.0, "dynamics_guess", json.dumps(
                        {"text": str(text), "guess": w["ink_guess"]}, sort_keys=True, ensure_ascii=False)))
                    continue
                cell.directions.append(
                    (float(x) if x is not None else 0.0, "dynamics", str(text)))
            cell.directions.sort()
    _relocate_dynamics_to_their_notes(rec, runs)
    _place_direction_words(rec, runs)
    _place_markings(rec, runs)


def _subject_of_row(rec: Record, row_id: Any) -> Optional[str]:
    """ROADMAP 2.656 r2 (filing only): the mark a GATHER row is about, by the row's id. The table is made once, the first time a filing asks."""
    table = getattr(rec, "_subject_by_row_id", None)
    if table is None:
        table = {o["id"]: o["subject"] for o in rec.observations if "id" in o}
        table.update((a["id"], a["subject"]) for a in rec.abstentions if "id" in a)
        rec._subject_by_row_id = table
    return table.get(row_id) if isinstance(row_id, str) else None


def _dynamic_words_read(rec: Record, verdict: Dict[str, Any]) -> List[Dict[str, Any]]:
    """ROADMAP 2.656 r2 (filing only): the words `adjudicate_dynamic` assembled for this bar, with the letters of each -- from the verdict's own
    detail, or from the verdict it supersedes where INFER chose among its candidates (the same chain `_dynamic_guess` walks)."""
    base, seen = verdict, set()
    while not ((base.get("detail") or {}).get("words")) and base.get("supersedes") and base.get("id") not in seen:
        seen.add(base.get("id"))
        nxt = rec.verdict_by_id(base["supersedes"])
        if nxt is None:
            break
        base = nxt
    return [w for w in ((base.get("detail") or {}).get("words") or []) if isinstance(w, dict)]


def _file_dynamic_letters(rec: Record, bar: str, words: Sequence[Dict[str, Any]], text: str, how: str) -> None:
    """ROADMAP 2.656 r2 (filing only): each letter box of a dynamic word the exporter puts in the bar `bar` is filed as part of that word. The
    letters are the ones the decision itself lists (`detail.words[].letters`, row ids); a word that lists none files none. Changes nothing."""
    if _FILED is None:
        return
    for w in words:
        for i in (w.get("letters") or ()):
            sub = _subject_of_row(rec, i)
            if sub:
                _file(sub, _ME.IN_BAR, "a letter of the dynamic '%s'%s" % (text, how), "_place_directions", to=bar)


#: ROADMAP 2.550 (flag `OMR_DYNAMIC_AT_ITS_NOTE`): what the last relocation did, by outcome (the lane's measure reads it; nothing else does).
DYNAMIC_RELOCATION_COUNTS: Dict[str, int] = {}
#: ROADMAP 2.550: cell key -> the dynamic words taken out of that bar by the relocation; `_place_markings` drops them from a marking that listed them.
DYNAMIC_MOVED_OUT: Dict[str, List[str]] = {}
#: ROADMAP 2.550: a dynamic read in ONE piece (no barline cut it) and anchored in another bar is NOT moved -- measured on Sean's Brahms p1 (flag on, the one-piece moves included): 3 right, 2 of his answered
#: bars went right -> wrong, each a mark that was ALREADY wrong and moved to a bar he had right (a `p` printed between two staves that is the lower staff's, read here as this staff's; the first half of a `pp`
#: read as an `f`). The 6-of-10 right moves on the print are not told apart from those by anything the record holds. False = the mark stays in the bar that read it.
MOVE_ONE_PIECE_DYNAMICS = False


def _relocate_dynamics_to_their_notes(rec: Record, runs: Dict[str, StaffRun]) -> None:
    """ROADMAP 2.550 (flag `OMR_DYNAMIC_AT_ITS_NOTE`, default ON since 2026-12-15), STAGED EXPORT reading ADJUDICATE's `dynamic_anchor`.

    A dynamic is ONE mark on the page and belongs to the note it stands at (Sean 2026-10-09: *"If it is on a note, it starts on the note. If it's between notes, it
    impacts the next one coming up."*). `_place_directions` above writes each READ word in the bar its letters were CUT in -- the crop's bar, which is wrong for a
    dynamic printed at the barline (its letters belong to the bar before, or are halved between two crops: `pp` written `p` here and `p` there). `Q.DYNAMIC_ANCHOR`
    (staff scope, read across the cells of the system) has already joined such letters into one mark and found its note; here the mark's words are taken out of the
    bars that spelled them and ONE entry is put in the note's bar.

    NEVER: a mark that is not spelled, or has no note after it; a guess (blue) is not touched; a word that `Q.MARKING` pairs with a word of its bar (`più f`) stays
    with its word; a mark whose bar holds no note or rest read stays where it was read (cannot tell where it falls); an entry the bar does not hold is not invented;
    a mark is never put on another staff (the anchor is this staff's own note)."""
    from .adjudicators import text as _text
    if not _text.dynamic_at_its_note_enabled():
        return
    counts = DYNAMIC_RELOCATION_COUNTS
    counts.clear()
    DYNAMIC_MOVED_OUT.clear()

    def bump(k: str) -> None:
        counts[k] = counts.get(k, 0) + 1

    for key, run in runs.items():
        marks = rec.value(Q.DYNAMIC_ANCHOR, f"staff/{run.page}/{run.system}/{run.staff}")
        if not isinstance(marks, list):
            continue
        for m in marks:
            sources = m.get("sources") or []
            text = m.get("text")
            if not (m.get("spelled") and text and sources):
                continue
            dest = m.get("anchor_cell")
            if m.get("anchor") is None or dest is None or int(dest) >= run.n_measures:
                bump("no_note_after_it")
                continue
            src_cells = {int(s["cell"]) for s in sources}
            joined = len(sources) > 1
            if not joined and src_cells == {int(dest)}:
                bump("already_in_its_notes_bar")
                continue
            if not joined and not MOVE_ONE_PIECE_DYNAMICS:
                bump("one_piece_left_where_read")
                continue
            if not joined and not m.get("own_bar_has_notes"):
                bump("left_bar_with_no_note_read")
                continue
            # a dynamic the OCR read INSIDE one word (`p cresc.`, `sempre p`) is that word's reading and stays with it; a dynamic only printed beside a word (`cresc. ... f`,
            # `più f`) moves, and the marking it leaves keeps its word (`_place_markings` reads `DYNAMIC_MOVED_OUT`)
            paired = False
            for c in src_cells:
                mk = ((rec.verdict(Q.MARKING, f"cell/{run.page}/{run.system}/{run.staff}/{c}") or {}).get("detail") or {}).get("markings") or []
                if any(x.get("reason") == "read_together" and (text in (x.get("dynamics") or ()) or text in (x.get("absorbs_dynamics") or ())) for x in mk):
                    paired = True
            if paired:
                bump("left_inside_a_word_the_text_reader_read")
                continue
            picks = []
            for sc in sources:
                cell = run.cells.get(int(sc["cell"]))
                at = None
                if cell is not None:
                    for i, (x, kind, t) in enumerate(cell.directions):
                        if kind == "dynamics" and t == sc.get("text") and (sc.get("x_page") is None or abs(float(x) - float(sc["x_page"])) <= 1.0):
                            at = i
                            break
                        if (kind == "dynamics_guess" and _is_ink_spelled_guess(t, sc.get("text"))
                                and (sc.get("x_page") is None or abs(float(x) - float(sc["x_page"])) <= 1.0)):
                            at = i      # ROADMAP 2.644: a word spelled from its own ink moves with its mark, still blue
                            break
                if at is None:
                    break
                picks.append((cell, at))
            if len(picks) != len(sources):
                bump("source_not_written_so_not_moved")
                continue
            ink_spelled = None
            for cell, at in sorted(picks, key=lambda ca: -ca[1]):
                gone = cell.directions.pop(at)
                if gone[1] == "dynamics_guess":
                    ink_spelled = gone[2]
                if _FILED is not None:      # ROADMAP 2.656 r2 (filing only): the letters filed to the word follow it to the bar it is written in
                    _was = f"cell/{cell.page}/{cell.system}/{cell.staff}/{cell.index}"
                    _now = f"cell/{run.page}/{run.system}/{run.staff}/{int(dest)}"
                    _old_word = json.loads(gone[2])["text"] if gone[1] == "dynamics_guess" else gone[2]
                    _FILED.retarget(_was, str(_old_word), _now, str(text), "_relocate_dynamics_to_their_notes")
                    _decided("_relocate_dynamics_to_their_notes", _was, "dynamic %s written in %s" % (text, _now), _old_word,
                             "two pieces of one dynamic cut by a barline are written once, at its note" if joined else "a dynamic is written at the note it sounds on")
                DYNAMIC_MOVED_OUT.setdefault(f"cell/{cell.page}/{cell.system}/{cell.staff}/{cell.index}", []).append(
                    json.loads(gone[2])["text"] if gone[1] == "dynamics_guess" else gone[2])
            cell = run.cells.setdefault(int(dest), Cell(run.page, run.system, run.staff, int(dest)))
            if ink_spelled is not None:
                cell.directions.append((float(m["x0"]), "dynamics_guess", ink_spelled))
                cell.directions.sort()
                bump("joined_across_a_barline" if joined else "moved_to_its_notes_bar")
                continue
            cell.directions.append((float(m["x0"]), "dynamics", str(text)))
            cell.directions.sort()
            bump("joined_across_a_barline" if joined else "moved_to_its_notes_bar")


def _is_ink_spelled_guess(payload: str, text: Any) -> bool:
    """ROADMAP 2.644: is this `dynamics_guess` entry a word spelled from its own ink (rule `dynamic_spelled_from_its_letters_ink`) reading `text`?"""
    try:
        m = json.loads(payload)
    except (TypeError, ValueError):
        return False
    return m.get("text") == text and (m.get("guess") or {}).get("rule") == "dynamic_spelled_from_its_letters_ink"


def _dynamic_guess(rec: Record, v: Dict[str, Any], words: Any
                   ) -> Optional[Tuple[float, str, Dict[str, Any]]]:
    """`(x, text shown, guess record)` for a GUESSED dynamic, else None.

    Two cases, both from the verdict's own chain and never a side table: INFER's
    `collapse_dynamic_by_ink` DECIDED a one-word string (shown: that word), or
    `adjudicate_dynamic` is still NARROWED / abstained `unspellable` (shown:
    `dyn.`). A READ dynamic (a list of words) returns None and is written plain."""
    inferred = (isinstance(words, str)
                and str(v.get("decider") or "").startswith("infer:"))
    still_open = (v.get("outcome") in ("narrowed", "abstained")
                  and v.get("decider") == "adjudicate_dynamic"
                  and v.get("reason") == "unspellable")
    if not (inferred or still_open):
        return None
    base = v
    seen = set()
    while base.get("supersedes") and base["id"] not in seen:
        seen.add(base["id"])
        nxt = rec.verdict_by_id(base["supersedes"])
        if nxt is None:
            break
        base = nxt
    d = v.get("detail") or {}
    bdetail = base.get("detail") or {}
    opened = [w for w in (bdetail.get("words") or [])
              if isinstance(w, dict) and not w.get("spelled")]
    x = float((opened[0].get("x_page") if opened else None) or 0.0)
    cands = _guess_candidates(base)
    if not cands:
        cands = [{"value": c, "support": None}
                 for c in (bdetail.get("completions") or ())]
    guess: Dict[str, Any] = {
        "stage": "INFER" if inferred else "ADJUDICATE",
        "rule": "collapse_dynamic_by_ink" if inferred
                else "dynamic_with_an_unread_letter",
        "quantity": Q.DYNAMIC, "candidates": cands,
        "chosen": {"value": words if inferred else None},
        "evidence": "the letter reader's own score for the open letter(s)"}
    if inferred:
        guess["margin"] = d.get("margin")
        guess["runner_up"] = d.get("runner_up")
        guess["ink_scores"] = d.get("ink_scores")
    return x, (words if inferred else "dyn."), guess


#: ROADMAP 2.303 PART 1: the red words of a text line the lexicon refused and no sibling staff could name (Sean 2026-11-11: it stays UNREAD and is MARKED). Nothing downstream reads the string.
UNREAD_TEXT_LINE_WORD = "unread text"


def _word_guess_xml(payload: str, indent: str) -> str:
    """ROADMAP 2.303 PART 1: a GUESSED direction word (an unread text line written as its sibling staff's word): `<words color=blue>` and the `<other-direction>reengrave:guessed {json}`
    twin, like `_dynamic_guess_xml`."""
    m = json.loads(payload)
    body = json.dumps(m["guess"], sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    body = body.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (f'{indent}<direction placement="below">\n'
            f"{indent}  <direction-type>\n"
            f'{indent}    <words color="{GUESS_COLOR}">{_legacy._xml_escape(m["text"])}</words>\n'
            f"{indent}  </direction-type>\n"
            f"{indent}  <direction-type>\n"
            f"{indent}    <other-direction>reengrave:guessed {body}</other-direction>\n"
            f"{indent}  </direction-type>\n"
            f"{indent}</direction>")


def _dynamic_guess_xml(payload: str, indent: str) -> str:
    """A GUESSED dynamic: `<dynamics color=...>` holding the word (or a
    `<words color=...>dyn.</words>` where the ink favoured none), and a second
    `<direction-type>` with `<other-direction>reengrave:guessed {json}` -- the
    direction twin of 2.103's `<other-notation>` carrier (a `<notations>` child
    cannot sit in a `<direction>`; `<other-direction>` is the schema's own
    extension point there)."""
    m = json.loads(payload)
    text = m["text"]
    if text == "dyn.":
        shown = (f'<words color="{GUESS_COLOR}">'
                 f'{_legacy._xml_escape(text)}</words>')
    else:
        inner = (f"<{text}/>" if text in _legacy._DYNAMIC_ELEMENTS
                 else f"<other-dynamics>{_legacy._xml_escape(text)}"
                      f"</other-dynamics>")
        shown = f'<dynamics color="{GUESS_COLOR}">{inner}</dynamics>'
    body = json.dumps(m["guess"], sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)
    body = body.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (f'{indent}<direction placement="below">\n'
            f"{indent}  <direction-type>\n{indent}    {shown}\n"
            f"{indent}  </direction-type>\n"
            f"{indent}  <direction-type>\n"
            f"{indent}    <other-direction>reengrave:guessed {body}"
            f"</other-direction>\n"
            f"{indent}  </direction-type>\n"
            f"{indent}</direction>")


def _place_direction_words(rec: Record, runs: Dict[str, StaffRun]) -> None:
    """Every decided direction word, in the cell its DECISION filed it on.

    ⚠️⚠️ WRITTEN IN THE SAME CHANGE AS ITS ADJUDICATOR, DELIBERATELY. Three
    separate sessions on this path each shipped a decision that decided into
    no file for a day -- `adjudicate_dynamic` decided for a day with
    `grep '<dynamics' staged/export.py` returning zero, and `Q.ARC_KIND`
    likewise. `direction` was the LAST declared stub, so there is nowhere left
    for that pattern to hide; the gatherer, the adjudicator, the emission and
    the counter land together or the family is not done.

    ⚠️ IT REUSES `Cell.directions` AND `_legacy._mxl_direction` UNCHANGED.
    That renderer has always taken `(x, kind, text)` with `kind` either
    `dynamics` or `words`, and the legacy path has always emitted words
    through it (`export.measure_direction_words`). Nothing new is rendered
    here -- the staged path stops being the only one that could not say them.

    ⚠️ AT THE HEAD OF THE BAR, the same DECLARED simplification the dynamics
    take, and the same reason: these carry a PAGE x and the noteheads a
    CANONICAL one. ⚠️ AND THE FRAMES HAVE NOT CONVERGED, CHECKED RATHER THAN
    ASSUMED: `gather_detections` does now carry `bbox_page_px` on a glyph row,
    but `_place_notes` indexes its heads by GLYPH INDEX out of the voicing,
    not by a box, and `Cell.directions` is consumed by a renderer that takes
    no note argument. Placing a word against its nearest note is therefore a
    real change to two functions and a separate, measurable question -- not a
    drive-by inside a wiring pass. The legacy path's own placement
    (`_direction_slots`) is where the measured rule lives if it is taken up.

    ⚠️ AN ABSTAINING CELL WRITES NOTHING, WHICH IS THE POINT. `rec.value`
    returns None for a `reader_unavailable` refusal and for a `no_words`
    DECISION it returns `[]` -- and both write nothing, so the FILE cannot
    distinguish them and is not asked to. The record can, which is where that
    distinction belongs: MusicXML has no way to say "a reader could not run
    over this bar", and inventing one would be the fabrication this family is
    built to avoid.
    """
    for key, run in runs.items():
        for cell_index in range(run.n_measures):
            sub = f"cell/{run.page}/{run.system}/{run.staff}/{cell_index}"
            words = rec.value(Q.DIRECTION, sub)
            verdict = rec.verdict(Q.DIRECTION, sub) or {}
            detail = verdict.get("detail") or {}
            # ROADMAP 2.303 PART 1 (flag OMR_UNREAD_WORD_SIBLING, default ON; the keys exist only where the flag filed them): an unread text line written as its sibling staff's word, GUESSED
            # (blue, carrying its candidate and witness), or marked UNREAD (red) where nothing could say what it is. Neither is ever plain.
            for g in (detail.get("guessed_words") or ()):
                cell = run.cells.setdefault(cell_index, Cell(run.page, run.system, run.staff, cell_index))
                cell.directions.append((float(g.get("x_page") or 0.0), "words_guess", json.dumps(
                    {"text": g["text"], "guess": {
                        "stage": "ADJUDICATE", "rule": "unread_word_sibling", "quantity": Q.DIRECTION,
                        "candidates": g.get("guess_candidates") or [], "chosen": {"value": g["text"]},
                        "evidence": "this staff's text line was refused by the lexicon; a READ word of the same text stands on another staff of the system at the same x-extent (another ink)",
                        "witness": g.get("witness")}}, sort_keys=True, ensure_ascii=False)))
                cell.directions.sort()
            for u in (detail.get("unread_lines") or ()):
                cell = run.cells.setdefault(cell_index, Cell(run.page, run.system, run.staff, cell_index))
                cell.directions.append((float(u.get("x_page") or 0.0), "words_unread", UNREAD_TEXT_LINE_WORD))
                cell.directions.sort()
            if not isinstance(words, list) or not words:
                continue
            by_text: Dict[str, Any] = {}
            for w in (detail.get("words") or []):
                if isinstance(w, dict):
                    by_text.setdefault(w.get("text"), w)
            cell = run.cells.setdefault(
                cell_index, Cell(run.page, run.system, run.staff, cell_index))
            for text in words:
                w = by_text.get(text) or {}
                x = w.get("x_page")
                cell.directions.append(
                    (float(x) if x is not None else 0.0, "words", str(text)))
            cell.directions.sort()


def _place_markings(rec: Record, runs: Dict[str, StaffRun]) -> None:
    """ROADMAP 2.68: a word and the dynamic beside it, written as ONE marking.

    EVALUATE's `pair_word_and_dynamic` files `Q.MARKING` per cell: which word
    and which dynamic of the bar are one marking (`più f`, `p dolce`; Sean
    2026-10-08, they "only mean something together"). Here the word's own
    `words` entry and the dynamic(s) the marking absorbs are taken out of the
    cell and ONE `marking` entry is put in their place, rendered by
    `_marking_direction_xml` as one `<direction>` holding a `<words>` and a
    `<dynamics>` in print order. A cell with no `Q.MARKING`, or a marking the
    rule left unpaired, writes exactly what it wrote before.

    ROADMAP 2.645 (flag `OMR_WORD_DYNAMIC_WRITTEN_IN_ITS_OWN_BAR`, LANDED ON 2026-12-24): a dynamic at the end of a word whose own letter is printed, and written, in another bar is
    taken off the word's marking (`_word_dynamics_in_their_own_bar`): the word stays where it begins, the dynamic stands in its own bar, never written twice.
    """
    own_bar_on = word_dynamic_in_its_own_bar_on()
    WORD_DYNAMIC_OWN_BAR_COUNTS.clear()
    del WORD_DYNAMIC_OWN_BAR_LOG[:]
    for key, run in runs.items():
        for cell_index in range(run.n_measures):
            sub = f"cell/{run.page}/{run.system}/{run.staff}/{cell_index}"
            verdict = rec.verdict(Q.MARKING, sub) or {}
            markings = (verdict.get("detail") or {}).get("markings") or []
            cell = run.cells.get(cell_index)
            if not markings or cell is None:
                continue
            entries = list(cell.directions)
            gone = list(DYNAMIC_MOVED_OUT.get(f"cell/{run.page}/{run.system}/{run.staff}/{cell_index}", ()))
            # ROADMAP 2.550 (flag OMR_DYNAMIC_AT_ITS_NOTE): `p cresc. f` read as ONE word lists its trailing `f` with this bar; when the page's own mark for that `f` stands at a note
            # of the NEXT bar and is written there, the copy in this bar's marking is a double (Litolff p2 Timpani, bar 18) and goes
            twins = _dynamics_written_at_their_notes(rec, run, cell_index) if dynamic_at_its_note_on() else []
            for m in markings:
                word_text = m.get("text") if m.get("reason") == "read_together" \
                    else m.get("word")
                at = next((i for i, (_x, kind, text) in enumerate(entries)
                           if kind == "words" and text == word_text), None)
                if at is None:
                    continue
                x = entries.pop(at)[0]
                for dyn in m.get("absorbs_dynamics") or ():
                    d_at = next((i for i, (_x, kind, text) in enumerate(entries)
                                 if kind == "dynamics" and text == dyn), None)
                    if d_at is not None:
                        x = min(x, entries.pop(d_at)[0])
                dyns = list(m.get("dynamics") or ())
                for t in list(gone):
                    if t in dyns:       # ROADMAP 2.550: this bar's dynamic now stands at its note in another bar; the word stays here
                        dyns.remove(t)
                        gone.remove(t)
                for t in twins:
                    if t in dyns[1:] and m.get("reason") == "read_together":
                        dyns.remove(t)
                        DYNAMIC_RELOCATION_COUNTS["marking_copy_of_a_dynamic_written_at_its_note_dropped"] = \
                            DYNAMIC_RELOCATION_COUNTS.get("marking_copy_of_a_dynamic_written_at_its_note_dropped", 0) + 1
                if own_bar_on:
                    # ROADMAP 2.645: the dynamic its own letter writes in another bar is not written again at the word's start; the word stays here
                    for di, t, bar in sorted(_word_dynamics_in_their_own_bar(rec, run, cell_index, m), reverse=True):
                        if di < len(dyns) and dyns[di] == t:
                            del dyns[di]
                            WORD_DYNAMIC_OWN_BAR_COUNTS["taken_off_the_word_written_in_its_own_bar"] = \
                                WORD_DYNAMIC_OWN_BAR_COUNTS.get("taken_off_the_word_written_in_its_own_bar", 0) + 1
                            WORD_DYNAMIC_OWN_BAR_LOG.append({"word_cell": sub, "word": m.get("word"), "text": m.get("text"), "dynamic": t, "written_in_cell": bar})
                if not dyns and m.get("dynamics"):
                    entries.append((x, "words", str(m.get("word"))))
                    continue
                entries.append((x, "marking", json.dumps(
                    {"word": m.get("word"), "dynamics": dyns,
                     "word_first": bool(m.get("word_first", True))},
                    sort_keys=True, ensure_ascii=False)))
            cell.directions[:] = sorted(entries)


def dynamic_at_its_note_on() -> bool:
    from .adjudicators import text as _text
    return _text.dynamic_at_its_note_enabled()


def _dynamics_written_at_their_notes(rec: Record, run: StaffRun, cell_index: int) -> List[str]:
    """ROADMAP 2.550: the words of this staff's page-wide dynamic marks that stand at a note of the bar AFTER `cell_index` (read in this bar or the next) and are written
    there -- the dynamics a marking of this bar must not carry a second time."""
    marks = rec.value(Q.DYNAMIC_ANCHOR, f"staff/{run.page}/{run.system}/{run.staff}")
    out: List[str] = []
    if not isinstance(marks, list):
        return out
    for a in marks:
        t, dest = a.get("text"), a.get("anchor_cell")
        if not (a.get("spelled") and t and dest is not None and int(dest) == cell_index + 1):
            continue
        if int(a.get("detected_in_cell", -9)) not in (cell_index, cell_index + 1):
            continue
        at = run.cells.get(int(dest))
        if at is not None and any(k == "dynamics" and tt == t for _x, k, tt in at.directions):
            out.append(str(t))
    return out


#: ROADMAP 2.645 (LANDED ON 2026-12-24; deny-list: unset and empty are ON, 0, false, no or off disables). A dynamic printed at the end of a word is written in the bar where its own letter is printed; the word
#: stays where it begins. Sean 2026-10-09 (2.550): *"If it is on a note, it starts on the note. If it's between notes, it impacts the next one coming up."* OURS: this agrees with
#: that ruling -- the dynamic stands at the note its letter announces, never at the left edge of the word that happens to carry it.
WORD_DYNAMIC_IN_ITS_OWN_BAR_ENV = "OMR_WORD_DYNAMIC_WRITTEN_IN_ITS_OWN_BAR"
#: ROADMAP 2.645: what the last export did, by outcome (the lane's measure reads it), and every dynamic taken off a word's marking with the bar it is written in instead
#: (nothing is dropped silently: each entry names the bar that holds it).
WORD_DYNAMIC_OWN_BAR_COUNTS: Dict[str, int] = {}
WORD_DYNAMIC_OWN_BAR_LOG: List[Dict[str, Any]] = []


def word_dynamic_in_its_own_bar_on() -> bool:
    """ROADMAP 2.645, LANDED ON 2026-12-24: unset and empty are ON; only 0/false/no/off disable."""
    return os.environ.get(WORD_DYNAMIC_IN_ITS_OWN_BAR_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _observation_by_id(rec: Any, oid: str) -> Optional[Dict[str, Any]]:
    if not oid or not hasattr(rec, "observations"):
        return None
    idx = rec.__dict__.get("_obs_by_id")
    if idx is None:
        idx = rec.__dict__["_obs_by_id"] = {o["id"]: o for o in rec.observations}
    return idx.get(oid)


def _word_dynamics_in_their_own_bar(rec: Any, run: StaffRun, cell_index: int, marking: Dict[str, Any]) -> List[Tuple[int, str, int]]:
    """ROADMAP 2.645 (flag `OMR_WORD_DYNAMIC_WRITTEN_IN_ITS_OWN_BAR`), STAGED EXPORT: `[(index in the marking's dynamics, dynamic, the bar it is written in)]` for each dynamic of a
    word the text reader read whole (`sempre piu p`) whose own letter is printed in another bar of this staff and written there.

    The rule, as a musician says it: a dynamic printed at the end of a word stands in the bar where its own letter is printed; the word stays where it begins.
    NEVER moved when its letter is not found in exactly one bar, when that bar is the word's own (`Pp dolce`), when the letter's mark was not spelled and written (a guess or a
    red mark is not a second copy of anything), or from the middle of a word. NEVER the same dynamic written twice. Where the letter's mark was read with a neighbouring letter
    (`mp` for the `u` of `piu` boxed as an `m` and the `p`) the word's dynamic is still taken off: its `p` is written, as part of that mark, in that bar -- and the
    wrong spelling there is the letter reader's (ROADMAP 2.644), not this rule's.

    Which letters are the dynamic's own: the staff's detector letters whose box stands inside the word's box (x and height), taken from the word's last end (or its first, when the
    dynamic is the word's first token), as many as the dynamic has letters and spelling it. WHERE THE VALUES COME FROM: the letters and the bar they were cut in are the
    detector's BOXES and the crop's cell (box), not the letters' own ink against the barline's ink -- unfinished; the bar the dynamic is WRITTEN in is where `dynamic_anchor` put
    it (`_relocate_dynamics_to_their_notes`), the note's bar."""
    if marking.get("reason") != "read_together":
        return []
    text = str(marking.get("text") or "")
    tokens = text.split()
    dyns = list(marking.get("dynamics") or ())
    if len(tokens) < 2 or not dyns:
        return []
    counts = WORD_DYNAMIC_OWN_BAR_COUNTS

    def bump(k: str) -> None:
        counts[k] = counts.get(k, 0) + 1

    def norm(t: str) -> str:
        return re.sub(r"[^a-z]", "", t.lower())

    marks = rec.value(Q.DYNAMIC_ANCHOR, f"staff/{run.page}/{run.system}/{run.staff}")
    row = _observation_by_id(rec, marking.get("word_row"))
    box = ((row or {}).get("detail") or {}).get("bbox_page_px")
    if not isinstance(marks, list) or not box or len(box) != 4:
        return []
    out: List[Tuple[int, str, int]] = []
    # letters standing inside the word's box, left to right, each with the mark that holds it
    letters: List[Tuple[float, str, int]] = []
    for mi, mk in enumerate(marks):
        for lid in mk.get("letters") or ():
            lr = _observation_by_id(rec, lid)
            d = (lr or {}).get("detail") or {}
            b = d.get("bbox_page_px")
            if not b or len(b) != 4 or not d.get("letter"):
                continue
            cx = (float(b[0]) + float(b[2])) / 2.0
            if box[0] <= cx <= box[2] and float(b[1]) < float(box[3]) and float(b[3]) > float(box[1]):
                letters.append((cx, str(d["letter"]).lower(), mi))
    letters.sort()
    for di, dyn in enumerate(dyns):
        want = norm(dyn)
        if not want:
            continue
        if norm(tokens[-1]) == want and di == len(dyns) - 1:
            own = letters[-len(want):] if len(letters) >= len(want) else []
        elif norm(tokens[0]) == want and di == 0:
            own = letters[:len(want)]
        else:
            bump("dynamic_in_the_middle_of_the_word_left")
            continue
        if "".join(l for _x, l, _m in own) != want:
            bump("letters_of_the_dynamic_not_found_left")
            continue
        holders = {m for _x, _l, m in own}
        if len(holders) != 1:
            bump("letters_in_more_than_one_mark_left")
            continue
        mk = marks[next(iter(holders))]
        mtext = mk.get("text")
        if not (mk.get("spelled") and mtext):
            bump("letters_mark_not_spelled_left")
            continue
        homes = set()
        for c in {int(mk["detected_in_cell"]), *([int(mk["anchor_cell"])] if mk.get("anchor_cell") is not None else []),
                  *(int(s["cell"]) for s in mk.get("sources") or ())}:
            cell = run.cells.get(c)
            if cell is not None and any((k == "dynamics" and t == mtext)
                                        or (k == "marking" and mtext in (json.loads(t).get("dynamics") or ())) for _x, k, t in cell.directions):
                homes.add(c)       # written plain, or already one marking with its word (an earlier bar's marking is built before this bar's)
        if int(mk["detected_in_cell"]) == cell_index or cell_index in homes:
            bump("letter_in_the_words_own_bar_left")
            continue
        if len(homes) != 1:
            bump("letters_bar_not_exactly_one_left")
            continue
        out.append((di, dyn, next(iter(homes))))
    return out


def _marking_direction_xml(payload: str, indent: str) -> str:
    """One `<direction>` for a word + dynamic marking: a `<words>` and a
    `<dynamics>` direction-type, in the order they are printed."""
    m = json.loads(payload)
    words = (f"{indent}  <direction-type>\n"
             f"{indent}    <words>{_legacy._xml_escape(m['word'])}</words>\n"
             f"{indent}  </direction-type>\n")
    dyns = "".join(
        f"{indent}  <direction-type>\n"
        f"{indent}    <dynamics>"
        + (f"<{d}/>" if d in _legacy._DYNAMIC_ELEMENTS
           else f"<other-dynamics>{_legacy._xml_escape(d)}</other-dynamics>")
        + "</dynamics>\n"
        f"{indent}  </direction-type>\n" for d in m["dynamics"])
    body = words + dyns if m.get("word_first", True) else dyns + words
    return f'{indent}<direction placement="below">\n{body}{indent}</direction>'


def _direction_xml(kind: str, text: str, indent: str) -> str:
    if kind == "marking":
        return _marking_direction_xml(text, indent)
    if kind == "dynamics_guess":
        return _dynamic_guess_xml(text, indent)
    if kind == "words_guess":
        return _word_guess_xml(text, indent)
    if kind == "words_unread":
        return (f'{indent}<direction placement="below">\n{indent}  <direction-type>\n'
                f'{indent}    <words color="{UNREAD_BAR_MARK_COLOR}">{_legacy._xml_escape(text)}</words>\n'
                f"{indent}  </direction-type>\n{indent}</direction>")
    return _legacy._mxl_direction((kind, text), indent)


def _tuplet_for(rec: Record, run: StaffRun, cell_index: int,
                glyph_index: Optional[int]) -> Optional[Dict[str, Any]]:
    ratio = rec.value(
        Q.TUPLET_RATIO, f"cell/{run.page}/{run.system}/{run.staff}/{cell_index}")
    if not isinstance(ratio, dict):
        return None
    members = ratio.get("members")
    if isinstance(members, (list, tuple)) and glyph_index not in members:
        return None
    return ratio


# ─────────────────────────────────────────────────────────────────────────────
# Rendering
# ─────────────────────────────────────────────────────────────────────────────


def _divisions(parts: Sequence[Sequence[StaffRun]]) -> int:
    """LCM, NOT MAX, and that is what tuplets need.

    A triplet eighth is 1/3 of a quarter; the power-of-two ladder returns 16
    and 16 thirds is not a whole number, so every triplet would round to the
    wrong `<duration>` and shorten its bar. The LCM of powers of two IS their
    maximum, so music without tuplets gets exactly the same number.

    ⚠️ It is computed over the STAGED durations rather than over page dicts —
    the same rule, a different input — and it must include the tuplet ratio,
    because that is where a third comes from.
    """
    divisions = 4
    for part in parts:
        for run in part:
            for cell in run.cells.values():
                for det in cell.detections:
                    beats = det.get("duration_beats")
                    if not beats or beats <= 0:
                        continue
                    denom = Fraction(beats).limit_denominator(
                        _legacy._MAX_DURATION_DENOMINATOR).denominator
                    divisions = _legacy._lcm(divisions, denom)
    return divisions


def _key_dict(fifths: Optional[int]) -> Optional[Dict[str, int]]:
    """`_mxl_attributes_block` speaks sharps/flats; the verdict speaks fifths."""
    if fifths is None:
        return None
    return {"sharps": max(fifths, 0), "flats": max(-fifths, 0)}


def _meter_dict(meter: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """The meter, with `symbol=` where a LETTER GLYPH was matched.

    ⚠️ `symbol` COMES FROM THE GLYPH, NEVER FROM THE NUMBERS, and dropping it
    was worth 270 edits on five works — `4/4` and a common-time `C` are one
    bar length and two engravings. The legacy exporter reads only the
    `symbol` field and refuses `raw`, because `rhythm._propagated_meter`
    SYNTHESISES `raw` (`"C"` for any 4/4) so a `raw` of `"C"` there is not
    evidence a C was printed.

    ⚠️ HERE THE PROVENANCE IS DIFFERENT AND THE RULE MUST BE RESTATED, NOT
    COPIED. The staged `raw` comes from `Q.METER_TEMPLATE`, whose reader
    matched a Bravura letter TEMPLATE against the header — so `raw` IS the
    matched glyph. The mapping used is `time_signature_locator`'s own
    (`LETTER_METERS`, and `C|` is cut), imported rather than restated so the
    two cannot drift.
    """
    if not meter:
        return None
    out = dict(meter)
    raw = meter.get("raw")
    try:
        from ..time_signature_locator import LETTER_METERS
    except Exception:                                       # noqa: BLE001
        return out
    if raw in LETTER_METERS:
        out["symbol"] = "cut" if raw == "C|" else "common"
    return out


#: ROADMAP 2.603 r3: the detection key naming a FOUND head's read stem mate (its glyph), set by `_stem_facts_of` from `_found_head_stem_mates`.
FOUND_STEM_MATE = "found_stem_mate"
_FOUND_STEM_MATES: Dict[int, Tuple[Any, Dict[str, str]]] = {}


#: ROADMAP 2.603 r3: the detection key of a head the page's own picture found (`_stem_facts_of`, from `_page_own_heads`).
FOUND_BY_THE_PAGE = "found_by_the_page"
FOUND_HEAD_ARC_RULE = "an_arc_at_a_head_the_page_found"


def _with_found_head_arcs(head: Dict[str, Any], ev: Optional[Dict[str, Any]], counters: Optional[Dict[str, int]] = None) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.603 r3 (Litolff p10 Clarinet bars 298-299: a tie and a slur at two found G's written plain). The head's guess, with every tie
    and slur the file writes ON this found head's note -- its own ties, and the chord's slurs where it is the chord's first note (`ev`) -- named
    as arcs that follow a guess (the 2.593 r7 carrier `arc_guess_ends`: the element drawn blue). As a musician says it: a note we are not sure is
    there makes every arc we hang on it a guess too; never plain. Any other head: its guess unchanged."""
    g = head.get("guess")
    if not head.get(FOUND_BY_THE_PAGE) or not g:
        return g
    ends: List[Tuple[str, str]] = []
    if head.get("tied_from_prev"):
        ends.append(("tie", "stop"))
    if head.get("tied_to_next"):
        ends.append(("tie", "start"))
    # a slur whose kind is unread is written dashed red (2.595 r3, `_dashed_unread_slurs`) -- left to that marking, and so is every slur on its
    # side of the note (the blue carrier names a kind and a side, not a number: it would take the red one's element)
    unread = {"start": unread_slur_numbers(ev), "stop": unread_slur_numbers(ev, "unread_slur_stop_numbers")}
    for st in ((ev or {}).get("slur_states") or ()):
        role = st[1] if isinstance(st, (list, tuple)) and len(st) > 1 else None
        if role in ("start", "stop") and not unread[role]:
            ends.append(("slur", role))
    have = list(arc_guess_ends(g))
    new = []
    for k_, role in ends:
        if any(h_[0] == k_ and h_[1] == role for h_ in have):
            have.remove(next(h_ for h_ in have if h_[0] == k_ and h_[1] == role))
            continue
        new.append({"role": role, "run": "found-%s-%s-%d" % (str(head.get("glyph") or "").replace("/", "."), k_, len(new)), "chosen": {"value": k_}})
    if not new:
        return g
    g = dict(g)
    g["also"] = list(g.get("also") or ()) + [{"stage": "ADJUDICATE", "rule": FOUND_HEAD_ARC_RULE, "quantity": Q.ARC_KIND, "arcs": new,
                                              "candidates": [{"value": "tie", "support": 1.0}, {"value": "slur", "support": 1.0}],
                                              "chosen": {"value": new[0]["chosen"]["value"]}}]
    if counters is not None:
        counters["arcs_at_a_found_head_written_blue"] = counters.get("arcs_at_a_found_head_written_blue", 0) + len(new)
    return g


def _found_head_stem_mates(rec: "Record") -> Dict[str, str]:
    """ROADMAP 2.603 r3: `{found head glyph: its read stem mate's glyph}` -- the heads found by the page's own picture that make a second with a
    READ head on the stem whose ink both touch, as ADJUDICATE filed them (`Q.PAGE_ARC_BINDING` detail `found_heads_withheld`,
    `ownership._found_heads_withheld_from_arcs`). Read once per record; empty with `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` off (no head is found)."""
    hit = _FOUND_STEM_MATES.get(id(rec))
    if hit is not None and hit[0] is rec:
        return hit[1]
    out: Dict[str, str] = {}
    for v in rec.verdicts_of(Q.PAGE_ARC_BINDING):
        if rec.verdict(Q.PAGE_ARC_BINDING, v["subject"]) is not v:
            continue
        for k, w in (((v.get("detail") or {}).get("found_heads_withheld") or {}).get("heads") or {}).items():
            if isinstance(w, dict) and w.get("mate"):
                out[str(k)] = str(w["mate"])
    _FOUND_STEM_MATES.clear()
    _FOUND_STEM_MATES[id(rec)] = (rec, out)
    return out


def _found_head_joins_its_stem_mate(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """ROADMAP 2.603 r3 (Litolff p10 Oboe bar 294: the found F, left of the stem, was its own event at beat 0 and the read G a second above it,
    right of the stem, was pushed to beat 2). THE RULE, as a musician says it: the two heads of a second on one stem stand on both sides of it
    and sound at one beat (page-facts: up-stem heads right, down-stem left; a second puts one head on the other side). A found head on a read
    head's stem (`FOUND_STEM_MATE`, by the stem's ink) takes that stem's beat -- it joins the event its mate stands in; never a beat of its own.
    NEVER: a found head with no read stem mate (moved nothing), a mate standing in no other event, an event holding a read head (the found head
    is then already in a chord). Each join is marked on the event (`found_head_joined_its_stem_mate`). Order kept."""
    where: Dict[str, int] = {}
    for i, ev in enumerate(events):
        for h in ev.get("noteheads") or ():
            if h.get("glyph"):
                where[str(h["glyph"])] = i
    moves: List[Tuple[int, int]] = []
    for i, ev in enumerate(events):
        heads = [h for h in (ev.get("noteheads") or ()) if isinstance(h, dict)]
        if ev.get("kind") != "chord" or not heads or not all(h.get(FOUND_STEM_MATE) for h in heads):
            continue
        targets = {where.get(str(h[FOUND_STEM_MATE])) for h in heads}
        if len(targets) != 1 or None in targets or i in targets:
            continue
        moves.append((i, targets.pop()))
    if not moves:
        return events
    gone = set()
    for i, j in moves:
        tgt = events[j]
        merged = group_chords_in_measure(list(tgt["noteheads"]) + list(events[i]["noteheads"]), chord_x_tolerance=1e9)
        if len(merged) != 1:
            continue
        merged[0]["x_position"] = tgt["x_position"]
        merged[0]["found_head_joined_its_stem_mate"] = True
        events[j] = merged[0]
        gone.add(i)
    return [e for k, e in enumerate(events) if k not in gone]


#: ROADMAP 2.625: on a written head of a one-stem second (`_stem_facts_of`), True where it is the lower head by the walk's steps.
INK_SECOND_LOWER = "ink_second_on_one_stem_lower"
#: ROADMAP 2.625: the event key of a chord made out of the two heads of a one-stem second (for counting).
INK_SECOND_JOINED = "ink_second_joined_at_one_stem"
_INK_SECONDS: Dict[int, Tuple[Any, Dict[str, Tuple[str, bool]]]] = {}


def _ink_seconds_of(rec: "Record") -> Dict[str, Tuple[str, bool]]:
    """ROADMAP 2.625: head box -> (the one-stem second's unit id, is it the lower head), for every box ADJUDICATE decided in such a unit
    (`Q.HALF_NOTE_HEAD_PLACE` detail `second_on_one_stem`, read and seen again alike, or held back only by an unbound accidental:
    `second_on_one_stem.unit_of`). Empty with the switch off (no such detail)."""
    hit = _INK_SECONDS.get(id(rec))
    if hit is not None and hit[0] is rec:
        return hit[1]
    out: Dict[str, Tuple[str, bool]] = {}
    from . import second_on_one_stem as _S1
    for v in rec.verdicts_of(Q.HALF_NOTE_HEAD_PLACE):
        if rec.verdict(Q.HALF_NOTE_HEAD_PLACE, v["subject"]) is not v:
            continue
        u = _S1.unit_of(v.get("outcome"), v.get("reason"), v.get("detail"))
        if u is not None:
            out[str(v["subject"])] = u
    _INK_SECONDS.clear()
    _INK_SECONDS[id(rec)] = (rec, out)
    return out


def _written_second_head_holds(rec: "Record", fates: Dict[str, str], sub: str, box: Sequence[float]) -> bool:
    """ROADMAP 2.625 r2 (`OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER`, LANDED ON 2026-12-23, default ON; 2.333's never "a second box on a head that IS written", by INK):
    `box` (a refused head box of `sub`'s own bar) holds the centre of exactly one head of a one-stem second as the walk read it along the
    stem's ink (`second_on_one_stem.boxes_on_its_heads`), and that head's own box is WRITTEN. False with the switch off (no unit)."""
    from . import second_on_one_stem as _S1
    if not _S1.enabled() or not hasattr(rec, "verdicts_of"):
        return False                    # the switch off, or a record that carries no verdicts (no unit was decided)
    seconds = _ink_seconds_of(rec)
    if not seconds:
        return False
    bar = str(sub).split("/")[1:5]
    for m in seconds:
        if fates.get(m) not in ("written", "written_relocated") or str(m).split("/")[1:5] != bar:
            continue
        v = rec.verdict(Q.HALF_NOTE_HEAD_PLACE, m)
        if v is None or v.get("value") is None:
            continue
        got = _S1.boxes_on_its_heads((v.get("detail") or {}).get("second_heads_ink"), {sub: tuple(box)})
        if sub in got and int(got[sub]) == int(v["value"]):
            return True
    return False


def _ink_second_id(e: Dict[str, Any]) -> Optional[str]:
    """ROADMAP 2.625: the one-stem second unit every head of this chord event belongs to, else None (none, or two units)."""
    from . import second_on_one_stem as _S1
    ids = {h.get(_S1.INK_SECOND) for h in (e.get("noteheads") or ()) if isinstance(h, dict)}
    return ids.pop() if len(ids) == 1 and None not in ids else None


def _join_ink_seconds(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """ROADMAP 2.625 (`OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER`, LANDED ON 2026-12-23, default ON), a STRING (or any not-wind) bar. THE RULE (Sean 2026-10-26: *"stem
    shares seconds which put note heads on both sides of the stem"*; OURS as a musician says it): the two heads of a second found along ONE
    stem's ink on opposite sides of it, the higher on the right, are one chord at that stem -- whatever their boxes' centres. Joined from
    the INK unit ADJUDICATE decided (`INK_SECOND` on each head), built by `group_chords_in_measure` itself from exactly those heads.
    NEVER a chord holding a head outside the unit; never where the heads' written values differ (no vote: left as two, counted); never a
    single head (nothing to join). Order kept."""
    from . import second_on_one_stem as _S1
    by: Dict[str, List[int]] = {}
    for i, e in enumerate(events):
        if e.get("kind") == "chord":
            uid = _ink_second_id(e)
            if uid is not None:
                by.setdefault(uid, []).append(i)
    if not any(len(v) >= 2 for v in by.values()):
        return events
    out = list(events)
    gone: Set[int] = set()
    for uid, idx in by.items():
        if len(idx) < 2:
            continue
        heads = [h for i in idx for h in out[i]["noteheads"]]
        if len({(h.get("duration_beats"), h.get("duration_type"), h.get("dots")) for h in heads}) != 1:
            for i in idx:
                out[i]["ink_second_values_differ"] = True
            continue
        merged = group_chords_in_measure(heads, chord_x_tolerance=1e9)
        if len(merged) != 1:
            continue
        merged[0][INK_SECOND_JOINED] = True
        out[idx[0]] = merged[0]
        gone |= set(idx[1:])
    return [e for k, e in enumerate(out) if k not in gone]


def _group_chords(detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """`voicing.group_chords_in_measure` on a bar's detections; with `OMR_ONE_CHORD_ONE_EVENT` (ROADMAP 2.300, default ON) the
    two heads of a second on one stem are one chord. ONE place, so `_events`, the 2.89 value refusal and the 2.90 divisi
    settle see the same events."""
    from . import one_chord
    if any(d.get("wind_split") for d in detections):
        # ROADMAP 2.519 (`OMR_WIND_NOTES_TOGETHER_ARE_VOICES`, a wind / brass bar `_tag_wind_voice_cells` marked): one head, one event; a negative
        # tolerance joins nothing, so heads at one beat are never one chord (`_wind_column_streams` parts them)
        return group_chords_in_measure(detections, chord_x_tolerance=-1.0, merge_seconds_on_one_stem=False, keep_stems_apart=False)
    events = group_chords_in_measure(detections, merge_seconds_on_one_stem=one_chord.enabled(), keep_stems_apart=one_chord.stems_apart_enabled())
    from . import second_on_one_stem as _S1
    if _S1.enabled():
        events = _join_ink_seconds(events)           # ROADMAP 2.625: by the stem's ink, before the box-geometry joins
    if second_touching_one_stem_one_beat_enabled():
        events = _join_seconds_touching_one_stem(events)
    if any(d.get(FOUND_STEM_MATE) for d in detections):
        events = _found_head_joins_its_stem_mate(events)          # ROADMAP 2.603 r3 (only with `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` on)
    return _order_string_stops(events)


#: ROADMAP 2.581 (flag `OMR_SECOND_TOUCHING_ONE_STEM_ONE_BEAT`, default ON, landed 2026-12-16).
SECOND_ONE_BEAT_ENV = "OMR_SECOND_TOUCHING_ONE_STEM_ONE_BEAT"
#: the detection key `_stem_facts_of` fills (flag on only): every stem id the stem reader found touching the head.
STEMS_TOUCHED = "stems_touched"
#: the event key of a chord this rule made out of two events (for counting).
SECOND_JOINED = "second_joined_at_one_stem"


def second_touching_one_stem_one_beat_enabled() -> bool:
    """ROADMAP 2.581, `OMR_SECOND_TOUCHING_ONE_STEM_ONE_BEAT`, default ON, landed 2026-12-16 (deny-list: disabled by 0/false/no/off/empty).

    THE RULE, as a musician says it: the two heads of a second that touch one stem sound at one beat -- whether they are one player's chord
    (the stem between them) or the two players a step apart, the upper head left of the column and the lower right of it (each with its own
    stem, both stems at the column). They are never written one after the other. CONVENTION (page-facts, Sean 2026-10-26 / 11-13 / 11-14: a
    second puts its heads on both sides of the stem; two heads on opposite sides with the higher on the LEFT are two voices sharing a column).
    The case: Brahms p1 Flutes bar 12, beats 2 and 2.5 (B natural over A flat, tied over the beat): each head touches both stems of the column,
    the stem reader narrows each to `two_stems`, no stem is decided, the export's x tolerance (0.6 of a head) leaves the two heads one head apart
    as two events, and a bar given back to one line writes them one after the other (two beats late for every later note).

    Where it acts: a bar written with heads grouped by x (not a wind bar parted into two lines, 2.519), on two neighbouring events of ONE head
    each, standing as the two heads of a second (`one_chord.is_second`), carrying the same written value, and touching a common stem by the
    stem reader (`Q.HEAD_STEM`, decided or narrowed). NEVER where the two heads touch no stem in common (two notes in sequence never share a
    stem), never where their values differ (no vote), never where both stem directions are decided and differ (the divisi rule owns that
    pair), never a head that already stands in a chord, never across a rest, never a third head. It moves no pitch and no value; it supplies
    nothing from the bar sum."""
    return os.environ.get(SECOND_ONE_BEAT_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _second_sharing_a_stem(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
    """`a` and `b` (neighbouring events) are the two heads of a second touching one stem (`second_touching_one_stem_one_beat_enabled`)."""
    if a.get("kind") != "chord" or b.get("kind") != "chord":
        return False
    ha, hb = a.get("noteheads") or [], b.get("noteheads") or []
    if len(ha) != 1 or len(hb) != 1:
        return False
    x, y = ha[0], hb[0]
    if (x.get("duration_beats"), x.get("duration_type"), x.get("dots")) != (y.get("duration_beats"), y.get("duration_type"), y.get("dots")):
        return False
    da, db = x.get("stem_direction"), y.get("stem_direction")
    if da and db and da != db:
        return False
    bx, by = x.get("bbox"), y.get("bbox")
    if not bx or not by or len(bx) < 4 or len(by) < 4 or not one_chord.is_second(tuple(bx[:4]), tuple(by[:4])):
        return False
    return bool(set(x.get(STEMS_TOUCHED) or ()) & set(y.get(STEMS_TOUCHED) or ()))


def _join_seconds_touching_one_stem(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """ROADMAP 2.581: neighbouring one-head events that are the two heads of a second touching one stem become ONE chord event, built by
    `group_chords_in_measure` itself from exactly those two heads (so ties, slurs, hairpins and marks ride up as on any chord). Order kept."""
    out = list(events)
    i = 0
    while i < len(out) - 1:
        a, b = out[i], out[i + 1]
        if _second_sharing_a_stem(a, b):
            merged = group_chords_in_measure(list(a["noteheads"]) + list(b["noteheads"]), chord_x_tolerance=1e9)
            if len(merged) == 1:
                merged[0][SECOND_JOINED] = True
                out[i:i + 2] = merged
        i += 1
    return out


#: ROADMAP 2.306 / 2.78: the GUESSED rule word of a string-stop head whose dot was not seen while a stem-mate's was.
STRING_STOP_DOT_RULE = "string_stop_dot_not_seen"


def _is_string_stop(heads: Sequence[Dict[str, Any]]) -> bool:
    """ROADMAP 2.306 / 2.78 (`OMR_STRING_STOPS_OWN_VALUE`): every head of this group stands on ONE stem that ADJUDICATE found on a STRING
    staff with each head's own length READ (`stem_value.STRING_STOP_REASON`, carried as `string_stop` by `_stem_facts_of`). Anything less --
    one head without it, two stems, the flag off -- is not: the group is held as 2.89 holds it."""
    from . import staff_family
    stems = {h.get("stem_id") for h in heads}
    if (len(heads) >= 2 and len(stems) == 1 and None not in stems and all(h.get("stem_chord_own_value") for h in heads)):
        return True         # ROADMAP 2.375 (`OMR_CHORD_BY_STEM_INK`): `_settle_by_stem` wrote this string stem's heads each with its own value
    if not staff_family.enabled() or len(heads) < 2:
        return False
    return len(stems) == 1 and None not in stems and all(isinstance(h.get("string_stop"), dict) for h in heads)


def _mark_string_stop_guesses(heads: Sequence[Dict[str, Any]]) -> None:
    """A string-stop head whose dot was not seen while a stem-mate's was is written GUESSED (blue), carrying its own (undotted) value and the
    dotted one as candidates (CLAUDE.md section 4; 2.78 tile 13: the dot reader can miss one of a stem's dots). Every other head is READ."""
    for h in heads:
        ss = h.get("string_stop") or {}
        if ss.get("status") != "dot_not_seen":
            continue
        cands = [dict(c, support=2.0 if i == 0 else 1.0) for i, c in enumerate(ss.get("candidates") or ()) if isinstance(c, dict)]
        _add_guess(h, {"stage": "ADJUDICATE", "rule": STRING_STOP_DOT_RULE, "quantity": Q.DURATION, "candidates": cands,
                       "chosen": {"beats": h.get("duration_beats"), "dots": h.get("dots")}}, "string_stop_dot")


def _order_string_stops(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """ROADMAP 2.306 / 2.78 (`OMR_STRING_STOPS_OWN_VALUE`). A string-stop chord whose heads carry different lengths is ONE `<chord>` whose
    notes each carry their own `<type>`, `<dot/>` and `<duration>` (`_measure_events_xml` already writes every head's own value). MusicXML
    advances the voice by the chord's FIRST note, so the LONGEST heads go first (lowest first among them, then the rest lowest first) and the
    event's own length (`_event_units`, the bar sum, LilyPond) is the longest: the chord holds until its longest note ends, the shorter notes
    stop early inside it (Sean's two chords: Beethoven 5 first violins bar 21, the half note fills the 2/4 bar; Brahms second violins about bar
    94, the dotted quarters end the 6/8 bar). Nothing is moved where the heads agree or the group is not a string stop."""
    for ev in events:
        heads = ev.get("noteheads") or []
        if ev.get("kind") != "chord" or not _is_string_stop(heads):
            continue
        if len({(h.get("duration_beats"), h.get("duration_type"), h.get("dots")) for h in heads}) < 2:
            continue
        top = max(float(h["duration_beats"]) for h in heads)
        longest = [h for h in heads if float(h["duration_beats"]) == top]
        ev["noteheads"] = longest + [h for h in heads if float(h["duration_beats"]) != top]
        lead = longest[0]
        ev["duration_beats"], ev["duration_type"], ev["dots"] = lead["duration_beats"], lead["duration_type"], lead.get("dots", 0)
        ev["string_stop_mixed"] = True
    return events


def _events(cell: Optional[Cell]) -> List[Dict[str, Any]]:
    if cell is None or not cell.detections:
        return []
    return _group_chords(cell.detections)


def _events_flag_on(cell: Optional[Cell]) -> List[Dict[str, Any]]:
    """`_events` as the flag groups them, whatever this bar's decline (ROADMAP 2.314 r4; a counter's question only)."""
    was = one_chord._BAR_DECLINES.get()
    one_chord.bar_declines(False)
    try:
        return _events(cell)
    finally:
        one_chord.bar_declines(was)


def _document_bar_offsets(
        parts: Sequence[Sequence[StaffRun]],
        held_runs: Sequence[StaffRun] = ()
) -> Tuple[Optional[Dict[Tuple[int, int], int]], Dict[str, Any]]:
    """Where in the DOCUMENT's bar sequence each printed system begins.

    ⚠️⚠️ A `<measure number=>` MUST NAME ONE INSTANT IN EVERY PART, AND UNTIL
    2026-09-14 IT DID NOT. `_part_xml` counted 1, 2, 3 … down each part from
    its own first bar, so a part whose staff is SUPPRESSED on a system — which
    a printed orchestral score does constantly — simply skipped those bars and
    every later number in that part was short by the skipped system's length.
    Measured on Litolff Beethoven 5 pp.1-4 (7 systems, 12 parts): eight parts
    hold 111 measures, three hold 93 (missing p3/s1's 18) and one holds 16, so
    page 4's first system opened at measure **64 or 82 depending on which part
    you read**. Verovio said `Mismatching measure number 87` out loud.

    The bar sequence is a fact about the DOCUMENT: systems are read in order,
    each contributes its own bars, and a system's offset is the sum of every
    system before it. A part that is tacet on a system writes no measures for
    it — that stretch of the number line is simply absent from that part — but
    the bars it does write are named by where they stand in the document.

    ⚠️ THIS WRITES NO MUSIC. It changes one attribute on `<measure>` and
    nothing else. Padding the tacet spans is a SEPARATE job and must stay
    separate: padding first would make the numbers line up while the wrong
    notes stayed put, and a graft counted as a note error ranks the work into
    the wrong module.

    **Where the offset comes from.** Only from the record. A system's bar
    count is the count its own staves agree on — the single value shared by
    every staff whose `measure_partition` DECIDED. An ABSTAINING staff is not
    a dissenting vote for zero; it says nothing and is not counted.

    ⚠️⚠️ **AND WHERE IT CANNOT BE DETERMINED, NOTHING IS FABRICATED.** Three
    conditions leave a document unnumberable, each reported by name:

      * `no_staff_decided_its_bar_count` — nothing on that system read a bar
        count, so its length is unknown. Taking it as zero would be a guess
        about a system the page certainly prints bars on.
      * `staves_disagree_about_the_bar_count` — two staves of one system read
        different lengths. A majority vote is available and is REFUSED: *"what
        is most LIKELY, given everything at once"* is INFER-stage work, and a
        wiring pass may connect a decision, never let one guess.
      * `a_part_holds_two_runs_on_one_system` — then two of its runs share an
        offset and would emit the same number twice inside one part. Reachable
        only through the slot join, where two staves could carry one slot.

    ⚠️ **The refusal is WHOLE-FILE, and that is the load-bearing choice.** A
    file numbered document-wide up to the bad system and part-wise after it is
    a file in which `<measure number=N>` means two different things with
    nothing saying where the boundary lies — *"cannot tell"* converted into a
    definite answer by the shape of the output, which is the thing the refusal
    exists to prevent. Refusing returns the exporter to EXACTLY its previous
    behaviour, so this change can never leave a file worse numbered than the
    one it replaces; what it can do is leave it unimproved, out loud.

    Returns `(offsets, report)` — `offsets` is `{(page, system): bars standing
    before it}` or None when refused, and `report` is what coverage says.
    """
    # ⚠️ TALLIED OVER `parts`, NOT OVER `runs`. A run belongs to exactly one
    # part, so this cannot double-count — and it is `parts` that gets
    # numbered, so a run the join left out of every part is also out of the
    # file and has no business setting the number line.
    votes: Dict[Tuple[int, int], "collections.Counter[int]"] = {}
    collisions: List[str] = []
    for part in parts:
        seen: "collections.Counter[Tuple[int, int]]" = collections.Counter()
        for run in part:
            key = (run.page, run.system)
            seen[key] += 1
            tally = votes.setdefault(key, collections.Counter())
            if run.n_measures_decided:
                tally[int(run.n_measures)] += 1
        for key, n in sorted(seen.items()):
            if n > 1:
                collisions.append(f"{key[0]}/{key[1]}")
    # ROADMAP 2.527: a system the join held out WHOLE is still in the file (its bars unread in every part), so its held staves vote
    # its length -- only where no part holds a run there (empty with the flag off).
    covered = set(votes)
    for run in held_runs:
        key = (run.page, run.system)
        if key in covered:
            continue
        tally = votes.setdefault(key, collections.Counter())
        if run.n_measures_decided:
            tally[int(run.n_measures)] += 1

    rows: List[Dict[str, Any]] = []
    undetermined: List[Dict[str, Any]] = []
    offsets: Dict[Tuple[int, int], int] = {}
    offset = 0
    determined = True
    for key in sorted(votes):
        tally = votes[key]
        bars = next(iter(tally)) if len(tally) == 1 else None
        rows.append({
            "system": f"{key[0]}/{key[1]}",
            # ⚠️ THE INT KEY BESIDE THE DISPLAY STRING, and it is here so that
            # the ONE tally above serves both consumers. The tacet padding
            # needs each system's own bar count — `spans` in `to_musicxml` is
            # built from these rows — and re-tallying it would give this file
            # two copies of a number it counts once, which is the drift shape
            # `_document_bar_offsets`' own docstring exists to prevent.
            "page": key[0],
            "system_index": key[1],
            "bars": bars,
            "staves_deciding": sum(tally.values()),
            "readings": sorted(tally),
            "offset": offset if (bars is not None and determined) else None})
        if bars is None:
            determined = False
            undetermined.append({
                "system": f"{key[0]}/{key[1]}",
                "reason": ("no_staff_decided_its_bar_count" if not tally
                           else "staves_disagree_about_the_bar_count"),
                "readings": sorted(tally)})
            continue
        if determined:
            offsets[key] = offset
        offset += bars

    report: Dict[str, Any] = {
        "systems": rows,
        "document_bars": offset if (determined and not collisions) else None,
    }
    if collisions:
        report["scheme"] = "per_part"
        report["refused"] = "a_part_holds_two_runs_on_one_system"
        report["colliding_systems"] = sorted(set(collisions))
        return None, report
    if not determined:
        report["scheme"] = "per_part"
        report["refused"] = "a_system_bar_count_could_not_be_determined"
        report["undetermined_systems"] = undetermined
        return None, report
    report["scheme"] = "document"
    return offsets, report


class _EndingPlan:
    """ROADMAP 2.85. The 1st/2nd endings and repeat barlines the record
    DECIDED, and what they do to the bar numbers.

    ⚠️ THE PRINT'S NUMBERING, Sean 2026-10-11: *"the 2nd ending reuses the
    1st ending's bar numbers"* -- confirmed on Breitkopf 317803 (188 + 1 + 5
    second-ending bars = 194, read off the print's own numerals, DECISIONS
    2026-10-10). So every bar from the 2nd ending's first bar on is numbered
    `k` lower than a straight count, `k` being the 1st ending's length, and
    every later system inherits the rewind.

    ⚠️⚠️ THE REFERENCE ENCODING DISAGREES: the gradus MusicXML of Brahms 1 i
    counts straight through (its 2nd ending is `<measure number="191">`). We
    follow the print, as ruled; a consumer pairing bars BY NUMBER against
    that encoding sees the shift after 190.

    ⚠️ IT WRITES NO MUSIC. It renames bars and adds `<barline>` marks; the
    notehead accounting equality is untouched.

    `rewind(key, i)` is the bars to subtract at system `key`, cell `i`. Inert
    (0) where nothing was decided, and where the document numbering itself
    was refused (`active=False`) -- a rewind on a per-part count would mean
    a different thing in every part. The `<barline>` marks are written
    either way: they say what the page prints, not where a bar stands.
    """

    def __init__(self) -> None:
        self.active = False
        self._before: Dict[Tuple[int, int], int] = {}
        self._within: Dict[Tuple[int, int], Tuple[int, int]] = {}
        self._left: Dict[Tuple[int, int, int], List[str]] = {}
        self._right: Dict[Tuple[int, int, int], List[str]] = {}
        self._style_left: set = set()
        self._style_right: set = set()
        self.report: Dict[str, Any] = {"endings": [], "repeats": [],
                                       "rewound_bars": 0}

    def rewind(self, key: Tuple[int, int], i: int) -> int:
        if not self.active:
            return 0
        n = self._before.get(key, 0)
        w = self._within.get(key)
        if w is not None and i >= w[0]:
            n += w[1]
        return n

    def number(self, key: Tuple[int, int], i: int, base: int) -> int:
        return base + i + 1 - self.rewind(key, i)

    def barlines(self, key: Tuple[int, int], i: int,
                 indent: str = "      ") -> Tuple[List[str], List[str]]:
        """`(left barline lines, right barline lines)` for one bar."""
        k = (key[0], key[1], i)
        out = []
        for loc, items, styled, style in (
                ("left", self._left.get(k), k in self._style_left,
                 "heavy-light"),
                ("right", self._right.get(k), k in self._style_right,
                 "light-heavy")):
            if not items and not styled:
                out.append([])
                continue
            block = [f'{indent}<barline location="{loc}">']
            if styled:
                block.append(f"{indent}  <bar-style>{style}</bar-style>")
            # MusicXML orders a barline's children: bar-style, ..., ending,
            # repeat -- `items` is built in that order by `_ending_plan`.
            block.extend(f"{indent}  {x}" for x in (items or ()))
            block.append(f"{indent}</barline>")
            out.append(block)
        return out[0], out[1]


def _ending_plan(rec: "Record", numbering: Dict[str, Any]) -> _EndingPlan:
    """ROADMAP 2.85. Read `Q.ENDINGS` / `Q.REPEAT_BARLINE` per system, in the
    document's own system order (`numbering["systems"]`, never re-derived).
    Reads DECIDED verdicts only: an abstained ending leaves the bars counted
    straight through, and `report["endings"]` lists only what was applied."""
    plan = _EndingPlan()
    plan.active = numbering.get("scheme") == "document"
    plan.report["renumbered"] = plan.active
    cumulative = 0
    for r in numbering.get("systems", ()):
        key = (r["page"], r["system_index"])
        sub_key = f"system/{key[0]}/{key[1]}"
        plan._before[key] = cumulative
        rv = rec.verdict(Q.REPEAT_BARLINE, sub_key)
        if rv and rv.get("outcome") == "decided":
            for rep_ in rv.get("value") or ():
                cell = int(rep_["cell"])
                if rep_.get("direction") == "backward":
                    plan._style_right.add((key[0], key[1], cell))
                else:
                    plan._style_left.add((key[0], key[1], cell))
                plan.report["repeats"].append(
                    {"system": r["system"], "cell": cell,
                     "direction": rep_.get("direction")})
        ev_ = rec.verdict(Q.ENDINGS, sub_key)
        if not (ev_ and ev_.get("outcome") == "decided"):
            continue
        endings = list(ev_.get("value") or ())
        for e in endings:
            n = int(e["number"])
            a, b = int(e["first_cell"]), int(e["last_cell"])
            plan._left.setdefault((key[0], key[1], a), []).append(
                f'<ending number="{n}" type="start"/>')
            stop = "stop" if e.get("closed") else "discontinue"
            plan._right.setdefault((key[0], key[1], b), []).append(
                f'<ending number="{n}" type="{stop}"/>')
        e1 = next(e for e in endings if int(e["number"]) == 1)
        e2 = next(e for e in endings if int(e["number"]) == 2)
        k = int(e1["last_cell"]) - int(e1["first_cell"]) + 1
        plan._within[key] = (int(e2["first_cell"]), k)
        cumulative += k
        plan.report["endings"].append({
            "system": r["system"],
            "first": [int(e1["first_cell"]), int(e1["last_cell"])],
            "second": [int(e2["first_cell"]), int(e2["last_cell"])],
            "rewind": k})
    # a repeat follows the ending inside one `<barline>` (child order)
    for k in plan._style_right:
        plan._right.setdefault(k, []).append('<repeat direction="backward"/>')
    for k in plan._style_left:
        plan._left.setdefault(k, []).append('<repeat direction="forward"/>')
    plan.report["rewound_bars"] = cumulative if plan.active else 0
    return plan


def _spans_from_numbering(
        numbering: Dict[str, Any]) -> List[Tuple[Tuple[int, int], int]]:
    """The document's systems in order, each with its own bar count.

    ⚠️⚠️ ONE PROJECTION, TWO CALLERS, AND THAT IS THE POINT. `to_musicxml`
    pads tacet spans with it, and `benchmarks/omr-cleanup-count-2026-09/
    export_arm.py` must name the SAME bars or the system map sends a human to
    the wrong music -- the one failure that map exists to prevent. Held twice
    it would drift, which is the `works.json` arity shape and the
    `_segment_from_change` lesson: a projection with two hand-written copies
    is a defect waiting for one of them to be edited.

    ⚠️ Read off `numbering["systems"]`, never re-counted, so a padded span and
    the number written on it answer to the same tally.
    """
    return [((r["page"], r["system_index"]), int(r["bars"]))
            for r in numbering["systems"] if r["bars"] is not None]


def _printed_bar_number_check(rec: "Record",
                              numbering: Dict[str, Any],
                              plan: Optional[_EndingPlan] = None
                              ) -> Dict[str, Any]:
    """ROADMAP 2.13. Per system: the ADJUDICATED printed bar number against
    the file's own cumulative count at that system's first bar -- the
    numeral's second witness.

    ⚠️ A REPORT, HUNG BESIDE THE NUMBERING IT CHECKS, exactly the way
    `_tacet_report` hangs beside the padding it checks. The comparison
    FOLLOWS from two facts already on the record (the adjudicated numeral,
    the counted offset) rather than choosing between them, which is why it
    lives here and not as a third ADJUDICATE decision: `adjudicate_
    printed_bar_number` only interprets the numeral GATHER read, because the
    document-wide count it is compared against does not exist until the
    parts are joined, here, at EXPORT.

    ⚠️⚠️ IT NEVER RENUMBERS OR INSERTS A BAR, AND NEVER OVERWRITES `numbering`
    ITSELF. This is additive reporting only -- CLAUDE.md rule 8, a fallback
    (or, here, a disagreement) must never be converted into an answer the
    file acts on.

    Three states per system, and every system in `numbering["systems"]` gets
    exactly one of them:

      * `"agree"` -- the numeral read equals `offset + 1` (this system's
        first bar's 1-based position in the document).
      * `"disagree"` -- it read a DIFFERENT number, `delta` signed.
      * `"abstained"` -- no numeral was decided for this system (GATHER found
        nothing, ADJUDICATE could not parse it, or the document-wide offset
        itself is undetermined) -- `reason` says which.
    """
    rows: List[Dict[str, Any]] = []
    n_agree = n_disagree = n_abstain = 0
    # ⚠️ THE REFUSAL IS WHOLE-FILE HERE TOO, for the reason
    # `_document_bar_offsets`'s own docstring gives its own refusal: a
    # partial comparison -- real offsets before the system that broke
    # numbering, `None` after -- would let some rows of one report answer to
    # a document-wide count that the exporter itself declined to write.
    doc_wide = numbering.get("scheme") == "document"
    for r in numbering.get("systems", ()):
        sub_key = f"system/{r['page']}/{r['system_index']}"
        v = rec.verdict(Q.PRINTED_BAR_NUMBER, sub_key)
        if v is None or v.get("outcome") != "decided":
            n_abstain += 1
            rows.append({
                "system": r["system"], "printed": None, "file_number": None,
                "state": "abstained",
                "reason": (v or {}).get("reason") if v else "no_verdict"})
            continue
        printed = int(v["value"])
        if not doc_wide or r.get("offset") is None:
            # The document-wide count is itself undetermined (or refused)
            # for this system -- nothing to compare the reading against,
            # and turning that into an answer either way is exactly what
            # CLAUDE.md rule 8 forbids.
            n_abstain += 1
            rows.append({
                "system": r["system"], "printed": printed,
                "file_number": None, "state": "abstained",
                "reason": "document_numbering_undetermined"})
            continue
        # ROADMAP 2.85: the number the FILE writes on this system's first
        # bar, after any 1st-ending rewind before it.
        file_number = int(r["offset"]) + 1 - (
            plan.rewind((r["page"], r["system_index"]), 0) if plan else 0)
        delta = printed - file_number
        if delta == 0:
            n_agree += 1
            rows.append({"system": r["system"], "printed": printed,
                        "file_number": file_number, "state": "agree"})
        else:
            n_disagree += 1
            rows.append({"system": r["system"], "printed": printed,
                        "file_number": file_number, "state": "disagree",
                        "delta": delta})
    return {"systems": rows, "agree": n_agree, "disagree": n_disagree,
            "abstained": n_abstain}


def _tacet_walk(
        part: Sequence[StaffRun],
        offsets: Optional[Dict[Tuple[int, int], int]],
        spans: Optional[Sequence[Tuple[Tuple[int, int], int]]],
) -> List[Tuple[Tuple[int, int], Optional[StaffRun], int]]:
    """This part's systems in DOCUMENT order, with a hole where it is tacet.

    `[(system key, the part's run there or None, that system's bar count)]`.

    ⚠️ WITHOUT THE NUMBER LINE THERE IS NO WALK, and the `None` guard is that
    statement rather than defensiveness. A tacet span has to be written at a
    definite place in the document's bar sequence; when `_document_bar_offsets`
    REFUSED there is no such sequence, and padding anyway would put invented
    bars at numbers chosen by this function — *"cannot tell"* converted into a
    definite answer by a second route. So the walk falls back to the part's own
    runs, which is exactly the file this exporter writes today.
    """
    if offsets is None or spans is None:
        return [((r.page, r.system), r, r.n_measures) for r in part]
    by_system: Dict[Tuple[int, int], StaffRun] = {
        (r.page, r.system): r for r in part}
    return [(key, by_system.get(key), bars) for key, bars in spans]


def _tacet_report(parts: Sequence[Sequence[StaffRun]],
                  offsets: Optional[Dict[Tuple[int, int], int]],
                  spans: Optional[Sequence[Tuple[Tuple[int, int], int]]],
                  counters: Dict[str, int],
                  held_by_part: Optional[Dict[int, set]] = None) -> Dict[str, Any]:
    """What the padding reached, what it wrote, and what it refused.

    ⚠️ IT IS A PARTITION AND IT IS ASSERTED, not three numbers side by side:
    every tacet bar the document holds is padded, refused for want of a meter,
    or refused for want of a number, and `balanced` says whether they sum. The
    controls in this file that were allowed to be inequalities are the ones
    that hid ten hairpins and 595 notes.
    """
    total = 0
    rows: List[Dict[str, Any]] = []
    if spans is not None:
        for pi, part in enumerate(parts):
            here = {(r.page, r.system) for r in part}
            here |= (held_by_part or {}).get(pi, set())        # ROADMAP 2.527: a held-out system is unread, not tacet
            missing = [(k, n) for k, n in spans if k not in here]
            total += sum(n for _k, n in missing)
            if missing:
                rows.append({
                    "part": f"P{pi + 1}",
                    "systems": [f"{k[0]}/{k[1]}" for k, _n in missing],
                    "bars": sum(n for _k, n in missing)})
    padded = int(counters.get("tacet_bars_padded", 0))
    no_meter = int(counters.get("tacet_bars_not_padded_without_meter", 0))
    no_number = int(counters.get("tacet_bars_not_padded_without_a_number", 0))
    unread_unsized = int(counters.get("tacet_bars_unread_without_meter", 0))      # ROADMAP 2.551 (0 with the flag turned off)
    out: Dict[str, Any] = {
        "tacet_bar_total": total,
        "parts_tacet_somewhere": len(rows),
        "bars_padded": padded,
        "bars_not_padded_without_meter": no_meter,
        "bars_not_padded_without_a_number": no_number,
        "balanced": padded + no_meter + no_number + unread_unsized == total,
        "spans": rows,
    }
    if unread_unsized:
        out["bars_unread_without_meter"] = unread_unsized
    if offsets is None:
        # ⚠️ NOT A ZERO. With no number line nothing was even LOOKED at, and
        # the two must not read alike.
        out["refused"] = "the_document_bar_sequence_was_refused"
        out["tacet_bar_total"] = None
        out["balanced"] = None
    return out


def _pad_tacet_span(lines: List[str], sys_key: Tuple[int, int], sys_bars: int,
                    offsets: Dict[Tuple[int, int], int],
                    meters: Dict[Tuple[int, int], Any],
                    divisions: int, counters: Dict[str, int],
                    first: bool,
                    plan: Optional["_EndingPlan"] = None,
                    unsized_unread: Optional[Tuple[Optional[Dict[str, Any]]]] = None
                    ) -> Tuple[bool, Optional[Dict[str, Any]]]:
    """The bars of one system this part does not print.

    ROADMAP 2.551 (`unsized_unread`, given unless `OMR_HELD_OUT_IS_MARKED` is turned off: a 1-tuple holding the meter in force in the file):
    a tacet bar whose length we never read is no longer left out of the part (the part came out shorter than the movement, and every
    later bar of it stood in the wrong place to a reader counting bars): it is written UNREAD (red, `_marked_empty_measure`, sized
    by the meter in force as the eventless branch sizes an unread bar, `measure="yes"` withheld) -- never a whole rest at a length
    nobody read. Counted `tacet_bars_unread_without_meter`.

    Returns `(the new first, the meter this span DECLARED into the file)`.

    ⚠️⚠️ THE SECOND RETURN IS ROADMAP 2.8 AND IT IS NOT BOOKKEEPING. A LEADING
    pad emits the only `<attributes>` block this part may ever carry, so the
    meter IN FORCE for every later bar of the part can have been declared
    HERE — and 2.8 judges a bar against the meter a reader of the FILE sees,
    not against the one the record happened to file on that bar's own system.
    Without this, a part tacet on the document's first system would have its
    later bars judged unassessable while the file was quietly asserting a
    length for every one of them.

    ⚠️ ONE BAR AT A TIME, AND THE METER IS ASKED PER BAR, because a system can
    print a meter CHANGE part-way through (`Q.METER`'s `segments`). A span that
    took one meter for the whole system would be the same fault
    `_part_xml` carried for a year, reintroduced in a new branch.

    ⚠️ `prev` IS DELIBERATELY NOT TOUCHED, and that is what makes the change
    checkable. A padded bar states no clef and no key — this part is not
    printed here, so we have neither — so leaving the attribute state alone
    means the next REAL run emits exactly the attributes it emits today, and
    the file is byte-identical outside the inserted `<measure>` blocks. A
    control that strong is worth more than a tidier-looking attribute stream.

    ⚠️ THE ONE EXCEPTION IS `divisions`, WHICH IS A FACT ABOUT THE FILE AND NOT
    ABOUT THE STAFF. A part tacet on the document's FIRST system would
    otherwise open with a measure carrying no `<attributes>` at all, so a
    LEADING pad emits the divisions block (and the meter it just proved it
    knows) and hands `first=False` on. `prev` still holds its sentinels, so the
    first real run's `changed` test fires and its clef and key are written as
    usual.
    """
    base = offsets.get(sys_key)
    sys_meter = meters.get(sys_key)
    plan = plan or _EndingPlan()
    declared: Optional[Dict[str, Any]] = None
    if base is None:
        # Unreachable while `offsets` and `spans` come from one tally, and a
        # refusal rather than a fabricated number if that ever stops being so.
        counters["tacet_bars_not_padded_without_a_number"] += sys_bars
        return first, None
    for i in range(sys_bars):
        meter = _meter_dict(meter_at(sys_meter, i))
        if meter is None and unsized_unread is not None:
            # ROADMAP 2.551: the bar stands in the part, marked unread; its length is not asserted
            lines.append(f'    <measure number="{plan.number(sys_key, i, base)}">')
            if first:
                lines.append(_legacy._mxl_attributes_block(
                    None, None, None, divisions, "      ", include_divisions=True))
                first = False
            _left, _right = plan.barlines(sys_key, i)
            lines.extend(_left)
            _b0 = len(lines)
            lines.extend(_marked_empty_measure(UNREAD_BAR_MARK_REASON_UNREAD, unsized_unread[0] or declared, divisions, None,
                                               "      ", counters=counters))
            lines.extend(_right)
            if _FILED is not None:
                _FILED.bar_outside("_pad_tacet_span", sys_key[0], sys_key[1], "a bar marked unread (red): the part is not printed here and no meter is read", lines, _b0)
            lines.append("    </measure>")
            counters["tacet_bars_unread_without_meter"] += 1
            continue
        if meter is None:
            # ⚠️⚠️ THE REFUSAL, AND IT IS THE POINT OF THE WHOLE FUNCTION.
            # `_mxl_measure_rest(None)` returns 4.0 quarters — a whole rest —
            # and on this document's 2/4 that is twice the bar. An eventless
            # bar of a PRESENT part has to be written somehow and takes that
            # fallback with `measure="yes"` withheld; a tacet bar does not
            # have to be written at all, so inventing one at a length nobody
            # read buys alignment with fiction. Counted, and visible in
            # `report["tacet_padding"]`.
            counters["tacet_bars_not_padded_without_meter"] += 1
            continue
        lines.append(f'    <measure number="{plan.number(sys_key, i, base)}">')
        if first:
            lines.append(_legacy._mxl_attributes_block(
                None, None, meter, divisions, "      ",
                include_divisions=True))
            first = False
            declared = meter
        # ROADMAP 2.85: a tacet part still carries the endings and repeats --
        # they are the DOCUMENT's form, printed over every part.
        _left, _right = plan.barlines(sys_key, i)
        lines.extend(_left)
        # ⚠️ NO DIRECTIONS AND NO WEDGES, unlike the eventless branch. Those
        # come off THIS STAFF's cells and a tacet part has no staff here; a
        # mark printed in the gap belongs to whichever staff `glyph_owner`
        # gave it, which is never this one.
        _b0 = len(lines)
        lines.extend(_legacy._mxl_empty_measure(
            meter, divisions, None, "      "))
        lines.extend(_right)
        if _FILED is not None:
            _FILED.bar_outside("_pad_tacet_span", sys_key[0], sys_key[1], "a whole-bar rest: the part is not printed on this system", lines, _b0)
        lines.append("    </measure>")
        counters["tacet_bars_padded"] += 1
    return first, declared


def _held_out_span(lines: List[str], sys_key: Tuple[int, int], sys_bars: int,
                   offsets: Dict[Tuple[int, int], int],
                   meters: Dict[Tuple[int, int], Any],
                   in_force: Optional[Dict[str, Any]],
                   divisions: int, counters: Dict[str, int], first: bool,
                   plan: Optional["_EndingPlan"] = None
                   ) -> Tuple[bool, Optional[Dict[str, Any]]]:
    """ROADMAP 2.527: the bars of a system where the first-lineup join HELD this part's staff out. The page prints them for this part
    and we could not say which printed staff is this part's, so each is written as an UNREAD bar (red, `_marked_empty_measure`, as an
    eventless bar we read nothing in is) -- never as a tacet rest, which would assert silence. Sized as the eventless branch sizes an
    unread bar: the system's own meter, else the meter in force in the file (`in_force`), else no `measure="yes"`. Counted
    `bars_unread_held_out_system`. Returns `(the new first, the meter this span DECLARED)`, as `_pad_tacet_span` does."""
    base = offsets.get(sys_key)
    sys_meter = meters.get(sys_key)
    plan = plan or _EndingPlan()
    declared: Optional[Dict[str, Any]] = None
    if base is None:
        counters["bars_unread_held_out_system_without_a_number"] += sys_bars
        return first, None
    for i in range(sys_bars):
        meter = _meter_dict(meter_at(sys_meter, i))
        lines.append(f'    <measure number="{plan.number(sys_key, i, base)}">')
        if first:
            lines.append(_legacy._mxl_attributes_block(
                None, None, meter, divisions, "      ", include_divisions=True))
            first = False
            declared = meter
        _left, _right = plan.barlines(sys_key, i)
        lines.extend(_left)
        _b0 = len(lines)
        lines.extend(_marked_empty_measure(UNREAD_BAR_MARK_REASON_UNREAD, meter or in_force or declared, divisions, None,
                                           "      ", counters=counters))
        lines.extend(_right)
        if _FILED is not None:
            _FILED.bar_outside("_held_out_span", sys_key[0], sys_key[1], "a bar marked unread (red): this part's staff on the system was held out", lines, _b0)
        lines.append("    </measure>")
        counters["bars_unread_held_out_system"] += 1
    return first, declared


def _reinstated_ledger(reinstated: Dict[str, Dict[str, int]]
                       ) -> Dict[str, Any]:
    """ROADMAP 2.122. Refused boxes that were READ AS A REST anyway.

    `refused_then_read_as_rest[reason]` = boxes the record refused as
    `reason` and ADJUDICATE then read as an eighth rest; `placed_as_rest` =
    those that reached a cell; `dropped_after` ("refusal -> reason") = those
    a later reason dropped (they are in `notes_not_written` under THAT
    reason). The record's count of a refusal = `notes_not_written[reason]` +
    `refused_then_read_as_rest[reason]`.
    """
    seen = dict(reinstated.get("seen", {}))
    after = dict(reinstated.get("dropped_after", {}))
    placed = dict(seen)
    for k, n in after.items():
        placed[k.split(" -> ", 1)[0]] -= n
    return {"refused_then_read_as_rest": seen,
            "placed_as_rest": {k: v for k, v in placed.items() if v},
            "dropped_after": after,
            "total": sum(seen.values())}


def _bar_ids(run: "StaffRun", cell: int, ordinal: int) -> Dict[str, Any]:
    """ROADMAP 2.123. The UNIQUE name of one bar of one part: `bar_key` is
    CLAUDE.md §5's (page, system, cell) -- a cell index restarts per system --
    and `ordinal` its place among the part's `<measure>` elements in the file
    (what a reader of the MusicXML can count). The printed bar number is a
    label and is NOT unique: a first and second ending print the same ones."""
    return {"bar_key": "%s/%s/%s" % (run.page, run.system, cell),
            "ordinal": ordinal}


def _part_xml(rec: Record, part: Sequence[StaffRun], pid: str,
              divisions: int, counters: Dict[str, int],
              offsets: Optional[Dict[Tuple[int, int], int]] = None,
              spans: Optional[Sequence[Tuple[Tuple[int, int], int]]] = None,
              meters: Optional[Dict[Tuple[int, int], Any]] = None,
              drops: Optional[Any] = None,
              held_bars: Optional[List[Dict[str, Any]]] = None,
              marks: Optional[Dict[str, int]] = None,
              marked_bars: Optional[List[Dict[str, Any]]] = None,
              plan: Optional["_EndingPlan"] = None,
              partial_bars: Optional[List[Dict[str, Any]]] = None,
              unread_bars: Optional[List[Dict[str, Any]]] = None,
              doubled_held_bars: Optional[List[Dict[str, Any]]] = None,
              red_bars: Optional[List[Dict[str, Any]]] = None,
              dropped_head_bars: Optional[List[Dict[str, Any]]] = None,
              held_systems: Optional[set] = None
              ) -> str:
    """One `<part>`: every measure of every system this part appears on.

    ⚠️ ROADMAP 2.123. EVERY BAR LIST THIS FUNCTION FILLS (`held_bars`,
    `marked_bars`, `partial_bars`, and `unread_bars`: the bars we read
    NOTHING in) NAMES ITS BAR BY `bar_key` -- `page/system/cell`, CLAUDE.md
    §5 -- AND `ordinal` (this bar's place among the part's `<measure>`
    elements in the file), NEVER BY THE PRINTED NUMBER ALONE. `measure` is
    that printed number, kept as a LABEL: Brahms 1 prints bars 189-190 twice
    (1st and 2nd endings), so on the 14 parts two bars share each number and
    a list keyed by `(part, measure)` cannot say which copy it means.

    ⚠️ `partial_bars` IS ROADMAP 2.117: one entry per bar `_bar_holds_out`
    refused while `OMR_PARTIAL_BARS` is `measure` or `on`, saying whether it
    was kept in part (`status: "partial"`) or stays held (`status: "held"`,
    with the reason). In `measure` mode the file is written exactly as OFF.

    ⚠️ `marked_bars` IS ROADMAP 2.4c, THE SAME SHAPE AS `held_bars` ONE
    PARAGRAPH DOWN AND A SEPARATE LIST ON PURPOSE. A bar can be held out for
    two different reasons (its durations do not sum to the meter, or it
    carries an unread mark) and a reader asking "which kind is this bar"
    must be able to tell -- folding the two lists together would make that
    a re-derivation rather than a read. `marks` (the family accounting) IS
    shared with roadmap 2.8's own counter: see `_MARK_REFUSAL`'s own comment
    at the render site for why that is a stated scope limit, not an
    oversight.

    ⚠️⚠️ MANAGER REVIEW 2026-09-28: `marked_bars` HOLDS EVERY BAR THE
    DECISION FIRED ON, NOT ONLY THE ONES ACTUALLY EMPTIED. See
    `UNREAD_MARK_HOLDS_OUT`'s own comment -- each entry carries `held_out`
    so `to_musicxml` can report the whole population (`report[
    "possibly_unread_mark"]`) and the held-out subset (`report[
    "bars_held_out_unread_mark"]`) from the one list.

    ⚠️⚠️ `drops` AND `held_bars` ARE ROADMAP 2.8, AND `drops` IS NOT OPTIONAL
    IN PRACTICE. It is `_place_notes._drop`'s discipline reaching the render:
    one callable that counts a refused note BY REASON and BY SYSTEM at once,
    so a refusal cannot reach one counter and miss the other — the equality
    `build` asserts, and `to_musicxml` re-asserts after this function has run.
    A caller passing None gets the hold-out WITHOUT the accounting, which is
    only ever right for a test that is not reading the balance; the default is
    None so the three test modules that call `_part_xml` positionally keep
    working, not because counting is discretionary.

    ⚠️ `offsets` is `_document_bar_offsets`'s answer: with it, a measure is
    named by its place in the DOCUMENT's bar sequence, so one number means one
    instant in every part. Without it — the refusal — the count runs down the
    part from 1, which is this exporter's own previous behaviour and is
    demonstrably wrong across parts; the coverage report says which happened
    and why, because a number that means two different things in two files
    must never be silent about which one it is.

    ⚠️⚠️ `spans` AND `meters` ARE THE TACET PADDING, AND IT WRITES SILENCE
    ONLY WHERE IT KNOWS HOW LONG THE SILENCE IS. A printed orchestral score
    suppresses a tacet staff, so a part absent from a system held no measures
    for it at all and came out SHORT — 93 against 111 on Litolff Beethoven 5
    pp.1-4, and one part that simply stopped after bar 16. With the number
    line settled those bars have a definite place, so they can be written as
    full-measure rests: the instrument really is silent there, which is what
    suppression MEANS, and this is the one padding case where the rest is
    musically right rather than a stand-in for ink we failed to read.

    ⚠️ ITS LENGTH IS A DIFFERENT QUESTION, AND IT IS REFUSED RATHER THAN
    GUESSED. A MusicXML rest must carry a `<duration>`, and
    `_measure_rest_beats` falls back to 4.0 for an unknown meter — so padding
    a 2/4 bar with no meter read writes a rest twice too long, *"cannot tell"*
    converted into a definite answer. Nothing forces these bars to exist: they
    are ours to invent or not. So a tacet bar whose system has no meter is
    NOT WRITTEN and is COUNTED (`tacet_bars_not_padded_without_meter`), and
    the lever on that count is the meter — `OMR_METER_CARRY` — not this rule.

    ⚠️ AND THIS IS *NOT* THE EVENTLESS-BAR BRANCH BELOW, THOUGH BOTH EMIT A
    RESTING BAR. That one is a bar THE PAGE PRINTS for this staff and we read
    nothing in; this one is a bar the page prints for this part not at all.
    The repairs differ — one is a reading gap, the other a join fact — so the
    counters are separate, and `empty_bars_padded` must never absorb a padded
    tacet bar.
    """
    lines = [f'  <part id="{pid}">']
    partial_mode = partial_bars_mode()
    _dh_mode = dropped_head_marks_mode()          # ROADMAP 2.333, read once per part
    plan = plan or _EndingPlan()
    number = 0
    prev = {"clef": object(), "key": object(), "time": object()}
    first = True
    # ⚠️⚠️ ROADMAP 2.8: THE METER A READER OF THIS FILE SEES, which is NOT
    # always the one `Q.METER` filed on this bar's own system. `<time>` is
    # written only where it CHANGES, so once a part has declared one it stays
    # in force for every later bar until another is written — a bar whose own
    # system never settled a meter is, to music21 or to Verovio, in the last
    # meter this part declared. Judging such a bar as UNASSESSABLE would let
    # the file assert a length for it that nothing ever checked: on Breitkopf
    # Brahms 1 that is 3,826 of 5,803 bars with events, and the independent
    # control found 3,132 of them not adding up while the exporter believed
    # it had assessed nothing. So the hold-out reads what the FILE claims.
    #
    # ⚠️ None until the part declares its first `<time>`, and then a bar
    # really is unassessable — there is no claim to hold it to.
    in_force: Optional[Dict[str, Any]] = None
    emitted = 0                      # `<measure>` elements so far (2.123)
    for sys_key, maybe_run, sys_bars in _tacet_walk(part, offsets, spans):
        if maybe_run is None and held_systems and sys_key in held_systems:
            # ROADMAP 2.527: the join HELD this part's staff out here -- the page prints it and we could not say which staff it is,
            # so its bars are written UNREAD (red), never padded as a tacet (silence would be a guess).
            _n0 = len(lines)
            first, _declared = _held_out_span(lines, sys_key, sys_bars, offsets or {}, meters or {}, in_force,
                                              divisions, counters, first, plan)
            emitted += sum(1 for _l in lines[_n0:] if _l.startswith("    <measure number="))
            if _declared is not None:
                in_force = _declared
            continue
        if maybe_run is None:
            _n0 = len(lines)
            first, _declared = _pad_tacet_span(
                lines, sys_key, sys_bars, offsets or {}, meters or {},
                divisions, counters, first, plan,
                unsized_unread=(in_force,) if held_out_is_marked_enabled() else None)     # ROADMAP 2.551 (turned off: None, as before)
            emitted += sum(1 for _l in lines[_n0:]
                           if _l.startswith("    <measure number="))
            # ⚠️ ROADMAP 2.8: a LEADING pad can be the only place this part
            # ever declares a `<time>`, and every later bar is read against
            # it. See `_pad_tacet_span`'s second return value.
            if _declared is not None:
                in_force = _declared
            continue
        run = maybe_run
        key = _key_dict(run.fifths)
        # ⚠️ `.get`, and a MISSING key falls back rather than raising — but
        # it cannot be missing on the document scheme, because the offsets are
        # tallied over these same `parts`. The fallback is here so that a
        # future caller passing a partial map degrades to the old numbering
        # instead of crashing mid-file, which is the loud-but-recoverable end
        # of the same choice the whole-file refusal makes.
        base = None if offsets is None else offsets.get((run.page, run.system))
        # ⚠️ ROADMAP 2.12k. Computed ONCE per run (a `Q.METER` lookup, not per
        # bar) -- `None` on every staff but the system's own first
        # (`_meter_return_marker`'s own `run.staff == 0` gate) and on every
        # system whose meter was not abstained this exact way.
        meter_return_cell = _meter_return_marker(rec, run)
        meter_unread_cell = _meter_unread_marker(rec, run)      # ROADMAP 2.348 (a)
        for i in range(run.n_measures):
            # ⚠️⚠️ THE METER IS READ PER BAR, AND FOR A LONG TIME IT WAS NOT.
            # This line used to sit outside the loop, one meter for the whole
            # run — so `Q.METER`'s `segments`, the field the last three
            # sessions built to say *"6/8, then 9/8 from bar 6"*, reached no
            # file at all and `record.meter_at` was called by nothing but its
            # own tests. Measured on Brahms 1 iv: the `¢` sat on the record at
            # `from_cell 6` on 24 staves of 24 at support 74.0, and the export
            # declared `<time>` once per part, `4/4 symbol="common"`, at
            # measure 1.
            #
            # ⚠️ `meter_at` MAY RETURN None FOR A BAR NO SEGMENT COVERS, and
            # that is a real answer rather than a gap: a system can print a
            # change at bar 8 while never stating what bars 0-7 were in. The
            # `meter is None` branch below already withholds `measure="yes"`
            # for exactly that reason, so an unknown opening stays unknown
            # instead of inheriting the meter that follows it.
            meter = _meter_dict(meter_at(run.meter, i))
            number += 1
            emitted += 1
            _here = (run.page, run.system)
            lines.append(
                f'    <measure number="{number if base is None else plan.number(_here, i, base)}">')
            _bar_line0 = len(lines)          # ROADMAP 2.656 r2: where this bar's own lines start (`_file_bar` reads them when the bar is closed)
            # ⚠️ ROADMAP 2.1b. `condensed` joins the attributes-change test
            # so a run entering or leaving a doubled span always forces a
            # fresh `<attributes>` block -- `<transpose>` has nowhere else to
            # be written, and a part that starts on a doubled run needs it
            # from its very first measure regardless of whether clef/key/
            # time happen to match whatever `prev` already held.
            condensed = bool(run.condensed_from)
            clef_here = _clef_at_bar(run, i)
            if run.key_from_bar:                      # ROADMAP 2.380: a key printed inside the line governs from its bar
                _f_here, _kmark = _key_at_bar(run, i)
                key = _key_dict(_f_here)
            else:
                _kmark = None
            changed = (clef_here != prev["clef"] or key != prev["key"]
                       or meter != prev["time"]
                       or condensed != prev.get("condensed", False)
                       or run.transposition != prev.get("transpose"))       # ROADMAP 2.671 (None on every run with the switch unset)
            if first or changed:
                attrs = _legacy._mxl_attributes_block(
                    clef_here, key, meter, divisions, "      ",
                    include_divisions=first)
                if condensed:
                    attrs = _insert_transpose(attrs, "      ")
                elif run.transposition is not None:
                    attrs = _insert_part_transpose(attrs, "      ", run.transposition)     # ROADMAP 2.671
                    counters["part_transpositions_written"] += 1
                if clef_here != prev["clef"] and clef_mid_at_bar_start(run, i) and "<clef>" in attrs:
                    # ROADMAP 2.593 r10: a mid-bar clef whose place among the bar's marks cannot be written: at the bar's start, in blue
                    attrs = attrs.replace("<clef>", f'<clef color="{GUESS_COLOR}">', 1)
                    counters["clefs_written_at_bar_start_not_their_ink"] += 1
                elif clef_here != prev["clef"] and header_clef_guessed_at(run, i) and "<clef>" in attrs:
                    # ROADMAP 2.481: a clef no mark supports is written as chosen, in blue
                    attrs = attrs.replace("<clef>", f'<clef color="{GUESS_COLOR}">', 1)
                    counters["clefs_guessed_written"] += 1
                if key != prev["key"] and header_key_filled_at(run, i) and "<key>" in attrs:
                    # ROADMAP 2.628 r2: a key INFER filled in for the part is written as chosen, in blue
                    attrs = attrs.replace("<key>", f'<key color="{GUESS_COLOR}">', 1)
                    counters["keys_filled_written"] += 1
                lines.append(attrs)
                prev = {"clef": clef_here, "key": key, "time": meter,
                       "condensed": condensed}
                if run.transposition is not None:
                    prev["transpose"] = run.transposition                   # ROADMAP 2.671
                first = False
                # ⚠️ ROADMAP 2.8, and it is INSIDE the branch that actually
                # emits: `_mxl_attributes_block` writes `<time>` only for a
                # non-None meter, so this is the one line where the file's
                # claim about bar length changes. Updating it outside would
                # track what we KNEW rather than what we WROTE.
                if meter is not None:
                    in_force = meter
            # ROADMAP 2.85: an ending's start / a forward repeat, at the bar's
            # head (after `<attributes>`); its right-hand twin closes the bar.
            _bl_left, _bl_right = plan.barlines(_here, i)
            lines.extend(_bl_left)
            if i == 0 and header_clef_guessed_at(run, i):
                # ROADMAP 2.481 (CLAUDE §4): the line's clef rests on no clef mark read -- said in blue over its first bar on
                # every line it governs, so a guess carried without a new `<clef>` is still found
                lines.append('      <direction placement="above">\n'
                             '        <direction-type>\n'
                             f'          <words color="{GUESS_COLOR}">clef</words>\n'
                             '        </direction-type>\n'
                             '      </direction>')
                counters["clef_guess_marks"] += 1
            if i == 0 and run.transposition_mark:
                # ROADMAP 2.671 (CLAUDE §4.2): the part's transposition was printed or read and could not be written (its name and its key
                # signature disagree, a pitch printed and not read ...) -- said in red over the staff's first bar, never silently
                colour, words = part_transposition_words(run.transposition_mark)
                lines.append('      <direction placement="above">\n'
                             '        <direction-type>\n'
                             f'          <words color="{colour}">{words}</words>\n'
                             '        </direction-type>\n'
                             '      </direction>')
                counters["part_transpositions_marked" if colour == UNREAD_BAR_MARK_COLOR else "part_transpositions_noted"] += 1
            if i == 0 and header_key_filled_at(run, i):
                # ROADMAP 2.628 r2 (CLAUDE §4): the line's key rests on no key read -- said in blue over its first bar on every line it governs
                lines.append('      <direction placement="above">\n'
                             '        <direction-type>\n'
                             f'          <words color="{GUESS_COLOR}">key</words>\n'
                             '        </direction-type>\n'
                             '      </direction>')
                counters["key_guess_marks"] += 1
            if i in (run.unread_clef_bars or ()):
                # ROADMAP 2.251 (CLAUDE §4): heads in this bar stand after a printed clef whose kind was not read; they carry no pitch
                # and are not written -- the bar says so, in red, above the staff
                lines.append('      <direction placement="above">\n'
                             '        <direction-type>\n'
                             f'          <words color="{UNREAD_BAR_MARK_COLOR}">clef?</words>\n'
                             '        </direction-type>\n'
                             '      </direction>')
                counters["bars_marked_clef_unread"] += 1
            if _kmark is not None:
                # ROADMAP 2.380 (CLAUDE §4): a key printed inside the line -- unread: red "key?" on every bar after it (its notes carry
                # no alteration from the old key); guessed: blue "key" where it is written
                if _kmark == "unread" or i in (run.key_mark_from_bar or {}):
                    _kc = UNREAD_BAR_MARK_COLOR if _kmark == "unread" else GUESS_COLOR
                    lines.append('      <direction placement="above">\n'
                                 '        <direction-type>\n'
                                 f'          <words color="{_kc}">{"key?" if _kmark == "unread" else "key"}</words>\n'
                                 '        </direction-type>\n'
                                 '      </direction>')
                    counters["bars_marked_key_unread" if _kmark == "unread" else "keys_guessed_written"] += 1
            if meter_unread_cell is not None and i == meter_unread_cell:
                # ROADMAP 2.348 (a): this system's meter was never decided; said once, in red, above its first bar, whatever the bar holds
                lines.append(_meter_return_direction_xml("      "))
                counters["meters_not_read"] += 1
            cell_here = run.cells.get(i)
            # ROADMAP 2.314 r4: a bar the two-stems split cannot write adding up is written as flag OFF writes it (never broken by the flag)
            one_chord.bar_declines(False)
            one_chord.bar_declines(_two_stems_declined(
                rec, run, i, cell_here, meter if meter is not None else in_force, divisions))
            if one_chord.stems_apart_enabled() is False and os.environ.get(one_chord.STEMS_APART_ENV, "").strip().lower() not in ("0", "false", "no", "off"):
                counters["two_voice_bars_written_as_flag_off"] += 1 if _stem_pair_streams(_events_flag_on(cell_here)) is not None else 0
                counters["two_stems_bars_declined"] += 1
            directions = list(cell_here.directions) if cell_here else []
            events = _events(cell_here)
            # ⚠️⚠️ ROADMAP 2.98: A LONE WHOLE REST IS THE BAR, sized by the
            # meter the FILE has in force (`judged`), meter verdict or not.
            # See `_lone_whole_rest_is_the_bar` for why this is EXPORT's.
            _clef_mid = (run.clef_mid_bar or {}).get(i)          # ROADMAP 2.593 r7
            if events:
                _sized = _lone_whole_rest_is_the_bar(
                    events, meter if meter is not None else in_force)
                if _sized is not None:
                    events = _sized
                    counters["measure_rests_sized_by_the_file_meter"] += 1
                    counters["measure_rests_sized_by_a_carried_meter"] += (
                        1 if meter is None else 0)
            _clef_mid_events = events if (_clef_mid and events and mark_clef_after(events, _clef_mid)) else None     # ROADMAP 2.593 r7
            # ⚠️⚠️ ROADMAP 2.8, AND IT IS DECIDED BEFORE ANYTHING IS WRITTEN.
            # A held-out bar takes `_mxl_empty_measure`, which writes the
            # bar's directions itself — so the test cannot sit after the
            # `<direction>` lines have already been appended.
            # ⚠️⚠️ ONE `why` LIST, HANDED ON WITH THE STREAMS. The first draft
            # of this passed a throwaway `[]` to `_voice_split` and a SECOND
            # `[]` to `_measure_xml`, which silently pinned every
            # `two_voice_bars_refused_*` counter at zero — a split refusal
            # that reached nobody. Caught by `test_the_refusals_are_counted_
            # APART`, which is in the SLOW tier and therefore not by the fast
            # one: the reasons are the diagnosis, not decoration.
            _why: List[str] = []
            split = ((_voice_split(rec, run, i, events, _why), _why)
                     if events else None)
            if (events and split[0] is None and cell_here is not None
                    and _export_unison.unfuse(cell_here, counters)):
                # ROADMAP 2.175: the bar could not be written as two voices after all, so a unison head's second
                # note must not sit in the one stream (it would overfill the bar): one note per head, as flag OFF.
                events = _events(cell_here)
                _why = []
                split = ((_voice_split(rec, run, i, events, _why), _why)
                         if events else None)
            # ⚠️ THE METER THE FILE CLAIMS, not the one this bar's own system
            # filed — see `in_force` above. `meter` is still what gets WRITTEN
            # and what sizes a held-out bar's rest; this is only what the bar
            # is JUDGED against.
            judged = meter if meter is not None else in_force
            if split is not None:
                events, _own_streams = _size_rest_alone_in_its_voice(
                    rec, run, i, events, split[0], judged, counters, divisions)
                if _own_streams is not split[0]:
                    split = (_own_streams, [] if split[0] is None else split[1])
                if (one_chord.stems_apart_enabled() or (wind_notes_together_are_voices_enabled() and _wind_voice_bar_tagged(events))) and split[0] is not None:
                    _placed = _two_stems_streams(split[0], judged, divisions, cell_here.unplaced if cell_here else (), counters,
                                               family=staff_unison_family(
                                                   next((r.name for r in part if r.name), None)))     # the part's name, as `<part-name>` takes it
                    if _placed is not split[0]:
                        split = (_placed, split[1])
            held = (_bar_holds_out(events, split[0], divisions, judged)
                    if events else None)
            if held is None and events and _bar_quarters(judged) is None:
                # ROADMAP 2.603 r2 (rides `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`): a bar no meter judges, where a note the ink alone read stands as its
                # own event -- every later onset in its voice rests on that guess, so those notes are GUESSED too, never plain
                _n_after = _mark_onsets_after_a_guessed_note(events, split[0], _page_own_heads(rec))
                if _n_after:
                    counters["notes_after_a_guessed_note_in_an_unjudged_bar"] = counters.get("notes_after_a_guessed_note_in_an_unjudged_bar", 0) + _n_after
            # ⚠️⚠️ ROADMAP 2.4c, AND IT IS TESTED ONLY WHERE `held` IS NONE.
            # A bar the bar-sum hold-out already refuses is refused once, for
            # its own stated reason -- `held is not None` below already takes
            # this bar's events out of the file, so asking a second question
            # about the SAME withheld notes would double-count them against
            # the accounting equality. An EVENTLESS bar (`not events`) needs
            # no mark check either: it already exports as unread via the
            # branch below (`empty_bars_padded`), which is 2.4c's own claim
            # ("we could not read this") arrived at by a different, older
            # route.
            mark = None
            if held is None and events:
                mv = rec.verdict(Q.UNREAD_MARK, R_cell_key(run, i))
                if mv and mv.get("outcome") == "decided" and mv.get("value") is True:
                    mark = mv.get("detail") or {}
            # ⚠️⚠️ RECORDED UNCONDITIONALLY, BEFORE `UNREAD_MARK_HOLDS_OUT` IS
            # EVEN CONSULTED. "This bar carries a possible unread mark" is a
            # fact worth having whether or not the file acts on it -- see
            # that constant's own comment. `marked_bars` therefore holds
            # EVERY bar `mark` fired on, each entry saying whether IT in
            # particular was held out (`held_out`), so `report[
            # "possibly_unread_mark"]` is the whole population and `report[
            # "bars_held_out_unread_mark"]` is the (today, empty) subset that
            # actually lost its notes.
            if mark is not None:
                counters["bars_with_a_possible_unread_mark"] += 1
                if run.condensed_from is None and marked_bars is not None:
                    marked_bars.append({
                        **_bar_ids(run, i, emitted),
                        "page": run.page, "system": run.system,
                        "staff": run.staff, "cell": i,
                        "measure": (number if base is None
                                    else plan.number(_here, i, base)),
                        "part": pid, "events": len(events),
                        "noteheads_and_rests": _bar_event_rows(events),
                        "ink_components": mark.get("ink_components"),
                        "column_x_page": mark.get("column_x_page"),
                        "column_witnesses": mark.get("column_witnesses"),
                        "held_out": UNREAD_MARK_HOLDS_OUT,
                    })
            if events:
                counters["bars_with_events"] += 1
                counters["bars_with_events_without_a_meter"] += (
                    1 if _bar_quarters(judged) is None else 0)
                counters["bars_judged_by_a_carried_meter"] += (
                    1 if meter is None and judged is not None else 0)
            # ⚠️⚠️ ROADMAP 2.117, DECIDED before any line of the bar is
            # written, as 2.8's own test above is. Planned for every held bar
            # when the flag is `measure` or `on`; only `on` writes it.
            # ⚠️ ROADMAP 2.173 (flag `OMR_RED_BARS`, ON): a bar the 2.117
            # planner cannot keep in part is WRITTEN red, not held out.
            red = _red_bar_applies(held)
            partial = None
            claimed_gap_plan = None
            if held is not None and partial_mode != "off":
                if run.condensed_from is not None:
                    partial = {"ok": False, "why": "doubled_staff_copy"}
                else:
                    def _choose_partial(_uo: Optional[bool]) -> Tuple[Dict[str, Any], Optional[Dict[str, Any]], bool]:
                        # the planner's choice for this bar (`_uo`: ROADMAP 2.374 (a), None = the flag): its plan, the plan a claimed sliver
                        # leaves open, and whether the sliver plan was kept as the gap
                        _plan = _partial_bar_plan(
                            events, split[0], divisions, judged,
                            cell_here.unplaced if cell_here else (), unread_only=_uo)
                        _claimed = None
                        _kept = False
                        if cell_here is not None and cell_here.claimed_slivers:
                            # ROADMAP 2.277 (the hold): a box refused BY a claim leaves no gap, but it may not cost a read note: the plan this bar would
                            # have had with the sliver as a gap (flag OFF) is kept wherever it writes MORE of what was read (a red bar writes every event;
                            # Brahms p25 m46 lost a read B-flat to an unread gap once the false right-hand gap was gone)
                            _off_plan = _partial_bar_plan(
                                events, split[0], divisions, judged,
                                list(cell_here.unplaced) + [{"sub": s["sub"], "reason": "too_narrow", "x": s["x"], "w": 0.0}
                                                            for s in cell_here.claimed_slivers], unread_only=_uo)
                            _all_rows = _bar_event_rows(events)

                            def _rows_written(p: Dict[str, Any]) -> int:
                                return p["written_rows"] if p["ok"] else (_all_rows if red else 0)
                            if _rows_written(_off_plan) > _rows_written(_plan):
                                _plan = _off_plan
                                _kept = True
                            elif _off_plan["ok"] and not _plan["ok"]:
                                _claimed = _off_plan
                        return _plan, _claimed, _kept
                    partial, claimed_gap_plan, _kept_gap = _choose_partial(None)
                    if _kept_gap:
                        counters["claimed_gap_kept_as_gap"] = counters.get("claimed_gap_kept_as_gap", 0) + 1
                    if gap_unread_only_enabled():
                        # ROADMAP 2.374 (a), "a note that was written stays written": the narrower gap may only add read heads to what the bar
                        # writes. Where the OLD choice (the margin window, its sliver plan too) would have written MORE rows -- a red bar writes
                        # every event, a partial plan the rows outside its gap -- the old choice stands, counted. (The planner's own cases: a
                        # narrower gap leaves `want - kept` not positive and the plan is refused, the way a bare tol=0 probe lost a note on Litolff p7.)
                        _old, _old_claimed, _ = _choose_partial(False)
                        _all = _bar_event_rows(events)

                        def _rows_of(p: Dict[str, Any]) -> int:
                            return p["written_rows"] if p["ok"] else (_all if red else 0)
                        if _rows_of(_old) > _rows_of(partial):
                            partial, claimed_gap_plan = _old, _old_claimed
                            counters["gap_unread_only_kept_old_choice"] = counters.get("gap_unread_only_kept_old_choice", 0) + 1
                    if partial_bars is not None:
                        partial_bars.append({
                            **_bar_ids(run, i, emitted),
                        "page": run.page, "system": run.system,
                            "staff": run.staff, "cell": i,
                            "measure": (number if base is None
                                        else plan.number(_here, i, base)),
                            "part": pid,
                            "status": ("partial" if partial["ok"]
                                       else "red" if red else "held"),
                            "why": partial.get("why"),
                            "unread_glyphs": [
                                u["reason"] for u in
                                (cell_here.unplaced if cell_here else ())],
                            "meter_carried_in_file": meter is None,
                            "two_voice": split[0] is not None,
                            "events": len(events),
                            "rows": _bar_event_rows(events),
                            "rows_written": partial.get("written_rows", 0),
                            "rows_in_gap": partial.get("gap_rows", 0),
                            "prefix_events": [len(q.get("pre", ()))
                                              for q in partial.get("streams", ())],
                            "suffix_events": [len(q.get("suf", ()))
                                              for q in partial.get("streams", ())],
                            "gap_quarters": (
                                round(partial["gap_units"] / divisions, 6)
                                if partial["ok"] else None)})
            if partial is not None and partial["ok"] and partial_mode == "on":
                # ⚠️⚠️ ROADMAP 2.117 (Sean, 2026-10-14). KEPT where certain:
                # prefix from the opening barline, suffix back from the
                # closing one, only the span between a red `unread` rest.
                # Every row in the gap is COUNTED under `_GAP_REFUSAL`, so
                # the accounting equality still balances; the bar sum sizes
                # the span and supplies no note, pitch or value.
                counters["bars_partial"] += 1
                counters["bars_partial_on_a_carried_meter"] += (
                    1 if meter is None else 0)
                counters["notes_in_partial_gaps"] += partial["gap_rows"]
                counters["notes_written_in_partial_bars"] += (
                    partial["written_rows"])
                counters["unread_bar_marks_written"] += 1
                if drops is not None:
                    if partial.get("gap_reasons") and sum(partial["gap_reasons"].values()) == partial["gap_rows"]:
                        for _why, _n in partial["gap_reasons"].items():     # ROADMAP 2.374 (a): each dropped read head under its own reason
                            for _ in range(_n):
                                drops(_why, run.page, run.system)
                    else:
                        for _ in range(partial["gap_rows"]):
                            drops(_GAP_REFUSAL, run.page, run.system)
                if marks is not None:
                    for _fam, _n in _held_bar_marks(
                            partial["unwritten"]).items():
                        marks[_fam] += _n
                if meter_return_cell is not None and i == meter_return_cell:
                    lines.append(_meter_return_direction_xml("      "))
                    counters["meter_returns_not_read"] += 1
                lines.extend(_direction_xml(kind, text, "      ")
                             for _x, kind, text in directions)
                _count_directions(counters, directions)
                lines.extend(_partial_measure_xml(
                    rec, run, i, partial, divisions, counters, split[1]))
            elif held is not None and not red:
                # ⚠️⚠️ THE HOLD-OUT, AND IT IS NOT A MARK ON A KEPT BAR.
                # Sean, 2026-09-23: *"hold out — I don't care about print
                # right now — I want to know what we are getting correct."*
                # The bar takes EXACTLY the branch a bar we read nothing in
                # takes, because that is what it is: a bar we could not read
                # to its meter is a bar we could not read (rule 8). Nothing
                # pads it, trims it, or re-times it to fit.
                #
                # ⚠️ ITS OWN COUNTER, NEVER `empty_bars_padded`. That figure
                # means *the detector found no event here*; this one means
                # *we found events and they do not add up*. The repairs are
                # opposite — recall against rhythm — and the tacet/eventless
                # split one branch down was made for the same reason.
                counters["bars_held_out_sum"] += 1
                if split[0] is not None:
                    # ⚠️ THE FIFTH PLACE A TWO-VOICE VERDICT CAN GO, and it is
                    # named for the same reason `two_voice_bars_in_an_unread_
                    # bar` is: without it the split's own accounting is a
                    # FILTER rather than a PARTITION, because this bar reaches
                    # `_measure_xml` not at all and neither of its counters
                    # sees it.
                    counters["two_voice_bars_held_out_by_sum"] += 1
                if run.condensed_from is None:
                    n_rows = _bar_event_rows(events)
                    counters["notes_held_out_sum"] += n_rows
                    if drops is not None:
                        for _ in range(n_rows):
                            drops(_BAR_SUM_REFUSAL, run.page, run.system)
                    if marks is not None:
                        for _fam, _n in _held_bar_marks(events).items():
                            marks[_fam] += _n
                    if held_bars is not None:
                        held_bars.append({
                            **_bar_ids(run, i, emitted),
                        "page": run.page, "system": run.system,
                            "staff": run.staff, "cell": i,
                            "measure": (number if base is None
                                    else plan.number(_here, i, base)),
                            "part": pid, "events": len(events),
                            "noteheads_and_rests": n_rows,
                            # ⚠️ Whether the length this bar was judged
                            # against was DECLARED at it or CARRIED to it by
                            # the file. A reader chasing a held bar needs to
                            # know which, because the repair differs: one is
                            # rhythm, the other is `Q.METER`'s reach.
                            "meter_carried_in_file": meter is None,
                            **held})
                else:
                    # ⚠️⚠️ ROADMAP 2.1b MEETS 2.8, AND THE EQUALITY DEPENDS
                    # ON THIS. A condensed staff's doubled Contrabass copy
                    # holds a SECOND copy of ink the log recorded ONCE
                    # (`_condensed_double`), and the written side subtracts
                    # it under `notes_doubled_to_condensed_slot`. Counting a
                    # refusal for it too would charge the balance for a row
                    # that does not exist, so the copy is held out and NOT
                    # counted. ⚠️ The two copies can genuinely disagree: the
                    # copy is stripped of `glyph` (see
                    # `_CONDENSED_STRIP_KEYS`), so `_voice_split` cannot
                    # place its notes into streams and judges it as one
                    # voice. That is recorded here rather than papered over.
                    counters["bars_held_out_sum_on_a_doubled_staff"] += 1
                    # ⚠️ ROADMAP 2.123: COUNTED BEFORE, NEVER NAMED -- so the
                    # file's red bars exceeded the named ones by exactly this
                    # many. Named now, in a list APART from `held` (the
                    # accounting equality still charges the copy nothing).
                    if doubled_held_bars is not None:
                        doubled_held_bars.append({
                            **_bar_ids(run, i, emitted),
                            "page": run.page, "system": run.system,
                            "staff": run.staff, "cell": i,
                            "measure": (number if base is None
                                        else plan.number(_here, i, base)),
                            "part": pid})
                # ⚠️ SIZED BY `judged`, THE METER IN FORCE IN THE FILE, and
                # NOT by this bar's own — the one that is None here is the one
                # that would make `_measure_rest_beats` fall back to 4.0 and
                # write a whole rest into a 6/8 bar the file has already
                # declared as three quarters. A bar can only be HELD OUT where
                # a length is known, so this is never the fallback.
                lines.extend(_marked_empty_measure(
                    _BAR_SUM_REFUSAL, judged, divisions,
                    directions or None, "      ", counters=counters))
                _count_directions(counters, directions)
            elif mark is not None and UNREAD_MARK_HOLDS_OUT:
                # ⚠️⚠️ ROADMAP 2.4c, THE SAME BRANCH SHAPE AS THE BAR-SUM
                # HOLD-OUT THREE PARAGRAPHS UP -- ONE MECHANISM, A SECOND
                # NAMED REASON. GATED BEHIND `UNREAD_MARK_HOLDS_OUT` (default
                # False, that constant's own comment): this branch is fully
                # built and tested but does not run live until the text
                # guard (SS13.9's `Q.DIRECTION_WORD`/`Q.DYNAMIC_LETTER`
                # exclusion) is priced. This bar's events WOULD otherwise be
                # written as read; `Q.UNREAD_MARK` says a piece of printed
                # ink this staff never explained sits at a column another
                # staff corroborates, so the bar as a whole cannot be
                # vouched for (CLAUDE.md's definition of done: every bar we
                # could not read is MARKED as unread and never invented).
                # The notes this staff DID read in it follow 2.8's own
                # choice exactly: they are counted as unread rather than
                # written, because a bar that might be missing a note must
                # not export looking complete -- once this is trusted to run.
                counters["bars_held_out_unread_mark"] += 1
                if split[0] is not None:
                    # ⚠️ MIRRORS `two_voice_bars_held_out_by_sum` for the
                    # identical reason: this bar never reaches `_measure_xml`,
                    # so its own two-voice verdict needs a bucket here or it
                    # is accounted for nowhere.
                    counters["two_voice_bars_held_out_by_unread_mark"] += 1
                if run.condensed_from is None:
                    n_rows = _bar_event_rows(events)
                    counters["notes_held_out_unread_mark"] += n_rows
                    if drops is not None:
                        for _ in range(n_rows):
                            drops(_MARK_REFUSAL, run.page, run.system)
                    # ⚠️ FOLDED INTO THE SAME FAMILY COUNTERS THE BAR-SUM
                    # HOLD-OUT USES (`marks`, roadmap 2.8's own `held_marks`),
                    # A STATED SCOPE LIMIT AND NOT AN OVERSIGHT: forking
                    # SIX separate family-accounting sites (arcs/ties,
                    # articulations, dot-role, ornaments, wedges, fermatas)
                    # to give 2.4c its own bucket in each was out of scope
                    # for this lane. The equality every one of those families
                    # asserts still balances -- nothing here goes uncounted,
                    # it is folded under `_BAR_SUM_REFUSAL`'s name rather
                    # than `_MARK_REFUSAL`'s own for those six families only.
                    # The headline this roadmap item is about -- noteheads
                    # and rests, `status_census`'s own accounting -- gets its
                    # own name above.
                    if marks is not None:
                        for _fam, _n in _held_bar_marks(events).items():
                            marks[_fam] += _n
                    # ⚠️ NOT a second `marked_bars.append` here: the
                    # unconditional block above already recorded this exact
                    # bar (with `held_out=True`, since `UNREAD_MARK_HOLDS_
                    # OUT` is what gated us into this branch at all). A
                    # second append would double the bar in `report[
                    # "possibly_unread_mark"]["marked"]`.
                else:
                    # ⚠️ MIRRORS THE BAR-SUM BRANCH'S OWN CONDENSED CASE, for
                    # the identical reason: a condensed staff's doubled copy
                    # holds ink the log recorded once, and counting a second
                    # refusal for it would charge the balance for a row that
                    # does not exist.
                    counters["bars_held_out_unread_mark_on_a_doubled_staff"] += 1
                lines.extend(_marked_empty_measure(
                    _MARK_REFUSAL, judged, divisions,
                    directions or None, "      ", counters=counters))
                _count_directions(counters, directions)
            elif not events:
                # ⚠️ COUNTED AS `empty_bars_padded`, NOT AS A MEASURE REST.
                # We read NOTHING in this bar; a bar where we actually read a
                # whole rest is `measure_rests_read`, and conflating the two
                # would report a page as full of measure rests when what it is
                # full of is unread bars. Beethoven p3: 48 padded against 19
                # read.
                #
                # ⚠️ AN EVENTLESS BAR IS A BAR WE READ NOTHING IN, AND SAYING
                # SO IS NOT THE SAME AS SAYING IT IS SILENT. `measure="yes"`
                # is withheld where the meter is unknown, exactly as the
                # legacy exporter withholds it: `_measure_rest_beats` falls
                # back to 4.0 there, and asserting "this bar is 4.0 long" on a
                # page whose meter we never read is a guess dressed as a fact.
                #
                # ⚠️ AND ON THE STAGED PATH THIS BRANCH IS ALSO WHERE THE
                # WHOLE-REST CONVENTION WOULD LIVE — a whole-rest glyph means
                # the BAR, not four quarters of silence. It cannot live here
                # yet, because NOTHING IN THE STAGED RECORD READS A REST AT
                # ALL: see this module's header and `coverage()`. The position
                # is stated here so that the day a rest quantity lands, the
                # rule has a home rather than being rediscovered.
                counters["empty_bars_padded"] += 1
                if unread_bars is not None:
                    unread_bars.append({
                        **_bar_ids(run, i, emitted),
                        "page": run.page, "system": run.system,
                        "staff": run.staff, "cell": i,
                        "measure": (number if base is None
                                    else plan.number(_here, i, base)),
                        "part": pid,
                        "meter_carried_in_file": meter is None,
                        "doubled_staff_copy": run.condensed_from is not None})
                # ⚠️ WRITTEN EVEN WHEN IT IS ZERO, and the `+= 0` is the whole
                # point rather than a clumsy `if`. This counter is a QUALIFIED
                # SUBSET of the one above it, so while it was incremented only
                # on the bad branch it was simply ABSENT from the report when
                # every padded bar had a meter — and a reader could not tell
                # *"we sized all 184 of them correctly"* from *"this figure was
                # never computed"*. Measured: on Litolff `984073` p1-4 it reads
                # 168 with the meter unsettled and VANISHES once it is settled,
                # which is exactly the run whose success it was supposed to
                # report. Same lesson as `decided_uncounted` — "the report
                # cannot tell" is a different fact from "wrote zero" — arriving
                # in the rest path.
                # ⚠️⚠️ `judged`, NOT `meter`, AND THE CHANGE IS ROADMAP 2.8's
                # DOING RATHER THAN ITS SUBJECT. `_measure_rest_beats(None)`
                # is 4.0, so an eventless bar whose own system never settled a
                # meter was written as a FOUR-QUARTER whole rest — into a part
                # whose `<time>` the file had already declared as 6/8. The
                # bar then contradicts the file's own claim about its length:
                # 232 such bars on Breitkopf Brahms 1, every one of them
                # `rest:whole` 4.0 against a 3.0 bar, and they were the entire
                # residue left after the hold-out. Sizing the rest by the
                # meter IN FORCE IN THE FILE is not inventing one — it is
                # refusing to write a length that contradicts the one already
                # written. Where the part has declared no `<time>` at all,
                # `judged` is None, the 4.0 fallback stands and `measure="yes"`
                # is still withheld, exactly as before.
                counters["empty_bars_padded_without_meter"] += (
                    1 if judged is None else 0)
                counters["empty_bars_sized_by_a_carried_meter"] += (
                    1 if meter is None and judged is not None else 0)
                # ⚠️ THE FOURTH PLACE A TWO-VOICE VERDICT CAN GO, and without
                # it the split's accounting is a FILTER rather than a
                # PARTITION. The record read two streams among notes the
                # exporter then wrote none of, so this bar never reaches
                # `_measure_xml` at all and neither refusal counter sees it.
                # Measured on Litolff `984073` p1-3: 19 two-voice verdicts =
                # 11 written + 5 straddled + 1 empty stream + **2 here**.
                vv = rec.verdict(Q.VOICES, R_cell_key(run, i))
                if (vv and vv["outcome"] == "decided"
                        and int((vv["value"] or {}).get("n_voices") or 1) > 1):
                    counters["two_voice_bars_in_an_unread_bar"] += 1
                # ⚠️ A BAR WITH NO NOTES STILL CARRIES ITS MARKS. The legacy
                # exporter dropped dynamics on exactly this branch for a month
                # (`_mxl_empty_measure`'s own docstring), and it takes a SCAN
                # to see it -- an engraved page puts an event in every bar. The
                # staged path is fed the marks from the start rather than
                # rediscovering that.
                lines.extend(_marked_empty_measure(
                    UNREAD_BAR_MARK_REASON_UNREAD, judged, divisions,
                    directions or None, "      ", counters=counters))
                _count_directions(counters, directions)
            else:
                # ⚠️ ROADMAP 2.12k. A bar WITH NOTES is never emptied for
                # this -- "it is NOT a held-out bar" (the brief's own words)
                # -- so the marker is prepended here, ahead of the bar's own
                # directions, on the SAME staff/cell `_meter_return_marker`
                # named when it was computed once for this run.
                if meter_return_cell is not None and i == meter_return_cell:
                    lines.append(_meter_return_direction_xml("      "))
                    counters["meter_returns_not_read"] += 1
                # ⚠️ AT THE HEAD OF THE BAR, AND THAT IS A DECLARED
                # SIMPLIFICATION, NOT AN OVERSIGHT. The legacy events path
                # places a dynamic against its NEAREST NOTE
                # (`_direction_slots`); this path cannot, because the marks
                # carry a PAGE x and the noteheads a CANONICAL one, and
                # comparing the two is precisely the frame error that made
                # `Q.ONSET_COLUMN` report 1,062 columns of nothing. A
                # `<direction>` carries no duration and is legal at offset 0,
                # so the bar head is the honest answer until the record
                # carries one frame for both. ⚠️ Placement is also exactly
                # what stops a correctly recovered `sf` from PAIRING with a
                # truth, so do not read a flat metric here as this being free.
                lines.extend(_direction_xml(kind, text, "      ")
                             for _x, kind, text in directions)
                _count_directions(counters, directions)
                if red and claimed_gap_plan is not None:
                    counters["claimed_gap_events_kept_blue"] = counters.get("claimed_gap_events_kept_blue", 0) + _mark_claimed_gap_events(events)
                if red:
                    # ⚠️⚠️ ROADMAP 2.173. WRITTEN WITH EXACTLY WHAT WAS READ:
                    # `_measure_xml` is the ordinary writer, so each event
                    # keeps its own value and its own READ/GUESSED carrier,
                    # no rest is added and no note moved. Only the DRAWING
                    # changes: every note red, one red bracket over the bar
                    # naming want vs counted. The bar is counted apart from
                    # the bars that add up and from those held out.
                    counters["bars_written_red"] += 1
                    counters["notes_written_in_red_bars"] += (
                        _bar_event_rows(events))
                    if split[0] is not None:
                        counters["two_voice_bars_written_red"] += 1
                    if red_bars is not None:
                        _rows = _red_bar_rows(events)
                        red_bars.append({
                            **_bar_ids(run, i, emitted),
                            "page": run.page, "system": run.system,
                            "staff": run.staff, "cell": i,
                            "measure": (number if base is None
                                        else plan.number(_here, i, base)),
                            "part": pid, "events": len(events),
                            "noteheads_and_rests": _bar_event_rows(events),
                            "want_quarters": held["want_quarters"],
                            "counted_quarters": _red_bar_quarters(held),
                            "words": _red_bar_words(held),
                            "meter_carried_in_file": meter is None,
                            "two_voice": split[0] is not None,
                            "doubled_staff_copy": run.condensed_from is not None,
                            "read": sum(1 for r in _rows
                                        if r["status"] == "READ"),
                            "guessed": sum(1 for r in _rows
                                           if r["status"] == "GUESSED"),
                            "rows": _rows})
                    lines.append(_unread_bracket_xml("start", 1))
                    lines.append(_red_bar_word_xml(_red_bar_words(held)))
                    _body = _measure_xml(rec, run, i, events, divisions,
                                         counters, split=split)
                    # Sean 2026-10-19: each note keeps ITS OWN status colour
                    # (black READ, blue GUESSED); the BAR is what is red.
                    lines.extend(_body)
                    lines.append(_unread_bracket_xml("stop", 1))
                else:
                    # ROADMAP 2.333 (flag `OMR_DROPPED_HEAD_MARKS`, default `spot`): a bar that adds up, holding a head that may be a real note and was not
                    # written, is never written plain -- `bar` marks the bar (every note as read), `spot` marks the head's place. OFF: no change.
                    _dh = (cell_here.dropped_heads if (cell_here is not None and run.condensed_from is None and _dh_mode != "off") else [])
                    if _dh and dropped_head_bars is not None:
                        dropped_head_bars.append({
                            **_bar_ids(run, i, emitted), "page": run.page, "system": run.system, "staff": run.staff, "cell": i,
                            "measure": (number if base is None else plan.number(_here, i, base)), "part": pid, "mode": _dh_mode,
                            "noteheads_and_rests": _bar_event_rows(events), "words": _dropped_head_words(_dh),
                            "dropped": [dict(d) for d in _dh]})
                    if _dh and _dh_mode == "bar":
                        counters["bars_marked_for_a_dropped_head"] += 1
                        counters["notes_written_in_dropped_head_bars"] += _bar_event_rows(events)
                        lines.append(_unread_bracket_xml("start", 1))
                        lines.append(_red_bar_word_xml(_dropped_head_words(_dh)))
                        lines.extend(_measure_xml(rec, run, i, events, divisions, counters, split=split))
                        lines.append(_unread_bracket_xml("stop", 1))
                    else:
                        if _dh:
                            _streams = split[0] if split[0] is not None else [events]
                            for _d in _dh:
                                lines.append(_dropped_head_spot_xml(_dropped_head_onset(_d, _streams, divisions)))
                                counters["dropped_head_spots_marked"] += 1
                        _seen = _snw.seen_marks_of(cell_here) if (run.condensed_from is None and _snw.enabled()) else []
                        for _s in _seen:          # ROADMAP 2.640 (LANDED ON 2026-12-24): a mark seen and not written -- its red word at its spot
                            lines.append(_snw.spot_xml(_s["word"], _dropped_head_onset(_s, split[0] if split[0] is not None else [events], divisions),
                                                       UNREAD_BAR_MARK_COLOR))
                            counters["seen_mark_words_written"] += 1
                        _witness_sink = None if _dh else _column_bar_open(run, judged)     # ROADMAP 2.630 (witness pass only): a bar that adds up, nothing held back
                        lines.extend(_measure_xml(rec, run, i, events, divisions,
                                                  counters, split=split))
                        _column_bar_close(_witness_sink, run, i)
            if _clef_mid_events is not None and any(e.get("clef_after_written") for e in _clef_mid_events):
                prev["clef"] = _clef_mid[0]           # ROADMAP 2.593 r7: written after its marks in this bar; the next bar needs no clef of its own
                counters["clefs_written_at_their_ink"] += 1
            lines.extend(_bl_right)
            _file_bar(run, i, lines, _bar_line0, pid)
            lines.append("    </measure>")
    one_chord.bar_declines(False)
    lines.append("  </part>")
    return "\n".join(_drop_dangling_unison_ties(lines))


#: ROADMAP 2.90. `_voice_split` appends this to `why` when it wrote a bar's
#: voices from the EXPORTER'S OWN events (two voices at one onset, opposite
#: decided stems) rather than from `Q.VOICES`; `_measure_xml` counts it under
#: `two_voice_bars_from_exporter_stems` and never as a refusal.
DIVISI_FROM_EXPORTER_STEMS = "divisi_from_exporter_stems"


def _divisi_pairs(events: Sequence[Dict[str, Any]]
                  ) -> List[Tuple[Dict[str, Any], Dict[str, Any]]]:
    """ROADMAP 2.90. Every (up-stem event, down-stem event) pair that stands at
    ONE ONSET COLUMN in this bar -- the exporter's own events, after
    `group_chords_in_measure`'s divisi guard has kept opposite-direction heads
    apart.

    ⚠️ RULE 1 OF `adjudicate_voices`, ASKED OF THE EVENTS THAT RULE NEEDS.
    *Same beat, opposite stems, is ALWAYS two voices* (Sean, 2.21). The record
    asked it of `Q.EVENT`'s groups, which on this path had FUSED the two voices
    into one event (Sean's 2.89 tiles 7, 9, 10, 11: all four fused, all four two
    voices), so the rule could not fire. "Same column" is the guard's own
    tolerance (0.6 of a head width) widened to one whole head, so a pair the
    guard separated is always found and a pair a head apart is not.
    """
    ups = [e for e in events if e.get("kind") == "chord"
           and e.get("stem_direction") == "up"]
    downs = [e for e in events if e.get("kind") == "chord"
             and e.get("stem_direction") == "down"]
    pairs = []
    for u in ups:
        for d in downs:
            heads = list(u.get("noteheads") or ()) + list(d.get("noteheads") or ())
            widths = [h["bbox"][2] for h in heads if h.get("bbox")]
            tol = (sum(widths) / len(widths)) if widths else 30.0
            if abs(float(u["x_position"]) - float(d["x_position"])) <= tol:
                pairs.append((u, d))
    return pairs


def _parted(streams: Sequence[Sequence[Dict[str, Any]]],
            a: Dict[str, Any], b: Dict[str, Any]) -> bool:
    """True when `a` and `b` each stand in exactly one stream and not the same."""
    ia = {k for k, st in enumerate(streams) if any(a is e for e in st)}
    ib = {k for k, st in enumerate(streams) if any(b is e for e in st)}
    return len(ia) == 1 and len(ib) == 1 and ia != ib


def _voice_split(rec: Record, run: StaffRun, cell_index: int,
                 events: List[Dict[str, Any]],
                 why: Optional[List[str]] = None
                 ) -> Optional[List[List[Dict[str, Any]]]]:
    """This bar's events partitioned into voices, or None for one stream.

    ⚠️ ROADMAP 2.90. THE RECORD'S SPLIT STANDS UNLESS THE EXPORTER SEES TWO
    VOICES THE RECORD FUSED. Where an up-stem event and a down-stem event stand
    at one onset (`_divisi_pairs`) the bar is two voices outright (Sean's 2.21
    convention, rule 1), and the streams are `voicing.split_events_into_voices`
    -- CALLED, not restated. `Q.VOICES` is kept whenever it already puts every
    such pair in different streams; where it is one voice, abstained, or puts a
    pair's two events in ONE stream, it was decided over a grouping that fused
    the pair (that grouping is what this lane fixes) and cannot be right about
    them. Nothing is guessed: the direction is a DECIDED `Q.STEM_DIRECTION` of
    each head or the pair does not exist.
    """
    why = [] if why is None else why
    if wind_notes_together_are_voices_enabled() and _wind_voice_bar_tagged(events):
        by_wind = _wind_column_streams(events, _recorded_players(rec, run, cell_index))   # ROADMAP 2.519; 2.572 (flag OFF: None)
        if by_wind is not None:
            del why[:]
            why.append(WIND_VOICES_WHY)
            return by_wind
    if one_chord.stems_apart_enabled():
        by_stems = _stem_pair_streams(events)
        if by_stems is not None:
            del why[:]
            why.append(DIVISI_FROM_EXPORTER_STEMS)
            return by_stems
    recorded = _recorded_voice_split(rec, run, cell_index, events, why)
    pairs = _divisi_pairs(events)
    if not pairs:
        return recorded
    if recorded is not None and all(_parted(recorded, u, d) for u, d in pairs):
        return recorded
    streams = split_events_into_voices(events)
    if len(streams) != 2 or any(not s for s in streams):
        why.append("divisi_split_has_an_empty_stream")
        return None
    del why[:]                      # the recorded refusal(s) are superseded
    why.append(DIVISI_FROM_EXPORTER_STEMS)
    return streams


def _stem_pair_streams(events: Sequence[Dict[str, Any]]) -> Optional[List[List[Dict[str, Any]]]]:
    """ROADMAP 2.314 (`OMR_TWO_STEMS_TWO_NOTES`). Two events at ONE column whose heads stand on two different DECIDED stems are two voices:
    the UPPER event stays in voice 1, the LOWER goes to voice 2 (page-facts, Sean 2026-11-14: where two voices share a column the upper head
    takes the up stem, the lower the down stem); every other note stays in voice 1 and a rest stands in both, as `split_events_into_voices` does.
    None where no such pair exists, or where the pair's two stems point opposite ways (the divisi rule decides that bar) -- the caller falls
    through to what it did before. NEVER invents a pair: both stems are decided ids, the events are the ones `_group_chords` kept apart."""
    chords = [e for e in events if e.get("kind") == "chord" and e.get("noteheads")]
    lower: List[Dict[str, Any]] = []
    for i, a in enumerate(chords):
        sa = {h.get("stem_id") for h in a["noteheads"]}
        if None in sa or not sa:
            continue
        for b in chords[i + 1:]:
            sb = {h.get("stem_id") for h in b["noteheads"]}
            if None in sb or not sb or sa & sb:
                continue
            widths = [h["bbox"][2] for h in a["noteheads"] + b["noteheads"] if h.get("bbox")]
            tol = (sum(widths) / len(widths)) if widths else 30.0
            if abs(float(a["x_position"]) - float(b["x_position"])) > tol:
                continue
            da = {h.get("stem_direction") for h in a["noteheads"]} - {None}
            db = {h.get("stem_direction") for h in b["noteheads"]} - {None}
            if "up" in da | db and "down" in da | db and da != db:
                continue            # opposite decided stems: `_divisi_pairs` owns it
            ya = sum(_head_y(h) for h in a["noteheads"]) / len(a["noteheads"])
            yb = sum(_head_y(h) for h in b["noteheads"]) / len(b["noteheads"])
            low = a if ya > yb else b
            ra = {h.get("stem_direction_read") for h in a["noteheads"]}
            rb = {h.get("stem_direction_read") for h in b["noteheads"]}
            if {frozenset(ra), frozenset(rb)} == {frozenset({"up"}), frozenset({"down"})}:
                low = a if ra == {"down"} else b         # r5 rule B: the down stem is player 2, wherever its head stands
            if not any(low is x for x in lower):
                lower.append(low)
    if not lower:
        return None
    # ROADMAP 2.314 r5 (rule B: up = player 1, down = player 2): a note standing alone whose stem was read DOWN is the lower player's,
    # in voice 2 (placed in time, it speaks for both where nothing stands beside it); an up or unread stem stays in voice 1 as before
    for e in events:
        if (e.get("kind") == "chord" and e.get("noteheads") and not any(e is x for x in lower)
                and {h.get("stem_direction_read") for h in e["noteheads"]} == {"down"}
                and not any(abs(float(e["x_position"]) - float(x["x_position"])) <= _head_tol(e, x) for x in chords if x is not e)):
            lower.append(e)
    rests = [e for e in events if e.get("kind") == "rest"]
    v1 = [e for e in events if not any(e is x for x in lower)]
    v2 = sorted(lower + rests, key=lambda e: e["x_position"])
    return [v1, v2]


def _head_tol(a: Dict[str, Any], b: Dict[str, Any]) -> float:
    widths = [h["bbox"][2] for h in list(a.get("noteheads") or ()) + list(b.get("noteheads") or ()) if h.get("bbox")]
    return (sum(widths) / len(widths)) if widths else 30.0


def _head_y(h: Dict[str, Any]) -> float:
    b = h.get("bbox") or [0, 0, 0, 0]
    return b[1] + b[3] / 2.0


def _recorded_voice_split(rec: Record, run: StaffRun, cell_index: int,
                          events: List[Dict[str, Any]],
                          why: Optional[List[str]] = None
                          ) -> Optional[List[List[Dict[str, Any]]]]:
    """`Q.VOICES`' own split of this bar's events (see `_voice_split`).

    ⚠️ THE RECORD'S DECISION, NOT A SECOND SPLIT. `adjudicate_voices` calls
    `voicing.split_events_into_voices` and records the answer as GLYPH lists;
    re-running the splitter here would be a second copy of a rule nothing
    forces to agree with the first, which is how the staged and legacy
    `<backup>` arithmetic would come apart.

    ⚠️ AN EVENT GOES WHERE ITS GLYPHS GO, and a REST goes in EVERY stream --
    that is the convention the verdict names in `rests_in_every_voice`, and
    it is why this is a cover rather than a partition. An event whose glyphs
    the verdict does not mention (the exporter writes only the notes it
    could) falls to voice 1, which is where `split_events_into_voices` puts
    an unknown-direction event too.
    """
    why = [] if why is None else why
    v = rec.verdict(Q.VOICES, R_cell_key(run, cell_index))
    if not v or v["outcome"] != "decided":
        return None
    value = v["value"] or {}
    if int(value.get("n_voices") or 1) < 2:
        return None
    streams = [set(vs) for vs in (value.get("voices") or [])]
    if len(streams) < 2:
        why.append("the_verdict_names_fewer_than_two_streams")
        return None
    # ⚠️⚠️ A REST MAY BE IN EVERY STREAM. NOTHING ELSE MAY, AND THIS BAR IS
    # REFUSED WHERE SOMETHING ELSE IS -- found by the accounting control on the
    # second document this ran against, not by review.
    #
    # `Q.VOICES` partitions `Q.EVENT`'s groups, and `Q.EVENT` groups every
    # notehead the record READ; this function's `events` come from
    # `group_chords_in_measure`, which groups only the ones the exporter can
    # WRITE. So the two groupings need not agree, and a chord the exporter
    # formed can span two of the record's streams -- writing every one of its
    # notes TWICE. Measured on Litolff `984073` p1-3: **7 chord events**, three
    # of three notes and four of two, which is the 17 extra the balance
    # reported to the unit (1880 written against 1863 in the log).
    #
    # ⚠️ THE REFUSAL IS THE POINT, NOT A MAJORITY VOTE. Picking the stream
    # holding most of the chord's notes would be the EXPORTER deciding a
    # question the record did not answer -- the same overreach as collapsing a
    # narrowed duration by argmax, which this module refuses one screen up. A
    # bar it cannot place is written as one voice and COUNTED.
    if v.get("reason") == PLAYERS_APART_AT_A_REST:
        # ROADMAP 2.572: the rest rule's split is written only through the wind bar's own lines (`_wind_column_streams`, placed in time); a
        # bar EXPORT gave back (a tie into another line, not placeable, adds up today) is written as it was before the rule
        why.append("players_apart_bar_given_back")
        return None
    in_both = set(value.get("rests_in_every_voice") or ())
    out: List[List[Dict[str, Any]]] = [[] for _ in streams]
    for ev in events:
        glyphs = {d.get("glyph") for d in (ev.get("noteheads") or [])}
        rest = ev.get("rest") or {}
        if rest.get("glyph"):
            glyphs.add(rest["glyph"])
        indices = {_glyph_index(g) for g in glyphs if g}
        hit = [i for i, s in enumerate(streams) if indices & s]
        if len(hit) > 1 and not indices <= in_both:
            why.append("event_straddles_two_streams")
            return None
        for i in hit:
            out[i].append(ev)
        if not hit:
            out[0].append(ev)
    if voices_placed_by_x_enabled():
        # ROADMAP 2.439 (2): a recorded stream that receives nothing of its own -- only the rests every voice shares -- and whose own marks are
        # all another staff's heads (seen in this bar's crop, `Q.GLYPH_OWNER` decided elsewhere) is no voice of THIS staff: written, it is a
        # phantom voice holding a copy of the other voice's rest at onset 0. Never where one of its marks was refused for this staff (a real
        # note we could not write keeps the bar red).
        for i, s in enumerate(out):
            own = [e for e in s if not (e.get("kind") == "rest"
                                        and _glyph_index((e.get("rest") or {}).get("glyph") or "") in in_both)]
            if not own and _stream_is_another_staffs(rec, run, cell_index, streams[i] - in_both):
                why.append("a_stream_is_another_staffs_heads")
                return None
    if any(not s for s in out):
        # ⚠️ A STREAM THE EXPORTER COULD NOT FILL IS NO SPLIT AT ALL. The
        # verdict saw two voices among the notes it READ; if every note of
        # one of them was dropped on the way out, writing an empty
        # `<backup>`-separated voice puts a `<backup>` in the file for
        # nothing.
        why.append("a_stream_has_no_written_note")
        return None
    return out


def _glyph_index(key: str) -> Optional[int]:
    try:
        return int(str(key).rsplit("/", 1)[-1])
    except (TypeError, ValueError):
        return None


def _stream_is_another_staffs(rec: Record, run: StaffRun, cell_index: int, indices) -> bool:
    """ROADMAP 2.439: every glyph of this bar named (by index) is owned by ANOTHER staff -- `Q.GLYPH_OWNER` DECIDED to a staff that is not
    this one. False for an empty set, or where any glyph has no decided owner or is this staff's own."""
    here = f"staff/{run.page}/{run.system}/{run.staff}"
    indices = [i for i in indices if i is not None]
    if not indices:
        return False
    for i in indices:
        v = rec.verdict(Q.GLYPH_OWNER, f"glyph/{run.page}/{run.system}/{run.staff}/{cell_index}/{i}")
        if not v or v.get("outcome") != "decided" or not v.get("value") or v.get("value") == here:
            return False
    return True


def R_cell_key(run: StaffRun, cell_index: int) -> str:
    return f"cell/{run.page}/{run.system}/{run.staff}/{cell_index}"


def _annotate_beams_for(rec: Record, run: StaffRun, cell_index: int,
                        stream: List[Dict[str, Any]],
                        counters: Dict[str, int]) -> None:
    """Give one voice's events their `beam_states`, in place.

    ROADMAP 2.319 (Sean 2026-11-13: no old reader beside the new one; 2026-11-18: join and separate by INK, never by box). WHICH NOTES SHARE A
    BEAM IS READ FROM THE ONE BEAM COUNT'S STROKES, END TO END: a beam joins the stems whose ink it meets. Each note's duration verdict carries the
    beam ink its stem hangs on (`beam_strokes`, `Q.STROKE` row ids, `rhythm._one_beam_count`); two neighbouring notes of one voice are in one beam
    group exactly where their stems hang on the same beam ink. Both sides of the boundary: a note whose stem carries no counted beam -- a flagged
    note, an unstemmed head, a note the count could not read -- is never put in a group, and breaks a run as a rest does (Sean 2026-10-22: "if
    there is a flag it should be treated as a flag"); two beamed notes side by side whose stems hang on different beam ink (two groups in one bar,
    a neighbour staff's beam) are two groups. Replaces the bar-crop reader's strokes (`Q.BEAM_STROKE`, reader `cv_lines`) and its box picker,
    and the flagged-note exception built on its join (2.306 r14), which the shared ink now says structurally.

    The level structure inside a group (begin/continue/end, hooks) is written per level as `_legacy._mark_run` writes it, from each note's own
    written value (`beam_levels`). A group of one note writes no beam: the note keeps its value and is engraved flagged."""
    if not stream:
        return
    ink = [_beam_ink_of_event(rec, ev) if ev.get("kind") != "rest" else frozenset() for ev in stream]

    def levels(ev: Dict[str, Any]) -> int:
        hs = ev.get("noteheads") or []
        return int(hs[0].get("beam_levels") or 0) if hs else 0

    # 2.319 r2: a note whose stem the one beam count could not find in the ink (`state` silent) cannot say whether a beam meets it ("cannot tell" is
    # never "no beam", rule 8), so it neither joins a group nor breaks one: it is passed over as a rest is. Litolff p4 1/8/5: a box on the end of a
    # five-note beam, read as a head with no stem, cut the beam's last note off into a flagged eighth. Never passes over a note whose stem was read.
    passed = [ev.get("kind") == "rest" or _beam_count_silent(rec, ev) for ev in stream]
    for members in groups_sharing_beam_ink([None if p else levels(ev) for ev, p in zip(stream, passed)], ink):
        counters["beam_groups_from_the_one_count"] += 1
        top = max(levels(stream[i]) for i in members)
        for level in range(1, top + 1):
            run: List[int] = []
            for i in members + [None]:
                if i is not None and levels(stream[i]) >= level:
                    run.append(i)
                    continue
                if run:
                    _legacy._mark_run(stream, run, level, members)
                run = []


def groups_sharing_beam_ink(levels: Sequence[Optional[int]], ink: Sequence[frozenset]) -> List[List[int]]:
    """2.319: the beam groups of one voice, as index lists: runs of NEIGHBOURING notes each carrying a beam level whose stems hang on shared beam
    ink (a beam joins neighbouring stems: each note must share ink with the note before it). A rest (`None`) is never a member and lets the run go
    on -- a beam over a rest is the same beam ink at the stems either side of it; a note with no level or no beam ink (a flagged note) ends the
    run; a run of one is no group. Pure."""
    groups: List[List[int]] = []
    cur: List[int] = []
    cur_ink: frozenset = frozenset()
    for i, (lv, k) in enumerate(zip(levels, ink)):
        if lv is None:
            continue
        beamed = lv >= 1 and bool(k)
        if beamed and cur and (k & cur_ink):
            cur.append(i)
            cur_ink = k
            continue
        if len(cur) >= 2:
            groups.append(cur)
        cur, cur_ink = ([i], k) if beamed else ([], frozenset())
    if len(cur) >= 2:
        groups.append(cur)
    return groups


def _adjudicated_duration_detail(rec: Record, glyph: Optional[str]) -> Optional[Dict[str, Any]]:
    """The detail of the duration verdict that carries the beam reading (`beam_strokes`) for a head: the live verdict, followed back through what
    superseded it to the ADJUDICATE verdict. None where the head has no such verdict."""
    v = rec.verdict(Q.DURATION, glyph) if glyph else None
    seen = set()
    while v is not None and v.get("id") not in seen:
        seen.add(v.get("id"))
        d = v.get("detail") or {}
        if "beam_strokes" in d:
            return d
        v = rec.verdict_by_id(v["supersedes"]) if v.get("supersedes") else None
    return None


def _beam_count_silent(rec: Record, ev: Dict[str, Any]) -> bool:
    """2.319 r2: every head of the event was read by the one beam count and NONE of them had a stem it could find in the ink (`one_beam_count`
    state `silent`): the count cannot tell whether a beam meets this note. False where any head's stem was read, or where no head was read."""
    states = []
    for h in ev.get("noteheads") or ():
        d = _adjudicated_duration_detail(rec, h.get("glyph") or h.get("beam_ink_of"))
        if d is None or "one_beam_count" not in d or d.get("beam_evidence") == "flag" or d.get("flags_attached"):
            return False                # not read, or a flag was read on its stem: a flagged note breaks a beam as ever
        states.append((d.get("one_beam_count") or {}).get("state"))
    return bool(states) and all(s == "silent" for s in states)


def _beam_ink_of_event(rec: Record, ev: Dict[str, Any]) -> frozenset:
    """2.319: the beam ink (`Q.STROKE` row ids) the event's stem hangs on: the union over its heads (a chord shares one stem) of the `beam_strokes`
    the duration reader filed. The ADJUDICATE verdict carries it; a later EVALUATE / INFER verdict that superseded it is followed back to it."""
    out: set = set()
    for h in ev.get("noteheads") or ():
        d = _adjudicated_duration_detail(rec, h.get("glyph") or h.get("beam_ink_of"))   # a condensed copy carries its source head's key apart
        if d is not None:
            out.update(d.get("beam_strokes") or ())
    return frozenset(out)


def _measure_xml(rec: Record, run: StaffRun, cell_index: int,
                 events: List[Dict[str, Any]], divisions: int,
                 counters: Dict[str, int],
                 split: Optional[Tuple[Optional[List[List[Dict[str, Any]]]],
                                       List[str]]] = None) -> List[str]:
    """One bar's notes — one voice, or two separated by a `<backup>`.

    ⚠️ `split` IS `_voice_split`'s ANSWER, COMPUTED ONCE BY THE CALLER, and it
    exists because ROADMAP 2.8 has to know the voices BEFORE it knows whether
    to render the bar at all — a bar is held out per VOICE. Re-running the
    split here would be a second call of a function whose `why` list feeds
    counters, i.e. two chances to disagree about one bar. Passing None keeps
    the old self-contained behaviour for a caller that has not split yet.

    ⚠️⚠️ THE STAGED PATH WROTE `<voice>1</voice>` ON EVERYTHING UNTIL
    2026-09-10, and that was not merely a simplification: `_paired_spans` takes
    a `voice_of` map to refuse an arc whose ends land in different streams —
    because such an arc is UNPAIRED at both ends and makes the file invalid —
    and this exporter passed it an EMPTY dict. The rule was present, inert,
    and indistinguishable from one that had run and found nothing.
    """
    # ⚠️ THE REASONS ARE COUNTED APART, because their repairs differ: an
    # event straddling two streams is two GROUPINGS disagreeing, while a
    # stream with no written note is a bar whose notes the exporter dropped.
    # A single "refused" total would send the next reader to the wrong place.
    if split is None:
        why: List[str] = []
        streams = _voice_split(rec, run, cell_index, events, why)
    else:
        streams, why = split
    # ⚠️⚠️ PER VOICE, AND THAT IS NOT A DETAIL. `annotate_beams`' own docstring
    # says it "must be called PER VOICE": two voices interleave in x, so a run
    # computed across both is broken by the other voice's notes. The split is
    # already done here, which is why the call belongs at this seam and not in
    # `_place_notes`.
    for stream in (streams if streams is not None else [events]):
        _annotate_beams_for(rec, run, cell_index, [e for e in stream if e.get("kind") not in _NOT_A_PRINTED_MARK], counters)
    # ⚠️ ROADMAP 2.1b. Whether this bar's notes are the doubled Contrabass
    # copy of a condensed staff, so the render sites below can count each
    # written note under `notes_doubled_to_condensed_slot` as well as under
    # its own family -- the note is written TWICE and the accounting
    # EQUALITY (`to_musicxml`'s `Unbalanced` control) needs the extra copy
    # named, not merely absorbed.
    doubled = bool(run.condensed_from)
    if streams is None:
        for reason in why:
            counters["two_voice_bars_refused_" + reason] += 1
        lines, _units = _measure_events_xml(events, divisions, counters,
                                            doubled=doubled)
        return lines
    counters["two_voice_bars"] += 1
    if DIVISI_FROM_EXPORTER_STEMS in why:
        counters["two_voice_bars_from_exporter_stems"] += 1
    out, units = _measure_events_xml(streams[0], divisions, counters,
                                     voice=1, doubled=doubled)
    if units > 0:
        out.append("      <backup>\n"
                   f"        <duration>{units}</duration>\n"
                   "      </backup>")
    second, _ = _measure_events_xml(streams[1], divisions, counters, voice=2,
                                    doubled=doubled)
    out.extend(second)
    # ⚠️ THE DUPLICATED RESTS ARE COUNTED, because the note-accounting control
    # is an EQUALITY and a rest written once per voice would break it for
    # correct behaviour. Naming the duplicate is what keeps the control able
    # to fail for the right reason.
    shared = [ev for ev in streams[1] if ev.get("kind") == "rest"
              and any(ev is other for other in streams[0])]
    # ROADMAP 2.175: not on a doubled copy -- its rests are already subtracted under `notes_doubled_to_condensed_slot`
    # (a rest written in both voices of a doubled copy would be taken out twice)
    if not doubled:
        counters["rests_duplicated_across_voices"] += len(shared)
    # ⚠️ AND THE MARKS ON IT, for the same reason. A fermata on a shared rest
    # produces TWO `<fermata>` elements from ONE mark, which would make
    # `fermata_balance` -- `written + not_written <= marks_in_log` -- go False
    # for correct behaviour. Counting the duplicate is what keeps that control
    # able to fail for the RIGHT reason. Found by predicting it and writing
    # the test, not by a page: no bar of the measured document holds one.
    counters["fermatas_duplicated_across_voices"] += sum(
        1 for ev in shared if (ev.get("rest") or {}).get("fermata"))
    return out


#: ROADMAP 2.8's refusal. A notehead or rest in a bar whose durations do not
#: sum to the meter in force: the bar is HELD OUT (Sean, 2026-09-23 --
#: *"hold out -- I want to know what we are getting correct"*) and every event
#: in it is counted here, so the accounting EQUALITY still balances.
_BAR_SUM_REFUSAL = "bar_does_not_add_up"

#: ROADMAP 2.4c's refusal. A bar we WOULD otherwise write as read carries a
#: decided `Q.UNREAD_MARK` -- ink no detection explains, notehead-sized, at a
#: column another staff of the system corroborates. The SAME hold-out branch
#: 2.8 built for a bar whose durations do not sum to the meter: nothing pads,
#: trims or invents a pitch for the mark, and the bar's own read events are
#: counted here rather than written, because a bar that MIGHT be missing a
#: note must not export looking complete (CLAUDE.md rule 8: a fallback never
#: converts "cannot tell" into an answer, not even "clean").
_MARK_REFUSAL = "possibly_unread_mark"

#: ⚠️⚠️ MANAGER REVIEW, 2026-09-28: RECORD-ONLY UNTIL PRINT-CHECKED.
#: `notehead_precision.UNLADDERED_SHIPS`'s own pattern -- a MODULE CONSTANT,
#: never an env flag, because CLAUDE.md's flag discipline is for a code path
#: meant to ship switchable at runtime, and this one is not: it waits on a
#: measurement (rule 5, "print before default"), not a deployment choice.
#: `benchmarks/omr-ink-gather-2026-09/FINDINGS.md` SS13.3b: 6 of 6 Breitkopf
#: crops cut for this decision are printed direction-word TEXT, not notes,
#: and a held-out bar throws away the notes that WERE read correctly in it
#: -- so the hold-out may not run live before the text guard (SS13.9) is
#: built and priced. With this False (the default), `Q.UNREAD_MARK`'s
#: verdicts still reach the file: `mark is not None` is still computed and
#: reported below (`bars_with_a_possible_unread_mark`, `report[
#: "possibly_unread_mark"]`) for every bar, so `status_census`/the coverage
#: report can say "N bars carry a possible unread mark" -- but the bar's own
#: notes are written EXACTLY as they would be with no mark at all, because
#: rule 8 cuts the other way here too: converting "the file might be wrong"
#: into "the file discards correct notes" is its own unearned certainty.
#: `test_staged_unread_mark.py::TestExport` flips this constant in-process
#: to prove the hold-out branch still works when it is finally trusted.
UNREAD_MARK_HOLDS_OUT = False


#: ROADMAP 3.5 (CLAUDE.md SS1's definition of done: "every bar the reader
#: could not read is MARKED as unread and never invented"; rule 8: "a
#: fallback never converts 'cannot tell' into an answer ... not into a whole
#: rest that means silence"). `color` is a standard MusicXML attribute on
#: `<note>` (a notation program that ignores it still shows the withheld
#: `measure="yes"`; one that reads it shows every hold-out reason the same
#: red, and the `<direction>` above the staff says which).
#:
#: CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: red, and these
#: exact three words, is a guess at what reads clearly to Sean, not a
#: measurement -- he may rename any of them. Nothing downstream reads the
#: STRING; only whether a bar took this branch at all is counted
#: (`report["unread_bar_marks"]`).
UNREAD_BAR_MARK_COLOR = "#D00000"


def unread_slur_numbers(ev: Optional[Dict[str, Any]], field: str = "unread_slur_numbers") -> List[int]:
    """ROADMAP 2.595 r3: the slur numbers an event starts (`field` "unread_slur_stop_numbers": stops) that are arcs with their kind unread
    (`OMR_ARC_UNREAD_KIND_DRAWN`; set in `_pair_arcs` on the head)."""
    if not ev:
        return []
    nums = list(ev.get(field) or ())
    for h in ev.get("noteheads") or ():
        nums += [k for k in (h.get(field) or ()) if k not in nums]
    return nums


def _dashed_unread_slurs(ev: Optional[Dict[str, Any]], xml: str) -> str:
    """ROADMAP 2.595 r3 (`OMR_ARC_UNREAD_KIND_DRAWN`): a slur START on this note whose kind is unread is written dashed, in the unread red -- the MusicXML twin of
    LilyPond's `\\slurDashed` in that colour. The legacy note writer is called unchanged; only its `<slur ... type="start"/>` for those numbers is retouched. No other
    note's text changes (a file with no such arc is byte-identical)."""
    for num in unread_slur_numbers(ev):
        xml = xml.replace('<slur number="%d" type="start"/>' % num,
                          '<slur number="%d" type="start" line-type="dashed" color="%s"/>' % (num, UNREAD_BAR_MARK_COLOR))
    for num in unread_slur_numbers(ev, "unread_slur_stop_numbers"):
        xml = xml.replace('<slur number="%d" type="stop"/>' % num,
                          '<slur number="%d" type="stop" line-type="dashed" color="%s"/>' % (num, UNREAD_BAR_MARK_COLOR))
    if _INK_GUESS_IDS and 'id="rg-arc-guess-' in xml:
        # ROADMAP 2.637: a slur whose kind is unread AND that 2.637's ink guess coloured blue first: the unread red stands (its id is kept)
        for role, field in (("start", "unread_slur_numbers"), ("stop", "unread_slur_stop_numbers")):
            for num in unread_slur_numbers(ev, field):
                def _red(m_):
                    return ('<slur color="%s" id="%s" number="%d" type="%s" line-type="dashed"/>' % (UNREAD_BAR_MARK_COLOR, m_.group(1), num, role)
                            if m_.group(1) in _INK_GUESS_IDS else m_.group(0))
                xml = re.sub(r'<slur color="%s" id="([^"]+)" number="%d" type="%s"/>' % (re.escape(GUESS_COLOR), num, role), _red, xml)
    return xml

def seen_slur_numbers(ev: Optional[Dict[str, Any]], field: str = "seen_slur_numbers") -> List[Tuple[int, str]]:
    """ROADMAP 2.621: `(number, run)` of the slurs this event starts (`field` "seen_slur_stop_numbers": stops) that are arc lines seen and not joined
    (`OMR_ARC_SEEN_NOT_JOINED_DRAWN`; set by `_draw_seen_not_joined` on the head)."""
    if not ev:
        return []
    out: List[Tuple[int, str]] = []
    for d in [ev] + [h for h in (ev.get("noteheads") or ()) if isinstance(h, dict)]:
        for num, run in (d.get(field) or ()):
            if (int(num), str(run)) not in out:
                out.append((int(num), str(run)))
    return out


def seen_arc_element_id(run: str, role: str) -> str:
    """ROADMAP 2.621: the `id=` of a seen-not-joined curve's `<slur>` -- its run and side (the `reengrave:guessed` record of its words names the run)."""
    return "rg-arc-seen-%s-%s" % (re.sub(r"[^A-Za-z0-9_.-]", "", run), role)


def _dashed_seen_slurs(ev: Optional[Dict[str, Any]], xml: str, counters: Optional[Dict[str, int]] = None) -> str:
    """ROADMAP 2.621 (`OMR_ARC_SEEN_NOT_JOINED_DRAWN`): a slur this note starts or stops that is an arc line seen and not joined is written DASHED in the
    GUESS blue, with its own id -- told apart from 2.595's dashed unread RED curve by its colour. Retouched BEFORE `mark_guessed_note_xml` (whose blue
    marking takes only an element with no colour), so it never takes this element. A file with no such curve is byte-identical."""
    for role, field in (("start", "seen_slur_numbers"), ("stop", "seen_slur_stop_numbers")):
        for num, run in seen_slur_numbers(ev, field):
            old = '<slur number="%d" type="%s"/>' % (num, role)
            if old not in xml:
                if counters is not None:
                    counters["seen_arc_slur_element_not_found"] += 1
                continue
            xml = xml.replace(old, '<slur number="%d" type="%s" line-type="dashed" color="%s" id="%s"/>'
                              % (num, role, GUESS_COLOR, seen_arc_element_id(run, role)), 1)
    return xml


def _seen_arc_word_xml(guess: Dict[str, Any], indent: str = "      ") -> str:
    """ROADMAP 2.621: the blue words at a seen-not-joined curve's first note, and the `<other-direction>reengrave:guessed {json}` twin keeping the
    notes considered at each end and the kind's two candidates (as a guessed word or dynamic keeps its candidates, `_word_guess_xml`)."""
    body = json.dumps(guess, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)
    body = body.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (f'{indent}<direction placement="above">\n'
            f"{indent}  <direction-type>\n"
            f'{indent}    <words color="{GUESS_COLOR}">{_legacy._xml_escape(str(guess.get("word") or _arc_seen.WORD))}</words>\n'
            f"{indent}  </direction-type>\n"
            f"{indent}  <direction-type>\n"
            f"{indent}    <other-direction>reengrave:guessed {body}</other-direction>\n"
            f"{indent}  </direction-type>\n"
            f"{indent}</direction>")


#: The eventless branch (`_part_xml`'s `elif not events:`) has no refusal
#: name of its own -- nothing was ever DECIDED there to refuse, which is
#: exactly why it is the "unread" case rather than a "held" one. A TACET
#: bar (`_pad_tacet_span`) and a DECIDED whole-bar rest never reach this
#: table at all: both are a bar we READ as silent, not one we could not
#: read, and `_part_xml`'s own docstring is where that distinction is made.
UNREAD_BAR_MARK_REASON_UNREAD = "unread"

#: ONE TABLE for every hold-out reason this exporter can print, so a reader
#: finds every word by reading this dict once (rule 9: nothing here is
#: restated anywhere else) and every call site dresses its bar identically.
#: Keyed by the SAME refusal name the accounting already uses
#: (`_BAR_SUM_REFUSAL`, `_MARK_REFUSAL`, both defined above) or, for a bar we
#: read nothing in at all, `UNREAD_BAR_MARK_REASON_UNREAD`.
#:
#: ⚠️ ONE WORD ON THE PAGE FOR EVERY REASON (Sean, 2026-09-28: *"Shorten to
#: unread"*). A bar held because it does not add up is a bar we could not
#: read, and three stacked phrases over a crowded system were illegible. The
#: REASON is not lost: it stays keyed here and in the accounting
#: (`report["unread_bar_marks"]`, the web panel), just not printed.
#: ROADMAP 2.12k. A DIFFERENT fact from the three above -- those are bars we
#: emptied because we could not vouch for what is in them; this is a bar we
#: WROTE AS READ, with its own real notes, that sits right after a printed
#: meter change this document independently confirmed (a corroborated
#: cautionary, `adjudicators.rhythm.METER_RETURN_NOT_READ_REASON`) and whose
#: own printed RETURN we never read. It is put in this SAME table anyway
#: (rather than a second one) per that table's own promise -- "a reader finds
#: every word by reading this dict once" -- even though the render site that
#: consumes it (`_meter_return_marker`/`_meter_return_direction_xml`, below)
#: is not `_marked_empty_measure`, because this bar is not emptied.
#:
#: CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: `"meter?"`,
#: like `UNREAD_BAR_MARK_COLOR`'s red, is a guess at what reads clearly to
#: Sean (the brief itself offers `"meter?"` or `"unread meter"`) -- he may
#: rename it.
UNREAD_BAR_MARK_WORDS: Dict[str, str] = {
    UNREAD_BAR_MARK_REASON_UNREAD: "unread",
    _BAR_SUM_REFUSAL: "unread",
    _MARK_REFUSAL: "unread",
    METER_RETURN_NOT_READ_REASON: "meter?",
}


def _marked_empty_measure(reason: str, time_sig: Optional[Dict[str, Any]],
                          divisions: int,
                          directions: Optional[List[Tuple[float, str, str]]],
                          indent: str,
                          counters: Optional[Dict[str, int]] = None
                          ) -> List[str]:
    """`_legacy._mxl_empty_measure`, with the placeholder rest MARKED.

    ROADMAP 3.5. LEGACY's own renderer is reused UNCHANGED (CLAUDE.md SS3:
    legacy is frozen, no new mechanism there) -- this calls it exactly as
    every caller below always has, and only POST-PROCESSES the lines it
    returns, here, in STAGED code: the `<note>` line gains a `color`
    attribute, and a `<direction placement="above">` naming WHY is
    prepended so a reader opening the file sees the word before the rest
    it explains.

    ⚠️ EVERY CALLER OF THIS FUNCTION IS A BAR THIS READER REFUSES TO VOUCH
    FOR. A bar read as a DECIDED whole-bar rest, or a part's printed TACET
    span, is a different fact (we READ silence, rather than failing to
    read) and takes `_legacy._mxl_empty_measure` directly, unmarked --
    that is the control this roadmap item names.

    ⚠️ THE MARKER IS NOT A `directions` ENTRY, and must never become one.
    `_count_directions` and `direction_balance` (SS `report["direction_
    balance"]`) read exactly the list this bar's CELL gathered off the
    page; folding the marker into that list would inflate `direction_words`
    by a fact about the EXPORT rather than about the page, and the balance
    would report a word nobody read. It is counted separately
    (`counters["unread_bar_marks_written"]`), asserted below in
    `to_musicxml` to equal the three reasons summed, and never touches
    `direction_words` or `dynamics`.
    """
    # ⚠️⚠️ SEAN, 2026-10-14: *"use the bracket for held bars too"* (ROADMAP
    # 2.117). A bar we could not read is an empty red bracket labelled with
    # the word over an INVISIBLE `<forward>` of the bar's length -- NO
    # `<rest>`, because a rest, even red, reads as silence (rule 8). The
    # legacy renderer still sizes the bar and carries the marks; its final
    # element (the whole-bar rest) is the one thing dropped.
    # ⚠️ ROADMAP 2.658 (Sean 2026-12-25, "Yes repair"). LEGACY's `_mxl_direction`
    # knows only `dynamics` and `words`; any other kind it writes as
    # `<other-dynamics>` with the RAW payload, so a guessed or unread word in a bar
    # with no notes came out as internal code text. Every direction goes through
    # STAGED's own writer `_direction_xml` (which hands `dynamics`/`words` to LEGACY
    # unchanged, byte for byte, and writes `marking`, `dynamics_guess`,
    # `words_guess`, `words_unread` as a bar with notes writes them: a guess blue
    # with its candidates, an unread word red), ordered by x as LEGACY orders them,
    # ahead of the placeholder. LEGACY is still the one that sizes and writes the
    # bar's own rest line. The red bar marker is NOT a direction and stays out.
    marks = sorted(((x, _direction_xml(kind, text, indent))
                    for x, kind, text in (directions or [])),
                   key=lambda m: m[0])
    lines = [xml for _x, xml in marks] + _legacy._mxl_empty_measure(
        time_sig, divisions, None, indent)
    beats = _legacy._mxl_measure_rest(time_sig)[0]
    units = int(round(beats * divisions))
    word = UNREAD_BAR_MARK_WORDS.get(reason, reason)
    if counters is not None:
        counters["unread_bar_marks_written"] += 1
    return lines[:-1] + _gap_xml(units, 1, indent, word)


#: ROADMAP 2.12k. `_meter_return_marker` reads `Q.METER`'s FULL verdict (not
#: `Record.value`, which returns `None` for anything but a decided outcome --
#: this fact lives on an ABSTENTION and would be invisible through that
#: door), so it goes through `Record.verdict` directly.
def _meter_return_marker(rec: Record, run: "StaffRun") -> Optional[int]:
    """The CELL index of this system's unread meter return, or None.

    ⚠️ FIRST STAFF OF THE SYSTEM ONLY (`run.staff == 0`). Sean's convention
    (CLAUDE.md SS10) prints a meter once per system, on every staff alike; a
    fact ABOUT the system is marked once, at the top, the same way a single
    rehearsal letter governs a whole system rather than being repeated on
    each of a conductor's 12-14 staves. A caller on any other staff of the
    same system gets `None` and renders that bar exactly as it would with no
    finding at all.

    ⚠️ RETURNS A CELL INDEX, NOT A METER. `adjudicators.rhythm` never asserts
    what the return prints (rule 8) -- only that this system's own carry,
    informed by a corroborated cautionary, could not be sustained past its
    own confirmed opening (cell 0), so cell `METER_RETURN_MARK_CELL` is the
    first bar our own reading does not cover.
    """
    if run.staff != 0:
        return None
    v = rec.verdict(Q.METER, f"system/{run.page}/{run.system}")
    if not v or v.get("reason") != METER_RETURN_NOT_READ_REASON:
        return None
    detail = v.get("detail") or {}
    at_cell = detail.get("at_cell")
    return int(at_cell) if at_cell is not None else None


def _meter_unread_marker(rec: Record, run: "StaffRun") -> Optional[int]:
    """ROADMAP 2.348 (a): the CELL index (always 0) of this system's first bar when the system's meter verdict is NOT decided
    (abstained or narrowed, every reason but `meter_return_not_read`, which `_meter_return_marker` already marks), else None.

    STAGED EXPORT. Such a system files no meter, so bar 0 carries no `<time>` and the file wrote a bare `<attributes>` block there
    (restating key and clef in every part) with nothing saying the meter was never read. Marked by the SAME red `meter?` as an
    unread return (the word comes from `UNREAD_BAR_MARK_WORDS[METER_RETURN_NOT_READ_REASON]`); nothing is written into `<time>`
    that was not decided. First staff of the system only, like `_meter_return_marker`: a fact about the system is marked once.
    Never: a decided meter marked; a system whose bar 0 does have a meter (`meter_at`) marked.
    """
    if run.staff != 0:
        return None
    v = rec.verdict(Q.METER, f"system/{run.page}/{run.system}")
    if not v or v.get("outcome") == "decided" or v.get("reason") == METER_RETURN_NOT_READ_REASON:
        return None
    if meter_at(run.meter, 0) is not None:
        return None
    return 0


def _meter_return_direction_xml(indent: str) -> str:
    """The `<direction>` ROADMAP 2.12k prepends to a bar it does NOT empty.

    ⚠️ NOT `_marked_empty_measure`. That helper post-processes `_legacy.
    _mxl_empty_measure`'s OWN rest line -- there is no rest here to colour,
    because this bar's real notes are written exactly as read (the brief's
    own words: "if the bar has notes, add a marker without emptying it").
    So only the `<direction>` half of that mechanism is reused; the word
    comes from the SAME table (`UNREAD_BAR_MARK_WORDS`) so the two markers
    can never print a different word for the same reason.
    """
    word = UNREAD_BAR_MARK_WORDS[METER_RETURN_NOT_READ_REASON]
    return (f'{indent}<direction placement="above">\n'
           f"{indent}  <direction-type>\n"
           f'{indent}    <words color="{UNREAD_BAR_MARK_COLOR}">'
           f"{_legacy._xml_escape(word)}</words>\n"
           f"{indent}  </direction-type>\n"
           f"{indent}</direction>")


def _event_units(ev: Dict[str, Any], divisions: int) -> int:
    """How far ONE event advances this voice's cursor, in `<duration>` units.

    ⚠️⚠️ THE ONE COPY, AND THAT IS THE WHOLE REASON IT IS A FUNCTION.
    `_measure_events_xml` accumulates the figure `<backup>` is written from by
    calling this, and ROADMAP 2.8's bar-sum test (`_bar_holds_out`) compares
    the SAME number against the meter -- so the arithmetic the file holds and
    the arithmetic the check reasons about cannot come apart. Two spellings
    would be two rules nothing forces to agree, which is the duplicated-rule
    fault `build_sheet.py`'s stale copy of `_place_notes`' refusals already
    cost this project once.

    ⚠️⚠️ A CHORD IS ONE EVENT -- CLAUDE.md §10's double-counting trap. Its
    members share one x and one stem and only the first `<note>` advances
    MusicXML's cursor; summing per NOTEHEAD is exactly the fault that made the
    old bar-sum check silently double-count every chord. That is why this
    takes an EVENT and never a head.

    ⚠️ A TUPLET SCALES THE TIME AND LEAVES THE WRITTEN VALUE ALONE, so the
    ratio is applied here exactly as it is applied to the `<duration>` written
    below: three triplet eighths occupy one quarter, not three. `_divisions`
    is an LCM for this reason, so the scaled value is a whole number of units.

    ⚠️ `max(1, ...)`, copied from the render rather than improved on: a
    `<duration>` of 0 is not legal, and the check must reason about the number
    the file WILL hold, not the one the arithmetic would prefer.
    """
    if ev.get("kind") in (FORWARD_KIND, UNISON_COPY_KIND):      # ROADMAP 2.314 r3 / 2.323: a voice's unprinted stretch, counted in its voice's time
        return int(ev["units"])
    if ev.get("kind") == "rest":
        return max(1, int(round(float(ev["duration_beats"]) * divisions)))
    heads = ev.get("noteheads") or []
    if not heads:
        return 0
    beats = float(heads[0]["duration_beats"])
    tup = next((h["tuplet"] for h in heads
                if isinstance(h.get("tuplet"), dict)), None)
    if tup:
        beats = beats * int(tup.get("normal", 2)) / int(tup.get("actual", 3))
    return max(1, int(round(beats * divisions)))


def _bar_quarters(meter: Optional[Dict[str, Any]]) -> Optional[float]:
    """The bar's length in quarter notes, or None where the meter is UNKNOWN.

    ⚠️ `_legacy._measure_rest_beats` is IMPORTED rather than restated -- it is
    the function that sizes the measure rest `_mxl_empty_measure` writes, so a
    held-out bar and the length it is judged against come from one arithmetic.

    ⚠️⚠️ AND ITS 4.0 FALLBACK IS REFUSED HERE. That fallback exists so a rest
    can still be written where the meter never settled; reading it as *"this
    bar is four quarters long"* and then holding out every 2/4 bar that is not
    would be CANNOT TELL converted into a definite answer -- rule 8, and the
    one conversion this file forbids at five other sites. No meter, no
    verdict: the bar is UNASSESSABLE and is written exactly as before.
    """
    if not meter or not meter.get("numerator") or not meter.get("denominator"):
        return None
    return float(_legacy._measure_rest_beats(meter))


def _lone_whole_rest_is_the_bar(events: List[Dict[str, Any]],
                                judged: Optional[Dict[str, Any]]
                                ) -> Optional[List[Dict[str, Any]]]:
    """ROADMAP 2.98: a LONE, dotless whole rest is the BAR -- the length of the
    bar the FILE writes there -- whether or not any meter was ever READ.

    STAGE: EXPORT, and the reason is in the one fact this needs. The rest's
    length is the length of the `<time>` the exported PART has in force at this
    bar (`judged`), and that is a property of the FILE: `in_force` is carried
    across systems by `_part_xml` and is no `Q.METER` verdict anywhere in the
    record. EVALUATE's `size_measure_rest` can only size from a DECIDED
    `Q.METER` verdict, so on a system whose meter ABSTAINED it is silent --
    and on Brahms 1/i that was 403 bars. Nothing in the record is needed that
    EXPORT does not already hold; nothing is added to the record. Where the
    meter IS decided and EVALUATE has already marked the rest this returns
    None (`measure_rest` is set) and `_bar_holds_out` keeps judging it.

    ⚠️ NEVER AN INVENTED METER. `judged` None (the part has declared no
    `<time>` at all) returns None and the bar is written/held exactly as
    before (rule 8). The length written is the one the file has already
    declared, so the rest cannot contradict it -- the 2.79 failure mode (a
    rest sized to a meter other than the one written at that bar) is closed by
    construction, and `_bar_holds_out`'s lone-measure-rest equality still runs
    on the result.

    ⚠️ LONE means ONE EVENT in the bar, whose glyph class is `restWhole`, with
    no dots. A bar that also holds a note, a half rest, a quarter rest or any
    second event is not this rule's. Returns the bar's events with the one
    rest marked and sized, or None.
    """
    if len(events) != 1:
        return None
    ev = events[0]
    det = ev.get("rest") or {}
    if (ev.get("kind") != "rest" or det.get("class") != "restWhole"
            or det.get("measure_rest") or int(ev.get("dots") or 0)
            or int(det.get("dots") or 0)):
        return None
    want_q = _bar_quarters(judged)
    if want_q is None:
        return None
    new = dict(ev)
    new["duration_beats"] = want_q
    new["rest"] = {**det, "measure_rest": True, "duration_beats": want_q,
                   "sized_by": "file_meter_in_force_2_98"}
    _decided("_lone_whole_rest_is_the_bar", det.get("glyph"), "the whole bar (%s quarters)" % want_q, det.get("duration_beats"), "a whole rest alone in its bar means the bar, sized by the meter in force")
    return [new]


def _rests_to_the_silent_voice(streams: List[List[Dict[str, Any]]], judged: Optional[Dict[str, Any]],
                               divisions: int, counters) -> List[List[Dict[str, Any]]]:
    """ROADMAP 2.314 r2 (`OMR_TWO_STEMS_TWO_NOTES`). A rest printed ONCE belongs to the voice that is silent there; the two-voice split put it
    in BOTH streams, so a voice whose own notes already filled the bar (a half beside a quarter + a quarter rest) was written a rest it does not have.
    A rest that stands in both streams is written ONCE (Sean 2026-11-17): in voice 1, unless voice 1 is full and voice 2 still has room for it (the
    voice's other events plus the rest do not pass the meter). No meter in force: nothing moves. NEVER invents a rest, never writes one twice. CONVENTION ASSUMED (page-facts, Sean
    2026-11-14: "One of the voices may not have stems if it has rests"): a printed rest sits in the voice that is silent where it stands. WHAT WOULD
    FALSIFY IT: a bar where both voices are silent at a rest and one voice's notes already fill the bar by themselves. NOT CONFIRMED by Sean."""
    want_q = _bar_quarters(judged)
    if want_q is None or len(streams) != 2:
        return streams
    want = int(round(want_q * divisions))
    shared = [e for e in streams[0] if e.get("kind") == "rest" and any(e is x for x in streams[1])]
    if not shared:
        return streams
    base = [sum(_event_units(e, divisions) for e in st if not any(e is r for r in shared)) for st in streams]
    keep = [list(st) for st in streams]
    moved = 0
    for r in shared:
        u = _event_units(r, divisions)
        room = [base[k] + u <= want for k in (0, 1)]
        # Sean 2026-11-17 (page-facts §1, "one whole rest serves every voice"): a rest printed once is written ONCE. Voice 1 where it has room or where neither has
        # (as before the split); voice 2 only where voice 1 is full and voice 2 has room. The other voice's time is NOT filled with a rest (rule 8; it needs a
        # MusicXML <forward>, not written here): its bar stays short and red.
        k = 1 if (room[1] and not room[0]) else 0
        keep[1 - k] = [e for e in keep[1 - k] if e is not r]
        base[k] += u
        _decided("_rests_to_the_silent_voice", (r.get("rest") or {}).get("glyph"), "written once, in voice %d" % (k + 1), None, "a rest printed once is written once")
        moved += 1
    if not moved:
        return streams
    counters["rests_placed_in_the_silent_voice"] = counters.get("rests_placed_in_the_silent_voice", 0) + moved
    return keep


#: ROADMAP 2.314 r3: the event kind of a voice's unprinted stretch -- written as MusicXML `<forward>` (LilyPond `s`), never a rest.
FORWARD_KIND = "forward"


def _forward_event(units: int, x: float, divisions: int) -> Dict[str, Any]:
    return {"kind": FORWARD_KIND, "units": int(units), "divisions": int(divisions), "x_position": float(x), "noteheads": []}


#: ROADMAP 2.323 (`OMR_UNISON_KEPT_FOR_BOTH`): the event kind of a unison's SECOND copy -- the same mark a lone note, one-stem chord or rest
#: speaks with for both players, carried in the other voice and written NOT PRINTED (`<note print-object="no">`). With the flag off the other
#: voice is carried across the stretch with `<forward>` (FORWARD_KIND) instead. `of` is the printed event (the same dict, never a new reading).
UNISON_COPY_KIND = "unison_copy"
UNISON_KEPT_FOR_BOTH_ENV = "OMR_UNISON_KEPT_FOR_BOTH"
_NOT_A_PRINTED_MARK = (FORWARD_KIND, UNISON_COPY_KIND)


def unison_kept_for_both_enabled() -> bool:
    """ROADMAP 2.323, `OMR_UNISON_KEPT_FOR_BOTH`, ON by default since 2026-11-19 (Sean: "Land it"; deny-list: 0/false/no/off turns it off).

    CONVENTION (Sean 2026-11-19, page-facts §1): in a bar with more than one voice, a single note or a single rest is a unison -- both players
    play it -- unless a solo marking is printed. His words on the file: "When there are 2 voices it should print 1 but keep track of both parts
    on that voice". OUR READING (not his words): where a bar is written as two voices and a lone note, one-stem chord or rest stands alone at
    its moment, the other voice carries the same mark, not printed, instead of `<forward>`. FALSIFIED IF a printed solo marking ("1.", "2.",
    "Solo") stands in such a bar (nothing reads one yet: counted on the frozen sample before the default flips). NOT CONFIRMED beyond his ruling."""
    return os.environ.get(UNISON_KEPT_FOR_BOTH_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _unison_copy_event(of: Dict[str, Any], units: int, x: float, divisions: int, take: Optional[str] = None) -> Dict[str, Any]:
    """`take` (ROADMAP 2.323 r2): None = the whole mark (a note or rest); "lower"/"upper" = ONE head of a two-note chord (Sean 2026-11-19: two
    notes on one stem in a two-voice bar are one note each)."""
    ev = {"kind": UNISON_COPY_KIND, "of": of, "units": int(units), "divisions": int(divisions), "x_position": float(x), "noteheads": []}
    if take:
        ev["take"] = take
    return ev


def _chord_head_order(of: Dict[str, Any]) -> List[Dict[str, Any]]:
    """A chord's heads LOWEST first: by the head's own box where every head has one (the page's lower head stands lower), else the order the
    chord was grouped in (`group_chords_in_measure` sorts lowest first)."""
    heads = list(of.get("noteheads") or ())
    if heads and all(h.get("bbox") for h in heads):
        return sorted(heads, key=lambda h: -_head_y(h))
    return heads


def _chord_head_count(e: Dict[str, Any]) -> int:
    return len(e.get("noteheads") or ()) if e.get("kind") != "rest" else 0


FAMILY_WIND = "one_note_at_a_time"      # woodwind, brass
FAMILY_STRING = "string"                # double / triple / quadruple stops
FAMILY_ONE_PLAYER = "one_player_staff"  # timpani, harp, piano: one player per staff (Sean 2026-11-19)
FAMILY_UNKNOWN = "instrument_not_known"
_ONE_PLAYER_NAMES = ("Timpani", "Harp", "Piano")


def staff_unison_family(name: Optional[str]) -> str:
    """ROADMAP 2.323 r2: which unison rule a staff's instrument takes, from the instrument the record ALREADY holds for the staff -- `Q.PART_NAME`'s
    value (`name_part`: the canonical `Instrument.name` the staff identity layer settled), looked up in `instruments.instrument_named` for its
    family. woodwind/brass -> one note at a time; string -> stops; Timpani/Harp/Piano -> one player per staff (Sean 2026-11-19); a name the
    table does not hold, or no name, or any other family -> not known. NEVER guessed from the staff's position or the plate (rule 8)."""
    from tools.omr import instruments as _I
    inst = _I.instrument_named(name) if isinstance(name, str) else None
    if inst is None:
        return FAMILY_UNKNOWN
    if inst.name in _ONE_PLAYER_NAMES:
        return FAMILY_ONE_PLAYER
    if inst.family in ("woodwind", "brass"):
        return FAMILY_WIND
    if inst.family == "string":
        return FAMILY_STRING
    return FAMILY_UNKNOWN


STAFF_KIND_FROM_ITS_PART_ENV = "OMR_STAFF_KIND_FROM_ITS_PART"


def staff_kind_from_its_part_enabled() -> bool:
    """ROADMAP 2.521, `OMR_STAFF_KIND_FROM_ITS_PART`, default OFF (only 1/true/yes/on enables)."""
    return os.environ.get(STAFF_KIND_FROM_ITS_PART_ENV, "").strip().lower() in ("1", "true", "yes", "on")


def _connect_unnamed_staff_kind(rec: Optional[Record], runs: Dict[str, "StaffRun"]) -> None:
    """ROADMAP 2.521 (`OMR_STAFF_KIND_FROM_ITS_PART`, OFF). A CONNECTION, not a reading: a staff whose own system prints no name (later Litolff
    pages name the winds and leave the strings bare; a Brahms horn pair prints `Hr.` once between its two staves) takes its KIND -- strings,
    woodwind, brass -- from the part it continues, exactly as `staff_family.decide` already says it (ROADMAP 2.306: the same decided slot,
    every named staff of that slot one family, and the same clef). That part is the one the file already writes this staff into, under the
    name `<part-name>` already prints. Sets `run.kind_from_part` only; never `run.name`, never a part name, never a transposition.
    NEVER: a staff with a name of its own (its own name rules), a staff whose slot was not decided, a slot whose named staves disagree, a clef
    that differs from theirs (a cello in tenor clef stays unknown), percussion or anything but strings / woodwind / brass.
    ROADMAP 2.530 (`OMR_ONE_READER_OF_THE_PART`, ON): the kind follows `staff_family.part_of`, the one reader every consumer of a staff's part
    asks -- the same rule except that a part's kind is given across a clef that differs (a cello in tenor clef is still strings; a horn read in
    bass clef still brass); its name and transposition never are."""
    from . import staff_family as _SF
    one_reader = _SF.one_reader_enabled()       # ROADMAP 2.530: the one reader of a staff's part (`staff_family.part_of`)
    if rec is None or not (staff_kind_from_its_part_enabled() or one_reader):
        return
    unnamed = [k for k, r in runs.items() if not r.name]
    if not unnamed:
        return
    fams = _SF.families_of_record(rec, unnamed, rule=(_SF.part_of if one_reader else None))
    for k in unnamed:
        f = fams.get(k) or {}
        if f.get("source") == _SF.SOURCE_SAME_PART and f.get("family") in (_SF.STRINGS, _SF.WOODWIND, _SF.BRASS):
            runs[k].kind_from_part = f["family"]


def run_unison_family(run: Any) -> str:
    """ROADMAP 2.521: `staff_unison_family` of the staff's own name; for a staff with no name, the kind its part gives it
    (`_connect_unnamed_staff_kind`, flag OMR_STAFF_KIND_FROM_ITS_PART) -- strings -> stops, woodwind / brass -> one note at a time; else not known.
    Flag OFF this is exactly `staff_unison_family(run.name)`."""
    name = getattr(run, "name", None)
    if name:
        return staff_unison_family(name)
    kind = getattr(run, "kind_from_part", None)
    if kind == "strings":
        return FAMILY_STRING
    if kind in ("woodwind", "brass"):
        return FAMILY_WIND
    return staff_unison_family(name)


def _place_voices_in_time(streams: List[List[Dict[str, Any]]], judged: Optional[Dict[str, Any]], divisions: int,
                          unplaced: Sequence[Any], counters, family: Optional[str] = None) -> Optional[List[List[Dict[str, Any]]]]:
    """ROADMAP 2.314 r3 (`OMR_TWO_STEMS_TWO_NOTES`). A bar the flag split into two voices, each voice written with the notes and rests the page
    gives IT, and a `<forward>` for any stretch where that voice prints nothing (MusicXML's own "this voice has nothing printed here").

    The rule, as a musician reads it: the two voices share the bar's time; heads standing at one place start together; a voice's next mark starts
    when its last one ends, unless the other voice shows that time passed first (then this voice was silent, unprinted, in between). A printed
    rest belongs to ONE voice -- the one with no note at its place that is free there (written once, Sean 2026-11-17); two rests stacked at one
    place are one per voice (upper to voice 1). NEVER a rest invented for the silent stretch (rule 8), never a rest written twice.

    Returns the placed streams, or None (the bar stays as before: written once and red) where the onsets cannot be placed: no meter; a glyph of
    this bar refused on the way out (`unplaced` -- a note we did not write may be what fills the gap); a value not read (GUESSED duration); a
    whole rest beside notes; two events of one voice at one place; a voice whose mark would start before its last one ends; places out of time
    order; a moment where neither voice prints anything; or a bar whose fuller voice does not come to the meter."""
    want_q = _bar_quarters(judged)
    if want_q is None or len(streams) != 2:
        return None
    if voices_placed_by_x_enabled() and _streams_already_placed(streams):
        return streams          # ROADMAP 2.439: placed once (`_x_placed_streams`), never walked twice
    seen: List[Dict[str, Any]] = []
    items: List[Tuple[Dict[str, Any], Optional[int]]] = []
    for v, st in enumerate(streams):
        for e in st:
            if any(e is x for x in seen):
                continue
            seen.append(e)
            items.append((e, None if (e.get("kind") == "rest" or e.get(PLAYER_NOT_NAMED)) else v))
    return _place_items_in_time(items, judged, divisions, unplaced, counters, family=family)


def _streams_already_placed(streams: Sequence[Sequence[Dict[str, Any]]]) -> bool:
    return any(e.get("kind") in _NOT_A_PRINTED_MARK for st in streams for e in st)


#: ROADMAP 2.633 (`OMR_CUT_OFF_PIECE_IS_ANOTHER_BARS`, LANDED ON 2026-12-23, default ON, STAGED EXPORT wiring only). THE RULE, as a musician says it: a mark cut off at
#: the edge of a bar's strip is another bar's mark, read where it is whole; it is never a note of THIS bar left unread, so it does not stop
#: the bar's two players being placed in time. Sean 2026-09-22 (DECISIONS; the notehead-precision crops, 12 of 12 right): the refused
#: `clipped_fragment` boxes "are the tips of notes belonging to the NEIGHBOURING staff, each of which is fully boxed in its own staff's cell" --
#: said of heads; the rest form (`rest_clipped_by_crop`, the same edge test) is OURS, not confirmed by him. NEVER a refused piece of the bar's
#: OWN ink (a head cut inside the strip, a value left open, a rest taken for a flag, anything that was not refused as cut by the strip's edge):
#: those still stop the placement. HOW "CUT OFF" IS DECIDED UPSTREAM: by the BOX -- the glyph box's top or bottom edge within one page pixel of
#: the cell's crop edge (`notehead_precision._clipped_fragment`, which also wants a box under a head's height;
#: `family_precision._rest_clipped_by_crop_refusal`, edge only); the ink is not read. This wiring only CONNECTS that existing refusal.
CUT_OFF_PIECE_IS_ANOTHER_BARS_ENV = "OMR_CUT_OFF_PIECE_IS_ANOTHER_BARS"
#: the two fates `_attach_unplaced` files for a box refused as cut by the strip's edge (the adjudicators' own reason words, prefixed as `_drop` prefixes them)
_CUT_BY_THE_STRIPS_EDGE_FATES = frozenset({"not_a_notehead:clipped_fragment", "not_a_rest:rest_clipped_by_crop"})


def cut_off_piece_is_another_bars_enabled() -> bool:
    """ROADMAP 2.633, `OMR_CUT_OFF_PIECE_IS_ANOTHER_BARS`, LANDED ON 2026-12-23 (deny-list: unset and empty = ON; 0, false, no or off = OFF)."""
    return os.environ.get(CUT_OFF_PIECE_IS_ANOTHER_BARS_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _glyphs_of_this_bar_not_written(unplaced: Sequence[Any]) -> Tuple[Sequence[Any], int]:
    """(the refused glyphs that may be a note of THIS bar, how many cut-off pieces were set aside). Switch OFF: all of them, none set aside."""
    if not unplaced or not cut_off_piece_is_another_bars_enabled():
        return unplaced, 0
    own = [u for u in unplaced if not (isinstance(u, dict) and u.get("reason") in _CUT_BY_THE_STRIPS_EDGE_FATES)]
    return own, len(unplaced) - len(own)


def _place_items_in_time(items: List[Tuple[Dict[str, Any], Optional[int]]], judged: Optional[Dict[str, Any]], divisions: int,
                         unplaced: Sequence[Any], counters, family: Optional[str] = None) -> Optional[List[List[Dict[str, Any]]]]:
    """`_place_voices_in_time`'s guards, walk and counters over (event, voice) items (voice None = a rest, or under ROADMAP 2.439 a note
    whose player the page does not name -- it takes the voice that is free at its place). Same refusals, same counters.
    ROADMAP 2.633 (`OMR_CUT_OFF_PIECE_IS_ANOTHER_BARS`): a refusal cut by the strip's edge is not a glyph of this bar (see above)."""
    want_q = _bar_quarters(judged)
    if want_q is None:
        return None
    why = None
    want = int(round(want_q * divisions))
    unplaced, _cut_off = _glyphs_of_this_bar_not_written(unplaced)
    if unplaced:
        why = "a_glyph_of_the_bar_was_not_written"
    elif not all(_event_duration_certain(e) for e, _v in items):
        why = "a_value_was_not_read"
    elif any(e.get("kind") == "rest" and ((e.get("rest") or {}).get("class") == "restWhole"
                                          or (e.get("rest") or {}).get("measure_rest")) for e, _v in items):
        why = "a_whole_rest_beside_notes"
    if why is None:
        placed = _place_columns(items, want, divisions, keep_unison=unison_kept_for_both_enabled(), family=family)
        if isinstance(placed, str):
            why = placed
        else:
            counters["two_voice_bars_placed_in_time"] += 1
            if _cut_off:                                        # ROADMAP 2.633: counted, never silent -- a bar placed past a cut-off piece
                counters["two_voice_bars_placed_past_a_cut_off_piece"] += 1
                counters["two_voice_cut_off_pieces_not_counted"] += _cut_off
            counters["two_voice_forwards_written"] += sum(1 for st in placed for e in st if e.get("kind") == FORWARD_KIND)
            groups = set()
            for st in placed:
                for e in st:
                    if e.get("kind") == UNISON_COPY_KIND:       # ROADMAP 2.323: counted by what is carried, so a chord can be priced apart from a note
                        of = e["of"]
                        counters["two_voice_unison_copies_kept"] += 1
                        counters["two_voice_unison_copies_kept_" + ("rest" if of.get("kind") == "rest" else
                                                                     "note" if _chord_head_count(of) == 1 else
                                                                     "chord_" + e["take"] if e.get("take") else
                                                                     "chord_whole")] += 1      # r2: one note of a wind chord, or a string stop whole
                        groups.add(family)
                    elif e.get("unison_left"):                  # r2: a lone mark left as flag OFF writes it, by why
                        counters["two_voice_unison_marks_left_" + e["unison_left"]] += 1
                        groups.add(e["unison_left"])
            for g in groups:                                    # bars, by the staff's instrument group (the copy groups and the left ones)
                counters["two_voice_unison_bars_" + str(g)] += 1
            return placed
    counters["two_voice_bars_not_placed_" + why] += 1
    return None


def _place_columns(items: List[Tuple[Dict[str, Any], Optional[int]]], want: int, divisions: int, keep_unison: bool = False,
                   family: Optional[str] = None):
    """`_place_voices_in_time`'s walk: the placed two streams, or the reason word (a str) it could not place them. Pure.

    ROADMAP 2.323 (`keep_unison`, flag `OMR_UNISON_KEPT_FOR_BOTH`): the walk and every refusal are IDENTICAL either way (the same bars place, the
    same bars do not); only what stands in the other voice across a lone mark's stretch differs -- a not-printed copy of the mark instead of the
    `<forward>`. A stretch the other voice was silent BEFORE the mark began stays a `<forward>` (nothing printed there is not a unison)."""
    heads = [h for e, _v in items for h in (e.get("noteheads") or ()) if h.get("bbox")]
    tol = (sum(h["bbox"][2] for h in heads) / len(heads)) if heads else 30.0
    items = sorted(items, key=lambda it: float(it[0]["x_position"]))
    cols: List[List[Tuple[Dict[str, Any], Optional[int]]]] = []
    by_x = voices_placed_by_x_enabled()
    for it in items:
        if by_x:
            # ROADMAP 2.439: marks stand at one place where they stand over each other on the page -- never two marks of one voice
            if cols and all(_stand_at_one_place(it, o, tol) for o in cols[-1]):
                cols[-1].append(it)
            else:
                cols.append([it])
            continue
        if cols and float(it[0]["x_position"]) - float(cols[-1][-1][0]["x_position"]) <= tol:
            cols[-1].append(it)
        else:
            cols.append([it])
    cur = [0, 0]
    out: List[List[Dict[str, Any]]] = [[], []]
    gaps: List[List[Tuple[int, int]]] = [[], []]
    last_t = -1
    for col in cols:
        nv: Dict[int, Dict[str, Any]] = {}
        for e, v in col:
            if v is not None:
                if v in nv:
                    return "two_events_of_one_voice_at_one_place"
                nv[v] = e
        rs = [e for e, v in col if v is None]
        assign = list(nv.items())
        t = max(cur[v] for v in nv) if nv else None
        if len(rs) > 2 or (len(rs) == 2 and nv):
            return "rests_at_a_place_with_no_voice_free"
        if len(rs) == 2:
            rs.sort(key=lambda e: _event_y(e))
            assign = [(0, rs[0]), (1, rs[1])]
            t = max(cur)
        elif rs:
            free = [v for v in (0, 1) if v not in nv]
            if not free:
                return "rests_at_a_place_with_no_voice_free"
            v = free[0] if len(free) == 1 else (0 if cur[0] <= cur[1] else 1)
            assign.append((v, rs[0]))
            if t is None:
                t = cur[v]
        # r5: a later place is a later moment -- two places at one time would be one column read twice (or a moment we cannot place)
        if t <= last_t:
            return "places_out_of_time_order"
        for v, e in assign:
            if cur[v] > t:
                return "a_voice_would_start_before_its_last_mark_ends"
            if cur[v] < t:
                out[v].append(_forward_event(t - cur[v], e["x_position"], divisions))
                gaps[v].append((cur[v], t))
            out[v].append(e)
            cur[v] = t + _event_units(e, divisions)
        # ROADMAP 2.314 r5 rule A: a mark alone at its moment (a rest, or one stem's note or chord) speaks for BOTH players in time; the
        # other voice, free there, prints nothing and is carried across it with `<forward>` -- never a rest, never the note copied
        if len(assign) == 1:
            v, e = assign[0]
            o = 1 - v
            if cur[o] <= t and cur[v] > cur[o]:
                n_heads = _chord_head_count(e)
                left = None         # why the lone mark is left as flag OFF writes it (counted by the caller), flag ON only
                if keep_unison:
                    if family not in (FAMILY_WIND, FAMILY_STRING):
                        left = family or FAMILY_UNKNOWN     # one player per staff (timpani/harp/piano), or the instrument is not known: NEITHER rule
                    elif family == FAMILY_WIND and n_heads > 2:
                        left = "three_plus_chord"           # not covered by "a single note": left as flag OFF writes it
                if keep_unison and left is None:
                    # ROADMAP 2.323: the lone mark is a unison -- the other voice carries it, not printed; only its silence BEFORE the mark stays a forward.
                    # r2 (Sean 2026-11-19): on a staff whose instrument plays ONE note at a time (wind, brass) a TWO-note chord is one note each -- the
                    # printed chord stays as printed, the other voice carries only the note that is ITS player's (printed in voice 1: the LOWER;
                    # printed in voice 2: the UPPER), never both. On a STRING staff the chord is a double/triple/quadruple stop: kept whole, any size.
                    if cur[o] < t:
                        out[o].append(_forward_event(t - cur[o], e["x_position"], divisions))
                    out[o].append(_unison_copy_event(e, cur[v] - t, e["x_position"], divisions,
                                                     take=("lower" if v == 0 else "upper") if (family == FAMILY_WIND and n_heads == 2) else None))
                else:
                    out[o].append(_forward_event(cur[v] - cur[o], e["x_position"], divisions))
                    if left:
                        out[o][-1]["unison_left"] = left
                gaps[o].append((cur[o], cur[v]))
                cur[o] = cur[v]
        last_t = t
    if max(cur) != want:
        return "the_fuller_voice_does_not_come_to_the_bar"
    for v in (0, 1):
        if cur[v] < want:
            out[v].append(_forward_event(want - cur[v], (out[v][-1]["x_position"] if out[v] else 0.0), divisions))
            gaps[v].append((cur[v], want))
    if by_x:
        # ROADMAP 2.439: a voice is a player the page prints -- a note, or a rest printed for him over the other's notes; never a voice
        # holding only what it carries for the other (copies, forwards)
        if not all(any(e.get("kind") in ("chord", "rest") for e in st) for st in out):
            return "a_voice_prints_nothing_of_its_own"
    elif not all(any(e.get("kind") == "chord" for e in st) for st in out):
        return "a_voice_has_no_note"
    for a0, a1 in gaps[0]:
        for b0, b1 in gaps[1]:
            if a0 < b1 and b0 < a1:
                return "neither_voice_prints_anything_somewhere"
    return out


VOICES_PLACED_BY_X_ENV = "OMR_VOICES_PLACED_BY_X"


def voices_placed_by_x_enabled() -> bool:
    """ROADMAP 2.439, `OMR_VOICES_PLACED_BY_X`, default ON since 2026-12-12 (deny-list: unset = ON; 0/false/no/off/empty disables).

    TWO PLAYERS ON ONE STAFF ARE PLACED BY WHERE THEIR MARKS STAND ACROSS THE PAGE BEFORE THE VOICES ARE COUNTED. Owning rules (page-facts):
    marks printed at the same place sound together; where two are printed, the upper head is the upper player's; a rest printed over or under
    the other player's notes is that player's rest at that time; a single mark in a two-voice bar speaks for both (Sean 2026-11-19). Three
    places, one rule: (1) a column (one moment) holds marks that stand over each other -- never two marks of one voice, never a rest beside a
    note it does not stand over (`_place_columns`); (2) a recorded voice made only of another staff's heads plus the rests both voices share is
    no voice of this staff (`_recorded_voice_split`); (3) a bar read as one line that does not add up, where a rest stands over a note, is placed
    as two players by those columns (`_x_placed_streams`). NEVER invents a voice the page does not print; never copies a rest into a voice that
    has its own events; a bar the placement cannot bring to the meter is written exactly as before."""
    return os.environ.get(VOICES_PLACED_BY_X_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _x_span(e: Dict[str, Any], tol: float) -> Tuple[float, float]:
    """Where a mark stands across the bar (cell frame): a rest's box, a note's heads' boxes; the event's x and half a head either side
    where no box was kept."""
    boxes = [((e.get("rest") or {}).get("bbox"))] if e.get("kind") == "rest" else [h.get("bbox") for h in (e.get("noteheads") or ())]
    boxes = [b for b in boxes if b and len(b) == 4 and b[2] > 0]
    if not boxes:
        x = float(e["x_position"])
        return x - tol / 2.0, x + tol / 2.0
    return float(min(b[0] for b in boxes)), float(max(b[0] + b[2] for b in boxes))


def _mark_y(e: Dict[str, Any]) -> float:
    """How high a mark stands (cell frame, smaller is higher): a rest's box centre, a note's heads' mean centre."""
    if e.get("kind") == "rest":
        return _event_y(e)
    hs = [h for h in (e.get("noteheads") or ()) if h.get("bbox")]
    return sum(_head_y(h) for h in hs) / len(hs) if hs else _event_y(e)


def _stand_at_one_place(a: Tuple[Dict[str, Any], Optional[int]], b: Tuple[Dict[str, Any], Optional[int]], tol: float) -> bool:
    """ROADMAP 2.439: do two marks stand at ONE place (one moment)? Two notes of two named voices: their heads stand side by side at most a
    head apart (a unison, or the two heads of a second split between the voices -- the rule `_place_columns` always had). Two notes of one
    voice, or a note whose player the page does not name beside any other note: never (one voice sounds one mark at a time). A rest beside
    anything: only where one stands over the other -- the centre of one lies inside the other's width -- never a rest a head away."""
    (ea, va), (eb, vb) = a, b
    ra, rb = ea.get("kind") == "rest", eb.get("kind") == "rest"
    if not ra and not rb:
        if va is None or vb is None or va == vb:
            return False
        return abs(float(ea["x_position"]) - float(eb["x_position"])) <= tol
    (a0, a1), (b0, b1) = _x_span(ea, tol), _x_span(eb, tol)
    ca, cb = (a0 + a1) / 2.0, (b0 + b1) / 2.0
    return b0 <= ca <= b1 or a0 <= cb <= a1


def _x_placed_streams(rec: Record, run: StaffRun, cell_index: int, events: List[Dict[str, Any]],
                      judged: Optional[Dict[str, Any]], counters, divisions: int) -> Optional[List[List[Dict[str, Any]]]]:
    """ROADMAP 2.439 (3): a bar read as ONE line that does not add up, where a rest stands over or under a note, is two players: the rest is
    the silent player's at the time the note sounds (page-facts: a rest printed over the other player's notes is that player's rest). The
    note under a rest is the lower player's (voice 2), the note over a rest the upper's (voice 1); every other mark takes the voice free at its
    place, a mark alone at its moment speaking for both (`_place_columns`, Sean 2026-11-19). Placed by `_place_items_in_time`, which refuses
    -- and the bar is written exactly as before -- unless both voices come to the meter. NEVER: a rest over two notes, two rests over one note,
    a glyph of the bar not written, a value not read, a whole rest beside notes (2.257's own rule), or a bar whose one line already adds up."""
    if not voices_placed_by_x_enabled() or _bar_quarters(judged) is None:
        return None
    if any(e.get("x_position") is None for e in events):
        return None             # a mark with no place across the bar cannot be placed by it
    if _bar_holds_out(events, None, divisions, judged) is None:
        return None
    chords = [e for e in events if e.get("kind") == "chord" and e.get("noteheads")]
    rests = [e for e in events if e.get("kind") == "rest"]
    if not chords or not rests:
        return None
    heads = [h for e in chords for h in e["noteheads"] if h.get("bbox")]
    tol = (sum(h["bbox"][2] for h in heads) / len(heads)) if heads else 30.0
    paired: Dict[int, Dict[str, Any]] = {}
    for r in rests:
        over = [c for c in chords if _stand_at_one_place((r, None), (c, None), tol)]
        if len(over) > 1 or (over and id(over[0]) in paired):
            counters["voices_placed_by_x_refused_a_rest_over_two_notes"] += 1
            return None
        if over:
            paired[id(over[0])] = r
    if not paired:
        return None
    items: List[Tuple[Dict[str, Any], Optional[int]]] = []
    for e in events:
        r = paired.get(id(e))
        items.append((e, None if r is None else (0 if _mark_y(e) < _mark_y(r) else 1)))
    cell = run.cells.get(cell_index) if getattr(run, "cells", None) else None
    placed = _place_items_in_time(items, judged, divisions, cell.unplaced if cell is not None else (), counters,
                                  family=run_unison_family(run))
    if placed is None:
        counters["voices_placed_by_x_refused"] += 1
        return None
    counters["voices_placed_by_x_bars"] += 1
    return placed


def _two_stems_bar_adds_up(rec: Record, run: StaffRun, cell_index: int, cell: Optional[Cell],
                           judged: Optional[Dict[str, Any]], divisions: int) -> bool:
    """ROADMAP 2.314 r4 (`OMR_TWO_STEMS_TWO_NOTES`). May the flag write THIS bar? Yes where, with the flag on, the bar adds up (every voice
    comes to the meter, or no meter judges it); no where the flag's bar would be red or held -- then the bar is written exactly as flag OFF
    writes it (`one_chord.bar_declines`), so the flag can turn a red bar into a written one and never a written bar into a red one. The
    same writer declining to change a bar it cannot improve; nothing is guessed, and a bar red OFF stays red. Pure: scratch counters."""
    if not one_chord.stems_apart_enabled() or cell is None or not cell.detections:
        return True
    events = _events(cell)
    if not events:
        return True
    return _two_stems_bar_verdict(rec, run, cell_index, cell, judged, divisions) is None


def _two_stems_bar_verdict(rec: Record, run: StaffRun, cell_index: int, cell: Optional[Cell],
                           judged: Optional[Dict[str, Any]], divisions: int) -> Optional[str]:
    """`_two_stems_bar_adds_up`'s answer with its reason: None where the flag may write the bar, else the reason word it is written as
    flag OFF writes it -- `same_direction` (rule B), `head_on_a_dynamic_letter` / `head_on_a_whole_rest_box` (rule C), or
    `does_not_add_up_*` (rule A's check: the staff's line of time covered barline to barline, no voice over)."""
    if not one_chord.stems_apart_enabled() or cell is None or not cell.detections:
        return None
    events = _events(cell)
    if not events:
        return None
    unsafe = _two_stems_unsafe(rec, events)
    if unsafe is not None:
        return unsafe
    scratch: Dict[str, int] = collections.Counter()
    streams = _voice_split(rec, run, cell_index, events, [])
    if streams is not None:
        streams = _two_stems_streams(streams, judged, divisions, cell.unplaced, scratch)
    if _bar_holds_out(events, streams, divisions, judged) is None:
        return None
    if streams is None:
        return "does_not_add_up_one_voice"
    why = [k[len("two_voice_bars_not_placed_"):] for k in scratch if k.startswith("two_voice_bars_not_placed_")]
    return ("does_not_add_up_not_placed_" + why[0]) if why else "does_not_add_up_placed"


def _two_stems_streams(streams: List[List[Dict[str, Any]]], judged: Optional[Dict[str, Any]], divisions: int,
                       unplaced: Sequence[Any], counters, family: Optional[str] = None) -> List[List[Dict[str, Any]]]:
    """ROADMAP 2.314 r5 rule A (`OMR_TWO_STEMS_TWO_NOTES`): a bar split into two voices, as the flag writes it -- placed in time
    (`_place_voices_in_time`: a rest, or a single-stem mark, alone at its moment speaks for both players and is written ONCE, the other
    voice carried across it with `<forward>`), else round 2's rest-once streams. ONE copy for the writer and the per-bar check."""
    timed = _place_voices_in_time(streams, judged, divisions, unplaced, counters, family=family)
    if timed is not None:
        return timed
    return _rests_to_the_silent_voice(streams, judged, divisions, counters)


def _two_stems_unsafe(rec: Record, events: Sequence[Dict[str, Any]]) -> Optional[str]:
    """ROADMAP 2.314 r5, rules B and C: a reason the flag must not write this bar (it is written as flag OFF writes it), or None.

    B. Two stems at one place are two players only when one stem goes up and the other down. NEVER split two heads whose stems, as
    READ (`stem_direction_read`), point the same way: they are neighbours in one voice (a run of beamed eighths) or a chord. A stem
    whose direction was not read is "cannot tell" and does not block (rounds 1-4).
    C. No fake notes. NEVER write a head of a bar the flag splits where the head's box touches a read dynamic letter's box (f, p, m,
    s, z, r -- searched page-wide, any overlap) or is or touches a `restWhole` box. No number is tuned.
    """
    chords = [e for e in events if e.get("kind") == "chord" and e.get("noteheads")]
    widths = [h["bbox"][2] for e in chords for h in e["noteheads"] if h.get("bbox")]
    tol = (sum(widths) / len(widths)) if widths else 30.0
    for i, a in enumerate(chords):
        sa = {h.get("stem_id") for h in a["noteheads"]}
        da = {h.get("stem_direction_read") for h in a["noteheads"]}
        for b in chords[i + 1:]:
            if abs(float(a["x_position"]) - float(b["x_position"])) > tol:
                continue
            sb = {h.get("stem_id") for h in b["noteheads"]}
            if None in sa or None in sb or sa & sb:
                continue
            db = {h.get("stem_direction_read") for h in b["noteheads"]}
            if len(da) == 1 and da == db and None not in da:
                return "same_direction"
    if _stem_pair_streams(events) is None and not _divisi_pairs(events):
        return None
    for e in chords:
        for h in e["noteheads"]:
            hit = _head_touches_a_letter_or_whole_rest(rec, h.get("glyph"))
            if hit is not None:
                return hit
    return None


#: rule C's dynamic letters (lower-cased detector classes; == gather `_DYNAMIC_LETTER_CLASSES`)
_R5_DYNAMIC_LETTERS = frozenset({"dynamicf", "dynamicp", "dynamicm", "dynamics", "dynamicz", "dynamicr"})


def _head_touches_a_letter_or_whole_rest(rec: Record, sub: Optional[str]) -> Optional[str]:
    """Rule C for one head (its `Q.GLYPH_BOX` page box): `head_on_a_whole_rest_box`, `head_on_a_dynamic_letter`, or None."""
    if not sub or rec is None or not hasattr(rec, "obs_of"):
        return None
    idx = rec.__dict__.get("_r5_letter_rest_boxes")
    if idx is None:
        idx = {"letters": {}, "rests": {}, "own": {}}
        for o in rec.obs_of(Q.GLYPH_BOX):
            val = o.get("value")
            lc = str(val[0] if isinstance(val, (list, tuple)) and val else "").lower()
            pb = _page_box_of(o)
            if not pb:
                continue
            page = _parse_subject(o["subject"])["page"]
            idx["own"].setdefault(o["subject"], (lc, pb))
            if lc in _R5_DYNAMIC_LETTERS:
                idx["letters"].setdefault(page, []).append(pb)
            elif lc == "restwhole":
                idx["rests"].setdefault(page, []).append((o["subject"], pb))
        rec.__dict__["_r5_letter_rest_boxes"] = idx
    own = idx["own"].get(sub)
    if own is None:
        return None
    lc, m = own
    if lc == "restwhole":
        return "head_on_a_whole_rest_box"
    page = _parse_subject(sub)["page"]
    for b in idx["letters"].get(page, ()):
        if b[0] <= m[2] and m[0] <= b[2] and b[1] <= m[3] and m[1] <= b[3]:
            return "head_on_a_dynamic_letter"
    for rs, b in idx["rests"].get(page, ()):
        if rs != sub and b[0] <= m[2] and m[0] <= b[2] and b[1] <= m[3] and m[1] <= b[3]:
            return "head_on_a_whole_rest_box"
    return None


def _event_y(ev: Dict[str, Any]) -> float:
    b = (ev.get("rest") or {}).get("bbox") or (ev.get("bbox")) or [0, 0, 0, 0]
    return float(b[1]) + float(b[3]) / 2.0 if len(b) == 4 else 0.0


def _size_rest_alone_in_its_voice(rec: Record, run: StaffRun, cell_index: int,
                                  events: List[Dict[str, Any]],
                                  streams: Optional[List[List[Dict[str, Any]]]],
                                  judged: Optional[Dict[str, Any]],
                                  counters, divisions: int) -> Tuple[List[Dict[str, Any]], List[List[Dict[str, Any]]]]:
    """`_size_rest_alone_in_its_voice_core`, then ROADMAP 2.600 (`OMR_OTHER_PLAYERS_WHOLE_REST`): the other player's whole rest read from its
    ink (`other_players_whole_rest`) is written only as that player's line, alone in its own voice; where the bar did not give it one (the
    other events do not fill the meter alone) it is taken out again and the bar stands as it was read without it -- never a whole bar of
    silence written into the playing player's line."""
    ev2, st2 = _size_rest_alone_in_its_voice_core(rec, run, cell_index, events, streams, judged, counters, divisions)
    mine = [e for e in ev2 if (e.get("rest") or {}).get("other_players_whole_rest")]
    if not mine:
        return ev2, st2
    alone = {id(s[0]) for s in (st2 or ()) if len(s) == 1}
    drop = {id(e) for e in mine if id(e) not in alone}
    if not drop:
        return ev2, st2
    counters["other_players_whole_rests_not_given_a_voice"] += len(drop)
    ev3 = [e for e in ev2 if id(e) not in drop]
    st3 = None if st2 is None else [[e for e in s if id(e) not in drop] for s in st2]
    if st3 is not None:
        st3 = [s for s in st3 if s] or None
    return ev3, st3


def _size_rest_alone_in_its_voice_core(rec: Record, run: StaffRun, cell_index: int,
                                       events: List[Dict[str, Any]],
                                       streams: Optional[List[List[Dict[str, Any]]]],
                                       judged: Optional[Dict[str, Any]],
                                       counters, divisions: int) -> Tuple[List[Dict[str, Any]], List[List[Dict[str, Any]]]]:
    """ROADMAP 2.257 r2 (OMR_WHOLE_REST_OWN_STAFF): a whole rest `Q.VOICES` put ALONE in its own stream
    (`rest_own_voice`, written by `rhythm._rest_own_voice_split` from a decisive displacement and the other voice filling
    the meter) is lone in ITS voice, and a whole rest means the bar -- sized to the meter the file has in force, exactly as
    `_lone_whole_rest_is_the_bar` does for a bar of one event. EXPORT and not EVALUATE because `Q.VOICES` reads `Q.DURATION`:
    a duration sized FROM the voices verdict is an uphill consequence (the record refuses it). Where the verdict does not
    name the rest, the stream is not one rest, or no meter is in force, nothing changes.

    ROADMAP 2.439 (`OMR_VOICES_PLACED_BY_X`): a one-line bar this leaves as one line is offered to `_x_placed_streams` (a rest standing over
    a note is the other player's), which returns the bar already placed in time or nothing."""
    if streams is None and voices_placed_by_x_enabled():
        ev2, st2 = (_own_voice_from_written_events(rec, events, judged, counters, divisions, run=run) if _whole_rest_own_staff_on()
                    else (events, None))
        if st2 is None:
            placed = _x_placed_streams(rec, run, cell_index, events, judged, counters, divisions)
            if placed is not None:
                return events, placed
        return ev2, st2
    if not _whole_rest_own_staff_on():
        return events, streams
    if streams is None:
        return _own_voice_from_written_events(rec, events, judged, counters, divisions, run=run)
    v = rec.verdict(Q.VOICES, R_cell_key(run, cell_index))
    named = {int(g) for g in (((v or {}).get("value") or {}).get("rest_own_voice") or ())}
    if not named or (v or {}).get("outcome") != "decided":
        return events, streams
    for st in streams:
        if len(st) != 1:
            continue
        glyph = (st[0].get("rest") or {}).get("glyph")
        if not glyph or _glyph_index(glyph) not in named:
            continue
        sized = _lone_whole_rest_is_the_bar(st, judged)
        if sized is None:
            return events, streams
        old, new = st[0], sized[0]
        counters["measure_rests_sized_alone_in_their_voice"] += 1
        _decided("_size_rest_alone_in_its_voice", glyph, "the whole bar, in its own voice", None, "a whole rest alone in its voice means the bar")
        return ([new if e is old else e for e in events],
                [[new if e is old else e for e in s2] for s2 in streams])
    return events, streams


def _own_voice_from_written_events(rec: Record, events: List[Dict[str, Any]],
                                   judged: Optional[Dict[str, Any]], counters, divisions: int, run: Any = None):
    """ROADMAP 2.257 r2 (`_own_voice_2257`), then ROADMAP 2.627 (`OMR_RESTING_PLAYERS_WHOLE_BAR`, default ON since 2026-12-23): where 2.257 gives the rest no voice of
    its own, `_resting_players_whole_bar` reads the bar by the rule a whole rest is the bar. Flag switched off (0): exactly `_own_voice_2257`."""
    ev2, st2 = _own_voice_2257(rec, events, judged, counters, divisions)
    if st2 is None and _rs_flag_on():
        return _resting_players_whole_bar(rec, events, judged, counters, divisions, run)
    return ev2, st2


def _rs_flag_on() -> bool:
    from .adjudicators.rhythm import resting_players_whole_bar_enabled
    return resting_players_whole_bar_enabled()


def _own_voice_2257(rec: Record, events: List[Dict[str, Any]],
                    judged: Optional[Dict[str, Any]], counters, divisions: int):
    """ROADMAP 2.257 r2, the bars `Q.VOICES` could not carve out because EVALUATE adds events after it is decided (a reinstated
    or unboxed rest is in the file and not in `Q.EVENT`): the same evidence on the events EXPORT really writes. ONE whole
    rest whose duration was read only by the hang test (`rest_hangs_from_own_line`: below the default whole-rest band, i.e.
    displaced) is the lower voice when every OTHER written event, summed alone, fills the meter in force, at least one is a
    chord, and no chord's stem points down. Else nothing changes (`(events, None)`)."""
    want_q = _bar_quarters(judged)
    if want_q is None or len(events) < 2:
        return events, None
    cands = []
    for e in events:
        det = e.get("rest") or {}
        if (e.get("kind") != "rest" or det.get("class") != "restWhole" or det.get("measure_rest")
                or int(e.get("dots") or 0) or int(det.get("dots") or 0) or not det.get("glyph")):
            continue
        d = rec.verdict(Q.DURATION, det["glyph"])
        if d and d.get("outcome") == "decided" and d.get("reason") == "rest_hangs_from_own_line":
            cands.append(e)
        elif det.get("whole_rest_from_ink"):
            # ROADMAP 2.270: a head-boxed whole rest the ink reader passed has no duration verdict of its own; the same bar-sum
            # evidence below (the other written events fill the meter alone) makes it the other voice.
            cands.append(e)
    if len(cands) != 1:
        return events, None
    rest = cands[0]
    others = [e for e in events if e is not rest]
    if not any(e.get("kind") == "chord" for e in others):
        return events, None
    if any(e.get("stem_direction") == "down" for e in others if e.get("kind") == "chord"):
        return events, None
    want = int(round(want_q * divisions))
    if sum(_event_units(e, divisions) for e in others) != want:
        return events, None
    sized = _lone_whole_rest_is_the_bar([rest], judged)
    if sized is None:
        return events, None
    counters["measure_rests_sized_alone_in_their_voice"] += 1
    counters["own_voice_rest_bars_from_exporter_sum"] += 1
    _decided("_own_voice_2257", (rest.get("rest") or {}).get("glyph"), "the whole bar, in a voice of its own", None, "the other marks of the bar fill it; the whole rest is the second player's bar")
    return [sized[0] if e is rest else e for e in events], [others, [sized[0]]]


def _rest_block_strokes(rec: Record, ev: Dict[str, Any]) -> Set[int]:
    """ROADMAP 2.627: the page strokes (the page stroke map's ordinals) a written whole rest was read from -- the ink, never its box. A detector
    box's rest: the strokes its own box holds (`Q.GLYPH_STROKES` `page_ink`); the 2.600 search's rest: the one stroke it read
    (`Q.EMPTY_BAR_WHOLE_REST` detail `page_stroke`). Empty = not known."""
    det = ev.get("rest") or {}
    g = det.get("glyph")
    if not g:
        return set()
    if det.get("other_players_whole_rest"):
        v = rec.verdict(Q.EMPTY_BAR_WHOLE_REST, g) or {}
        o = (v.get("detail") or {}).get("page_stroke")
        return {int(o)} if isinstance(o, (int, float)) else set()
    rows = rec.obs(Q.GLYPH_STROKES, g)
    out: Set[int] = set()
    for p in ((rows[-1].get("detail") or {}).get("page_ink") or ()) if rows else ():
        if isinstance(p, (list, tuple)) and len(p) >= 2 and int(p[0]) >= 0:
            out.add(int(p[0]))
    return out


def _resting_players_whole_bar(rec: Record, events: List[Dict[str, Any]], judged: Optional[Dict[str, Any]], counters, divisions: int,
                               run: Any = None):
    """ROADMAP 2.627 (`OMR_RESTING_PLAYERS_WHOLE_BAR`, default ON since 2026-12-23). STAGED EXPORT. THE RESTING PLAYER'S WHOLE REST IS THAT PLAYER'S WHOLE BAR.

    Sean: *"A whole rest means the BAR whatever the meter"* (page-facts §1); 2026-12-15 *"If it's below a line, then it's a whole."*; 2026-12-18 on
    the Oboe bar 167 block hanging under a line beneath the notes, *"Yes whole rest."*; 2026-11-17 (page-facts §1, his confirmed wording) two
    whole-rest readings in one bar are one printed rest seen twice. THE RULE in a musician's words: a whole rest hanging below a line, in a bar
    where the other player plays, is the resting player's whole bar -- written from beat 1, in its own voice, sized to the meter in force.

    Where each value comes from: whole against half from the rest's INK (2.531's line and side, the decided `Q.DURATION` reason
    `rest_hangs_from_own_line`; or 2.270 / 2.600's ink readers, `whole_rest_from_ink`); its beat and its length from the RULE (a whole rest is the
    bar: beat 1, the `<time>` the file has in force, `_lone_whole_rest_is_the_bar`), never from its box's x; one block seen twice by the INK both
    readings were read from (`_rest_block_strokes`), never by their boxes.

    What 2.257's `_own_voice_2257` asked beside this and why it is not asked here (OURS): (1) the other events fill the meter alone -- the bar
    sum was the witness that the rest is not part of the notes' rhythm; here the ink says whole and a whole rest is the bar, and the notes' line
    is still judged on its own by `_bar_holds_out` (a line that does not add up is held out, never padded); (2) a chord among the others -- kept:
    the other player must play (at least one note); (3) no chord's stem down -- one line of notes on a shared staff is stemmed by its pitch
    (the Litolff flutes, stems down), so the direction says nothing about the players; what it guarded, notes that are already two voices, is
    kept as a never (stems both ways).

    NEVER: a rest the ink did not read as a whole (a half rest sitting on a line, an abstained or narrowed rest); a bar with no note (a bar of
    rests is not two players); notes stemmed both ways (the notes are two players already: not this rule's third line); a one-player staff
    (timpani, harp, piano: Sean 2026-11-19); two different blocks (not this rule's to choose); a second rest for one printed block -- where the
    2.600 search read the very ink a box's rest was read from, the search's reading is dropped and counted. Returns `(events, streams)`;
    `(events, None)` = nothing changes."""
    want_q = _bar_quarters(judged)
    if want_q is None or len(events) < 2:
        return events, None
    cands = []
    for e in events:
        det = e.get("rest") or {}
        if (e.get("kind") != "rest" or det.get("class") != "restWhole" or det.get("measure_rest")
                or int(e.get("dots") or 0) or int(det.get("dots") or 0) or not det.get("glyph")):
            continue
        d = rec.verdict(Q.DURATION, det["glyph"])
        if (d and d.get("outcome") == "decided" and d.get("reason") == "rest_hangs_from_own_line") or det.get("whole_rest_from_ink"):
            cands.append(e)
    if not cands:
        return events, None
    if run is not None and run_unison_family(run) == FAMILY_ONE_PLAYER:
        counters["resting_players_whole_bar_refused_one_player_staff"] += 1
        return events, None
    if len(cands) > 1:
        found = [e for e in cands if (e.get("rest") or {}).get("other_players_whole_rest")]
        boxed = [e for e in cands if not (e.get("rest") or {}).get("other_players_whole_rest")]
        inks = [_rest_block_strokes(rec, e) for e in boxed]
        if len(boxed) != 1 or not found or not inks[0] or not all(_rest_block_strokes(rec, e) & inks[0] for e in found):
            counters["resting_players_whole_bar_refused_two_blocks"] += 1
            return events, None
        drop = {id(e) for e in found}           # one printed block seen twice: the box's reading speaks for it (Sean 2026-11-17)
        kept = [e for e in events if id(e) not in drop]
    else:
        found, kept = [], events
    rest = (boxed if found else cands)[0]
    others = [e for e in kept if e is not rest]
    if not any(e.get("kind") == "chord" for e in others):
        return events, None
    dirs = {e.get("stem_direction") for e in others if e.get("kind") == "chord"}
    if "up" in dirs and "down" in dirs:
        counters["resting_players_whole_bar_refused_notes_two_voices"] += 1
        return events, None
    sized = _lone_whole_rest_is_the_bar([rest], judged)
    if sized is None:
        return events, None
    if found:
        counters["resting_players_whole_bar_one_block_seen_twice"] += 1
        counters["other_players_whole_rests_not_given_a_voice"] += len(found)
    counters["measure_rests_sized_alone_in_their_voice"] += 1
    counters["resting_players_whole_bars"] += 1
    _decided("_resting_players_whole_bar", (rest.get("rest") or {}).get("glyph"), "the whole bar, in a voice of its own", None, "the resting player's whole rest beside the playing one's notes")
    return [sized[0] if e is rest else e for e in kept], [others, [sized[0]]]


WHOLE_REST_OWN_STAFF_ENV = "OMR_WHOLE_REST_OWN_STAFF"      # == rhythm.WHOLE_REST_OWN_STAFF_ENV


def _whole_rest_own_staff_on() -> bool:
    # ROADMAP 2.257 r2 (Sean 2026-11-03, 12/12 tiles, "Trace then land"): default ON, deny-list ("0"/"false"/"no"/"off" turns it off)
    return os.environ.get(WHOLE_REST_OWN_STAFF_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _bar_holds_out(events: List[Dict[str, Any]],
                   streams: Optional[List[List[Dict[str, Any]]]],
                   divisions: int, meter: Optional[Dict[str, Any]]
                   ) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.8: the detail of a bar that does not add up, else None.

    Sean, 2026-09-23 (`docs/DECISIONS.md`): *"hold out -- I don't care about
    print right now -- I want to know what we are getting correct"*. A bar we
    could not read to its meter is a bar we could not read. Nothing here pads,
    trims or re-times it: the only outcomes are WRITE IT AS READ and HOLD IT
    OUT.

    The rule, stated once:

    * **PER VOICE, and every voice must fill.** `<backup>` returns the cursor
      to the head of the bar, so a MusicXML reader sees each voice's own
      timeline; a bar whose second voice runs out early is a bar we did not
      read. This is STRICTER than the acceptance proxy's `bar_fill.bar_total`,
      which takes the MAX over voices -- deliberately, because the strict side
      is the one that cannot let a wrong bar through the control.
    * **a chord is one event** (`_event_units`, CLAUDE.md §10).
    * **a LONE measure rest IS the bar, whatever the meter** (CLAUDE.md §10:
      a whole rest means the BAR) -- it is not summed like a note, because
      `<rest measure="yes"/>` carries no note value of its own to compare.
      ⚠️ BUT ITS `<duration>` IS THE METER'S LENGTH OR IT IS NOT THE BAR
      (ROADMAP 2.79): the glyph stands for the bar, so the bar is the one the
      file WRITES, and a lone rest of any other length is held out like any
      bar that does not add up. It used to be exempt from the meter
      altogether, and 29 rests sized for a different meter than the `<time>`
      beside them went through. ⚠️ LONE: a measure rest sharing its voice with
      anything else is NOT the bar, and that voice is summed and judged like
      any other, because two events cannot both occupy the whole bar.
    * **no meter, no verdict** (`_bar_quarters`).

    ⚠️ IT NEVER LOOKS AT WHERE THE BAR IS. A pickup bar and a final bar are
    legitimately short, and NOTHING in the record marks either one -- not the
    dossier (`data/dossiers/*.json` carries `total_measures`,
    `starting_meter`, `meter_changes`, and no anacrusis field), not the works
    row, not any `Q.*`. Special-casing the first or last bar BY POSITION would
    be the exporter deciding, from arithmetic alone, that a short bar it
    cannot read is a short bar the engraver printed. So a genuine pickup is
    held out with the rest, it is named in the report like the rest, and the
    repair is a quantity that says *this bar is a pickup* -- not a rule here.
    """
    want_q = _bar_quarters(meter)
    if want_q is None:
        return None
    want = int(round(want_q * divisions))
    voices: List[Dict[str, Any]] = []
    bad = False
    for stream in (streams if streams is not None else [events]):
        lone_measure_rest = (
            len(stream) == 1
            and bool((stream[0].get("rest") or {}).get("measure_rest")))
        if lone_measure_rest:
            # ⚠️⚠️ ROADMAP 2.79: THE BAR IS THE WRITTEN BAR. This branch used
            # to record `units: want` without looking, so a lone measure rest
            # was the one event never measured against the meter at all --
            # and on Brahms 1/i Breitkopf 29 of them were written 9/8 long
            # (`<duration>` 72) under a `<time>` of 6/8 the same file had
            # just declared (EVALUATE had read the system's OPENING meter,
            # EXPORT writes the one in force at the bar). The acceptance
            # control `bars_add_up` caught what this did not, which is the
            # control working and this exemption being wider than the
            # convention it serves.
            #
            # ⚠️ THE CONVENTION IS UNCHANGED AND SO IS ITS DOMAIN. A whole
            # rest means the BAR whatever the meter, so the rest's length IS
            # the meter's and "does it fill the bar" is answered by that
            # equality and by nothing else -- not by the glyph's own value
            # (a `restWhole` is 4.0 and is correct in 4/4 and in 6/8 alike
            # once sized). A rest that says otherwise means two parts of the
            # system disagree about how long this bar is, and we cannot say
            # which is right: HELD OUT AND COUNTED like every bar that does
            # not add up (rule 8), never trimmed or re-timed here -- sizing
            # is `consequences.size_measure_rest`'s, from the same
            # `meter_at`, and a second sizer in the writer would be a second
            # opinion about the bar. On a correct run this is quiet.
            rest_units = _event_units(stream[0], divisions)
            disagrees = rest_units != want
            voice = {"units": rest_units, "is_the_bar": True}
            if disagrees:
                voice["measure_rest_length_disagrees"] = True
                bad = True
            voices.append(voice)
            continue
        units = sum(_event_units(ev, divisions) for ev in stream)
        voices.append({"units": units, "is_the_bar": False})
        if units != want:
            bad = True
    if not bad:
        return None
    return {"want_units": want, "want_quarters": want_q,
            "divisions": divisions,
            "voices": voices,
            "quarters": [round(v["units"] / divisions, 6) for v in voices]}


def _held_bar_marks(events: Sequence[Dict[str, Any]]) -> Dict[str, int]:
    """What a held-out bar's MARKS would have written, family by family.

    ⚠️⚠️ WITHOUT THIS, ROADMAP 2.8 SILENTLY FALSIFIES FIVE OTHER CONTROLS.
    `articulation_balance`, `ornament_balance` and `wedge_balance` are
    EQUALITIES over `written + not_written`; `fermata_balance` and the arc
    residue are partitions of the same shape. A held-out bar writes none of
    its marks, so every one of them has to arrive in a NAMED bucket or the
    control goes False for correct behaviour — the *"widen it and teach it
    about a legitimate exception"* failure `wedge_balance`'s own docstring
    records this file committing once already.

    ⚠️ EACH LINE MIRRORS ITS RENDER SITE AND NOTHING ELSE. `fermatas` is per
    EVENT because `_measure_events_xml` hoists a chord's fermata onto the
    first `<note>`; `articulations` and `ornaments` are per HEAD because they
    are not spans; `ornaments` goes through `_mxl_ornament_elements` because
    the written counter counts ELEMENTS THE RENDERER CAN SPELL, not marks;
    `slurs` and `wedges` count the non-`stop` end only, exactly as the render
    does. Counting any of them by a rule of its own would be a second opinion
    about what the file would have held.
    """
    out: Dict[str, int] = collections.Counter()
    for ev in events:
        heads = ev.get("noteheads") or []
        for head in heads:
            out["articulations"] += len(head.get("articulations") or ())
            # ⚠️ ROADMAP 2.12c, its own key -- see `_merged_articulations`.
            out["dot_role_articulations"] += len(
                head.get("dot_role_articulations") or ())
            out["ornaments"] += len(
                _legacy._mxl_ornament_elements(head.get("ornaments") or []))
            out["slash_tremolos"] += int(bool(head.get("slash_tremolo")))       # ROADMAP 2.458
            if head.get("tied_to_next"):
                out["ties"] += 1
        if any(h.get("fermata") for h in heads):
            out["fermatas"] += 1
        rest = ev.get("rest") or {}
        if rest.get("fermata"):
            out["fermatas"] += 1
        for _n, kind in (ev.get("slur_states") or ()):
            if kind != "stop":
                out["slurs"] += 1
        for _n, kind in (ev.get("wedge_states") or ()):
            if kind != "stop":
                out["wedges"] += 1
    return dict(out)


def _bar_event_rows(events: Sequence[Dict[str, Any]]) -> int:
    """Log rows this bar would have written: noteheads + rests, chords flat.

    ⚠️ COUNTED OFF THE EVENTS AND NOT OFF `cell.detections`, because the
    accounting equality's other side (`counters["notes"]`, `["rests"]`,
    `["measure_rests_read"]`) is also counted off the events -- one per
    notehead and one per rest. A detection `group_chords_in_measure` does not
    turn into an event is written by nobody today, and counting it here would
    make `to_musicxml` raise for a shortfall that predates this refusal.
    """
    n = 0
    for ev in events:
        # ROADMAP 2.175: a unison head's second voice is not a second row of the log
        n += sum(1 for h in (ev.get("noteheads") or ()) if not h.get("unison_twin"))
        if ev.get("rest"):
            n += 1
    return n


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.117 -- a bar that does not add up keeps what was read
# ─────────────────────────────────────────────────────────────────────────────
#
# STAGE: EXPORT, STAGED path only (CLAUDE.md §3). Fenced functions:
# `partial_bars_mode`, `_attach_unplaced`, `_partial_bar_plan`,
# `_plan_one_stream`, `_scrub_cut_beams`, `_mark_kept_onsets`, `_gap_xml`,
# `_unread_bracket_xml`, `_unread_gap_direction_xml`, `_partial_measure_xml`, and the one branch in
# `_part_xml` / `lilypond._collect_bars` that calls them.
#
# CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED (Sean, 2026-10-14
# asked for this; the encoding below is NOT confirmed by him):
#   * ASSUMED: an event's ONSET is certain when every event before it in its
#     voice (back to the opening barline) was read with a certain DURATION and
#     no unread glyph lies before it in x -- and, symmetrically, a trailing
#     event's onset is certain when every later event (up to the closing
#     barline) was read the same way and the bar's length is known. Only the
#     span between is unread. A bar sum never SUPPLIES a value here: it only
#     sizes the span we say we could not read (the way a held-out bar's rest
#     is sized), and the span is drawn red and worded "unread".
#   * FALSIFIED BY: a print crop where a written prefix/suffix event sits at
#     the wrong beat (a note the detector MISSED before it, which the old
#     hold-out would also not have seen unless the bar was short), or a gap the
#     print shows holding no music. Sean reads the side-by-side crops.
#   * SEAN, 2026-10-14: the gap is an empty red bracket over an invisible
#     span (no rest glyph), the kept notes are written blue (GUESSED).
#   * NOT CONFIRMED: that a duration-GUESSED event ends a prefix (its onset is certain,
#     the next one's is not); that a refused glyph the detector boxed too
#     narrow counts as a possible head (strict) rather than ink.

#: ROADMAP 2.117. A glyph EXPORT refused inside a partial bar's gap. Its own
#: name so a reader can tell "the bar did not add up" from "this was the
#: unread span of a bar we kept the rest of".
_GAP_REFUSAL = "unread_gap_in_partial_bar"
UNREAD_BAR_MARK_WORDS[_GAP_REFUSAL] = "unread"

#: ROADMAP 2.374 (a): what a read head still dropped from a partial bar is counted under (flag `OMR_GAP_UNREAD_ONLY`), each its own reason
#: so none hides under the generic gap: its onset cannot be known from the page and the bar sum, because ...
_GAP_BETWEEN_REFUSAL = "read_head_between_unread_marks"    # ... an unread box stands on each side of it (the size of the span before it is unknown)
_GAP_INSIDE_REFUSAL = "read_head_inside_an_unread_box"     # ... its own centre is inside an unread box's ink (the same ink, or a chord member)
_GAP_UNSURE_REFUSAL = "onset_unsure_beside_the_gap"        # ... a value before it was only guessed, or the gap cut a tuplet group


def _read_head_the_box_stands_over(u: Dict[str, Any], events: Sequence[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.374 r2 (a2): the EVENT whose read head an unread box stands straight above or below -- their ink spans share more than half of
    the narrower one's width, so the box starts WHEN THE HEAD DOES (a chord mate the reader could not value, or another voice's note struck
    with it; engraving aligns what sounds together). `x` is the box's centre and `w` its width. A box whose own ink is on a read head is
    never this (`_box_on_a_read_head`). None where no read head stands over the same x."""
    w = float(u.get("w") or 0.0)
    if w <= 0.0:
        return None
    ux0, ux1 = float(u["x"]) - w / 2.0, float(u["x"]) + w / 2.0
    best, best_share = None, 0.0
    for ev in events:
        for h in ev.get("noteheads") or ():
            bb = h.get("bbox")
            if h.get("glyph") == u.get("sub") or not (isinstance(bb, (list, tuple)) and len(bb) == 4) or float(bb[2]) <= 0.0:
                continue
            share = (min(ux1, bb[0] + bb[2]) - max(ux0, bb[0])) / min(w, float(bb[2]))
            if share > 0.5 and share > best_share:
                best, best_share = ev, share
    return best


def _gap_box_is_scrap(reason: Optional[str]) -> bool:
    """ROADMAP 2.374 (a): a refused box that is NOT a mark of this bar -- a sliver, a clipped fragment, a piece of a rest, a box another reader
    named as other ink. It may not stretch a gap over a read head. (`_NOT_A_GAP_REASONS` already kept the positively-identified ones out of
    `unplaced`; `ink_is_a_whole_rest` is a rest read as ink, a real mark.)"""
    if not reason:
        return False
    if reason in _DROPPED_HEAD_SCRAPS:
        return True
    return reason.startswith(("not_a_notehead:", "not_a_rest:", "rest_"))

#: Refusals that say the box is NOT an unread symbol of THIS staff's bar: the
#: ink was positively identified as something else, or is a duplicate of a box
#: that stands for it (a duplicate whose twin was itself refused is in the
#: list through the twin), or belongs to another staff / no bar at all. Every
#: OTHER refusal (a narrowed or abstained duration, a pitch not read, a box
#: too narrow or clipped to be sure, an owner not read, ink read as a whole
#: rest) may be a real head or rest, so it marks a place we cannot be sure of.
#: ⚠️ `too_narrow` stays a GAP: Sean read one such box as a real eighth rest
#: (2.80 tile 1).
_NOT_A_GAP_REASONS = frozenset({
    "owned_by_another_staff", "mark_group_duplicate",
    "not_a_notehead:belongs_to_a_nearer_staff",
    # 2026-11-22 (`OMR_RELOCATE_AT_EXPORT`): a box owned elsewhere whose own ink is not one head, or whose ink is another
    # named mark, is not a note of any staff
    "relocation_not_a_head_by_ink", "relocation_on_another_mark",
    # and a head inside the owner's own bar view that the owner drew no box for is not this lane's case: counted under
    # its own name, left as the pre-relocation export left it (not a gap); see `_beyond_owner_view`
    "relocation_inside_owner_view",
    "not_a_notehead:stacked_head_duplicate",
    "not_a_notehead:notehead_is_a_duplicate_box",
    "not_a_rest:rest_is_a_duplicate_box",
    "not_a_notehead:is_a_time_signature_digit",
    "not_a_notehead:is_a_meter_digit", "not_a_rest:rest_is_a_meter_digit",
    "not_a_notehead:is_a_clef", "not_a_notehead:is_a_dot",
    "not_a_notehead:is_a_beam_piece", "not_a_notehead:on_a_barline",
    "not_a_notehead:less_than_half_a_heads_ink",
    "not_a_notehead:is_the_flag_at_a_stems_end",
    "not_a_notehead:is_the_beam_at_a_stems_end",      # ROADMAP 2.687 round 5: the beam's ink at a stem's end, not a head
    "not_a_notehead:is_a_rest_twin", "not_a_notehead:is_a_rest_shape",
    "not_a_rest:rest_is_a_barline",
    "not_a_notehead:tremolo_slash_crosses_stem",
    "not_a_notehead:on_a_dynamic_letter", "not_a_rest:rest_has_a_stem",
    "not_a_rest:rest_in_a_key_signature_slot",
    "not_a_notehead:notehead_in_a_key_signature_slot",
    # ROADMAP 2.181: a box a READ claim holds is positively another mark's ink
    "not_a_notehead:claimed_by:clef", "not_a_notehead:claimed_by:meter", "not_a_notehead:claimed_by:leading_column",
    "not_a_rest:claimed_by:clef", "not_a_rest:claimed_by:meter", "not_a_rest:claimed_by:leading_column",
    # ROADMAP 2.183: the key signature's own ink (the 2.100 gates' reasons, now one claim)
    "not_a_notehead:claimed_by:key_signature", "not_a_rest:claimed_by:key_signature",
    # ROADMAP 2.221 m1/m1b: a READ word's / dynamic's / bracket's ink, claimed page-wide (flags OMR_CLAIM_WORDS_FIRST / OMR_CLAIM_BRACKETS_FIRST)
    "not_a_notehead:claimed_by:word", "not_a_rest:claimed_by:word", "not_a_notehead:claimed_by:bracket", "not_a_rest:claimed_by:bracket",
    # ROADMAP 2.277 (flag OMR_CLAIM_FINAL): a box mostly on a barline's / a later layer's claimed ink is that mark's ink
    "not_a_notehead:claimed_by:barline", "not_a_rest:claimed_by:barline",
    "not_a_notehead:claimed_by:page_claim", "not_a_rest:claimed_by:page_claim",
    # ROADMAP 2.371 part 1 (flag OMR_HEAD_ON_ANOTHER_MARKS_INK; never a fate with it OFF): a head box on a later mark's settled ink is that mark's ink
    "not_a_notehead:claimed_by:dot", "not_a_notehead:claimed_by:dynamic", "not_a_notehead:claimed_by:rest",
    "not_a_notehead:claimed_by:accidental", "not_a_notehead:claimed_by:articulation", "not_a_notehead:claimed_by:text", "not_a_notehead:claimed_by:beam",
    "cell_past_the_last_bar", "bar_count_not_decided",
    "staff_not_identified", "owner_staff_has_no_measures",
    "relocation_collides",
})


#: ROADMAP 2.277: the fates of a box refused BY a barline's / a later layer's claimed ink (in `_NOT_A_GAP_REASONS`: no unread gap)
_CLAIM_GAP_REASONS = frozenset({
    "not_a_notehead:claimed_by:barline", "not_a_rest:claimed_by:barline",
    "not_a_notehead:claimed_by:page_claim", "not_a_rest:claimed_by:page_claim",
    # ROADMAP 2.371 part 1: a later mark's settled ink
    "not_a_notehead:claimed_by:dot", "not_a_notehead:claimed_by:dynamic", "not_a_notehead:claimed_by:rest",
    "not_a_notehead:claimed_by:accidental", "not_a_notehead:claimed_by:articulation", "not_a_notehead:claimed_by:text",
    "not_a_notehead:claimed_by:beam"})


def _mark_claimed_gap_events(events: List[Dict[str, Any]]) -> int:
    """ROADMAP 2.277 (the hold, Brahms p8 m47: a dotted half read as a half): a false unread gap used to put a bar's kept notes in blue
    (`_mark_kept_onsets`); refusing the sliver by its claim removes the gap, and a bar that then does NOT add up would write the same notes
    plain READ. A claim may remove a gap, never promote a neighbour from GUESSED to READ: every event of such a bar without a guess of its own is
    GUESSED, the rule named apart so the report counts it. Returns how many events it marked."""
    n = 0
    g = {"stage": "EXPORT", "rule": "bar_sum_wrong_after_claimed_gap", "quantity": "onset", "candidates": [], "chosen": {}}
    for ev in events:
        if ev.get("kind") == "rest":
            det = ev.get("rest")
            if isinstance(det, dict) and _add_guess(det, dict(g), "claimed_gap_bar"):
                n += 1
            continue
        for h in ev.get("noteheads") or ():
            if _add_guess(h, dict(g), "claimed_gap_bar"):
                n += 1
    return n


def _attach_unplaced(rec: Record, runs: Dict[str, StaffRun],
                     fates: Dict[str, str]) -> None:
    """File every refused glyph that may be a real symbol onto its bar's
    `Cell.unplaced` (ROADMAP 2.117). Reads `fates` -- `_place_notes`' own
    per-subject ledger -- and the glyph's box; decides nothing.

    ⚠️ A bar with no written event has no `Cell`, and needs none: it exports
    as unread already. A head the owner staff holds is in
    `_NOT_A_GAP_REASONS`, not a gap on this staff.
    """
    boxes = {o["subject"]: o["value"] for o in rec.obs_of(Q.GLYPH_BOX)}
    for sub, reason in fates.items():
        if reason in _CLAIM_GAP_REASONS:
            v = boxes.get(sub)
            s = _parse_subject(sub)
            run = runs.get(_staff_key(s["page"] or 0, s["system"] or 0, s["staff"] or 0))
            cell = run.cells.get(s["cell"] or 0) if run is not None else None
            if cell is not None and v and len(v) == 5:
                cell.claimed_slivers.append({"sub": sub, "reason": reason, "x": float(v[1]) + float(v[3]) / 2.0})
            continue
        if reason in ("written", "written_relocated") \
                or reason in _NOT_A_GAP_REASONS:
            continue
        v = boxes.get(sub)
        if not v or len(v) != 5:
            continue
        s = _parse_subject(sub)
        run = runs.get(_staff_key(s["page"] or 0, s["system"] or 0,
                                  s["staff"] or 0))
        if run is None:
            continue
        cell = run.cells.get(s["cell"] or 0)
        if cell is None:
            continue
        _name, x, _y, w, _h = v
        cell.unplaced.append({"sub": sub, "reason": reason,
                              "x": float(x) + float(w) / 2.0,
                              "w": float(w), "y": float(_y), "h": float(_h)})      # ROADMAP 2.374 (a): y, h say whether the box is a read head's own ink


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.333 -- a dropped head must not hide (flag OMR_DROPPED_HEAD_MARKS, default spot)
# ─────────────────────────────────────────────────────────────────────────────
#
# STAGE: EXPORT, STAGED path only. Fenced functions: `dropped_head_marks_mode`, `_file_dropped_heads`, `_dropped_head_words`,
# `_dropped_head_spot_xml`, `_dropped_head_onset`, and the plain-bar branch of `_part_xml` that calls them.
#
# THE CAUSE (Sean 2026-11-22, "I don't want things hiding"): a bar is judged by the notes EXPORT WROTE (`_bar_holds_out`). A head
# refused on the way out that may be a real note is read only after a bar fails (`Cell.unplaced`, 2.117), and a head refused
# `owned_by_another_staff` never at all -- so a bar that still adds up without it, or whose second error cancels the first, is
# written plain. The bar sum is the weakest witness and can only confirm (CLAUDE.md section 4); here it was the only one.
#
# THE RULE, as a musician would say it: a head the detector boxed and we did not write MAY BE A REAL NOTE when it is a whole
# head-sized mark the reader took for a head (it passed the notehead checks and was refused only for its value, pitch, owner
# or chord), and no written note -- on this staff or the neighbouring one -- stands on the same ink.
# Its nevers, in the same words: never a box too narrow to be a head (dots, barline slivers, rest pieces: at most 3 of 12 real,
# `benchmarks/page-ledger-2026-11/FINDINGS.md` "A dropped head can hide"); never a clipped fragment (0 of 12 real); never a box
# the reader named as other ink (`_NOT_A_GAP_REASONS`, any `not_a_notehead:*`); never a second box on a head that IS written,
# nor a neighbouring staff's copy that is written there (the same ink: `judged.boxes_overlap`). A head refused
# `owned_by_another_staff` counts only when no written head stands on its ink (7 of 12 were real printed heads; 5 had
# nothing written near) and is marked on the staff it was filed on (the owner staff wrote nothing there either).
#
# TWO MODES (the test chooses): `bar` -- the bar is marked as the file marks a bar it could not fully read (a red bracket and
# red words naming the dropped head), every note written as read; `spot` -- the bar's notes stay as written and the place of
# the unwritten head carries its own red `unread note` words, at its onset, nothing invented (no note, no rest, no time).
#
# CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: that a refused head-sized box with no written twin is worth a
# musician's look (falsified by a seeded sample of marked bars that are right as written); the words are ours, not Sean's.
# The LilyPond twin draws the spot (ROADMAP 2.345); the `bar` mode bracket it does not.
DROPPED_HEAD_MARKS_ENV = "OMR_DROPPED_HEAD_MARKS"
DROPPED_HEAD_WORD_PREFIX = "a note not written"
DROPPED_HEAD_SPOT_WORD = "unread note"

#: what a dropped head's refusal says, in a musician's words (the bar mark names it)
_DROPPED_HEAD_REASON_WORDS = {
    "duration_narrowed": "value not read", "duration_abstained": "value not read", "duration_absent": "value not read",
    "chord_value_undecided": "chord value not read", "no_pitch": "pitch not read",
    "owned_by_another_staff": "staff not decided", "unread:wide_box_unread": "head not read",
    "unread:taller_than_one_head": "not one head", "unread:taller_than_one_rest": "not one rest",
    "relocation_inside_owner_view": "its staff drew no head here",
}
#: refusals that say the box is not a whole head (the two measured scrap classes) -- never a dropped note
_DROPPED_HEAD_SCRAPS = frozenset({"not_a_notehead:too_narrow", "not_a_notehead:clipped_fragment",
                                  # 2.270: ink narrower than a head (a piece of a sign) / ink across a stem on both sides (a slash)
                                  "ink_not_head_shaped", "ink_straddles_a_stem"})


#: ROADMAP 2.351 (`OMR_INSIDE_VIEW_DROP_MARKED`, default ON, Sean 2026-11-26 "Land the mark a dropped note."). STAGED EXPORT. THE RULE: a note read and decided is never dropped
#: unmarked. `relocation_inside_owner_view` (2026-11-22 lane-owner-writes, ROADMAP 2.58 / 2.337, `_plan_relocation` step 3b) refuses a
#: head another staff owns, that the owner's own bar view could see but drew no box for -- written there it could count one head's ink
#: twice (the owner wrote it a step off) or write a ledger stroke, a tie end or a word as a note. It was filed as not-a-gap, so the
#: note vanished silently. With this flag (ON) the refusal stands (nothing is written) and the place is MARKED like every other dropped
#: head that may be a note (2.333's spot). NEVER writes the head; never marks a box whose ink a written note already holds
#: (`_file_dropped_heads`' own test). MEASURED (20261123-night, whole movement, our look at the crops, not Sean's): 4 such drops --
#: Litolff p10 `glyph/10/1/1/11/2`, `glyph/10/1/2/9/7`, `glyph/10/1/2/10/6`, stacked hollow half heads on one stem (real notes, lost
#: today), and Brahms p5 `glyph/5/0/8/3/16`, a box on the `e` of "cresc." (not a note: marked, a look for Sean, nothing invented).
INSIDE_VIEW_DROP_MARKED_ENV = "OMR_INSIDE_VIEW_DROP_MARKED"


def inside_view_drop_marked_enabled() -> bool:
    """ROADMAP 2.351, `OMR_INSIDE_VIEW_DROP_MARKED`, default ON (unset = ON; an explicit 0/false/no/off disables)."""
    return os.environ.get(INSIDE_VIEW_DROP_MARKED_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def dropped_head_marks_mode() -> str:
    """`OMR_DROPPED_HEAD_MARKS`: `spot` (DEFAULT, unset; Sean 2026-11-23) or `bar`; `off`/`0`/anything else is `off`."""
    v = os.environ.get(DROPPED_HEAD_MARKS_ENV, "spot").strip().lower()
    return v if v in ("bar", "spot") else "off"


def _dropped_head_may_be_a_note(reason: Optional[str]) -> bool:
    """The refusal half of the rule: refused for its value, pitch, owner or chord -- not as a scrap, not as other ink."""
    if not reason or reason in ("written", "written_relocated") or reason in _DROPPED_HEAD_SCRAPS:
        return False
    if reason == "owned_by_another_staff":
        return True
    if reason == "relocation_inside_owner_view" and inside_view_drop_marked_enabled():
        return True             # ROADMAP 2.351: a decided head the owner drew no box for is marked, never dropped unmarked
    if reason in _NOT_A_GAP_REASONS or reason in _CLAIM_GAP_REASONS:
        return False
    if reason.startswith(("not_a_notehead:", "not_a_rest:", "rest_")) or reason in ("ink_is_a_whole_rest", _GAP_REFUSAL):
        return False
    return True


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.684 (b) -- a head refused as "not a note" with nothing written at its own place leaves a mark (flag
# OMR_REFUSED_HEAD_LEAVES_A_MARK, ON since landing run 11, 2026-12-27)
# ─────────────────────────────────────────────────────────────────────────────
#
# STAGE: EXPORT, STAGED path only. Fenced functions (2.684): `refused_head_leaves_a_mark_enabled`, `_refused_head_may_be_a_note`,
# `_refused_head_context`, `_refused_head_stays_silent`, `_owner_run_of`, `_owner_writes_its_pitch`, `_relocated_head_is_head_tall`, `_refused_head_on_a_marked_head`, and their call sites in `_file_dropped_heads`.
#
# THE CAUSE (Probe DJ, checked on this tree): `_dropped_head_may_be_a_note` returns False for every `not_a_notehead:` reason, so a head
# box ADJUDICATE refused as not a note leaves the file with no mark at its spot (rule [4.2]). Most such refusals are right -- the second
# box on a head that IS written (a cut piece, a duplicate box, a tall box over two written heads) -- but the second head of a two-note
# chord on one stem is refused the same way when the measure covers both heads' ink, and then nothing says it was there.
#
# THE RULE, as a musician says it: a head the reader refused as "not a note", where no written note stands at that head's own place --
# its own line or space, in its own column -- is a note that may be lost, and its spot carries the red "unread note" word in the part
# that owns the staff (2.333's spot mark; no new kind of mark). NEVER where a written note stands at its place: (1) its own height
# (its ink where a head-ink reading exists, else its box) lies within 0.4 of a space of a written head's in the same column, or (2) the
# written heads of its column cover 80% of its own height (a tall box over two written heads), or (3) a written head of its staff in its
# column stands on its own line or space (its ink place; for a cut piece also the line the cut was read from); NEVER for a refusal whose
# ink a read mark of another kind claims (`claimed_by:*`, a dynamic's letter, a read meter, an arc's tail, a beam piece, a dot, a
# rest's shape, `_REFUSED_HEAD_OTHER_INK`) or one the refusal gives to a nearer staff (`belongs_to_a_nearer_staff`: never a mark in the wrong part) or a scrap (too narrow, a clipped fragment);
# NEVER a mark less than 0.85 of a space tall (a dot, a rest's bar, a slur's end); NEVER a head that needs ledger lines where they
# were not all found (page-facts: a far note always has its ledger lines -- "no rungs either way" is ours to abstain on, not a note to mark);
# NEVER a second word on one lost note (a marked head of its bar in its column on its line or space: `_refused_head_on_a_marked_head`);
# never a note invented, a pitch written, or a count of the file changed: only the red word is added. A head refused
# `relocation_inside_owner_view` (2.351, already marked) is marked in the bar of the staff that OWNS it (`Q.GLYPH_OWNER`), same system
# and bar, not in the staff whose bar drew the box -- NEVER where the owner's bar already writes a head of that pitch in its column
# (`_owner_writes_its_pitch`: the owner's note seen twice) or for a box less than a head tall; the mark then stays where 2.351 puts it.
#
# CONVENTION ASSUMED: a written head and a second box on it stand within 0.4 space of each other, two heads of a chord at least half a
# space apart (a second); WHAT WOULD FALSIFY IT: a cut piece more than 0.4 space off its head's centre with no step reading, or a second
# whose box covers its neighbour 80%; NOT CONFIRMED (the three numbers are ours, measured on the 12-25 reads of his nine pages).
REFUSED_HEAD_LEAVES_A_MARK_ENV = "OMR_REFUSED_HEAD_LEAVES_A_MARK"
#: refusals whose ink another reader of another kind read and claims -- never a note's mark
_REFUSED_HEAD_OTHER_INK = tuple("not_a_notehead:" + r for r in (
    "claimed_by", "on_a_dynamic_letter", "on_a_read_meter", "is_an_arc_tail", "is_a_beam_piece", "is_the_beam_at_a_stems_end", "is_the_flag_at_a_stems_end", "less_than_half_a_heads_ink", "is_a_dot", "is_a_meter_digit",
    "is_a_time_signature_digit", "is_a_rest_shape", "is_a_rest_twin", "stem_end_ink_claimed",
    # the refusal itself says the head is ANOTHER staff's: a mark here would stand in the wrong part (its owner's drop is 2.351's path)
    "belongs_to_a_nearer_staff"))
REFUSED_HEAD_SAME_PLACE_SPACES = 0.4
REFUSED_HEAD_COVERED_SHARE = 0.8
REFUSED_HEAD_MIN_HEIGHT_SPACES = 0.85


def refused_head_leaves_a_mark_enabled() -> bool:
    """`OMR_REFUSED_HEAD_LEAVES_A_MARK` (ROADMAP 2.684 (b)), default ON, landed 2026-12-27 (landing run 11): ON unless set to 0, false, no or off. EXPORT only."""
    return os.environ.get(REFUSED_HEAD_LEAVES_A_MARK_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _refused_head_may_be_a_note(reason: Optional[str]) -> bool:
    """2.684 (b): a `not_a_notehead:` refusal that is not a scrap and not another mark's ink."""
    return bool(reason) and reason.startswith("not_a_notehead:") and reason not in _DROPPED_HEAD_SCRAPS \
        and not reason.startswith(_REFUSED_HEAD_OTHER_INK)


def _head_own_extent(rec: Record, sub: str, page_box: Dict[str, Tuple[int, List[float]]]) -> Tuple[Optional[List[float]], str]:
    """A head's own extent in page px: its head-ink reading (`Q.HEAD_INK` `trimmed`; a stem-end head's `ink_trimmed`) -- "ink" --, else
    its box -- "box"."""
    for o in rec.obs(Q.HEAD_INK, sub):
        t = (o.get("detail") or {}).get("trimmed")
        if isinstance(t, (list, tuple)) and len(t) == 4:
            return [float(x) for x in t], "ink"
    for o in rec.obs(Q.GLYPH_BOX, sub):
        t = (o.get("detail") or {}).get("ink_trimmed")
        if isinstance(t, (list, tuple)) and len(t) == 4:
            return [float(x) for x in t], "ink"
    pb = page_box.get(sub)
    return (list(pb[1]), "box") if pb else (None, "")


def _head_steps(rec: Record, sub: str) -> List[int]:
    """The line or space a head stands on, read from its ink (`Q.NOTEHEAD_STAFF_POSITION_INK`, rounded) and, for a cut piece, the line the
    cut was read from (`head_cut_signal.line_half_step` of its refusal)."""
    out: List[int] = []
    for o in rec.obs(Q.NOTEHEAD_STAFF_POSITION_INK, sub):
        if isinstance(o.get("value"), (int, float)) and not isinstance(o.get("value"), bool):
            out.append(int(round(float(o["value"]))))
    v = rec.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub)
    hc = ((v or {}).get("detail") or {}).get("head_cut_signal") or {}
    if isinstance(hc.get("line_half_step"), int) and not isinstance(hc.get("line_half_step"), bool):
        out.append(int(hc["line_half_step"]))
    return out


def _refused_head_written_name(rec: Record, sub: str) -> Optional[str]:
    """2.684 (b): a written head's pitch as letter and octave (`'Bb4'` -> `'B4'`), from its `Q.PITCH` verdict; None without one."""
    v = rec.value(Q.PITCH, sub)
    if not isinstance(v, str) or len(v) < 2 or v[0] not in "ABCDEFG" or not v[-1].isdigit():
        return None
    return v[0] + v[-1]


def _refused_head_context(rec: Record, fates: Dict[str, str], page_box: Dict[str, Tuple[int, List[float]]]) -> Dict[str, Any]:
    """2.684 (b): per page, every WRITTEN head with its own extent and steps, and the page's staff space in px read from the heads' own
    ink (median of `Q.HEAD_INK` trimmed height over its height in spaces)."""
    written: Dict[int, List[Tuple[str, List[float], List[int]]]] = collections.defaultdict(list)
    for sub, reason in fates.items():
        if reason in ("written", "written_relocated") and sub in page_box and rec.obs(Q.NOTEHEAD_CLASS, sub):
            ext, _src = _head_own_extent(rec, sub, page_box)
            if ext is not None:
                written[page_box[sub][0]].append((sub, ext, _head_steps(rec, sub)))
    ratios: Dict[int, List[float]] = collections.defaultdict(list)
    for o in rec.obs_of(Q.HEAD_INK):
        d = o.get("detail") or {}
        t, e = d.get("trimmed"), d.get("extent_sp")
        if isinstance(t, (list, tuple)) and len(t) == 4 and isinstance(e, (list, tuple)) and len(e) == 2 and e[1] and float(e[1]) > 0.8:
            ratios[_parse_subject(o["subject"])["page"] or 0].append((float(t[3]) - float(t[1])) / float(e[1]))
    space = {pg: statistics.median(v) for pg, v in ratios.items() if v}
    return {"written": written, "space": space, "page_box": page_box}


def _refused_head_stays_silent(rec: Record, sub: str, ctx: Dict[str, Any]) -> Optional[str]:
    """2.684 (b): the reason a refused head leaves NO mark, or None (it is marked). Reads the head's own extent and place (ink where read,
    else box) against the written heads'."""
    pg = ctx["page_box"][sub][0]
    sp = ctx["space"].get(pg)
    ext, _src = _head_own_extent(rec, sub, ctx["page_box"])
    if not sp or ext is None:
        return "refused_head_no_space_or_extent"
    cy = (ext[1] + ext[3]) / 2.0
    steps = set(_head_steps(rec, sub))
    staff = sub.split("/")[1:4]
    # the note the file writes is named by its pitch: the refused head's own steps named under its staff's clef (a written head whose box
    # stands a step off but whose pitch is this head's -- full-size p8 Oboe 272 D5 -- stands at this place)
    from ..pitch_resolver import _pitch_from_position
    clef = rec.value(Q.CLEF, "staff/" + "/".join(staff))
    names = {n[0] + n[-1] for n in (_pitch_from_position(st, str(clef)) for st in steps) if n} if clef else set()
    covered: List[Tuple[float, float]] = []
    for wsub, w, wsteps in ctx["written"].get(pg, ()):
        if min(ext[2], w[2]) - max(ext[0], w[0]) < 0.5 * (w[2] - w[0]):
            continue                                    # not in its column
        if abs((w[1] + w[3]) / 2.0 - cy) <= REFUSED_HEAD_SAME_PLACE_SPACES * sp:
            return "a_written_note_at_its_own_place"
        if wsub.split("/")[1:4] == staff and (steps & set(wsteps) or (names and _refused_head_written_name(rec, wsub) in names)):
            return "a_written_note_on_its_own_step"
        lo, hi = max(w[1], ext[1]), min(w[3], ext[3])
        if hi > lo:
            covered.append((lo, hi))
    tot, cur = 0.0, None
    for lo, hi in sorted(covered):
        if cur is None or lo > cur[1]:
            if cur is not None:
                tot += cur[1] - cur[0]
            cur = [lo, hi]
        else:
            cur[1] = max(cur[1], hi)
    if cur is not None:
        tot += cur[1] - cur[0]
    if tot >= REFUSED_HEAD_COVERED_SHARE * max(1e-6, ext[3] - ext[1]):
        return "a_written_note_covers_its_ink"
    if (ext[3] - ext[1]) < REFUSED_HEAD_MIN_HEIGHT_SPACES * sp:
        return "refused_head_not_head_tall"
    v = rec.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub)
    u = ((v or {}).get("detail") or {}).get("unladdered_signal") or {}
    if u.get("ledger_expected") and int(u.get("ledger_found") or 0) < int(u["ledger_expected"]):
        return "refused_head_far_ledger_lines_not_read"
    return None


def _owner_run_of(rec: Record, runs: Dict[str, StaffRun], sub: str, fallback: Optional[StaffRun]) -> Optional[StaffRun]:
    """2.684 (b): the run of the staff `Q.GLYPH_OWNER` decided for `sub`, in the same system (the bar is the same cell index there);
    `fallback` where no owner was decided or its staff has no run."""
    v = rec.verdict(Q.GLYPH_OWNER, sub)
    if not v or v.get("outcome") != "decided" or not isinstance(v.get("value"), str):
        return fallback
    parts = v["value"].split("/")
    if len(parts) < 4 or parts[0] != "staff":
        return fallback
    s = _parse_subject(sub)
    if (int(parts[1]), int(parts[2])) != (s["page"] or 0, s["system"] or 0):
        return fallback
    return runs.get(_staff_key(int(parts[1]), int(parts[2]), int(parts[3]))) or fallback


def _owner_writes_its_pitch(rec: Record, sub: str, owner: StaffRun, ctx: Dict[str, Any]) -> bool:
    """2.684 (b): the owner's bar already writes this head -- a written head of the owner staff, same bar, in its column (half its width,
    own extents: ink where read, else box), named by the pitch the owner's reading gave this head (`Q.PITCH`, letter and octave). There
    the head is the owner's written note seen a second time, and the mark is NOT moved into the owner's bar (it stays where 2.351 puts it)."""
    name = _refused_head_written_name(rec, sub)
    pb = ctx["page_box"].get(sub)
    ext, _src = _head_own_extent(rec, sub, ctx["page_box"])
    if name is None or pb is None or ext is None:
        return False
    cell = _parse_subject(sub)["cell"]
    for wsub, w, _ws in ctx["written"].get(pb[0], ()):
        ws = _parse_subject(wsub)
        if (ws["page"], ws["system"], ws["staff"], ws["cell"]) != (owner.page, owner.system, owner.staff, cell):
            continue
        if min(ext[2], w[2]) - max(ext[0], w[0]) >= 0.5 * (w[2] - w[0]) and _refused_head_written_name(rec, wsub) == name:
            return True
    return False


def _relocated_head_is_head_tall(rec: Record, sub: str, ctx: Dict[str, Any]) -> bool:
    """2.684 (b): the 2.351 mark moves to the owner's bar only for a box a head tall (its own extent, ink where read, at least
    `REFUSED_HEAD_MIN_HEIGHT_SPACES` of the page's space); a sliver's mark stays where 2.351 puts it (full-size p1 Timpani 43)."""
    pb = ctx["page_box"].get(sub)
    ext, _src = _head_own_extent(rec, sub, ctx["page_box"])
    sp = ctx["space"].get(pb[0]) if pb else None
    return bool(sp and ext is not None and (ext[3] - ext[1]) >= REFUSED_HEAD_MIN_HEIGHT_SPACES * sp)


def _refused_head_on_a_marked_head(rec: Record, sub: str, b: List[float], marked: Sequence[Tuple[str, List[float]]]) -> bool:
    """2.684 (b): a refused head is a second box on a head already marked unread -- a marked head of its own staff and bar, in its column
    (half the marked box's width), on the same line or space (`_head_steps`: its ink place). One lost note carries one red word (full-size
    p3 Trumpet 103: a cut piece of the F5 whose value was not read)."""
    steps = set(_head_steps(rec, sub))
    if not steps:
        return False
    s = _parse_subject(sub)
    for msub, m in marked:
        ms = _parse_subject(msub)
        if (ms["page"], ms["system"], ms["staff"], ms["cell"]) != (s["page"], s["system"], s["staff"], s["cell"]):
            continue
        if min(b[2], m[2]) - max(b[0], m[0]) >= 0.5 * (m[2] - m[0]) and steps & set(_head_steps(rec, msub)):
            return True
    return False


def _file_dropped_heads(rec: Record, runs: Dict[str, StaffRun], fates: Dict[str, str]) -> Dict[str, int]:
    """ROADMAP 2.333. File every refused head that may be a real note (the rule above) onto its bar's `Cell.dropped_heads`:
    `{"sub", "reason", "x", "w"}`, `x` in the canonical frame of an event's `x_position`. Reads `fates`, the boxes and the
    head class; decides nothing. Boxes on one ink are ONE dropped head (a box of its own staff before an `owned_by_another_staff` copy). Returns counts by outcome."""
    if dropped_head_marks_mode() == "off":
        return {}
    from .judged import boxes_overlap
    out: Dict[str, int] = collections.Counter()
    page_box: Dict[str, Tuple[int, List[float]]] = {}
    canon: Dict[str, Any] = {}
    for o in rec.obs_of(Q.GLYPH_BOX):
        sub = o["subject"]
        b = (o.get("detail") or {}).get("bbox_page_px")
        if isinstance(b, (list, tuple)) and len(b) == 4:
            page_box.setdefault(sub, (_parse_subject(sub)["page"] or 0, [float(t) for t in b]))
        canon.setdefault(sub, o.get("value"))
    written: Dict[int, List[List[float]]] = collections.defaultdict(list)
    for sub, reason in fates.items():
        if reason in ("written", "written_relocated") and sub in page_box:
            pg, b = page_box[sub]
            written[pg].append(b)
    kept: Dict[int, List[List[float]]] = collections.defaultdict(list)
    kept_subs: Dict[int, List[Tuple[str, List[float]]]] = collections.defaultdict(list)    # 2.684 (b): the marked heads, by sub
    # a box refused `owned_by_another_staff` comes LAST: where the owner staff's own box of that ink is also dropped, the note is
    # marked in the owner's bar (its own box), and the copy is the second box on it
    refused_ctx: Optional[Dict[str, Any]] = None
    for sub in sorted(fates, key=lambda k: (fates[k] == "owned_by_another_staff", k)):
        reason = fates[sub]
        refused_head = False
        if not _dropped_head_may_be_a_note(reason):
            if not (refused_head_leaves_a_mark_enabled() and _refused_head_may_be_a_note(reason)):
                continue
            refused_head = True         # ROADMAP 2.684 (b): a head refused as not a note is tested at ITS OWN place, below
        if not rec.obs(Q.NOTEHEAD_CLASS, sub) or rec.obs(Q.REST, sub):
            continue
        if sub not in page_box:
            out["no_page_box"] += 1
            continue
        pg, b = page_box[sub]
        if refused_head:
            if refused_ctx is None:
                refused_ctx = _refused_head_context(rec, fates, page_box)
            why = _refused_head_stays_silent(rec, sub, refused_ctx)
            if why is not None:
                out[why] += 1
                _file(sub, _ME.SAME if why.startswith("a_written_note") else _ME.REFUSED, why, "_file_dropped_heads")
                continue
        elif any(boxes_overlap(b, w)[0] for w in written[pg]):
            out["a_written_note_on_its_ink"] += 1
            _file(sub, _ME.SAME, "a_written_note_on_its_ink", "_file_dropped_heads")
            continue
        if _written_second_head_holds(rec, fates, sub, b):
            # ROADMAP 2.625 r2: the box holds the ink of a one-stem second's head that IS written (full-size p9 Horn 294: the D5 boxed
            # once half and twice whole, the high whole box refused for its value; no box overlap with the written one)
            out["a_written_second_head_on_its_ink"] += 1
            _file(sub, _ME.SAME, "a_written_second_head_on_its_ink", "_file_dropped_heads")
            continue
        if any(boxes_overlap(b, k)[0] for k in kept[pg]) or (refused_head and _refused_head_on_a_marked_head(rec, sub, b, kept_subs[pg])):
            out["second_box_on_a_dropped_head"] += 1
            _file(sub, _ME.SAME, "second_box_on_a_dropped_head", "_file_dropped_heads")
            continue
        v = canon.get(sub)
        s = _parse_subject(sub)
        run = runs.get(_staff_key(s["page"] or 0, s["system"] or 0, s["staff"] or 0))
        if reason == "relocation_inside_owner_view" and refused_head_leaves_a_mark_enabled():
            owner = _owner_run_of(rec, runs, sub, run)     # ROADMAP 2.684 (b): the mark goes to the part that owns the head ...
            if owner is not run and owner is not None:
                if refused_ctx is None:
                    refused_ctx = _refused_head_context(rec, fates, page_box)
                if _relocated_head_is_head_tall(rec, sub, refused_ctx) and not _owner_writes_its_pitch(rec, sub, owner, refused_ctx):
                    run = owner                             # ... a head's height, and the owner's bar does not already write it
        cell = run.cells.get(s["cell"] or 0) if run is not None else None
        if cell is None or not v or len(v) != 5:
            out["no_bar"] += 1
            continue
        kept[pg].append(b)
        kept_subs[pg].append((sub, b))
        cell.dropped_heads.append({"sub": sub, "reason": reason, "x": float(v[1]) + float(v[3]) / 2.0, "w": float(v[3])})
        _file(sub, _ME.SPOT, "a note not written: %s" % reason, "_file_dropped_heads", to="cell/%d/%d/%d/%d" % (run.page, run.system, run.staff, s["cell"] or 0))
        out["filed"] += 1
    return dict(out)


def _file_seen_not_written(rec: Record, parts: Sequence[Sequence[StaffRun]], fermatas_dropped: Dict[str, int], artics_dropped: Dict[str, int],
                           ornaments_dropped: Dict[str, int], wedges_dropped: Dict[str, int]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.640 (`OMR_SEEN_AND_NOT_WRITTEN_GETS_A_RED_WORD`, LANDED ON 2026-12-24; =0 returns None and files nothing): after every mark is placed, file
    each in-scope mark EXPORT did not write onto its spot's bar (`seen_not_written.file_marks`); its per-mark reasons must equal the place
    functions' own counts, reason by reason, or this RAISES (a reason added to a place function and not to the per-mark reading)."""
    if not _snw.enabled():
        return None
    rep = _snw.file_marks(rec, parts, rec.__dict__.get("_snw_fates") or {})
    bad = _snw.check_tallies(rep, {"fermata": dict(fermatas_dropped), "articulation": dict(artics_dropped),
                                   "ornament": dict(ornaments_dropped), "hairpin": dict(wedges_dropped)})
    if bad:
        raise Unbalanced("2.640: the per-mark reading of what was not written disagrees with the place functions' counts: " + "; ".join(bad))
    if _FILED is not None:      # ROADMAP 2.656 r2: each mark whose red word was filed at a bar
        for _row in rep.get("rows") or ():
            _file(_row.get("sub"), _ME.SPOT, _row.get("word"), "_file_seen_not_written", to="cell/%s" % "/".join(str(x) for x in (_row.get("spot") or ())))
    return rep


def _dropped_head_words(dropped: Sequence[Dict[str, Any]]) -> str:
    """The bar mark's words: `a note not written: value not read` (each reason once, in a musician's words)."""
    seen: List[str] = []
    for d in dropped:
        w = _DROPPED_HEAD_REASON_WORDS.get(d["reason"], d["reason"].replace("_", " "))
        if w not in seen:
            seen.append(w)
    return "%s: %s" % (DROPPED_HEAD_WORD_PREFIX, ", ".join(seen))


def _dropped_head_place(head: Dict[str, Any], streams: Sequence[Sequence[Dict[str, Any]]]) -> Tuple[List[Dict[str, Any]], int]:
    """Where in the bar the unwritten head stands: the voice holding the written event nearest it in x, that voice's events in x order, and
    how many of them stand LEFT of the head. The ONE place both files read it from (MusicXML `_dropped_head_onset`, LilyPond twin
    `lilypond._attach_dropped_head_spots`), so they cannot disagree about where the mark goes. A place to look, not a beat claimed for a note."""
    best, best_d = None, None
    for st in streams:
        for e in st:
            d = abs(float(e.get("x_position") or 0) - head["x"])
            if best_d is None or d < best_d:
                best, best_d = st, d
    if not best:
        return [], 0
    tol = 0.5 * max(head.get("w") or 0.0, 1.0)
    ordered = sorted(best, key=lambda e: float(e.get("x_position") or 0))
    return ordered, sum(1 for e in ordered if float(e.get("x_position") or 0) < head["x"] - tol)


def _dropped_head_onset(head: Dict[str, Any], streams: Sequence[Sequence[Dict[str, Any]]], divisions: int) -> int:
    """Where in the bar the unwritten head stands, in `<duration>` units: the time of the voice's written events that stand
    LEFT of it (`_dropped_head_place`)."""
    ordered, left = _dropped_head_place(head, streams)
    return sum(_event_units(e, divisions) for e in ordered[:left])


def _dropped_head_spot_xml(units: int, indent: str = "      ") -> str:
    """The spot mark: red `unread note` words at the head's onset (`<offset>` from the bar's start). No note, rest or time."""
    return (f'{indent}<direction placement="above">\n'
            f"{indent}  <direction-type>\n"
            f'{indent}    <words color="{UNREAD_BAR_MARK_COLOR}">{DROPPED_HEAD_SPOT_WORD}</words>\n'
            f"{indent}  </direction-type>\n"
            + (f"{indent}  <offset>{int(units)}</offset>\n" if units else "")
            + f"{indent}</direction>")


def _event_duration_certain(ev: Dict[str, Any]) -> bool:
    """True where the event's DURATION was read (not an INFER collapse). A
    guessed duration leaves its own end -- and so every later onset -- unsure."""
    if ev.get("kind") == "rest":
        g = (ev.get("rest") or {}).get("guess")
        if g and guesses_kept_at_every_write_enabled() and Q.DURATION in _guess_quantities(g):
            return False
        return not (g and g.get("quantity") == Q.DURATION)
    for h in ev.get("noteheads") or ():
        g = h.get("guess")
        if g and guesses_kept_at_every_write_enabled() and g.get("quantity") != Q.DURATION:
            # ROADMAP 2.412: the first guess is a pitch (or anything else) and a later one on the same note is its length: the length is still a guess
            g = next((x for x in (g.get("also") or ()) if isinstance(x, dict) and x.get("quantity") == Q.DURATION), g)
        if g and g.get("quantity") == Q.DURATION:
            # ROADMAP 2.306 / 2.78: a string stop ends when its LONGEST note ends; a shorter note's unseen dot leaves that end read
            if (ev.get("string_stop_mixed") and g.get("rule") == STRING_STOP_DOT_RULE
                    and float(h.get("duration_beats") or 0) < float(ev.get("duration_beats") or 0)):
                continue
            # ROADMAP 2.449 (`OMR_STRING_CHORD_REPRINT`): the same for 2.375's dot-less stem-mate (`_settle_by_stem`): the chord ends when its
            # longest, READ note ends; a shorter note whose every candidate ends no later leaves that end read
            if (ev.get("string_stop_mixed") and string_chord_reprint_enabled() and g.get("rule") == STEM_CHORD_DOT_RULE
                    and all(float(c.get("beats") or 0) <= float(ev.get("duration_beats") or 0)
                            for c in (g.get("candidates") or ()) if isinstance(c, dict))):
                continue
            return False
    return True


def _event_in_tuplet(ev: Dict[str, Any]) -> bool:
    return any(isinstance(h.get("tuplet"), dict)
               for h in ev.get("noteheads") or ())


def _plan_one_stream(stream: List[Dict[str, Any]], want: int, divisions: int,
                     gap_xs: Sequence[float], tol: float) -> Dict[str, Any]:
    """One voice of a bar that does not add up: its prefix, its middle (read
    but unanchorable) and its suffix, or the reason it cannot be split."""
    stream = sorted(stream, key=lambda e: float(e.get("x_position") or 0))
    units = [_event_units(e, divisions) for e in stream]
    total = sum(units)
    lone = (len(stream) == 1
            and bool((stream[0].get("rest") or {}).get("measure_rest")))
    if lone:
        if total == want:
            return {"status": "complete", "events": stream}
        return {"status": "hold", "why": "measure_rest_length_disagrees"}
    if total == want:
        return {"status": "complete", "events": stream}
    if total > want:
        return {"status": "hold", "why": "voice_overfull"}
    if not gap_xs:
        # ⚠️ THE GAP CANNOT BE LOCATED. A note the detector never boxed may be
        # anywhere in the bar, before the first event as well as after the
        # last, so no onset here is certain. Held, as before.
        return {"status": "hold", "why": "short_without_an_unread_symbol"}
    lo, hi = min(gap_xs) - tol, max(gap_xs) + tol
    pre: List[int] = []
    for k, e in enumerate(stream):
        if float(e.get("x_position") or 0) >= lo:
            break
        pre.append(k)
        if not _event_duration_certain(e):
            break
    suf: List[int] = []
    for k in range(len(stream) - 1, -1, -1):
        if k in pre or float(stream[k].get("x_position") or 0) <= hi:
            break
        suf.append(k)
        if not _event_duration_certain(stream[k]):
            break
    suf.reverse()
    # A tuplet group the gap cut is not written half-way: the run of tuplet
    # events touching the gap must be a whole number of its ratio's members.
    def _actual(i: int) -> int:
        t = next((h["tuplet"] for h in stream[i].get("noteheads") or ()
                  if isinstance(h.get("tuplet"), dict)), None)
        return max(1, int((t or {}).get("actual", 3)))

    if pre and _event_in_tuplet(stream[pre[-1]]):
        run = 0
        while run < len(pre) and _event_in_tuplet(stream[pre[-1 - run]]):
            run += 1
        if run % _actual(pre[-1]) != 0:
            del pre[len(pre) - run:]
    if suf and _event_in_tuplet(stream[suf[0]]):
        run = 0
        while run < len(suf) and _event_in_tuplet(stream[suf[run]]):
            run += 1
        if run % _actual(suf[0]) != 0:
            del suf[:run]
    kept = set(pre) | set(suf)
    gap = want - sum(units[k] for k in kept)
    mid = [stream[k] for k in range(len(stream)) if k not in kept]
    if gap <= 0:
        return {"status": "hold", "why": "gap_not_positive"}
    return {"status": "partial" if kept else "gap_only", "events": stream,
            "pre": [stream[k] for k in pre], "mid": mid,
            "suf": [stream[k] for k in suf], "gap_units": gap}


def _partial_bar_plan(events: List[Dict[str, Any]],
                      streams: Optional[List[List[Dict[str, Any]]]],
                      divisions: int, meter: Optional[Dict[str, Any]],
                      unplaced: Sequence[Dict[str, Any]],
                      unread_only: Optional[bool] = None) -> Dict[str, Any]:
    """ROADMAP 2.117. For a bar `_bar_holds_out` refused: what to keep. (`unread_only`: ROADMAP 2.374 (a), None = the flag.)

    Returns `{"ok": False, "why": ...}` (the bar stays held, with the reason)
    or `{"ok": True, "streams": [...], "written": [...events], "unwritten":
    [...], "written_rows", "gap_rows", "gap_units"}`. PURE: reads events,
    streams and unread-glyph positions; never writes anything.
    """
    want_q = _bar_quarters(meter)
    if want_q is None:
        return {"ok": False, "why": "no_bar_length"}
    want = int(round(want_q * divisions))
    widths = [float((h.get("bbox") or [0, 0, 0, 0])[2])
              for ev in events for h in (ev.get("noteheads") or ())]
    tol = 0.6 * (sum(widths) / len(widths)) if widths else 30.0
    gap_xs = [float(u["x"]) for u in unplaced]
    gap_boxes: List[Tuple[float, float]] = []
    mate_events: List[Dict[str, Any]] = []
    scrap_located = False
    if (gap_unread_only_enabled() if unread_only is None else unread_only) and unplaced:
        # ROADMAP 2.374 (a): the gap is the REAL unread boxes' own span (their edges, no margin). `x` is a box's centre and `w` its width.
        # WHY THE 0.6-HEAD MARGIN WAS THERE: it was written in the 2.117 WIP commit efdb441d5 ("unfinished, unvalidated"), with no measurement
        # behind it -- `x` is a CENTRE, so the margin stood in for the box's half-width and some slack. Measured on Sean's dropped-at-render
        # sheets it only swallowed a read head beside the box (16 of 31), or a scrap box stretched the span over one (8).
        # (1) A refused box lying on a READ head's own ink is that head (a twin; a rest-shaped piece of it): its ink is accounted for by
        #     the head written, so it marks no unread span. The test is ink: `judged.boxes_overlap`, the one the dropped-head filing uses
        #     for "a written note on its ink" -- never the box centre.
        # (2) A scrap (a sliver, a clipped fragment, a piece of a rest: refused as NOT a mark) does not stretch a gap over a read head where a
        #     real unread box stands in the bar. A bar whose only boxes are scraps still has them to say where the bar is short (nothing else
        #     does, and 3 such bars on Brahms p10 would turn red whole if they did not), but at their own edges, no margin.
        own = [u for u in unplaced if not _box_on_a_read_head(u, events)]
        if gap_mate_marked_enabled():
            # ROADMAP 2.374 r2 (a2): an unread box straight above/below a read head starts when that head does -- it is marked beside the head,
            # in its own place, and locates no span in the voice (it would otherwise swallow the head it stands over)
            _kept = []
            for u in own:
                _ev = None if _gap_box_is_scrap(u.get("reason")) else _read_head_the_box_stands_over(u, events)
                if _ev is None:
                    _kept.append(u)
                else:
                    mate_events.append(_ev)
            own = _kept
        use = [u for u in own if not _gap_box_is_scrap(u.get("reason"))]
        if not use:
            # only scraps (or nothing) stand in the bar: they may say where it is short, but never at a read head's cost. The plan below
            # is kept only where such a gap drops no read row; else the bar cannot be located and is written red whole (every event).
            use = own
            scrap_located = bool(own)
        # the box's own half-width, never more than the old margin (a box is where to look, not the mark's ink: a wide box must not swallow a
        # read head the old window left written), so the new gap is always INSIDE the old one
        gap_boxes = [(float(u["x"]) - min(float(u.get("w") or 0.0) / 2.0, tol), float(u["x"]) + min(float(u.get("w") or 0.0) / 2.0, tol)) for u in use]
        gap_xs = [e for b in gap_boxes for e in b]
        tol = 0.0
    per = [_plan_one_stream(st, want, divisions, gap_xs, tol)
           for st in (streams if streams is not None else [events])]
    held = [p for p in per if p["status"] == "hold"]
    if held:
        return {"ok": False, "why": held[0]["why"]}
    written_ids = set()
    for p in per:
        for e in (p["events"] if p["status"] == "complete"
                  else p["pre"] + p["suf"]):
            written_ids.add(id(e))
    written = [e for e in events if id(e) in written_ids]
    unwritten = [e for e in events if id(e) not in written_ids]
    written_rows = _bar_event_rows(written)
    gap_rows = _bar_event_rows(unwritten)
    if written_rows + gap_rows != _bar_event_rows(events):
        return {"ok": False, "why": "streams_do_not_partition_the_events"}
    if written_rows == 0:
        return {"ok": False, "why": "nothing_before_or_after_the_gap"}
    if scrap_located and gap_rows > 0:
        return {"ok": False, "why": "gap_located_only_by_scraps_would_drop_read_rows"}
    out = {"ok": True, "streams": per, "two_voice": streams is not None,
           "written": written, "unwritten": unwritten,
           "written_rows": written_rows, "gap_rows": gap_rows,
           "gap_units": sum(p.get("gap_units", 0) for p in per),
           "want_units": want}
    if gap_boxes:
        out["gap_reasons"] = _gap_row_reasons(unwritten, gap_boxes)
    if mate_events:
        # the events (by identity) that carry an unread box beside them; marked only where the event is written
        out["mate_events"] = [e for e in mate_events if id(e) in written_ids]
    return out


def _box_on_a_read_head(u: Dict[str, Any], events: Sequence[Dict[str, Any]]) -> bool:
    """ROADMAP 2.374 (a): whether a refused box (`Cell.unplaced`: x centre, w, and y, h where filed) lies on the ink of a head this bar READ
    (`judged.boxes_overlap`: the boxes' IoU, or one's centre inside the other). A box with no y, h (a synthetic sliver) is on nothing."""
    if u.get("y") is None or u.get("h") is None:
        return False
    from .judged import boxes_overlap
    ux, uw = float(u["x"]) - float(u.get("w") or 0.0) / 2.0, float(u.get("w") or 0.0)
    ub = [ux, float(u["y"]), ux + uw, float(u["y"]) + float(u["h"])]
    for ev in events:
        for h in ev.get("noteheads") or ():
            bb = h.get("bbox")
            if h.get("glyph") == u.get("sub") or not (isinstance(bb, (list, tuple)) and len(bb) == 4):
                continue
            if boxes_overlap(ub, [bb[0], bb[1], bb[0] + bb[2], bb[1] + bb[3]])[0]:
                return True
    return False


def _gap_row_reasons(unwritten: Sequence[Dict[str, Any]], boxes: Sequence[Tuple[float, float]]) -> Dict[str, int]:
    """ROADMAP 2.374 (a): why each event a partial bar still does not write is not written, in rows. Inside one unread box's ink; between two
    unread boxes (the size of the span before it is unknown, so its onset is); or beside the gap where a value before it was only guessed
    or the gap cut a tuplet group. The rows sum to `gap_rows`."""
    out: Dict[str, int] = collections.Counter()
    for e in unwritten:
        x = float(e.get("x_position") or 0)
        if any(b0 <= x <= b1 for b0, b1 in boxes):
            why = _GAP_INSIDE_REFUSAL
        elif any(b1 < x for _b0, b1 in boxes) and any(b0 > x for b0, _b1 in boxes):
            why = _GAP_BETWEEN_REFUSAL
        else:
            why = _GAP_UNSURE_REFUSAL
        out[why] += _bar_event_rows([e])
    return dict(out)


def _scrub_cut_beams(portion: List[Dict[str, Any]]) -> None:
    """Take the beam marks off events whose beam group the gap cut in two (a
    `begin` with no `end` at the gap's near edge, a `continue`/`end` with no
    `begin` at its far edge): a beam drawn into an unread span is a claim
    about notes we did not read. Events keep their flags."""
    open_grp: List[Dict[str, Any]] = []
    orphan = False
    for ev in portion:
        st = (ev.get("beam_states") or {}).get(1)
        if st == "begin":
            open_grp = [ev]
            orphan = False
        elif st == "continue":
            if open_grp:
                open_grp.append(ev)
            else:
                ev.pop("beam_states", None)
                orphan = True
        elif st == "end":
            if open_grp:
                open_grp = []
            else:
                ev.pop("beam_states", None)
                orphan = False
        elif open_grp or orphan:
            # a non-beamed event inside a "group" means the group ended
            # without an `end` mark
            for g in open_grp:
                g.pop("beam_states", None)
            open_grp = []
            orphan = False
    for g in open_grp:
        g.pop("beam_states", None)


_PAGE_OWN_HEADS: Dict[int, Tuple[Any, frozenset]] = {}


def _page_own_heads(rec: "Record") -> frozenset:
    """ROADMAP 2.603 r2: the subjects of the heads found by their likeness to the page's own half-note heads (`Q.GLYPH_BOX` source
    `page_own_hollow_head`), read once per record. Empty with `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` off (none is filed)."""
    hit = _PAGE_OWN_HEADS.get(id(rec))
    if hit is not None and hit[0] is rec:
        return hit[1]
    subs = frozenset(str(o["subject"]) for o in rec.obs_of(Q.GLYPH_BOX) if (o.get("detail") or {}).get("source") == "page_own_hollow_head")
    _PAGE_OWN_HEADS.clear()
    _PAGE_OWN_HEADS[id(rec)] = (rec, subs)
    return subs


_KEPT_BY_LEDGER_INK: Dict[int, Tuple[Any, frozenset]] = {}


def _kept_by_ledger_ink_heads(rec: "Record") -> frozenset:
    """ROADMAP 2.604 r2: the subjects of the stem-end heads ADJUDICATE kept by their printed ledger ink (`Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` detail
    `stem_end_ledger_ink.KEPT_DETAIL`, only with `OMR_STEM_END_HEAD_KEPT_BY_ITS_LEDGER_INK` on), read once per record. Empty with it off."""
    hit = _KEPT_BY_LEDGER_INK.get(id(rec))
    if hit is not None and hit[0] is rec:
        return hit[1]
    from .stem_end_ledger_ink import KEPT_DETAIL
    subs = frozenset(str(v["subject"]) for v in rec.verdicts_of(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD)
                     if KEPT_DETAIL in (v.get("detail") or {}) and rec.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, v["subject"]) is v)
    _KEPT_BY_LEDGER_INK.clear()
    _KEPT_BY_LEDGER_INK[id(rec)] = (rec, subs)
    return subs


def _half_note_heads_seen_again(rec: "Record") -> Dict[str, str]:
    """ROADMAP 2.614 (`OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM`, ON): head box -> the box that writes its head instead. ADJUDICATE read the
    boxes of one half-note head (`Q.HALF_NOTE_HEAD_PLACE`: `half_note_head_read` and the `half_note_head_seen_again` boxes naming it as
    `keeper`) -- every one at the same step, so which box is written changes no value: the one its stem joins by ink (`Q.HEAD_STEM` decided)
    writes it, else ADJUDICATE's keeper; never a box refused as a head. Empty with the switch off (no rows)."""
    from .adjudicators import position as _pos
    groups: Dict[str, List[str]] = {}
    for v in rec.verdicts_of(Q.HALF_NOTE_HEAD_PLACE):
        if v.get("outcome") != "decided" or rec.verdict(Q.HALF_NOTE_HEAD_PLACE, v["subject"]) is not v:
            continue
        if v.get("reason") == _pos.HALF_NOTE_READ:
            groups.setdefault(str(v["subject"]), []).insert(0, str(v["subject"]))
        elif v.get("reason") == _pos.HALF_NOTE_SEEN_AGAIN and (v.get("detail") or {}).get("keeper"):
            groups.setdefault(str(v["detail"]["keeper"]), []).append(str(v["subject"]))

    def stands(sub):
        kv = rec.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub)
        return not (kv is not None and kv.get("outcome") == "decided" and kv.get("value") is True)

    def stemmed(sub):
        hv = rec.verdict(Q.HEAD_STEM, sub)
        return hv is not None and hv.get("outcome") == "decided" and hv.get("value") is not None
    out: Dict[str, str] = {}
    for keeper, members in groups.items():
        live = [m for m in members if stands(m)]
        if len(live) < 2:
            continue
        writer = next((m for m in live if stemmed(m)), keeper if keeper in live else live[0])
        for m in live:
            if m != writer:
                out[m] = writer
    return out


def _one_head_boxed_twice(rec: "Record") -> Dict[str, str]:
    """ROADMAP 2.610 r2 (`OMR_BOXED_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`, ON): head box -> the box that writes its head instead, among the head
    boxes ADJUDICATE KEPT (applied here, where it is known which boxes stand: at ADJUDICATE a keeper chosen among twins could be one another
    rule refuses, and the head would be lost). The rule and its nevers are `head_place_second.one_head`'s, read from GATHER's
    `Q.HOLLOW_HEAD_PICTURE_FINDS` (the page's own hollow-head picture on each head's ink); the note that stays is the one ADJUDICATE joined to
    the stem (`Q.HEAD_STEM`). Never written a second time, counted `mark_group_duplicate` (`_place_noteheads`); an arc bound to the box not
    written is moved to the box that is (`export_unison.written_member`). Empty with the switch off.

    ROADMAP 2.614 (`OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM`, ON): the SAME rule's second witness -- a half-note head read along its stem
    (`_half_note_heads_seen_again`). Where that reading DECIDED a box, it says which box writes the head (every box of one read head stands at
    one step); a box it did not decide keeps the pictures' answer, moved on to the box that writes its keeper. Empty with that switch off,
    so the map is exactly 2.610's."""
    out = _one_head_boxed_twice_by_pictures(rec)
    from . import half_note_heads_along_stem as _HN
    if not _HN.enabled():
        return out
    hn = _half_note_heads_seen_again(rec)
    if not hn:
        return out
    decided = _half_note_heads_decided(rec)
    joined = {s: hn.get(k, k) for s, k in out.items() if s not in decided}
    joined = {s: k for s, k in joined.items() if s != k}
    joined.update(hn)
    return joined


def _half_note_heads_decided(rec: "Record") -> frozenset:
    """ROADMAP 2.614: the head boxes whose place the reader along the stem DECIDED (`Q.HALF_NOTE_HEAD_PLACE`). Empty with its switch off."""
    return frozenset(str(v["subject"]) for v in rec.verdicts_of(Q.HALF_NOTE_HEAD_PLACE)
                     if v.get("outcome") == "decided" and v.get("value") is not None and rec.verdict(Q.HALF_NOTE_HEAD_PLACE, v["subject"]) is v)


def _one_head_boxed_twice_by_pictures(rec: "Record") -> Dict[str, str]:
    """ROADMAP 2.610 r2: `_one_head_boxed_twice`'s first witness, the page's own hollow-head pictures. Empty with its switch off."""
    from . import head_place_second as _hps
    if not _hps.pages_own_enabled():
        return {}
    rows: Dict[str, Dict[str, Dict[str, Any]]] = {}
    sp_of: Dict[str, float] = {}
    for o in rec.obs_of(Q.HOLLOW_HEAD_PICTURE_FINDS):
        sub = o["subject"]
        v = rec.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub)
        if v is not None and v.get("outcome") == "decided" and v.get("value") is True:
            continue                                    # refused by ADJUDICATE: not standing
        d = o.get("detail") or {}
        if d.get("staff_space_px") is None:
            continue
        rows.setdefault(sub.rsplit("/", 1)[0], {})[sub] = {"finds": [list(f) for f in (o.get("value") or [])], "writes": d.get("writes")}
        sp_of[sub] = float(d["staff_space_px"])
    on_its_stem = {str(v["subject"]) for v in rec.verdicts_of(Q.HEAD_STEM)
                   if v.get("outcome") == "decided" and rec.verdict(Q.HEAD_STEM, v["subject"]) is v}
    out: Dict[str, str] = {}
    for cell, rr in rows.items():
        for sub in rr:
            got = _hps.one_head(sub, rr, sp_of[sub], on_its_stem)
            if got is not None and got["refuse"]:
                out[sub] = got.get("keeper") or got["with"][0]
    return out


def _kept_heads_seen_again(rec: "Record") -> Dict[str, str]:
    """ROADMAP 2.604 r2: kept head -> the READ head on its stem it doubles (`stem_end_ledger_ink.doubles_a_read_head`): the kept head's place from
    its own ink (`Q.STEM_END_HEAD_LEDGER_INK`, `ink_step`), its stem as ADJUDICATE joined it by ink (`Q.HEAD_STEM`), the mate's decided place
    (`Q.NOTEHEAD_POSITION`, else the head's own inside-staff geometry). Such a head is the same printed mark: never written a second time,
    counted `mark_group_duplicate` (`_place_noteheads`). Empty with the switch off."""
    kept = _kept_by_ledger_ink_heads(rec)
    if not kept:
        return {}
    from . import stem_end_ledger_ink as _SLI

    def stem_of(sub):
        v = rec.verdict(Q.HEAD_STEM, sub)
        return v.get("value") if v is not None and v.get("outcome") == "decided" else None

    def step_of(sub):
        v = rec.verdict(Q.NOTEHEAD_POSITION, sub)
        if v is not None:
            return v.get("value") if v.get("outcome") == "decided" else None
        for o in rec.obs_of(Q.NOTEHEAD_STAFF_POSITION):
            if o["subject"] == sub:
                r = (o.get("detail") or {}).get("rounded")
                return r if isinstance(r, int) and 0 <= r <= 8 else None
        return None
    ink = {o["subject"]: o for o in rec.obs_of(Q.STEM_END_HEAD_LEDGER_INK) if o["subject"] in kept}
    by_stem: Dict[Any, List[str]] = {}
    for v in rec.verdicts_of(Q.HEAD_STEM):
        if v.get("outcome") == "decided" and rec.verdict(Q.HEAD_STEM, v["subject"]) is v:
            by_stem.setdefault(v.get("value"), []).append(str(v["subject"]))
    out: Dict[str, str] = {}
    for sub in kept:
        st = stem_of(sub)
        if st is None or sub not in ink:
            continue
        mates = [(m, st, step_of(m)) for m in by_stem.get(st, ()) if m != sub and m not in kept and _is_read_head(rec, m)]
        hit = _SLI.doubles_a_read_head(_SLI.ink_step(ink[sub].get("detail")), st, mates)
        if hit:
            out[sub] = hit
    return out


def _is_read_head(rec: "Record", sub: str) -> bool:
    """A head ADJUDICATE kept as a notehead with no doubt on its existence (no NARROWED / refused `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD`)."""
    v = rec.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub)
    return v is None or (v.get("outcome") == "decided" and v.get("value") is False)


def _head_existence_guessed(h: Dict[str, Any]) -> bool:
    """ROADMAP 2.603 r2: the head's own existence is a guess -- the page ink alone read it (`STEM_END_INK_ONLY_REASON`, a NARROWED
    `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD`: a stem-end head, a chord ring, or a head found by the page's own picture)."""
    g = h.get("guess") or {}
    return any(x.get("quantity") == Q.NOTEHEAD_IS_NOT_A_NOTEHEAD and x.get("rule") == STEM_END_INK_ONLY_REASON
               for x in [g] + [y for y in (g.get("also") or ()) if isinstance(y, dict)])


def _mark_onsets_after_a_guessed_note(events: List[Dict[str, Any]], streams: Optional[List[List[Dict[str, Any]]]],
                                      page_own: Optional[frozenset] = None) -> int:
    """ROADMAP 2.603 r2 (Brahms p4 Timpani bar 72, round 1: a half rest found as a half note, blue, and the four eighths after it written PLAIN
    two beats late). THE RULE: in a bar no meter judges (`_bar_holds_out` gives no verdict), an event whose every head the ink alone read (its
    existence a guess, `_head_existence_guessed`) takes time no sum confirms, so every later event of its voice has its onset from that guess:
    GUESSED (blue, `onset_after_a_guessed_note`), never plain. A guessed head in a chord with a read head takes no time of its own and moves
    nothing. Never in a bar a meter judges (the sum confirms or holds the bar). Only with `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` on (OFF: 0,
    the file unchanged), and only after a head that switch found (`page_own`, `_page_own_heads`; None: any existence-guessed head) -- the
    same fault after 2.438's stem-end heads and 2.444's chord rings is the loss ledger's, not this switch's. Returns how many it marked."""
    from . import page_own_hollow_heads as _POH
    if not _POH.enabled():
        return 0
    n = 0
    for stream in (streams if streams is not None else [events]):
        after = False
        for ev in sorted(stream, key=lambda e: float(e.get("x_position") or 0)):
            if after:
                g = {"stage": "EXPORT", "rule": "onset_after_a_guessed_note", "quantity": "onset", "candidates": [], "chosen": {}}
                if ev.get("kind") == "rest":
                    det = ev.get("rest")
                    if isinstance(det, dict) and _add_guess(det, dict(g), "onset_after_guessed_note"):
                        n += 1
                    continue
                for h in ev.get("noteheads") or ():
                    if _add_guess(h, dict(g), "onset_after_guessed_note"):
                        n += 1
                continue
            heads = [h for h in (ev.get("noteheads") or ()) if isinstance(h, dict)]
            if ev.get("kind") != "rest" and heads and all(_head_existence_guessed(h) and (page_own is None or str(h.get("glyph")) in page_own)
                                                         for h in heads):
                after = True
    return n


#: ROADMAP 2.630 (Sean, 2026-12-23, asked whether a note kept in a bar with an unread hole -- written blue since his 2026-10-14 *"write kept notes blue"*
#: -- may be written black where it lines up with other instruments' plainly read notes on the same beat; he first asked *"What do you mean by kept
#: note?"*, then: *"Use it for notes before the hole. But keep the notes after the hole blue."*). THE RULE: a NOTE standing BEFORE the hole of its bar, whose
#: head stands in the same column of the system as a plainly read note of ANOTHER staff, in a bar that adds up, that plays on the beat our file gives this
#: note, is written plain (the bar keeps its red mark). NEVER a note after the hole; never a rest; never a note with a doubt of its own (only the reason
#: "its beat rests on nothing having been missed before it" is lifted, every other guess on the note stays); never a witness that is itself a guess (a
#: note with any guess, or one that follows a guessed event of its own bar). LANDED ON 2026-12-23: default ON, deny-list (0 / false / no / off turn it off).
NOTE_BEFORE_THE_HOLE_PLAIN_ENV = "OMR_NOTE_BEFORE_THE_HOLE_PLAIN_BY_COLUMN"

#: How near two heads must stand to be one column: half of the median head width of the system (read from the system's own plain heads,
#: never a pixel count). Both sides of this boundary were measured on Sean's judged notes (benchmarks/loss-ledger-2601-2026-12/FINDINGS.md, 2.630).
COLUMN_TOLERANCE_IN_HEAD_WIDTHS = 0.5


def note_before_the_hole_plain_by_column_enabled() -> bool:
    """ROADMAP 2.630, LANDED ON 2026-12-23 (deny-list: unset and empty = ON; 0 / false / no / off = the old behaviour)."""
    return os.environ.get(NOTE_BEFORE_THE_HOLE_PLAIN_ENV, "").strip().lower() not in ("0", "false", "no", "off")


#: ROADMAP 2.630. The export's one column table. `collect` is True only while `_column_witness_pass` renders a throw-away copy of the parts;
#: `bar` is that pass's sink for the bar being written; `table` / `widths` are the finished table, read by `_mark_kept_onsets` while the real
#: render runs; `trace` (a list, None normally) receives one row per kept head -- the dry run's read-out, never the file's.
_COLUMN: Dict[str, Any] = {"collect": False, "bar": None, "collect_table": None, "collect_widths": None, "table": None, "widths": None, "trace": None, "ink": None}


#: ROADMAP 2.630 (Sean 2026-12-16: *"every fix we try should make sure that boxes are only for identifying and the read must come from the ink itself"*):
#: where a head stands is read from its own INK -- `Q.HEAD_INK`'s trimmed oval (page px), the head's own ink box -- never from the detector's box. A head
#: with no ink reading (the reader abstained) has no place here: it is no witness and no note to lift. True only to MEASURE what the box would have said.
COLUMN_X_FALLS_BACK_TO_THE_BOX = False


def _ink_x_of_heads(rec: Record) -> Dict[str, Tuple[float, float]]:
    """ROADMAP 2.630: `{head's glyph id: (page x centre of its own ink, ink width)}` from `Q.HEAD_INK`'s trimmed oval -- the ink, not the box."""
    out: Dict[str, Tuple[float, float]] = {}
    for o in rec.obs_of(Q.HEAD_INK):
        t = (o.get("detail") or {}).get("trimmed")
        if o.get("value") is not None and isinstance(t, (list, tuple)) and len(t) == 4 and float(t[2]) > float(t[0]):
            out[str(o["subject"])] = ((float(t[0]) + float(t[2])) / 2.0, float(t[2]) - float(t[0]))
    return out


def _head_page_box_x(h: Dict[str, Any]) -> Tuple[Optional[float], Optional[float]]:
    """(page x centre, width) of a head or rest from its own INK (`Q.HEAD_INK`'s trimmed oval, `_ink_x_of_heads`), or (None, None) where the ink was not
    read. The box (`bbox_page`, `[x, y, w, h]`) says where to look and answers only where `COLUMN_X_FALLS_BACK_TO_THE_BOX` is set (a measurement)."""
    ink = (_COLUMN.get("ink") or {}).get(str(h.get("glyph")))
    if ink is not None:
        return ink
    if not COLUMN_X_FALLS_BACK_TO_THE_BOX:
        return None, None
    box = h.get("bbox_page")
    try:
        return float(box[0]) + float(box[2]) / 2.0, float(box[2])
    except (TypeError, ValueError, IndexError):
        return None, None


def _column_bar_open(run: "StaffRun", judged: Optional[Dict[str, Any]]) -> Optional[List[Any]]:
    """ROADMAP 2.630. In the witness pass only: the sink for a bar that ADDS UP (a bar `_bar_holds_out` did not refuse, under a meter that is known),
    else None. `_measure_events_xml` appends `(onset units, event)` to it."""
    if not _COLUMN["collect"] or run.condensed_from is not None or _bar_quarters(judged) is None:
        return None
    sink: List[Any] = []
    _COLUMN["bar"] = sink
    return sink


def _column_bar_close(sink: Optional[List[Any]], run: "StaffRun", cell_index: int) -> None:
    """ROADMAP 2.630. File the written heads of a bar that adds up: where each stands (page x of its box, its width), the beat our file gave it (units from
    the bar's start), whether it was written plain, and whether every event before it in its own voice was plain too (its beat rests on no guess)."""
    _COLUMN["bar"] = None
    if sink is None:
        return
    rows = _COLUMN["collect_table"].setdefault((run.page, run.system, cell_index), [])
    widths = _COLUMN["collect_widths"].setdefault((run.page, run.system), [])
    prefix_plain = True
    for item in sink:
        if item is None:
            prefix_plain = True
            continue
        onset, ev = item
        if ev.get("kind") in (FORWARD_KIND, UNISON_COPY_KIND):
            continue
        if ev.get("kind") == "rest":
            det = ev.get("rest")
            if isinstance(det, dict) and det.get("guess"):
                prefix_plain = False
            continue
        heads = [h for h in (ev.get("noteheads") or ()) if isinstance(h, dict)]
        for h in heads:
            x, w = _head_page_box_x(h)
            if x is None or not w:
                continue
            rows.append({"staff": run.staff, "x": x, "w": w, "onset": int(onset), "plain": not h.get("guess"),
                         "prefix_plain": prefix_plain, "glyph": h.get("glyph")})
            widths.append(w)
        if any(h.get("guess") for h in heads):
            prefix_plain = False


def _file_bar(run: "StaffRun", i: int, lines: List[str], start: int, pid: str) -> None:
    """ROADMAP 2.656 r2: bar `i` of `run` is complete. File what its written lines hold (which marks' notes, blue or plain, its red words) under
    its exact place, and take the notes' stamps off the lines. The lines are otherwise untouched; with no filing open this does nothing."""
    f = _FILED
    if f is None or not f.stamping():
        return
    cell = run.cells.get(i)
    f.close_bar("%d/%d/%d/%d" % (run.page, run.system, run.staff, i), lines, start,
                [d.get("glyph") for d in cell.detections] if cell is not None else (), part=pid, doubled=run.condensed_from is not None)


def _column_witness_pass(rec: Record, parts: Sequence[Sequence["StaffRun"]], divisions: int, offsets: Any, spans: Any, meters: Any,
                         unnamed_parts: set, held_by_part: Dict[int, set], plan: "_EndingPlan"
                         ) -> Tuple[Dict[Tuple[int, int, int], List[Dict[str, Any]]], Dict[Tuple[int, int], List[float]]]:
    """ROADMAP 2.630 (only with `OMR_NOTE_BEFORE_THE_HOLE_PLAIN_BY_COLUMN` on). Render a COPY of every part once, throw the text away, and keep what
    the bars that add up say: for each (page, system, bar) the heads written, where each stands and on what beat. A partial bar of one part needs
    the other parts' bars, which the real render has not written yet when it reaches it; this is the only way to know their beats without
    re-deriving the writer's own placement. A copy, so the real render sees the parts exactly as an unset run does; the module's guard log is put back."""
    saved_hits, saved_log = collections.Counter(GUARD_HITS), list(GUARD_LOG)
    _COLUMN.update(collect=True, bar=None, collect_table={}, collect_widths={}, table=None, widths=None)
    if _FILED is not None:
        _FILED.paused += 1          # ROADMAP 2.656 r2: a render that is thrown away files nothing and stamps nothing
    try:
        for i, part in enumerate(copy.deepcopy(list(parts))):
            _part_xml(rec, part, f"P{i + 1}", divisions, collections.Counter(), offsets, spans if i not in unnamed_parts else None, meters,
                      drops=lambda *_a: None, marks=collections.Counter(), plan=plan, held_systems=held_by_part.get(i))
        return _COLUMN["collect_table"], _COLUMN["collect_widths"]
    finally:
        _COLUMN.update(collect=False, bar=None, collect_table=None, collect_widths=None)
        GUARD_HITS.clear()
        GUARD_HITS.update(saved_hits)
        GUARD_LOG[:] = saved_log
        if _FILED is not None:
            _FILED.paused -= 1


def _column_may_lift(side: str, is_rest: bool) -> bool:
    """ROADMAP 2.630, the guard of Sean's ruling: only a NOTE standing BEFORE the hole may have the kept reason lifted. Never a note after the hole
    (*"keep the notes after the hole blue"*); never a rest (his word was "notes")."""
    return side == "pre" and not is_rest


def _is_firm_witness(r: Dict[str, Any]) -> bool:
    """ROADMAP 2.630, the guard on the column's witnesses: a head of another staff, in a bar that adds up, written plain (no guess of any kind on it) and
    after no guessed event of its own voice -- so its beat rests on no guess. A witness that is itself a guess counts for nothing."""
    return bool(r["plain"] and r["prefix_plain"])


def _lift_kept_reason(head: Dict[str, Any]) -> None:
    """ROADMAP 2.630, the guard on what is lifted: ONLY the reason "its beat rests on nothing having been missed before it" -- it is simply not added.
    Every other guess the head already carries is left exactly as it is (the note stays blue for it)."""
    return None


def _column_says(column: Dict[str, Any], head: Dict[str, Any], onset: int) -> Dict[str, Any]:
    """ROADMAP 2.630. What the score's column says about the beat of ONE head: `agrees` (every plainly read note of another staff in its column, in a bar
    that adds up, plays on this beat), `disagrees` (one plays on another), `witness_is_a_guess` (the column holds notes of other staves but none plainly
    read, or one whose beat follows a guess), or `silent` (no other staff's note stands there). `staves` = how many distinct OTHER staves are plain
    witnesses (two heads of one chord on one staff are one witness). Never a witness from the head's own staff."""
    x, w = _head_page_box_x(head)
    page, system, cell = column["key"]
    if x is None:
        return {"verdict": "silent", "staves": 0, "why": "no_ink_read"}
    wid = sorted(column["widths"].get((page, system)) or [w])
    tol = COLUMN_TOLERANCE_IN_HEAD_WIDTHS * wid[len(wid) // 2]
    others = [r for r in column["table"].get((page, system, cell), ()) if r["staff"] != column["staff"]]
    near = [r for r in others if abs(r["x"] - x) <= tol]
    seen: Dict[str, Any] = {}
    if _COLUMN.get("trace") is not None:        # the dry run's read-out: every other-staff head within three head widths, as (distance in head widths, same beat, plainly read)
        hw = wid[len(wid) // 2]
        seen = {"hw": round(hw, 2), "near": [[round((r["x"] - x) / hw, 3), r["onset"] == onset, _is_firm_witness(r), r["staff"]]
                                             for r in others if abs(r["x"] - x) <= 3 * hw]}
    if not near:
        return dict(verdict="silent", staves=0, **seen)
    firm = [r for r in near if _is_firm_witness(r)]
    if not firm:
        return dict(verdict="witness_is_a_guess", staves=0, **seen)
    staves = len({r["staff"] for r in firm})
    if all(r["onset"] == onset for r in firm):
        return dict(verdict="agrees", staves=staves, **seen)
    return dict(verdict="disagrees", staves=staves, **seen)


def _mark_kept_onsets(plan: Dict[str, Any], column: Optional[Dict[str, Any]] = None) -> None:
    """Sean, 2026-10-14: *"write kept notes blue"*. Every event kept in a
    partial bar's prefix/suffix is GUESSED (2.103): its beat rests on no note
    having been missed before it (prefix) / after it (suffix). An event that
    already carries a guess keeps its own; the rule is named apart so the
    report counts these apart from ordinary guesses.

    ROADMAP 2.630 (`column`, given only with `OMR_NOTE_BEFORE_THE_HOLE_PLAIN_BY_COLUMN` on; None = exactly the above): a NOTE before the hole whose
    column agrees with the plainly read notes of another staff on its beat is not marked (`_column_says`); a note with a doubt of its own stays blue
    for that doubt. Everything after the hole, and every rest, is marked as before. Counted in `column["counters"]`, each reason apart."""
    trace = _COLUMN.get("trace")
    for p in plan["streams"]:
        if p["status"] == "complete":
            continue
        for side, rule in (("pre", "onset_from_partial_bar_prefix"),
                           ("suf", "onset_from_partial_bar_suffix")):
            onset = 0
            if column is not None:
                div = column["divisions"]
                if side == "suf":
                    onset = sum(_event_units(e, div) for e in p["pre"]) + int(p["gap_units"])
            for ev in p[side]:
                u = onset
                if column is not None:
                    onset += _event_units(ev, column["divisions"])
                g = {"stage": "EXPORT", "rule": rule, "quantity": "onset",
                     "candidates": [], "chosen": {}}
                if ev.get("kind") == "rest":
                    det = ev.get("rest")
                    if column is not None and isinstance(det, dict):
                        says = _column_says(column, det, u)
                        if trace is not None:
                            trace.append(dict(page=column["key"][0], system=column["key"][1], cell=column["key"][2], staff=column["staff"], side=side, kind="rest",
                                              glyph=det.get("glyph"), onset=u, own_doubt=bool(det.get("guess")), **says))
                        if _column_may_lift(side, True) and says["verdict"] == "agrees":
                            _lift_kept_reason(det)
                            continue
                        column["counters"]["rests_in_a_kept_bar_stay_blue"] += 1
                    if isinstance(det, dict):
                        _add_guess(det, dict(g), "kept_onset")
                    continue
                for h in ev.get("noteheads") or ():
                    if column is None:
                        _add_guess(h, dict(g), "kept_onset")
                        continue
                    says = _column_says(column, h, u)
                    if trace is not None:
                        trace.append(dict(page=column["key"][0], system=column["key"][1], cell=column["key"][2], staff=column["staff"], side=side,
                                          kind="note", glyph=h.get("glyph"), onset=u, own_doubt=bool(h.get("guess")), **says))
                    c = column["counters"]
                    if not _column_may_lift(side, False):
                        c["notes_after_the_hole_stay_blue"] += 1
                    elif says["verdict"] == "agrees":
                        if h.get("guess"):
                            c["notes_before_the_hole_column_agrees_own_doubt_stays"] += 1
                        else:
                            c["notes_before_the_hole_made_plain_by_column"] += 1
                            if says["staves"] >= 2:
                                c["notes_before_the_hole_made_plain_by_two_staves"] += 1
                        _lift_kept_reason(h)        # the reason "its beat rests on nothing having been missed before it" is lifted; every other guess stays
                        continue
                    else:
                        c["notes_before_the_hole_blue_column_" + says["verdict"]] += 1
                    _add_guess(h, dict(g), "kept_onset")


def _unread_bracket_xml(kind: str, number: int, indent: str = "      "
                        ) -> str:
    return (f'{indent}<direction placement="above">\n'
            f"{indent}  <direction-type>\n"
            f'{indent}    <bracket type="{kind}" number="{number}" '
            f'line-end="down" end-length="12" line-type="solid" '
            f'color="{UNREAD_BAR_MARK_COLOR}"/>\n'
            f"{indent}  </direction-type>\n"
            f"{indent}</direction>")


def _unread_gap_direction_xml(indent: str = "      ",
                              word: Optional[str] = None) -> str:
    word = word or UNREAD_BAR_MARK_WORDS[_GAP_REFUSAL]
    return (f'{indent}<direction placement="above">\n'
            f"{indent}  <direction-type>\n"
            f'{indent}    <words color="{UNREAD_BAR_MARK_COLOR}">'
            f"{_legacy._xml_escape(word)}</words>\n"
            f"{indent}  </direction-type>\n"
            f"{indent}</direction>")


def _red_bar_word_xml(word: str, indent: str = "      ") -> str:
    """ROADMAP 2.173: the bar-level words of a red bar. The text begins
    `RED_BAR_WORD_PREFIX`, which is how the acceptance control tells a red
    bar from a bar that adds up."""
    return (f'{indent}<direction placement="above">\n'
            f"{indent}  <direction-type>\n"
            f'{indent}    <words color="{UNREAD_BAR_MARK_COLOR}">'
            f"{_legacy._xml_escape(word)}</words>\n"
            f"{indent}  </direction-type>\n"
            f"{indent}</direction>")


def _blue_word_xml(word: str, indent: str = "      ") -> str:
    """ROADMAP 2.593 r7: words above a note in the guess colour (a guess's reason, never a red bar's)."""
    return (f'{indent}<direction placement="above">\n'
            f"{indent}  <direction-type>\n"
            f'{indent}    <words color="{GUESS_COLOR}">'
            f"{_legacy._xml_escape(word)}</words>\n"
            f"{indent}  </direction-type>\n"
            f"{indent}</direction>")


def _gap_xml(units: int, voice: int, indent: str = "      ",
             word: Optional[str] = None) -> List[str]:
    """The unread span: a red `unread` bracket over an INVISIBLE `<forward>`
    of the span's length -- no `<rest>` and no `<note>`, because a rest, even
    red, reads as silence (rule 8; Sean 2026-10-14)."""
    return [_unread_bracket_xml("start", voice, indent),
            _unread_gap_direction_xml(indent, word),
            f"{indent}<forward>\n{indent}  <duration>{units}</duration>\n"
            f"{indent}  <voice>{voice}</voice>\n{indent}</forward>",
            _unread_bracket_xml("stop", voice, indent)]


def _partial_measure_xml(rec: Record, run: StaffRun, cell_index: int,
                         plan: Dict[str, Any], divisions: int,
                         counters: Dict[str, int],
                         why: Sequence[str]) -> List[str]:
    """The MusicXML of a partial bar: per voice, prefix, red unread rest(s),
    suffix; a voice that adds up is written as `_measure_xml` writes it."""
    per = plan["streams"]
    _mark_kept_onsets(plan, column=(None if _COLUMN["table"] is None else
                                    {"table": _COLUMN["table"], "widths": _COLUMN["widths"], "key": (run.page, run.system, cell_index),
                                     "staff": run.staff, "divisions": divisions, "counters": counters}))
    for _ev in plan.get("mate_events") or ():
        _ev["unread_mate_beside"] = True       # ROADMAP 2.374 r2 (a2): `_measure_events_xml` writes the red `unread` mark before the event
    for p in per:
        _annotate_beams_for(rec, run, cell_index, p["events"], counters)
        if p["status"] != "complete":
            _scrub_cut_beams(p["pre"])
            _scrub_cut_beams(p["suf"])
    if not plan["two_voice"]:
        for reason in why:
            counters["two_voice_bars_refused_" + reason] += 1
    else:
        counters["two_voice_bars"] += 1
        if DIVISI_FROM_EXPORTER_STEMS in why:
            counters["two_voice_bars_from_exporter_stems"] += 1

    def _render(p: Dict[str, Any], voice: int) -> Tuple[List[str], int]:
        if p["status"] == "complete":
            return _measure_events_xml(p["events"], divisions, counters,
                                       voice=voice)
        out, units = _measure_events_xml(p["pre"], divisions, counters,
                                         voice=voice)
        out.extend(_gap_xml(p["gap_units"], voice))
        units += p["gap_units"]
        counters["unread_gaps_written"] += 1
        counters["unread_gap_units"] += p["gap_units"]
        suf, su = _measure_events_xml(p["suf"], divisions, counters,
                                      voice=voice)
        return out + suf, units + su

    def _written(p: Dict[str, Any]) -> List[Dict[str, Any]]:
        return p["events"] if p["status"] == "complete" else p["pre"] + p["suf"]

    lines, units = _render(per[0], 1)
    if len(per) > 1:
        if units > 0:
            lines.append("      <backup>\n"
                         f"        <duration>{units}</duration>\n"
                         "      </backup>")
        second, _ = _render(per[1], 2)
        lines.extend(second)
        w0 = _written(per[0])
        shared = [ev for ev in _written(per[1]) if ev.get("kind") == "rest"
                  and any(ev is other for other in w0)]
        counters["rests_duplicated_across_voices"] += len(shared)
        counters["fermatas_duplicated_across_voices"] += sum(
            1 for ev in shared if (ev.get("rest") or {}).get("fermata"))
    return lines


_NOTE_ELEMENT = re.compile(r"\s*<note[ >]")

#: what a unison's second copy keeps of a head: the pitch, the value, the dots, the tuplet ratio and the ties -- NOT the slur, beam, articulation,
#: ornament, fermata, printed accidental or blue GUESSED mark (the printed copy carries those; a second set would be written twice)
_UNISON_COPY_HEAD_KEYS = ("pitch", "duration_beats", "duration_type", "dots", "tuplet", "tied_to_next", "tied_from_prev")


def _unison_copy_lines(ev: Dict[str, Any], divisions: int, voice: int) -> List[str]:
    """ROADMAP 2.323: the `<note>` elements of a unison's second copy -- the printed mark's own pitch(es), value, dots and ties, with
    `print-object="no" print-spacing="no"` so the engraved page shows one and the copy takes no room. Rendered with scratch counters: it is
    the SAME mark as the printed one, so the accounting equality (`events_in_log` vs written) must not see a second note."""
    of = ev["of"]
    if of.get("kind") == "rest":
        stripped = {"kind": "rest", "x_position": of.get("x_position"), "duration_beats": of["duration_beats"],
                    "duration_type": of.get("duration_type"), "dots": of.get("dots"), "rest": {}}
    else:
        heads = _chord_head_order(of)
        if ev.get("take") == "lower":          # r2 (Sean 2026-11-19, "One note each"): ONE note of a two-note chord -- the other player's
            heads = heads[:1]
        elif ev.get("take") == "upper":
            heads = heads[-1:]
        stripped = {"kind": of.get("kind", "chord"), "x_position": of.get("x_position"),
                    "noteheads": [{k: h[k] for k in _UNISON_COPY_HEAD_KEYS if k in h} for h in heads]}
    lines, _units = _measure_events_xml([stripped], divisions, collections.Counter(), voice=voice)
    return [re.sub(r"<note(?=[ >])", '<note print-object="no" print-spacing="no"', ln, count=1) for ln in lines]


_EMPTY_NOTATIONS = re.compile(r"[ \t]*<notations>\s*</notations>\n?")
_PITCH_OF_NOTE = re.compile(r"<step>(\w)</step>(?:\s*<alter>([-\d.]+)</alter>)?\s*<octave>(-?\d+)</octave>")


def _drop_dangling_unison_ties(lines: List[str]) -> List[str]:
    """ROADMAP 2.323: a tie on a NOT-PRINTED unison copy stays only where it is whole IN ITS OWN VOICE -- a tie start whose next note of the same
    voice and pitch carries the stop, a tie stop that follows such a start. The printed mark's tie pairs the printed notes (`voice_of` refuses a tie
    between two voices); its copy sits in the other voice, where the partner is a copy only if that bar was a two-voice bar too. A copy's tie with
    no partner in its voice is dropped from the COPY (never from a printed note): a tie start with no stop in its voice is an unmatched spanner,
    which a notation program may refuse or draw across the wrong notes. A part with no not-printed note comes back as it came."""
    if not any('print-object="no"' in ln for ln in lines):
        return lines
    notes = []      # (line index, (voice, pitch), hidden, has tie start, has tie stop)
    for i, ln in enumerate(lines):
        if not _NOTE_ELEMENT.match(ln) or "<rest" in ln:
            continue
        v = re.search(r"<voice>(\d+)</voice>", ln)
        p = _PITCH_OF_NOTE.search(ln)
        if v and p:
            ties = re.findall(r'<tie type="(\w+)"\s*/>', ln)
            notes.append((i, (v.group(1), p.groups("0")), 'print-object="no"' in ln, "start" in ties, "stop" in ties))
    drop: set = set()
    open_start: Dict[Any, int] = {}         # (voice, pitch) -> index in `notes` of its latest tie start
    for n, (i, key, hidden, starts, stops) in enumerate(notes):
        prior = open_start.pop(key, None)
        if stops and prior is None and hidden:
            drop.add((i, "stop"))           # a copy's stop with no start in its voice
        if prior is not None and not stops and notes[prior][2]:
            drop.add((notes[prior][0], "start"))    # the next note of the voice carries no stop: the copy's start is unmatched
        if starts:
            open_start[key] = n
    for prior in open_start.values():       # a copy's start with no later note of its voice and pitch
        if notes[prior][2]:
            drop.add((notes[prior][0], "start"))
    out = list(lines)
    for i, which in sorted(drop):
        out[i] = _EMPTY_NOTATIONS.sub("", re.sub(r'[ \t]*<(?:tie|tied) type="%s"\s*/>\n?' % which, "", out[i]))
    return out


def _measure_events_xml(events: List[Dict[str, Any]], divisions: int,
                        counters: Dict[str, int], voice: int = 1,
                        doubled: bool = False
                        ) -> Tuple[List[str], int]:
    """`(lines, duration units this voice consumed)`.

    ⚠️ THE SECOND RETURN IS WHAT `<backup>` IS WRITTEN FROM, and it counts
    CHORD-LEADING notes and rests only -- a chord member past the first does
    not advance the cursor. `_mxl_voice_events` computes the identical number
    for the legacy path; getting it wrong does not produce a wrong-looking
    file, it produces a second voice offset from the first by a beat.

    ⚠️ `doubled`: ROADMAP 2.1b. True while rendering a condensed staff's
    SECOND copy (`StaffRun.condensed_from`), so every note and rest this
    call writes is one the log counted once and this file now writes twice.
    """
    out: List[str] = []
    units = 0
    _bar_sink = _COLUMN["bar"]
    if _bar_sink is not None:
        _bar_sink.append(None)      # ROADMAP 2.630 (witness pass only): a new voice starts here
    for ev in events:
        if _bar_sink is not None:
            _bar_sink.append((units, ev))
        for n_, h_ in enumerate(ev.get("noteheads") or ()):
            if isinstance(h_, dict) and h_.get(FOUND_BY_THE_PAGE):
                h_["guess"] = _with_found_head_arcs(h_, ev if n_ == 0 else None, counters)      # ROADMAP 2.603 r3: its arcs are guesses too
        if ev.get("kind") == FORWARD_KIND:
            # ROADMAP 2.314 r3: this voice prints nothing here -- MusicXML's `<forward>`, never a rest (rule 8)
            out.append("      <forward>\n"
                       f"        <duration>{int(ev['units'])}</duration>\n"
                       f"        <voice>{voice}</voice>\n"
                       "      </forward>")
            units += int(ev["units"])
            continue
        if ev.get("kind") == UNISON_COPY_KIND:
            # ROADMAP 2.323: the other voice carries the unison, NOT PRINTED -- counted apart (`unison_copy_notes_written`), never as a note or rest
            lines_c = _unison_copy_lines(ev, divisions, voice)
            out.extend(lines_c)
            counters["unison_copies_written"] += 1
            counters["unison_copy_notes_written"] += sum(1 for ln in lines_c if _NOTE_ELEMENT.match(ln))
            units += int(ev["units"])
            continue
        if ev.get("kind") == "rest":
            out.extend(_rest_xml(ev, divisions, counters, voice=voice,
                                 doubled=doubled))
            # ⚠️ ROADMAP 2.8. `_event_units` rather than the arithmetic
            # inline: the bar-sum hold-out reasons about this same number, and
            # a second spelling of it would be a rule nothing forces to agree
            # with the file it is judging.
            units += _event_units(ev, divisions)
            if ev.get("clef_after"):
                out.append(_legacy._mxl_attributes_block(ev["clef_after"], None, None, divisions, "      ", include_divisions=False)); ev["clef_after_written"] = True   # ROADMAP 2.593 r7
            continue
        heads = ev.get("noteheads") or []
        if ev.get("unread_mate_beside"):
            # ROADMAP 2.374 r2 (a2): a note stands on this one's stem or beside it that the reader could not value: marked red in its own place
            # (a words direction, no note, no rest -- nothing invented), the read head written as read
            out.append(_unread_gap_direction_xml("      "))
            counters["unread_mates_marked"] += 1
        tup = next((h["tuplet"] for h in heads
                    if isinstance(h.get("tuplet"), dict)), None)
        # ⚠️ HOISTED TO THE EVENT, UNLIKE AN ARTICULATION. One fermata hangs
        # over a whole chord, so it goes on the chord's FIRST `<note>` --
        # MusicXML's representative for anything spanning the chord, the same
        # place the slur and tie marks go. Each member wearing its own would
        # write three pause signs where the page prints one. `any` and not
        # "the first head that carries it": `adjudicate_fermata_owner` names
        # ONE carrier and a chord's members share an x, so which member it
        # named is an artefact of glyph order and must not decide anything.
        ev_fermata = any(h.get("fermata") for h in heads)
        # ⚠️⚠️ A HAIRPIN OPENS BEFORE THE NOTE IT COVERS AND CLOSES AFTER IT,
        # and that element ORDER is the pairing rather than a style: music21
        # attaches a `crescendo` to the next note it PARSES and a `stop` to
        # the last note it parsed, so writing both on one side of the note
        # would silently change which notes the wedge spans. The legacy
        # `_mxl_voice_events` splits them the same way for the same reason.
        for _number, _kind in (ev.get("wedge_states") or ()):
            if _kind != "stop":
                out.append(_legacy._mxl_wedge(_number, _kind, "      "))
                # ⚠️ COUNTED HERE, AT THE RENDER, where the ELEMENT is
                # written -- the `FAMILIES` rule, and the one the arc export
                # learned by reporting 55 slurs into a file holding 23. A mark
                # SET on a notehead that `voicing` then drops is attached and
                # not written; only this site can tell.
                counters["wedges"] += 1
        # ROADMAP 2.343: a tie the page prints whose other note is not in the file -- red words just before the written note that stands
        # beside it. No note, rest or time; the tie itself is not written (there is nothing to tie it to).
        for _word in dict.fromkeys(w for h in heads for w in (h.get("unread_arc_words") or ())):
            out.append(_red_bar_word_xml(_word))
            counters["arcs_marked_for_an_unread_note"] += 1
        # ROADMAP 2.594 rule 2 (`OMR_NOT_DROPPED_ARC_OPEN_MARKED`, default ON since 2026-12-17): an arc whose binding was left open, on a note that carries no arc in the file
        for _word in _not_dropped.open_arc_words(ev):
            if _word not in {w for h in heads for w in (h.get("unread_arc_words") or ())}:
                out.append(_red_bar_word_xml(_word))
                counters["open_arcs_marked"] += 1
        for _g in (g_ for h in heads for g_ in (h.get("seen_arc_words") or ())):
            # ROADMAP 2.621 (`OMR_ARC_SEEN_NOT_JOINED_DRAWN`): an arc line seen and not joined, drawn blue from here -- its words and its candidates
            out.append(_seen_arc_word_xml(_g))
            counters["arcs_seen_not_joined_words"] += 1
        if any(arc_guess_starts(h.get("guess")) for h in heads):
            # ROADMAP 2.593 r7 (`OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD`): an arc whose kind follows a guessed note -- blue words at its first note, once
            # (ROADMAP 2.608: an arc whose end only its carried curve bound has its own words, `arc_open_end.GUESS_WORD`)
            for _w in arc_guess_start_words(h.get("guess") for h in heads):
                out.append(_blue_word_xml(_w))
                from . import tie_or_slur_by_ink as _tsi_w
                counters["arcs_following_a_guessed_note" if _w == _hpi_words.ARC_FOLLOWS_GUESS_WORD
                         else ("arcs_tie_or_slur_ink_cannot_say" if _w == _tsi_w.GUESS_WORD else "arcs_end_by_carried_curve")] += 1
        for n, head in enumerate(heads):
            # ⚠️ LOWEST NOTE FIRST — `group_chords_in_measure` already sorts
            # the group that way and the order is load-bearing: MusicXML takes
            # a chord's FIRST `<note>` as its representative, so ties, beams
            # and slurs all hang off it. Written bottom-up is how a chord is
            # read.
            beats = float(head["duration_beats"])
            time_mod = None
            state = None
            if tup:
                # ⚠️ A TUPLET SCALES THE TIME AND LEAVES THE WRITTEN VALUE
                # ALONE. `<type>` stays the printed note value; the ratio goes
                # in `<time-modification>`, which is why `divisions` has to be
                # an LCM.
                time_mod = {"actual": int(tup.get("actual", 3)),
                            "normal": int(tup.get("normal", 2))}
                beats = beats * time_mod["normal"] / time_mod["actual"]
                counters["tuplet_notes"] += 1
            _lily, xml_type, dots = _legacy._duration_to_lily_xml(
                head["duration_type"], int(head.get("dots") or 0))
            _reprint = None if tup else _string_chord_reprint(ev, head)
            if _reprint is not None:
                # ROADMAP 2.449 (Sean 2026-12-12): a string chord reprinted as printed -- the shorter note lasts the chord's length on the chord's
                # value, keeps its own dots (none where none is printed) and its black head
                beats = float(ev["duration_beats"])
                _lily, xml_type, _chord_dots = _legacy._duration_to_lily_xml(_reprint[0], int(ev.get("dots") or 0))
                counters["string_chord_notes_reprinted"] += 1
            out.append((_with_filled_notehead if (_reprint is not None and _reprint[1]) else (lambda x: x))(_dashed_unread_slurs(ev if n == 0 else None, mark_guessed_note_xml(_dashed_seen_slurs(ev if n == 0 else None, _legacy._mxl_note(
                head["pitch"], "", xml_type, dots, beats, divisions,
                is_chord=(n > 0), is_rest=False, indent="      ",
                voice=voice,
                time_modification=time_mod, tuplet_state=state,
                # ⚠️ ON THE CHORD'S FIRST NOTE ONLY, which is the same rule
                # `_mxl_voice_events` follows: MusicXML takes a chord's first
                # `<note>` as its representative, so a span hung off every
                # member would open one slur per notehead and close none of
                # them. `group_chords_in_measure` has already sorted the group
                # LOWEST FIRST and carried the marks up onto the EVENT, which
                # is why they are read from `ev` here and not from `head`.
                slur_states=(ev.get("slur_states") if n == 0 else None),
                # ⚠️ THE BEAM IS PER EVENT AND GOES ON THE CHORD'S FIRST NOTE,
                # exactly as the slur does and for the same reason -- the
                # legacy renderer writes `beam_states if ni == 0 else None` at
                # its own call site. A `<beam>` on every member of a chord
                # draws one beam per notehead.
                beam_states=(ev.get("beam_states") if n == 0 else None),
                # ⚠️⚠️ ...BUT THE TIE IS PER HEAD, AND IS THE ONE SPANNER MARK
                # THAT IS. `<slur>` carries a `number=` and hangs off the
                # chord's representative note; `<tied>` carries none and joins
                # THE TWO NOTES IT NAMES, which is why `_pair_arcs` calls this
                # "the one place a tie and a slur are genuinely different
                # spanners". Reading `ev` and writing at `n == 0` put the mark
                # on the chord's LOWEST note whenever an upper member was the
                # tied one. See `benchmarks/omr-chord-tie-2026-09/FINDINGS.md`.
                tied_to_next=bool(head.get("tied_to_next")),
                tied_from_prev=bool(head.get("tied_from_prev")),
                # ⚠️ PER HEAD, NOT PER EVENT -- unlike the slur and tie marks
                # just above, which sit on the chord's FIRST note because
                # MusicXML takes that note as the chord's representative for a
                # SPAN. An articulation is not a span: each member of a chord
                # wears its own staccato, and hoisting them onto the first
                # would write one dot where the page prints three.
                articulations=_merged_articulations(head),
                # ⚠️ PER HEAD, like the articulations and unlike the fermata:
                # a trill is played on a NOTE, so a chord can carry one on any
                # subset of its members.
                ornaments=(_head_ornaments(head) or None),
                fermata=(ev_fermata if n == 0 else False),
                # ⚠️⚠️ THE PRINTED GLYPH, AND ONLY WHERE ONE WAS ADJUDICATED
                # ONTO THIS NOTE -- ROADMAP 2.7. This argument was deliberately
                # absent from 2026-09-21 to 2026-09-23, because the record
                # held no reading of a printed accidental at all and the only
                # thing available to pass was the key-derived alteration --
                # which is what `e8cf5b26` had to remove, `<alter>` 0 and
                # `<accidental>` 334 on Litolff pp.1-4, a redundant flat drawn
                # on every note of a three-flat staff that then sounded
                # natural. What is passed now is `Q.ACCIDENTAL`'s row ONLY
                # where its own `detail.printed` is true, i.e. only on the
                # head an `accidental_owner` verdict named. A note the key
                # altered still passes NOTHING here, and a note this glyph
                # carried to in the bar passes nothing either.
                accidental=head.get("printed_accidental"),
                ), counters), head.get("guess"), (note_slur_runs(ev, heads) if n == 0 and head.get("guess") else None)))))
            counters["notes"] += 1
            if head.get("unison_twin") and not doubled:
                # ROADMAP 2.175: the second voice of a head with a stem each way; subtracted in `to_musicxml`'s balance
                counters["notes_unison_second_voice"] += 1
            _count_guess(counters, head.get("guess"), False)
            if doubled:
                # ⚠️ ROADMAP 2.1b. Subtracted back out of `written` in
                # `to_musicxml`'s balance, the same shape as `rests_
                # duplicated_across_voices` two paragraphs down in that
                # function -- a note the log counted ONCE that this file
                # legitimately writes twice must not read as ink from
                # nowhere.
                counters["notes_doubled_to_condensed_slot"] += 1
            # ⚠️ COUNTED AT THE RENDER, where the ELEMENT is written, and not
            # where the mark was ATTACHED. The two numbers are different: a
            # mark attached to a notehead that `_place_notes` then dropped is
            # attached and not written, and a counter at the attach would
            # report the first while claiming the second. The arc export
            # learned this by reporting 55 slurs into a file holding 23.
            counters["articulations"] += len(head.get("articulations") or ())
            # ⚠️ ROADMAP 2.12c, ITS OWN KEY -- NOT FOLDED INTO
            # `counters["articulations"]` above. That counter is what
            # `articulation_balance` compares against `Q.ARTICULATION_MARK`'s
            # population, which never counted a `Q.AUG_DOT` row; adding this
            # mark to it would inflate `written` past a population that did
            # not grow, and the balance would go False for CORRECT behaviour.
            # `dot_role_balance` (over `Q.AUG_DOT`) reads THIS key instead.
            # ⚠️ ROADMAP 2.124. A condensed staff's doubled Contrabass copy
            # is stripped of `_CONDENSED_STRIP_KEYS` but `dot_role_
            # articulations` is not among them (2.12c added the key after
            # that tuple was written), so the copy WEARS the staccato and the
            # file really holds it twice while the log counted the dot ONCE.
            # Counted in its own bucket -- the shape `accidentals_printed_on_
            # a_doubled_copy` has -- so `dot_role_balance` stays an equality.
            # The FILE is deliberately unchanged: the copy is the same music.
            _dot_marks = len(head.get("dot_role_articulations") or ())
            if doubled:
                counters["dot_role_articulations_on_a_doubled_copy"] += (
                    _dot_marks)
            else:
                counters["dot_role_articulations"] += _dot_marks
            # ⚠️ COUNTED AT THE RENDER, where the ELEMENT is written, and only
            # for the kinds `_mxl_ornament_elements` can spell -- the counter
            # says what reached the FILE, which is the `FAMILIES` rule.
            counters["ornaments"] += len(
                _legacy._mxl_ornament_elements(head.get("ornaments") or []))
            if head.get("slash_tremolo"):
                # ROADMAP 2.458: its own key (see `_place_slash_tremolos`); a condensed copy's is the same mark written twice
                counters["slash_tremolos_on_a_doubled_copy" if doubled else "slash_tremolos"] += 1
            if n == 0:
                # ⚠️ COUNTED AT THE RENDER, where the ELEMENT is written, and
                # ONCE PER EVENT rather than once per mark. Two fermatas
                # decided onto two members of one chord produce ONE
                # `<fermata>`, and a counter at the attach site would claim
                # two. That gap is what `fermata_balance` reports.
                if ev_fermata:
                    counters["fermatas"] += 1
                # ⚠️⚠️ COUNTED HERE, AT THE RENDER, AND NOT WHERE THE MARK WAS
                # SET -- because the two numbers are DIFFERENT and the first
                # cut reported the wrong one. `voicing._chord_span_states`
                # DROPS a span whose start and stop landed in the SAME chord
                # ("a slur from a note to itself is a curve to nowhere"), and
                # `_paired_spans` cannot catch those: it refuses two ends on
                # one DETECTION, while a chord is several detections at one x.
                # On one real page that is 32 of 55 marked spans, so the
                # report claimed 55 slurs where 23 reached the file.
                #
                # This is the rule the FAMILIES table already states one
                # screen down: "only the counter says what reached the FILE".
                for _num, kind in (ev.get("slur_states") or ()):
                    if kind != "stop":
                        counters["slurs"] += 1
            # ⚠️⚠️ OUTSIDE `if n == 0`, AND THAT IS THE FIX RATHER THAN A
            # TIDY-UP. A TIE IS NOT A SPAN. `<slur>` carries a `number=` and
            # hangs off the chord's representative `<note>`; `<tied>` carries
            # none and joins THE TWO NOTES IT NAMES — `_pair_arcs` calls this
            # "the one place a tie and a slur are genuinely different
            # spanners". `voicing.group_chords_in_measure` hoists the flag
            # onto the EVENT with `any()`, and reading THAT here wrote the
            # mark at the chord's LOWEST note whenever an upper member was the
            # tied one: 17 of 48 written ties on Litolff `984073` p1-3 and 103
            # of 349 on Breitkopf Brahms 1 p0-3, two publishers agreeing to
            # within six points. Repaired 2026-09-11 and priced on both
            # families — `benchmarks/omr-chord-tie-2026-09/FINDINGS.md`.
            #
            # ⚠️ COUNTED AT THE RENDER, once per WRITTEN `<tie type="start">`,
            # which is now once per tied HEAD and no longer once per event.
            # That is the `FAMILIES` rule — only the counter says what reached
            # the FILE — and it is why the number can legitimately exceed the
            # old one on a chord with two tied members.
            if head.get("tied_to_next"):
                counters["ties"] += 1
            # ⚠️ THE DEFECT'S OWN COUNTERS ARE REPLACED RATHER THAN KEPT AT
            # ZERO. `tie_starts_written_on_an_untied_note` counted an element
            # the exporter wrote; after the repair no such element exists, so
            # keeping the name would be a counter that reports something the
            # file does not contain — the "control that computes the wrong
            # thing" family this repo has already recorded four times. What
            # replaces it is a POSITIVE figure about the file: a tie written
            # on a chord member that is NOT the first note, which is exactly
            # the population the old hoist misplaced and is impossible to
            # write at all under the old rule.
            if n > 0:
                for key, name in (("tied_to_next", "tie_starts"),
                                  ("tied_from_prev", "tie_stops")):
                    if head.get(key):
                        counters[name + "_on_an_upper_chord_note"] += 1
            # ⚠️ RENAMED, NOT PINNED AT ZERO. The old `accidentals` counted
            # `<accidental>` elements; after this repair the exporter writes
            # none, so a counter still carrying that name would report an
            # element the file does not contain -- the "control that computes
            # the wrong thing" family, which this file already records the
            # chord-tie work hitting. What replaces it is a POSITIVE figure
            # about the file: notes whose PITCH the key signature altered.
            if head.get("key_alteration"):
                counters["pitches_altered_by_the_key"] += 1
            # ⚠️ COUNTED AT THE RENDER, where the ELEMENT is written, and not
            # where `apply_printed_accidental` decided -- the rule the arc
            # export learned by reporting 55 slurs into a file holding 23. A
            # note whose glyph was owned and whose head `_place_notes` then
            # dropped is decided and not written, and the census reports the
            # two apart.
            if head.get("printed_accidental"):
                counters["accidentals_printed"] += 1
                if doubled:
                    # ⚠️ ROADMAP 2.1b: a condensed staff's doubled copy
                    # writes the SAME head's glyph a second time. The file
                    # really holds two elements; the head partition in
                    # `_accidental_census` must count the head once.
                    counters["accidentals_printed_on_a_doubled_copy"] += 1
            # ⚠️ COUNTED AT THE RENDER, where the ELEMENT is written, and not
            # where `annotate_beams` attached it -- the rule the arc export
            # learned by reporting 55 slurs into a file holding 23. The two
            # figures differ whenever an event is dropped between the two.
            if n == 0:
                counters["beams"] += len(ev.get("beam_states") or ())
                if ev.get("beam_states"):
                    counters["beamed_events"] += 1
            if n == 0:
                # ⚠️ ROADMAP 2.8, and the same reason as the rest branch: ONE
                # copy of the arithmetic, shared with the bar-sum hold-out.
                units += _event_units(ev, divisions)
        # ⚠️ AFTER the chord's notes, for the reason above: the `stop` binds
        # to the last note music21 parsed, which is this event.
        for _number, _kind in (ev.get("wedge_states") or ()):
            if _kind == "stop":
                out.append(_legacy._mxl_wedge(_number, _kind, "      "))
        if ev.get("clef_after"):
            # ROADMAP 2.593 r7: the clef change printed after this event's ink -- the notes before keep the old clef, those after take the new
            out.append(_legacy._mxl_attributes_block(ev["clef_after"], None, None, divisions, "      ", include_divisions=False)); ev["clef_after_written"] = True
    if _FILED is not None and _FILED.stamping():        # ROADMAP 2.656 r2: each note carries its mark's key until its bar is closed (`_part_xml` takes it off)
        if not _ME.stamp_notes(out, _glyphs_of_events(events)):
            _FILED.problem("notes_and_marks_do_not_line_up")
    return out, units


def _rest_xml(ev: Dict[str, Any], divisions: int,
              counters: Dict[str, int], voice: int = 1,
              doubled: bool = False) -> List[str]:
    """One `<rest>`, and the one place the BAR convention is written out.

    ⚠️ `measure="yes"` CARRIES NO `<type>`, and the two go together. The glyph
    stands for the bar, so there is no note value to name -- `_mxl_note`
    already refuses to write `<type>` when `measure_rest` is set, which is why
    this passes the flag rather than choosing a type of its own.

    ⚠️ `doubled`: ROADMAP 2.1b, the same fact `_measure_events_xml` passes in
    for a note -- this rest is the condensed staff's SECOND copy.
    """
    det = ev.get("rest") or {}
    measure_rest = bool(det.get("measure_rest"))
    beats = float(ev["duration_beats"])
    if measure_rest:
        counters["measure_rests_read"] += 1
        xml_type, dots = "whole", 0
    else:
        counters["rests"] += 1
        _lily, xml_type, dots = _legacy._duration_to_lily_xml(
            ev.get("duration_type") or "quarter", int(ev.get("dots") or 0))
    if doubled:
        counters["notes_doubled_to_condensed_slot"] += 1
    # ⚠️ A REST CARRIES A FERMATA AND AN ARTICULATION DOES NOT, which is why
    # `_mxl_note` keeps `<fermata>` outside the `<articulations>` block. On a
    # conductor's page the whole-bar rest is the COMMONEST carrier of a pause.
    fermata = bool(det.get("fermata"))
    if fermata:
        counters["fermatas"] += 1
    _count_guess(counters, det.get("guess"), True)
    return [mark_guessed_note_xml(_legacy._mxl_note(
        None, "", xml_type, dots, beats, divisions, is_chord=False,
        is_rest=True, indent="      ", voice=voice,
        measure_rest=measure_rest,
        fermata=fermata), det.get("guess"))]


@_filed_export
def to_musicxml(result: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
    """The file, and the record of what did not reach it."""
    rec = Record(result)
    GUARD_HITS.clear()
    GUARD_LOG.clear()
    _COLUMN.update(collect=False, bar=None, table=None, widths=None, ink=None)       # ROADMAP 2.630: nothing left over from a run that raised
    (parts, provenance, dropped, arcs_dropped, artics_dropped,
     fermatas_dropped, ornaments_dropped,
     notes_dropped_by_system, dot_role_report) = build(rec)
    divisions = _divisions(parts)
    counters: Dict[str, int] = collections.Counter()
    _count_arcs_kind_from_box(rec, counters)          # ROADMAP 2.637 rule 6: arcs whose kind still comes from the boxes, the ink silent (counted only)
    # ⚠️⚠️ ROADMAP 2.8. `build` refuses a note it cannot PLACE; this refuses a
    # note whose BAR does not add up, and a bar is only known to be a bar once
    # the meter in force at it is known — which is `_part_xml`'s own per-bar
    # read of `Q.METER`'s segments. So the refusal is filed from the render,
    # through the same two counters `_place_notes._drop` writes, and the
    # equality between them is asserted again below after every part is
    # rendered. `dropped` arrives from `build` as a plain dict; a Counter is
    # what lets `+=` on a new key work at all.
    dropped = collections.Counter(dropped)

    def _drop_at_render(reason: str, page: int, system: int) -> None:
        dropped[reason] += 1
        notes_dropped_by_system.setdefault(
            (page, system), collections.Counter())[reason] += 1

    #: Every bar 2.8 held out, named by (page, system, staff, cell) — the
    #: roadmap's own requirement, and the only place a human can find out
    #: WHICH bars the file is missing without re-deriving the rule.
    held_bars: List[Dict[str, Any]] = []
    #: ROADMAP 2.4c's own list, the same shape as `held_bars` and kept
    #: separate so a reader can tell WHICH mechanism held a bar out without
    #: re-deriving it.
    marked_bars: List[Dict[str, Any]] = []
    #: ROADMAP 2.117: every held bar the partial-bar planner looked at.
    partial_bars: List[Dict[str, Any]] = []
    #: ROADMAP 2.123: every bar we read NOTHING in (`empty_bars_padded`), by
    #: bar_key -- it had a COUNT and no list, so a file bar could not be
    #: matched to it.
    unread_bars: List[Dict[str, Any]] = []
    doubled_held_bars: List[Dict[str, Any]] = []
    #: ROADMAP 2.173: every bar written red (flag `OMR_RED_BARS`).
    red_bars: List[Dict[str, Any]] = []
    #: ROADMAP 2.333 (flag `OMR_DROPPED_HEAD_MARKS`): every bar that adds up and holds a head that may be a real note, not written.
    dropped_head_bars: List[Dict[str, Any]] = []
    #: The MARKS a held-out bar would have written, by family. See
    #: `_held_bar_marks`: every one of them has to reach its family's own
    #: not-written bucket or that family's balance control goes False for
    #: correct behaviour. Shared by roadmap 2.4c's own hold-out for these six
    #: families -- see `_MARK_REFUSAL`'s comment at the render site.
    held_marks: Dict[str, int] = collections.Counter()
    # ⚠️ AFTER the parts are joined and BEFORE any measure is rendered. A part
    # is what an arc is merged along -- the junction between two systems is a
    # junction of one PART, not of two staves -- so this cannot run inside
    # `build`'s per-staff loop, and it must not run after `_part_xml`, which is
    # where the marks are read.
    # ⚠️ `+=`, not `update`. A Counter's `update` ADDS and a dict's REPLACES,
    # and the two spellings are one character apart -- an arc counted in both
    # halves would be silently overwritten rather than summed.
    tie_report: Dict[str, Any] = {}
    arcs_dropped += collections.Counter(
        _pair_arcs(rec, parts, counters, tie_report))
    # ⚠️ A PART PASS TOO, and for the `number=` half of the same reason: two
    # hairpins overlapping in one part need two levels, which no per-measure
    # pass can see. Unlike the arcs it needs no merge -- see `_place_wedges`.
    wedges_dropped = collections.Counter(_place_wedges(rec, parts, counters))
    snw_report = _file_seen_not_written(rec, parts, fermatas_dropped, artics_dropped, ornaments_dropped, wedges_dropped)     # ROADMAP 2.640 (=0: None)

    # ⚠️ BEFORE any measure is rendered and AFTER the join, because the number
    # line is a fact about the DOCUMENT's systems while what gets written on it
    # is a fact about a PART — and only the join says which runs are one part.
    offsets, numbering = _document_bar_offsets(parts, _number_line_held_runs(rec))       # held staves: 2.527 + 2.551 (empty when turned off)
    # ⚠️ ROADMAP 2.13, RIGHT BESIDE THE NUMBERING IT CHECKS -- see that
    # function's own docstring for why this stays a report and never feeds
    # back into `offsets`/`numbering` itself.
    # ⚠️ ROADMAP 2.85, BEFORE THE CHECK: the check compares the printed
    # numeral with the number the FILE writes, which the endings now move.
    plan = _ending_plan(rec, numbering)
    numbering["endings"] = plan.report
    numbering["printed_bar_check"] = _printed_bar_number_check(
        rec, numbering, plan)
    # ⚠️ BOTH DERIVED FROM THAT ONE TALLY, never re-counted. `spans` is the
    # document's systems in order with each one's own bar count — the tacet
    # padding's whole input — and reading it off `numbering["systems"]` is what
    # keeps a padded span and the number written on it answering to the same
    # arithmetic. When the numbering REFUSED there is no bar sequence to pad
    # into, so `spans` is None and `_tacet_walk` falls back to the part's runs.
    spans: Optional[List[Tuple[Tuple[int, int], int]]] = (
        None if offsets is None else _spans_from_numbering(numbering))
    # ⚠️ THE METER OF A SYSTEM THIS PART IS NOT ON, taken off the runs that ARE
    # on it. `Q.METER` is scoped to `system/<page>/<system>`, so every run of a
    # system carries the same object and there is no second read of the record
    # here — a tacet bar is sized by exactly the meter a present part's
    # eventless bar on that system is sized by.
    meters: Dict[Tuple[int, int], Any] = {}
    for _p in parts:
        for _r in _p:
            meters[(_r.page, _r.system)] = _r.meter
    if held_out_is_marked_enabled():
        # ROADMAP 2.551: a system no part holds a staff on is sized by its own (held) staves' meter -- the same system-scoped `Q.METER`
        for _r in rec.__dict__.get("_held_out_marked_runs") or ():
            meters.setdefault((_r.page, _r.system), _r.meter)
    # ⚠️ WRITTEN EVEN WHEN ZERO. A `Counter` holds only the keys something
    # touched, so a document with no tacet part would report neither figure at
    # all and *"nothing needed padding"* would read exactly like *"this was
    # never computed"* — the `empty_bars_padded_without_meter` lesson, in the
    # branch next door.
    # ⚠️ OFF THE JOIN'S OWN PROVENANCE, not recomputed: `build` knows which
    # runs had no `Q.SLOT_INDEX` and a second derivation here would be a
    # fifth copy of a rule this session spent the day deleting copies of.
    unnamed_parts = set(provenance.get("unidentified_parts") or ())
    # ROADMAP 2.527 / 2.551: per part, the systems where the join held a staff out and this part has none (empty when both flags are off)
    held_by_part: Dict[int, set] = _held_places_by_part(provenance)
    counters["tacet_bars_padded"] += 0
    counters["tacet_bars_not_padded_without_meter"] += 0
    # ⚠️ WRITTEN EVEN WHEN ZERO, same reason as the two above: a document
    # whose join named every staff must report *"declined none"* rather than
    # reporting nothing, or *"nothing was declined"* reads exactly like
    # *"this was never computed"*.
    counters["tacet_spans_declined_unidentified_part"] += 0

    part_list: List[str] = []
    parts_xml: List[str] = []
    if note_before_the_hole_plain_by_column_enabled():
        # ROADMAP 2.630: one throw-away render of a copy of the parts files what the bars that add up say, beat by beat, for the real render below
        for _k in ("notes_before_the_hole_made_plain_by_column", "notes_before_the_hole_made_plain_by_two_staves",
                   "notes_before_the_hole_column_agrees_own_doubt_stays", "notes_before_the_hole_blue_column_silent",
                   "notes_before_the_hole_blue_column_disagrees", "notes_before_the_hole_blue_column_witness_is_a_guess",
                   "notes_after_the_hole_stay_blue", "rests_in_a_kept_bar_stay_blue"):
            counters[_k] += 0
        _COLUMN["ink"] = _ink_x_of_heads(rec)
        _tab, _wid = _column_witness_pass(rec, parts, divisions, offsets, spans, meters, unnamed_parts, held_by_part, plan)
        _COLUMN["table"], _COLUMN["widths"] = _tab, _wid
    for i, part in enumerate(parts):
        pid = f"P{i + 1}"
        name = next((r.name for r in part if r.name), None) or _default_name(part)
        part_list.append(
            f'    <score-part id="{pid}">\n'
            f'      <part-name>{_legacy._xml_escape(name)}</part-name>\n'
            f'    </score-part>')
        # ⚠️⚠️ A FRAGMENT IS NOT PADDED, AND THAT IS THE WHOLE OF THIS FIX.
        # Padding a part the join could not identify asserts *"this
        # instrument is silent on that system"*; what we know is *"we could
        # not identify this staff"*. Converting the second into the first is
        # the CANNOT-TELL-into-a-definite-answer failure this file forbids at
        # four other sites -- and composed with the 2026-09-15 join it put 25
        # blank staves under every printed system, so the first system of the
        # cleanup artefact showed 37 staves against the print's 12 and a human
        # could not count it. ⚠️ Each repair was measured ALONE and neither in
        # the presence of the other: when the padding landed it reached ZERO
        # bars on this document, because the meter was not yet carried.
        pad = spans if i not in unnamed_parts else None
        if i in unnamed_parts:
            counters["tacet_spans_declined_unidentified_part"] += 1
        parts_xml.append(_part_xml(rec, part, pid, divisions, counters,
                                   offsets, pad, meters,
                                   drops=_drop_at_render,
                                   held_bars=held_bars, marks=held_marks,
                                   marked_bars=marked_bars, plan=plan,
                                   partial_bars=partial_bars,
                                   unread_bars=unread_bars,
                                   doubled_held_bars=doubled_held_bars,
                                   red_bars=red_bars,
                                   dropped_head_bars=dropped_head_bars,
                                   held_systems=held_by_part.get(i)))
    _COLUMN["table"] = _COLUMN["widths"] = _COLUMN["ink"] = None

    # ⚠️ WRITTEN EVEN WHEN ZERO, the `empty_bars_padded_without_meter` lesson
    # again: on a document where every bar adds up, *"we held out none"* must
    # not read like *"this figure was never computed"*.
    for _k in ("bars_with_events", "bars_with_events_without_a_meter",
               "bars_held_out_sum", "notes_held_out_sum",
               "bars_judged_by_a_carried_meter",
               "empty_bars_sized_by_a_carried_meter",
               "measure_rests_sized_by_the_file_meter",
               "measure_rests_sized_by_a_carried_meter",
               "bars_held_out_sum_on_a_doubled_staff",
               "bars_held_out_unread_mark", "notes_held_out_unread_mark",
               "bars_held_out_unread_mark_on_a_doubled_staff",
               "two_voice_bars_held_out_by_unread_mark",
               "bars_with_a_possible_unread_mark",
               "bars_partial", "notes_in_partial_gaps",
               "notes_written_in_partial_bars", "unread_gaps_written"):
        counters[_k] += 0

    xml = _legacy._score_partwise(result.get("source", {}) or {},
                                  part_list, parts_xml)
    report = coverage(result, written=dict(counters))
    report["written"] = dict(counters)
    report["written"]["parts"] = len(parts)
    report["written"]["divisions"] = divisions
    # ⚠️ ROADMAP 2.103: GUESSED symbols WRITTEN, counted where the element is
    # written (the equality above is untouched -- a guess is still a note).
    report["guessed"] = guessed_report(counters)
    report["guess_guard_hits"] = {"hits": dict(GUARD_HITS), "log": list(GUARD_LOG)}      # ROADMAP 2.412
    report["part_join"] = provenance
    if part_transposition_enabled():
        report["part_transposition"] = part_transposition_report(rec, parts)     # ROADMAP 2.671 (absent with the switch unset)
    report["marks_census"] = provenance.get("marks_census", {})
    # ⚠️ REPORTED WHETHER OR NOT IT FIRED, and the `refused` key is the whole
    # point rather than an afterthought. *"we numbered the document"* and
    # *"this figure was never computed"* must not read alike — the same lesson
    # `empty_bars_padded_without_meter` was fixed for, in the numbering path.
    report["measure_numbering"] = numbering
    # ⚠️ REPORTED WHETHER OR NOT IT FIRED, and the `refused` key carries the
    # reason rather than leaving a zero to be read as a success. A tacet span
    # is a bar the page prints for no staff of this part; `tacet_bar_total` is
    # how many exist, `bars_padded` how many we could size, and the difference
    # is bars this file still does not hold — which is a METER shortfall, not
    # a padding one, and the report must say so or the next reader will come
    # back to this function.
    report["tacet_padding"] = _tacet_report(parts, offsets, spans, counters, held_by_part)
    # ⚠️ A NOTE THE RECORD HOLDS AND THE FILE DOES NOT. Reported beside the
    # families for the same reason: a shortfall that is not counted is
    # indistinguishable from ink that was never read.
    report["notes_not_written"] = dict(dropped)
    report["notes_not_written_total"] = sum(dropped.values())
    # ⚠️⚠️ ROADMAP 2.8, AND THE EQUALITY `build` ASSERTS IS ASSERTED AGAIN
    # HERE BECAUSE A SECOND CALL SITE NOW EXISTS. `build`'s own check ran
    # before any bar was rendered, so it cannot see `_drop_at_render`; without
    # this line a refusal that reached the flat total and missed the
    # per-system one would be invisible until the cleanup artefact
    # disagreed with the report — which is exactly how `build_sheet.py`'s copy
    # went stale for six days.
    _by_sys_total = sum(sum(c.values())
                        for c in notes_dropped_by_system.values())
    if _by_sys_total != sum(dropped.values()):
        raise Unbalanced(
            "notes refused per system (%d) do not sum to the per-reason total "
            "(%d) after rendering -- a refusal reaches one counter and not "
            "the other" % (_by_sys_total, sum(dropped.values())))
    # ⚠️⚠️ ROADMAP 2.8: EVERY HELD BAR BY NAME. The roadmap asks for (page,
    # system, cell, staff) and this carries the measure number and part id
    # too, because the file a human opens is numbered by the DOCUMENT's bar
    # sequence and a coordinate alone cannot be found in it.
    #
    # ⚠️ A LIST AND NOT A COUNT, deliberately: a count says how much was lost
    # and can only be argued about, while the list says WHERE and can be
    # opened against the plate. On the Litolff whole movement it is a few
    # thousand rows, which is the honest size of the fact.
    report["bars_held_out_sum"] = {
        "bars": int(counters.get("bars_held_out_sum", 0)),
        "bars_on_a_doubled_staff": int(
            counters.get("bars_held_out_sum_on_a_doubled_staff", 0)),
        "of_bars_with_events": int(counters.get("bars_with_events", 0)),
        "bars_with_events_without_a_meter": int(
            counters.get("bars_with_events_without_a_meter", 0)),
        "bars_judged_by_a_carried_meter": int(
            counters.get("bars_judged_by_a_carried_meter", 0)),
        "fraction": ((counters.get("bars_held_out_sum", 0)
                      / counters["bars_with_events"])
                     if counters.get("bars_with_events") else None),
        "noteheads_and_rests": int(counters.get("notes_held_out_sum", 0)),
        "held": held_bars,
        # ROADMAP 2.123: the doubled-staff copies `bars_on_a_doubled_staff`
        # counts, now NAMED (they are not in `held`, by design).
        "held_doubled_staff_copies": doubled_held_bars,
    }
    # ⚠️⚠️ ROADMAP 2.117. REPORTED APART from `bars_held_out_sum` and from any
    # "bars add up" figure: a partial bar's red gap is sized to fill the bar,
    # so it adds up BY CONSTRUCTION and that proves nothing about reading.
    _pb_mode = partial_bars_mode()
    _planned = [b for b in partial_bars if b["status"] == "partial"]
    _still = collections.Counter(
        b["why"] for b in partial_bars if b["status"] == "held")
    report["partial_bars"] = {
        "mode": _pb_mode,
        "written": int(counters.get("bars_partial", 0)),
        "written_on_a_carried_meter": int(
            counters.get("bars_partial_on_a_carried_meter", 0)),
        "rows_written_in_partial_bars": int(
            counters.get("notes_written_in_partial_bars", 0)),
        "rows_in_gaps": int(counters.get("notes_in_partial_gaps", 0)),
        "unread_gaps": int(counters.get("unread_gaps_written", 0)),
        "planned_bars": len(_planned),
        "planned_rows_written": sum(b["rows_written"] for b in _planned),
        "planned_rows_in_gap": sum(b["rows_in_gap"] for b in _planned),
        "planned_on_a_carried_meter": sum(
            1 for b in _planned if b["meter_carried_in_file"]),
        "stay_held_by_reason": dict(_still),
        "bars": partial_bars,
    }
    if snw_report is not None:      # ROADMAP 2.640: only present when the switch is on
        _snw_marked = [(b["page"], b["system"], b["staff"], b["cell"]) for lst in (red_bars, held_bars, marked_bars, unread_bars, partial_bars)
                       for b in lst if all(k in b for k in ("page", "system", "staff", "cell"))]
        _snw_marked += [(b["page"], b["system"], b["staff"], b["cell"]) for b in dropped_head_bars if b.get("mode") == "bar"]
        snw_report["balance"] = _snw.balance(snw_report, counters.get("seen_mark_words_written", 0), _snw_marked)
        report["seen_not_written"] = snw_report
    # ROADMAP 2.333: only present when the flag is on, so OFF writes the report it always wrote.
    if dropped_head_marks_mode() != "off":
        report["dropped_head_marks"] = {
            "flag": DROPPED_HEAD_MARKS_ENV, "mode": dropped_head_marks_mode(),
            "filed": rec.__dict__.get("_dropped_heads_filed") or {},
            "bars": len(dropped_head_bars),
            "bars_marked": int(counters.get("bars_marked_for_a_dropped_head", 0)),
            "spots_marked": int(counters.get("dropped_head_spots_marked", 0)),
            "list": dropped_head_bars,
        }
    # ⚠️⚠️ ROADMAP 2.173. REPORTED APART from "bars add up" AND from the held
    # bars: a red bar does NOT add up -- that is why it is red. Only present
    # when the flag is on, so OFF writes the report it always wrote.
    if red_bars_enabled():
        report["bars_written_red"] = {
            "flag": RED_BARS_ENV,
            "bars": len(red_bars),
            "color": UNREAD_BAR_MARK_COLOR,
            "noteheads_and_rests": int(
                counters.get("notes_written_in_red_bars", 0)),
            "read": sum(b["read"] for b in red_bars),
            "guessed": sum(b["guessed"] for b in red_bars),
            "two_voice": int(counters.get("two_voice_bars_written_red", 0)),
            "bars_list": red_bars,
        }
        if len(red_bars) != int(counters.get("bars_written_red", 0)):
            raise Unbalanced(
                "red bars listed (%d) do not equal the count (%d)"
                % (len(red_bars), int(counters.get("bars_written_red", 0))))
    # ⚠️⚠️ ROADMAP 2.4c: THE SAME SHAPE, A DIFFERENT MECHANISM. A bar can be
    # held out because its durations do not sum to the meter OR because it
    # carries an unread mark (never both -- `_part_xml` tests `held is None`
    # before asking about a mark), and the two lists above/below are kept
    # apart so a reader can tell which without re-deriving the rule.
    #
    # ⚠️⚠️ MANAGER REVIEW 2026-09-28, RECORD-ONLY: `marked_bars` holds EVERY
    # bar the decision fired on, whether or not `UNREAD_MARK_HOLDS_OUT`
    # actually emptied it (each entry says `held_out`). `report[
    # "possibly_unread_mark"]` is that WHOLE population -- the fact
    # `status_census` / a future "N bars carry a possible unread mark" CLI
    # line reads regardless of the constant. `report[
    # "bars_held_out_unread_mark"]["held"]` stays scoped to the ACTUALLY
    # held-out subset, so it reads as "we held out none" (an empty list, the
    # counters below already zero) rather than silently changing meaning
    # when the constant flips.
    _actually_held = [b for b in marked_bars if b.get("held_out")]
    report["possibly_unread_mark"] = {
        "bars": int(counters.get("bars_with_a_possible_unread_mark", 0)),
        "holds_out": UNREAD_MARK_HOLDS_OUT,
        "of_bars_with_events": int(counters.get("bars_with_events", 0)),
        "marked": marked_bars,
    }
    report["bars_held_out_unread_mark"] = {
        "bars": int(counters.get("bars_held_out_unread_mark", 0)),
        "bars_on_a_doubled_staff": int(
            counters.get("bars_held_out_unread_mark_on_a_doubled_staff", 0)),
        "of_bars_with_events": int(counters.get("bars_with_events", 0)),
        "fraction": ((counters.get("bars_held_out_unread_mark", 0)
                      / counters["bars_with_events"])
                     if counters.get("bars_with_events") else None),
        "noteheads_and_rests": int(
            counters.get("notes_held_out_unread_mark", 0)),
        "held": _actually_held,
    }
    # ⚠️⚠️ ROADMAP 3.5: ONE NUMBER FOR EVERY BAR THIS EXPORTER REFUSED TO
    # VOUCH FOR, ACROSS ALL THREE REASONS ABOVE -- a bar we read NOTHING in
    # (`empty_bars_padded`), a bar whose durations do not add up
    # (`bars_held_out_sum`), and a bar `Q.UNREAD_MARK` refused
    # (`bars_held_out_unread_mark`, today always zero because
    # `UNREAD_MARK_HOLDS_OUT` is False). CLAUDE.md SS1's definition of done
    # ends "... is MARKED as unread and never invented" -- until this, the
    # only marker was a withheld `measure="yes"`, which no notation program
    # shows, so a musician opening the file in MuseScore saw plain silence.
    # `written` is `_marked_empty_measure`'s OWN count of `<note>` elements
    # it actually coloured, asserted equal to the three reasons summed so a
    # marking bug (a bar refused twice, or a branch that forgets to call the
    # marking wrapper) cannot silently miss a bar or double-mark one --
    # `raise Unbalanced` rather than a quietly wrong report, the same
    # discipline `to_musicxml`'s other equalities already use.
    # ⚠️ ROADMAP 2.123: THE LIST BEHIND "unread", one entry per bar, unique
    # on (part, staff, bar_key). A count with no list is how 684 here became
    # 683 in the file's own tally: a bar on a repeated number was filed
    # elsewhere.
    report["unread_empty_bars"] = {
        "bars": len(unread_bars), "list": unread_bars}
    if len(unread_bars) != int(counters.get("empty_bars_padded", 0)):
        raise Unbalanced(
            "unread-empty bars listed (%d) do not equal the count (%d)"
            % (len(unread_bars), int(counters.get("empty_bars_padded", 0))))
    if len(doubled_held_bars) != int(
            counters.get("bars_held_out_sum_on_a_doubled_staff", 0)):
        raise Unbalanced(
            "doubled-staff held bars listed (%d) do not equal the count (%d)"
            % (len(doubled_held_bars),
               int(counters.get("bars_held_out_sum_on_a_doubled_staff", 0))))
    for _nm, _lst in (("held", held_bars), ("marked", marked_bars),
                      ("partial", partial_bars), ("unread", unread_bars),
                      ("doubled-held", doubled_held_bars)):
        # (staff, bar_key): a part can hold two staves on one system (the
        # slot join, which `measure_numbering` refuses), and then
        # (page, system, cell) alone is the same for both.
        _ids = [(b["part"], b["staff"], b["bar_key"]) for b in _lst]
        _o = [(b["part"], b["ordinal"]) for b in _lst]
        if len(set(_ids)) != len(_ids) or len(set(_o)) != len(_o):
            raise Unbalanced(
                "the %s-bar list names a bar twice (part, staff, bar_key / "
                "ordinal) -- a bar must be one entry" % _nm)
    report["unread_bar_marks"] = {
        "words": dict(UNREAD_BAR_MARK_WORDS),
        "color": UNREAD_BAR_MARK_COLOR,
        "unread": int(counters.get("empty_bars_padded", 0)),
        "held_out_sum": int(counters.get("bars_held_out_sum", 0)),
        "held_out_unread_mark": int(
            counters.get("bars_held_out_unread_mark", 0)),
        "partial": int(counters.get("bars_partial", 0)),
        "written": int(counters.get("unread_bar_marks_written", 0)),
    }
    _ubm = report["unread_bar_marks"]
    if counters.get("bars_unread_held_out_system"):     # ROADMAP 2.527 / 2.551 (absent when both flags are off)
        _ubm["held_out_system"] = int(counters["bars_unread_held_out_system"])
    if counters.get("tacet_bars_unread_without_meter"):     # ROADMAP 2.551 (absent with the flag turned off)
        _ubm["tacet_without_meter"] = int(counters["tacet_bars_unread_without_meter"])
    _ubm_expected = (_ubm["unread"] + _ubm["held_out_sum"]
                     + _ubm["held_out_unread_mark"] + _ubm["partial"]
                     + _ubm.get("held_out_system", 0) + _ubm.get("tacet_without_meter", 0))
    if _ubm["written"] != _ubm_expected:
        raise Unbalanced(
            "unread-bar marks written (%d) do not equal unread (%d) + "
            "held-out-by-sum (%d) + held-out-by-unread-mark (%d) = %d -- "
            "a bar was refused without being marked, or marked without "
            "being refused" % (
                _ubm["written"], _ubm["unread"], _ubm["held_out_sum"],
                _ubm["held_out_unread_mark"], _ubm_expected))
    # ⚠️ ROADMAP 2.12k. DELIBERATELY NOT FOLDED INTO `unread_bar_marks` OR
    # ITS EQUALITY ABOVE: that equality is over bars this exporter EMPTIED,
    # and this bar is not one of them -- "it is NOT a held-out bar" (the
    # brief's own words). Its own count, so the accounting stays an
    # equality over what it always was.
    report["meter_returns_not_read"] = int(
        counters.get("meter_returns_not_read", 0))
    # ROADMAP 2.348 (a): systems whose meter was never decided, each marked `meter?` above its first bar (its own count, as above)
    report["meters_not_read"] = int(counters.get("meters_not_read", 0))
    # ⚠️ THE SAME REFUSALS, KEYED BY PRINTED SYSTEM. Written so the cleanup
    # artefact can ask its question one system at a time without holding a
    # second copy of the rule -- which is how `build_sheet.py`'s own
    # decomposition came to be three repairs out of date. `build()` asserts
    # these sum to the flat total.
    report["notes_not_written_by_system"] = {
        f"{p}/{s}": dict(c)
        for (p, s), c in sorted(notes_dropped_by_system.items())}
    # ⚠️ REPORTED APART FROM THE NOTES, and deliberately NOT inside the
    # balance below: an arc is not a note, and a control that counts two
    # different families on one side of an equation cannot say which one it
    # lost. This is the `detected_and_unrepresented` / `decided_and_unwritten`
    # split, arriving one family further down.
    # ⚠️ THE GAP BETWEEN MARKED AND WRITTEN IS ITSELF A DROP, and naming it
    # is what keeps `arcs_not_written` a partition rather than a sample. A
    # span both of whose ends land in one chord is discarded by
    # `voicing._chord_span_states`, correctly and silently, two modules away
    # from anything that knows an arc was involved.
    # ⚠️⚠️ ROADMAP 2.8 IS SUBTRACTED OUT OF `lost` BEFORE IT IS NAMED, and
    # that is the whole reason this loop changed. `lost` is a DIFFERENCE, so a
    # slur the bar-sum hold-out refused would otherwise be filed under
    # `arc_ends_in_one_chord` — a real bucket, a real number, and the wrong
    # cause — and the next reader would go looking at `voicing.
    # _chord_span_states` for an arc that was never near a chord. Naming it
    # here keeps `arcs_not_written` a partition AND keeps each bucket's name
    # true.
    for fam, mark in (("slurs", "slur_spans_marked"),
                      ("ties", "tie_spans_marked")):
        held = int(held_marks.get(fam, 0))
        if held:
            arcs_dropped[_BAR_SUM_REFUSAL] += held
        lost = int(counters.get(mark, 0)) - int(counters.get(fam, 0)) - held
        if lost > 0:
            arcs_dropped["arc_ends_in_one_chord"] += lost
    report["arcs_not_written"] = dict(arcs_dropped)
    # ⚠️ ROADMAP 3.2b: WHICH pairing wrote this file's ties, and every pair the
    # record named that the pitch check refused -- named by its two heads so a
    # human can look at exactly those two notes.
    report["tie_pairing"] = tie_report.get("tie_pairing")
    report["tie_contradictions"] = tie_report.get("tie_contradictions", [])
    report["tie_links"] = tie_report.get("tie_links", [])
    if "seen_not_joined" in tie_report:
        # ROADMAP 2.621 (switch ON only): every traced line the file drew in no arc, drawn blue or counted by its reason
        report["arc_lines_seen_not_joined"] = tie_report["seen_not_joined"]
    if "traced_slur_at_beats" in tie_report:
        # ROADMAP 2.709 (switch ON only): every traced run the rule judged at its beats, decided or not, with its reason
        report["traced_slurs_at_beats"] = tie_report["traced_slur_at_beats"]
    report["arcs_not_written_total"] = sum(arcs_dropped.values())
    # ⚠️ A THIRD PARTITION, AND IT IS ASSERTED RATHER THAN HOPED FOR. Every
    # gathered articulation mark is either written onto a note or counted here
    # -- the same control the notes get, on a family whose whole population is
    # small enough that one silent loss would be a large share of it.
    # ⚠️ ROADMAP 2.8: the marks a held-out bar would have written reach
    # this family's own bucket, or its balance control goes False for
    # correct behaviour. See `_held_bar_marks`.
    if held_marks.get("articulations"):
        artics_dropped = collections.Counter(artics_dropped)
        artics_dropped[_BAR_SUM_REFUSAL] += held_marks["articulations"]
    report["articulations_not_written"] = dict(artics_dropped)
    report["articulations_not_written_total"] = sum(artics_dropped.values())
    marks_in_log = len(rec.obs_of(Q.ARTICULATION_MARK))
    report["articulation_balance"] = {
        "marks_in_log": marks_in_log,
        "written": int(counters.get("articulations", 0)),
        "not_written": report["articulations_not_written_total"],
        "balanced": marks_in_log == (int(counters.get("articulations", 0))
                                     + report["articulations_not_written_total"]),
    }
    # ⚠️⚠️ ROADMAP 2.12c. A FOURTH PARTITION, NOT A SUBSET OF THE ONE ABOVE --
    # `Q.AUG_DOT` is its own population (`gather_glyph_families` no longer
    # files a staccato-classed box into `Q.ARTICULATION_MARK` at all), and
    # every row lands in exactly one of three places: attached to a note's
    # DURATION as an augmentation dot (a RECORD-level fact, unaffected by a
    # later hold-out -- `adjudicate_duration` already composed the value),
    # written as a `<staccato>` element (a FILE-level fact, read at the
    # render the same way `articulation_balance` reads `written` above, so a
    # held-out bar's mark is correctly absent from it), or counted under a
    # named reason. `_place_dot_role_marks`'s OWN `written_staccato` is the
    # ATTACH-time count, before a bar's hold-out is decided -- reported apart
    # so the two numbers are never confused for one another.
    dot_role_dropped = collections.Counter(dot_role_report["dropped"])
    if held_marks.get("dot_role_articulations"):
        dot_role_dropped[_BAR_SUM_REFUSAL] += held_marks[
            "dot_role_articulations"]
    report["dot_role_not_placed"] = dict(dot_role_dropped)
    report["dot_role_not_placed_total"] = sum(dot_role_dropped.values())
    dot_role_population = len(rec.obs_of(Q.AUG_DOT))
    dot_role_written = int(counters.get("dot_role_articulations", 0))
    report["dot_role_balance"] = {
        "population": dot_role_population,
        "attached_augmentation": dot_role_report["attached_augmentation"],
        "written_staccato": dot_role_written,
        # ROADMAP 2.124: the doubled Contrabass copy's second staccato --
        # in the FILE, not in the population (the log counted the dot once).
        "written_staccato_on_a_doubled_copy": int(
            counters.get("dot_role_articulations_on_a_doubled_copy", 0)),
        "attached_staccato_before_hold_out": dot_role_report[
            "written_staccato"],
        # ROADMAP 2.131: how many of those are staccatissimo (a subset of the
        # line above, informational, not in the equality).
        "attached_staccatissimo_before_hold_out": dot_role_report.get(
            "written_staccatissimo", 0),
        "not_placed": report["dot_role_not_placed_total"],
        "balanced": dot_role_population == (
            dot_role_report["attached_augmentation"] + dot_role_written
            + report["dot_role_not_placed_total"]),
    }
    # ⚠️ THE FERMATA BALANCE IS A PARTITION AND DELIBERATELY NOT AN EQUALITY,
    # which is the one place it differs from the articulation control above. A
    # fermata is HOISTED to its chord's first note, so two marks decided onto
    # two members of one chord write ONE `<fermata>` -- `written + not_written`
    # is then legitimately SHORT of `marks_in_log`, and an equality control
    # would report an instrument defect for correct behaviour. What is
    # asserted instead is that nothing goes missing UNACCOUNTED: every mark is
    # written, counted as not-written, or absorbed into an element another mark
    # on the same event already wrote.
    # ⚠️ PER HEAD, so this IS an equality -- unlike the fermata control one
    # paragraph down, where the hoist collapses several marks into one element.
    # ⚠️ ROADMAP 2.8: the marks a held-out bar would have written reach
    # this family's own bucket, or its balance control goes False for
    # correct behaviour. See `_held_bar_marks`.
    if held_marks.get("ornaments"):
        ornaments_dropped = collections.Counter(ornaments_dropped)
        ornaments_dropped[_BAR_SUM_REFUSAL] += held_marks["ornaments"]
    report["ornaments_not_written"] = dict(ornaments_dropped)
    report["ornaments_not_written_total"] = sum(ornaments_dropped.values())
    orn_marks = len(rec.obs_of(Q.ORNAMENT_MARK))
    report["ornament_balance"] = {
        "marks_in_log": orn_marks,
        "written": int(counters.get("ornaments", 0)),
        "not_written": report["ornaments_not_written_total"],
        "balanced": orn_marks == (int(counters.get("ornaments", 0))
                                  + report["ornaments_not_written_total"]),
    }
    # ROADMAP 2.458: the tremolos bound from the page's slashes -- an equality like the ornaments': every bound note's tremolo is written, held in a
    # held-out bar, or its head never reached a cell.
    slash_tremolos = provenance.get("slash_tremolos") or {}
    if slash_tremolos:
        _st_written = int(counters.get("slash_tremolos", 0))
        _st_held = int(held_marks.get("slash_tremolos", 0)) if held_marks else 0
        report["slash_tremolo_balance"] = dict(slash_tremolos, written=_st_written, held_in_a_bar=_st_held,
                                               balanced=int(slash_tremolos.get("bound", 0)) == _st_written + _st_held
                                               + int(slash_tremolos.get("head_not_written", 0))
                                               + int(slash_tremolos.get("same_head_as_another_stem", 0)))
    # ⚠️ THE WEDGE CONTROL IS A PARTITION OF THE HAIRPIN ROWS, NOT AN
    # EQUALITY OF WRITTEN-PLUS-DROPPED, and the difference is the ABSTENTIONS.
    # Unlike an ornament, most of this family never reaches `_place_wedges` at
    # all: `adjudicate_wedge_anchor` abstains `no_anchor` on a staff whose
    # notes the detector missed and `no_page_frame` on the detector's own
    # box-less row. Those are decisions, not export drops, and folding them
    # into `not_written` would report a reading limit as an exporter gap --
    # the exact confusion `coverage()`'s two headlines exist to keep apart.
    wedge_rows = len(rec.obs_of(Q.WEDGE_BOX))
    w_decided = len([v for v in rec.verdicts_of(Q.WEDGE_ANCHOR)
                     if v["outcome"] == "decided"])
    # ⚠️ ROADMAP 2.8: the marks a held-out bar would have written reach
    # this family's own bucket, or its balance control goes False for
    # correct behaviour. See `_held_bar_marks`.
    if held_marks.get("wedges"):
        wedges_dropped = collections.Counter(wedges_dropped)
        wedges_dropped[_BAR_SUM_REFUSAL] += held_marks["wedges"]
    report["wedges_not_written"] = dict(wedges_dropped)
    report["wedges_not_written_total"] = sum(wedges_dropped.values())
    # ROADMAP 2.223: a hairpin whose anchor ABSTAINED is still a read mark -- named here by its reason (`tip_unbound`,
    # `inside_a_word`, `not_between_staves`, ...), so an unbound hairpin is counted, never silent.
    report["wedges_unbound"] = dict(collections.Counter(
        str(v.get("reason")) for v in rec.verdicts_of(Q.WEDGE_ANCHOR) if v["outcome"] != "decided"))
    report["wedge_balance"] = {
        "rows_in_log": wedge_rows,
        "decided": w_decided,
        "abstained": wedge_rows - w_decided,
        "written": int(counters.get("wedges", 0)),
        "not_written": report["wedges_not_written_total"],
        # ⚠️⚠️ AN EQUALITY, AND IT WAS A `<=` FOR ONE AFTERNOON. Written as an
        # inequality with a named `absorbed_by_a_shared_event` residue, it
        # reported `balanced: True` while TEN decided hairpins on the Brahms
        # record were accounted for NOWHERE — a per-part head index made "not
        # in this part" and "never written" indistinguishable, so a hairpin
        # with both ends unwritten was skipped by every part and counted by
        # none. **The `<=` is what let it pass.** The fermata control needs an
        # inequality because its hoist genuinely collapses several marks into
        # one element; nothing collapses here, one hairpin is one decision, so
        # every decided hairpin is written or counted and the control says so.
        # The wider lesson is this file's own: the cheapest way to make a
        # control unable to fail is to widen it while teaching it about a
        # legitimate-sounding exception.
        "balanced": (int(counters.get("wedges", 0))
                     + report["wedges_not_written_total"]) == w_decided,
    }
    # ⚠️⚠️ THE DIRECTION CONTROL IS AN EXACT EQUALITY AND ITS RESIDUE HAS A
    # NAME. The session before last warned in writing that a `<=` balance
    # cannot fail; the session after it read that warning and still shipped a
    # `<=`, which reported `balanced: True` while ten decided hairpins were
    # counted by nobody. So this is `==`, and the gap between the words a
    # verdict DECIDED and the words the FILE holds is a counted bucket rather
    # than slack in an inequality.
    #
    # ⚠️ The only way a decided word can fail to be written is that its cell
    # is not in the export at all -- its staff belongs to no part, or its
    # index is past the run's `n_measures`. That is a PART-JOIN fact, not a
    # direction fact, and naming it here is what stops it being read as one.
    d_decided = 0
    for v in rec.verdicts_of(Q.DIRECTION):
        if v["outcome"] != "decided":
            continue
        d_decided += len(v["value"] or ())
    d_placed = 0
    for _part in parts:
        for _run in _part:
            for _cell in _run.cells.values():
                d_placed += sum(1 for _x, _kind, _t in _cell.directions
                                if _kind == "words")
    d_written = int(counters.get("direction_words", 0))
    report["direction_words_not_written"] = {
        # ⚠️ TWO DIFFERENT LOSSES, REPORTED APART, because the repairs differ.
        # The first is a verdict whose cell no part carries; the second would
        # be a word placed on a cell the renderer never emitted.
        "cell_not_in_any_part": d_decided - d_placed,
        "placed_but_not_rendered": d_placed - d_written,
    }
    report["direction_words_not_written_total"] = d_decided - d_written
    # ROADMAP 2.67b: words the reader READ and ADJUDICATE held back because
    # their kind is never printed there (`pizz.` under a horn, `Allegro` under
    # the oboe). They are not in any decided value, so they sit outside the
    # balance above; they are counted here as UNREAD, by reason, never lost.
    held_by_reason: Dict[str, int] = {}
    for v in rec.verdicts_of(Q.DIRECTION):
        for w in (v.get("detail") or {}).get("held_back") or ():
            r = str(w.get("held_reason"))
            held_by_reason[r] = held_by_reason.get(r, 0) + 1
    report["direction_words_held_back"] = {
        "total": sum(held_by_reason.values()),
        "by_reason": dict(sorted(held_by_reason.items())),
    }
    report["direction_balance"] = {
        "words_decided": d_decided,
        "placed": d_placed,
        "written": d_written,
        "not_written": report["direction_words_not_written_total"],
        # ⚠️ A KNOWN EQUIVALENT MUTANT, named rather than chased: as written,
        # `written + not_written` is `d_decided` by construction, so `==` and
        # `<=` agree on every input this code can produce today. The `==` is
        # the guard against a future emission path that drops a word silently
        # -- exactly what the `<=` failed to catch for the wedges -- and the
        # two RESIDUE buckets above are what actually go red, because they are
        # differences rather than a sum.
        "balanced": (d_written + report["direction_words_not_written_total"]
                     == d_decided),
    }
    fermata_marks = len(rec.obs_of(Q.FERMATA_MARK))
    # ⚠️ ROADMAP 2.8: the marks a held-out bar would have written reach
    # this family's own bucket, or its balance control goes False for
    # correct behaviour. See `_held_bar_marks`.
    if held_marks.get("fermatas"):
        fermatas_dropped = collections.Counter(fermatas_dropped)
        fermatas_dropped[_BAR_SUM_REFUSAL] += held_marks["fermatas"]
    report["fermatas_not_written"] = dict(fermatas_dropped)
    report["fermatas_not_written_total"] = sum(fermatas_dropped.values())
    f_written = int(counters.get("fermatas", 0))
    f_dup = int(counters.get("fermatas_duplicated_across_voices", 0))
    f_elements = f_written - f_dup        # ...one per MARK, not per element
    report["fermata_balance"] = {
        "marks_in_log": fermata_marks,
        "written": f_written,
        "duplicated_across_voices": f_dup,
        "not_written": report["fermatas_not_written_total"],
        "absorbed_by_a_shared_event": (
            fermata_marks - f_elements - report["fermatas_not_written_total"]),
        "balanced": (f_elements + report["fermatas_not_written_total"]
                     <= fermata_marks),
    }
    # ⚠️⚠️ THE ACCOUNTING CONTROL, AND IT IS READ. Every notehead the log
    # holds is either written or counted as not-written; the two must sum to
    # the `notehead_class` rows exactly. An unbalanced export is an
    # INSTRUMENT DEFECT and nothing downstream may quote a figure from it.
    #
    # This is the lesson of `symbol_ledger.coverage_check`, which computed
    # exactly this control, wrote it into its summary, reported
    # `balanced=False` on 9 of 20 rows and WAS READ BY NOTHING for as long as
    # it existed. So `to_musicxml` raises rather than returning an unbalanced
    # report: a control nobody consults is not a control.
    events_in_log = (len(rec.obs_of(Q.NOTEHEAD_CLASS)) + len(rec.obs_of(Q.REST)))
    # ⚠️ ROADMAP 2.99: a rest read off unboxed ink is placed in a bar and is
    # written or counted with the bar it stands in, like any event -- but no
    # detector row announced it, so it joins the left-hand side by name. The
    # equality stays an equality.
    unboxed_placed = int(report["part_join"].get("unboxed_rests_placed", 0))
    # ROADMAP 2.600: the other player's whole rest the bar gave no voice of its own was taken back out of the bar
    # (`_size_rest_alone_in_its_voice`) -- placed, then un-placed, so it leaves the left-hand side by name
    unboxed_placed -= int(counters.get("other_players_whole_rests_not_given_a_voice", 0))
    # ⚠️ A REST IN A TWO-VOICE BAR IS WRITTEN ONCE PER VOICE, and subtracting
    # the duplicate is what keeps this an EQUALITY rather than an inequality
    # that can no longer fail. The convention is the engraving's — each voice
    # needs its own bar to sum — and `Q.VOICES` names it in
    # `rests_in_every_voice` rather than leaving the exporter to discover it.
    duplicated = int(counters.get("rests_duplicated_across_voices", 0))
    # ⚠️⚠️ ROADMAP 2.1b. A note or rest the log counted ONCE is written
    # TWICE onto a condensed staff's doubled Contrabass copy
    # (`_condensed_double`) — subtracted here for exactly the reason
    # `duplicated` is: the equality must stay an equality, never widen to
    # `<=`, and the residue must be NAMED rather than absorbed. See
    # `docs/DECISIONS.md` 2026-09-22 and CLAUDE.md's own rule that a note
    # written twice needs a named bucket, not a weaker control.
    doubled_to_condensed = int(
        counters.get("notes_doubled_to_condensed_slot", 0))
    unison_second = int(counters.get("notes_unison_second_voice", 0))
    written = (int(counters["notes"]) + int(counters["rests"])
               + int(counters["measure_rests_read"]) - duplicated
               - doubled_to_condensed - unison_second)
    report["balance"] = {
        # ⚠️ RESTS ARE IN THE CONTROL NOW. They were outside it while they had
        # no quantity, which is exactly how 838 glyphs stayed invisible: a
        # balance that does not count a family cannot be unbalanced by losing
        # one.
        "events_in_log": events_in_log,
        "unboxed_rests_placed": unboxed_placed,
        "noteheads_in_log": len(rec.obs_of(Q.NOTEHEAD_CLASS)),
        "rests_in_log": len(rec.obs_of(Q.REST)),
        "events_written": written,
        "rests_duplicated_across_voices": duplicated,
        "notes_doubled_to_condensed_slot": doubled_to_condensed,
        "notes_unison_second_voice": unison_second,
        "events_not_written": report["notes_not_written_total"],
        # ROADMAP 2.58: heads written on the staff that OWNS them, counted
        # once as written -- informational, the equality is unchanged.
        "relocated_heads_written": int(
            report["part_join"].get("relocated_at_export", 0)),
        "balanced": (events_in_log + unboxed_placed
                     == written + report["notes_not_written_total"]),
    }
    if not report["balance"]["balanced"]:
        raise Unbalanced(
            f"{events_in_log} noteheads+rests in the log (+{unboxed_placed} "
            f"read off unboxed ink), {written} written "
            f"and {report['notes_not_written_total']} accounted as dropped — "
            f"the difference went nowhere. {report['notes_not_written']}")
    # ROADMAP 2.286: REPORT ONLY -- reads lists and counters this function
    # already built; the file above is not touched.
    report["conservation"] = _conservation_report(
        report, counters, red_bars, held_bars, partial_bars)
    # ROADMAP 2.464: REPORT ONLY -- every unread / red / partial bar with the reason it was first lost; reads the three lists above
    report["red_bar_reasons"] = _RBR.classify(rec, report, rec.__dict__.get("_place_refused") or {})
    return xml, report


def _conservation_report(report: Dict[str, Any], counters: Dict[str, int],
                         red_bars: Sequence[Dict[str, Any]],
                         held_bars: Sequence[Dict[str, Any]],
                         partial_bars: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """ROADMAP 2.286: where every head/rest the log read went, with the three
    bar-level places (red bar, partial-bar gap, held bar) each LOCATABLE as
    (page, system, staff, cell). Report-only: nothing here changes what is
    written, and nothing is guessed -- a place list that does not add up to
    its counter is reported as `located: False`, never repaired.

    A head inside a RED bar is counted WRITTEN by the balance (the bar writes
    every event it read, drawn red); it gets its own line here so it can be
    found. Gap and held rows are counted NOT-written under their own reasons
    already; they are listed here by bar."""
    def _ids(b: Dict[str, Any]) -> Dict[str, Any]:
        return {"page": b.get("page"), "system": b.get("system"),
                "staff": b.get("staff"), "cell": b.get("cell"),
                "measure": b.get("measure"), "part": b.get("part")}
    red_places = [{**_ids(b), "rows": b["noteheads_and_rests"],
                   "read": b["read"], "guessed": b["guessed"],
                   "glyphs": [r.get("glyph") for r in b.get("rows") or ()]}
                  for b in red_bars]
    gap_places = [{**_ids(b), "rows": b["rows_in_gap"]}
                  for b in partial_bars
                  if b.get("status") == "partial" and b.get("rows_in_gap")]
    held_places = [{**_ids(b), "rows": b["noteheads_and_rests"]}
                   for b in held_bars]
    n_red = int(counters.get("notes_written_in_red_bars", 0))
    n_gap = int(counters.get("notes_in_partial_gaps", 0))
    n_held = int(counters.get("notes_held_out_sum", 0))
    bal = report["balance"]
    g = report.get("guessed") or {}
    return {
        "read_by_adjudicate": bal["events_in_log"] + bal["unboxed_rests_placed"],
        "written": bal["events_written"],
        "written_guessed": int(g.get("notes", 0)) + int(g.get("rests", 0)),
        "in_red_bars": {"rows": n_red, "counted_as": "written",
                        "guessed": sum(p["guessed"] for p in red_places),
                        "places": red_places},
        "in_partial_gaps": {"rows": n_gap, "counted_as": "not written",
                            "places": gap_places},
        "in_held_bars": {"rows": n_held, "counted_as": "not written",
                         "places": held_places},
        "located": (sum(p["rows"] for p in red_places) == n_red
                    and sum(p["rows"] for p in gap_places) == n_gap
                    and sum(p["rows"] for p in held_places) == n_held),
        "not_written": dict(report["notes_not_written"]),
        "not_written_total": report["notes_not_written_total"],
    }


def _default_name(part: Sequence[StaffRun]) -> str:
    """⚠️ A COORDINATE, NOT A GUESS. A staff whose instrument abstained keeps
    the old coordinate form rather than being named from its position — the
    same rule `contextual` follows, and the reason `--no-contextual` output is
    unchanged."""
    r = part[0]
    return f"Staff p{r.page}-s{r.system}-{r.staff}"


# ─────────────────────────────────────────────────────────────────────────────
# The coverage record
# ─────────────────────────────────────────────────────────────────────────────

#: MusicXML family -> the staged quantity it would come from, and the detector
#: classes that would feed it.
#:
#: ⚠️ THIS TABLE IS THE ONE HAND-WRITTEN THING IN THIS MODULE, and it has to
#: be: no derivation maps a SMuFL class name onto a MusicXML element. Every
#: other column of the report — whether the quantity exists, whether its
#: decision is a stub, whether its input is gathered, how many rows the run
#: holds — is read out of the registry and the record.
#: ⚠️ The third slot is the EXPORTER'S OWN COUNTER for the family, where one
#: exists. A family's quantity says what must be DECIDED; only the counter
#: says what reached the FILE, and for a measurement-shaped quantity like
#: `Q.REST` -- which is observed, never adjudicated, its value settled by
#: `duration` -- there is no decided verdict to count and the record alone
#: would report a family that came out fine as `abstained`.
FAMILIES: Dict[str, Tuple[Optional[str], Tuple[str, ...], Tuple[str, ...]]] = {
    "note": (Q.PITCH, ("notehead",), ("notes",)),
    "rest": (Q.REST, ("rest",), ("rests", "measure_rests_read")),
    "slur": (Q.ARC_KIND, ("slur",), ("slurs",)),
    "tie": (Q.ARC_KIND, ("tie",), ("ties",)),
    "articulation": (Q.ARTICULATION_OWNER, ("artic",), ("articulations",)),
    # ⚠️⚠️ ROADMAP 2.125. `Q.AUG_DOT` is its OWN population and `adjudicate_
    # dot_role` is its meaning: `gather_glyph_families` files no `articStaccato*`
    # box into `Q.ARTICULATION_MARK`, so while the `artic` prefix above claimed
    # them the articulation family counted 2,838 Brahms / 447 Litolff boxes
    # it was never asked about, and the 2.118 report read them as "kept, no
    # verdict". LONGEST PREFIX WINS (`_claims`), so these three beat `artic`.
    # `augmentationDot` is claimed here too -- it IS a `Q.DOT_ROLE` subject --
    # so `ink_rows` equals `dot_role_balance.population`. The counter is the
    # staccato ELEMENT; an augmentation dot reaches the file inside a note's
    # duration (`dot_role_balance.attached_augmentation`), not as an element.
    "dot": (Q.DOT_ROLE, ("augmentationDot", "articStaccato",
                         "articulationStaccato"), ("dot_role_articulations",)),
    # ⚠️⚠️ PROMOTED TO A FAMILY ON 2026-09-23 (ROADMAP 2.7), AND THE OLD
    # OBJECTION TO PROMOTING IT IS WHAT CHANGED. `coverage()` used to say the
    # accidental could not be a family row because "its quantity is an
    # EVALUATE consequence rather than a reading" -- true of `Q.ACCIDENTAL`
    # and no longer true of this family, whose quantity is
    # `Q.ACCIDENTAL_OWNER`: an ADJUDICATE decision over a gathered position,
    # with its own abstentions, exactly like `Q.ARTICULATION_OWNER` above it.
    # ⚠️ The prefix is `accidental` and NOT `key`: `keyFlat`/`keySharp`/
    # `keyNatural` are the signature's own glyphs and the `key` family claims
    # them, which `_claims`' longest-prefix rule resolves without an
    # exclusion. ⚠️ Its counter is the RENDER's, so a glyph decided onto a
    # head the exporter then dropped shows as decided-and-unwritten rather
    # than as a success.
    "accidental": (Q.ACCIDENTAL_OWNER, ("accidental",),
                   ("accidentals_printed",)),
    "dynamic": (Q.DYNAMIC, ("dynamic",), ("dynamics",)),
    "wedge": (Q.WEDGE_ANCHOR, ("dynamicCrescendoHairpin",
                               "dynamicDiminuendoHairpin"), ("wedges",)),
    # ⚠️ NO DETECTOR PREFIX, AND THAT IS CORRECT RATHER THAN AN OMISSION: a
    # direction word is not in the 208-class space at all. `textDynamic` is the
    # class that would have supplied one and it is the class Phase 3.4's
    # expansion collapsed on, so the words are read by OCR over the ink the
    # detections are SUBTRACTED from. `detector_glyphs` is therefore 0 by
    # construction and `cv_glyphs` -- derived from `subjects_from` -- is where
    # this family's reach is reported.
    "direction": (Q.DIRECTION, (), ("direction_words",)),
    "ornament": (Q.ORNAMENT_OWNER, ("ornament", "tremolo"), ("ornaments",)),
    "fermata": (Q.FERMATA_OWNER, ("fermata",), ("fermatas",)),
    "clef": (Q.CLEF, ("clef",), ()),
    "key": (Q.KEY_SIGNATURE, ("key",), ()),
    "time": (Q.METER, ("timeSig",), ()),
    "tuplet": (Q.TUPLET_RATIO, ("tuplet", "fingering3"), ()),
}


#: Every abstention reason `accidental_owner` can emit -> its census key. ⚠️ Pinned against the producer's declared vocabulary
#: (`adjudicate.REGISTRY[Q.ACCIDENTAL_OWNER].reasons`) by test_staged_accidental_census_reasons: a reason added there and not here
#: fails that test, and shows as `unaccounted` > 0 on a real record rather than vanishing.
_ACCIDENTAL_CENSUS_BY_REASON: Dict[str, str] = {
    "ambiguous_height": "abstained_ambiguous",
    **{r: r for r in ("no_candidate", "no_unit", "no_evidence", "refused_not_an_accidental", "is_a_key_signature_marker",
                      "head_belongs_to_a_nearer_staff", "owned_by_another_staff", "ownership_undecided",
                      "one_ink_absorbed", "on_a_rest", "owner_refused")},
}


def _stroke_owner_census(rec: "Record") -> Dict[str, Any]:
    """ROADMAP 2.205: `{"stroke_ownership": {...}}` summed over the cells' `Q.STROKE_OWNER` verdicts, or `{}` when none was filed (flag off),
    so a flag-off report is unchanged. A PARTITION: `strokes` = the record's `Q.STROKE` rows in the cells that have a verdict; `unclaimed`
    + `decided` + `merged` + `refused_claims` + `contested` + `unaccounted` = `strokes`, and `unaccounted` must be 0."""
    vs = [v for v in rec.verdicts_of(Q.STROKE_OWNER) if isinstance(v.get("value"), dict)]
    if not vs:
        return {}
    from .stroke_owner import STATES
    out: Dict[str, Any] = {k: 0 for k in STATES}
    fam: Dict[str, int] = {}
    boxes: Dict[str, int] = {}
    cells = set()
    for v in vs:
        cells.add(str(v.get("subject")))
        d = v.get("detail") or {}
        for k, n in (d.get("census") or {}).items():
            if k.startswith("family:"):
                fam[k[7:]] = fam.get(k[7:], 0) + int(n)
            elif k in out:
                out[k] += int(n)
        for _key, b in (d.get("boxes") or {}).items():
            boxes[str(b[0])] = boxes.get(str(b[0]), 0) + 1
    strokes = 0
    for r in rec.obs_of(Q.STROKE):
        sub = str(r.get("subject") or "")
        if sub.startswith("glyph/") and "cell/" + sub[len("glyph/"):].rsplit("/", 1)[0] in cells:
            strokes += 1
    out["strokes"] = strokes
    out["unaccounted"] = strokes - sum(out[k] for k in STATES)
    out["owned_by_family"] = dict(sorted(fam.items()))
    out["boxes_owning_none_of_their_ink"] = dict(sorted(boxes.items()))
    out["cells"] = len(cells)
    return {"stroke_ownership": out}


def _accidental_census(rec: "Record", detected: Dict[str, int],
                       written: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """What became of every PRINTED accidental glyph — ROADMAP 2.7.

    ⚠️⚠️ A PARTITION, AND ITS OWN ARITHMETIC IS THE CONTROL. `gathered` is
    split with no remainder into `owner_decided`, `abstained_ambiguous`, `on_a_rest` (2.192), the 2.186 reasons,
    `no_candidate`, `no_unit`, `no_evidence`,
    `refused_not_an_accidental`, `is_a_key_signature_marker` and
    `head_belongs_to_a_nearer_staff` (2.7b); and the HEADS the decided owners name are
    split into `heads_contradicted` + `applied` + `unowned`
    (`heads_balanced`). `unaccounted` is
    what is left and a reader that finds it non-zero has found a branch
    nobody declared. It is the `status_census` discipline applied to one
    family, and for the same reason: a headline coverage number cannot be
    unpicked afterwards.

    ⚠️ `unowned` IS NOT AN ABSTENTION. It is a glyph the adjudicator DECIDED
    and the file never received -- the head was dropped by `_place_notes`
    (held out, no pitch, owned by another staff), or its note carried no
    pitch for the consequence to alter. Reported apart because the repair
    differs: an abstention needs a better reading, an `unowned` needs the
    note it was hung on to survive.

    ⚠️ `printed_glyphs_detected` COUNTS `accidental*` AND NOT `key*`. The
    key signature's own glyphs are `keyFlat` / `keySharp` / `keyNatural` and
    belong to `Q.KEY_SIGNATURE`; folding them in here would inflate the
    denominator by a third (527 of 2,058 on the Litolff movement) with ink
    this family is right not to own.
    """
    owners = rec.verdicts_of(Q.ACCIDENTAL_OWNER)
    by_reason: Dict[str, int] = {}
    alterations_by_head: Dict[str, set] = {}
    for v in owners:
        if v.get("outcome") == "decided":
            by_reason["decided"] = by_reason.get("decided", 0) + 1
            if isinstance(v.get("value"), str):
                alterations_by_head.setdefault(v["value"], set()).add(
                    (v.get("detail") or {}).get("alteration"))
        else:
            r = str(v.get("reason") or "unstated")
            by_reason[r] = by_reason.get(r, 0) + 1
    # ⚠️ THE SECOND PARTITION IS OVER HEADS, NOT GLYPHS. Two glyphs can own
    # one head (a duplicate detection agreeing, or a contradiction), and the
    # file writes at most one `<accidental>` per note -- so `applied` (a
    # render count of notes) is comparable with HEADS owned, never with
    # owners decided. `apply_printed_accidental` writes nothing on a head
    # whose owners disagree.
    heads_owned = len(alterations_by_head)
    heads_contradicted = sum(1 for alts in alterations_by_head.values()
                             if len(alts) > 1)

    # ⚠️ THE FILE'S OWN FIGURE, taken from the render counter and not from the
    # verdicts: a glyph decided onto a head the exporter then dropped is
    # decided and not written, and this project has already reported 55 slurs
    # into a file holding 23 by counting at the wrong end.
    applied = int((written or {}).get("accidentals_printed", 0))
    doubled_copies = int(
        (written or {}).get("accidentals_printed_on_a_doubled_copy", 0))
    gathered = len(rec.obs_of(Q.ACCIDENTAL_STAFF_POSITION))
    decided = by_reason.get("decided", 0)
    census = {
        "printed_glyphs_detected": sum(
            n for cls, n in detected.items()
            if cls.lower().startswith("accidental")),
        "key_signature_glyphs_detected_and_owned_elsewhere": sum(
            n for cls, n in detected.items() if cls.lower().startswith("key")),
        "gathered": gathered,
        "owner_decided": decided,
        "applied": applied,
        "abstained_ambiguous": by_reason.get("ambiguous_height", 0),
        "no_candidate": by_reason.get("no_candidate", 0),
        "no_unit": by_reason.get("no_unit", 0),
        "no_evidence": by_reason.get("no_evidence", 0),
        # ⚠️ ROADMAP 3.4g, merged before 2.7 landed: a box
        # `accidental_is_not_an_accidental` refused (a human's *nothing* or
        # *another staff*) owns no head, by name and not as a geometry miss.
        "refused_not_an_accidental": by_reason.get(
            "refused_not_an_accidental", 0),
        # ⚠️ ROADMAP 2.7b: a header box the key signature's marker run
        # already counted (never an in-bar accidental), and a glyph whose
        # head was refused `belongs_to_a_nearer_staff` (it follows its note
        # off this staff rather than onto the next head in the cell).
        "is_a_key_signature_marker": by_reason.get(
            "is_a_key_signature_marker", 0),
        "head_belongs_to_a_nearer_staff": by_reason.get(
            "head_belongs_to_a_nearer_staff", 0),
        # ROADMAP 2.186 (flag `OMR_ONE_INK_ONE_MARK`): the glyph's own `glyph_owner` names another staff (the copy in the wrong cell, dropped)
        # or the contest did not decide (abstained and counted). Zero with the flag OFF.
        "owned_by_another_staff": by_reason.get("owned_by_another_staff", 0),
        "ownership_undecided": by_reason.get("ownership_undecided", 0),
        "one_ink_absorbed": by_reason.get("one_ink_absorbed", 0),
        # ROADMAP 2.192: an abstained glyph refused as standing on a REST (the ink is the rest's, not an accidental): counted, not lost.
        "on_a_rest": by_reason.get("on_a_rest", 0),
        # ROADMAP 2.238 (`OMR_OWNER_SHAPE`): the reworked stroke owner vetoed the glyph's ink (not applied, counted). Zero with the flag OFF.
        "owner_refused": by_reason.get("owner_refused", 0),
        "heads_owned": heads_owned,
        "heads_contradicted": heads_contradicted,
        "owners_sharing_a_head": decided - heads_owned,
        # decided onto a head that was not contradicted and still did not
        # reach the file: the head was refused, its bar held out (2.8), or it
        # had no pitch for the consequence to alter.
        # ⚠️ `applied` is ELEMENTS IN THE FILE; a condensed staff's doubled
        # copy (2.1b) writes one head's glyph twice, so the head partition
        # subtracts those copies rather than counting a head twice.
        "applied_on_a_doubled_copy": doubled_copies,
        "unowned": heads_owned - heads_contradicted
        - (applied - doubled_copies),
        "carried_in_bar": sum(
            1 for v in rec.verdicts_of(Q.ACCIDENTAL)
            if v.get("reason") == "carried_in_bar"),
        "pitches_altered_by_the_key": int(
            (written or {}).get("pitches_altered_by_the_key", 0)),
        # ⚠️ KEPT UNDER ITS OLD NAME AND STILL DERIVED. It was the abstention's
        # size; it is now the reading's, and the expression did not have to
        # change -- which is the whole argument for having derived it.
        "printed_glyphs_read_into_a_verdict": sum(
            1 for v in rec.verdicts_of(Q.ACCIDENTAL)
            if v.get("decider") != "respell_accidental"),
    }
    # ⚠️ `unowned` is a REMAINDER and a negative one is a branch nobody
    # declared (a note written with a printed glyph no decided owner names),
    # so it is surfaced rather than clamped to zero the way the first draft
    # did (`max(0, decided - applied)`), which could hide exactly that.
    census["heads_balanced"] = census["unowned"] >= 0
    census["unaccounted"] = gathered - sum(
        census[k] for k in ("owner_decided",) + tuple(
            _ACCIDENTAL_CENSUS_BY_REASON.values()))
    return census


#: Detected classes that are NOT a notation family of their own, with the
#: reason. ⚠️ A DENY-LIST, NOT AN ALLOW-LIST, and the direction is the point:
#: the default for a class nobody has thought about is *reported*, not
#: *silently unchecked*. `export_coverage` learned this the hard way -- its
#: hand-written `VISIBLE` allow-list was blind to fifteen elements including
#: the tenth export gap -- so the same inversion is used here.
NOT_NOTATION: Dict[str, str] = {
    "notehead": "the note itself; counted as the `note` family",
    "rest": "counted as the `rest` family",
    "beam": "consumed by `duration` as a beam stroke",
    "stem": "CV-only; `Q.STEM` is gathered and no exporter writes a stem",
    "staff": "the staff lines: page geometry, not a symbol",
    "ledgerLine": "consumed by `glyph_owner`'s ladder arbitration",
    "brace": "grouping; `group_symbol` decides the symbol",
    "bracket": "as brace",
    "flag": "consumed by `duration`: a flag says what a beam says for an "
            "unbeamed note (`Q.FLAG`)",
    # ⚠️⚠️ THIS ENTRY READ "consumed into `pitch` and `accidental`" UNTIL
    # 2026-09-21 AND BOTH HALVES WERE FALSE. `restate_pitch` derives the pitch
    # from POSITION + CLEF and never looks at an accidental glyph; and
    # `Q.ACCIDENTAL`'s only producer is `respell_accidental`, which reads the
    # KEY SIGNATURE -- so no detected accidental reaches either. The tree said
    # so in the other direction all along:
    # `gather_coverage.FAMILY_Q_IS_ELSEWHERE["accidental"]` states that the
    # in-bar accidental "is still filed only as an anonymous `Q.GLYPH_BOX`",
    # and the two documents contradicted each other for as long as both
    # existed. 256 such glyphs on Litolff pp.1-4 reach nothing.
    # ⚠️ AND THIS ENTRY CHANGED AGAIN ON 2026-09-23 (ROADMAP 2.7), in the
    # other direction: the printed glyph now HAS a gather quantity
    # (`Q.ACCIDENTAL_STAFF_POSITION`), an adjudicator (`accidental_owner`), an
    # EVALUATE consequence (`apply_printed_accidental`) and an element in the
    # file. It stays on `NOT_NOTATION` rather than becoming a family row
    # because its value still reaches the file as an attribute OF A NOTE --
    # `<accidental>` inside `<note>` -- and not as an element of its own, so
    # no per-family counter can see it. `accidental_reading` in `coverage()`
    # remains the place it is counted, and is now a census rather than an
    # abstention.
    "accidental": "counted as the `accidental` family: the PRINTED glyph is "
                  "read as `Q.ACCIDENTAL_STAFF_POSITION`, owned by "
                  "`accidental_owner` and applied by "
                  "`apply_printed_accidental`, reaching the file as "
                  "`<accidental>` on its note; the SOUNDING alteration "
                  "reaches `<alter>` via `Q.ACCIDENTAL` from either that "
                  "glyph or the key. `key*` classes belong to the key "
                  "signature and are claimed by the `key` family.",
    "key": "consumed by `key_signature`",
    "clef": "counted as the `clef` family",
    "timeSig": "counted as the `time` family",
    "tuplet": "counted as the `tuplet` family",
    "fingering": "a performance marking, not a notation family we export",
    "repeatDot": "the detector's `repeatDot` boxes are not read: repeat "
                 "barlines come from the CV dot reader (`Q.REPEAT_DOTS` -> "
                 "`Q.REPEAT_BARLINE`, ROADMAP 2.85), written as `<barline>` "
                 "`<repeat>`",
    "barline": "structure; `measure_partition` decides the bars",
}


#: Families whose value reaches the file inside `<attributes>` rather than as
#: an element of their own, so no per-family counter can see them.
_IN_ATTRIBUTES = frozenset({"clef", "key", "time", "tuplet"})


#: Every status `coverage()` can assign. ⚠️ A CLOSED SET, asserted: a status
#: not listed here lands in the census's `unaccounted` bucket, which a test
#: requires to be empty. That is what stops a future status from being
#: invented and quietly belonging to no headline.
_STATUSES = ("emitted", "decided_but_unwritten", "decided_uncounted",
             "abstained", "stub", "starved", "NO_QUANTITY")


def _inferred_clefs(rec: Record) -> List[Dict[str, Any]]:
    """Every staff whose CLEF this file wrote from an INFERENCE, named.

    ⚠️⚠️ NAMED PER STAFF, NEVER COUNTED. Roadmap 2.10's gate is *"every
    inferred clef named by staff in the census"*, and a count is precisely
    what would not serve it: Sean adjudicates these against the print one
    header at a time, and *which staff* is the whole question. `status_census`
    cannot see this at all -- it partitions FAMILIES, and a `note` family
    emitting 7,878 notes document-wide is unmoved by one staff's clef
    (`benchmarks/omr-notehead-funnel-2026-09/FINDINGS.md` §caveat 5).

    ⚠️ DERIVED FROM THE DECIDER, not from a flag some writer sets. A verdict
    INFER wrote carries `decider="infer:..."` -- `infer.is_inferred` is the
    one definition, and this reads it rather than keeping a second one.
    """
    from .infer import is_inferred
    out: List[Dict[str, Any]] = []
    for v in rec.verdicts_of(Q.CLEF):
        if v["outcome"] != "decided" or not is_inferred(v):
            continue
        d = v.get("detail") or {}
        out.append({
            "staff": v["subject"], "clef": v.get("value"),
            "reason": v.get("reason"),
            "instrument": d.get("instrument"),
            "slot": d.get("slot"),
            "tally": d.get("tally"),
            "n_independent_witnesses": d.get("n_independent_witnesses"),
            # ⚠️ The pitches this clef produced, so the line prices itself.
            # A staff whose clef was inferred and whose heads still have no
            # pitch is an inference that bought nothing, and that must not
            # look the same as one that bought 40 notes.
            "pitches_derived": sum(
                1 for p in rec.verdicts_of(Q.PITCH)
                if v["id"] in (p.get("basis") or ())),
        })
    return sorted(out, key=lambda r: r["staff"])


def _grand_staff_family_gap(rec: Record) -> Dict[str, Any]:
    """ROADMAP 2.27d. Pedal marks and octave brackets are OWNED
    (`Q.PEDAL_OWNER`/`Q.OTTAVA_OWNER`, `adjudicators/ownership.py`) but
    WRITTEN NOWHERE: no `<pedal>` or `<octave-shift>` emission exists on
    this path (or the legacy one) -- see both quantities' own docstrings
    in `record.py`. Counted BY NAME here, literally, rather than through
    the dynamic per-family loops the rest of this module uses (`FAMILIES`,
    `_family_refusals`'s `FAMILY_REFUSALS`) -- a quantity read only through
    a loop variable is invisible to `reach --check`'s static scan (measured
    on `arpeggiato_is_not_an_arpeggiato`, whose ONLY consumer is exactly
    such a loop and which `reach` still reports UNREAD), and a genuinely
    unconsumed decision is not what this pair is: it IS read, here, so the
    export gap it names is visible in the coverage report on the day a
    keyboard work enters the corpus, instead of invisible the way an
    un-adjudicated `Q.GLYPH_BOX` class would be.
    """
    # ⚠️ TWO LITERAL CALLS, NOT A LOOP OVER A LIST OF TWO -- see the
    # docstring above for why the literal argument is the point.
    pedal_verdicts = rec.verdicts_of(Q.PEDAL_OWNER)
    ottava_verdicts = rec.verdicts_of(Q.OTTAVA_OWNER)
    pedal_decided = sum(1 for v in pedal_verdicts if v["outcome"] == "decided")
    ottava_decided = sum(1 for v in ottava_verdicts if v["outcome"] == "decided")
    return {
        "pedal_owner": {"decided": pedal_decided,
                        "abstained": len(pedal_verdicts) - pedal_decided,
                        "written": 0},
        "ottava_owner": {"decided": ottava_decided,
                         "abstained": len(ottava_verdicts) - ottava_decided,
                         "written": 0},
    }


def _family_refusals(rec: Record) -> Dict[str, Any]:
    """Every per-family refusal, by family and reason — ROADMAP 3.4g.

    ⚠️⚠️ A PARTITION OVER EACH FAMILY'S OWN VERDICTS, not a filter: `refused`
    + `kept` + `abstained` must sum to `verdicts`, which is counted from the
    rows themselves, and `balanced` says whether it did. `status_census`'s
    own discipline, one question down — that census
    partitions notation FAMILIES by export status and structurally cannot see
    a per-glyph refusal, so it cannot answer *how many boxes did we decline to
    use, and why*.

    ⚠️ THE FAMILY LIST IS DERIVED FROM THE ADJUDICATORS, never typed here.
    `family_precision.FAMILY_REFUSALS` is built off the same table the
    decisions take their `reason` words from, so a family added there is
    counted here without anybody remembering a second list — the repair
    `_place_notes`' own `by_system` docstring records paying for.

    ⚠️ IT IS THE ONLY CONSUMER `arpeggiato` HAS, and that is stated rather
    than hidden: that family reaches no MusicXML element on any path
    (`gather_coverage.FAMILY_TO_Q` maps it to `None`), so a human's *nothing*
    on one buys a line in this block and nothing else. `accidental` HAD the
    same status until roadmap 2.7 landed (2026-09-27): its refusal is now also
    read by `adjudicate_accidental_owner`, so a refused glyph owns no head and
    writes no `<accidental>` — counted in `accidental_reading` as
    `refused_not_an_accidental`.
    """
    from .adjudicators.family_precision import FAMILY_REFUSALS

    out: Dict[str, Any] = {}
    for quantity in FAMILY_REFUSALS:
        refused: Dict[str, int] = collections.Counter()
        # ⚠️ ROADMAP 3.4g-3: THE ABSTENTIONS BY REASON. The ledger decision
        # now abstains for two different reasons -- no geometry at all, and
        # a rung with no BOXED head that the paper has not settled -- and
        # a bare count would read 79 of the second as 79 of the first.
        abstained_reasons: Dict[str, int] = collections.Counter()
        kept = abstained = verdicts = 0
        for v in rec.verdicts_of(quantity):
            verdicts += 1
            if v["outcome"] != "decided":
                abstained += 1
                abstained_reasons[str(v.get("reason", "?"))] += 1
            elif v["value"] is True:
                refused[str(v.get("reason", "?"))] += 1
            else:
                kept += 1
        n_refused = sum(refused.values())
        out[quantity] = {
            "refused": dict(refused), "refused_total": n_refused,
            "kept": kept, "abstained": abstained,
            "abstained_reasons": dict(abstained_reasons),
            "verdicts": verdicts,
            # ⚠️ A CHECK THAT CAN FAIL, not a restatement. The three buckets
            # are filled from the outcome and the value; `verdicts` is
            # counted from the rows themselves. They agree only if every
            # verdict landed in exactly one bucket — which is what would stop
            # being true the day a fourth outcome exists.
            "balanced": n_refused + kept + abstained == verdicts,
        }
    return out


def _census(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Every family row, filed under its status — a PARTITION, not a filter.

    ⚠️ The two headlines are selections and therefore cannot say where a
    family WENT. This can: the counts sum to the number of rows, so a family
    that leaves one bucket has to appear in another.
    """
    out: Dict[str, Any] = {s: [] for s in _STATUSES}
    out["unaccounted"] = []
    for r in rows:
        # ⚠️ EXACTLY ONE BUCKET PER ROW. The first draft of this used
        # `setdefault(status, unaccounted).append(...)` and THEN appended
        # again inside an `if status not in _STATUSES` guard, so an unknown
        # status was filed twice and `n_filed` over-counted -- a balance
        # check that lies is worse than none, which is this module's own
        # lesson about `symbol_ledger.coverage_check`.
        bucket = r["status"] if r["status"] in _STATUSES else "unaccounted"
        out[bucket].append(r["family"])
    out["n_families"] = len(rows)
    out["n_filed"] = sum(len(v) for v in out.values() if isinstance(v, list))
    out["balanced"] = out["n_filed"] == len(rows)
    return out


def _claims(family: str, cls: str) -> bool:
    """Does `family` claim this detector class — LONGEST PREFIX WINS.

    ⚠️⚠️ A PLAIN PREFIX TEST DOUBLE-COUNTS THE HAIRPINS, AND `gather.py`
    ALREADY SAYS WHY. `dynamicCrescendoHairpin` and
    `dynamicDiminuendoHairpin` carry a name starting with `dynamic`, so under
    a plain test they were counted by BOTH the `dynamic` family (prefix
    `dynamic`) and the `wedge` family (which names them exactly) — and where
    both were unrepresented the headline total charged the same ink twice.
    `gather_glyph_families` is routed by CLASS "never by the detector's
    `category`" for precisely this glyph, and the coverage table had the fault
    that finding exists to prevent, one module over.

    Longest prefix wins, so `wedge`'s 23-character exact name beats
    `dynamic`'s 7. Derived, so a future family that overlaps an existing one
    resolves the same way without a hand-written exclusion.
    """
    low = cls.lower()
    best, owner = 0, None
    for name, (_q, prefixes, _c) in FAMILIES.items():
        for pre in prefixes:
            pl = pre.lower()
            if low.startswith(pl) and len(pl) > best:
                best, owner = len(pl), name
    return owner == family


def _unclaimed(detected: Dict[str, int]) -> Dict[str, int]:
    """Detected classes that no family claims and no reason excuses.

    ⚠️ DERIVED, so it cannot go stale by my forgetting a class. Every family's
    prefixes claim what they claim; `NOT_NOTATION` excuses the rest with a
    written reason; and whatever is left is reported by name and count. A
    class nobody has decided about shows up here the first time the detector
    emits one.
    """
    claimed = tuple(p.lower() for _q, prefixes, _c in FAMILIES.values()
                    for p in prefixes)
    excused = tuple(k.lower() for k in NOT_NOTATION)
    out: Dict[str, int] = {}
    for cls, n in detected.items():
        low = cls.lower()
        if any(low.startswith(p) for p in claimed + excused):
            continue
        out[cls] = n
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


#: Readers whose rows the `Q.GLYPH_BOX` census ALREADY counts. ⚠️ Derived
#: from nothing and hand-written on purpose, and it is two names rather than
#: one: `gather_detections` files `Q.GLYPH_BOX` under `DETECTOR`, and the
#: header crop's rows under `DETECTOR_HEADER`. A row from either would be
#: double-counted if it were added again below.
_DETECTOR_READERS = frozenset({"detector", "detector_header"})


def _non_detector_ink(rec: "Record", quantity: Optional[str]) -> int:
    """Rows of this family's OWN ink that the detector never produced.

    ⚠️ DERIVED FROM THE REGISTRY, never a hand-written list of families. A
    decision's `subjects_from` names the quantity whose rows ARE its
    population -- that is what `subjects_from` means and why `arc_owner`
    stopped abstaining 2,728 times a page -- so the family's ink is exactly
    that quantity's observations. Counting the ones whose `reader` is not the
    detector adds each CV reading once and no detector reading twice.

    ⚠️ A FAMILY WITH NO `subjects_from` RETURNS ZERO, which is correct rather
    than defensive: its population is the detector's own glyphs, already
    counted. Returning "unknown" here and letting the caller guess would be
    the fallback converting *cannot tell* into a definite answer that this
    repo has now paid for three times in one day -- so the case that cannot
    be answered is the case that genuinely has nothing to add.
    """
    if quantity is None:
        return 0
    spec = A.REGISTRY.get(quantity)
    source = getattr(spec, "subjects_from", None) if spec is not None else None
    if not source:
        return 0
    return sum(1 for o in rec.obs_of(source)
               if str(o.get("reader")) not in _DETECTOR_READERS)


#: ROADMAP 2.603 r2: how many of the closest refusals below the likeness cut the census lists one by one (all are counted)
PAGE_OWN_HOLLOW_NEAR_MISSES_LISTED = 10


def _page_own_hollow_census(rec: "Record") -> Dict[str, Any]:
    """ROADMAP 2.603 (flag `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`): `{"page_own_hollow_heads": {...}}` -- the hollow heads read by their likeness to the
    page's own half-note heads and the finds refused, from the `page_own` detail of the `Q.GLYPH_BOX` rows and abstentions
    `gather.gather_page_own_hollow_heads` files; `{}` when none was filed (flag off), so a flag-off report is unchanged. Reports only; no decision
    reads it. A refusal says how close it came (CLAUDE.md §4): every refusal is counted by its reason, and the closest below the cut are listed with
    their likeness and signed margin, the near misses a tile to Sean starts from (keep working / wrong axis)."""
    found = [o for o in rec.obs_of(Q.GLYPH_BOX) if isinstance((o.get("detail") or {}).get("page_own"), dict)]
    refused = [a for a in rec.abstentions if a.get("quantity") == Q.GLYPH_BOX and isinstance((a.get("detail") or {}).get("page_own"), dict)]
    if not found and not refused:
        return {}
    why: Dict[str, int] = {}
    for a in refused:
        w = str((a.get("detail") or {}).get("why") or "")
        why[w] = why.get(w, 0) + 1
    near = sorted((a for a in refused if ((a.get("detail") or {}).get("page_own") or {}).get("margin") is not None),
                  key=lambda a: -float(a["detail"]["page_own"]["margin"]))
    return {"page_own_hollow_heads": {
        "found": len(found),
        "found_likeness_min": min((float(o["detail"]["page_own"].get("likeness") or 0.0) for o in found), default=None),
        "refused_by_why": dict(sorted(why.items())),
        "closest_refusals": [{"subject": a.get("subject"), "why": a["detail"].get("why"), "likeness": a["detail"]["page_own"].get("likeness"),
                              "margin": a["detail"]["page_own"].get("margin"), "centre_page": a["detail"]["page_own"].get("centre_page")}
                             for a in near[:PAGE_OWN_HOLLOW_NEAR_MISSES_LISTED]]}}


def _detector_view_census(rec: "Record") -> Dict[str, Any]:
    """ROADMAP 2.172 follow-up: what each `OMR_DETECTOR_VIEWS` view found. Reports only; no decision reads it.

    Per view: kept boxes by family, the `phases_found` distribution (how many sub-pixel phases agreed), and the refused near-misses by
    candidate class, with how many carried a canonical box rectangle.
    """
    kept: Dict[str, Dict[str, int]] = {}
    phases: Dict[str, Dict[str, int]] = {}
    refused: Dict[str, Dict[str, int]] = {}
    with_box = 0
    for o in rec.obs_of(Q.GLYPH_BOX):
        d = o.get("detail") or {}
        view = d.get("view")
        if view is None:
            continue
        fam = str(d.get("family"))
        kept.setdefault(view, {})[fam] = kept.get(view, {}).get(fam, 0) + 1
        k = str(d.get("phases_found"))
        phases.setdefault(view, {})[k] = phases.get(view, {}).get(k, 0) + 1
    for a in rec.abstentions:
        d = a.get("detail") or {}
        if a.get("quantity") != Q.GLYPH_BOX or d.get("view") is None:
            continue
        cls = str(d.get("candidate_class"))
        refused.setdefault(d["view"], {})[cls] = refused.get(d["view"], {}).get(cls, 0) + 1
        if d.get("box_canonical"):
            with_box += 1
    return {"kept_by_view_family": kept, "phases_found_by_view": phases,
            "refused_near_miss_by_view_class": refused,
            "refused_with_canonical_box": with_box}


def coverage(result: Dict[str, Any],
             written: Optional[Dict[str, int]] = None) -> Dict[str, Any]:
    """For every notation family: did it come out, and if not, WHY NOT.

    ⚠️ FOUR DIFFERENT ZEROS, REPORTED APART. The legacy `export_coverage`
    reports one — "the truth has some, we emit zero" — and needs a truth file
    to say it. This needs none, because the record already knows which
    decision was asked and what it answered. The four are not
    interchangeable: `abstained` is the system working, `stub` is scheduled
    work, `starved` is TWO pieces of scheduled work wearing one name, and
    `NO_QUANTITY` is a family nobody has decided exists.
    """
    A._ensure_decisions()
    rec = Record(result)

    # the positive control: what the DETECTOR put in the log
    detected: Dict[str, int] = collections.Counter()
    for o in rec.obs_of(Q.GLYPH_BOX):
        value = o["value"]
        name = value[0] if isinstance(value, (list, tuple)) else str(value)
        detected[str(name)] += 1

    from . import inventory
    sites, indirect = inventory._gather_sites()

    # ⚠️⚠️ TWO FAMILIES CAN SHARE ONE QUANTITY, AND UNTIL THIS LINE BOTH ROWS
    # REPORTED THE WHOLE POPULATION. `tie` and `slur` are both `Q.ARC_KIND`,
    # so on Litolff `984073` p1-3 each row read `decided: 514` — the arcs of
    # BOTH kinds, stated twice — against a real split of **270 ties and 244
    # slurs**, which `detector_glyphs` had right all along (270 / 244) one
    # column to the left. A reader comparing `decided 514` against `written
    # 49` would conclude the exporter drops 465 ties.
    #
    # ⚠️ THE SPLIT IS DERIVED FROM `FAMILIES` ITSELF, never a second table: a
    # quantity claimed by more than one family is attributed by VALUE, and the
    # family names ARE the values `adjudicate_arc_kind` returns. A fourth
    # hand-written column here would be one more thing to keep in step.
    shared = collections.Counter(q for q, _p, _c in FAMILIES.values() if q)
    # ⚠️ AN ABSTENTION ON A SHARED QUANTITY NAMES NO FAMILY, and that is the
    # honest reading rather than a shortcut: `arc_kind` abstains `no_arc_box`
    # precisely when it could not say WHICH kind, so filing it under `tie` and
    # again under `slur` is the same double count one row up. Reported ONCE,
    # at the top of the report, keyed by the quantity it belongs to.
    unattributed: Dict[str, Dict[str, int]] = {}

    rows: List[Dict[str, Any]] = []
    for family, (quantity, prefixes, counter_keys) in sorted(FAMILIES.items()):
        n_detected = sum(n for cls, n in detected.items()
                         if _claims(family, cls))
        n_cv = _non_detector_ink(rec, quantity)
        row: Dict[str, Any] = {
            "family": family,
            "quantity": quantity,
            "detector_glyphs": n_detected,
            # ⚠️⚠️ INK THE DETECTOR NEVER SAW, AND THE HEADLINE MUST READ THIS.
            # `detected` above is built from `Q.GLYPH_BOX`, which is the
            # DETECTOR's class space -- so a family a CLASSICAL-CV rung reads
            # is invisible to it. Measured on the Breitkopf Brahms 1 p0-3
            # record: `wedge` reported `detector_glyphs: 1` while the record
            # held **47** `Q.WEDGE_BOX` rows, 46 of them from `cv_hairpins`.
            # Anyone sizing the wedge work off the coverage headline read its
            # reach as 1 instead of 47 -- a 47x under-report of the only
            # family whose ink comes from a CV reader.
            #
            # Reported APART rather than folded in, because "the detector
            # found this" and "a CV rung found this" are different facts about
            # the page: `gather_wedge_boxes` emits both readers precisely so a
            # consumer can decide which to believe, and a single merged number
            # would destroy that on the way to the report.
            "cv_glyphs": n_cv,
            "ink_rows": n_detected + n_cv,
            "written": sum((written or {}).get(k, 0) for k in counter_keys),
        }
        if quantity is None:
            row["status"] = "NO_QUANTITY"
            row["why"] = (
                "the staged vocabulary has no quantity for this family: no "
                "gather site, no adjudicator, no stub and no `wants` naming "
                "it. Nothing in the record declares the absence.")
            rows.append(row)
            continue

        spec = A.REGISTRY.get(quantity)
        verdicts = list(rec.verdicts_of(quantity))
        is_shared = shared[quantity] > 1
        if is_shared:
            decided = len([v for v in verdicts if v["outcome"] == "decided"
                           and str(v["value"]) == family])
            abstained = collections.Counter()
            # ⚠️⚠️ AN ASSIGNMENT, NOT AN ACCUMULATION, AND THE FIRST CUT WAS
            # THE OTHER ONE. This loop runs once per FAMILY, so a
            # `setdefault(...).update(...)` adds the same quantity's
            # abstentions once for `tie` and again for `slur` -- the exact
            # double count this key exists to end, reappearing one level up.
            # A test asserting the whole map caught it.
            #
            # ⚠️ Written as an assignment rather than guarded by an
            # `if quantity not in unattributed`, because that guard cannot
            # change the outcome of an assignment: it is a check that cannot
            # fail, and a mutation arm deleting it SURVIVED. Making the double
            # count unrepresentable beats testing for it.
            unattributed[quantity] = dict(collections.Counter(
                v["reason"] for v in verdicts if v["outcome"] != "decided"))
            # ⚠️ SAID ON THE ROW, not left to be inferred from an empty dict:
            # `abstained: {}` on a shared quantity means "reported elsewhere",
            # which is a different fact from "none".
            row["abstentions_name_no_family"] = True
        else:
            decided = len([v for v in verdicts if v["outcome"] == "decided"])
            abstained = collections.Counter(
                v["reason"] for v in verdicts if v["outcome"] != "decided")
        row["decided"] = decided
        row["abstained"] = dict(abstained)
        # ⚠️ WHO produces it is a separate column from WHETHER it came out.
        # `pitch` and `accidental` are EVALUATE consequences and have no entry
        # in the adjudication registry at all; folding that into `status`
        # would report a family that reached the file as though it had not.
        row["produced_by"] = "adjudicate" if spec is not None else "evaluate"
        if spec is None:
            row["status"] = "emitted" if decided else "abstained"
        elif spec.stub:
            starved = [w for w in spec.wants
                       if w not in sites and w not in indirect
                       and w not in A.REGISTRY]
            row["status"] = "starved" if starved else "stub"
            if starved:
                row["why"] = (
                    f"declared stub AND its input is never gathered "
                    f"({', '.join(starved)}) — writing the adjudicator alone "
                    f"would still produce nothing")
        elif row["written"]:
            row["status"] = "emitted"
        elif decided and family in _IN_ATTRIBUTES:
            # ⚠️ These reach the file inside `<attributes>`, which has no
            # per-family counter to read. Named apart so they are not
            # mistaken for the unwritten case below.
            row["status"] = "emitted"
        elif decided and counter_keys:
            # ⚠️⚠️ THE STATUS THIS REPORT EXISTS FOR, AND IT WAS UNREACHABLE
            # UNTIL 2026-09-09. The branch order was `elif decided: ... elif
            # written is not None: "decided_but_unwritten" if decided`, so the
            # third branch consumed every decided family and the fourth could
            # only ever see `decided == 0` — the guard on a dead branch. A
            # decision that decided and reached no file was reported as
            # `decided`, which reads like success.
            #
            # It was found by the controlled A/B for the dynamics wiring: the
            # BEFORE arm wrote zero `<dynamics>` and still reported
            # `decided_but_unwritten: []`. *A check that cannot fail is worse
            # than no check* — `health.py` learned the same lesson from a
            # clause that emptied its own EMPTY CELLS list in one line.
            row["status"] = "decided_but_unwritten"
            row["why"] = (
                f"`{quantity}` decided {decided} times and the exporter wrote "
                f"none of this family — the record carries it and the FILE "
                f"does not, which is an exporter gap, not a reading one")
        elif decided:
            # ⚠️ NO COUNTER EXISTS, so this row cannot say whether the family
            # reached the file. Reported as its own state rather than folded
            # into `decided`: an unmeasurable family must not read as a
            # measured success.
            row["status"] = "decided_uncounted"
            row["why"] = (
                "decided, but this family has no exporter counter, so whether "
                "it reached the file is UNKNOWN to this report")
        else:
            row["status"] = "abstained"
        rows.append(row)

    # ⚠️ `ink_rows`, NOT `detector_glyphs`, since 2026-09-10 — see the column's
    # own note. The headlines are about INK THE PAGE HOLDING that nothing
    # carries, and which reader found it is irrelevant to that question while
    # being decisive for the number: on `wedge` the two differ 1 against 47.
    unread = {r["family"]: r["ink_rows"] for r in rows
              if r["status"] in ("NO_QUANTITY", "starved", "stub")
              and r["ink_rows"]}
    unwritten = {r["family"]: r["ink_rows"] for r in rows
                 if r["status"] == "decided_but_unwritten"
                 and r["ink_rows"]}
    uncounted = [r["family"] for r in rows
                 if r["status"] == "decided_uncounted"]
    return {
        "families": rows,
        # ⚠️⚠️ THE ACCIDENTAL IS TWO FACTS AND WE NOW HOLD BOTH, SO THIS IS A
        # CENSUS AND NO LONGER THE SIZE OF AN ABSTENTION. `<alter>` is what
        # the note SOUNDS and comes from `Q.ACCIDENTAL`, which the key or a
        # printed glyph can supply. `<accidental>` is the glyph the engraver
        # PRINTED, and since roadmap 2.7 it is read:
        # `Q.ACCIDENTAL_STAFF_POSITION` gathers it, `accidental_owner` names
        # the head it alters or abstains, `apply_printed_accidental` carries
        # it to the bar's end, and the exporter writes it on the owned head
        # only.
        #
        # ⚠️ IT IS NOW A FAMILY ROW AS WELL, and this block is the detail that
        # row cannot carry: a family row says decided-and-written, and what a
        # reader of this family needs is the SHAPE of what did not -- how many
        # glyphs the geometry could not separate, how many stood before no
        # head at all, how many were owned onto a note the exporter dropped.
        # Kept at the top for that, not as a substitute for the row.
        #
        # ⚠️ EVERY FIGURE IS DERIVED, NEVER A LITERAL. The rule this block has
        # already been burnt by twice: a hardcoded 0 still reads 0 the day the
        # thing it counts starts happening.
        "accidental_reading": _accidental_census(rec, detected, written),
        "detector_views": _detector_view_census(rec),
        # ROADMAP 2.205 (`OMR_STROKE_OWNER`): who owns the ink -- strokes by state (the CONTESTED ones are ink nobody may read as a beam or a
        # stem, counted here and never written as anything), boxes that own none of their ink. Present only when the decision ran.
        **_stroke_owner_census(rec),
        # ROADMAP 2.603 (`OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`): the hollow heads found by the page's own picture, the refusals by reason and the closest
        # near misses (`page_own`). Present only when the reader ran.
        **_page_own_hollow_census(rec),
        # ⚠️ Ink of a kind no family and no reason accounts for. Derived, so a
        # class nobody has thought about appears here the first time the
        # detector emits one.
        "unclaimed_classes": _unclaimed(detected),
        # ⚠️ THE HEADLINE: ink the detector found and the record cannot carry.
        "detected_and_unrepresented": unread,
        "detected_and_unrepresented_total": sum(unread.values()),
        # ⚠️⚠️ THE SECOND HEADLINE, AND IT MEASURES A DIFFERENT FAULT.
        # The first is a RECORD gap: no quantity, a stub, or a stub whose
        # input is not gathered. This is an EXPORT gap: the decision decided,
        # the record carries the answer, and no file received it. They must be
        # reported apart because the repair differs — one is "write an
        # adjudicator", the other is "read the verdict you already have".
        #
        # ⚠️ AND KEEPING THEM APART IS WHY THE FIRST FELL BY ~284 GLYPHS ON
        # beet5-p3 THE DAY `dynamic` STOPPED BEING A STUB, WITH NOTHING
        # REACHING A FILE. A headline that improves because a family changed
        # BUCKET is the shape this repo has paid for repeatedly; quote both.
        "decided_and_unwritten": unwritten,
        "decided_and_unwritten_total": sum(unwritten.values()),
        "decided_uncounted": uncounted,
        # ⚠️ The abstentions of a quantity two families share, reported ONCE.
        # See the note beside `shared` above: an abstention says the decision
        # could not name a kind, so it belongs to neither family's row and
        # counting it in both is the conflation this key exists to end.
        "abstained_without_a_family": {
            q: c for q, c in unattributed.items() if c},
        # ⚠️⚠️ THE CENSUS EXISTS BECAUSE BOTH HEADLINES ARE STATUS FILTERS,
        # AND A FILTER CANNOT SAY WHERE A FAMILY WENT. Raised by the
        # meter/boundary session against this very fix: `dynamic` left
        # `detected_and_unrepresented` silently the day it stopped being a
        # stub, and adding a SECOND filtered headline reproduces that surprise
        # one level up -- the next family to change status moves between the
        # two, or out of both, with no line anywhere saying so.
        #
        # A census over EVERY row cannot do that: a family that leaves one
        # bucket must appear in another, because the buckets partition the
        # rows rather than selecting from them. `_STATUSES` is the closed set
        # and `unaccounted` is the escape hatch that must always be empty --
        # the same inversion `NOT_NOTATION` uses, where the default for
        # something nobody has thought about is *reported*.
        "status_census": _census(rows),
        # ⚠️⚠️ ROADMAP 3.4g. EVERY per-family "is this really one" refusal,
        # counted by family and by reason, INCLUDING the two families whose
        # refusal reaches nothing else. See `_family_refusals`.
        "family_refusals": _family_refusals(rec),
        # ⚠️ ROADMAP 2.27d. `Q.PEDAL_OWNER`/`Q.OTTAVA_OWNER` are ADJUDICATE
        # decisions with no MusicXML emission yet -- see `_grand_staff_
        # family_gap`'s own docstring.
        "grand_staff_families": _grand_staff_family_gap(rec),
        # ⚠️ ROADMAP 2.10. One line per staff whose clef came from INFER,
        # with the tier it came from and what it bought. See
        # `_inferred_clefs`: it is NAMED rather than counted because Sean
        # adjudicates these one header at a time, and the family census
        # structurally cannot see a single staff.
        "inferred_clefs": _inferred_clefs(rec),
    }


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("staged_json", help="a `python3 -m tools.omr.staged --out` file")
    ap.add_argument("--out", default=None, help="write the MusicXML here")
    # ⚠️ ROADMAP 3.1. `--lilypond` is a SIBLING output, not a `--format`
    # switch: both can be requested from one `staged_json` in one call, the
    # same way `staged/__main__.py --musicxml` already sits beside `--out`.
    # Wired here (and NOT into `to_musicxml`/`coverage` above) because
    # `tools.omr.staged.lilypond.to_lilypond` is a separate module reusing
    # `build()`/`_pair_arcs`/`_place_wedges` from THIS one — importing it at
    # module load would make `export.py` depend on its own consumer.
    ap.add_argument("--lilypond", default=None, help="also write a .ly here")
    ap.add_argument("--coverage", default=None, help="write the report here")
    ap.add_argument("--coverage-only", action="store_true")
    # ⚠️ ROADMAP 4.2. "There is no re-gather: movements must be applicable at
    # EXPORT time from an existing record too" -- this is that rung. A
    # record gathered WITH `--movements` already carries `Q.MOVEMENT_SPANS`
    # and needs nothing here; this option is for splitting an OLDER record
    # that has none, or for overriding what it does carry.
    ap.add_argument("--movements", default=None,
                    help="movement boundaries, e.g. '1:0-11,2:12.1-20' -- "
                         "see tools.omr.staged.movements.parse_movement_spec. "
                         "Overrides any Q.MOVEMENT_SPANS already in the "
                         "record when given.")
    args = ap.parse_args(argv)

    from . import movements as movements_mod
    from .record_io import load_record
    result = load_record(args.staged_json)
    export_spans = (movements_mod.parse_movement_spec(args.movements)
                    if args.movements
                    else movements_mod.spans_from_result(result))

    if export_spans and not args.out and not args.coverage_only:
        print("--movements names more than one movement, which needs "
              "somewhere to write EACH one -- pass --out (or drop "
              "--movements to get the single, undivided file on stdout).",
              file=sys.stderr)
        return 2

    if args.coverage_only:
        report = coverage(result)
    elif not export_spans:
        xml, report = to_musicxml(result)
        if args.out:
            pathlib.Path(args.out).write_text(xml)
            print(f"wrote {args.out}", file=sys.stderr)
        else:
            print(xml)
    else:
        report = None
        for number, path, _xml, rpt in movements_mod.export_each(
                result, export_spans, args.out, to_musicxml):
            print(f"── movement {number}: wrote {path} and "
                  f"{path}.coverage.json ──", file=sys.stderr)
            _report(rpt)
            report = rpt

    if args.lilypond:
        from . import lilypond as _lily
        if not export_spans:
            ly_text, ly_report = _lily.to_lilypond(result)
            pathlib.Path(args.lilypond).write_text(ly_text)
            print(f"wrote {args.lilypond}", file=sys.stderr)
            _lily._report(ly_report)
        else:
            for number, path, _ly, rpt in movements_mod.export_each(
                    result, export_spans, args.lilypond, _lily.to_lilypond):
                print(f"── movement {number}: wrote {path} and "
                      f"{path}.coverage.json ──", file=sys.stderr)
                _lily._report(rpt)

    if args.coverage and report is not None:
        pathlib.Path(args.coverage).write_text(json.dumps(report, indent=2))
        print(f"wrote {args.coverage}", file=sys.stderr)

    # ⚠️ NOT for the multi-movement branch -- each movement already printed
    # its own `_report` above, against its OWN written/part_join numbers;
    # printing the LAST movement's report a second time here, unlabelled,
    # would read as a whole-document figure it is not.
    if report is not None and not export_spans:
        _report(report)
    return 0


def _report(report: Dict[str, Any]) -> None:
    print("\n── EXPORT ─────────────────────────────────────────────", file=sys.stderr)
    if "written" in report:
        print(f"  written: {report['written']}", file=sys.stderr)
        print(f"  part join: {report['part_join']}", file=sys.stderr)
    if report.get("notes_not_written_total"):
        print(f"  ⚠️ notes the record holds and the file does not: "
              f"{report['notes_not_written_total']} "
              f"{report['notes_not_written']}", file=sys.stderr)
    print("── WHAT DID NOT REACH THE FILE ────────────────────────", file=sys.stderr)
    for row in report["families"]:
        if row["status"] in ("emitted", "decided", "CONSEQUENCE"):
            continue
        detected = row["detector_glyphs"]
        print(f"  {row['family']:14s} {row['status']:12s} "
              f"detector found {detected}", file=sys.stderr)
    total = report["detected_and_unrepresented_total"]
    print(f"  ⚠️ {total} detected glyphs the record cannot carry: "
          f"{report['detected_and_unrepresented']}", file=sys.stderr)
    unclaimed = report.get("unclaimed_classes") or {}
    if unclaimed:
        print(f"  ⚠️ {sum(unclaimed.values())} detected glyphs of a kind NO "
              f"family and no reason accounts for: {unclaimed}",
              file=sys.stderr)
    return None


if __name__ == "__main__":
    raise SystemExit(main())
