"""ROADMAP 2.671 -- each part's transposition read from its printed name (STAGED; switch `OMR_PART_TRANSPOSITION_FROM_ITS_NAME`, built OFF).
ADJUDICATE `adjudicators/part_transposition.adjudicate_transposition_named`, EVALUATE `consequences.carry_part_transposition`, EXPORT
`export._insert_part_transpose` / `part_transposition_of` and `lilypond._part_transposition_lines`; the pure rule `part_transposition`.

Controls are REAL rows (CLAUDE rule 7): the margin labels exactly as the readers read them on the 2026-12-25 fresh reads and the standing
verdicts the rule reads (`fixtures/part_transposition_2_671.json`: Litolff full size f013/f0259/f078, Brahms br014, Novello nov). What the
page prints is Probe DD's look at the first-system margin crops (ledger FINDINGS "PROBE DD"): Litolff Clarinetti in B, Corni in Es, Trombe
in C; Brahms Klarinetten in B, horns (C) and (Es), Trompeten in C; Novello Clarinetti in A, Corni in F, Trombe in F.
"""
import collections
import json
import os

import pytest

from tools.omr.staged import part_transposition as PT

HERE = os.path.dirname(__file__)
FX = os.path.join(HERE, "fixtures", "part_transposition_2_671.json")

#: Probe DD's look at the print: (doc, decided slot) -> the pitch the part's name prints
PRINTED = {
    "lit": {2: "Bb", 4: "Eb", 5: "C"},
    "bra": {2: "Bb", 5: "C", 6: "Eb", 7: "C"},
    "nov": {3: "A", 5: "F", 6: "F", 7: "F"},
}
PUB = {"f013": "lit", "f0259": "lit", "f078": "lit", "br014": "bra", "nov": "nov"}


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(PT.ENV, "1")


def _fx():
    with open(FX) as f:
        return json.load(f)["docs"]


# ── the switch ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_switch_is_on_unset_and_a_deny_list(monkeypatch):
    """Landed ON 2026-12-26 (landing run 10): unset and empty are ON; only 0, off, no, false turn it OFF."""
    monkeypatch.delenv(PT.ENV, raising=False)
    assert PT.enabled() is True
    for v in ("", "1", "true", "YES", "on", "2"):
        monkeypatch.setenv(PT.ENV, v)
        assert PT.enabled() is True
    for v in ("0", "off", "no", "false", " OFF "):
        monkeypatch.setenv(PT.ENV, v)
        assert PT.enabled() is False


# ── what a name prints: the real labels ───────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("label,instrument,pitch", [
    ("Clarinetti in B.", "Clarinet", "Bb"), ("Corni in Es.", "Horn", "Eb"), ("Trombe in C.", "Trumpet", "C"),
    ("2 Klarinetten in B", "Clarinet", "Bb"), ("Klar. (B)", "Clarinet", "Bb"), ("Hr. (C)", "Horn", "C"), ("(C) Hr.", "Horn", "C"),
    ("Hr. (Es)", "Horn", "Eb"), ("2 Trompeten in C", "Trumpet", "C"), ("Trpt. (C)", "Trumpet", "C"),
    ("Clarinetti in A.", "Clarinet", "A"), ("Corni I & II in F.", "Horn", "F"), ("Trombe in F.", "Trumpet", "F"),
])
def test_the_pitch_a_real_name_prints(label, instrument, pitch):
    got = PT.read_named(label)
    assert (got["instrument"], got["pitch"]) == (instrument, pitch)


@pytest.mark.parametrize("label,pitch", [("(Es)", "Eb"), ("(C)", "C"), ("in C 1 2", "C")])
def test_a_crook_printed_alone_states_a_pitch_and_no_instrument(label, pitch):
    """Brahms p0 horns 'in C 1 2' and p4 '(C)', '(Es)': the margin prints the crook without the instrument word."""
    got = PT.read_named(label)
    assert got["pitch"] == pitch and got["instrument"] is None


@pytest.mark.parametrize("label", ["Cl.", "Cor.", "Tr.", "Trpt.", "Horner 4 | : |", "Flauti.", "Kontrafagott", "Basso."])
def test_never_from_the_instrument_name_alone(label):
    """'Cl.' names a clarinet and no pitch: nothing is defaulted (the lexicon's default B-flat is NOT a reading)."""
    got = PT.read_named(label)
    assert got["pitch"] is None and got["why"] == "prints_no_pitch"


@pytest.mark.parametrize("label", ["Timpani in C.G.", "Pauken in C u. G", "Timpani G.D."])
def test_never_a_timpani_tuning(label):
    got = PT.read_named(label)
    assert got["pitch"] is None and got["why"] == "a_timpani_tuning_is_not_a_transposition"


def test_no_label_read():
    assert PT.read_named(None)["why"] == "no_label_read"
    assert PT.read_named("  ")["why"] == "no_label_read"


@pytest.mark.parametrize("label,why", [
    ("Horns in E-flat", "name_read_two_ways"),     # the lexicon reads E natural: abstain, never E
    ("Horns in E♭", "name_read_two_ways"),
    ("Cors in Mi b", "pitch_word_not_read"),      # the lexicon reads B-flat from the bare 'b': abstain, never B-flat
])
def test_lexicon_faults_abstain_never_a_wrong_pitch(label, why):
    """Probe DD's lexicon faults that would store a WRONG pitch: each abstains here. `key_consensus.resolve_label` is NOT changed (LEGACY
    shares it): its existing answer stays, and this reader is added beside it."""
    from tools.omr.key_consensus import resolve_label
    got = PT.read_named(label)
    assert got["pitch"] is None and got["why"] == why
    assert resolve_label("Horns in E-flat")[1] == -4      # the shared lexicon's own (wrong) answer is left exactly as it was


def test_basso_word_is_kept_not_dropped():
    got = PT.read_named("Corni in B basso")
    assert got["pitch"] == "Bb" and got["register"] == "basso"
    got = PT.interval_for("Horn", "Bb", "basso", "treble")
    assert (got["diatonic"], got["chromatic"], got["octave_change"]) == (-1, -2, -1)     # -14: a ninth lower


@pytest.mark.parametrize("label,register", [("Corni in C alto", "alto"), ("Corni in B hoch", "alto"), ("Horn in F (low)", "basso"),
                                            ("Hörner in B tief", "basso")])
def test_every_register_word_the_books_name(label, register):
    assert PT.read_named(label)["register"] == register


def test_a_french_solfege_pitch_is_printed_and_not_read():
    """"Cors en ut grave" prints a pitch: it must not read as a name with no pitch (which would let an earlier crook carry past it)."""
    assert PT.read_named("Cors en ut grave")["why"] == "pitch_word_not_read"


def test_english_flat_sign_reads_right():
    assert PT.read_named("Clarinet in B\u266d")["pitch"] == "Bb"


# ── the interval table (books, round 2, 2026-12-25; Sean's rulings of the same day) ────────────────────────────────────────────────
def test_clarinets_are_written_from_the_books():
    assert PT.interval_for("Clarinet", "Bb", None, "treble") == {"diatonic": -1, "chromatic": -2, "octave_change": 0,
                                                                 "status": PT.WRITTEN, "source": PT.BOOKS, "why": None}
    assert PT.interval_for("Clarinet", "A", None, "treble")["chromatic"] == -3


@pytest.mark.parametrize("inst,pitch,register,clef,semis,steps,octave", [
    ("Horn", "F", None, "treble", -7, -4, 0), ("Horn", "E", None, "treble", -8, -5, 0), ("Horn", "Eb", None, "treble", -9, -5, 0),
    ("Horn", "D", None, "treble", -10, -6, 0), ("Horn", "G", None, "treble", -5, -3, 0), ("Horn", "Ab", None, "treble", -4, -2, 0),
    ("Horn", "A", None, "treble", -3, -2, 0), ("Horn", "F#", None, "treble", -6, -4, 0),
    ("Horn", "C", "alto", "treble", 0, 0, 0), ("Horn", "Bb", "alto", "treble", -2, -1, 0), ("Horn", "C", "basso", "treble", 0, 0, -1),
    ("Trumpet", "C", None, "treble", 0, 0, 0), ("Trumpet", "D", None, "treble", 2, 1, 0), ("Trumpet", "Eb", None, "treble", 3, 2, 0),
    ("Trumpet", "E", None, "treble", 4, 2, 0), ("Trumpet", "F", None, "treble", 5, 3, 0), ("Trumpet", "Bb", None, "treble", -2, -1, 0),
    ("Trumpet", "A", None, "treble", -3, -2, 0), ("Cornet", "Bb", None, "treble", -2, -1, 0),
    ("Clarinet", "C", None, "treble", 0, 0, 0), ("Clarinet", "D", None, "treble", 2, 1, 0), ("Clarinet", "Eb", None, "treble", 3, 2, 0),
    ("Bass clarinet", "Bb", None, "treble", -2, -1, -1), ("Bass clarinet", "Bb", None, "bass", -2, -1, 0),
    ("English horn", None, None, "treble", -7, -4, 0), ("Piccolo", None, None, "treble", 0, 0, 1),
    ("Contrabassoon", None, None, "bass", 0, 0, -1),
])
def test_the_rows_the_books_settle(inst, pitch, register, clef, semis, steps, octave):
    got = PT.interval_for(inst, pitch, register, clef)
    assert (got["chromatic"], got["diatonic"], got["octave_change"], got["source"]) == (semis, steps, octave, PT.BOOKS)


def test_a_horn_in_c_or_b_flat_with_no_word_leaves_the_octave_open_with_adler_the_default():
    c = PT.interval_for("Horn", "C", None, "treble")
    assert c["status"] == PT.OPEN and c["default"] == "as_written" and c["source"] == PT.ADLER
    assert c["candidates"]["as_written"]["octave_change"] == 0 and c["candidates"]["octave_lower"]["octave_change"] == -1
    b = PT.interval_for("Horn", "Bb", None, "treble")
    assert b["candidates"]["as_written"]["chromatic"] == -2 and b["candidates"]["octave_lower"]["octave_change"] == -1


def test_a_brass_staff_in_bass_clef_is_held_by_one_data_row():
    """No date for the score: a horn in bass clef stays held, as do trumpets and cornets whatever the date (no row in the books)."""
    got = PT.interval_for("Horn", "F", None, "bass")
    assert got["chromatic"] is None and got["why"] == PT.HELD_BY_CLEF[("Horn", "bass")] == PT.HORN_BASS_HELD[None]
    assert PT.interval_for("Horn", "C", None, "bass")["status"] == PT.HELD
    for era in (None, PT.BEFORE_1900, PT.FROM_1900, PT.DATES_SPLIT):
        for inst in ("Trumpet", "Cornet"):
            got = PT.interval_for(inst, "F", None, "bass", era)
            assert got["why"] == PT.HELD_BASS_CLEF and got["chromatic"] is None
        assert PT.interval_for("Trumpet", "F", None, "treble", era)["chromatic"] == 5
        assert PT.interval_for("Horn", "F", None, "treble", era)["chromatic"] == -7         # "treble clef horn parts have consistently ..."
    assert "interval_" + PT.HELD_BY_CLEF[("Horn", "bass")] in PT.MARKED


# ── a horn in bass clef (ROADMAP 2.724) -- Sean 2026-12-29: "any score pre-1900 that has a bass clef for the French horn, assume fourth down"
#: No page we have read prints one, so these are not real rows (CLAUDE rule 7 cannot be met here); the publisher lines are the catalog's own.
LITOLFF_1870 = ("Henry Litolff's Verlag, Braunschweig, 1870, plate 2769", "1870")
HANSEN_1921 = ("Wilhelm Hansen, Copenhagen, 1921, plate 17539", "1921")
NO_YEAR_A_PLATE_NUMBER = ("Breitkopf und Härtel, Leipzig, plate Part. B. 1688", "1688")


def test_a_bass_clef_horn_in_f_before_1900_is_written_a_fourth_below_its_sound():
    got = PT.interval_for("Horn", "F", None, "bass", PT.BEFORE_1900)
    assert (got["diatonic"], got["chromatic"], got["octave_change"]) == (3, 5, 0) and got["source"] == PT.SEAN_BASS_HORN
    assert PT.sounding_pitch(("C", 0, 3), got) == ("F", 0, 3)              # a written C sounds the F a fourth above it
    assert PT.lily_transposition(got) == "f'"


@pytest.mark.parametrize("pitch,register", [("E", None), ("Eb", None), ("D", None), ("G", None), ("Ab", None), ("A", None), ("F#", None),
                                            ("C", "alto"), ("Bb", "alto"), ("C", "basso"), ("Bb", "basso")])
def test_another_crook_is_an_octave_above_its_treble_row_and_labelled_ours(pitch, register):
    got = PT.interval_for("Horn", pitch, register, "bass", PT.BEFORE_1900)
    treble = PT.interval_for("Horn", pitch, register, "treble")
    s, a, o = PT.sounding_pitch(("C", 0, 3), treble)
    assert PT.sounding_pitch(("C", 0, 3), got) == (s, a, o + 1) and got["source"] == PT.OURS_BASS_HORN


@pytest.mark.parametrize("era,why", list(PT.HORN_BASS_HELD.items()))
def test_a_bass_clef_horn_stays_held_where_he_did_not_rule(era, why):
    got = PT.interval_for("Horn", "F", None, "bass", era)
    assert got["chromatic"] is None and got["status"] == PT.HELD and got["why"] == why and "interval_" + why in PT.MARKED


def test_a_bass_clef_horn_whose_octave_is_open_or_whose_crook_has_no_row_is_not_written():
    for p in ("C", "Bb"):
        got = PT.interval_for("Horn", p, None, "bass", PT.BEFORE_1900)
        assert got["chromatic"] is None and got["why"] == PT.HELD_HORN_BASS_OCTAVE_OPEN and "interval_" + got["why"] in PT.MARKED
    assert PT.interval_for("Horn", "B", None, "bass", PT.BEFORE_1900)["why"] == "no_row"


def test_the_era_needs_both_dates_before_1900_and_never_guesses():
    assert PT.score_era(1870) == PT.BEFORE_1900                  # the plate is the later of the two
    assert PT.score_era(1899, 1899) == PT.BEFORE_1900 and PT.score_era(1900) == PT.FROM_1900
    assert PT.score_era(1921, 1876) == PT.DATES_SPLIT            # not ruled: which date counts
    assert PT.score_era(None, 1876) is None and PT.score_era(None) is None
    assert PT.score_era(None, 1905) == PT.FROM_1900 and PT.score_era(1921, 1915) == PT.FROM_1900


def test_a_plate_number_is_never_a_year():
    assert PT.edition_year(*LITOLFF_1870) == 1870 and PT.edition_year(*HANSEN_1921) == 1921
    assert PT.edition_year(*NO_YEAR_A_PLATE_NUMBER) is None and PT.edition_year(None, None) is None and PT.edition_year("Dover", "1870") is None


@pytest.mark.parametrize("printed,clef,label,reason,chromatic", [
    (LITOLFF_1870, "bass", "Corni in F.", "named_own_name", 5),
    (LITOLFF_1870, "treble", "Corni in F.", "named_own_name", -7),
    (HANSEN_1921, "bass", "Corni in F.", "interval_" + PT.HORN_BASS_HELD[PT.FROM_1900], None),
    (NO_YEAR_A_PLATE_NUMBER, "bass", "Corni in F.", "interval_" + PT.HORN_BASS_HELD[None], None),
    (None, "bass", "Corni in F.", "interval_" + PT.HORN_BASS_HELD[None], None),
])
def test_the_rule_reads_the_plates_year_from_the_record(on, printed, clef, label, reason, chromatic):
    from tools.omr.staged import adjudicate, adjudicators  # noqa: F401
    from tools.omr.staged.consequences import carry_part_transposition
    from tools.omr.staged.record import Outcome, Q, Subject
    st = Subject.from_key("staff/0/0/5")
    rows = [{"staff": "staff/0/0/5", "labels": [label], "instrument": "Horn", "part_name": None, "slot": 5, "clef": clef, "key": None}]
    log = _log_with(rows, printed)
    adjudicate.run(log, order=(Q.TRANSPOSITION_NAMED,))
    got = carry_part_transposition(log, st, log.verdict(Q.TRANSPOSITION_NAMED, st))[0]
    assert got.reason == reason and (got.value or {}).get("chromatic") == chromatic
    assert (got.outcome is Outcome.DECIDED) == (chromatic is not None)
    read = [r.id for r in log.rows(Q.DOCUMENT_IDENTITY, Subject.from_key("document"))]
    assert all((i in got.basis) == (clef == "bass") for i in read)          # the date is evidence where it is asked, nowhere else


def test_rows_the_table_lacks_are_held():
    assert PT.interval_for("Clarinet", "Bb", None, "bass")["why"] == "no_row_for_this_clef"
    assert PT.interval_for("Clarinet", "G", None, "treble")["why"] == "no_row"
    assert PT.interval_for("Trumpet", "G", None, "treble")["why"] == "no_row"
    assert PT.interval_for("Horn", "B", None, "treble")["why"] == "no_row"          # "H": B natural, rare, no row
    assert PT.interval_for("Horn", "F", None, None)["why"] == "clef_not_read"
    assert "interval_no_row" in PT.MARKED


# ── the range test (Sean 2026-12-25: "If it is playing something that is out of range then the octave would be the other direction") ──
HORN_C = PT.INTERVALS[("Horn", "C", None, "treble", None)]["candidates"]
HORN = PT.RANGES["Horn"]


def test_the_horn_range_is_adlers():
    assert HORN["sounding"] == ("B1", "F5") and HORN["pedal"] == ("G1", "Bb1") and HORN["used"] is True
    assert all(not r["used"] for k, r in PT.RANGES.items() if k != "Horn")


def test_the_range_test_abstains_without_an_entry():
    chosen, outcome, d = PT.octave_by_range(["C4", "G5"], HORN_C, "as_written", None)
    assert chosen is None and outcome == "range_entry_not_filled" and d["witnesses"] == 2 and outcome in PT.MARKED


def test_the_worked_case_turns_the_octave_and_says_so():
    """The research's worked case: a horn in C, no word, written G3-G5. As written the top sounds 2 semitones above F5; an octave lower
    it fits."""
    ws = [("G3", "0/0/1"), ("G5", "0/0/2"), ("G5", "0/0/3")]
    chosen, outcome, d = PT.octave_by_range(ws, HORN_C, "as_written", HORN)
    assert (chosen, outcome) == ("octave_lower", "octave_turned_by_range") and outcome in PT.NOTED
    assert d["note_words"] == "octave lower by range: written G5 would sound above the horn; margin 2 semitones"
    assert d["readings"]["as_written"]["margin"] == -2 and d["readings"]["as_written"]["sounding_high"] == "G5"
    assert d["readings"]["octave_lower"]["sounding_low"] == "G2" and d["witnesses"] == 3


def test_one_stray_note_never_turns_a_part():
    chosen, outcome, d = PT.octave_by_range([("G4", "b1"), ("A5", "b2")], HORN_C, "as_written", HORN)
    assert (chosen, outcome) == ("as_written", "octave_by_default") and d["readings"]["as_written"]["out_of_range"] == [["A5", "b2", "A5"]]
    chosen, outcome, _d = PT.octave_by_range([("G4", "b1"), ("A5", "b2"), ("A5", "b2")], HORN_C, "as_written", HORN)   # one bar
    assert outcome == "octave_by_default"
    chosen, outcome, _d = PT.octave_by_range([("G4", "b1"), ("A5", "b2")], HORN_C, "as_written", HORN, min_out=1)
    assert outcome == "octave_turned_by_range"


def test_both_fit_takes_adlers_default_and_says_so():
    chosen, outcome, d = PT.octave_by_range([("G3", "a"), ("E5", "b")], HORN_C, "as_written", HORN)
    assert (chosen, outcome) == ("as_written", "octave_by_default") and outcome in PT.NOTED and d["fits"] == ["as_written", "octave_lower"]


def test_only_the_default_fits():
    chosen, outcome, _d = PT.octave_by_range([("F#2", "a"), ("F#2", "b"), ("C4", "c")], HORN_C, "as_written", HORN)
    assert (chosen, outcome) == ("as_written", "octave_by_range")


def test_a_pedal_note_is_in_range_and_recorded():
    chosen, outcome, d = PT.octave_by_range([("A2", "a"), ("C4", "b")], HORN_C, "as_written", HORN)
    assert outcome == "octave_by_default" and d["readings"]["octave_lower"]["pedal"] == [["A2", "a", "A1"]]


def test_neither_fits_writes_nothing_and_marks():
    ws = [("F#2", "a"), ("F#2", "b"), ("A5", "c"), ("A5", "d")]
    chosen, outcome, d = PT.octave_by_range(ws, HORN_C, "as_written", HORN)
    assert chosen is None and outcome == "no_octave_fits_the_range" and outcome in PT.MARKED and d["fits"] == []


def test_a_single_blue_note_out_of_range_never_turns_the_octave(on):
    """Only plainly read notes are witnesses: a guessed (blue) far head -- a `Q.PITCH` with candidates -- out of range must not turn the
    octave. Real Log, the EVALUATE rule; the range filled for this test only."""
    from tools.omr.staged import adjudicate, adjudicators  # noqa: F401
    from tools.omr.staged.consequences import carry_part_transposition
    from tools.omr.staged.record import Candidate, Outcome, Q, Subject, Verdict
    rows = [{"staff": "staff/0/0/5", "labels": ["Corni in C."], "instrument": "Horn", "part_name": None, "slot": 5, "clef": "treble",
             "key": None}]
    log = _log_with(rows)
    adjudicate.run(log, order=(Q.TRANSPOSITION_NAMED,))
    named = log.verdict(Q.TRANSPOSITION_NAMED, Subject.from_key("staff/0/0/5"))
    assert named.value["octave"] == "open"
    blue = (Candidate("A5", 1.0), Candidate("G5", 1.0))
    for i, (p, cands) in enumerate((("E4", ()), ("C5", ()), ("A5", blue), ("B5", blue))):
        log.record(Verdict(id="vrd:p%03d" % i, subject=Subject.from_key("glyph/0/0/5/%d/0" % i), quantity=Q.PITCH, outcome=Outcome.DECIDED, value=p,
                           decider="restate_pitch", reason="position_and_clef", candidates=cands))
    got = carry_part_transposition(log, Subject.from_key("staff/0/0/5"), named)[0]
    assert got.reason == "octave_by_default" and got.value["octave_change"] == 0       # the two blue notes, out of range, did not turn it
    assert got.value["note"] == "octave by default"
    assert got.detail["range_test"]["witnesses"] == 2


# ── the sounding pitch (for ROADMAP 2.669) ────────────────────────────────────────────────────────────────────────────────────────
BB = {"diatonic": -1, "chromatic": -2, "octave_change": 0}
A = {"diatonic": -2, "chromatic": -3, "octave_change": 0}


def test_a_written_sharp_on_a_b_flat_clarinet_sounds_natural():
    assert PT.sounding_pitch(("F", 1, 4), BB) == ("E", 0, 4)
    assert PT.sounding_pitch(("C", 0, 5), BB) == ("B", -1, 4)
    assert PT.sounding_pitch(("D", 0, 4), BB) == ("C", 0, 4)
    assert PT.sounding_pitch(("C", 0, 4), A) == ("A", 0, 3)
    assert PT.sounding_pitch(("E", 0, 5), A) == ("C", 1, 5)
    assert PT.sounding_pitch(("C", 0, 4), {"diatonic": 0, "chromatic": 0, "octave_change": -1}) == ("C", 0, 3)


def test_no_sounding_pitch_without_a_known_transposition():
    assert PT.sounding_pitch(("C", 0, 4), None) is None
    assert PT.sounding_pitch(("C", 0, 4), {"diatonic": None, "chromatic": None}) is None


def test_lilypond_transposition_names():
    assert PT.lily_transposition(BB) == "bes"
    assert PT.lily_transposition(A) == "a"
    assert PT.lily_transposition({"diatonic": 0, "chromatic": 0, "octave_change": -1}) == "c"
    assert PT.lily_transposition({"diatonic": -5, "chromatic": -9, "octave_change": 0}) == "es"


def test_written_block_none_when_as_written_or_unknown():
    assert PT.written_block(BB) == (-1, -2, 0)
    assert PT.written_block({"diatonic": 0, "chromatic": 0, "octave_change": 0}) is None
    assert PT.written_block(None) is None


# ── the carry and the key check (pure, `decide_staff`) ─────────────────────────────────────────────────────────────────────────────
def _replay(doc_rows):
    """The EVALUATE body over one document's real rows, as `consequences.carry_part_transposition` feeds it."""
    from tools.omr import instruments as I
    from tools.omr.key_consensus import MAY_DIFFER_NOT_A_WITNESS, NO_SIGNATURE_CONVENTION
    key = {r["staff"]: tuple(int(x) for x in r["staff"].split("/")[1:]) for r in doc_rows}
    named = {r["staff"]: PT.read_named(r["labels"][-1] if r["labels"] else None) for r in doc_rows}
    inst = {r["staff"]: r["instrument"] or r["part_name"] for r in doc_rows}
    conc = {}
    for sy in {k[:2] for k in key.values()}:
        c = collections.Counter()
        for r in doc_rows:
            i = I.instrument_named(inst[r["staff"]]) if inst[r["staff"]] else None
            if key[r["staff"]][:2] != sy or r["key"] is None or i is None or i.unpitched or i.chromatic is None or i.chromatic % 12 \
                    or i.name in NO_SIGNATURE_CONVENTION or i.name in MAY_DIFFER_NOT_A_WITNESS:
                continue
            c[r["key"]] += 1
        top = c.most_common(2)
        conc[sy] = top[0][0] if top and (len(top) == 1 or top[0][1] > top[1][1]) else None
    shared_slots = {r["slot"] for r in doc_rows for t in r["labels"] if (I.lookup(t) or None) is not None and I.lookup(t).condensed_with}
    out = {}
    for r in doc_rows:
        s = r["staff"]
        mates = [(key[m["staff"]][:2], m["staff"], named[m["staff"]]) for m in doc_rows
                 if m["staff"] != s and r["slot"] is not None and m["slot"] == r["slot"]]
        value, reason, detail = PT.decide_staff(named=named[s], instrument=inst[s], clef=r["clef"], here=key[s][:2], mates=mates,
                                                key_written=r["key"], system_concert=conc[key[s][:2]],
                                                shared=r["slot"] is not None and r["slot"] in shared_slots)
        if reason == PT.OPEN:      # the fixture holds no notes: the range step runs with none
            ch, reason, detail["range_test"] = PT.octave_by_range([], detail["open"]["candidates"], detail["open"]["default"],
                                                                 PT.RANGES.get(detail["open"]["row"][0]))
            if ch is not None:
                value = dict(detail["open"]["candidates"][ch], pitch=detail["open"]["row"][1])
        out[s] = (r, value, reason, detail)
    return out


#: what the plate prints (Probe DD's look) and the books give: (publisher, decided slot) -> semitones written C sounds, None = must
#: write nothing (Novello "Flauto II e Piccolo": a shared staff). Brahms horns "in C" with no word: Adler's default (0); the fixture
#: holds no notes, so the range step has no witness and keeps the default with its note -- the page reads give it the notes
EXPECTED = {
    "lit": {2: -2, 4: -9, 5: 0},
    "bra": {2: -2, 4: -12, 5: 0, 6: -9, 7: 0},
    "nov": {1: None, 3: -3, 5: -7, 6: -7, 7: 5},
}


def dry_run_table():
    """Per plate (Litolff deduplicated across its three reads): staves written / as written / held by reason / wrong / invented."""
    out = {}
    seen = set()
    for doc, rows in _fx().items():
        pub = PUB[doc]
        t = out.setdefault(pub, {"written": 0, "as_written_transposing": 0, "held": collections.Counter(), "wrong": 0, "invented": 0,
                                 "pitch_stored": 0, "transposing_staves": 0})
        for s, (r, value, reason, detail) in _replay(rows).items():
            if (pub, s) in seen:
                continue
            seen.add((pub, s))
            semis = None if value is None else int(value["chromatic"]) + 12 * int(value.get("octave_change") or 0)
            if r["slot"] not in EXPECTED[pub]:
                if semis:                                    # a concert-pitch part given a transposition
                    t["invented"] += 1
                continue
            t["transposing_staves"] += 1
            want = EXPECTED[pub][r["slot"]]
            if ((value or {}).get("pitch") or detail.get("pitch")):
                t["pitch_stored"] += 1
            if value is None:
                t["held"][reason] += 1
            elif want is None:
                t["invented"] += 1
            elif semis != want:
                t["wrong"] += 1
            elif PT.written_block(value) is not None:
                t["written"] += 1
            else:
                t["as_written_transposing"] += 1
    return out


def test_dry_run_on_the_real_rows():
    """Probe DD's transposing staves with the books' rows and Sean's rulings: every written interval is the one the print and the books
    give; nothing wrong, nothing invented. Held: Brahms p0 horns 3-4 (the reader lost "in Es"), the Novello shared "Flauto II e Piccolo"
    staff."""
    t = dry_run_table()
    assert all(v["wrong"] == 0 and v["invented"] == 0 for v in t.values()), t
    # Litolff: 15 clarinet + 14 horn staves written, 12 trumpet-in-C staves as written (all zeros: no block)
    assert (t["lit"]["written"], t["lit"]["as_written_transposing"], dict(t["lit"]["held"])) == (29, 12, {})
    # Brahms: 5 clarinet + 4 horn-in-Es + 5 contrabassoon written, 4 trumpet-in-C as written
    assert (t["bra"]["written"], t["bra"]["as_written_transposing"]) == (14, 9)      # + 5 horn-in-C staves: Adler's default, noted
    assert t["bra"]["held"] == {"no_pitch_printed_yet_for_its_part": 1}
    # Novello: 3 clarinet-in-A + 6 horn-in-F + 3 trumpet-in-F written
    assert (t["nov"]["written"], dict(t["nov"]["held"])) == (12, {PT.SHARED_REASON: 3})
    assert sum(v["pitch_stored"] for v in t.values()) == 71


def test_the_litolff_cl_staff_naming_no_pitch_does_not_contradict_the_part():
    """Litolff later systems print 'Cl.': the clarinet part's staves are (Clarinet, B) and (Clarinet, no pitch); the carry holds."""
    got = _replay(_fx()["f013"])
    r, value, reason, detail = got["staff/1/0/2"]
    assert r["labels"][-1] == "Cl." and value["pitch"] == "Bb" and reason == "carried_along_its_part"
    assert value["chromatic"] == -2 and detail["key_check"] == "agrees"


def test_the_novello_clarinet_on_a_page_with_no_names_takes_the_part():
    got = _replay(_fx()["nov"])
    r, value, reason, _d = got["staff/5/0/3"]
    assert r["labels"] in ([], ["-"]) or not PT.read_named(r["labels"][-1])["pitch"]
    assert value["pitch"] == "A" and value["chromatic"] == -3 and reason == "carried_along_its_part"


def test_brahms_horns_in_es_are_written_and_horns_in_c_wait_on_the_range():
    got = _replay(_fx()["br014"])
    r, value, reason, detail = got["staff/1/0/6"]
    assert value["chromatic"] == -9 and value["diatonic"] == -5 and reason == "named_own_name" and detail["key_check"] == "not_checked"
    r, value, reason, detail = got["staff/1/0/5"]
    assert r["labels"] == ["Hr. (C)"] and reason == "octave_by_default" and value["chromatic"] == 0 and detail["open"]["default"] == "as_written"


def test_name_and_key_signature_disagree_abstains_and_marks():
    """Sean's test, made to fail: Novello's system in G (one sharp); a 'Clarinetti in A' staff printing the B-flat clarinet's key (A major,
    three sharps) instead of its own (B-flat major, two flats)."""
    named = PT.read_named("Clarinetti in A.")
    value, reason, detail = PT.decide_staff(named=named, instrument="Clarinet", clef="treble", here=(0, 0), mates=[],
                                            key_written=3, system_concert=1)
    assert value is None and reason == "name_and_key_signature_disagree" and reason in PT.MARKED
    value, reason, _ = PT.decide_staff(named=named, instrument="Clarinet", clef="treble", here=(0, 0), mates=[],
                                       key_written=-2, system_concert=1)
    assert value["chromatic"] == -3


def test_never_a_horn_or_trumpet_key_signature():
    value, reason, detail = PT.decide_staff(named=PT.read_named("Corni in Es."), instrument="Horn", clef="treble", here=(0, 0), mates=[],
                                            key_written=5, system_concert=-3)
    assert detail["key_check"] == "not_checked" and reason == "named_own_name" and value["chromatic"] == -9


def test_never_past_a_pitch_printed_and_not_read():
    mates = [((0, 0), "staff/0/0/2", PT.read_named("Clarinetti in B.")), ((1, 0), "staff/1/0/2", PT.read_named("Clarinet in Mi b"))]
    value, reason, _ = PT.decide_staff(named=PT.read_named("Cl."), instrument="Clarinet", clef="treble", here=(2, 0), mates=mates,
                                       key_written=None, system_concert=None)
    assert value is None and reason == "a_pitch_is_printed_here_and_not_read"


def test_never_two_pitches_at_one_system_and_never_backwards():
    mates = [((0, 0), "a", PT.read_named("Clarinetti in B.")), ((0, 0), "b", PT.read_named("Clarinetti in A."))]
    value, reason, _ = PT.decide_staff(named=PT.read_named("Cl."), instrument="Clarinet", clef="treble", here=(1, 0), mates=mates,
                                       key_written=None, system_concert=None)
    assert value is None and reason == "its_part_prints_two_pitches_at_one_system"
    later = [((3, 0), "a", PT.read_named("Clarinetti in B."))]
    value, reason, _ = PT.decide_staff(named=PT.read_named("Cl."), instrument="Clarinet", clef="treble", here=(1, 0), mates=later,
                                       key_written=None, system_concert=None)
    assert value is None and reason == "no_pitch_printed_yet_for_its_part"


def test_a_change_printed_for_the_part_holds_from_there():
    mates = [((0, 0), "a", PT.read_named("Clarinetti in B.")), ((2, 0), "b", PT.read_named("Clarinetti in A."))]
    v1, _r, _d = PT.decide_staff(named=PT.read_named("Cl."), instrument="Clarinet", clef="treble", here=(1, 0), mates=mates,
                                 key_written=None, system_concert=None)
    v3, _r, _d = PT.decide_staff(named=PT.read_named("Cl."), instrument="Clarinet", clef="treble", here=(3, 0), mates=mates,
                                 key_written=None, system_concert=None)
    assert v1["pitch"] == "Bb" and v3["pitch"] == "A"


def test_one_key_instruments_by_their_kind_alone_only_on_a_staff_of_their_own():
    def run(inst, clef, shared=False):
        return PT.decide_staff(named=PT.read_named("x"), instrument=inst, clef=clef, here=(0, 0), mates=[], key_written=None,
                               system_concert=None, shared=shared)
    assert run("English horn", "treble")[0]["chromatic"] == -7
    assert run("Piccolo", "treble")[0]["octave_change"] == 1
    assert run("Contrabassoon", "bass")[0]["octave_change"] == -1 and run("Contrabassoon", "bass")[1] == "named_by_its_kind_alone"
    assert run("Piccolo", "treble", shared=True)[:2] == (None, PT.SHARED_REASON)        # "Flauto II e Piccolo"
    assert run("Contrabass", "bass")[:2] == (None, PT.DOUBLE_BASS_REASON)                # its own block, unchanged
    assert run("Basset horn", "treble")[:2] == (None, PT.ONE_KEY_REASON)                 # no row
    value, reason, _ = PT.decide_staff(named=PT.read_named("(Es)"), instrument=None, clef="treble", here=(0, 0), mates=[],
                                       key_written=None, system_concert=None)
    assert value is None and reason == "instrument_not_known"


def test_a_clef_change_inside_the_staff_holds_the_whole_staff():
    value, reason, _ = PT.decide_staff(named=PT.read_named("Corni in F."), instrument="Horn", clef="treble", here=(0, 0), mates=[],
                                       key_written=None, system_concert=None, clefs_inside=["bass"])
    assert value is None and reason == "its_clef_changes_inside_the_staff" and reason in PT.MARKED


def test_a_clarinet_known_only_by_its_key_signature_abstains():
    value, reason, _ = PT.decide_staff(named=PT.read_named("Clarinetti."), instrument="Clarinet", clef="treble", here=(0, 0), mates=[],
                                       key_written=-1, system_concert=-3)
    assert value is None and reason == "no_pitch_printed_yet_for_its_part"


# ── the real Log: ADJUDICATE files nothing unset; with the switch on, the decision and the carry ──────────────────────────────────
def _log_with(rows, printed=None):
    from tools.omr.staged.record import Kind, Log, Outcome, Q, Subject, Verdict
    log = Log()
    if printed:
        log.observe(Subject.from_key("document"), Q.DOCUMENT_IDENTITY, printed[0], reader="catalog", frame="page", publisher=printed[0],
                    publisher_year=printed[1])
    for r in rows:
        for t in r["labels"]:
            log.observe(Subject.from_key(r["staff"]), Q.MARGIN_LABEL, t, reader="surya", frame="system_margin")
    log.freeze()
    n = [0]

    def put(q, s, value):
        n[0] += 1
        log.record(Verdict(id="vrd:t%05d" % n[0], subject=Subject.from_key(s), quantity=q, outcome=Outcome.DECIDED, value=value,
                           decider="test", reason="test"))
    for r in rows:
        if r["instrument"]:
            put(Q.INSTRUMENT, r["staff"], {"name": r["instrument"]})     # as the roster files it: no `condensed_with` (Novello p4)
        if r["part_name"]:
            put(Q.PART_NAME, r["staff"], r["part_name"])
        if r["slot"] is not None:
            put(Q.SLOT_INDEX, r["staff"], r["slot"])
        if r["clef"]:
            put(Q.CLEF, r["staff"], r["clef"])
        if r["key"] is not None:
            put(Q.KEY_SIGNATURE, r["staff"], r["key"])
    return log


def test_unset_files_nothing(monkeypatch):
    """The OFF arm: the switch at 0 (landed ON, so unset is no longer OFF)."""
    from tools.omr.staged import adjudicate, adjudicators  # noqa: F401
    from tools.omr.staged.record import Q
    monkeypatch.setenv(PT.ENV, "0")
    log = _log_with(_fx()["f013"][:24])
    adjudicate.run(log, order=(Q.TRANSPOSITION_NAMED,))
    from tools.omr.staged.record import Subject
    assert all(log.verdict(Q.TRANSPOSITION_NAMED, Subject.from_key(r["staff"])) is None for r in _fx()["f013"][:24])
    from tools.omr.staged.consequences import carry_part_transposition
    assert carry_part_transposition(log, None, None) == []


def test_the_real_log_decides_and_carries(on):
    from tools.omr.staged import adjudicate, adjudicators  # noqa: F401
    from tools.omr.staged.consequences import carry_part_transposition
    from tools.omr.staged.record import Kind, Q, Subject
    rows = [r for r in _fx()["f013"] if r["staff"].split("/")[1] in ("0", "1")]
    log = _log_with(rows)
    adjudicate.run(log, order=(Q.TRANSPOSITION_NAMED,))
    named = log.verdict(Q.TRANSPOSITION_NAMED, Subject.from_key("staff/0/0/2"))
    assert named.value["pitch"] == "Bb" and named.reason == "pitch_printed_in_its_name"
    cl = log.verdict(Q.TRANSPOSITION_NAMED, Subject.from_key("staff/1/0/2"))
    assert cl.value is None and cl.reason == "prints_no_pitch"
    got = carry_part_transposition(log, Subject.from_key("staff/1/0/2"), cl)
    assert got[0].value["pitch"] == "Bb" and got[0].value["chromatic"] == -2 and got[0].reason == "carried_along_its_part"
    tp = Subject.from_key("staff/0/0/6")
    got = carry_part_transposition(log, tp, log.verdict(Q.TRANSPOSITION_NAMED, tp))
    # "Timpani in C.G." is a tuning, never a transposition: the drums sound as written, by their kind, whatever the tuning says
    assert got[0].value["chromatic"] == 0 and got[0].value["pitch"] is None and got[0].reason == "sounds_as_written_by_its_kind"


# ── EXPORT ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_transpose_block_reads_back_in_music21():
    """The block `_insert_part_transpose` writes: a B-flat clarinet's written D sounds C, its printed note unchanged."""
    music21 = pytest.importorskip("music21")
    from tools.omr.staged import export as E
    attrs = ("      <attributes>\n        <divisions>1</divisions>\n        <clef>\n          <sign>G</sign>\n          <line>2</line>\n"
             "        </clef>\n      </attributes>")
    attrs = E._insert_part_transpose(attrs, "      ", (-1, -2, 0))
    assert "<octave-change>" not in attrs and attrs.index("</clef>") < attrs.index("<transpose>")
    xml = ('<?xml version="1.0"?><score-partwise version="3.1"><part-list><score-part id="P1"><part-name>Clarinet</part-name>'
           '</score-part></part-list><part id="P1"><measure number="1">' + attrs +
           '<note><pitch><step>D</step><octave>5</octave></pitch><duration>4</duration><type>whole</type></note></measure></part>'
           '</score-partwise>')
    s = music21.converter.parse(xml, format="musicxml")
    n = s.parts[0].recurse().notes[0]
    assert n.pitch.nameWithOctave == "D5"            # the printed note is unchanged
    sounding = s.toSoundingPitch().parts[0].recurse().notes[0]
    assert sounding.pitch.nameWithOctave == "C5"     # a tone lower


def test_export_reads_the_verdict_and_marks_only_the_marked_reasons():
    from tools.omr.staged import export as E

    class _Rec:
        def __init__(self, v):
            self.v = v

        def verdict(self, q, key):
            return self.v
    assert E.part_transposition_of(_Rec({"outcome": "decided", "value": BB}), "staff/0/0/2") == ((-1, -2, 0), None)
    assert E.part_transposition_of(_Rec({"outcome": "decided", "value": {"diatonic": 0, "chromatic": 0}}), "k") == (None, None)
    assert E.part_transposition_of(_Rec({"outcome": "abstained", "reason": "interval_awaiting_research"}), "k") == (None, None)
    assert E.part_transposition_of(_Rec({"outcome": "abstained", "reason": "name_and_key_signature_disagree"}), "k") == \
        (None, "name_and_key_signature_disagree")
    assert E.part_transposition_of(_Rec(None), "k") == (None, None)


def test_the_real_log_holds_a_shared_piccolo_staff(on):
    """Novello "Flauto II e Piccolo.": the label names two instruments; the standing `Q.INSTRUMENT` (the roster's) does not say so, so
    the label's text is read. The piccolo's octave is never taken from its name there, on that staff or the later staves of its part.
    (Round 3's page read wrote +1 octave on these three staves: the rule read only `condensed_with`, which the roster's verdict lacks.)"""
    from tools.omr.staged import adjudicate, adjudicators  # noqa: F401
    from tools.omr.staged.consequences import carry_part_transposition
    from tools.omr.staged.record import Q, Subject
    rows = [r for r in _fx()["nov"] if r["slot"] == 1]
    log = _log_with(rows)
    adjudicate.run(log, order=(Q.TRANSPOSITION_NAMED,))
    for r in rows:
        sub = Subject.from_key(r["staff"])
        got = carry_part_transposition(log, sub, log.verdict(Q.TRANSPOSITION_NAMED, sub))[0]
        assert got.value is None and got.reason == PT.SHARED_REASON


def test_export_writes_the_range_steps_note_in_blue():
    from tools.omr.staged import export as E

    class _Rec:
        def verdict(self, q, key):
            return {"outcome": "decided", "reason": "octave_turned_by_range",
                    "value": {"diatonic": 0, "chromatic": 0, "octave_change": -1, "note": "octave lower by range: x"}}
    block, mark = E.part_transposition_of(_Rec(), "k")
    assert block == (0, 0, -1) and E.part_transposition_words(mark) == (E.GUESS_COLOR, "octave lower by range: x")
    assert E.part_transposition_words("interval_no_row") == (E.UNREAD_BAR_MARK_COLOR, "transposition? no row")
