"""LILYPOND — a `.ly` source for the staged pipeline, over the SAME positions
`staged/export.py` builds for MusicXML.

⚠️ THIS IS NOT A PORT OF `tools/omr/export.py:to_lilypond`, and it is not a
second copy of `staged/export.py` either. `staged/export.py:build()` already
turns a staged record into `parts` — a list of `StaffRun`s in reading order,
each carrying its own bars — because MusicXML needs exactly that shape: one
`<part>` per instrument, spanning every system it appears on. This module
calls that SAME `build()`, the SAME `_pair_arcs`/`_place_wedges` cross-bar
merge passes, and the SAME `_events()`/`_voice_split()` per-bar readers, so
the two exporters can never disagree about which staff is which part, which
bar is tacet, or which two notes a slur binds — and it renders the result
with the legacy exporter's own PURE per-note/per-measure renderers
(`_lily_event`, `_lily_measure`, `_lily_measure_rest`, `_lily_key_name`,
`_clef_to_lily`, `_lily_wedge_plan`), because those already ARE the paid-for
positions in executable form (`_pair_arcs`, `_place_wedges` and `_events` are
built on `tools.omr.export`'s own CHORD-GROUPING SHAPE from `voicing.group_
chords_in_measure` in the first place — the staged and legacy paths already
agree on what an "event" dict looks like; only the WALK that turns a record
into a part differs, and that walk is `build()`'s, reused rather than
restated).

⚠️⚠️ ONE STRUCTURAL DEPARTURE FROM `tools.omr.export.to_lilypond`, DELIBERATE
AND NAMED HERE ONCE. The legacy renderer emits one `\\new Staff` per
(page, system, staff) — `_lily_wedge_plan`'s own docstring says so, and the
consequence is that a hairpin or slur crossing a SYSTEM BREAK is dropped by
construction, because the lane it is handed never spans one. That shape is
right for a page rendered one system at a time and wrong for a whole
document: stacking every system's staves as *simultaneous* `\\new Staff`
blocks would play every system of the piece at once. Since staged's `build()`
already produces one `StaffRun` list PER PART spanning every system — the
same object MusicXML's `<part>` is built from — this module emits one
`\\new Staff` per PART instead, in document order, and gets the cross-system
merge for free from the SAME `_pair_arcs`/`_place_wedges` passes MusicXML
already runs. So a hairpin or slur crossing a system break is NOT a
documented drop here; only what the legacy `_lily_event` family itself has no
syntax for is (see `_LILY_ONLY_DROPS` below).

    python3 -m tools.omr.staged.lilypond staged.json --out score.ly
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import pathlib
import re
import subprocess
import sys
from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .. import export as _legacy
from . import export as SX
from . import no_writer_marks as _NW
from .record import Q, meter_at

#: The two things the legacy `_lily_event` family has no syntax for, named
#: once rather than scattered across the render loop. Neither is new: the
#: legacy exporter's OWN `to_lilypond` drops both, for the same reason —
#: `_LILY_ORNAMENT` excludes tremolo (it "carries its stroke count as well as
#: a name", the one mark `_mxl_ornament_elements` handles specially and
#: `_lily_event` does not), and `_lily_staff_block` never calls anything
#: resembling `_mxl_direction` for a dynamic word or a `cresc.` — LilyPond
#: would want `\\mf` / `^"cresc."` markup this reader does not build. Both are
#: COUNTED, never silently absorbed: see `report["lilypond"]`.
_LILY_ONLY_DROPS = ("ornaments_not_renderable", "direction_words_not_renderable")


def _lilypond_version() -> str:
    """The installed `lilypond --version`'s own number, or a safe floor.

    ⚠️ A `.ly` file's `\\version` is a compatibility DECLARATION, read by
    `convert-ly` to decide whether syntax has to be upgraded — writing a
    number the installed binary predates would make every compile warn about
    a file from the future. Asking the binary itself is the only way to say
    the right thing on both this machine and a CI image with a different
    release; `2.24.0` is the floor because nothing here uses syntax newer
    than that series.
    """
    try:
        out = subprocess.run(["lilypond", "--version"], capture_output=True,
                             text=True, timeout=10, check=False)
        first_line = (out.stdout or "").splitlines()[0] if out.stdout else ""
        # "GNU LilyPond 2.24.4 (running Guile 3.0)" -- the FIRST dotted
        # number, not the last token (which is "3.0)", the Guile runtime's
        # own version, wearing a trailing paren).
        match = re.search(r"(\d+\.\d+(?:\.\d+)?)", first_line)
        if match:
            return match.group(1)
    except (OSError, subprocess.SubprocessError, IndexError):
        pass
    return "2.24.0"


def _ly_escape(text: str) -> str:
    """LilyPond string escaping: `"` and `\\` inside a `"..."` literal."""
    return str(text).replace("\\", "\\\\").replace('"', '\\"')


def _hoist_fermata(events: List[Dict[str, Any]]) -> None:
    """Give each event the `fermata` bool `_lily_event`/`_mxl_note` both read.

    ⚠️ `voicing.group_chords_in_measure` hoists `articulations`, `ornaments`,
    `slur_states`, `wedge_states` and the tie flags onto the EVENT already —
    see its own docstring — but NOT `fermata`: a pause is set on the raw
    notehead/rest dict by `staged.export._place_fermatas` (`carrier["fermata"]
    = True`), and BOTH exporters compute `any(h.get("fermata") for h in
    heads)` at render time rather than in the shared grouping step. This does
    the identical hoist so `_lily_event`'s `event.get("fermata")` reads the
    same answer `staged.export._measure_events_xml`'s `ev_fermata` does.
    """
    for ev in events:
        if ev.get("kind") == "rest":
            ev["fermata"] = bool((ev.get("rest") or {}).get("fermata"))
        else:
            ev["fermata"] = any(h.get("fermata")
                                for h in (ev.get("noteheads") or ()))


#: ROADMAP 2.125 (Sean 2026-10-14 "another that does 24 and 25"), DEFAULT OFF.
#: A decided whole-bar rest on a bar whose OWN system declared no meter was
#: sized by that bar's own `meter` (None -> `_lily_measure_rest`'s 4.0-quarter
#: fallback, `r1`), not by the meter IN FORCE (`judged`) the way every other
#: branch here and the MusicXML twin size it. In 6/8 or 3/4 `r1` overflows the
#: bar: LilyPond reports `barcheck failed` there and `mid-measure time
#: signature without \partial` at the next `\time`, and every later barline
#: of that staff is out of step (Brahms 20261013: 199 + 120 of 445 warnings;
#: the red brackets caused none). ON (default, Sean 2026-10-14) writes `r2.` where 6/8 is in force.
CARRIED_METER_REST_ENV = "OMR_LILY_CARRIED_METER_REST"


#: ROADMAP 2.648, LANDED ON 2026-12-24, default ON (an explicit off-word turns it off). The PDF writes a key only as the record read it: a staff whose key nobody read has no signature and
#: a red "key?" where it would stand (never C major), and a key change printed inside a line is written at its bar (a read one
#: plain, a guessed one blue, an unread one marked red "key?" on every bar after it) -- as the MusicXML writes it.
KEY_ONLY_AS_READ_ENV = "OMR_LILYPOND_KEY_ONLY_AS_READ"


def key_only_as_read_enabled() -> bool:
    """`OMR_LILYPOND_KEY_ONLY_AS_READ` (ROADMAP 2.648), LANDED ON 2026-12-24: default ON; an explicit off-word turns it off."""
    return os.environ.get(KEY_ONLY_AS_READ_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def carried_meter_rest_enabled() -> bool:
    """Default ON (Sean 2026-10-14): an explicit off-word turns it off."""
    return os.environ.get(CARRIED_METER_REST_ENV, "").strip().lower() not in (
        "0", "false", "no", "off")


@dataclass
class _Bar:
    """One bar of one part, already decided into exactly what to render.

    ⚠️ A BAR IS RENDERED, NOT RE-DECIDED, one screen away from where it was
    built — `_collect_bars` is the only place that reads the record; a
    `_Bar` carries plain data so `_render_bar` cannot accidentally ask the
    record a second question the first pass already answered differently.
    """
    kind: str            # "tacet" | "empty" | "single" | "two_voice" | "partial"
    meter: Optional[Dict[str, Any]]
    clef: Optional[str] = None
    key: Optional[Dict[str, int]] = None
    events: Optional[List[Dict[str, Any]]] = None
    streams: Optional[Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]] = None
    #: ROADMAP 2.117 (`kind == "partial"`): per voice, a list of pieces, each
    #: `("events", [event, ...])` or `("gap", lilypond_text)`.
    pieces: Optional[List[List[Tuple[str, Any]]]] = None
    #: `(page, system, staff, cell)` of a partial bar, for the report/crops.
    where: Optional[Tuple[int, int, int, int]] = None
    directions: Sequence[Tuple[float, str, str]] = ()
    condensed: bool = False
    #: A fermata standing over a WHOLE-BAR measure rest (`kind == "empty"`
    #: by way of the lone-measure-rest branch below). `_lily_measure_rest`
    #: builds its own bare rest dict from the METER, discarding whatever the
    #: original event carried, so a fermata over that rest has nowhere to
    #: attach unless it is carried here and appended at render time.
    fermata: bool = False
    #: ROADMAP 3.5. None for a bar we READ as silent -- a TACET bar, or the
    #: lone-measure-rest branch below (a DECIDED whole-bar rest; the
    #: control this roadmap item names). One of `SX.UNREAD_BAR_MARK_WORDS`'s
    #: keys for a bar this reader REFUSES to vouch for: `_render_bar` reads
    #: it to colour the rest and stamp the naming word above the staff, the
    #: SAME table `staged.export._marked_empty_measure` reads for MusicXML,
    #: so the two files can never print a different word for one bar.
    reason: Optional[str] = None
    #: ROADMAP 2.12k. True on the ONE bar (first staff of the system only --
    #: `SX._meter_return_marker`'s own gate) where a corroborated cautionary
    #: confirmed a printed meter change this system's own bars could not
    #: sustain, and whose printed RETURN was never read. Kept apart from
    #: `reason` on purpose: this bar is `"single"` or `"two_voice"`, never
    #: `"empty"` -- it is NOT a bar this reader refuses to vouch for, its
    #: notes are written exactly as read (CLAUDE.md rule 8: cannot-tell is
    #: never converted into an answer, including "empty").
    meter_return: bool = False
    #: ROADMAP 2.348 (a). True on a system's FIRST bar (first staff only, `SX._meter_unread_marker`) when the system's meter
    #: was never decided: the bar is written as it is (any kind, held or empty included) with the same red `meter?` mark above it.
    meter_unread: bool = False
    #: ROADMAP 2.738 (c): the red words over a run's first bar for a staff beside it that no part could be named for (empty with the switch OFF).
    held_neighbours: Tuple[str, ...] = ()
    #: ROADMAP 2.173 (flag `OMR_RED_BARS`). Set on a `"single"`/`"two_voice"`
    #: bar `_bar_holds_out` refused and the file writes red instead of holding
    #: out: `{"words": str, "want": Fraction (whole notes, the bar the
    #: meter in force asks for), "voices": [Fraction counted per voice]}`.
    #: None everywhere else.
    red: Optional[Dict[str, Any]] = None
    #: ROADMAP 2.345. The 2.333 spot words (`SX.DROPPED_HEAD_SPOT_WORD`) of a decided whole-bar rest bar: that bar's rest is built from the meter
    #: alone (`_lily_measure_rest`), so the words an unwritten head filed on it cannot ride the event and are carried here.
    spot_words: Tuple[str, ...] = ()
    #: ROADMAP 2.481. True on a run's first bar when its header clef rests on no clef mark read (`SX.header_clef_guessed_at`):
    #: the `\\clef` written there is blue, and a blue "clef" stands over the bar on every line the guess governs.
    clef_guess: bool = False
    #: ROADMAP 2.628 r2 (`OMR_FILLED_KEY_ONLY_KEY_BLUE`): True on a run's first bar when its header key was filled in by INFER, not read: the `\\key` is blue and a blue "key" stands over the bar.
    key_guess: bool = False
    #: ROADMAP 2.648 (`OMR_LILYPOND_KEY_ONLY_AS_READ`): the mark the key stands under at this bar: "unread" (red "key?"; `key` is None),
    #: "guessed" (a key change the record guessed: written and marked blue) or None.
    key_mark: Optional[str] = None
    #: ROADMAP 2.593 r7 (`OMR_CLEF_CHANGE_BAR_FROM_ITS_INK`): a clef change printed after this bar's marks -- written after them (an event
    #: carries it, `ev["clef_after"]`; a decided whole-bar rest, which is rebuilt from the meter, carries it here)
    clef_after: Optional[str] = None
    #: ROADMAP 2.544 r2 (`OMR_TIED_BAR_KEEPS_ITS_VOICE`): 2 on a one-voice bar whose tied note belongs to the lower voice of the bar beside it
    #: (`Cell.written_voice`): the bar stands in that voice's own context, so LilyPond draws the tie.
    written_voice: int = 0
    #: ROADMAP 2.773 (`OMR_BAR_REST_WRITTEN_WITH_NO_METER`): the bar's length in quarters on a system with no meter, as its bars name it. It sets
    #: LilyPond's bar TIMING only (no `\\time`, nothing printed), so the barlines fall where the bars end. None everywhere else.
    timing_q: Optional[float] = None


def _lily_gap_text(gap_units: int, divisions: int,
                   word: Optional[str] = None) -> str:
    """The unread span: an invisible skip of its length under a red `unread`
    bracket (a text spanner) -- NO rest glyph (rule 8; Sean 2026-10-14). The
    zero-length skip ends the spanner at the span's end, even at the barline."""
    return _lily_gap_text_quarters(Fraction(gap_units, divisions), word)


def _lily_gap_text_quarters(quarters: Fraction,
                            word: Optional[str] = None) -> str:
    frac = Fraction(quarters) / 4
    dur = ("%d" % frac.numerator if frac.denominator == 1
           else "%d/%d" % (frac.numerator, frac.denominator))
    word = word or SX.UNREAD_BAR_MARK_WORDS[SX._GAP_REFUSAL]
    tick = "\\markup { \\with-color #red \\draw-line #'(0 . -0.9) } "
    return (
        "\\once \\override TextSpanner.style = #'line "
        "\\once \\override TextSpanner.color = #red "
        "\\once \\override TextSpanner.direction = #UP "
        "\\once \\override TextSpanner.bound-details.left.text = " + tick
        + "\\once \\override TextSpanner.bound-details.right.text = " + tick
        + "\\once \\override TextSpanner.bound-details.left-broken.text = ##f "
        "s1*%s\\startTextSpan^\\markup { \\with-color #red \"%s\" } "
        "s1*0\\stopTextSpan" % (dur, _ly_escape(word)))


#: ROADMAP 2.109. The LilyPond twin of the marks the MusicXML carries. Every
#: mark is counted on BOTH sides of a ledger (`report["marks_ledger"]`):
#: `in_musicxml` is what `staged.export.to_musicxml` writes for the same bars
#: (one `<articulations>` child per HEAD, merged with the 2.12c dot-role
#: staccato; one `<dynamics>` per decided/guessed dynamic), `written` is
#: MEASURED off the `.ly` text actually produced, and `dropped` names every
#: remainder by reason. `_assert_ledger` raises `Unbalanced` otherwise.
_ARTIC_TOKEN = re.compile(r"-[.!>^-]")
_DYN_LETTERS = frozenset("fmprsz")


def _assert_ledger(family: str, led: Dict[str, Any]) -> None:
    dropped = sum(led["dropped"].values())
    if led["in_musicxml"] != led["written"] + dropped:
        raise SX.Unbalanced(
            "lilypond %s ledger: %d in the MusicXML, %d written and %d "
            "dropped (%s) -- a mark went nowhere" % (
                family, led["in_musicxml"], led["written"], dropped,
                led["dropped"]))


def _ledger(counters: Dict[str, int], family: str) -> Dict[str, Any]:
    pre = family + "_"
    return {
        "in_musicxml": int(counters.get(pre + "in_musicxml", 0)),
        "written": int(counters.get(pre + "written", 0)),
        "dropped": {k.split(":", 1)[1]: int(v) for k, v in counters.items()
                    if k.startswith(pre + "dropped:") and v},
    }


def _merge_dot_role_marks(events: Sequence[Dict[str, Any]]) -> None:
    """Put each head's 2.12c dot-role staccato (`head["dot_role_articulations"]`)
    on the EVENT's `articulations`, which is the only list `_lily_event` reads.

    ⚠️ `voicing.group_chords_in_measure` hoists `head["articulations"]` only;
    `staged.export._merged_articulations` merges the dot-role list at the
    point the MusicXML is written, so the same merge is made here, where the
    LilyPond is. `_lily_artic_event_level` keeps the PRE-merge count so
    `counters["articulations"]` keeps meaning what it always meant.
    """
    for ev in events:
        if ev.get("kind") == "rest":
            continue
        marks = list(ev.get("articulations") or ())
        ev["_lily_artic_event_level"] = len(marks)
        for head in ev.get("noteheads") or ():
            for k in head.get("dot_role_articulations") or ():
                if k not in marks:
                    marks.append(k)
            for m in head.get("note_marks") or ():      # ROADMAP 2.719 (absent with the switch OFF): the MusicXML writer's own list, once per event
                if m["kind"] == "trill":
                    if not any((o or {}).get("kind") == "trill" for o in ev.get("ornaments") or ()):
                        ev["ornaments"] = list(ev.get("ornaments") or ()) + [{"kind": "trill"}]
                elif m["kind"] not in marks:
                    marks.append(m["kind"])
                if m["guessed"]:
                    ev.setdefault("_lily_guessed_marks", set()).add(m["kind"])
        if marks:
            ev["articulations"] = marks


def _note_unwritten_marks(counters: Dict[str, int], held: Dict[str, int],
                          reason: str) -> None:
    """Articulation marks of events this file does NOT write as music
    (`SX._held_bar_marks`, the MusicXML side's own count), on the ledger."""
    n = int(held.get("articulations", 0)) + int(
        held.get("dot_role_articulations", 0)) + int(held.get("note_mark_articulations", 0))      # the last: ROADMAP 2.719 (absent with the switch OFF)
    counters["articulations_in_musicxml"] += n
    counters["articulations_dropped:" + reason] += n


def _head_mark_count(ev: Dict[str, Any]) -> int:
    """What MusicXML writes for this event: one element per mark per HEAD."""
    return sum(len(SX._merged_articulations(h) or ())
               for h in (ev.get("noteheads") or ()))


def _dyn_token(word: str, guessed: bool = False,
               script_ok: bool = True) -> Optional[str]:
    """LilyPond for one dynamic word, or None where it cannot be spelled.

    ⚠️ `script_ok` False once the event already carries a dynamic SCRIPT: two
    on one moment make LilyPond warn `conflict with event:
    absolute-dynamic-event` and DISCARD one (Brahms: 14 pairs, 28 warnings),
    so the later ones are written as a `\\dynamic` markup -- the same letters,
    not discarded."""
    if script_ok and word in _legacy._DYNAMIC_ELEMENTS:
        return ("-\\tweak color #guessedColor " if guessed else "") + "\\" + word
    if word and set(word) <= _DYN_LETTERS:
        inner = "\\dynamic " + word
        if guessed:
            inner = "\\with-color #guessedColor " + inner
        return "-\\markup { %s }" % inner
    return None


def _lexicon_word_text_enabled() -> bool:
    from .adjudicators import text as _text
    return _text.dynamic_lexicon_word_enabled()


def _direction_suffix(directions: Sequence[Tuple[float, str, str]],
                      counters: Dict[str, int], writable: bool,
                      why_not: str = "") -> str:
    """The post-events for a bar's dynamics, counted on the ledger.

    ⚠️ AT THE HEAD OF THE BAR, exactly where MusicXML writes them (a `<direction>`
    at offset 0): the marks carry a PAGE x and the noteheads a canonical one,
    so a finer placement would be a guess. A bar this file does not write as
    music (`writable` False) drops them, by `why_not`, counted.
    """
    out: List[str] = []
    led = "dynamics_"
    scripts = 0

    def drop(reason: str, n: int = 1) -> None:
        counters[led + "dropped:" + reason] += n
        counters["dynamics_not_renderable"] += n

    # ROADMAP 2.722: a guessed `più` carrying the plain dynamic after it is drawn as the blue word, then the dynamic
    directions = [d for x, kind, text in directions for d in (
        [(x, kind, text), *((x, "dynamics", t) for t in (json.loads(text).get("dynamics") or ()))] if kind == "words_guess" else [(x, kind, text)])]
    for _x, kind, text in directions:
        if kind == "words":
            # ⚠️ ROADMAP 2.139 (flag `OMR_DYNAMIC_LEXICON_WORD`, default ON since 2026-10-15): the
            # text direction the lexicon accepted -- `marc.`, `dolce` -- is
            # written as an italic markup, the SAME word MusicXML's `<words>`
            # carries, instead of being counted and dropped. A bar this file
            # does not write as music drops it, counted, as a dynamic does.
            if _lexicon_word_text_enabled():
                if not writable:
                    counters["direction_words_not_renderable"] += 1
                    continue
                out.append('_\\markup { \\italic "%s" }' % _ly_escape(str(text)))
                counters["direction_words"] += 1
                counters["direction_words_written_2_139"] += 1
                continue
            counters["direction_words_not_renderable"] += 1
            continue
        if kind in ("words_guess", "words_unread"):
            # ROADMAP 2.303 PART 1 (flag OMR_UNREAD_WORD_SIBLING): an unread text line written as its sibling staff's word (blue) or marked unread (red)
            if not writable:
                counters["direction_words_not_renderable"] += 1
                continue
            if kind == "words_guess":
                out.append('_\\markup { \\with-color #guessedColor \\italic "%s" }' % _ly_escape(str(json.loads(text)["text"])))
            else:
                out.append('_\\markup { \\with-color #red \\italic "%s" }' % _ly_escape(str(text)))
            counters["direction_words"] += 1
            continue
        if kind == "dynamics_guess":
            payload = json.loads(text)
            counters[led + "in_musicxml"] += 1
            if not writable:
                drop(why_not)
                counters["guessed_dynamics_not_renderable"] += 1
                continue
            shown = payload["text"]
            if shown == "dyn.":
                out.append('_\\markup { \\with-color #guessedColor '
                           '\\italic "dyn." }')
            else:
                tok = _dyn_token(shown, guessed=True, script_ok=scripts == 0)
                if tok is not None and tok.startswith(("\\", "-\\tweak")):
                    scripts += 1
                if tok is None:
                    drop("dynamic_text_not_spellable")
                    counters["guessed_dynamics_not_renderable"] += 1
                    continue
                out.append(tok)
            counters[led + "written"] += 1
            counters["dynamics"] += 1
            counters["guessed_dynamics"] += 1
            counters["guessed_by_rule:" + payload["guess"]["rule"]] += 1
        elif kind == "marking":
            m = json.loads(text)
            dyns = list(m.get("dynamics") or ())
            counters[led + "in_musicxml"] += len(dyns)
            if not writable:
                drop(why_not, len(dyns))
                counters["direction_words_not_renderable"] += 1
                continue
            word = ('\\italic "%s"' % _ly_escape(m.get("word") or ""))
            ok = [d for d in dyns if d and set(d) <= _DYN_LETTERS]
            for d in dyns:
                if d not in ok:
                    drop("dynamic_text_not_spellable")
            parts = ["\\dynamic " + d for d in ok]
            parts = ([word] + parts) if m.get("word_first", True) else (
                parts + [word])
            out.append("_\\markup { %s }" % " ".join(parts))
            counters["direction_words"] += 1
            counters[led + "written"] += len(ok)
            counters["dynamics"] += len(ok)
        else:
            counters[led + "in_musicxml"] += 1
            if not writable:
                drop(why_not)
                continue
            tok = _dyn_token(str(text), script_ok=scripts == 0)
            if tok is not None and tok.startswith("\\"):
                scripts += 1
            if tok is None:
                drop("dynamic_text_not_spellable")
                continue
            out.append(tok)
            counters[led + "written"] += 1
            counters["dynamics"] += 1
    return "".join(out)


def _tally(events: Sequence[Dict[str, Any]], counters: Dict[str, int],
          condensed: bool) -> None:
    """Count what THIS render wrote, in the same counter names the MusicXML
    exporter uses (`SX.coverage`'s `FAMILIES` table reads them), so the two
    reports are directly comparable family by family.
    """
    for ev in events:
        if ev.get("kind") in SX._NOT_A_PRINTED_MARK:      # a forward, or (ROADMAP 2.323) a unison's not-printed copy: this file draws one
            continue
        if ev.get("kind") == "rest":
            SX._count_guess(counters, (ev.get("rest") or {}).get("guess"), True)
            if (ev.get("rest") or {}).get("measure_rest"):
                counters["measure_rests_read"] += 1
            else:
                counters["rests"] += 1
            if condensed:
                counters["notes_doubled_to_condensed_slot"] += 1
            if ev.get("fermata"):
                counters["fermatas"] += 1
            for _num, kind in (ev.get("wedge_states") or ()):
                if kind != "stop":
                    counters["wedges"] += 1
            continue
        heads = ev.get("noteheads") or ()
        for head in heads:
            counters["notes"] += 1
            if head.get("unison_twin") and not condensed:
                counters["notes_unison_second_voice"] += 1     # ROADMAP 2.175, as export.py
            SX._count_guess(counters, head.get("guess"), False)
            if condensed:
                counters["notes_doubled_to_condensed_slot"] += 1
            if head.get("tied_to_next"):
                counters["ties"] += 1
            # ⚠️⚠️ THE MUSICXML SIDE'S OWN COUNTER, NOT REUSED HERE, FOR A
            # REASON WORTH RECORDING RATHER THAN HIDING. `staged.export.
            # _measure_events_xml` counts `len(head.get("articulations"))`
            # PER HEAD, because `_mxl_note` writes one `<articulations>`
            # block per NOTEHEAD of a chord -- "each member of a chord
            # wears its own staccato", its own comment says. `_legacy.
            # _lily_event`'s chord branch instead appends ONE suffix to the
            # WHOLE `<...>` bracket, built from `event.get("articulations")`
            # -- the DEDUPLICATED, event-level list `voicing.group_chords_
            # in_measure` hoists. So where two or more members of one chord
            # carry the SAME (or overlapping) mark, MusicXML writes several
            # elements and LilyPond writes one -- a real, inherited
            # limitation of the reused renderer, not a counting bug, and
            # `report["lilypond"]["articulation_marks_collapsed_per_chord"]`
            # is where it is surfaced rather than silently swallowed.
            counters["articulation_marks_on_chord_members"] += len(
                head.get("articulations") or ())
        counters["articulations"] += ev.get(
            "_lily_artic_event_level", len(ev.get("articulations") or ()))
        # ROADMAP 2.109: the marks ledger, per rendered event.
        _heads_marks = _head_mark_count(ev)
        _event_marks = list(ev.get("articulations") or ())
        _unspelled = [k for k in _event_marks
                      if k not in _legacy._LILY_ARTICULATION]
        counters["articulations_in_musicxml"] += _heads_marks
        counters["articulations_expected_written"] += (
            len(_event_marks) - len(_unspelled))
        counters["articulations_dropped:one_mark_per_chord_in_lilypond"] += (
            _heads_marks - len(_event_marks))
        counters["articulations_dropped:kind_without_lilypond_syntax"] += len(
            _unspelled)
        for orn in (ev.get("ornaments") or ()):
            kind = (orn or {}).get("kind")
            if kind in _legacy._LILY_ORNAMENT:
                counters["ornaments"] += 1
            else:
                # ⚠️ THE ONE MARK `_lily_event` HAS NO SYNTAX FOR. Counted
                # here rather than swallowed inside `_legacy._lily_event`,
                # which silently skips any ornament kind not in its own
                # table — see `_LILY_ONLY_DROPS`.
                counters["ornaments_not_renderable"] += 1
        if ev.get("fermata"):
            counters["fermatas"] += 1
        for _num, kind in (ev.get("slur_states") or ()):
            if kind != "stop":
                counters["slurs"] += 1
        for _num, kind in (ev.get("wedge_states") or ()):
            if kind != "stop":
                counters["wedges"] += 1


def _collect_bars(rec: SX.Record, part: Sequence[SX.StaffRun],
                  offsets: Optional[Dict[Tuple[int, int], int]],
                  spans: Optional[Sequence[Tuple[Tuple[int, int], int]]],
                  meters: Dict[Tuple[int, int], Any],
                  counters: Dict[str, int],
                  divisions: int,
                  drops: Optional[Any] = None,
                  held_systems: Optional[set] = None,
                  mark_unsized: bool = False,
                  ) -> Tuple[List[_Bar], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """This part's bars in DOCUMENT order, plus the two LilyPond "lanes" a
    hairpin plan is built over.

    ⚠️ `_tacet_walk`, NOT A SECOND JOIN. It is `staged.export`'s own function,
    called on the SAME `offsets`/`spans` the MusicXML exporter computed —
    reusing rather than re-deriving is what keeps a tacet span's bar COUNT
    identical between the two files (ROADMAP.md 3.1's own requirement: the
    two note sequences must agree, and a part with a different bar count in
    each file could never satisfy that even if every pitch matched).

    Reach — a LANE is the sequence of events one LilyPond `Voice` context
    will see: `lane0` is every single-voice bar's events plus every
    two-voice bar's FIRST stream, `lane1` is every two-voice bar's SECOND
    stream. `_lily_wedge_plan` is later run once per lane, exactly as
    `tools.omr.export._lily_staff_block` runs it once per lane across a
    whole staff — the difference is that a lane here spans the whole PART,
    not one system.

    ⚠️⚠️ ROADMAP 3.5, AND IT WAS FOUND HANDING THIS BRIEF: before this,
    NOTHING in this module read `staged.export._bar_holds_out` at all --
    roadmap 2.8's hold-out existed only on the MusicXML side, so a bar whose
    durations do not add up to the meter was written here as its own
    (possibly wrong) notes, unmarked, the exact gap this roadmap item exists
    to close. `divisions` (`SX._divisions(parts)`, the SAME function and the
    SAME `parts` the MusicXML exporter calls it over) exists ONLY so this
    arithmetic check can share MusicXML's ruler; it names no duration in the
    `.ly` text LilyPond itself never needs one.

    ⚠️ `in_force` IS THE LILYPOND TWIN OF `_part_xml`'s OWN VARIABLE: the
    meter the ASSEMBLED SCORE is currently declaring, which a bar whose own
    system never settled one is judged and SIZED against -- never the 4.0
    fallback `_lily_measure_rest(None)`/`_mxl_empty_measure(None, ...)` both
    reach for. It is updated on EVERY bar (tacet included: a part's leading
    system can be tacet, and `_staff_block` writes `\\time` for a tacet bar
    exactly as it does for a real one), never only where the emitted
    `\\time` actually changes -- the two are equivalent in the end (a
    `\\time` re-stated at an unchanged value is silent noise, never a wrong
    answer) and this is the simpler rule to read back.
    """
    partial_mode = SX.partial_bars_mode()
    bars: List[_Bar] = []
    lane0: List[Dict[str, Any]] = []
    lane1: List[Dict[str, Any]] = []
    in_force: Optional[Dict[str, Any]] = None
    for sys_key, maybe_run, sys_bars in SX._tacet_walk(part, offsets, spans):
        if maybe_run is None and held_systems and sys_key in held_systems:
            # ROADMAP 2.527: the twin of `staged.export._held_out_span` -- the join held this part's staff out here, so every bar is
            # UNREAD (red), never a tacet rest; clef and key are the part's last ones (it states none of its own).
            sys_meter = meters.get(sys_key)
            last = bars[-1] if bars else None
            clef = last.clef if last is not None else (part[0].clef if part else None)
            key = last.key if last is not None else (SX._key_dict(part[0].fifths) if part else None)
            for i in range(sys_bars):
                meter = SX._meter_dict(meter_at(sys_meter, i)) or in_force
                bars.append(_Bar("empty", meter, clef, key, reason=SX.UNREAD_BAR_MARK_REASON_UNREAD))
                counters["bars_unread_held_out_system"] += 1
                if meter is not None:
                    in_force = meter
            continue
        if maybe_run is None:
            sys_meter = meters.get(sys_key)
            for i in range(sys_bars):
                meter = SX._meter_dict(meter_at(sys_meter, i))
                if meter is None and mark_unsized:
                    # ROADMAP 2.551: the twin of `staged.export._pad_tacet_span`'s `unsized_unread` -- the bar stands, UNREAD (red),
                    # sized by the meter in force; clef and key are the part's last ones (it states none of its own).
                    last = bars[-1] if bars else None
                    clef = last.clef if last is not None else (part[0].clef if part else None)
                    key = last.key if last is not None else (SX._key_dict(part[0].fifths) if part else None)
                    bars.append(_Bar("empty", in_force, clef, key, reason=SX.UNREAD_BAR_MARK_REASON_UNREAD))
                    counters["tacet_bars_unread_without_meter"] += 1
                    continue
                if meter is None:
                    # ⚠️ NOT WRITTEN, exactly as `staged.export._pad_tacet_
                    # span` refuses: a MusicXML rest -- and a LilyPond one --
                    # needs a LENGTH, and inventing 4.0 quarters for a bar we
                    # never read a meter on is a guess dressed as silence.
                    counters["tacet_bars_not_padded_without_meter"] += 1
                    continue
                bars.append(_Bar("tacet", meter))
                counters["tacet_bars_padded"] += 1
                in_force = meter
            continue

        run = maybe_run
        key = SX._key_dict(run.fifths)
        key_as_read = key_only_as_read_enabled()
        condensed = bool(run.condensed_from)
        # ⚠️ ROADMAP 2.12k. Computed ONCE per run, the SAME call MusicXML's
        # `_part_xml` makes -- `None` on every staff but the system's own
        # first and on every system whose meter was not abstained this way.
        meter_return_cell = SX._meter_return_marker(rec, run)
        meter_unread_cell = SX._meter_unread_marker(rec, run)       # ROADMAP 2.348 (a)
        _run_first_bar = len(bars)
        for i in range(run.n_measures):
            meter = SX._meter_dict(meter_at(run.meter, i))
            # ⚠️⚠️ ROADMAP 2.8/3.5: THE METER A READER OF THIS FILE SEES, not
            # always the one this bar's own system filed -- see the
            # docstring's `in_force` paragraph. Computed BEFORE the branches
            # below so every one of them judges and sizes against the same
            # answer `_part_xml` would.
            judged = meter if meter is not None else in_force
            if meter is not None:
                in_force = meter
            cell = run.cells.get(i)
            # ROADMAP 2.593 r7 (`OMR_CLEF_CHANGE_BAR_FROM_ITS_INK`): the clef of each bar, the changes read inside the line included (the MusicXML's
            # `_clef_at_bar`), and a change printed after some of the bar's marks written after them; OFF: the line's header clef, as before
            _ink_clef = SX.clef_bar_from_ink_enabled()
            _clef_i = SX._clef_at_bar(run, i) if _ink_clef else run.clef
            _clef_mid = (run.clef_mid_bar or {}).get(i) if _ink_clef else None
            # ROADMAP 2.314 r4: the SAME per-bar decline `_part_xml` makes, so the two files cannot disagree
            SX.one_chord.bar_declines(False)
            SX.one_chord.bar_declines(SX._two_stems_declined(rec, run, i, cell, judged, divisions))
            directions = tuple(cell.directions) if cell else ()
            events = SX._events(cell)
            # ROADMAP 2.98: the same lone-whole-rest-is-the-bar sizing the
            # MusicXML path makes, from the ONE copy, so the two files cannot
            # disagree about which bars were held.
            if events:
                _sized = SX._lone_whole_rest_is_the_bar(events, judged)
                if _sized is not None:
                    events = _sized
            _hoist_fermata(events)
            _merge_dot_role_marks(events)
            _clef_after = _clef_mid[0] if (_clef_mid and events and SX.mark_clef_after(events, _clef_mid)) else None

            if not events:
                # ⚠️ AN EVENTLESS BAR IS A BAR WE READ NOTHING IN, not a bar
                # we read silence in. Sized by `judged`, NOT `meter` --
                # `_lily_measure_rest(None)` falls back to 4.0 quarters, and
                # a part whose own system never settled a meter but whose
                # file has already declared 3/4 must not contradict its own
                # declaration by writing a whole rest there (the identical
                # repair 2.8 made on the MusicXML side).
                counters["empty_bars_padded"] += 1
                counters["empty_bars_padded_without_meter"] += (
                    1 if judged is None else 0)
                bars.append(_Bar("empty", judged, _clef_i, key,
                                 directions=directions, condensed=condensed,
                                 reason=SX.UNREAD_BAR_MARK_REASON_UNREAD))
                continue

            # ⚠️⚠️ ROADMAP 2.8/3.5: COMPUTED BEFORE THE LONE-MEASURE-REST
            # CHECK BELOW, AND THAT ORDER IS SAFE RATHER THAN INCIDENTAL.
            # `_bar_holds_out` treats a lone measure rest as automatically
            # filling the bar (CLAUDE.md §10: a whole rest means the BAR) —
            # it can never itself be held out — so testing it first cannot
            # change which bars take that branch; it only adds the ONE
            # check `_part_xml` already makes for every bar with events,
            # single- or two-voice alike. `streams` is computed once here
            # and reused below rather than asking `_voice_split` twice.
            streams = SX._voice_split(rec, run, i, events)
            if streams is not None and SX.one_chord.stems_apart_enabled():
                # ROADMAP 2.314 r5 rule A: every split bar is placed in time, as `_part_xml` does (`SX._two_stems_streams`)
                # ROADMAP 2.314 r3: the SAME placement `_part_xml` makes (a voice's unprinted stretch is a skip); the round-2 rest-once
                # step is MusicXML's alone where this declines, as before
                _timed = SX._place_voices_in_time(streams, judged, divisions, cell.unplaced if cell else (), counters)
                if _timed is not None:
                    streams = _timed
            # ROADMAP 2.773 (none with it OFF): the MusicXML twin's bar rest where no meter is declared, from the ONE copy
            events, streams = SX._bar_rest_without_a_meter(rec, run, events, streams, judged, divisions, counters)
            held = SX._bar_holds_out(events, streams, divisions, judged)
            # ⚠️ ROADMAP 2.117, THE LILYPOND TWIN of `_part_xml`'s branch: the
            # SAME planner (`SX._partial_bar_plan`), so the two files cannot
            # disagree about which bars were kept in part.
            partial = None
            if held is not None and partial_mode != "off" and not condensed:
                partial = SX._partial_bar_plan(
                    events, streams, divisions, judged,
                    cell.unplaced if cell else ())
                counters["partial_plan_ok" if partial["ok"]
                         else "partial_plan_held:" + str(partial["why"])] += 1
            if partial is not None and partial["ok"] and partial_mode == "on":
                counters["bars_partial"] += 1
                counters["notes_in_partial_gaps"] += partial["gap_rows"]
                counters["notes_written_in_partial_bars"] += (
                    partial["written_rows"])
                counters["unread_bar_marks_written"] += 1
                if drops is not None:
                    for _ in range(partial["gap_rows"]):
                        drops(SX._GAP_REFUSAL, run.page, run.system)
                SX._mark_kept_onsets(partial)
                _note_unwritten_marks(
                    counters, SX._held_bar_marks(partial["unwritten"]),
                    "unread_gap_in_partial_bar")
                pieces = []
                for p in partial["streams"]:
                    if p["status"] == "complete":
                        pieces.append([("events", p["events"])])
                        continue
                    pieces.append([
                        ("events", p["pre"]),
                        ("gap", _lily_gap_text(p["gap_units"], divisions)),
                        ("events", p["suf"])])
                    counters["unread_gaps_written"] += 1
                written_by_voice = [
                    [e for kind_, v in pc if kind_ == "events" for e in v]
                    for pc in pieces]
                lane0.extend(written_by_voice[0])
                if len(written_by_voice) > 1:
                    lane1.extend(written_by_voice[1])
                    counters["two_voice_bars"] += 1
                    shared_rests = [
                        e for e in written_by_voice[1]
                        if e.get("kind") == "rest"
                        and any(e is other for other in written_by_voice[0])]
                    counters["rests_duplicated_across_voices"] += len(
                        shared_rests)
                    counters["fermatas_duplicated_across_voices"] += sum(
                        1 for e in shared_rests if e.get("fermata"))
                bars.append(_Bar("partial", meter, _clef_i, key,
                                 directions=directions, pieces=pieces,
                                 condensed=condensed,
                                 where=(run.page, run.system, run.staff, i)))
                continue
            # ⚠️ ROADMAP 2.173: the LILYPOND TWIN of `_part_xml`'s red bar.
            # The SAME predicate, so the two files cannot disagree about
            # which bars are written red.
            red = None
            if SX._red_bar_applies(held):
                red = {"words": SX._red_bar_words(held),
                       "want": Fraction(held["want_units"], divisions) / 4,
                       "voices": [Fraction(v["units"], divisions) / 4
                                  for v in held["voices"]],
                       "meter": judged}
                counters["bars_written_red"] += 1
                counters["notes_written_in_red_bars"] += SX._bar_event_rows(
                    events)
                held = None
            if held is not None:
                # ⚠️ THE SAME BRANCH SHAPE AS THE EVENTLESS CASE ABOVE, AND
                # FOR THE SAME REASON (CLAUDE.md rule 8): a bar we could not
                # read to its meter is a bar we could not read. Nothing pads,
                # trims or re-times it.
                counters["bars_held_out_sum"] += 1
                _note_unwritten_marks(counters, SX._held_bar_marks(events),
                                      "bar_held_out_by_sum")
                if condensed:
                    # ⚠️ MIRRORS `staged.export`'s own condensed case: a
                    # doubled Contrabass copy holds ink the log recorded
                    # once, so counting a second refusal for it would charge
                    # the balance for a row that does not exist.
                    counters["bars_held_out_sum_on_a_doubled_staff"] += 1
                else:
                    n_rows = SX._bar_event_rows(events)
                    counters["notes_held_out_sum"] += n_rows
                    # ⚠️ ROADMAP 2.64: THE SAME `_drop` DISCIPLINE THE
                    # MUSICXML RENDER USES (`export._part_xml`, `drops=`).
                    # Until 2026-10-07 the notes a held bar refused were
                    # counted here and reached `dropped` NOWHERE, so this
                    # exporter's `notes_not_written_total` was the
                    # build-time figure alone -- smaller than the MusicXML
                    # sidecar's for the same record -- and no equality
                    # noticed. A caller passing None gets the hold-out
                    # without the accounting, as `_part_xml` says of its
                    # own default: right only for a test not reading it.
                    if drops is not None:
                        for _ in range(n_rows):
                            drops(SX._BAR_SUM_REFUSAL, run.page, run.system)
                bars.append(_Bar("empty", judged, _clef_i, key,
                                 directions=directions, condensed=condensed,
                                 reason=SX._BAR_SUM_REFUSAL))
                continue

            # ROADMAP 2.345: the LILYPOND TWIN of `_part_xml`'s 2.333 spot mark -- the SAME gates (a bar that adds up and is not written red or in
            # part, on a staff that is not a doubled copy, mode `spot`), so the two files cannot disagree about which bars carry it
            if (red is None and cell is not None and cell.dropped_heads and not condensed
                    and SX.dropped_head_marks_mode() == "spot"):
                _attach_dropped_head_spots(cell.dropped_heads, streams, events)
            if red is None and cell is not None and not condensed and SX._snw.enabled():
                _attach_seen_mark_words(SX._snw.seen_marks_of(cell), streams, events)       # ROADMAP 2.640 (LANDED ON 2026-12-24): the MusicXML twin's red words
            if cell is not None and not condensed:
                _attach_seen_mark_words(SX._ink_end.solid_marks_of(cell), streams, events)      # ROADMAP 2.736 (none with it OFF): in a bar written red too

            if (len(events) == 1 and events[0].get("kind") == "rest"
                    and (events[0].get("rest") or {}).get("measure_rest")
                    and not events[0].get("bar_rest_without_a_meter")):      # ROADMAP 2.773: no meter to size `_Bar` by -- written as its event (r2.), with its colour
                # ⚠️ THE WHOLE-REST-MEANS-THE-BAR CONVENTION, READ OFF THE
                # SAME FLAG `staged.export._rest_xml` READS -- not re-derived
                # from bar SHAPE the way `tools.omr.export._is_lone_measure_
                # rest` does. `adjudicate_duration` / `consequences.size_
                # measure_rest` already decided this rest stands for the
                # bar; a shape heuristic here would be a second, independent
                # opinion the two files could disagree about.
                counters["measure_rests_read"] += 1
                if condensed:
                    counters["notes_doubled_to_condensed_slot"] += 1
                bars.append(_Bar(
                    "empty",
                    judged if carried_meter_rest_enabled() else meter,
                    _clef_i, key, directions=directions,
                    condensed=condensed,
                    fermata=bool(events[0].get("fermata")),
                    spot_words=tuple(events[0].get("unread_spot_words") or ()), clef_after=_clef_after))
                continue

            # ⚠️ `streams` IS ALREADY COMPUTED, ABOVE, FOR THE HOLD-OUT CHECK
            # -- reused here rather than asking `_voice_split` a second time
            # over the same bar.
            # ⚠️ ROADMAP 2.12k. `is` comparison against `None`, not truthy --
            # cell 0 must be able to carry the marker too if a future rule
            # ever names it (`METER_RETURN_MARK_CELL` is 1 today, not 0, but
            # nothing here should assume that).
            meter_return = (meter_return_cell is not None
                           and i == meter_return_cell)
            if meter_return:
                counters["meter_returns_not_read"] += 1

            if directions and SX._mark_place.enabled():      # ROADMAP 2.715: each mark at its note, by the ONE placement the MusicXML writer uses
                directions = tuple(SX._mark_place.attach(rec, run, cell, events, streams))
            if streams is None:
                lane0.extend(events)
                bars.append(_Bar("single", meter, _clef_i, key,
                                 events=events, directions=directions,
                                 condensed=condensed,
                                 meter_return=meter_return, red=red,
                                 where=((run.page, run.system, run.staff, i)
                                        if red else None)))
                continue

            counters["two_voice_bars"] += 1
            v1, v2 = streams
            lane0.extend(e for e in v1 if e.get("kind") not in SX._NOT_A_PRINTED_MARK)
            lane1.extend(e for e in v2 if e.get("kind") not in SX._NOT_A_PRINTED_MARK)
            shared_rests = [e for e in v2 if e.get("kind") == "rest"
                            and any(e is other for other in v1)]
            if not run.condensed_from:      # ROADMAP 2.175: a doubled copy's rests are subtracted as doubled already
                counters["rests_duplicated_across_voices"] += len(shared_rests)
            counters["fermatas_duplicated_across_voices"] += sum(
                1 for e in shared_rests if e.get("fermata"))
            bars.append(_Bar("two_voice", meter, _clef_i, key,
                             streams=(v1, v2), directions=directions,
                             condensed=condensed, meter_return=meter_return,
                             red=red,
                             where=((run.page, run.system, run.staff, i)
                                    if red else None)))
        if meter_unread_cell is not None:
            # ROADMAP 2.348 (a): the run's bars are appended one per cell, in order, by every branch above (a run that holds
            # fewer is an error here, never a mark on the wrong bar); the first bar of the run takes the mark, whatever kind it is
            if len(bars) - _run_first_bar != run.n_measures or run.n_measures < 1:
                raise SX.Unbalanced(
                    "lilypond: run page %d system %d staff %d wrote %d bars for %d cells; the unread-meter mark has no bar to sit on"
                    % (run.page, run.system, run.staff, len(bars) - _run_first_bar, run.n_measures))
            bars[_run_first_bar + meter_unread_cell].meter_unread = True
            counters["meters_not_read"] += 1
        if len(bars) - _run_first_bar == run.n_measures:
            for _j, _b in enumerate(bars[_run_first_bar:]):          # ROADMAP 2.544 r2 (0 on every bar with the switch off)
                _b.written_voice = getattr(run.cells.get(_j), "written_voice", 0)
        if SX.bar_rest_with_no_meter_enabled():
            _q = SX._system_bar_length(rec, run.page, run.system)[0]
            for _b in bars[_run_first_bar:]:
                _b.timing_q = _q if _b.meter is None else None
        if run.held_neighbours and len(bars) > _run_first_bar:
            bars[_run_first_bar].held_neighbours = tuple(run.held_neighbours)       # ROADMAP 2.738 (c) (none with it OFF)
        if SX.header_clef_guessed_at(run, 0) and len(bars) > _run_first_bar:
            # ROADMAP 2.481: the run's header clef rests on no clef mark read -- its first bar says so in blue (as MusicXML does)
            bars[_run_first_bar].clef_guess = True
        if key_as_read and len(bars) - _run_first_bar == run.n_measures:
            # ROADMAP 2.648: the key of each bar is the one the record holds there (`SX._key_at_bar`, the MusicXML's own function): the
            # header key, then each change printed inside the line. A key nobody read is None, never C major.
            for _j, _b in enumerate(bars[_run_first_bar:]):
                _fifths, _kmark = SX._key_at_bar(run, _j)
                _b.key = SX._key_dict(_fifths)
                if _fifths is None:
                    # the line's own first bar says it once (as a filled key does); after an unread CHANGE every bar says it (as MusicXML does)
                    if _kmark == "unread" or _j == 0:
                        _b.key_mark = "unread"
                elif _kmark == "guessed" and _j in (run.key_mark_from_bar or {}):
                    _b.key_mark = "guessed"
        if SX.header_key_filled_at(run, 0) and len(bars) > _run_first_bar:
            # ROADMAP 2.628 r2: the run's header key was filled in, not read -- its first bar says so in blue (as MusicXML does)
            bars[_run_first_bar].key_guess = True
    SX.one_chord.bar_declines(False)
    return bars, lane0, lane1


_TWEAK = "\\tweak color #guessedColor "


def _retouch_marks(ev: Dict[str, Any], dyn: str,
                   wedges: Dict[int, str]) -> str:
    """`_retouch_marks_plain`, then ROADMAP 2.719 (absent with the switch OFF): a doubtful trill drawn blue on the mark, as the MusicXML draws it."""
    text = _retouch_marks_plain(ev, dyn, wedges)
    if "trill" in (ev.get("_lily_guessed_marks") or ()):
        text = text.replace("\\trill", "-\\tweak color #guessedColor \\trill", 1)
    return text


def _retouch_marks_plain(ev: Dict[str, Any], dyn: str,
                         wedges: Dict[int, str]) -> str:
    """`_legacy._lily_event` plus ROADMAP 2.109's two changes to it: the bar's
    dynamics (inserted BEFORE the hairpin suffix -- `c4\\p\\<`, never
    `c4\\<\\p`) and a BLUE articulation where the head carrying it is a
    GUESS (the MusicXML colours the whole `<note>`). An event with neither is
    the legacy text byte for byte."""
    wsuf = wedges.get(id(ev), "")
    marks = [k for k in (ev.get("articulations") or ())
             if k in _legacy._LILY_ARTICULATION]
    guessed = any(SX.note_is_drawn_blue(h) for h in (ev.get("noteheads") or ())
                  if SX._merged_articulations(h))
    own = set() if guessed else set(ev.get("_lily_guessed_marks") or ()) & set(marks)      # ROADMAP 2.719: only the doubtful mark is blue, not its note's others
    if not marks or not (guessed or own) or ev.get("kind") == "rest":
        if not dyn:
            return _legacy._lily_event(ev, wedges)
        return _legacy._lily_event(ev, None) + dyn + wsuf
    core = _legacy._lily_event(ev, None)
    bare = _legacy._lily_event(dict(ev, articulations=[]), None)
    i = 0
    while i < len(bare) and core[i] == bare[i]:
        i += 1
    a_len = len(core) - len(bare)
    plain = "".join(_legacy._LILY_ARTICULATION[k] for k in marks)
    if a_len != len(plain) or core[i:i + a_len] != plain:
        return core + dyn + wsuf
    blue = "".join(("" if own and k not in own else "-\\tweak color #guessedColor ") + _legacy._LILY_ARTICULATION[k]
                   for k in marks)
    return core[:i] + blue + core[i + a_len:] + dyn + wsuf


def _attach_dropped_head_spots(dropped: Sequence[Dict[str, Any]], streams: Optional[Sequence[Sequence[Dict[str, Any]]]],
                               events: Sequence[Dict[str, Any]]) -> int:
    """ROADMAP 2.345: the LILYPOND TWIN of `_part_xml`'s 2.333 spot mark. The same place (`SX._dropped_head_place`: the voice nearest the head in x,
    the events left of it) and the same words (`SX.DROPPED_HEAD_SPOT_WORD`); the words ride the written event that STANDS at that onset (the
    one after the events to its left; the last, where it stands after them all), as `unread_spot_words`, drawn by `_unread_marks_suffix`.
    No note, rest or time is written for the dropped head. Returns how many were placed (a voice with nothing printed to carry them places none)."""
    voices = list(streams) if streams is not None else [events]
    placed = 0
    for d in dropped:
        ordered, left = SX._dropped_head_place(d, voices)
        for ev in ordered[left:] + ordered[:left][::-1]:
            if ev.get("kind") not in SX._NOT_A_PRINTED_MARK:
                ev.setdefault("unread_spot_words", []).append(SX.DROPPED_HEAD_SPOT_WORD)
                placed += 1
                break
    return placed


def _attach_seen_mark_words(seen: Sequence[Dict[str, Any]], streams: Optional[Sequence[Sequence[Dict[str, Any]]]],
                            events: Sequence[Dict[str, Any]]) -> int:
    """ROADMAP 2.640: the LILYPOND TWIN of `_part_xml`'s red word for a mark seen and not written -- the same place (`SX._dropped_head_place`)
    and the same word (`seen_not_written.word_of`), riding the written event that stands at that onset as `seen_mark_words`. Nothing else written."""
    voices = list(streams) if streams is not None else [events]
    placed = 0
    for d in seen:
        ordered, left = SX._dropped_head_place(d, voices)
        for ev in ordered[left:] + ordered[:left][::-1]:
            if ev.get("kind") not in SX._NOT_A_PRINTED_MARK:
                ev.setdefault("seen_mark_words", []).append(d["word"])
                placed += 1
                break
    return placed


def _red_words_markup(words: Sequence[str]) -> str:
    return "".join('^\\markup { \\with-color #red "%s" }' % _ly_escape(w) for w in words)


def _unread_marks_suffix(ev: Dict[str, Any], counters: Optional[Dict[str, int]]) -> str:
    """ROADMAP 2.345, the LILYPOND TWIN of the MusicXML red words that name an unread note: 2.343's `tie|slur|arc from|to unread note` /
    `arc: tie or slur unread` (`unread_arc_words`, set on the heads by `export._mark_half_written_arcs`, the same words read, never re-listed)
    and 2.333's `unread note` spot (`unread_spot_words`). Red words above the event; no note, rest or time is written."""
    arc = list(dict.fromkeys(w for h in (ev.get("noteheads") or ()) for w in (h.get("unread_arc_words") or ())))
    from . import not_dropped as _ND      # ROADMAP 2.594 rule 2 (default ON since 2026-12-17): an arc left open, on a note with no arc -- the same words as the MusicXML
    arc += [w for w in _ND.open_arc_words(ev) if w not in arc]
    spot = list(ev.get("unread_spot_words") or ())
    seen = list(ev.get("seen_mark_words") or ())       # ROADMAP 2.640 (LANDED ON 2026-12-24; =0: never set)
    if counters is not None:
        counters["arcs_marked_for_an_unread_note"] = counters.get("arcs_marked_for_an_unread_note", 0) + len(arc)
        counters["dropped_head_spots_marked"] = counters.get("dropped_head_spots_marked", 0) + len(spot)
        if seen:
            counters["seen_mark_words_written"] = counters.get("seen_mark_words_written", 0) + len(seen)
    return _red_words_markup(arc + spot + seen)


def _tweak_first(text: str, ch: str) -> str:
    """ROADMAP 2.593 r8: `-\\tweak color #guessedColor` before the first `ch` (`~` a tie, `(` a slur start) the legacy text writes as a
    post-event -- outside any `{...}` markup and any quoted text, never an escaped `\\(`. The text unchanged where there is none."""
    depth, quoted = 0, False
    for i, c in enumerate(text):
        if c == '"' and (i == 0 or text[i - 1] != "\\"):
            quoted = not quoted
        elif quoted:
            continue
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif c == ch and depth == 0 and (i == 0 or text[i - 1] != "\\"):
            return text[:i] + "-\\tweak color #guessedColor " + text[i:]
    return text


def _lily_event_marked(ev: Dict[str, Any], wedges: Dict[int, str],
                       dyns: Optional[Dict[int, str]] = None,
                       counters: Optional[Dict[str, int]] = None,
                       plain: bool = False) -> str:
    """`_lily_event_status`, then the red words that name an unread note (ROADMAP 2.345; `_unread_marks_suffix`)."""
    for n_, h_ in enumerate(ev.get("noteheads") or ()):
        if isinstance(h_, dict) and h_.get(SX.FOUND_BY_THE_PAGE):
            # ROADMAP 2.603 r4: the MusicXML twin (`export._measure_events_xml`): every tie and slur on a found head's note is a guess, drawn blue
            # below -- the same carrier, the same one function, so the two files never disagree on an arc's colour
            h_["guess"] = SX._with_found_head_arcs(h_, ev if n_ == 0 else None, counters)
    text = _lily_event_status(ev, wedges, dyns, counters, plain)
    if ev.get("kind") in SX._NOT_A_PRINTED_MARK:
        return text
    if _NW.enabled():
        # ROADMAP 2.642 (`OMR_WRITE_THE_MARKS_THAT_HAD_NO_WRITER`, LANDED ON 2026-12-24): the slash read on this note's stem, as the MusicXML writes it
        text = _NW.with_slash_tremolo(text, ev, counters)
    blue = ""
    if not plain:
        # ROADMAP 2.593 r8: a tie or slur whose kind follows a guessed note is DRAWN blue (a LilyPond tie or slur is one object, coloured at its
        # start): `-\tweak color` on the first `~` / `(` the legacy text wrote after the note
        kinds = {k_ for h in (ev.get("noteheads") or ()) for k_, role_, _r in SX.arc_guess_ends(h.get("guess")) if role_ == "start"}
        if "tie" in kinds:
            text = _tweak_first(text, "~")
        if "slur" in kinds:
            text = _tweak_first(text, "(")
    if any(SX.arc_guess_starts(h.get("guess")) for h in (ev.get("noteheads") or ())):
        # ROADMAP 2.593 r7: the MusicXML's blue words at the first note of an arc whose kind follows a guessed note (the notes are blue as guesses)
        blue = "".join('^\\markup { \\with-color #guessedColor "%s" }' % _ly_escape(w)
                       for w in SX.arc_guess_start_words(h.get("guess") for h in (ev.get("noteheads") or ())))          # (ROADMAP 2.608: each arc's own words)
    clef = (" \\clef %s" % _legacy._clef_to_lily(ev["clef_after"])) if ev.get("clef_after") else ""      # ROADMAP 2.593 r7: after this event's ink
    if SX.unread_slur_numbers(ev):
        # ROADMAP 2.595 r3 (`OMR_ARC_UNREAD_KIND_DRAWN`): an arc whose kind is unread starts here -- drawn dashed in the unread red (the MusicXML twin:
        # `export._dashed_unread_slurs`); the colour is the export's own constant, not a new red
        hx = SX.UNREAD_BAR_MARK_COLOR.lstrip("#")
        rgb = " ".join("%.3f" % (int(hx[k:k + 2], 16) / 255.0) for k in (0, 2, 4))
        text = "\\once \\slurDashed \\once \\override Slur.color = #(rgb-color %s) " % rgb + text
        if counters is not None:
            counters["arcs_kind_unread_drawn"] = counters.get("arcs_kind_unread_drawn", 0) + 1
    elif SX.seen_slur_numbers(ev):
        # ROADMAP 2.621 (`OMR_ARC_SEEN_NOT_JOINED_DRAWN`): an arc line seen and not joined starts here -- drawn dashed in the GUESS blue (the MusicXML twin:
        # `export._dashed_seen_slurs`), its words in blue; where an unread red arc starts at the same event the red one above holds the slur's colour
        text = "\\once \\slurDashed \\once \\override Slur.color = #guessedColor " + text
        if counters is not None:
            counters["arcs_seen_not_joined_drawn"] = counters.get("arcs_seen_not_joined_drawn", 0) + 1
    seen_words = [str(g.get("word") or "") for h in (ev.get("noteheads") or ()) for g in (h.get("seen_arc_words") or ())]
    if seen_words and not plain:
        blue += "".join('^\\markup { \\with-color #guessedColor "%s" }' % _ly_escape(w) for w in dict.fromkeys(seen_words))
    return text + _unread_marks_suffix(ev, counters) + blue + clef


def _head_is_blue(head: Dict[str, Any], text: str) -> bool:
    """`SX.note_is_drawn_blue`, and (ROADMAP 2.761) still blue where a curve this head STARTS is not written in the event's `text` (no `~`, no `(`):
    `_lily_event_marked` colours the curve there, and a curve's doubt is never lost. An end it only stops is coloured on the note that starts it."""
    if not head.get("guess"):
        return False
    if SX.note_is_drawn_blue(head):
        return True
    return any(role == "start" and _tweak_first(text, "~" if k == "tie" else "(") == text
               for k, role, _run in SX.arc_guess_ends(head["guess"]))


def _lily_event_status(ev: Dict[str, Any], wedges: Dict[int, str],
                       dyns: Optional[Dict[int, str]] = None,
                       counters: Optional[Dict[str, int]] = None,
                       plain: bool = False) -> str:
    """`_legacy._lily_event`, with a GUESSED symbol drawn in the guess colour.

    ROADMAP 2.103. The frozen legacy renderer is called UNCHANGED and its
    text is only prefixed: a rest takes `\\once \\override Rest.color`, a
    single note `\\tweak color` (which reaches the NoteHead only), and a
    chord tweaks just the GUESSED heads inside the `<...>`, so a read head
    beside a guessed one stays black. A READ event returns the legacy text
    byte for byte.
    """
    if ev.get("kind") in SX._NOT_A_PRINTED_MARK:
        # ROADMAP 2.314 r3: this voice prints nothing here -- an invisible skip of the stretch (MusicXML `<forward>`), never a rest
        # ROADMAP 2.323: a unison's not-printed copy is the same skip -- the engraved page shows the one printed mark, spacing unchanged
        frac = Fraction(int(ev["units"]), _forward_divisions(ev)) / 4
        return "s1*%d/%d" % (frac.numerator, frac.denominator)
    text = _retouch_marks(ev, (dyns or {}).get(id(ev), ""), wedges)
    if counters is not None:
        counters["articulations_written"] += len(_ARTIC_TOKEN.findall(
            text.replace((dyns or {}).get(id(ev), "") or "\0", "", 1)))
    if plain:
        # ROADMAP 2.173: a red bar is drawn red whole -- a GUESSED event's
        # blue is not applied (its status stays in the data / coverage).
        return text
    if ev.get("kind") == "rest":
        if (ev.get("rest") or {}).get("guess"):
            return "\\once \\override Rest.color = #guessedColor " + text
        return text
    heads = [h for h in (ev.get("noteheads") or ())
             if _legacy._pitch_to_lily(h["pitch"]) is not None]
    # ROADMAP 2.761: a head whose only doubt is its tie or slur stays black (`_head_is_blue`; with the switch OFF, any guess)
    blue = [_head_is_blue(h, text) for h in heads]
    if not any(blue) or text.startswith("r"):
        return text
    if len(heads) == 1:
        return _TWEAK + text
    close = text.index(">")
    toks = text[1:close].split(" ")
    if len(toks) != len(heads):
        return text
    toks = [(_TWEAK + t) if b else t for t, b in zip(toks, blue)]
    return "<" + " ".join(toks) + text[close:]


def _lily_measure_marked(events: List[Dict[str, Any]],
                         wedges: Dict[int, str],
                         dyns: Optional[Dict[int, str]] = None,
                         counters: Optional[Dict[str, int]] = None,
                         plain: bool = False) -> str:
    """`_legacy._lily_measure` with `_lily_event_marked` -- the same tuplet
    run walk, the same join. Equal to the legacy text where nothing is
    guessed."""
    runs = {first: (last, ratio)
            for first, last, ratio in _legacy._tuplet_runs(events)}
    out: List[str] = []
    i = 0
    while i < len(events):
        run = runs.get(i)
        if run is None:
            out.append(_lily_event_marked(events[i], wedges, dyns, counters,
                                          plain))
            i += 1
            continue
        last, ratio = run
        inner = " ".join(_lily_event_marked(ev, wedges, dyns, counters, plain)
                         for ev in events[i:last + 1])
        out.append(f"\\tuplet {ratio['actual']}/{ratio['normal']} {{ {inner} }}")
        i = last + 1
    return " ".join(out)


def _meter_unread_prefix(bar: _Bar, counters: Dict[str, int]) -> str:
    """ROADMAP 2.348 (a): the red `meter?` mark above a system's first bar whose meter was never decided, or `""`. The same
    `\\mark` and the same word (`UNREAD_BAR_MARK_WORDS`) as `_meter_return_prefix`; written before ANY kind of bar (a held or
    empty bar included, which `_meter_return_prefix` never reaches)."""
    if not bar.meter_unread:
        return ""
    word = SX.UNREAD_BAR_MARK_WORDS[SX.METER_RETURN_NOT_READ_REASON]
    counters["meters_not_read_written"] += 1
    return f'\\mark \\markup {{ \\with-color #red "{_ly_escape(word)}" }} '


def _bars_in_one_context(bars: Sequence[_Bar], wedges: Dict[int, str]) -> None:
    """ROADMAP 2.544 r2 (nothing where no bar was moved: `OMR_TIED_BAR_KEEPS_ITS_VOICE` off). LilyPond draws a slur, a hairpin or a tie only inside one
    voice context. A bar the tied-bar rule put in the lower voice's context takes with it each ONE-VOICE bar beside it that a slur, a hairpin or a tie
    joins to it, so an arc that was drawn before is still drawn. The page looks the same (`\\oneVoice`); the MusicXML is not touched. Never a bar in two
    voices, never across one."""
    if not any(b.written_voice == 2 for b in bars):
        return
    group: List[_Bar] = []
    slurs: set = set()
    wedge = False

    def close() -> None:
        if any(b.written_voice == 2 for b in group):
            for b in group:
                b.written_voice = 2
        group.clear()

    joined = False
    for bar in bars:
        if bar.kind != "single" or not bar.events:
            close()
            slurs, wedge, joined = set(), False, False
            continue
        if not joined:
            close()
        group.append(bar)
        for ev in bar.events:
            for kind_now in ("stop", "start"):
                for num, kind in (ev.get("slur_states") or ()):
                    if kind == kind_now:
                        (slurs.add if kind == "start" else slurs.discard)(num)
            mark = wedges.get(id(ev), "")
            if mark:
                wedge = not mark.endswith("\\!")
        joined = bool(slurs) or wedge or any(h.get("tied_to_next") for h in (bar.events[-1].get("noteheads") or ()))
    close()


def _render_bar(bar: _Bar, wedges: Dict[int, str],
                counters: Dict[str, int]) -> str:
    prefix = _meter_unread_prefix(bar, counters)
    if bar.held_neighbours:         # ROADMAP 2.738 (c): LilyPond prints one mark at a moment, so the words share it (with the unread meter's where both stand)
        words = list(bar.held_neighbours) + ([SX.UNREAD_BAR_MARK_WORDS[SX.METER_RETURN_NOT_READ_REASON]] if bar.meter_unread else [])
        prefix = '\\mark \\markup { \\with-color #red "%s" } ' % _ly_escape("; ".join(words))
    text = _render_bar_body(bar, wedges, counters)
    if bar.written_voice == 2 and (bar.kind == "single" or (bar.kind == "partial" and len(bar.pieces or ()) == 1)):
        # ROADMAP 2.544 r2: the bar in the lower voice's own context (`\\\\` names its two voices "1" and "2"), so a tie into or out of it is drawn;
        # `\\oneVoice`: the bar is still printed as ONE voice -- its stems and rests stand as they did
        text = '\\context Voice = "2" { \\oneVoice ' + text[:-len(" |")] + " } |"
    return prefix + text


def _dyns_of(events: Sequence[Dict[str, Any]], voice: int, first: str, counters: Dict[str, int]) -> Dict[int, str]:
    """ROADMAP 2.715: the bar-start marks on the voice's first event, and each mark `mark_place.attach` hung on an event on THAT event."""
    out = {id(events[0]): first}
    for ev in events:
        if (ev.get("marks_here") or (None,))[0] == voice:
            out[id(ev)] = out.get(id(ev), "") + _direction_suffix(ev["marks_here"][1], counters, True)
    return out


def _render_bar_body(bar: _Bar, wedges: Dict[int, str],
                     counters: Dict[str, int]) -> str:
    # ROADMAP 2.109: the bar's dynamics, once, counted on the ledger. Written
    # on the first event of a bar this file writes as music (or on a decided
    # whole-bar rest), dropped -- by name -- from a bar it marks unread.
    if bar.kind in ("single", "two_voice"):
        dyn = _direction_suffix(bar.directions, counters, True)
    elif bar.kind == "empty" and bar.reason is None:
        dyn = _direction_suffix(bar.directions, counters, True)
    elif bar.kind == "partial":
        dyn = _direction_suffix(bar.directions, counters, False,
                                "bar_partly_unread")
    else:
        dyn = _direction_suffix(bar.directions, counters, False,
                                "bar_unread_or_held_out")
    if bar.kind in ("tacet", "empty"):
        rest = _legacy._lily_measure_rest(bar.meter)
        # ⚠️ `_lily_measure_rest` BUILDS A BARE REST DICT FROM THE METER
        # ALONE, so a fermata standing over a whole-bar measure rest (the
        # commonest carrier on an orchestral page, per CLAUDE.md's own
        # `_rest_xml` docstring) has nowhere to attach unless appended here
        # -- `_mxl_note`'s equivalent path takes `fermata=` directly.
        if bar.fermata:
            rest += "\\fermata"
            counters["fermatas"] += 1
        rest += dyn
        if bar.spot_words:
            rest += _red_words_markup(bar.spot_words)
            counters["dropped_head_spots_marked"] += len(bar.spot_words)
        if bar.reason is not None:
            # ⚠️⚠️ ROADMAP 3.5. THE MUSICXML TWIN: `staged.export.
            # _marked_empty_measure` colours the `<note>` and prepends a
            # `<direction>`; this colours the REST GROB and appends a
            # `^\markup` naming the same word, off the SAME table
            # (`SX.UNREAD_BAR_MARK_WORDS`) so the two files can never
            # disagree on the wording. `_lily_measure_rest` can return
            # EITHER a plain rest ("r2.", the `Rest` grob) or LilyPond's own
            # multi-measure notation ("R1*5/4", a DIFFERENT `MultiMeasureRest`
            # grob) depending on whether the bar's length reduces to a single
            # dotted value -- overriding the wrong one is silently a no-op,
            # so which grob applies is read off the token itself rather than
            # guessed from the meter a second time. CONVENTION ASSUMED: `red`
            # approximates MusicXML's `#D00000`, and Sean may rename either.
            # ⚠️ SEAN, 2026-10-14 (ROADMAP 2.117): *"use the bracket for held
            # bars too"* -- an invisible skip of the bar's length under a red
            # text-spanner bracket, NO rest glyph (a rest, even red, reads as
            # silence). The rest token above only sized the bar.
            word = SX.UNREAD_BAR_MARK_WORDS.get(bar.reason, bar.reason)
            counters["unread_bar_marks_written"] += 1
            beats = Fraction(_legacy._measure_rest_beats(bar.meter)
                             ).limit_denominator(64)
            return _lily_gap_text_quarters(beats, word) + " |"
        return rest + " |"
    prefix = _meter_return_prefix(bar, counters)
    if bar.kind == "partial":
        voices = []
        for pc in bar.pieces:
            txt = []
            for kind_, v in pc:
                if kind_ == "gap":
                    txt.append(v)
                elif v:
                    _tally(v, counters, bar.condensed)
                    txt.append(_lily_measure_marked(v, wedges, None, counters))
            voices.append(" ".join(txt))
        if len(voices) == 1:
            return prefix + voices[0] + " |"
        return f"{prefix}<< {{ {voices[0]} }} \\\\ {{ {voices[1]} }} >> |"
    if bar.red is not None:
        return prefix + _render_red_bar(bar, wedges, counters, dyn)
    if bar.kind == "single":
        _tally(bar.events, counters, bar.condensed)
        return prefix + _lily_measure_marked(
            bar.events, wedges, _dyns_of(bar.events, 1, dyn, counters), counters) + " |"
    # two_voice
    v1, v2 = bar.streams
    _tally(v1, counters, bar.condensed)
    _tally(v2, counters, bar.condensed)
    inner1 = _lily_measure_marked(v1, wedges, _dyns_of(v1, 1, dyn, counters), counters)
    inner2 = _lily_measure_marked(v2, wedges, _dyns_of(v2, 2, "", counters), counters)
    # ⚠️ PLAIN `<< {...} \\ {...} >>`, NOT `\\voiceOne`/`\\voiceTwo`. Legacy
    # picks the physical voice a lone stream belongs to from its STEM
    # DIRECTION (`_lone_voice_is_the_second`) — and `staged.export._place_
    # notes` never writes `stem_direction` onto a detection at all, so that
    # signal does not exist on this path. `Q.VOICES` names TWO STREAMS, not
    # an up/down convention, and forcing one would be a stem direction this
    # exporter has no evidence for. This is a per-bar polyphony block (valid
    # LilyPond inside a plain sequential expression) rather than the
    # STAFF-WIDE `<< \\new Voice {...} \\new Voice {...} >>` legacy builds,
    # because staged decides two-voice PER BAR (`Q.VOICES` is a `Kind.CELL`
    # verdict) and not per staff.
    return f"{prefix}<< {{ {inner1} }} \\\\ {{ {inner2} }} >> |"


#: ROADMAP 2.173 (Sean 2026-10-19: each note keeps ITS OWN status colour; the
#: BAR is red -- bracket + words).
_RED_SPAN = (
    # the words take NO horizontal room: a 50-character label under every red
    # bar tripled the page count (48 -> 146 on Litolff) when it did
    "\\once \\override TextScript.extra-spacing-width = #'(+inf.0 . -inf.0) "
    "\\once \\override TextSpanner.style = #'line "
    "\\once \\override TextSpanner.color = #red "
    "\\once \\override TextSpanner.direction = #UP "
    "\\once \\override TextSpanner.bound-details.left.text = "
    "\\markup { \\with-color #red \\draw-line #'(0 . -0.9) } "
    "\\once \\override TextSpanner.bound-details.right.text = "
    "\\markup { \\with-color #red \\draw-line #'(0 . -0.9) } "
    "\\once \\override TextSpanner.bound-details.left-broken.text = ##f ")


def _forward_divisions(ev: Dict[str, Any]) -> int:
    return int(ev.get("divisions") or 1)


def _lily_frac(frac: Fraction) -> str:
    return "%d/%d" % (frac.numerator, frac.denominator)


def _render_red_bar(bar: _Bar, wedges: Dict[int, str],
                    counters: Dict[str, int], dyn: str) -> str:
    """ROADMAP 2.173: a bar that does not add up, written as read.

    Every event keeps the value the record gave it, so every printed note and
    rest has the shape that was read. LilyPond's TIMING is one clock for the
    whole score (`Timing` lives in the Score), so a staff cannot carry its own
    bar length without drifting out of line with every other staff for the rest
    of the movement; the bar is therefore fitted to the nominal bar length
    WITHOUT touching a printed value:

    * OVERFULL (counted > should hold): `\\scaleDurations` -- the music's
      internal time is scaled, the note SHAPES are not (no tuplet bracket or
      number is drawn). All voices of the bar take the one factor.
    * SHORT: nothing is scaled; an INVISIBLE skip (`s`, prints nothing, is not
      a rest) takes the time up, exactly as the 2.117 gap does.

    Each note keeps its own status colour; the bar is marked by one red bracket carrying want-versus-counted.
    """
    red = bar.red
    word = _ly_escape(red["words"])
    want = red["want"]
    lens = list(red["voices"])
    top = max(lens)
    factor = (want / top) if top > want else Fraction(1)
    start = ("\\startTextSpan^\\markup { \\with-color #red \\bold \\fontsize #-3 \"%s\" }"
             % word)

    def _voice(events: List[Dict[str, Any]], length: Fraction, d: str,
               with_span: bool, number: int = 1) -> str:
        _tally(events, counters, bar.condensed)
        body = _lily_measure_marked(
            events, wedges, _dyns_of(events, number, d + (start if with_span else ""), counters),
            counters)
        if factor != 1:
            body = "\\scaleDurations %s { %s }" % (_lily_frac(factor), body)
        pad = want - length * factor
        if pad > 0:
            body += " s1*%s" % _lily_frac(pad)
        if with_span:
            body = _RED_SPAN + body + " s1*0\\stopTextSpan"
        return body

    if bar.kind == "single":
        return _voice(bar.events, lens[0], dyn, True) + " |"
    v1, v2 = bar.streams
    return ("<< { " + _voice(v1, lens[0], dyn, True) + " } \\\\ { "
            + _voice(v2, lens[1], "", False, 2) + " } >> |")


def _meter_return_prefix(bar: _Bar, counters: Dict[str, int]) -> str:
    """ROADMAP 2.12k's marker, or `""`.

    ⚠️ `\\mark \\markup {...}`, NOT `^\\markup` ATTACHED TO A NOTE. This bar's
    own notes are written exactly as read (`_render_bar`'s `"single"`/
    `"two_voice"` branches, never `_lily_measure_rest`) -- there is no rest
    token to hang a postfix `^` marking off, and `bar.events`/`bar.streams`
    are `_legacy._lily_measure`'s own frozen renderer's business, not this
    module's to splice into. `\\mark` is a complete, self-contained musical
    event that reads above the staff at the point it is written -- LilyPond's
    own rehearsal-mark idiom -- so it is simply PREPENDED, exactly like
    `\\once \\override ... .color` is for the empty-bar branch above, and
    needs nothing from the bar's own rendered content.
    """
    if not bar.meter_return:
        return ""
    word = SX.UNREAD_BAR_MARK_WORDS[SX.METER_RETURN_NOT_READ_REASON]
    counters["meter_returns_not_read_written"] += 1
    return f'\\mark \\markup {{ \\with-color #red "{_ly_escape(word)}" }} '


def _part_transposition_lines(part: Sequence[SX.StaffRun], indent: str, counters: Dict[str, int]) -> List[str]:
    """ROADMAP 2.671: the LilyPond twin of the part's `<transpose>` -- `\\transposition <pitch>` only (it changes what the notes SOUND,
    never the printed notes; never `\\transpose`). Written once, at the staff's start, where the part's FIRST run carries it and no
    later run carries another; a part whose transposition starts later or changes is counted (`ly_part_transpositions_not_written`), never
    guessed. A part with a marked staff (name and key disagree ...) says so once in red."""
    from . import part_transposition as PT
    out: List[str] = []
    blocks = {r.transposition for r in part if r.transposition is not None}
    if blocks:
        first = part[0].transposition
        if first is not None and blocks == {first}:
            d, c, o = first
            out.append(f'{indent}  \\transposition {PT.lily_transposition({"diatonic": d, "chromatic": c, "octave_change": o})}')
            counters["ly_part_transpositions_written"] += 1
        else:
            counters["ly_part_transpositions_not_written"] += 1
    marks = list(dict.fromkeys(r.transposition_mark for r in part if r.transposition_mark))
    for m in marks:
        colour, words = SX.part_transposition_words(m)
        ly = "red" if colour == SX.UNREAD_BAR_MARK_COLOR else SX.GUESS_COLOR_LILY
        out.append(f'{indent}  <>^\\markup {{ \\with-color #{ly} "{words}" }}')
        counters["ly_part_transpositions_marked" if ly == "red" else "ly_part_transpositions_noted"] += 1
    return out


def _staff_block(rec: SX.Record, part: Sequence[SX.StaffRun], name: str,
                 offsets: Optional[Dict[Tuple[int, int], int]],
                 spans: Optional[Sequence[Tuple[Tuple[int, int], int]]],
                 meters: Dict[Tuple[int, int], Any],
                 counters: Dict[str, int], divisions: int,
                 indent: str = "    ", drops: Optional[Any] = None,
                 held_systems: Optional[set] = None, mark_unsized: bool = False) -> str:
    bars, lane0, lane1 = _collect_bars(rec, part, offsets, spans, meters,
                                       counters, divisions, drops=drops, held_systems=held_systems,
                                       mark_unsized=mark_unsized)
    wedges: Dict[int, str] = {}
    wedges.update(_legacy._lily_wedge_plan(lane0))
    wedges.update(_legacy._lily_wedge_plan(lane1))

    lines = [f'{indent}\\new Staff \\with {{',
            f'{indent}  instrumentName = "{_ly_escape(name)}"',
            f'{indent}}} {{']
    # ⚠️ ROADMAP 2.1b. `\\transposition c,` -- the double bass's own
    # convention, written pitch an OCTAVE above sounding -- is the LilyPond
    # equivalent of `_insert_transpose`'s MusicXML `<transpose>` block
    # (diatonic 0, chromatic 0, octave-change -1). `run.condensed_from` is
    # truthy on EVERY run of a doubled part (`_condensed_double` sets it on
    # the run it builds, and `build()` never mixes a doubled and an ordinary
    # run inside one part), so testing the first run speaks for the whole
    # part.
    if part and part[0].condensed_from:
        lines.append(f'{indent}  \\transposition c,')
    elif part and SX.part_transposition_enabled():
        lines.extend(_part_transposition_lines(part, indent, counters))      # ROADMAP 2.671 (unset: nothing)

    _bars_in_one_context(bars, wedges)          # ROADMAP 2.544 r2
    prev_clef: Any = object()
    prev_key: Any = object()
    key_as_read = key_only_as_read_enabled()
    prev_meter: Any = object()
    prev_timing: Optional[float] = None
    for bar in bars:
        if bar.kind != "tacet":
            # ⚠️ `prev` IS NOT TOUCHED FOR A TACET BAR, matching `staged.
            # export._pad_tacet_span`'s own rule exactly: a padded bar states
            # no clef and no key because this part is not printed there, so
            # the next REAL bar's directive change is computed against
            # whatever the LAST REAL bar left standing.
            if bar.clef != prev_clef:
                if bar.clef_guess:
                    lines.append(f'{indent}  \\once \\override Staff.Clef.color = #guessedColor')
                lines.append(f'{indent}  \\clef '
                            f'{_legacy._clef_to_lily(bar.clef or "treble")}')
                prev_clef = bar.clef
            if bar.clef_guess:
                # ROADMAP 2.481: said on every line the guessed clef governs, written anew or carried
                lines.append(f'{indent}  <>^\\markup {{ \\with-color #guessedColor "clef" }}')
                counters["clef_guess_marks"] += 1
            if key_as_read:
                # ROADMAP 2.648: the key as the record holds it. LilyPond cannot say "no key" apart from C major, so a staff whose key
                # nobody read states NO `\key` where none stood before; after a key it only drops that key's signs, with no cancelling
                # naturals (nothing is claimed in their place); the red "key?" says nobody read it. NEVER C major for a key nobody read.
                if bar.key != prev_key:
                    if bar.key is not None:
                        if bar.key_mark == "guessed" or bar.key_guess:      # a guessed change, or a header key INFER filled in (2.628 r2): blue
                            lines.append(f'{indent}  \\once \\override Staff.KeySignature.color = #guessedColor')
                        lines.append(f'{indent}  \\key {_legacy._lily_key_name(bar.key)} \\major')
                    elif isinstance(prev_key, dict):
                        lines.append(f'{indent}  \\once \\set Staff.printKeyCancellation = ##f')
                        lines.append(f'{indent}  \\key c \\major')
                    prev_key = bar.key
                if bar.key_mark == "unread":
                    lines.append(f'{indent}  <>^\\markup {{ \\with-color #red "key?" }}')
                    counters["bars_marked_key_unread"] += 1
                elif bar.key_mark == "guessed":
                    lines.append(f'{indent}  <>^\\markup {{ \\with-color #guessedColor "key" }}')
                    counters["keys_guessed_written"] += 1
            elif bar.key != prev_key:
                if bar.key_guess:
                    lines.append(f'{indent}  \\once \\override Staff.KeySignature.color = #guessedColor')
                lines.append(f'{indent}  \\key '
                            f'{_legacy._lily_key_name(bar.key or {})} \\major')
                prev_key = bar.key
            if bar.key_guess:
                # ROADMAP 2.628 r2: said on every line the filled key governs, written anew or carried
                lines.append(f'{indent}  <>^\\markup {{ \\with-color #guessedColor "key" }}')
                counters["key_guess_marks"] += 1
        if bar.meter != prev_meter:
            if bar.meter is not None:
                n = bar.meter.get("numerator", 4)
                d = bar.meter.get("denominator", 4)
                lines.append(f'{indent}  \\time {n}/{d}')
            prev_meter = bar.meter
            if bar.meter is not None:
                prev_timing = None              # `\\time` sets the bar's length itself
        if bar.meter is None and bar.timing_q and bar.timing_q != prev_timing:
            # ROADMAP 2.773: TIMING only -- no time signature is written or invented
            lines.append(f'{indent}  \\set Timing.measureLength = #(ly:make-moment {round(bar.timing_q * 2)}/8)')
            prev_timing = bar.timing_q
        lines.append(f'{indent}  ' + _render_bar(bar, wedges, counters))
        # ROADMAP 2.593 r7: a clef printed after this bar's marks -- written after the bar's rest (a decided whole-bar rest carries it here), or
        # after the event that carried it; either way it is the clef in force from the next bar, so the next bar does not state it again
        evs = list(bar.events or ()) + [e for st in (bar.streams or ()) for e in st]
        carried = next((e["clef_after"] for e in evs if e.get("clef_after")), None)
        if bar.clef_after is not None and carried is None:
            lines.append(f'{indent}  \\clef {_legacy._clef_to_lily(bar.clef_after)}')
        if (bar.clef_after or carried) is not None:
            prev_clef = bar.clef_after or carried
    lines.append(f'{indent}}}')
    return "\n".join(lines)


def to_lilypond(result: Dict[str, Any], *, out: Optional[str] = None
               ) -> Tuple[str, Dict[str, Any]]:
    """The `.ly` source, and the record of what did not reach it.

    ⚠️⚠️ RETURNS `(str, dict)`, NOT `str` ALONE. The brief for this item
    specified `to_lilypond(result, *, out=None) -> str`; this deviates on
    purpose, for the same reason `staged.export.to_musicxml` returns a
    report beside its text — "a documented drop is counted in a `lilypond`
    block of the report" is a requirement this signature has to carry, and a
    module-level side channel for it would be the exact "value existed and
    nothing read it" shape this project keeps finding. `out`, when given,
    still writes the file, matching the requested convenience.
    """
    rec = SX.Record(result)
    (parts, provenance, dropped, arcs_dropped, artics_dropped,
     fermatas_dropped, ornaments_dropped, notes_dropped_by_system,
     _dot_role_report) = SX.build(rec)

    counters: Dict[str, int] = collections.Counter()
    # ⚠️ ROADMAP 2.64. `dropped` arrives from `build` as the build-time
    # refusals; the render adds the bar-sum hold-outs through `_drop_at_
    # render`, by reason AND by system at once, exactly as `to_musicxml`
    # does -- and the same two equalities are asserted below. Until
    # 2026-10-07 this exporter reported the build-time figure as if it were
    # the whole, and asserted no notes balance at all.
    dropped = collections.Counter(dropped)

    def _drop_at_render(reason: str, page: int, system: int) -> None:
        dropped[reason] += 1
        notes_dropped_by_system.setdefault(
            (page, system), collections.Counter())[reason] += 1

    arcs_dropped = collections.Counter(arcs_dropped) + collections.Counter(
        SX._pair_arcs(rec, parts, counters))
    wedges_dropped = collections.Counter(SX._place_wedges(rec, parts, counters))
    SX._file_seen_not_written(rec, parts, fermatas_dropped, artics_dropped, ornaments_dropped, wedges_dropped)     # ROADMAP 2.640 (=0: files nothing)
    SX._file_solid_heads(rec, parts)       # ROADMAP 2.736 (default ON 2026-12-31 (Sean); at 0: files nothing)

    offsets, numbering = SX._document_bar_offsets(parts, SX._number_line_held_runs(rec))     # held staves: 2.527 + 2.551 (empty when turned off)
    spans = None if offsets is None else SX._spans_from_numbering(numbering)
    unnamed_parts = set(provenance.get("unidentified_parts") or ())
    held_by_part: Dict[int, set] = SX._held_places_by_part(provenance)       # ROADMAP 2.527 / 2.551 (empty with both flags turned off)
    meters: Dict[Tuple[int, int], Any] = {}
    for p in parts:
        for r in p:
            meters[(r.page, r.system)] = r.meter
    if SX.held_out_is_marked_enabled():         # ROADMAP 2.551: the twin of `staged.export.to_musicxml`'s own lines
        for r in rec.__dict__.get("_held_out_marked_runs") or ():
            meters.setdefault((r.page, r.system), r.meter)
    # ⚠️⚠️ ROADMAP 2.8/3.5: THE SAME RULER THE MUSICXML EXPORTER USES, over
    # the SAME `parts` -- `_divisions` is a pure function of the document's
    # own tuplet ratios, so calling it a second time here can never disagree
    # with `to_musicxml`'s own value. LilyPond's own duration syntax never
    # reads this number; it exists only so `_bar_holds_out`'s integer
    # arithmetic has one to share.
    divisions = SX._divisions(parts)

    part_blocks: List[str] = []
    for pi, part in enumerate(parts):
        name = next((r.name for r in part if r.name), None) or SX._default_name(part)
        part_blocks.append(
            _staff_block(rec, part, name, offsets, spans, meters, counters,
                        divisions, drops=_drop_at_render, held_systems=held_by_part.get(pi),
                        # ROADMAP 2.551: an unsized tacet bar is marked unread only in a part the join NAMED (as MusicXML pads only those)
                        mark_unsized=SX.held_out_is_marked_enabled() and pi not in unnamed_parts))

    version = _lilypond_version()
    # ⚠️ THE SAME FALLBACK `_legacy._score_partwise` USES, over the SAME
    # (currently empty, producer-less) `result["source"]` field, so a title
    # that appears on one exported file appears on the other.
    src = (result.get("source") or {}).get("source_pdf")
    work_title = pathlib.Path(src).name if src else "OMR transcription"

    n_guessed = int(counters.get("guessed_notes", 0)
                    + counters.get("guessed_rests", 0)
                    + counters.get("guessed_dynamics", 0)
                    + counters.get("clef_guess_marks", 0)     # ROADMAP 2.481: a guessed clef is a blue symbol too
                    + counters.get("key_guess_marks", 0)      # ROADMAP 2.628 r2: so is a filled key
                    + counters.get("keys_guessed_written", 0))     # ROADMAP 2.648: and a guessed key change
    lines = [f'\\version "{version}"', ""]
    if n_guessed:
        lines += [f"guessedColor = #{SX.GUESS_COLOR_LILY}", ""]
    lines += ["\\header {",
            f'  title = "{_ly_escape(work_title)}"']
    if n_guessed:
        lines.append(
            '  subtitle = "Blue symbols are GUESSED, not read: '
            f'{n_guessed} in this file. Check these first."')
    lines += ["  tagline = ##f",
            "}", "",
            "\\score {",
            "  <<"]
    lines.extend(part_blocks)
    lines.extend(["  >>", "  \\layout { }", "}"])
    text = "\n".join(lines) + "\n"

    report = SX.coverage(result, written=dict(counters))
    report["written"] = dict(counters)
    report["written"]["parts"] = len(parts)
    report["guessed"] = SX.guessed_report(counters)
    report["part_join"] = provenance
    report["notes_not_written"] = dict(dropped)
    report["notes_not_written_total"] = sum(dropped.values())
    report["arcs_not_written"] = dict(arcs_dropped)
    report["arcs_not_written_total"] = sum(arcs_dropped.values())
    report["wedges_not_written"] = dict(wedges_dropped)
    report["wedges_not_written_total"] = sum(wedges_dropped.values())
    report["articulations_not_written"] = dict(artics_dropped)
    report["fermatas_not_written"] = dict(fermatas_dropped)
    report["ornaments_not_written"] = dict(ornaments_dropped)
    # ROADMAP 2.109: the marks ledger. `written` is MEASURED off the text.
    # Both families raise `Unbalanced` rather than flag.
    report["marks_ledger"] = {
        "articulations": _ledger(counters, "articulations"),
        "dynamics": _ledger(counters, "dynamics"),
    }
    for _fam, _led in report["marks_ledger"].items():
        _assert_ledger(_fam, _led)
    _artic_expected = int(counters.get("articulations_expected_written", 0))
    if _artic_expected != report["marks_ledger"]["articulations"]["written"]:
        raise SX.Unbalanced(
            "lilypond: %d articulation marks were meant to be written and %d "
            "are in the text" % (
                _artic_expected,
                report["marks_ledger"]["articulations"]["written"]))
    report["lilypond"] = {
        # ⚠️ THE TWO MARKS `_lily_event` HAS NO SYNTAX FOR, COUNTED AT THE
        # RENDER -- see `_LILY_ONLY_DROPS` and `_tally`/`_staff_block`. Both
        # are documented drops in the LEGACY `to_lilypond` too (its own
        # `_LILY_ORNAMENT` table excludes tremolo; `_lily_staff_block` never
        # emits a dynamic-word directive), so this is not a new limitation,
        # only the first time it is COUNTED rather than merely true.
        "ornaments_not_renderable": int(counters.get("ornaments_not_renderable", 0)),
        "direction_words_not_renderable": int(counters.get("direction_words_not_renderable", 0)),
        "dynamics_not_renderable": int(counters.get("dynamics_not_renderable", 0)),
        "guessed_dynamics_not_renderable": int(
            counters.get("guessed_dynamics_not_renderable", 0)),
        # ⚠️⚠️ A THIRD, INHERITED LIMITATION, MEASURED ON THE BREITKOPF
        # SHARED RECORD: `_lily_event` writes ONE articulation suffix per
        # CHORD (from the event-level deduplicated list), while `_mxl_note`
        # writes one PER NOTEHEAD -- so a chord whose members share a mark
        # collapses in this file where MusicXML's holds several. See
        # `_tally`'s own comment. Positive on Breitkopf (112 MusicXML marks
        # on chord members, 106 event-level marks written here); 0 on every
        # fixture with no such chord.
        "articulation_marks_collapsed_per_chord": max(
            0, int(counters.get("articulation_marks_on_chord_members", 0))
            - int(counters.get("articulations", 0))),
        # ⚠️ NOT a documented drop, and said so explicitly: unlike
        # `tools.omr.export.to_lilypond` (one `\\new Staff` per SYSTEM, so a
        # hairpin or slur crossing a system break has nowhere to live), this
        # module's staff spans the whole PART, and `_pair_arcs`/`_place_
        # wedges` already merge across a system break for MusicXML -- the
        # same merged `slur_states`/`wedge_states` reach this renderer too.
        "cross_system_arcs_and_wedges": "handled, not dropped -- see module docstring",
        "two_voice_bars": int(counters.get("two_voice_bars", 0)),
        # ROADMAP 2.345: the red words that name an unread note, DRAWN here (the MusicXML twin's own counters, same names)
        "arcs_marked_for_an_unread_note": int(counters.get("arcs_marked_for_an_unread_note", 0)),
        "dropped_head_spots_marked": int(counters.get("dropped_head_spots_marked", 0)),
        "version": version,
    }
    if _NW.enabled():
        # ROADMAP 2.642: the slashes written here and every one held back, by reason (absent with the switch off: the report is main's)
        report["lilypond"]["slash_tremolos_written"] = int(counters.get("slash_tremolos_written_lilypond", 0))
        report["lilypond"]["slash_tremolos_not_written"] = {
            k.split(":", 1)[1]: int(v) for k, v in counters.items() if k.startswith("slash_tremolos_not_written_lilypond:")}
    # ⚠️⚠️ ROADMAP 3.5, THE LILYPOND TWIN OF `staged.export.to_musicxml`'s
    # OWN `report["unread_bar_marks"]`. `held_out_unread_mark` is not wired
    # here (roadmap 2.4c's hold-out is OFF everywhere,
    # `SX.UNREAD_MARK_HOLDS_OUT` is False, and this brief's own test list
    # never asks for it on this side) -- only the two reasons this module
    # can actually produce are summed. `written` is `_render_bar`'s own
    # count of bars it actually coloured, asserted equal to the reasons
    # summed so a marking bug cannot silently miss or double-mark a bar.
    report["unread_bar_marks"] = {
        "words": dict(SX.UNREAD_BAR_MARK_WORDS),
        "color": SX.UNREAD_BAR_MARK_COLOR,
        "unread": int(counters.get("empty_bars_padded", 0)),
        "held_out_sum": int(counters.get("bars_held_out_sum", 0)),
        "partial": int(counters.get("bars_partial", 0)),
        "written": int(counters.get("unread_bar_marks_written", 0)),
    }
    _ubm = report["unread_bar_marks"]
    if counters.get("bars_unread_held_out_system"):     # ROADMAP 2.527 (absent with the flag turned off)
        _ubm["held_out_system"] = int(counters["bars_unread_held_out_system"])
    if counters.get("tacet_bars_unread_without_meter"):     # ROADMAP 2.551 (absent with the flag turned off)
        _ubm["tacet_without_meter"] = int(counters["tacet_bars_unread_without_meter"])
    _ubm_expected = (_ubm["unread"] + _ubm["held_out_sum"] + _ubm["partial"] + _ubm.get("held_out_system", 0)
                     + _ubm.get("tacet_without_meter", 0))
    if _ubm["written"] != _ubm_expected:
        raise SX.Unbalanced(
            "lilypond unread-bar marks written (%d) do not equal unread "
            "(%d) + held-out-by-sum (%d) = %d -- a bar was refused without "
            "being marked, or marked without being refused" % (
                _ubm["written"], _ubm["unread"], _ubm["held_out_sum"],
                _ubm_expected))
    report["partial_bars"] = {
        "mode": SX.partial_bars_mode(),
        "written": int(counters.get("bars_partial", 0)),
        "rows_written_in_partial_bars": int(
            counters.get("notes_written_in_partial_bars", 0)),
        "rows_in_gaps": int(counters.get("notes_in_partial_gaps", 0)),
        "unread_gaps": int(counters.get("unread_gaps_written", 0)),
        "planned_ok": int(counters.get("partial_plan_ok", 0)),
        "stay_held_by_reason": {
            k.split(":", 1)[1]: int(v) for k, v in counters.items()
            if k.startswith("partial_plan_held:")},
    }
    report["bars_held_out_sum"] = {
        "bars": int(counters.get("bars_held_out_sum", 0)),
        "bars_on_a_doubled_staff": int(
            counters.get("bars_held_out_sum_on_a_doubled_staff", 0)),
        "noteheads_and_rests": int(counters.get("notes_held_out_sum", 0)),
    }
    # ⚠️ ROADMAP 2.12k, THE LILYPOND TWIN OF `staged.export.to_musicxml`'s
    # OWN `report["meter_returns_not_read"]`. DELIBERATELY NOT FOLDED INTO
    # `unread_bar_marks` ABOVE, for the identical reason: this bar is not one
    # this file emptied, so it does not belong in that equality. `written` is
    # `_meter_return_prefix`'s own count of bars it actually prefixed,
    # asserted equal to `_collect_bars`'s own count of bars it found this
    # true of, so a marking bug here cannot silently miss or double-mark one
    # either.
    _mrn_found = int(counters.get("meter_returns_not_read", 0))
    _mrn_written = int(counters.get("meter_returns_not_read_written", 0))
    if _mrn_written != _mrn_found:
        raise SX.Unbalanced(
            "lilypond meter-return marks written (%d) do not equal bars "
            "found (%d) -- a bar was found without being marked, or marked "
            "without being found" % (_mrn_written, _mrn_found))
    report["meter_returns_not_read"] = _mrn_found
    # ROADMAP 2.348 (a): the same found-equals-written control for the unread-meter mark
    _mnr_found = int(counters.get("meters_not_read", 0))
    _mnr_written = int(counters.get("meters_not_read_written", 0))
    if _mnr_written != _mnr_found:
        raise SX.Unbalanced(
            "lilypond unread-meter marks written (%d) do not equal systems found (%d)" % (_mnr_written, _mnr_found))
    report["meters_not_read"] = _mnr_found
    # ⚠️⚠️ ROADMAP 2.64: THE TWO NOTE EQUALITIES `to_musicxml` ASSERTS,
    # ASSERTED HERE TOO, over the SAME counters and the SAME formula -- a
    # second spelling of either would be a second thing to keep in step.
    # (1) per-system refusals sum to per-reason refusals, after the render;
    # (2) noteheads+rests in the log = written + not-written. `raise`, never
    # a flag: a control nobody consults is not a control (`to_musicxml`'s
    # own words, learnt from `symbol_ledger.coverage_check`).
    report["notes_not_written"] = dict(dropped)
    report["notes_not_written_total"] = sum(dropped.values())
    report["notes_not_written_by_system"] = {
        f"{p}/{s}": dict(c)
        for (p, s), c in sorted(notes_dropped_by_system.items())}
    _by_sys_total = sum(sum(c.values())
                        for c in notes_dropped_by_system.values())
    if _by_sys_total != sum(dropped.values()):
        raise SX.Unbalanced(
            "lilypond: notes refused per system (%d) do not sum to the "
            "per-reason total (%d) after rendering -- a refusal reaches one "
            "counter and not the other" % (_by_sys_total, sum(dropped.values())))
    events_in_log = (len(rec.obs_of(Q.NOTEHEAD_CLASS)) + len(rec.obs_of(Q.REST)))
    # ⚠️ ROADMAP 2.116. The STAGED twin of `staged.export.to_musicxml`'s own
    # `unboxed_placed`: a rest read off unboxed ink (2.99) is placed in a bar
    # and written, but no detector row announced it, so it joins the log side
    # BY NAME. Without it every record holding one raised `Unbalanced` here
    # (20261013-night: 125 on Litolff, 450 on Brahms) while MusicXML balanced.
    unboxed_placed = int(provenance.get("unboxed_rests_placed", 0))
    duplicated = int(counters.get("rests_duplicated_across_voices", 0))
    doubled_to_condensed = int(
        counters.get("notes_doubled_to_condensed_slot", 0))
    written = (int(counters.get("notes", 0)) + int(counters.get("rests", 0))
               + int(counters.get("measure_rests_read", 0)) - duplicated
               - doubled_to_condensed - int(counters.get("notes_unison_second_voice", 0)))
    report["balance"] = {
        "events_in_log": events_in_log,
        "unboxed_rests_placed": unboxed_placed,
        "noteheads_in_log": len(rec.obs_of(Q.NOTEHEAD_CLASS)),
        "rests_in_log": len(rec.obs_of(Q.REST)),
        "events_written": written,
        "rests_duplicated_across_voices": duplicated,
        "notes_doubled_to_condensed_slot": doubled_to_condensed,
        "events_not_written": report["notes_not_written_total"],
        "balanced": (events_in_log + unboxed_placed
                     == written + report["notes_not_written_total"]),
    }
    if not report["balance"]["balanced"]:
        raise SX.Unbalanced(
            f"lilypond: {events_in_log} noteheads+rests in the log (+"
            f"{unboxed_placed} read off unboxed ink), {written} "
            f"written and {report['notes_not_written_total']} accounted as "
            f"dropped -- the difference went nowhere. "
            f"{report['notes_not_written']}")
    if out:
        pathlib.Path(out).write_text(text)
    return text, report


def _report(report: Dict[str, Any]) -> None:
    print("\n── LILYPOND EXPORT ───────────────────────────────────────",
         file=sys.stderr)
    if "written" in report:
        print(f"  written: {report['written']}", file=sys.stderr)
    if report.get("lilypond"):
        print(f"  lilypond-only: {report['lilypond']}", file=sys.stderr)
    if report.get("notes_not_written_total"):
        print(f"  ⚠️ notes the record holds and the file does not: "
              f"{report['notes_not_written_total']} "
              f"{report['notes_not_written']}", file=sys.stderr)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("staged_json", help="a `python3 -m tools.omr.staged --out` file")
    ap.add_argument("--out", default=None, help="write the .ly here")
    ap.add_argument("--coverage", default=None, help="write the report here")
    args = ap.parse_args(argv)

    from .record_io import load_record
    result = load_record(args.staged_json)
    text, report = to_lilypond(result)
    if args.out:
        pathlib.Path(args.out).write_text(text)
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        print(text)
    if args.coverage:
        pathlib.Path(args.coverage).write_text(json.dumps(report, indent=2,
                                                          default=str))
        print(f"wrote {args.coverage}", file=sys.stderr)
    _report(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
