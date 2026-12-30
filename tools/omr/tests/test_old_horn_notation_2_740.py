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


def test_the_switch_is_off_unless_asked(monkeypatch):
    monkeypatch.delenv(PT.OLD_ENV, raising=False)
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
    monkeypatch.delenv(PT.OLD_ENV, raising=False)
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
    default = {"diatonic": 0, "chromatic": 0, "octave_change": 0}
    got = PT.apply_old_notation(default, "octave_by_default", {}, clef="treble", clefs_inside=[],
                                named=(None, PT.OPEN, {"pitch": "C", "register": None}), by="x")
    assert got[0] is default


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
