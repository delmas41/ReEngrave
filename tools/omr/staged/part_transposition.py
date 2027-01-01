"""ROADMAP 2.671 -- each part's TRANSPOSITION read from its printed name, stored, carried along the part, and written into the file
(STAGED; switch `OMR_PART_TRANSPOSITION_FROM_ITS_NAME`, default ON, landed 2026-12-26: at 0, nothing is filed and the written file is byte-identical).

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

CONVENTION FROM REFERENCES / WHAT WOULD FALSIFY IT / NOT CONFIRMED BY SEAN (the interval table, `INTERVALS`; every row carries its
`source`). Sean sent the conventions to research ("I won't know all the details"); the rows the books SETTLE are written, from
`benchmarks/loss-ledger-2601-2026-12/transposition-conventions-round2-2026-12-25.md` section (c) ("books, round 2, 2026-12-25"):
  FROM REFERENCES (written C sounds; semitones / diatonic steps): HORN in treble clef, named crook: F -7/-4, E -8/-5, E-flat -9/-5,
  D -10/-6, G -5/-3, A-flat -4/-2, A -3/-2, F-sharp -6/-4; with alto/hoch/aigu/high printed C 0 and B-flat -2/-1; with basso/tief/
  grave/low printed C -12 and B-flat -14. TRUMPET and CORNET in treble clef: C 0, D +2, E-flat +3, E +4, F +5 (a fourth HIGHER), B-flat
  -2, A -3. CLARINET in treble clef: B-flat -2, A -3, C 0, D +2, E-flat +3. BASS CLARINET in B-flat: treble clef -14, bass clef -2.
  From the instrument's name alone, only where the staff is that instrument alone: English horn -7, piccolo +12, contrabassoon -12 (the
  double bass keeps its own block in `export._insert_transpose`). German "B" is B-flat and "H" B natural; "Es", "As", "Fis" as printed.
  A crook holds until the page prints another (Forsyth: "at a change of key the name of a new crook is inserted in the part").
  WOULD FALSIFY IT: a written part, transposed by its row, that disagrees with the concert-pitch staves of the same bar on a judged page;
  a crook changed without its name printed; a Litolff/Brahms/Novello plate whose horns sound at another octave than the row says.
  RULED BY SEAN 2026-12-25 ("I trust Adler over the others. One way would be able to look at the range."): a horn "in C" or "in B" with
  NO alto/basso word, treble clef, takes Adler's reading (C as written, B-flat a tone lower) as the DEFAULT, and the part's own plainly
  read notes against the horn's SOUNDING range (a reading is excluded only on two plainly read notes out of range on two bars) (`RANGES`, Adler p.315: B1-F5, pedals G1-Bb1 in range) close the octave
  (`octave_by_range`). HELD (abstain, nothing written, the part marked with its reason; `HELD_BY_CLEF`): ANY horn, trumpet or cornet
  staff in BASS clef (Sean 2026-12-25: "We need more information to decide that. Research."); a crook or pitch word the table lacks; a staff whose clef changes inside it (the
  whole staff on that system abstains, not only from the change: the clef change's bar is not a quantity this lane reads); name and key
  signature disagreeing. TIMPANI: never a transposition (the name is the tuning).
  NOT CONFIRMED BY SEAN: any row; that the old bass-clef horn notation is the one on our plates; that Brahms's unmarked "in C" horns
  are basso.

RULED BY SEAN 2026-12-29, HORNS IN THE OLD NOTATION (ROADMAP 2.740; switch `OMR_OLD_HORN_NOTATION`, default ON 2026-12-31 (Sean); `apply_old_notation`).
Composers of the classical and romantic periods (the dossier's `composer_period`), else a plate engraved before 1900: a horn in C in treble
clef sounds an octave lower and in bass clef as written; the horn in F in bass clef is written a fourth below its sound. OURS: another crook
keeps the same octave between its two clefs. It is the ONLY bass-clef horn rule (lane 2.724 (b)'s unswitched copy is removed): with the
switch off a horn in bass clef is held, as above. Under the switch the range test also reads only notes whose owning staff is this one.

Pure: no record, no file. The switch predicate lives here so every stage asks one function.
"""
from __future__ import annotations

import functools
import glob
import json
import os
import re
import unicodedata
from typing import Any, Dict, Optional, Sequence, Tuple

ENV = "OMR_PART_TRANSPOSITION_FROM_ITS_NAME"


def enabled() -> bool:
    """`OMR_PART_TRANSPOSITION_FROM_ITS_NAME`, default ON, landed 2026-12-26 (landing run 10): ON unless set to 0, false, no or off; unset and empty are ON."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


# ── ROADMAP 2.740: horns in the old notation (switch `OMR_OLD_HORN_NOTATION`, default ON 2026-12-31 (Sean)) ─────────────────────────────────────
#: THE RULE, as Sean said it (2026-12-29; DECISIONS, page-facts "A horn in bass clef"): "Treble clef sounds an octave lower in this era -
#: bass clef for C horns sound as written"; for the horn in F, bass clef before 1900 is written a fourth below where it sounds;
#: "Use traditional (old) horn engraving rules with all composers from the classical period" -- "Classical and romantic"; for the rest the
#: YEAR OF ENGRAVING decides.
#: OURS (not his): another crook keeps the same difference between its two clefs -- bass clef an octave above its treble-clef reading.
#: NEVER for a composer whose period is not on file as classical or romantic AND whose engraving year is unknown or 1900 or later; never
#: from the instrument's name alone; never changes a treble-clef reading 2.671 already writes; never guesses a period (the dossier's
#: `composer_period`, else absent); never a horn whose pitch word is "alto" in bass clef, never a horn "in B flat" with no alto/basso
#: word (its treble octave is not ruled), never a staff holding a clef whose kind was not read, or a clef other than treble or bass.
#: WHERE EACH VALUE IS READ: the pitch is READ TEXT (the staff's margin label, as 2.671); the clef in force is the INK-read clef
#: (`Q.CLEF`, and each clef printed inside the staff, `Q.CLAIMED_AREA`); period and year are CATALOG/DOSSIER facts, not read off the page.
OLD_ENV = "OMR_OLD_HORN_NOTATION"
OLD_REASON = "old_horn_notation"
OLD_PERIODS = ("classical", "romantic")
SEAN_OLD = "Sean 2026-12-29 (old horn notation)"
OURS_OLD_NOTE = "old horn notation, bass clef taken an octave above its treble-clef reading"
_SEAN_CROOKS = ("C", "F")
DOSSIER_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "data", "dossiers")
#: the 2.671 abstentions a treble-clef horn in C may be filled from (nothing was written there)
_FILLABLE = frozenset({"no_octave_fits_the_range", "both_octaves_fit_no_default", "range_entry_not_filled"})


def old_notation_enabled() -> bool:
    """`OMR_OLD_HORN_NOTATION`, default ON 2026-12-31 (Sean); 0/false/no/off turns it off."""
    return os.environ.get(OLD_ENV, "").strip().lower() not in ("0", "false", "no", "off")


@functools.lru_cache(maxsize=None)
def composer_period(composer: Optional[str], directory: str = DOSSIER_DIR) -> Optional[str]:
    """The period a dossier files for exactly this composer string (`composer_period.period`), or None: no dossier of his carries one, or
    two disagree. Never inferred from a name, a date or a title."""
    if not composer:
        return None
    found = set()
    for path in sorted(glob.glob(os.path.join(directory, "*.json"))):
        try:
            with open(path, encoding="utf-8") as fh:
                d = json.load(fh)
        except (OSError, ValueError):
            continue
        if d.get("composer") == composer and isinstance(d.get("composer_period"), dict):
            found.add(d["composer_period"].get("period"))
    return found.pop() if len(found) == 1 else None


@functools.lru_cache(maxsize=None)
def composed_year(work_id: Optional[str], directory: str = DOSSIER_DIR) -> Optional[int]:
    """The year a dossier files as when this library work (`composed_year.work`) was COMPOSED, or None: none carries one, or two disagree.
    Never inferred from a composer, a period, a plate or an engraving year (ROADMAP 2.762)."""
    if not work_id:
        return None
    found = set()
    for path in sorted(glob.glob(os.path.join(directory, "*.json"))):
        try:
            with open(path, encoding="utf-8") as fh:
                d = json.load(fh)
        except (OSError, ValueError):
            continue
        c = d.get("composed_year")
        if isinstance(c, dict) and c.get("work") == work_id:
            found.add(c.get("year"))
    year = found.pop() if len(found) == 1 else None
    return year if isinstance(year, int) else None


def engraving_year(publisher: Optional[str], year: Any) -> Optional[int]:
    """The year the catalog gives this plate, or None. The catalog keeps the first four figures that look like a year, so a PLATE NUMBER
    can stand there ("... plate Part. B. 1688"): believed only where it is printed before the word "plate". (As lane 2.724.)"""
    y = str(year or "").strip()
    if not re.fullmatch(r"\d{4}", y):
        return None
    before_plate = re.split(r"\bplates?\b", str(publisher or ""), maxsplit=1, flags=re.I)[0]
    return int(y) if re.search(r"\b%s\b" % y, before_plate) else None


def old_notation_by(composer: Optional[str], publisher: Optional[str], year: Any,
                    directory: str = DOSSIER_DIR) -> Optional[str]:
    """What puts this score in the old notation -- `"composer_is_romantic"`, `"engraved_1880"` -- or None (not known to be: held as today).
    The composer's period decides first; the year of engraving is for the rest (Sean 2026-12-29)."""
    period = composer_period(composer, directory)
    if period in OLD_PERIODS:
        return "composer_is_" + period
    y = engraving_year(publisher, year)
    return "engraved_%d" % y if y is not None and y < 1900 else None


def old_rows(pitch: Optional[str], register: Optional[str]) -> Dict[str, Tuple[int, int, int]]:
    """`{clef: (diatonic, chromatic, octave_change)}` for a horn in the old notation; a clef missing from it is not ruled (held).
    Treble: the crook's own written row; the unworded "in C" is Sean's "an octave lower". Bass: the same an octave up."""
    out: Dict[str, Tuple[int, int, int]] = {}
    row = INTERVALS.get(("Horn", pitch, register, "treble", None))
    if row is not None and row["status"] == OPEN and pitch == "C" and register is None:
        row = _w(0, 0, -1)
    if row is None or row["status"] != WRITTEN:
        return out
    out["treble"] = (row["diatonic"], row["chromatic"], row["octave_change"])
    if register != "alto":
        d, c, o = out["treble"]
        o += 1
        if o == 1 and c < 0:                 # "a fifth down, an octave up" is said as a fourth up
            d, c, o = d + 7, c + 12, 0
        out["bass"] = (d, c, o)
    return out


def apply_old_notation(value: Optional[Dict[str, Any]], reason: str, detail: Dict[str, Any], *, clef: Optional[str],
                       clefs_inside: Sequence[Optional[str]], named: Tuple[Optional[Dict[str, Any]], str, Dict[str, Any]],
                       by: str) -> Tuple[Optional[Dict[str, Any]], str, Dict[str, Any]]:
    """The old notation applied to 2.671's answer for ONE horn staff. `value, reason, detail`: what 2.671 decided. `named`: `decide_staff`
    for the same staff asked as a treble staff with no clef change inside, which settles the printed pitch (every name and key check).
    `by`: `old_notation_by`'s word. Returns 2.671's answer unchanged wherever the rule does not reach."""
    same = (value, reason, detail)
    pv, pr, pd = named
    if pv is None and pr != OPEN:
        return same
    pitch, register = pd.get("pitch"), pd.get("register")
    rows = old_rows(pitch, register)
    kinds = [clef] + list(clefs_inside)
    if any(k not in rows for k in kinds):
        return same
    mixed = any(k != clef for k in clefs_inside)
    d, c, o = rows[clef]
    agrees = value is not None and (value.get("diatonic"), value.get("chromatic"), value.get("octave_change")) == (d, c, o)
    if not mixed and clef == "treble" and not (pitch == "C" and (reason == "octave_by_default" or (value is None and reason in _FILLABLE)
                                                                  or (reason == "octave_turned_by_range" and agrees))):
        return same                           # a treble-clef reading from a printed word or the part's own notes is never changed here
    ours = "bass" in kinds and pitch not in _SEAN_CROOKS
    out = {"instrument": "Horn", "pitch": pitch, "register": register, "diatonic": d, "chromatic": c, "octave_change": o,
           "source": SEAN_OLD, "note": OURS_OLD_NOTE if ours else None, "old_notation": True,
           "by_clef": {k: list(rows[k]) for k in sorted(set(kinds))} if mixed else None}
    det = dict(detail, pitch=pitch, register=register, old_notation_by=by, was=reason)
    return out, OLD_REASON, det


# ── the interval table: DATA, one place ────────────────────────────────────────────────────────────────────────────────────────────
#: Row status words.
WRITTEN = "written"                      # FROM REFERENCES (docstring): the interval is written
HELD = "held"                            # the books do not settle it from the page: abstain, mark the part
BOOKS = "books, round 2, 2026-12-25"     # the source of every written row
ASSUMED = WRITTEN                        # (round-1 name, kept for readers of older reports)
AWAITING_RESEARCH = "awaiting_research"  # no row uses it now; kept so an older verdict's reason still reads
NEEDS_ERA = "needs_era"                  # a row that cannot answer without the score's era; abstains

#: the held rows' reasons (each abstains and MARKS the part)
HELD_NO_WORD = "held_the_books_disagree_on_a_horn_in_c_or_b_flat_with_no_alto_or_basso_word"
HELD_BASS_CLEF = "held_a_brass_staff_in_bass_clef_old_or_new_notation"


def _w(d: int, c: int, o: int = 0) -> Dict[str, Any]:
    return {"diatonic": d, "chromatic": c, "octave_change": o, "status": WRITTEN, "source": BOOKS}


def _held(why: str) -> Dict[str, Any]:
    return {"diatonic": None, "chromatic": None, "octave_change": None, "status": HELD, "why": why, "source": BOOKS}


OPEN = "octave_open"                     # the interval is known within the octave; the range step closes the octave
ADLER = "Adler, ruled by Sean 2026-12-25"


def _open(candidates: Dict[str, Dict[str, Any]], default: Optional[str]) -> Dict[str, Any]:
    return {"diatonic": None, "chromatic": None, "octave_change": None, "status": OPEN, "why": OPEN, "source": ADLER if default else BOOKS,
            "candidates": candidates, "default": default}


#: (instrument, named pitch or None for the name alone, alto/basso word, clef, era hint) -> row. Sounding = written + the interval
#: (MusicXML `<transpose>`'s own sense: `chromatic`/`diatonic` within the octave, `octave_change` beside them). A key absent from this
#: table abstains `no_row` (a crook the table lacks: held, marked).
_HORN = {"F": _w(-4, -7), "E": _w(-5, -8), "Eb": _w(-5, -9), "D": _w(-6, -10), "G": _w(-3, -5), "Ab": _w(-2, -4), "A": _w(-2, -3),
         "F#": _w(-4, -6)}
_TRUMPET = {"C": _w(0, 0), "D": _w(1, 2), "Eb": _w(2, 3), "E": _w(2, 4), "F": _w(3, 5), "Bb": _w(-1, -2), "A": _w(-2, -3)}
INTERVALS: Dict[Tuple[str, Optional[str], Optional[str], str, Optional[str]], Dict[str, Any]] = {
    **{("Horn", p, None, "treble", None): r for p, r in _HORN.items()},
    ("Horn", "C", "alto", "treble", None): _w(0, 0),
    ("Horn", "Bb", "alto", "treble", None): _w(-1, -2),
    ("Horn", "C", "basso", "treble", None): _w(0, 0, -1),
    ("Horn", "Bb", "basso", "treble", None): _w(-1, -2, -1),
    # Sean 2026-12-25 ("I trust Adler over the others. One way would be able to look at the range."): no alto/basso word -- Adler's
    # reading is the DEFAULT, and the part's own plainly read notes against the horn's sounding range close the octave
    ("Horn", "C", None, "treble", None): _open({"as_written": _w(0, 0), "octave_lower": _w(0, 0, -1)}, "as_written"),
    ("Horn", "Bb", None, "treble", None): _open({"as_written": _w(-1, -2), "octave_lower": _w(-1, -2, -1)}, "as_written"),
    **{(inst, p, None, "treble", None): r for inst in ("Trumpet", "Cornet") for p, r in _TRUMPET.items()},
    ("Clarinet", "Bb", None, "treble", None): _w(-1, -2),
    ("Clarinet", "A", None, "treble", None): _w(-2, -3),
    ("Clarinet", "C", None, "treble", None): _w(0, 0),
    ("Clarinet", "D", None, "treble", None): _w(1, 2),
    ("Clarinet", "Eb", None, "treble", None): _w(2, 3),
    ("Bass clarinet", "Bb", None, "treble", None): _w(-1, -2, -1),
    ("Bass clarinet", "Bb", None, "bass", None): _w(-1, -2),
    ("English horn", None, None, "treble", None): _w(-4, -7),
    ("English horn", "F", None, "treble", None): _w(-4, -7),
    ("Piccolo", None, None, "treble", None): _w(0, 0, 1),
    ("Contrabassoon", None, None, "bass", None): _w(0, 0, -1),
}
#: HELD whatever the crook: (instrument, clef) -> reason. ONE data row per case, easy to open later. A horn in bass clef: Sean 2026-12-25
#: "I don't know about the transposition. We need more information to decide that. Research." (old notation sounds an octave from the
#: new; no book gives a page test). Trumpets and cornets in bass clef: the books give no row.
HELD_BY_CLEF: Dict[Tuple[str, str], str] = {
    ("Horn", "bass"): "held_horn_in_bass_clef_old_or_new_notation_not_decided",
    ("Trumpet", "bass"): HELD_BASS_CLEF,
    ("Cornet", "bass"): HELD_BASS_CLEF,
}

#: The ranges, from Adler (`benchmarks/loss-ledger-2601-2026-12/adler-ranges-and-defaults-2026-12-25.md` section 1), as pitch names
#: (scientific, C4 = middle C). `sounding`: `(lowest, highest)`; `pedal`: a band below `sounding` that counts IN range for "does it fit"
#: and is recorded as "pedal". ONLY the horn row is used by a rule today (the unmarked horn in C or B, treble clef); the others are data.
RANGES: Dict[str, Dict[str, Any]] = {
    "Horn": {"written": ("F#2", "C6"), "sounding": ("B1", "F5"), "pedal": ("G1", "Bb1"), "used": True,
             "source": "Adler p.315 (valve horn in F, Ex. 10-4); pedals G1-Bb1 pp.315-316"},
    "Trumpet": {"written": ("F#3", "C6"), "sounding": ("F#3", "C6"), "used": False, "source": "Adler p.331 (C trumpet, Ex. 10-45)"},
    "Clarinet": {"written": ("E3", "A6"), "used": False, "source": "Adler p.206 (Ex. 7-54); B-flat sounds D3-G6"},
    "Bass clarinet": {"written": ("D3", "C6"), "used": False, "source": "Adler p.212 (Ex. 7-72)"},
    "English horn": {"written": ("B3", "G6"), "sounding": ("E3", "C6"), "used": False, "source": "Adler p.199 (Ex. 7-43)"},
    "Piccolo": {"written": ("D4", "C7"), "sounding": ("D5", "C8"), "used": False, "source": "Adler p.189 (Ex. 7-20)"},
    "Contrabassoon": {"written": ("Bb1", "Bb4"), "sounding": ("Bb0", "Bb3"), "used": False, "source": "Adler p.226 (Ex. 7-97)"},
    "Contrabass": {"written": ("E2", "Bb4"), "sounding": ("E1", "Bb3"), "used": False, "source": "Adler p.83"},
}
#: a reading is EXCLUDED by the range only on at least this many plainly read notes out of range, on at least this many different bars
#: (manager 2026-12-25: "one stray misread head must not turn a part")
MIN_OUT_WITNESSES = 2

#: Instruments built in ONE key whose name, printing no pitch, gives a transposition only through an `INTERVALS` row keyed `None`
#: (English horn, piccolo, contrabassoon); the double bass is written by its own block (`export._insert_transpose`), never here.
ONE_KEY_REASON = "built_in_one_key_no_row"
DOUBLE_BASS_REASON = "the_double_bass_is_written_by_its_own_block"
SHARED_REASON = "a_shared_staff_takes_no_transposition_from_its_name"

# ── reading the pitch a name prints ──────────────────────────────────────────────────────────────────────────────────────────────
#: a pitch letter and what is printed attached to it: German -es/-s/-is, English b / flat / sharp, the signs themselves.
_TOK = r"([a-h])(\s*-?\s*flat\b|\s*-?\s*sharp\b|\s*♭|\s*♯|is\b|es\b|s\b|b\b)?"
_IN_RE = re.compile(r"\bin\s+" + _TOK)
_PAREN_RE = re.compile(r"\(\s*" + _TOK + r"\s*\)")
_SOLFEGE_RE = re.compile(r"\b(?:in|en)\s+(do|re|mi|fa|sol|la|si|ut)\b")
_REGISTER_RE = re.compile(r"\b(basso|alto|tief|hoch|aigu|grave|high|low)\b")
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
               register={"tief": "basso", "grave": "basso", "low": "basso", "hoch": "alto", "aigu": "alto", "high": "alto"}.get(reg.group(1), reg.group(1)) if reg else None)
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
    """`{"diatonic", "chromatic", "octave_change", "status", "source", "why"}` from `INTERVALS`; the numbers None and `why` set where
    the row is held or absent (`HELD_NO_WORD`, `HELD_BASS_CLEF`, `clef_not_read`, `no_row`, `no_row_for_this_clef`)."""
    none = {"diatonic": None, "chromatic": None, "octave_change": None, "status": None, "source": None}
    if clef is None:
        return dict(none, why="clef_not_read")
    if (instrument, clef) in HELD_BY_CLEF:
        return dict(none, status=HELD, source=BOOKS, why=HELD_BY_CLEF[(instrument, clef)])
    row = INTERVALS.get((instrument, pitch, register, clef, era))
    if row is None:
        if any(k[0] == instrument and k[1] == pitch and k[2] == register for k in INTERVALS):
            return dict(none, why="no_row_for_this_clef")
        return dict(none, why="no_row")
    if row["status"] == OPEN:
        return dict(none, status=OPEN, source=row["source"], why=OPEN, candidates=row["candidates"], default=row["default"])
    if row["status"] != WRITTEN:
        return dict(none, status=row["status"], source=row["source"], why=row.get("why") or row["status"])
    return {"diatonic": row["diatonic"], "chromatic": row["chromatic"], "octave_change": row["octave_change"], "status": WRITTEN,
            "source": row["source"], "why": None}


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


def midi_of(name: str, alter: int = 0) -> Optional[int]:
    """"C4" -> 60, "F#2" -> 42, "Bb1" -> 34 (the record's `Q.PITCH` value is a natural letter and octave)."""
    m = re.fullmatch(r"([A-Ga-g])(#|b)?(-?\d+)", str(name or ""))
    if not m:
        return None
    acc = {"#": 1, "b": -1}.get(m.group(2) or "", 0)
    return 12 * (int(m.group(3)) + 1) + _NATURAL[m.group(1).upper()] + acc + int(alter)


def name_of(midi: Optional[int]) -> Optional[str]:
    if midi is None:
        return None
    return ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"][midi % 12] + str(midi // 12 - 1)


def octave_by_range(written: Sequence[Any], candidates: Dict[str, Dict[str, Any]], default: Optional[str],
                    entry: Optional[Dict[str, Any]], min_out: int = MIN_OUT_WITNESSES,
                    instrument: str = "horn") -> Tuple[Optional[str], str, Dict[str, Any]]:
    """Sean 2026-12-25: "If it is playing something that is out of range then the octave would be the other direction." The part's own
    WRITTEN notes read plainly (`written`: `(Q.PITCH name, bar key)` pairs, or bare names; never a guessed note), sounded under each
    candidate, against the instrument's SOUNDING range (`RANGES`; its `pedal` band counts in range and is recorded). A reading is
    EXCLUDED only where at least `min_out` witnesses on at least `min_out` different bars sound outside the range. On a valveless horn
    the written notes are the same in every crook: the test speaks through the sounding range, usually at the TOP.
    Returns `(chosen candidate or None, outcome, detail)`; outcomes:
      `octave_by_range` -- the default stands and the other reading is excluded (it FOLLOWS);
      `octave_turned_by_range` -- the default is excluded and the other is not (it FOLLOWS; written with a note saying so);
      `octave_by_default` -- neither is excluded (a labelled default, written with a note); `both_octaves_fit_no_default`,
      `no_octave_fits_the_range` (held, marked), `range_entry_not_filled`.
    `detail`: the witnesses (name, bar), their count, the lowest and highest written note, per reading the lowest and highest sounding
    note, the margin in semitones (the smaller distance inside the range's ends; negative = outside), the notes out of range and those in
    the pedal band. The key's alteration is not applied to a natural-letter witness: the margin is exact to a semitone."""
    ws = [(w, None) if isinstance(w, str) else (str(w[0]), w[1]) for w in written]
    ws = [(n, b, midi_of(n)) for n, b in ws if midi_of(n) is not None]
    ms = sorted(m for _n, _b, m in ws)
    detail: Dict[str, Any] = {"witnesses": len(ws), "witness_notes": [[n, b] for n, b, _m in ws], "written_low": name_of(ms[0]) if ms else None,
                              "written_high": name_of(ms[-1]) if ms else None, "default": default, "min_out": min_out, "readings": {}}
    rng = (entry or {}).get("sounding")
    if not rng:
        return None, "range_entry_not_filled", detail
    lo, hi = midi_of(rng[0]), midi_of(rng[1])
    pedal = (entry or {}).get("pedal")
    plo = midi_of(pedal[0]) if pedal else lo
    detail.update(range=list(rng), pedal=list(pedal) if pedal else None, range_source=(entry or {}).get("source"))
    excluded = []
    for name, iv in candidates.items():
        shift = int(iv["chromatic"]) + 12 * int(iv.get("octave_change") or 0)
        snd = [(n, b, m + shift) for n, b, m in ws]
        out = [(n, b, x) for n, b, x in snd if x < plo or x > hi]
        ped = [(n, b, x) for n, b, x in snd if plo <= x < lo]
        a = min((x for *_r, x in snd), default=None)
        z = max((x for *_r, x in snd), default=None)
        margin = None if a is None else min(a - plo, hi - z)
        bars = {b for _n, b, _x in out}
        ex = len(out) >= min_out and len(bars if None not in bars else range(len(out))) >= min_out
        detail["readings"][name] = {"sounding_low": name_of(a), "sounding_high": name_of(z), "margin": margin,
                                    "out_of_range": [[n, b, name_of(x)] for n, b, x in out], "pedal": [[n, b, name_of(x)] for n, b, x in ped],
                                    "excluded": ex}
        if ex:
            excluded.append(name)
    fits = [n for n in candidates if n not in excluded]
    detail["fits"] = fits
    if not fits:
        return None, "no_octave_fits_the_range", detail
    if default is None:
        return (fits[0], "octave_by_range", detail) if len(fits) == 1 else (None, "both_octaves_fit_no_default", detail)
    if default in fits:
        return default, ("octave_by_default" if len(fits) > 1 else "octave_by_range"), detail
    if len(fits) == 1:
        turned = fits[0]
        r = detail["readings"][default]
        top = max(r["out_of_range"], key=lambda t: abs(midi_of(t[2]) - (hi if midi_of(t[2]) > hi else plo)))
        above = midi_of(top[2]) > hi
        over = (midi_of(top[2]) - hi) if above else (plo - midi_of(top[2]))
        way = "lower" if (int(candidates[turned].get("octave_change") or 0) < int(candidates[default].get("octave_change") or 0)) else "higher"
        detail["note_words"] = (f"octave {way} by range: written {top[0]} would sound {'above' if above else 'below'} the {instrument}; "
                                f"margin {over} semitones")
        return turned, "octave_turned_by_range", detail
    return None, "both_octaves_fit_no_default", detail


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


def _one_key(inst: Any, clef: Optional[str], shared: bool, key_written: Optional[int], system_concert: Optional[int],
             detail: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], str, Dict[str, Any]]:
    """An instrument built in one key whose part prints no pitch: its row keyed `None` (English horn, piccolo, contrabassoon), ONLY where
    the staff is that instrument alone; the double bass keeps its own block."""
    if inst.name == "Contrabass":
        return None, DOUBLE_BASS_REASON, detail
    if shared:
        return None, SHARED_REASON, detail
    iv = interval_for(inst.name, None, None, clef)
    detail.update(source="its_kind_alone", row=iv.get("status") or iv.get("why"), row_source=iv.get("source"))
    if iv["chromatic"] is None:
        return None, (ONE_KEY_REASON if iv["why"] in ("no_row", "no_row_for_this_clef") else "interval_" + str(iv["why"])), detail
    check = "not_checked"
    if inst.family == KEY_WITNESS_FAMILY and key_written is not None and system_concert is not None:
        st, al, _o = sounding_pitch(("C", 0, 4), iv)
        expected = int(system_concert) - fifths_of(st, al)
        check = "agrees" if int(key_written) == expected else "disagrees"
        detail.update(key_written=key_written, system_concert=system_concert, key_expected=expected)
    detail["key_check"] = check
    if check == "disagrees":
        return None, "name_and_key_signature_disagree", detail
    return ({"instrument": inst.name, "pitch": None, "register": None, "diatonic": iv["diatonic"], "chromatic": iv["chromatic"],
             "octave_change": iv["octave_change"], "source": "its_kind_alone"}, "named_by_its_kind_alone", detail)


# ── EVALUATE's decision for one staff (pure; `consequences.carry_part_transposition` reads the log into it) ────────────────────────
#: the named-verdict exits after which the earlier pitch may be carried (the label prints NO pitch); any other exit (a pitch printed and
#: not read) stops the carry
CARRY_PAST = frozenset({"no_label_read", "prints_no_pitch"})
#: the reasons that MARK the part in the file (red "transposition?"): something printed or read disagrees
MARKED = frozenset({"name_and_key_signature_disagree", "a_pitch_is_printed_here_and_not_read", "name_and_instrument_disagree",
                    "its_part_prints_two_pitches_at_one_system", "its_clef_changes_inside_the_staff", *("interval_" + r for r in HELD_BY_CLEF.values()),
                    "interval_no_row", "interval_no_row_for_this_clef", "no_octave_fits_the_range", "both_octaves_fit_no_default",
                    "range_entry_not_filled"})
#: the decided reasons that carry a NOTE at the part (a labelled default: "nothing uncertain is written unmarked")
NOTED = frozenset({"octave_by_default", "octave_turned_by_range", OLD_REASON})
#: the families whose own key signature is a witness (horns and trumpets print none by convention; timpani is a tuning)
KEY_WITNESS_FAMILY = "woodwind"


def decide_staff(*, named: Optional[Dict[str, Any]], instrument: Optional[str], clef: Optional[str], here: Tuple[int, int],
                 mates: Sequence[Tuple[Tuple[int, int], str, Dict[str, Any]]], key_written: Optional[int],
                 system_concert: Optional[int], shared: bool = False, clefs_inside: Sequence[Optional[str]] = ()
                 ) -> Tuple[Optional[Dict[str, Any]], str, Dict[str, Any]]:
    """`(value or None, reason, detail)` for one staff's `Q.PART_TRANSPOSITION`.

    `named`: this staff's own `Q.TRANSPOSITION_NAMED` (a `read_named` dict; `pitch` None when it abstained), or None if none was filed;
    `instrument`: its own decided instrument, else its part's name; `here`: (page, system); `mates`: `((page, system), staff key, named)`
    of every OTHER staff of its DECIDED slot; `key_written`: its own decided key (fifths) or None; `system_concert`: the concert key the
    system's concert-pitch staves read (their most common decided key) or None; `shared`: the staff (or its part) is printed for two
    instruments ("Flauto II e Piccolo"); `clefs_inside`: the kinds of the clefs printed INSIDE the staff (None: a change whose kind is
    unread). An `OPEN` row returns `(None, "octave_open", detail)` with the candidates in `detail["open"]`: the range step
    (`octave_by_range`, called by the EVALUATE rule with the part's plainly read notes) closes it."""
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
    if any(k != clef for k in clefs_inside):
        return None, "its_clef_changes_inside_the_staff", dict(detail, clefs_inside=[str(k) for k in clefs_inside])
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
                return _one_key(inst, clef, shared, key_written, system_concert, detail)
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
    detail["row_source"] = iv.get("source")
    if iv.get("status") == OPEN:
        detail["open"] = {"candidates": iv["candidates"], "default": iv["default"], "row": [inst.name, pitch, register, clef]}
        return None, OPEN, detail
    if iv["chromatic"] is None:
        # ROADMAP 2.675 (1): the two words a missing row gives are NAMED here, so the reason-word checks can see who returns them;
        # every other `why` is one of `HELD_BY_CLEF`'s, joined as before. The words returned are exactly as they were.
        if iv["why"] == "no_row":
            return None, "interval_no_row", detail
        if iv["why"] == "no_row_for_this_clef":
            return None, "interval_no_row_for_this_clef", detail
        return None, "interval_" + str(iv["why"]), detail
    return ({"instrument": inst.name, "pitch": pitch, "register": register, "diatonic": iv["diatonic"], "chromatic": iv["chromatic"],
             "octave_change": iv["octave_change"], "source": source}, "named_" + source if source != "carried" else "carried_along_its_part",
            detail)
