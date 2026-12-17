"""ROADMAP 2.581 -- the two heads of a second touching one stem stand at one beat (`OMR_SECOND_TOUCHING_ONE_STEM_ONE_BEAT`, ON since 2026-12-16). STAGED EXPORT.

Real rows: Brahms p1 Flutes bar 12 (page 1, system 0, staff 0, cell 4), the twelve kept heads as the re-adjudicated saved page record gives
them (lane 2.581, arm b: 2.572 pair + `OMR_CANNOT_TELL_NEVER_OVERTURNS`): canonical cell boxes, written value, the DECIDED stem facts, and
every stem `Q.HEAD_STEM` found touching the head (decided value, or the candidates of its narrowed `two_stems`). Sean's bar truth for the bar:
Cb6/8 Bb5/8 Bn5/8~ B5/8 Cn6/8 Eb5/8 || Ab5/8 F5/8 Ab5/8~ Ab5/8 Gn5/8 C5/8 -- six beats of two heads each.
The control of two equal pitches following one another is in the same bar: B5 (glyph 21) tied to B5 (glyph 33), beats 2 and 2.5.
"""
import copy

import pytest

from tools.omr.staged import export as E

E8 = dict(duration_beats=0.5, duration_type="eighth", dots=0)
# glyph index: (pitch, canonical bbox, decided stem id, decided direction, stems touched)
ROWS = {
    15: ("Ab5", [143, 344, 110, 106], None, None, ("obs:075546", "obs:075552", "obs:075553", "obs:075556")),
    24: ("Cb6", [141, 265, 115, 93], None, None, ("obs:075546", "obs:075552", "obs:075553")),
    12: ("Bb5", [355, 300, 113, 98], "obs:075551", "up", ("obs:075551",)),
    5: ("F5", [359, 434, 113, 91], "obs:075559", "down", ("obs:075559",)),
    21: ("B5", [748, 307, 111, 97], None, None, ("obs:075547", "obs:075557")),
    20: ("Ab5", [845, 351, 114, 89], None, None, ("obs:075547", "obs:075554", "obs:075557")),
    33: ("B5", [1089, 299, 110, 104], None, None, ("obs:075548", "obs:075555")),
    13: ("Ab5", [1188, 347, 110, 98], None, None, ("obs:075548", "obs:075555")),
    9: ("C6", [1522, 268, 109, 95], "obs:075549", "up", ("obs:075549",)),
    36: ("G5", [1527, 394, 106, 90], "obs:075558", "down", ("obs:075558",)),
    7: ("C5", [1737, 556, 108, 85], "obs:075560", "down", ("obs:075560",)),
    11: ("Eb5", [1734, 473, 115, 87], "obs:075550", "up", ("obs:075550",)),
}


def _bar(rows=ROWS, settled=True):
    """`settled`: as the bar reaches the final grouping after 2.90 took the decided directions off it (`stem_direction` None, the read
    direction kept), which is how the written file grouped Flutes 12."""
    out = []
    for g, (pitch, box, sid, sd, touched) in rows.items():
        out.append(dict(category="notehead", glyph=f"glyph/1/0/0/4/{g}", pitch=pitch, bbox=list(box), stem_id=sid, stem_direction=None if settled else sd,
                        stem_direction_read=sd, **E8, **{E.STEMS_TOUCHED: touched}))
    return out


def _glyphs(events):
    return [sorted(int(h["glyph"].rsplit("/", 1)[1]) for h in e["noteheads"]) for e in events]


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(E.SECOND_ONE_BEAT_ENV, "1")


def test_flag_is_on_by_default(monkeypatch):
    monkeypatch.delenv(E.SECOND_ONE_BEAT_ENV, raising=False)
    assert E.second_touching_one_stem_one_beat_enabled()
    for v in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(E.SECOND_ONE_BEAT_ENV, v)
        assert not E.second_touching_one_stem_one_beat_enabled()


def test_off_writes_the_second_one_after_the_other(monkeypatch):
    """The failing case, as the file wrote it: B5 and A-flat at beats 2 and 2.5 are four events, not two."""
    monkeypatch.setenv(E.SECOND_ONE_BEAT_ENV, "0")
    got = _glyphs(E._group_chords(_bar()))
    assert got == [[15, 24], [5, 12], [21], [20], [33], [13], [9, 36], [7, 11]]


def test_on_the_bar_is_six_beats_of_two_heads(on):
    got = _glyphs(E._group_chords(_bar()))
    assert got == [[15, 24], [5, 12], [20, 21], [13, 33], [9, 36], [7, 11]]
    joined = [e for e in E._group_chords(_bar()) if e.get(E.SECOND_JOINED)]
    assert len(joined) == 2
    assert all([h["pitch"] for h in e["noteheads"]] == ["Ab5", "B5"] for e in joined)      # lowest first, as every chord


def test_repeated_pitch_stays_two_notes(on):
    """B5 tied to B5 (glyphs 21 and 33): two notes one after the other, never one beat -- even if a stem touched both."""
    rows = {g: ROWS[g] for g in (21, 33)}
    assert _glyphs(E._group_chords(_bar(rows))) == [[21], [33]]
    shared = {21: ROWS[21][:4] + (("obs:X",),), 33: ROWS[33][:4] + (("obs:X",),)}
    assert _glyphs(E._group_chords(_bar(shared))) == [[21], [33]]


def test_no_common_stem_no_join(on):
    """The same two heads, the lower touching only its own other stem: not known to share a column -- left as today."""
    rows = {21: ROWS[21], 20: ROWS[20][:4] + (("obs:075554",),)}
    assert _glyphs(E._group_chords(_bar(rows))) == [[21], [20]]


def test_values_differ_no_join(on):
    bar = _bar({g: ROWS[g] for g in (21, 20)})
    bar[1].update(duration_beats=1.0, duration_type="quarter")
    assert _glyphs(E._group_chords(bar)) == [[21], [20]]


def test_opposite_decided_directions_no_join(on):
    rows = {21: ROWS[21][:3] + ("up",) + ROWS[21][4:], 20: ROWS[20][:3] + ("down",) + ROWS[20][4:]}
    assert _glyphs(E._group_chords(_bar(rows, settled=False))) == [[21], [20]]


def test_wind_parted_bar_untouched(on):
    """A wind bar parted into two lines (2.519 `wind_split`) keeps one head per event: the voice split, not this rule, places them."""
    bar = _bar()
    for d in bar:
        d["wind_split"] = True
    assert all(len(e["noteheads"]) == 1 for e in E._group_chords(copy.deepcopy(bar)))
