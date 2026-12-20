"""ROADMAP 2.447 -- A DECIDED NOTE KEEPS ITS LENGTH: on a string staff, the stem does not move it (flag `OMR_STRING_NOTE_KEEPS_ITS_LENGTH`,
default ON since 2026-12-12). STAGED EVALUATE `consequences.share_stem_value` / `_string_note_keeps_its_length`; family from `staff_family.family_on_log`.

THE RULE, as a musician says it: on a string staff, a note printed on one stem with others keeps the length its own head and its own dot
show; it is not given a dot it does not have, and it is not made open or black against its own ink. The beams and flags hang at the stem's
tip and stay the stem's. NEVER on a woodwind, brass or unknown staff (one stem, one value: Sean 2026-10-09 "no exceptions", scoped by him on
2026-11-21 to winds and brass -- "it doesn't work for strings"); never against the head's own ink; never where beams or flags differ.

Controls are REAL record rows (`fixtures/decided_value_kept_2_447.json`, cut by the lane's `cut_fixture.py` from the 20261210-night slices
re-adjudicated on main f0392eb43): the head's ADJUDICATE duration, its stem's value and the document's staff identity verdicts. The cases are
the 2.447 census's, checked on the print (FINDINGS):
  * Brahms violin triple stops 5/1/9/2/0, 5/1/10/2/7, 3/0/10/4/10, 4/0/9/8/7 -- the two upper heads dotted, the lowest printed WITHOUT a dot
    (the passage of Sean's 2026-11-21 tile, "two dotted quarters, and at the bottom there is a quarter note that's not dotted"). Main shares
    the dot; the flag keeps the plain quarter. Each fails OFF, passes ON.
  * NEVER, winds: Brahms clarinets 6/0/2/8/2 and horns 7/0/5/7/6, two heads on one stem, one dot printed between them: the dot is shared, ON
    as OFF (checked on the print: both heads are dotted).
  * NEVER, beams: Brahms violin 3/0/10/4/3, the head and its stem differ in beams: shared ON as OFF (the beams are the stem's; that this stem
    value is itself wrong -- a box on the beam ink -- is a fault of the stem value, listed in FINDINGS, not of this rule).
"""
from __future__ import annotations

import json
import os

import pytest

from tools.omr.staged import consequences as C
from tools.omr.staged import staff_family as SF
from tools.omr.staged.record import Kind, Log, Outcome, Q, Subject, Verdict

HERE = os.path.dirname(__file__)
FX = os.path.join(HERE, "fixtures", "decided_value_kept_2_447.json")


def _fx():
    with open(FX) as f:
        return json.load(f)


def _rec(log, v):
    return log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(v["subject"]), quantity=v["quantity"],
                              outcome=Outcome(v["outcome"]), value=v["value"], decider=v["decider"], reason=v["reason"],
                              detail=v.get("detail") or {}))


def _log(plate, glyph):
    fx = _fx()["plates"][plate]
    log = Log()
    for v in fx["identity"]:
        _rec(log, v)
    case = fx["cases"][glyph]
    for o in case.get("positions") or []:
        log.observe(Subject.from_key(o["subject"]), o["quantity"], o["value"], reader=o["reader"], frame=o["frame"])
    for v in case.get("mates") or []:
        _rec(log, v)
    _rec(log, case["duration"])
    _rec(log, case["stem_value"])
    return log, case


def _share(plate, glyph):
    log, case = _log(plate, glyph)
    sub = Subject.from_key(glyph)
    out = C.share_stem_value(log, sub, log.verdict(Q.STEM_VALUE, sub))
    v = log.verdict(Q.DURATION, sub)
    return out, (v.value["written"], v.value["dots"], v.value["beam_levels"]), case


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(C.STRING_NOTE_KEEPS_ITS_LENGTH_ENV, "1")


@pytest.fixture
def off(monkeypatch):
    monkeypatch.setenv(C.STRING_NOTE_KEEPS_ITS_LENGTH_ENV, "0")


TRIPLE_STOPS = ["glyph/5/1/9/2/0", "glyph/5/1/10/2/7", "glyph/3/0/10/4/10", "glyph/4/0/9/8/7"]


def test_the_staves_are_what_the_record_names_them():
    for g in TRIPLE_STOPS + ["glyph/3/0/10/4/3"]:
        log, _ = _log("brahms", g)
        assert SF.family_on_log(log, Subject.from_key(g).at(Kind.STAFF))[0]["family"] == SF.STRINGS, g
    for g in ("glyph/6/0/2/8/2", "glyph/7/0/5/7/6"):
        log, _ = _log("brahms", g)
        assert SF.family_on_log(log, Subject.from_key(g).at(Kind.STAFF))[0]["family"] in (SF.WOODWIND, SF.BRASS)


@pytest.mark.parametrize("glyph", TRIPLE_STOPS)
def test_OFF_the_lowest_note_of_a_string_triple_stop_is_given_its_mates_dot(glyph, off):
    out, got, case = _share("brahms", glyph)
    assert out and got[1] == 1 and got[0] == 1.5                    # main: a dotted quarter, the dot it does not have
    assert case["moved_to_on_main"]["dots"] == 1                    # what the real run did


@pytest.mark.parametrize("glyph", TRIPLE_STOPS)
def test_ON_the_lowest_note_of_a_string_triple_stop_keeps_its_own_length(glyph, on):
    out, got, _ = _share("brahms", glyph)
    assert out == [] and got == (1.0, 0, 0)                         # a plain quarter, as printed


@pytest.mark.parametrize("glyph", ["glyph/6/0/2/8/2", "glyph/7/0/5/7/6"])
def test_NEVER_on_a_wind_staff_one_stem_one_value_still_shares_the_dot(glyph, on):
    out, got, _ = _share("brahms", glyph)
    assert out and got[1] == 1


def test_NEVER_where_beams_differ_the_beams_are_the_stems(on):
    out, got, case = _share("brahms", "glyph/3/0/10/4/3")
    assert out and got == (case["moved_to_on_main"]["written"], case["moved_to_on_main"]["dots"], case["moved_to_on_main"]["beam_levels"])


def test_the_control_can_fail_the_same_triple_stop_on_a_wind_staff_is_shared(on):
    """Only the family holds the note: with the staff's own instrument verdict renamed to a flute, the dot is shared again."""
    g = TRIPLE_STOPS[0]
    fx = _fx()["plates"]["brahms"]
    log = Log()
    staff = Subject.from_key(g).at(Kind.STAFF).to_key()
    for v in fx["identity"]:
        if v["subject"] == staff and v["quantity"] == Q.INSTRUMENT:
            v = dict(v, value=dict(v["value"], name="Flute", family="woodwind"))
        _rec(log, v)
    case = fx["cases"][g]
    _rec(log, case["duration"])
    _rec(log, case["stem_value"])
    sub = Subject.from_key(g)
    assert C.share_stem_value(log, sub, log.verdict(Q.STEM_VALUE, sub))
    assert log.verdict(Q.DURATION, sub).value["dots"] == 1


def test_NEVER_against_its_own_ink_a_hollow_head_read_as_a_quarter_still_takes_the_half(on):
    """Litolff viola 5/1/3/8/1: the head's own ink reads hollow but its duration says quarter; the stem says half. Sean (judged tile):
    "half note". The flag holds only a head whose length agrees with its own ink, so this one still moves, ON as OFF."""
    out, got, _ = _share("litolff", "glyph/5/1/3/8/1")
    assert out and got == (2.0, 0, 0)


def test_NEVER_where_beams_differ_a_blue_hollow_guess_still_takes_the_stems_eighth(on):
    """Litolff 1/0/9/6/6 (string staff): a blue 'hollow over black' guess on a beamed stem; beams are the stem's, so it moves, ON as OFF."""
    out, got, _ = _share("litolff", "glyph/1/0/9/6/6")
    assert out and got == (0.5, 0, 1)


TWINS = ["glyph/8/1/9/5/9", "glyph/11/1/11/5/9", "glyph/16/1/9/1/14"]


@pytest.mark.parametrize("glyph", TWINS)
def test_NEVER_a_dot_read_by_the_heads_second_box_the_head_still_takes_it(glyph, on):
    """Brahms 8/1/9/5/9 (cello), 11/1/11/5/9 (viola), 16/1/9/1/14 (violin): one printed dotted note boxed twice; the second box, on the
    SAME line or space, read the dot, the first did not. Checked on the print: each note is dotted. ON as OFF, the head takes the dot."""
    out, got, _ = _share("brahms_twins", glyph)
    assert out and got[1] == 1
    assert C._dot_read_by_its_second_box(*_twin_args(glyph)) is not None


def _twin_args(glyph):
    log, _ = _log("brahms_twins", glyph)
    sub = Subject.from_key(glyph)
    return log, sub, log.verdict(Q.DURATION, sub), 1


@pytest.mark.parametrize("glyph", ["glyph/5/1/9/2/0", "glyph/3/0/10/4/10"])
def test_a_chord_mate_on_another_line_is_another_note_its_dot_is_its_own(glyph, on):
    """The same triple stops cut with their mates and positions: the dotted mates stand on other lines or spaces, so the plain quarter keeps."""
    out, got, _ = _share("brahms_twins", glyph)
    assert out == [] and got == (1.0, 0, 0)
    assert C._dot_read_by_its_second_box(*_twin_args(glyph)) is None
