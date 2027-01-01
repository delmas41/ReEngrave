"""ROADMAP 2.740 -- horns in the old notation (STAGED; switch `OMR_OLD_HORN_NOTATION`, default OFF).

Sean 2026-12-29: "Treble clef sounds an octave lower in this era - bass clef for C horns sound as written"; "Classical and romantic".
The real case: Brahms 1/i, Breitkopf, PDF page 26 (printed p27), horns in C bars 494-507, bass clef mid-staff
(`fixtures/old_horn_notation_2_740.json`: the real clef verdicts, printed clef rows, margin labels and catalog identity)."""
from __future__ import annotations

import json
import os

import pytest

from tools.omr.staged import export as E
from tools.omr.staged import part_transposition as PT

HERE = os.path.dirname(os.path.abspath(__file__))
FX = os.path.join(HERE, "fixtures", "old_horn_notation_2_740.json")


def _fx():
    with open(FX, encoding="utf-8") as fh:
        return json.load(fh)


@pytest.fixture
def old_on(monkeypatch):
    monkeypatch.setenv(PT.OLD_ENV, "1")


def test_the_switch_is_on_unset_and_zero_turns_it_off(monkeypatch):
    monkeypatch.delenv(PT.OLD_ENV, raising=False)
    assert PT.old_notation_enabled()
    monkeypatch.setenv(PT.OLD_ENV, "0")
    assert not PT.old_notation_enabled()
    monkeypatch.setenv(PT.OLD_ENV, "yes")
    assert PT.old_notation_enabled()


def test_brahms_period_is_on_file_and_no_other_is_guessed():
    assert PT.composer_period("Brahms, Johannes") == "romantic"
    assert PT.composer_period("Beethoven, Ludwig van") is None          # no source: not guessed
    assert PT.composer_period(None) is None


def test_period_first_then_the_year_of_engraving():
    assert PT.old_notation_by("Brahms, Johannes", "Breitkopf", None) == "composer_is_romantic"
    assert PT.old_notation_by("Nobody", "Breitkopf, 1880", "1880") == "engraved_1880"
    assert PT.old_notation_by("Nobody", "Breitkopf, 1926", "1926") is None
    assert PT.old_notation_by("Nobody", "Breitkopf", None) is None
    assert PT.old_notation_by("Nobody", "Leipzig, plate Part. B. 1688", "1688") is None     # a plate number is no year


def test_the_two_clefs_of_each_crook():
    assert PT.old_rows("C", None) == {"treble": (0, 0, -1), "bass": (0, 0, 0)}        # his words
    assert PT.old_rows("F", None) == {"treble": (-4, -7, 0), "bass": (3, 5, 0)}       # his: a fourth below the sound
    assert PT.old_rows("C", "basso") == {"treble": (0, 0, -1), "bass": (0, 0, 0)}
    assert PT.old_rows("Bb", None) == {}                                              # its treble octave is not ruled
    assert "bass" not in PT.old_rows("C", "alto")


def _log():
    from tools.omr.staged.record import DOCUMENT, Kind, Log, Outcome, Q, READERS, Subject, Verdict
    fx = _fx()
    log = Log()
    log.observe(DOCUMENT, Q.DOCUMENT_IDENTITY, fx["identity"]["value"], reader=READERS.CATALOG, frame="page",
                **fx["identity"]["detail"])
    for row in fx["claimed_area"]:
        log.observe(Subject.from_key(row["subject"]), Q.CLAIMED_AREA, row["value"], reader=row["reader"], frame=row["frame"],
                    **row["detail"])
    log.freeze()
    n = [0]

    def put(q, staff, value):
        n[0] += 1
        log.record(Verdict(id="vrd:%05d" % n[0], subject=Subject.from_key(staff), quantity=q, outcome=Outcome.DECIDED, value=value,
                           decider="fixture", reason="fixture"))
    for st in fx["staves"]:
        put(Q.SLOT_INDEX, st["staff"], 5)
        put(Q.INSTRUMENT, st["staff"], {"name": "Horn"})
        put(Q.CLEF, st["staff"], st["clef"])
        value = {"label": st["label"], "why": None, "instrument": "Horn", "pitch": "C", "alter": 0, "letter": "C", "register": None,
                 "spelled": "(c)", "octave": "open"}
        put(Q.TRANSPOSITION_NAMED, st["staff"], value)
    return log


def _carry(log, key):
    from tools.omr.staged.consequences import carry_part_transposition
    from tools.omr.staged.record import Q, Subject
    s = Subject.from_key(key)
    return carry_part_transposition(log, s, log.verdict(Q.TRANSPOSITION_NAMED, s))[0]


def test_the_real_horns_in_c_change_reading_with_the_clef(old_on):
    log = _log()
    first, second = (_carry(log, st["staff"]) for st in _fx()["staves"])
    for v, header in ((first, -1), (second, 0)):
        assert v.reason == PT.OLD_REASON and v.value["octave_change"] == header
        assert v.value["by_clef"] == {"treble": [0, 0, -1], "bass": [0, 0, 0]}
        assert v.value["note"] is None                                    # the horn in C is his words: nothing to flag


def test_switch_off_holds_the_real_staves(monkeypatch):
    monkeypatch.setenv(PT.OLD_ENV, "0")
    log = _log()
    for st in _fx()["staves"]:
        v = _carry(log, st["staff"])
        assert v.value is None and v.reason == "its_clef_changes_inside_the_staff"


def test_an_unknown_composer_and_year_stays_held(old_on, monkeypatch):
    monkeypatch.setattr(PT, "old_notation_by", lambda *a, **k: None)
    log = _log()
    v = _carry(log, _fx()["staves"][0]["staff"])
    assert v.value is None and v.reason == "its_clef_changes_inside_the_staff"


def test_a_treble_reading_already_written_is_never_changed():
    written = {"diatonic": -5, "chromatic": -9, "octave_change": 0}
    named = (written, "named_own_name", {"pitch": "Eb", "register": None})
    got = PT.apply_old_notation(written, "named_own_name", {}, clef="treble", clefs_inside=[], named=named, by="x")
    assert got[0] is written
    got = PT.apply_old_notation(written, "octave_by_range", {}, clef="treble", clefs_inside=[],
                                named=(None, PT.OPEN, {"pitch": "C", "register": None}), by="x")
    assert got[0] is written                                           # the part's own notes closed it: 2.671's answer stands


def test_the_labelled_default_gives_way_to_his_ruling():
    default = {"diatonic": 0, "chromatic": 0, "octave_change": 0}
    got = PT.apply_old_notation(default, "octave_by_default", {}, clef="treble", clefs_inside=[],
                                named=(None, PT.OPEN, {"pitch": "C", "register": None}), by="composer_is_romantic")
    assert got[1] == PT.OLD_REASON and got[0]["octave_change"] == -1


def test_where_the_range_reaches_his_answer_it_is_his_ruling_and_takes_no_guess_note():
    turned = {"diatonic": 0, "chromatic": 0, "octave_change": -1, "note": "octave lower by range: ..."}
    got = PT.apply_old_notation(turned, "octave_turned_by_range", {}, clef="treble", clefs_inside=[],
                                named=(None, PT.OPEN, {"pitch": "C", "register": None}), by="composer_is_romantic")
    assert got[1] == PT.OLD_REASON and got[0]["octave_change"] == -1 and got[0]["note"] is None


# ── ownership settles before a note may witness (the three real notes that vetoed an octave lower) ──────────────────────────────
def _range_log():
    from tools.omr.staged.record import Log, Outcome, Q, Subject, Verdict
    log = Log()
    log.freeze()
    n = [0]

    def put(q, sub, value, outcome=Outcome.DECIDED, reason="fixture"):
        n[0] += 1
        log.record(Verdict(id="vrd:r%04d" % n[0], subject=Subject.from_key(sub), quantity=q, outcome=outcome, value=value,
                           decider="fixture", reason=reason))
    named = {"label": "(C) Hr.", "why": None, "instrument": "Horn", "pitch": "C", "alter": 0, "letter": "C", "register": None}
    for st in ("staff/6/1/4", "staff/19/1/5"):
        for q, value in ((Q.SLOT_INDEX, 5), (Q.INSTRUMENT, {"name": "Horn"}), (Q.CLEF, "treble"), (Q.TRANSPOSITION_NAMED, named)):
            put(q, st, value)
    for r in _fx()["vetoing_notes"]:
        put(Q.PITCH, r["subject"], r["pitch"]["value"], reason=r["pitch"]["reason"])
        ov = r["owner"]
        put(Q.GLYPH_OWNER, r["subject"], ov["value"],
            outcome=Outcome.DECIDED if ov["outcome"] == "decided" else Outcome.ABSTAINED, reason=ov["reason"])
    return log


def test_switch_off_the_three_notes_veto_as_before(monkeypatch):
    monkeypatch.setenv(PT.OLD_ENV, "0")
    v = _carry(_range_log(), "staff/6/1/4")
    assert v.value is None and v.reason == "no_octave_fits_the_range"
    assert len(v.detail["range_test"]["readings"]["octave_lower"]["out_of_range"]) == 3


def test_switch_on_a_note_not_this_staffs_is_no_witness(old_on, monkeypatch):
    monkeypatch.setattr(PT, "old_notation_by", lambda *a, **k: None)          # no period, no year: 2.671 alone
    v = _carry(_range_log(), "staff/6/1/4")
    rt = v.detail["range_test"]
    assert rt["left_out_not_this_staffs"] == 2 and len(rt["readings"]["octave_lower"]["out_of_range"]) == 1
    assert v.reason == "octave_by_default" and v.value["octave_change"] == 0       # one note cannot veto: Adler's default, noted


# ── the one bass-clef rule (it replaced lane 2.724 (b)'s unswitched copy) ────────────────────────────────────────────────────────
LITOLFF_1870 = {"publisher": "Henry Litolff's Verlag, Braunschweig, 1870, plate 2769", "publisher_year": "1870"}


def _bass_f(detail):
    from tools.omr.staged.record import DOCUMENT, Log, Outcome, Q, READERS, Subject, Verdict
    log = Log()
    log.observe(DOCUMENT, Q.DOCUMENT_IDENTITY, detail["publisher"], reader=READERS.CATALOG, frame="page", **detail)
    log.freeze()
    st = Subject.from_key("staff/0/0/5")
    named = {"label": "Corni in F.", "why": None, "instrument": "Horn", "pitch": "F", "alter": 0, "letter": "F", "register": None}
    for i, (q, value) in enumerate(((Q.INSTRUMENT, {"name": "Horn"}), (Q.CLEF, "bass"), (Q.TRANSPOSITION_NAMED, named))):
        log.record(Verdict(id="vrd:b%04d" % i, subject=st, quantity=q, outcome=Outcome.DECIDED, value=value, decider="fixture",
                           reason="fixture"))
    return _carry(log, "staff/0/0/5")


def test_switch_off_a_bass_clef_horn_is_held_whatever_the_year(monkeypatch):
    monkeypatch.setenv(PT.OLD_ENV, "0")
    v = _bass_f(LITOLFF_1870)
    assert v.value is None and v.reason == "interval_held_horn_in_bass_clef_old_or_new_notation_not_decided"


def test_switch_on_the_engraving_year_writes_the_bass_clef_horn(old_on):
    v = _bass_f(LITOLFF_1870)                                          # as lane 2.724 (b) answered: a fourth below its sound
    assert v.reason == PT.OLD_REASON and (v.value["diatonic"], v.value["chromatic"], v.value["octave_change"]) == (3, 5, 0)
    late = _bass_f({"publisher": "Wilhelm Hansen, Copenhagen, 1921, plate 17539", "publisher_year": "1921"})
    assert late.value is None


def test_a_vetoed_treble_horn_in_c_takes_his_octave():
    got = PT.apply_old_notation(None, "no_octave_fits_the_range", {}, clef="treble", clefs_inside=[],
                                named=(None, PT.OPEN, {"pitch": "C", "register": None}), by="composer_is_romantic")
    assert got[1] == PT.OLD_REASON and got[0]["octave_change"] == -1 and got[0]["by_clef"] is None


def test_an_unread_clef_inside_the_staff_stays_held():
    got = PT.apply_old_notation(None, "its_clef_changes_inside_the_staff", {}, clef="treble", clefs_inside=["bass", None],
                                named=(None, PT.OPEN, {"pitch": "C", "register": None}), by="x")
    assert got[0] is None


class _Rec:
    def __init__(self, value):
        self._v = {"outcome": "decided", "reason": PT.OLD_REASON, "value": value}

    def verdict(self, q, key):
        return self._v


def test_export_writes_as_written_as_an_explicit_block_so_the_octave_stops():
    block, by = E.part_transposition_by_clef(_Rec({"old_notation": True, "diatonic": 0, "chromatic": 0, "octave_change": 0,
                                                   "by_clef": {"treble": [0, 0, -1], "bass": [0, 0, 0]}}), "s")
    assert block == (0, 0, 0) and by == {"treble": (0, 0, -1), "bass": (0, 0, 0)}
    run = E.StaffRun(key="s", page=0, system=0, staff=0, transposition=block, transposition_by_clef=by)
    assert E._transpose_in(run, "treble") == (0, 0, -1) and E._transpose_in(run, "bass") == (0, 0, 0)
    xml = E._insert_part_transpose("      <attributes>\n      </attributes>", "      ", (0, 0, 0))
    assert "<chromatic>0</chromatic>" in xml and "octave-change" not in xml


def test_a_clef_inside_a_bar_takes_its_reading_with_it():
    xml = E._clef_after_xml({"clef_after": "treble", "transpose_after": (0, 0, -1)}, 4)
    assert "<sign>G</sign>" in xml and "<octave-change>-1</octave-change>" in xml
    assert "<transpose>" not in E._clef_after_xml({"clef_after": "treble"}, 4)
