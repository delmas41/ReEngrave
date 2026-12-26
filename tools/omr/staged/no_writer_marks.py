"""ROADMAP 2.642 -- WRITERS FOR THE MARKS THAT HAD NONE (STAGED, EXPORT). Switch `OMR_WRITE_THE_MARKS_THAT_HAD_NO_WRITER`, LANDED ON 2026-12-24: a
deny-list, unset and empty are ON, only 0/false/no/off turn it off (then every written file is main's byte for byte).

THE COUNT THAT DECIDED WHAT IS HERE (lane 2.642 round 1, on Sean's truth pages of both publishers -- Litolff full size pp 1, 2, 3, 5, 7,
8, 9; Brahms pp 1, 4). Of the kinds the 2.639 audit's list F named as having "no writer" -- grace notes, rehearsal letters, a 2 / 1. /
Solo, breath marks, the tremolo in the LilyPond file -- ONE is a mark some reader already READS and the file merely does not write: the
tremolo slash. ADJUDICATE binds it to its note (`Q.TREMOLO_BINDING`, `tremolo_note`), EXPORT puts it on the head (`export.
_place_slash_tremolos`, `slash_tremolo` = the strokes on its stem) and the MusicXML writes it (`<tremolo type="single">N</tremolo>`); the
LilyPond file drops every one, silently (`lilypond.py` reads event `ornaments`, and the slash rides the head's own key). Every other kind
on the list is not read by anyone: grace heads are boxed as ordinary heads and refused `too_narrow` (or kept as ordinary notes); the
rehearsal letters are boxed under other names (a whole rest, a tenor clef, a dynamic, a pedal mark) and read by nothing; the player
markings that are read ARE written today as words, the rest are never located or read; no breath mark, caesura, ottava, repeat dot,
fingering or arpeggio is printed on those pages (every box of those classes there is another mark's ink). Those go to the loss ledger,
not to a writer.

THE RULE, as a musician says it: a tremolo slash we read on a note's stem is written on that note in the LilyPond file exactly as the
MusicXML writes it -- the same strokes, on the same note -- and nothing else about the note changes. The note's written length is the
note's own; the strokes never change it. LilyPond spells the strokes as the value they divide the note into (`c4:32` is a quarter with
three strokes; an eighth's own beam counts as one of the bars, so three strokes on an eighth are `c8:64`), so the number written is
2^(2 + strokes + the note's own flags or beams). NEVER: a stroke on a rest; a stroke on a note no slash was read on; a stroke count the
heads of one stem disagree about (nothing written, counted); a length the note's own reading does not give (an unknown value writes
nothing, counted) -- each refusal is counted in the report, never swallowed. A tremolo the DETECTOR boxed (`tremolo1`-`5`, a
`Q.ORNAMENT_MARK`) is not this writer's: none stands on the truth pages to prove it, so it stays counted `ornaments_not_renderable`.

What 2.623 (the slash read by its shape, in order, by ink -- landed ON) and 2.634 (a beam on the stem keeps the head black unless it is a
tremolo -- landed ON) decide is exactly what is written: the strokes come from the bound slash, the value from the head's own reading.
"""
from __future__ import annotations

import os
from typing import Any, Dict, Optional, Tuple

from .. import export as _legacy

#: LANDED ON 2026-12-24: a default-ON switch is a DENY-LIST: only 0/false/no/off turn it off. Written out on its own line so the AST scan in
#: `test_flag_default_direction.py` sees this flag's own `os.environ.get`.
WRITE_NO_WRITER_MARKS_ENV = "OMR_WRITE_THE_MARKS_THAT_HAD_NO_WRITER"

#: The kinds this switch writes (lane 2.642 round 1: the only kind read and not written on the truth pages).
KINDS = ("lilypond_slash_tremolo",)


def enabled() -> bool:
    """ROADMAP 2.642, LANDED ON 2026-12-24 (deny-list): unset and empty are ON (the slash tremolo is written in the LilyPond file); only
    0/false/no/off disable. A kind name (`lilypond_slash_tremolo`, the only kind in `KINDS`) is ON."""
    return os.environ.get(WRITE_NO_WRITER_MARKS_ENV, "").strip().lower() not in ("0", "false", "no", "off")


#: How many bars the note's own value already prints on its stem (flags or beams): a quarter, half or whole none, an eighth one ...
_OWN_BARS = {"\\breve": 0, "1": 0, "2": 0, "4": 0, "8": 1, "16": 2, "32": 3, "64": 4, "128": 5}


def lily_subdivision(strokes: Any, lily_value: str) -> Optional[int]:
    """The LilyPond tremolo number for `strokes` slashes on a note whose own LilyPond value is `lily_value` ("4", "8", ...): the value
    the strokes divide the note into, 2^(2 + strokes + the note's own bars). None where either is not known (never a guessed number)."""
    if not isinstance(strokes, int) or isinstance(strokes, bool) or not 1 <= strokes <= 8:
        return None
    own = _OWN_BARS.get(str(lily_value))
    if own is None:
        return None
    return 2 ** (2 + strokes + own)


def event_strokes(ev: Dict[str, Any]) -> Tuple[Optional[int], str]:
    """(strokes, reason) for one written event: the slashes bound to its heads' stem, or None and why not. A rest carries none; a chord's
    heads share one stem, so every head that carries strokes must carry the SAME number (else none is written)."""
    if ev.get("kind") == "rest":
        return None, "rest"
    counts = {int(h["slash_tremolo"]) for h in (ev.get("noteheads") or ())
              if isinstance(h, dict) and h.get("slash_tremolo")}
    if not counts:
        return None, "no_slash"
    if len(counts) > 1:
        return None, "heads_of_one_stem_disagree"
    return counts.pop(), "read"


def _value_text(ev: Dict[str, Any]) -> Optional[Tuple[str, str]]:
    """(the note's own LilyPond value, that value with its dots as the legacy text writes it), or None for a value the duration table does
    not hold (the legacy renderer would fall back to a quarter there; this writer writes nothing on a fallback)."""
    base, _prefix = _legacy._strip_dotted(str(ev.get("duration_type") or ""))
    if base not in _legacy._DURATION_TABLE:
        return None
    lily, _xml, dots = _legacy._duration_to_lily_xml(ev["duration_type"], ev.get("dots", 0))
    return lily, lily + "." * dots


def with_slash_tremolo(text: str, ev: Dict[str, Any], counters: Optional[Dict[str, int]] = None) -> str:
    """The event's LilyPond text (`lilypond._lily_event_status`'s, before any prefix `_lily_event_marked` adds) with `:N` written right after
    the note's value and dots -- where LilyPond reads a stem tremolo. Unchanged, and counted, wherever the place or the number cannot be
    read exactly."""
    def count(key: str) -> None:
        if counters is not None:
            counters[key] = counters.get(key, 0) + 1

    strokes, why = event_strokes(ev)
    if strokes is None:
        if why == "heads_of_one_stem_disagree":
            count("slash_tremolos_not_written_lilypond:" + why)
        return text
    vt = _value_text(ev)
    if vt is None:
        count("slash_tremolos_not_written_lilypond:value_not_read")
        return text
    lily_value, value_and_dots = vt
    sub = lily_subdivision(strokes, lily_value)
    if sub is None:
        count("slash_tremolos_not_written_lilypond:strokes_not_writable")
        return text
    at = _value_end(text, ev, value_and_dots)
    if at is None:
        count("slash_tremolos_not_written_lilypond:note_text_not_found")
        return text
    count("slash_tremolos_written_lilypond")
    return text[:at] + ":%d" % sub + text[at:]


def _value_end(text: str, ev: Dict[str, Any], value_and_dots: str) -> Optional[int]:
    """Where the note's value and dots end in its own LilyPond text: after the chord's `>` (`<c e>4.`), or after the single pitch (with its
    `!`, behind an optional guess tweak). None where the text is not the note the event says (a fallback rest, an unparsable pitch)."""
    heads = [h for h in (ev.get("noteheads") or ())
             if isinstance(h, dict) and h.get("pitch") and _legacy._pitch_to_lily(h["pitch"]) is not None]
    if not heads:
        return None
    if len(heads) > 1:
        if not text.startswith("<") or ">" not in text:
            return None
        close = text.index(">") + 1
        return close + len(value_and_dots) if text.startswith(value_and_dots, close) else None
    h = heads[0]
    pitch = _legacy._pitch_to_lily(h["pitch"]) + ("!" if h.get("accidental") else "")
    start = 0
    tweak = "\\tweak color #guessedColor "
    if text.startswith(tweak):
        start = len(tweak)
    if not text.startswith(pitch + value_and_dots, start):
        return None
    return start + len(pitch) + len(value_and_dots)
