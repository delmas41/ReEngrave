"""ROADMAP 2.407 r6 (STAGED GATHER, `beam_ink._slash_joins_nothing` in `beam_ink.read_end`, flag `OMR_TREMOLO_SLASH_IS_NOT_A_BEAM`). A TREMOLO SLASH IS NOT A BEAM.

The rule (page-facts, 2.71, Sean 2026-10-09: a tremolo slash is thick, angled, crossing BOTH sides of ONE stem, connected to no other note; a beam joins
other notes' stems; a slash never shortens the written value): the ink the page tremolo pass (2.276) claimed as a slash, crossing this one stem and touching
no unclaimed band ink, is never read as possible beam ink at the stem's tip. Never: a real beam lost (a slash touching a beam's band leaves the tip as it was,
"cannot tell" where it was); a tip with no slash moved.

Cause (20261210-night, Brahms p15-16): the slash claim IS filed and the beam pass DOES ask it, but the no-band branch of `read_end` counted every claim but a
letter as ink that may hide a beam, so two slashes stacked at a dotted quarter's tip read narrowed 0-1 `claimed_ink_at_tip`, and the note went unwritten
(`beams_ambiguous`).

Controls are REAL (CLAUDE rule 7), `fixtures/tremolo_slash_not_a_beam_2_407r6/` (`benchmarks/beams-on-the-page-2026-12/dev/make_fixture_2407r6.py`): crops of
the Brahms p15 band-ink inputs as the beam pass saw them (canvas, render, every earlier claim's ink, letters, slashes) round stem ends, each stem's stroke
geometry, the page's beam measure, the 20261210-night record's reading there. No record, no gather, no PDF."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import beam_ink as BI

HERE = pathlib.Path(__file__).parent / "fixtures" / "tremolo_slash_not_a_beam_2_407r6"
DOC = json.loads((HERE / "controls.json").read_text())
CROPS = np.load(HERE / "crops.npz")
CASES = {c["name"]: c for c in DOC["cases"]}
FIXED = sorted(n for n, c in CASES.items() if n.startswith("slash_"))
KEPT = sorted(n for n, c in CASES.items() if n.startswith("keep_"))


def _arr(c, k):
    h, w = c["shape"]
    return np.unpackbits(CROPS[c["name"] + "_" + k], axis=1)[:, :w].astype(bool)


def read(c, monkeypatch, rule=True):
    if rule:
        monkeypatch.setenv(BI.SLASH_ENV, "1")
    else:
        monkeypatch.setenv(BI.SLASH_ENV, "0")
    pm = DOC["page_measure"]
    page = BI.prepare(_arr(c, "ink"), DOC["sp"], claimed=_arr(c, "claimed"), raw=_arr(c, "raw"), t=pm["t0"], letters=_arr(c, "letters"),
                      slashes=_arr(c, "slashes"))
    page.t, page.p = pm["t"], pm["p"]
    return BI.read_end(page, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"], length_px=c["length_px"])


def _beams(r):
    return r["state"], r["certain"], r["possible"]


def test_the_fixture_holds_both_kinds():
    assert "slash_15_1_9_4_8" in FIXED and len(FIXED) >= 3 and len(KEPT) >= 4


def test_the_switch_is_default_on(monkeypatch):
    monkeypatch.delenv(BI.SLASH_ENV, raising=False)
    assert BI.slash_rule_enabled()
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(BI.SLASH_ENV, off)
        assert not BI.slash_rule_enabled()
    monkeypatch.setenv(BI.SLASH_ENV, "1")
    assert BI.slash_rule_enabled()


@pytest.mark.parametrize("name", sorted(CASES))
def test_the_crop_reads_as_the_record_did_with_the_rule_off(name, monkeypatch):
    """The crop stands for the page: with the rule off it reads what the 20261210-night record filed at this end."""
    c = CASES[name]
    r, rec = read(c, monkeypatch, rule=False), c["night_record"]
    assert _beams(r) == (rec["state"], rec["certain"], rec["possible"])


@pytest.mark.parametrize("name", FIXED)
def test_off_the_slashes_read_as_a_possible_beam(name, monkeypatch):
    """The control can fail: with the rule off the two slashes at the tip read 'cannot tell' (claimed ink at the tip)."""
    off = read(CASES[name], monkeypatch, rule=False)
    assert _beams(off) == ("narrowed", 0, 1) and off["why"] == "claimed_ink_at_tip"


@pytest.mark.parametrize("name", FIXED)
def test_on_a_slashed_stem_carries_no_beam(name, monkeypatch):
    on = read(CASES[name], monkeypatch)
    assert _beams(on) == ("read", 0, 0), on
    assert on["why"] == "no_band_at_tip" and on["slash_at_tip"] == "not_a_beam"


@pytest.mark.parametrize("name", KEPT)
def test_a_kept_reading_stays(name, monkeypatch):
    """A beam with a slash on it keeps its beam; a reading the rule must not move does not move."""
    c = CASES[name]
    off, on = read(c, monkeypatch, rule=False), read(c, monkeypatch)
    assert _beams(on) == _beams(off)
    if c["truth"] is not None:
        assert _beams(on) == ("read", c["truth"], c["truth"])


def test_the_guard_can_fail(monkeypatch):
    """A slash the claim holds only in part (4 rows of it left as band ink, 15/1/10/11) stays 'cannot tell': were band ink past the slash's own rim taken
    as the slash's too, it would read 'no beam' -- and so would a beam running on from a slash, or a beam piece the finder claimed by mistake (Sean's
    tremolo tile 5, 2.276 r2)."""
    c = CASES["keep_slash_half_unclaimed_15_1_10_11"]
    assert _beams(read(c, monkeypatch)) == ("narrowed", 0, 1)
    monkeypatch.setattr(BI, "SLASH_RIM_SPACES", 1.0)
    assert _beams(read(c, monkeypatch)) == ("read", 0, 0)


def test_the_rim_can_fail(monkeypatch):
    """The claim's stroke mask misses the slash's own edge by a row; with no rim allowed that row reads as band ink the slash touches, and the two slashes
    of 15/1/9/4/8 stay 'cannot tell'."""
    c = CASES["slash_15_1_9_4_8"]
    monkeypatch.setattr(BI, "SLASH_RIM_SPACES", 0.0)
    assert _beams(read(c, monkeypatch)) == ("narrowed", 0, 1)


def test_the_beamed_group_reads_one_beam_at_every_stem(monkeypatch):
    assert [_beams(read(CASES["keep_beam_15_0_6_0_" + k], monkeypatch)) for k in "abc"] == [("read", 1, 1)] * 3
