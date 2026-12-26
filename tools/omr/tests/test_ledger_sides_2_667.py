"""ROADMAP 2.667 -- a ledger line is taken from a note only when NEITHER side shows it (`OMR_LEDGER_LINE_TAKEN_ONLY_WHEN_NEITHER_SIDE_SHOWS_IT`),
and a hollow head with a streak of black and white either side stands on a line (`OMR_HOLLOW_HEAD_STREAK_STANDS_ON_A_LINE`); both built
OFF. STAGED GATHER (`far_head_reader.read_absolute_position` -> `ledger_grid.derive_note_first_step`).

The REAL page pixels of full-size Litolff heads (fixture cut by the lane's `l2667/fix.py` from the 2026-12-25 fresh gathers: each head's
page raster 6 spaces round it, the staff lines at its x, the box the reader used, the neighbouring noteheads' and accidentals' boxes):
  reads   -- fl213 (Flute bar 213, Db6), fl245 (Flute bar 245, Ab6), ob87 (Oboe bar 87, Bb5): today a line "through the middle" that shows on
             neither side puts the note one place out; with rule A they read his place.
  controls -- fl246 (Flute bar 246), fl250 (Flute bar 250), vn214 (Violin bar 214): the three right notes the 2.662 study's both-sides
             rule spoiled (one clear end, or an end under a neighbour / a flat). Rule A must leave them alone.
His places: the full-size truth is CARRIED from the pocket print, not approved by Sean.
"""
from pathlib import Path

import numpy as np
import pytest

from tools.omr.annotate import far_head_reader as FH
from tools.omr.annotate import ledger_sides as LS

DATA = np.load(Path(__file__).parent / "data_ledger_sides_2_667.npz")
READS = ["fl213", "fl245", "ob87"]
CONTROLS = ["fl246", "fl250", "vn214"]


def _read(n):
    nh = [(str(s), tuple(float(v) for v in b)) for s, b in zip(DATA[n + "_nhsub"], DATA[n + "_nhbox"]) if str(s)]
    acc = [("a%d" % i, tuple(float(v) for v in b)) for i, b in enumerate(DATA[n + "_accbox"]) if b[2] > 0]
    return FH.read_absolute_position(DATA[n + "_gray"], [float(v) for v in DATA[n + "_lines"]],
                                     tuple(float(v) for v in DATA[n + "_usebox"]), "fx/" + n, nh, acc,
                                     thickness_px=float(DATA[n + "_thick"]) or None,
                                     head_kind=FH.head_kind(str(DATA[n + "_cls"])))


@pytest.fixture
def clean_env(monkeypatch):
    for k in (LS.SIDES_ENV, LS.STREAK_ENV, LS.FAR_GUESS_INK_ENV):
        monkeypatch.delenv(k, raising=False)
    return monkeypatch


@pytest.mark.parametrize("n", READS)
def test_rule_a_reads_his_place(n, clean_env):
    clean_env.setenv(LS.SIDES_ENV, "1")
    pos, why = _read(n)
    assert pos == int(DATA[n + "_sean"]), (n, pos, why)
    assert LS.TAKEN_NEITHER_SIDE in why


@pytest.mark.parametrize("n", READS)
def test_control_fails_off(n, clean_env):
    """The control can fail: with the switch OFF ("0"; rule A landed ON 2026-12-26) each of these reads one place out, as the pipeline did before."""
    clean_env.setenv(LS.SIDES_ENV, "0")
    pos, why = _read(n)
    assert pos != int(DATA[n + "_sean"]), (n, pos, why)
    assert pos == int(DATA[n + "_pagepos"]), (n, pos, why)


@pytest.mark.parametrize("n", CONTROLS)
@pytest.mark.parametrize("on", ["", "1"])
def test_rule_a_never_takes_a_line_with_one_end_shown(n, on, clean_env):
    if on:
        clean_env.setenv(LS.SIDES_ENV, on)
    pos, why = _read(n)
    assert pos == int(DATA[n + "_sean"]), (n, on, pos, why)


@pytest.mark.parametrize("n", READS + CONTROLS)
def test_rule_b_changes_nothing_here(n, clean_env):
    """None of these is a hollow head showing a streak off today's line: rule B leaves every reading as it is."""
    off = _read(n)
    clean_env.setenv(LS.STREAK_ENV, "1")
    assert _read(n)[0] == off[0]


def test_rule_a_is_on_unset_and_a_deny_list(clean_env):
    """Rule A landed ON 2026-12-26 (landing run 10): unset and empty are ON; only 0, false, no, off turn it OFF."""
    assert LS.sides_enabled()
    for v in ("", "1", "true", "yes", "on", "2"):
        clean_env.setenv(LS.SIDES_ENV, v)
        assert LS.sides_enabled(), v
    for v in ("0", "false", "no", "off", " OFF "):
        clean_env.setenv(LS.SIDES_ENV, v)
        assert not LS.sides_enabled(), v
    clean_env.delenv(LS.SIDES_ENV)


def test_rule_b_and_part_2_stay_allow_list_off(clean_env):
    for name, pred in ((LS.STREAK_ENV, LS.streak_enabled),
                       (LS.FAR_GUESS_INK_ENV, LS.far_guess_from_ink_enabled)):
        assert not pred()
        for v in ("0", "", "no", "off", "false", "2"):
            clean_env.setenv(name, v)
            assert not pred(), (name, v)
        for v in ("1", "true", "yes", "on", " ON "):
            clean_env.setenv(name, v)
            assert pred(), (name, v)
        clean_env.delenv(name)


def test_sides_read_from_the_pages_own_line():
    """The sizes come from the page's own ink beside the head: the line thickness read there, the end a share of the local space."""
    n = "ob87"
    gray = DATA[n + "_gray"]
    from tools.omr.annotate import ledger_grid as lg
    ink = lg._page_bool(gray)
    lines = [float(v) for v in DATA[n + "_lines"]]
    sp = (lines[-1] - lines[0]) / 4.0
    lt = LS.local_line_thickness(ink, tuple(float(v) for v in DATA[n + "_usebox"]), sp, lines[0])
    assert lt is not None and 0.1 * sp < lt < 0.45 * sp
    # nothing to measure beside the head -> cannot tell -> None (today's reading stands)
    blank = np.zeros_like(ink)
    assert LS.side_kinds(blank, tuple(float(v) for v in DATA[n + "_usebox"]), lines[0] - sp, sp, lines[0]) is None



def test_far_unread_guess_is_written_at_its_ink(clean_env):
    """Part 2: a far note whose ledger count refused is written blue at its INK's middle, the box's middle the other candidate.
    Switch unset: the box's middle first, exactly as before (`test_far_head_unread_guessed_2_248_r3`)."""
    from tools.omr.staged import export
    from tools.omr.tests import test_far_head_unread_guessed_2_248_r3 as T
    log, g, out = T._evaluate(-3, None, T.ON, ink=-4.2)
    gs = export.far_unread_guess_of(T._rec(log), g.to_key())
    assert [c["source"] for c in gs["candidates"]] == ["box_centre", "ink_centre"]
    box_value = out[0].value
    clean_env.setenv(LS.FAR_GUESS_INK_ENV, "1")
    log, g, out = T._evaluate(-3, None, T.ON, ink=-4.2)
    gs = export.far_unread_guess_of(T._rec(log), g.to_key())
    assert [c["source"] for c in gs["candidates"]] == ["ink_centre", "box_centre"]
    assert out[0].value != box_value and gs["chosen"]["value"] == out[0].value
    assert out[0].reason == T.head_extent.FAR_GUESS_PITCH_REASON          # still the blue guess, never plain
    # where no ink middle was read, the box's middle stays the only candidate
    log, g, out = T._evaluate(-3, None, T.ON, ink=None)
    assert [c["source"] for c in export.far_unread_guess_of(T._rec(log), g.to_key())["candidates"]] == ["box_centre"]
