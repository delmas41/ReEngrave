"""A head with a stem each way is TWO notes -- ROADMAP 2.175 (flag `OMR_UNISON_TWO_NOTES`, default ON).

CONVENTION ASSUMED (Sean 2026-10-19, "Why are we not getting flags on both sides of the unison notes?"; DECISIONS
2026-10-11 *"They would go in different directions"*): a notehead with a stem on BOTH sides -- an up stem at its right, a
down stem at its left -- belongs to two voices that share one pitch (an a 2 or a divisi unison). Each stem carries its OWN
value (flag, beam, or neither). Two notes are written at that pitch, one per voice, each valued from its own stem.
WHAT WOULD FALSIFY IT: a head that prints one stem each way and means ONE note (a stem plus a barline or a slur boxed as a
stem; one stem through a chord that the stem finder cut in two), or a pair of stems whose marks belong to a neighbour. The
blind tiles ask Sean how many notes the head stands for. NOT CONFIRMED by Sean beyond the 2.167e tile 3 (Litolff p13).

WHAT EXISTS (brief from the tree, rule 1): `stem_value.adjudicate_head_stem` rules `unison_two_voices` (2.87, one head, a
stem each way, no other head under the stems); `rhythm.adjudicate_duration` (2.75 / 2.141h) then counts each stem's beams on
its OWN side and keeps the head ONE note whose value is the voices' range; `adjudicate_event` filed one glyph as one
event; `adjudicate_voices` gave it one voice; EXPORT wrote each glyph once. So the second stem's flag was consumed as a
witness for one value and the second note never existed. This decision reads the two stems' values SEPARATELY and files
them; `adjudicate_event` makes one event per voice; EXPORT writes both (flag OFF: none of this runs, bit for bit).

⚠️ NOTHING IS INVENTED. A voice's value is read only from a mark on its OWN stem: a beam its side's strokes joined
(`Q.DURATION`'s own per-voice count, `detail.beam_voices`) or a flag attached to its stem (`rhythm._attached_flags`, called
on that voice's stems). A voice with NO mark while the other has one is NOT a quarter by absence: the head keeps its single
OFF reading and no second note is made (`one_voice_unmarked`), as does a voice whose beam count is a range, a dotted head
(which voice owns the dot is not read), a tuplet member, a head whose fill disagrees with its class, or a flag shared by
both stems (one ink, counted for neither). Both voices unmarked is two plain quarters (the head's own reading, doubled).
"""
from __future__ import annotations

import os
from typing import Any, Dict, Optional

from ..adjudicate import Evidence, Mode, Ruling, decision
from ..record import Kind, Outcome, Q, Scope
from .. import flag_strokes

ENV = "OMR_UNISON_TWO_NOTES"


def enabled() -> bool:
    """`OMR_UNISON_TWO_NOTES`, default ON; an explicit 0/false/no/off disables."""
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "false", "no", "off")


# ── ROADMAP 2.368 (a) (flag `OMR_TWO_STEMS_ONE_VALUE`, default ON since 2026-11-29): ONE HEAD WITH TWO STEMS IS ONE VALUE ─────────────────────────────────────────
#: Sean 2026-11-29 (unprompted, on the group A sheet `out/print/tip-ink-2/`): "Some of those unison 8ths have the top stems going really high off the
#: page. If one direction of the stem is visible and readable, there is only one written unison note and another stem goes up in a different direction
#: they will match in duration." Page fact (`docs/page-facts.md`, "One head with two stems is one written value", SCOPE general). It overturns this
#: module's earlier assumption that the voices of one unison head may differ (`one_voice_unmarked`).
#: CAUSE (lane 2.368 step 0): on the 18 ledger notes "two stems read, counts 1 vs 0" one stem's beam is read and the other stem shows nothing -- it runs
#: off toward the next staff (the stroke map holds 2.0-3.1 spaces of it, short of a stem) -- so the head's count is the range 0..1 and the note is not
#: written; Q.UNISON_VOICES then refuses `one_voice_unmarked`.
#: THE RULE, as a musician says it: where one notehead carries a stem up and a stem down, and the beam or flag of one stem is seen, both voices take
#: that value. NEVER: two heads side by side (a second, or two voices on different pitches) -- only a head the head-to-stem reader ruled
#: `unison_two_voices`; a head whose stem is one straight line through it, a head with one stem of its own (`stem_by_flush`: Sean's tile 2, a quarter,
#: and an eighth rest boxed as a head -- the two non-eighths of his nine); a value where neither stem shows a beam or a flag; a value where the
#: two stems both show beams and disagree (rule 8: left as today).
ONE_VALUE_ENV = "OMR_TWO_STEMS_ONE_VALUE"


def one_value_enabled() -> bool:
    """`OMR_TWO_STEMS_ONE_VALUE` (ROADMAP 2.368 a), default ON (landed 2026-11-29; an explicit 0/false/no/off/empty disables)."""
    return os.environ.get(ONE_VALUE_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


def one_head_one_count(stems) -> Optional[Dict[str, Any]]:
    """2.368 (a), pure: the one beam count's per-stem readings (`beam_strokes.beam_count`'s `stems`) of ONE head ruled a unison. Where it read exactly
    two stems, one up and one down, one of them READ (its count certain and equal to its possible, at least one beam, nothing in doubt) and the other
    reading NO beam for certain, the shared count `{"levels", "read_on", "other"}`; else None."""
    per = [st for st in stems or () if st.get("side") in ("up", "down")]
    if len(per) != 2 or {st["side"] for st in per} != {"up", "down"}:
        return None
    read = [st for st in per if int(st.get("certain") or 0) >= 1 and int(st.get("certain") or 0) == int(st.get("possible") or 0)
            and not st.get("causes")]
    none = [st for st in per if int(st.get("certain") or 0) == 0]
    if len(read) != 1 or len(none) != 1:
        return None
    return {"levels": int(read[0]["certain"]), "read_on": read[0]["side"], "other": [int(none[0].get("certain") or 0), int(none[0].get("possible") or 0)]}


def voice_event_beats(unison_value: Optional[Dict[str, Any]], voice: str) -> Optional[float]:
    """Beats of one voice of a DECIDED `Q.UNISON_VOICES` value, or None."""
    try:
        return float(unison_value["voices"][voice]["beats"])
    except (TypeError, KeyError, ValueError):
        return None


def _reading(side: str, level: Optional[int], source: Optional[str], **extra: Any) -> Dict[str, Any]:
    return {"side": side, "level": level, "source": source, **extra}


@decision(
    quantity=Q.UNISON_VOICES,
    composed_from=(Q.HEAD_STEM, Q.DURATION, Q.STEM, Q.FLAG, Q.STEM_TIP_INK, Q.NOTE_STEM_AT, Q.NOTE_STEM),
    scope=Kind.GLYPH,
    wants=(Q.HEAD_STEM, Q.DURATION, Q.STEM, Q.FLAG, Q.FLAG_IS_NOT_A_FLAG, Q.GLYPH_BOX, Q.CELL_STAFF_SPACE,
           Q.NOTEHEAD_CLASS, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.TUPLET_RATIO, Q.STEM_TIP_INK,        # 2.714: the flags' own ink
           Q.NOTE_STEM_AT, Q.NOTE_STEM),                                                            # 2.687 with 2.714: which stem, which end
    subjects_from=Q.NOTEHEAD_CLASS,
    reasons=("two_notes", "flag_off", "not_a_unison", "head_refused", "duration_missing", "dotted_head", "in_a_tuplet",
             "head_fill_disagrees", "one_voice_unmarked", "voice_beams_range", "shared_flag", "stems_not_read"),
    mode=Mode.ADDITIVE,
)
def adjudicate_unison_voices(ev: Evidence) -> Ruling:
    """What does EACH stem of a head that carries one each way say?

    See the module docstring. DECIDED `{"voices": {"up": v, "down": v}, "agree": bool}` only where both voices are read;
    every other exit abstains with its reason and whatever each voice's own reading was.
    """
    if not enabled():
        return Ruling.abstain("flag_off")
    hs = ev.verdict(Q.HEAD_STEM)
    if hs is None or hs.reason != "unison_two_voices":
        return Ruling.abstain("not_a_unison", head_stem=None if hs is None else hs.reason)
    refusal = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD)
    if refusal is not None and refusal.outcome is Outcome.DECIDED and refusal.value is True:
        return Ruling.abstain("head_refused", why=str(refusal.reason))
    # late imports: rhythm imports stem_value, which imports this module for the flag
    from . import rhythm as R
    cell = ev.subject.at(Kind.CELL)
    head = R._head_class(ev)
    base = None
    for name, beats in R._HEAD_BEATS.items():
        if head is not None and str(head).startswith(name):
            base = beats
            break
    if base is None or base > 2.0:
        return Ruling.abstain("head_fill_disagrees", head=str(head), why="no stemmed head value")
    box = ev.rows(Q.GLYPH_BOX)
    head_box = R._xywh_head(box[-1].value) if box else None
    stems = ev.rows(Q.STEM, scope=Scope.SELF_AND_ANCESTORS, subject=cell)
    if head_box is None:
        return Ruling.abstain("stems_not_read")
    # ROADMAP 2.306 two-voice piece (flag `OMR_PAGE_STEMS`): where the page filed both stems (each touching the head's ink), each voice's stem is
    # the one the page named for it; else the old cell join (box overlap, split by the head's centre)
    from .stem_value import page_voice_stems
    vs = page_voice_stems(hs.detail, stems)
    if vs is None:
        own = R._stems_on(head_box, stems)
        vs = R._voice_stems(own, head_box)
    if not vs["up"] or not vs["down"]:
        return Ruling.abstain("stems_not_read", up=len(vs["up"]), down=len(vs["down"]))
    dur = ev.verdict(Q.DURATION)
    if dur is None:
        return Ruling.abstain("duration_missing")
    dd = dur.detail or {}
    open_head = bool(dd.get("head_is_open"))
    # ROADMAP 2.400 r2 (rides `OMR_WHITE_INSIDE_THE_HEAD`: the guess below exists only with that flag ON). CAUSE: the duration verdict held this
    # head a half (white inside the oval, written blue with the quarter beside it) but each voice's value is built from the head CLASS here
    # (black -> a quarter), so the file wrote two quarters under a blue label that named the half (Litolff p5 `glyph/5/0/3/15/5`, Sean: "a half
    # note"). A head the duration verdict holds a half by the white inside its oval is a half in both voices; the label stays on both.
    held = dd.get(R.HEAD_INK_GUESS_KEY) or {}
    if (held.get("rule") in (R.WHITE_INSIDE_THE_HEAD_RULE, R.HOLLOW_HEAD_NEVER_A_QUARTER_RULE)     # 2.418 rides the same guess
            and dur.outcome is Outcome.DECIDED and isinstance(dur.value, dict)
            and dur.value.get("written") == R._HEAD_BEATS["noteheadHalf"] and base == R._HEAD_BEATS["noteheadBlack"]):
        base, open_head = R._HEAD_BEATS["noteheadHalf"], True
    if open_head != (base != R._HEAD_BEATS["noteheadBlack"]):
        return Ruling.abstain("head_fill_disagrees", head=str(head), head_is_open=open_head)
    dots = int(dd.get("dots_attached") or 0)
    if dots:
        return Ruling.abstain("dotted_head", dots=dots)
    ratio = ev.verdict(Q.TUPLET_RATIO, subject=cell)
    if (ratio is not None and isinstance(ratio.value, dict)
            and ev.subject.glyph in (ratio.value.get("members") or [])):
        return Ruling.abstain("in_a_tuplet")
    tol = R._join_tolerance(ev, cell)
    used = [hs.id, dur.id]
    readings: Dict[str, Dict[str, Any]] = {}
    flag_ids: Dict[str, set] = {}
    bv = dd.get("beam_voices") or {}
    for side in ("up", "down"):
        rows, flag_level = R._attached_flags(ev, cell, vs[side], tol)
        flag_ids[side] = {r.id for r in rows}
        ink = None
        if flag_strokes.enabled() and (rows or not (bv.get(side) or [0])[0]):        # ROADMAP 2.714: the count is the ink's, never the box's
            ink = R.flags_by_ink(ev, cell, vs[side], vs[side], side, rows, R._page_stems(ev))  # 2.687: which stem and free end
            flag_level = 0 if ink is None else (ink["counted"] or 0)
        rng = bv.get(side)
        c, pz = (rng[0], rng[1]) if isinstance(rng, (list, tuple)) and len(rng) == 2 else (None, None)
        if open_head:
            readings[side] = _reading(side, 0, "open_head")
        elif c is not None and pz is not None and c != pz:
            readings[side] = _reading(side, None, None, beams=[c, pz], flags=flag_level, range=True)
        elif c:
            readings[side] = _reading(side, int(c), "beam", beams=[c, pz], flags=flag_level)
        elif flag_level:
            readings[side] = _reading(side, int(flag_level), "flag", beams=[c, pz], flags=flag_level)
            used.extend(r.id for r in rows)
            used.extend((ink or {}).get("rows") or ())
        elif ink is not None:                           # a flag there and not counted: a range of flags, never a number
            readings[side] = _reading(side, None, None, beams=[ink["lo"], ink["hi"]], flags=0, range=True)
        else:
            readings[side] = _reading(side, None, "none_seen", beams=[c, pz], flags=0)
    if flag_ids["up"] & flag_ids["down"]:
        return Ruling.abstain("shared_flag", voices=readings)
    # CORROBORATION ONLY (Sean 2026-10-19: "when multiple voices land unison on eighth notes that have beams, the beams are
    # both above and below ... easier to see the beam outside of the staff ... just helps as corroboration"). The OTHER
    # stem's beam is different ink, a second witness: where one voice's beam count is a RANGE and the other voice's level is
    # READ (c == pz > 0 or a flag) and lies inside that range, it confirms that level. It never supplies a value: a voice with
    # no beam ink at all stays unmarked (the voices may differ -- one holds a quarter while the other moves in eighths), and
    # a read level outside the range settles nothing.
    for side, other in (("up", "down"), ("down", "up")):
        r, o = readings[side], readings[other]
        if r.get("range") and o["level"] and o["source"] in ("beam", "flag"):
            lo, hi = r["beams"]
            if lo <= o["level"] <= hi:
                readings[side] = _reading(side, int(o["level"]), "beam_corroborated", beams=r["beams"],
                                          flags=r.get("flags"), corroborated_by=other)
    if any(r.get("range") for r in readings.values()):
        return Ruling.abstain("voice_beams_range", voices=readings)
    marked = [s for s, r in readings.items() if r["level"]]
    unmarked = [s for s, r in readings.items() if r["level"] is None]
    if (marked and unmarked and len(marked) == 1 and one_value_enabled()
            and readings[marked[0]]["source"] in ("beam", "flag", "beam_corroborated") and readings[unmarked[0]]["source"] == "none_seen"):
        # ROADMAP 2.368 (a): one head, two stems, one value -- the stem whose beam or flag is seen gives it to the other voice (module note above)
        m, u = marked[0], unmarked[0]
        readings[u] = _reading(u, int(readings[m]["level"]), "shared_from_the_other_stem", beams=readings[u].get("beams"), flags=readings[u].get("flags"),
                               shared_from=m)
        marked, unmarked = [m, u], []
    if marked and unmarked:
        return Ruling.abstain("one_voice_unmarked", voices=readings)
    out: Dict[str, Dict[str, Any]] = {}
    for side, r in readings.items():
        level = r["level"] or 0
        beats = R._at_level_value(base, level, 0)
        out[side] = {"beats": beats, "written": beats, "dots": 0, "beam_levels": level,
                     "source": r["source"] if r["level"] is not None else "none_seen"}
    return Ruling(value={"voices": out, "agree": out["up"]["beats"] == out["down"]["beats"]},
                  reason="two_notes", used=tuple(used), detail={"readings": readings})
