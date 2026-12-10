"""ROADMAP 2.165 -- THE ONE-NOTE CORRECTION (Sean 2026-10-18/19, DECISIONS "Direction for the bar sum"; CLAUDE section 4).

    "it can't simply choose a note based on insufficient evidence, but with a collection of solid evidence, it should be
    able to guess for instance, if we know the meter and we feel solid about all the other notes. It should be able to
    change the one note that it's unsure about if it adds up to the right bar math."

STAGED EVALUATE (`consequences.reconcile_duration`'s blocked branch, where 2.168 already finds the ONE decided note the bar
disputes) + EXPORT (`export.guess_of`, which writes any `reconcile_duration` verdict GUESSED/blue with both candidates).
INFER may not overturn a DECIDED verdict (infer.py rule 3), so the correction lives where the bar rule already lived; it is
labelled, and it is a guess. This module holds only the GATES: `refusal(...)` returns None when every gate holds, else the
name of the first gate that failed (recorded on the 2.168 mark, so a refusal says how close it came).

The gates (all must hold, else no change -- the note then keeps its value and 2.168 marks it blue as before):

1. METER read or carried (`voted` / `carried*`), never one the bars themselves derived (`derived_from_bars`).
2. The bar has a KNOWN length (no narrowed note; 2.162) and EVERY OTHER event is DECIDED on evidence MEASURED solid
   (`solid_refusal`): a class of reading with zero wrong answers among Sean's judged tiles. Never an assumed cut.
3. Every ink in the bar is accounted for: the ink witness is CLEAR (no staff-sized ink no standing glyph explains), no glyph
   was set aside, every head is one head on this staff's own lines, no tuplet evidence, ONE voice (a decided `Q.VOICES`).
4. EXACTLY ONE note is disputed (the bar's unique landing) and it is clearly the weakest: it is not itself solid.
5. Its alternative is among that note's own plausible values and fills the bar exactly with no tuplet; a SHORTENING needs
   beam ink in the cell (CLAUDE section 4: never an eighth with no flag and no beam seen); a note whose flag or beam was
   read cleanly is never changed.

`OMR_BAR_CORRECTS_ONE_NOTE`: DEFAULT ON in mode `loose_removed_boxes_ok` (Sean 2026-10-19); explicit 0/false/no/off = OFF. `strict` (or 1/true/on) = only reading classes with 0 wrong in >= 5 of
Sean's judged tiles count as solid. `loose` = a measurement arm, not a proposal: every DECIDED reader value counts as solid (the bar's own upper bound).
`relaxed` = strict plus the two-source beamed eighth (a beam read by BOTH the detector
and the CV reader) and a decided rest, which are measured below the 0-error floor / not measured; the lane's FINDINGS give
both arms so Sean sets the bar.
"""
from __future__ import annotations

import os
from typing import Any, Optional, Sequence

from .record import Kind, Outcome, Q, Subject, Verdict

ONE_NOTE_ENV = "OMR_BAR_CORRECTS_ONE_NOTE"
DEFAULT_MODE = "loose_removed_boxes_ok"     # Sean 2026-10-19 "Yes": land ON in the loosest arm, written blue
CORRECTS_REASON = "bar_corrects_one_note"

#: Reading classes (the reader's own `reason`) that are >= 95% right on >= 10 of Sean's judged tiles, pooled over both plates
#: (Litolff + Brahms, the 20261018-night OFF replay; stem_tip_reads_no_beam 32/33, beam_discounted_uncertain decided 24/24,
#: hooks_counted 16/16) -- `benchmarks/omr-bar-sum-holdout-2026-09/FINDINGS.md` "2.165 one-note correction", table "what
#: solid means". Everything else (above all `head_and_marks`, 75% right, 137 of 182, on his tiles) is NOT solid. The 95% is a declared bar,
#: not a measured law (CLAUDE section 4), and a cut fitted on two plates may only NARROW.
#: 2.319: `stem_tip_reads_no_beam` and `beam_discounted_uncertain` went with the bar-crop beam reader; the one beam count reads those notes now.
SOLID_READINGS = frozenset({"hooks_counted"})
_UNROOTED = ("infer:", "reconcile_duration")     # a guess, or the bar's own move, is never evidence for another


def mode() -> str:
    """'' (off), 'strict', 'relaxed', 'loose' or 'loose_removed_boxes_ok'. Unset = DEFAULT_MODE (ON, Sean 2026-10-19)."""
    raw = os.environ.get(ONE_NOTE_ENV)
    if raw is None or not raw.strip():
        return DEFAULT_MODE
    raw = raw.strip().lower()
    if raw in ("0", "false", "no", "off"):
        return ""
    return raw if raw in ("relaxed", "loose", "loose_removed_boxes_ok") else "strict"


def enabled() -> bool:
    return bool(mode())


def _origin(log, v: Verdict) -> Verdict:
    seen = set()
    while v.supersedes and v.id not in seen:
        seen.add(v.id)
        prev = log.row(v.supersedes)
        if prev is None or not hasattr(prev, "outcome"):
            break
        v = prev
    return v


def _is_rest(v: Verdict) -> bool:
    return isinstance(v.value, dict) and bool(v.value.get("is_rest"))


def two_source_beam(origin: Verdict) -> bool:
    # 2.319: the two sources were the detector's box and the bar-crop reader's stroke; that reader is retired, so no beam is read by two sources
    # here any more (`relaxed` mode only; the default mode does not ask).
    return False


def solid_refusal(log, v: Verdict, m: Optional[str] = None) -> Optional[str]:
    """None when this standing duration verdict is solid under the current mode, else why not."""
    m = m or mode()
    if v.outcome is not Outcome.DECIDED:
        return "not_decided"
    if any((v.decider or "").startswith(p) for p in _UNROOTED):
        return "a_guess_is_not_evidence"
    origin = _origin(log, v)
    if origin.outcome is not Outcome.DECIDED:
        return "settled_from_a_narrowing"
    if m.startswith("loose"):      # MEASUREMENT ARM ONLY: any decided reader value counts -- the upper bound Sean sets the bar against
        return None
    if _is_rest(v):
        return None if m == "relaxed" else "rest_reading_not_measured"
    if origin.reason in SOLID_READINGS:
        return None
    if m == "relaxed" and origin.reason == "head_and_marks" and two_source_beam(origin):
        return None
    return "reading_class_not_measured_solid:%s" % origin.reason


def meter_refusal(meter: Verdict) -> Optional[str]:
    if meter.outcome is not Outcome.DECIDED:
        return "meter_not_decided"
    if not (meter.reason == "voted" or str(meter.reason).startswith("carried")):
        return "meter_derived_from_the_bars:%s" % meter.reason
    return None


def one_voice(log, subject: Subject) -> bool:
    v = log.verdict(Q.VOICES, subject.at(Kind.CELL))
    if v is None or v.outcome is not Outcome.DECIDED:
        return False
    return isinstance(v.value, dict) and v.value.get("n_voices") == 1


#: ROADMAP 2.417 (flag `OMR_NO_STEM_BAR_CHOOSES`, default OFF). STAGED EVALUATE. Sean 2026-12-09, asked "a black head with ink beside it and no
#: stem joined: quarter or eighth?": *"with no stem it could be either. Probably best to determine with measure math if everything else is
#: sure."* As a musician says it: a black head whose stem could not be found is a quarter or an eighth, and the bar may say which when every
#: other note in it is sure and exactly one of the two fills it -- written blue with the other beside it. It widens the one place gate 5 says
#: "an eighth needs a flag or a beam seen" and nothing else: the note's own shortening to an eighth, only for the 2.399 note
#: (`rhythm.no_stem_found_guess`: a DECIDED black quarter, no flag, no beam, no stem joined, the stem reader abstained "no stem found").
#: NEVER: another note of the bar open (a second no-stem note, or any blue head-ink guess) resolved beside it; a value other than the
#: note's own eighth; a flag or beam read cleanly undone; the bar sum written plain (the verdict is the 2.165 one, written blue).
NO_STEM_BAR_ENV = "OMR_NO_STEM_BAR_CHOOSES"


def no_stem_bar_enabled() -> bool:
    """ROADMAP 2.417, default OFF (only 1/true/yes/on enables)."""
    return os.environ.get(NO_STEM_BAR_ENV, "").strip().lower() in ("1", "true", "yes", "on")


def no_stem_found_note(log, note: Verdict) -> bool:
    """True where `note` (a standing duration verdict) is the 2.399 note: the rule itself is `rhythm.no_stem_found_guess`, asked of the
    origin duration verdict and the stem reader's verdict on the same head (both filed by ADJUDICATE before EVALUATE runs)."""
    from .adjudicators import rhythm as _R
    origin = _origin(log, note)
    stem = log.verdict(Q.HEAD_STEM, origin.subject)
    if stem is None:
        return False

    def as_map(v: Verdict) -> dict:
        return {"outcome": getattr(v.outcome, "value", v.outcome), "value": v.value, "reason": v.reason,
                "decider": v.decider, "detail": v.detail, "supersedes": v.supersedes}
    return _R.no_stem_found_guess(as_map(origin), as_map(stem)) is not None


def _another_open_note(log, notes: Sequence[Verdict], note: Verdict) -> bool:
    """2.417: another note of the bar is itself open -- one more no-stem note, or a head whose value carries a blue head-ink guess."""
    from .adjudicators.rhythm import HEAD_INK_GUESS_KEY
    for other in notes:
        if other.id == note.id:
            continue
        g = (_origin(log, other).detail or {}).get(HEAD_INK_GUESS_KEY)
        if (g and g.get("marks_blue", True)) or no_stem_found_note(log, other):
            return True
    return False


def alternative_refusal(log, note: Verdict, option: dict, subject: Subject) -> Optional[str]:
    """Gate 5 on the note itself."""
    origin = _origin(log, note)
    d = origin.detail or {}
    now_levels = int(note.value.get("beam_levels") or 0)
    new_levels = int(option.get("beam_levels") or 0)
    if new_levels > now_levels:                 # a SHORTENING needs beam ink in the cell
        # 2.319: beam ink in the cell = a beam in the cell's stroke map (the one beam count's roles; was the bar-crop reader's stroke counts)
        if not int(((d.get("one_beam_count") or {}).get("cell_beams")) or 0) > 0 and not (
                no_stem_bar_enabled() and now_levels == 0 and new_levels == 1 and no_stem_found_note(log, note)):
            return "shortening_without_a_beam_seen_in_the_cell"
        if (d.get("flag_levels") or 0) > 0 or d.get("beam_evidence") == "flag":
            return "flag_read_cleanly"
    else:                                       # a LENGTHENING: a cleanly read beam or flag is never undone
        if two_source_beam(origin) or (d.get("flag_levels") or 0) > 0 or d.get("beam_evidence") == "flag":
            return "beam_or_flag_read_cleanly"
    return None


def refusal(log, subject: Subject, meter: Verdict, notes: Sequence[Verdict], note: Verdict, option: dict,
            *, set_aside: Sequence[Any], bar_known: bool, ink_clear: bool, heads_clean: bool, tuplet: bool) -> Optional[str]:
    """The first gate that fails, or None when the correction may be written. The callers pass what only they can compute
    (`ink_clear`, `heads_clean`, `tuplet`, `bar_known`) so this module does not import `consequences`."""
    why = meter_refusal(meter)
    if why:
        return why
    if not bar_known:
        return "bar_length_unknown"
    for other in notes:
        if other.id == note.id:
            continue
        why = solid_refusal(log, other)
        if why:
            return "other_note_not_solid:" + why
    if set_aside and mode() != "loose_removed_boxes_ok":     # MEASUREMENT ARM: what the removed-box gate costs
        return "a_glyph_was_set_aside_in_the_bar:" + "+".join(map(str, set_aside))
    if not ink_clear:
        return "unexplained_ink_in_the_bar"
    if not heads_clean:
        return "heads_not_clean"
    if tuplet:
        return "tuplet_evidence"
    if not one_voice(log, subject):
        return "not_one_voice"
    if solid_refusal(log, note, "strict" if mode() == "strict" else "relaxed") is None:
        return "disputed_note_is_itself_solid"
    if no_stem_bar_enabled() and no_stem_found_note(log, note) and _another_open_note(log, notes, note):
        return "another_open_note_in_the_bar"
    return alternative_refusal(log, note, option, subject)
