"""ROADMAP 2.671 -- each part's TRANSPOSITION read from its printed name, stored, carried along the part, and written into the file
(STAGED; switch `OMR_PART_TRANSPOSITION_FROM_ITS_NAME`, built OFF: unset, nothing is filed and the written file is byte-identical).

THE RULE, as a musician says it: a part plays in the key its printed name says ("in B", "(Es)", "in F"), and that holds for the same
player's staff on every later system and page until the page prints another pitch for that part. Where a woodwind's own key signature
differs from the system's, the difference must agree with the name (Sean's test, DECISIONS 2026-12-25: "it would show different key
signatures for the transposing instruments").

NEVER from the instrument's name alone (a "Clarinet" with no pitch printed anywhere for its part is UNKNOWN; nothing is defaulted, as
`key_consensus.resolve_label`'s third value insists); NEVER from a dossier (`transposition_semitones` is wrong for A clarinets and horns);
NEVER from a horn's, trumpet's or timpani's key signature; NEVER a timpani tuning ("in C.G.") read as a transposition; NEVER across
parts; NEVER past a pitch printed and not read (the page may print a change there); where name and key signature disagree: no
transposition is written and the part is marked (a red "transposition?" at that staff's first bar). `<pitch>` stays the WRITTEN pitch:
nothing here moves a written note or a key signature.

WHERE EACH VALUE IS READ: the named pitch is READ TEXT -- the staff's own last `Q.MARGIN_LABEL` row (the page's margin words, OCR or the
PDF's text layer), never a box's place or size; the part is the staff's DECIDED `Q.SLOT_INDEX`; the instrument is the staff's own
`Q.INSTRUMENT` or, for a staff printed with no instrument word, its `Q.PART_NAME` (EVALUATE `name_part`, which takes a part's name only
where the slot rests on a printed name); the clef is the staff's decided `Q.CLEF`; the key check reads decided `Q.KEY_SIGNATURE` verdicts.

STAGES: ADJUDICATE `adjudicators/part_transposition.adjudicate_transposition_named` files `Q.TRANSPOSITION_NAMED` (what THIS staff's own
name prints); EVALUATE `consequences.carry_part_transposition` files `Q.PART_TRANSPOSITION` (the staff's own pitch, or the one last
printed for its part, with the interval from `INTERVALS` and the key check); EXPORT writes `<transpose>` (MusicXML) and
`\\transposition` (LilyPond) per part at its first bar and at every change. `sounding_pitch` is a pure function a later INFER rule
(ROADMAP 2.669) may call.

CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED (the interval table, `INTERVALS`):
  ASSUMED: a clarinet in B(-flat), treble clef, sounds a major second lower than written; a clarinet in A, treble clef, a minor third
  lower. German "B" and an Italian/French bare "B" after "in" mean B-flat, "H" B natural (the lexicon's own reading, `instruments.
  parse_in_key`). A crook holds until the page prints another (Sean confirmed "holds until the printed change" for meter and key, not yet
  for crooks).
  WOULD FALSIFY IT: a clarinet in B or A whose written notes, transposed this way, disagree with the concert-pitch staves of the same bar
  on a judged page; a score that changes a clarinet's crook without printing it.
  NOT CONFIRMED (every row ABSTAINS, its named pitch still stored and carried, no `<transpose>` written): every HORN row and every
  TRUMPET row (manager 2026-12-25, Sean: "Horns transpose in different octaves in different eras" -- awaiting the research document);
  any row in another clef (old bass-clef horn notation sounds an octave differently); one-key instruments whose name prints no pitch
  (English horn, piccolo, contrabassoon; the double bass's own block in `export._insert_transpose` stays as it is); a clarinet known only
  by its key signature; a clarinet in C, D or E-flat (no row).

Pure: no record, no file. The switch predicate lives here so every stage asks one function.
"""
from __future__ import annotations

import os
import re
import unicodedata
from typing import Any, Dict, Optional, Sequence, Tuple

ENV = "OMR_PART_TRANSPOSITION_FROM_ITS_NAME"


def enabled() -> bool:
    """`OMR_PART_TRANSPOSITION_FROM_ITS_NAME`, default OFF (allow-list: only 1/true/yes/on turns it on)."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


# ── the interval table: DATA, one place ────────────────────────────────────────────────────────────────────────────────────────────
#: Row status words.
ASSUMED = "assumed"                      # CONVENTION ASSUMED (docstring); written
AWAITING_RESEARCH = "awaiting_research"  # the named pitch is stored and carried; the interval is withheld; nothing written
NEEDS_ERA = "needs_era"                  # a row that cannot answer without the score's era; abstains

#: (instrument, named pitch, alto/basso word, clef, era hint) -> (diatonic steps, chromatic semitones, octave change, status).
#: Sounding = written + the interval (MusicXML `<transpose>`'s own sense). A key absent from this table abstains `no_row`.
#: The horn and trumpet rows are present ONLY to say that they wait; their numbers are None until the research rows arrive.
INTERVALS: Dict[Tuple[str, str, Optional[str], str, Optional[str]], Tuple[Optional[int], Optional[int], Optional[int], str]] = {
    ("Clarinet", "Bb", None, "treble", None): (-1, -2, 0, ASSUMED),
    ("Clarinet", "A", None, "treble", None): (-2, -3, 0, ASSUMED),
    **{("Horn", p, w, "treble", None): (None, None, None, AWAITING_RESEARCH)
       for p, w in (("F", None), ("Eb", None), ("E", None), ("D", None), ("C", None), ("G", None), ("Ab", None), ("A", None),
                    ("Bb", None), ("Bb", "alto"), ("Bb", "basso"), ("B", None), ("C", "alto"), ("C", "basso"), ("Db", None))},
    **{("Trumpet", p, None, "treble", None): (None, None, None, AWAITING_RESEARCH)
       for p in ("F", "E", "Eb", "D", "C", "Bb", "A", "G", "Db")},
}

#: Instruments built in ONE key (the lexicon's `chromatic` is a fixed non-zero number) whose name, printing no pitch, would still
#: give a transposition -- question (3) to Sean. Abstain with this reason; never written.
ONE_KEY_REASON = "built_in_one_key_awaiting_answer"

# ── reading the pitch a name prints ──────────────────────────────────────────────────────────────────────────────────────────────
#: a pitch letter and what is printed attached to it: German -es/-s/-is, English b / flat / sharp, the signs themselves.
_TOK = r"([a-h])(\s*-?\s*flat\b|\s*-?\s*sharp\b|\s*♭|\s*♯|is\b|es\b|s\b|b\b)?"
_IN_RE = re.compile(r"\bin\s+" + _TOK)
_PAREN_RE = re.compile(r"\(\s*" + _TOK + r"\s*\)")
_SOLFEGE_RE = re.compile(r"\bin\s+(do|re|mi|fa|sol|la|si|ut)\b")
_REGISTER_RE = re.compile(r"\b(basso|alto|tief|hoch)\b")
_LETTER_FIFTHS = {"F": -1, "C": 0, "G": 1, "D": 2, "A": 3, "E": 4, "B": 5}


def _fold(text: str) -> str:
    t = unicodedata.normalize("NFKD", text)
    t = "".join(c for c in t if not unicodedata.combining(c) or c in "♭♯")
    return t.lower()


def _pitch_of(letter: str, suffix: Optional[str]) -> Tuple[str, int]:
    """A printed letter and what stands after it -> (letter, alteration). German `b` = B-flat, `h` = B natural."""
    s = (suffix or "").replace(" ", "").replace("-", "")
    if letter == "h":
        return "B", (1 if s in ("is",) else 0)
    if letter == "b" and s in ("", "b", "♭", "flat"):
        return "B", -1
    if s in ("es", "s", "b", "♭", "flat"):
        return letter.upper(), -1
    if s in ("is", "♯", "sharp"):
        return letter.upper(), 1
    return letter.upper(), 0


def pitch_name(letter: str, alter: int) -> str:
    """`("B", -1)` -> "Bb" -- the table's spelling."""
    return letter + ("b" * -alter if alter < 0 else "#" * alter)


def fifths_of(letter: str, alter: int) -> int:
    """The key signature (fifths) of the major key on that pitch: Bb -> -2, Es -> -3, A -> 3."""
    return _LETTER_FIFTHS[letter] + 7 * alter


def read_named(label: Optional[str]) -> Dict[str, Any]:
    """What ONE margin label prints about its staff's pitch. Always a dict: `{"pitch": "Bb" | None, "letter", "alter", "register",
    "instrument", "spelled", "why"}`; `pitch` None with `why` naming the exit.

    `why` words: `no_label_read`; `prints_no_pitch` (a name with no pitch, or nothing an instrument word); `a_timpani_tuning_is_not_a_
    transposition`; `pitch_word_not_read` (a solfege name, "in Mi b": printed, not read); `name_read_two_ways` (the lexicon's own reading,
    `key_consensus.resolve_label`, gives another key: "Horns in E-flat", which the lexicon reads as E natural); `pitch_printed_for_a_
    concert_instrument`. The lexicon is ASKED, never restated: its instrument and its key offset are the cross-check."""
    from tools.omr import instruments as I
    from tools.omr.key_consensus import resolve_label
    out: Dict[str, Any] = {"pitch": None, "letter": None, "alter": None, "register": None, "instrument": None, "spelled": None,
                           "label": label, "why": None}
    if not label or not str(label).strip():
        return dict(out, why="no_label_read")
    label = str(label)
    name, offset, known = resolve_label(label)
    out["instrument"] = name
    t = _fold(label)
    if name == "Timpani":
        return dict(out, why="a_timpani_tuning_is_not_a_transposition")
    if _SOLFEGE_RE.search(t):
        return dict(out, why="pitch_word_not_read")
    m = _IN_RE.search(t) or _PAREN_RE.search(t)
    inst = I.instrument_named(name) if name else None
    if m is None and inst is not None and I.takes_key(inst):
        # a bare token after the abbreviation ("Cor. D.", "Cl. B"): the lexicon's own reader, on its own normalised text
        norm = I.normalize_label(label)
        bm = I._BARE_KEY_RE.search(norm)
        if bm is not None and I.parse_in_key(label) is None and I._parse_bare_key(norm, norm.split()[0]) is not None:
            tok = bm.group(1)
            m = re.match(_TOK, tok)
    if m is None:
        return dict(out, why="prints_no_pitch")
    letter, alter = _pitch_of(m.group(1), m.group(2))
    reg = _REGISTER_RE.search(t[m.end():])
    out.update(letter=letter, alter=alter, pitch=pitch_name(letter, alter), spelled=m.group(0).strip(),
               register={"tief": "basso", "hoch": "alto"}.get(reg.group(1), reg.group(1)) if reg else None)
    # the cross-check: the lexicon's offset is -fifths of the named key (`instruments.parse_in_key`)
    lex = offset if (name is not None and known) else (I.parse_in_key(label) if I.parse_in_key(label) is not None
                                                      else I.parse_leading_crook(label))
    if name is not None and inst is not None and inst.chromatic is not None and I.takes_key(inst) is False:
        return dict(out, pitch=None, why="pitch_printed_for_a_concert_instrument")
    if lex is None or int(lex) != -fifths_of(letter, alter):
        return dict(out, pitch=None, why="name_read_two_ways", lexicon_offset=lex)
    return out


# ── the interval, and the sounding pitch ──────────────────────────────────────────────────────────────────────────────────────────
def interval_for(instrument: Optional[str], pitch: Optional[str], register: Optional[str], clef: Optional[str],
                 era: Optional[str] = None) -> Dict[str, Any]:
    """`{"diatonic", "chromatic", "octave_change", "status", "why"}` from `INTERVALS`; the numbers None and `why` set where the row waits
    or is absent (`awaiting_research`, `needs_era`, `no_row`, `no_row_for_this_clef`)."""
    none = {"diatonic": None, "chromatic": None, "octave_change": None, "status": None}
    row = INTERVALS.get((instrument, pitch, register, clef, era))
    if row is None:
        if any(k[0] == instrument and k[1] == pitch and k[2] == register for k in INTERVALS):
            return dict(none, why="no_row_for_this_clef")
        return dict(none, why="no_row")
    d, c, o, status = row
    if status != ASSUMED or d is None:
        return dict(none, status=status, why=status)
    return {"diatonic": d, "chromatic": c, "octave_change": o, "status": status, "why": None}


_STEPS = "CDEFGAB"
_NATURAL = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def sounding_pitch(written: Tuple[str, int, int], transposition: Dict[str, Any]) -> Optional[Tuple[str, int, int]]:
    """The pitch a WRITTEN note sounds: `(step, alter, octave)` in, `(step, alter, octave)` out; None where the transposition is not
    known (never a default). `transposition`: `{"diatonic", "chromatic", "octave_change"}` (a `Q.PART_TRANSPOSITION` value).
    A B-flat clarinet's written F-sharp sounds E natural; its written C sounds B-flat. Pure; the consumer is ROADMAP 2.669."""
    if not transposition or transposition.get("chromatic") is None or transposition.get("diatonic") is None:
        return None
    step, alter, octave = written
    oc = int(transposition.get("octave_change") or 0)
    idx = _STEPS.index(step.upper()) + int(transposition["diatonic"]) + 7 * oc
    new_oct = octave + idx // 7
    new_step = _STEPS[idx % 7]
    midi = 12 * (octave + 1) + _NATURAL[step.upper()] + int(alter) + int(transposition["chromatic"]) + 12 * oc
    new_alter = midi - (12 * (new_oct + 1) + _NATURAL[new_step])
    return new_step, new_alter, new_oct


def lily_transposition(transposition: Dict[str, Any]) -> Optional[str]:
    """LilyPond's `\\transposition` pitch: what a written c' sounds (absolute octave): B-flat clarinet -> "bes", A clarinet -> "a"."""
    got = sounding_pitch(("C", 0, 4), transposition)
    if got is None:
        return None
    step, alter, octave = got
    name = step.lower() + ({-2: "eses", -1: "es", 0: "", 1: "is", 2: "isis"}[alter] if step not in "EA" or alter >= 0
                           else {-2: "ses", -1: "s"}[alter])
    marks = octave - 3
    return name + ("'" * marks if marks > 0 else "," * -marks)


def written_block(transposition: Optional[Dict[str, Any]]) -> Optional[Tuple[int, int, int]]:
    """`(diatonic, chromatic, octave_change)` to write, or None where nothing is written (unknown, or as written)."""
    if not transposition or transposition.get("chromatic") is None or transposition.get("diatonic") is None:
        return None
    t = (int(transposition["diatonic"]), int(transposition["chromatic"]), int(transposition.get("octave_change") or 0))
    return None if t == (0, 0, 0) else t


# ── EVALUATE's decision for one staff (pure; `consequences.carry_part_transposition` reads the log into it) ────────────────────────
#: the named-verdict exits after which the earlier pitch may be carried (the label prints NO pitch); any other exit (a pitch printed and
#: not read) stops the carry
CARRY_PAST = frozenset({"no_label_read", "prints_no_pitch"})
#: the reasons that MARK the part in the file (red "transposition?"): something printed or read disagrees
MARKED = frozenset({"name_and_key_signature_disagree", "a_pitch_is_printed_here_and_not_read", "name_and_instrument_disagree",
                    "its_part_prints_two_pitches_at_one_system"})
#: the families whose own key signature is a witness (horns and trumpets print none by convention; timpani is a tuning)
KEY_WITNESS_FAMILY = "woodwind"


def decide_staff(*, named: Optional[Dict[str, Any]], instrument: Optional[str], clef: Optional[str], here: Tuple[int, int],
                 mates: Sequence[Tuple[Tuple[int, int], str, Dict[str, Any]]], key_written: Optional[int],
                 system_concert: Optional[int]) -> Tuple[Optional[Dict[str, Any]], str, Dict[str, Any]]:
    """`(value or None, reason, detail)` for one staff's `Q.PART_TRANSPOSITION`.

    `named`: this staff's own `Q.TRANSPOSITION_NAMED` (a `read_named` dict; `pitch` None when it abstained), or None if none was filed;
    `instrument`: its own decided instrument, else its part's name; `here`: (page, system); `mates`: `((page, system), staff key, named)`
    of every OTHER staff of its DECIDED slot; `key_written`: its own decided key (fifths) or None; `system_concert`: the concert key the
    system's concert-pitch staves read (their most common decided key) or None."""
    from tools.omr import instruments as I
    inst = I.instrument_named(instrument) if instrument else None
    detail: Dict[str, Any] = {"instrument": instrument, "clef": clef}
    if inst is None:
        if named and named.get("pitch"):
            return None, "instrument_not_known", dict(detail, pitch=named.get("pitch"))
        return None, "instrument_not_known", detail
    if inst.unpitched:
        return None, "unpitched", detail
    own_pitch = named.get("pitch") if named else None
    if inst.chromatic is not None and inst.chromatic == 0 and not I.takes_key(inst):
        if own_pitch:
            return None, "pitch_printed_for_a_concert_instrument", dict(detail, pitch=own_pitch)
        return ({"instrument": inst.name, "pitch": None, "diatonic": 0, "chromatic": 0, "octave_change": 0, "source": "concert_pitch"},
                "sounds_as_written_by_its_kind", detail)
    if named and not own_pitch and named.get("why") not in CARRY_PAST and named.get("why") is not None:
        if named.get("why") == "a_timpani_tuning_is_not_a_transposition":
            return None, named["why"], detail
        return None, "a_pitch_is_printed_here_and_not_read", dict(detail, named_why=named.get("why"), label=named.get("label"))
    if own_pitch and named.get("instrument") and named["instrument"] != inst.name:
        return None, "name_and_instrument_disagree", dict(detail, pitch=own_pitch, named_instrument=named["instrument"])
    source = "own_name" if (named or {}).get("instrument") else "crook_word_alone"
    src = named if own_pitch else None
    if src is None:
        before = [(w, k, n) for w, k, n in mates if w <= here and n is not None
                  and (n.get("pitch") or (n.get("why") not in CARRY_PAST and n.get("why") is not None))]
        if not before:
            if inst.chromatic is not None and inst.chromatic != 0:
                return None, ONE_KEY_REASON, detail
            return None, "no_pitch_printed_yet_for_its_part", detail
        last = max(w for w, _k, _n in before)
        at = [(k, n) for w, k, n in before if w == last]
        if any(not n.get("pitch") for _k, n in at):
            return None, "a_pitch_is_printed_here_and_not_read", dict(detail, at=[k for k, _n in at], carried_from=last)
        pitches = {(n["pitch"], n.get("register")) for _k, n in at}
        if len(pitches) != 1:
            return None, "its_part_prints_two_pitches_at_one_system", dict(detail, pitches=sorted(map(str, pitches)))
        insts = {n.get("instrument") for _k, n in at if n.get("instrument")}
        if insts and insts != {inst.name}:
            return None, "name_and_instrument_disagree", dict(detail, named_instrument=sorted(insts))
        src = at[0][1]
        source = "carried"
        detail["carried_from"] = sorted(k for k, _n in at)
    pitch, register = src["pitch"], src.get("register")
    detail.update(pitch=pitch, register=register, label=src.get("label"), source=source)
    # Sean's test: a woodwind's own key signature differs from the system's by what the name says
    check = "not_checked"
    if inst.family == KEY_WITNESS_FAMILY and key_written is not None and system_concert is not None:
        expected = int(system_concert) - fifths_of(src["letter"], src["alter"])
        check = "agrees" if int(key_written) == expected else "disagrees"
        detail.update(key_written=key_written, system_concert=system_concert, key_expected=expected)
    detail["key_check"] = check
    if check == "disagrees":
        return None, "name_and_key_signature_disagree", detail
    iv = interval_for(inst.name, pitch, register, clef)
    detail["row"] = iv.get("status") or iv.get("why")
    if iv["chromatic"] is None:
        return None, "interval_" + str(iv["why"]), detail
    return ({"instrument": inst.name, "pitch": pitch, "register": register, "diatonic": iv["diatonic"], "chromatic": iv["chromatic"],
             "octave_change": iv["octave_change"], "source": source}, "named_" + source if source != "carried" else "carried_along_its_part",
            detail)
