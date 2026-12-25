"""ROADMAP 2.652 -- the lower flat of two stacked signs is read from its own upright (flag `OMR_STACKED_FLAT_READ_FROM_ITS_OWN_UPRIGHT`, built OFF, now default ON).

Every case is the REAL strokes of a sign on Sean's truth pages (Brahms pp 1, 4; full-size Litolff pp 5, 7), as the stroke map handed them to the
family reader in the saved gathers (`data_stacked_flat_2652.json`, written by the lane's front end from `claim_order_replay.rebuild_inputs`):
the seven lower flats of a chord and the flat under the p of *pizz.* (his page: flat; today: `unclear`, written blue) must read flat with the
switch on and stay as today with it off; the controls -- a natural boxed as a flat (Litolff Bassoon 170), a filled natural, a Litolff sharp whose
right upright stands higher, a flat whose second upright is fused to a note stem, a single flat, a flat whose two uprights start level -- read as
today with the switch on. Each guard of the rule is taken out in turn and a control must then fail (CLAUDE rule 7)."""
import json
import pathlib

import pytest

from tools.omr.staged import accidental_family as AF
from tools.omr.staged.stroke_map import Stroke

DATA = json.loads((pathlib.Path(__file__).parent / "data_stacked_flat_2652.json").read_text())
STACKED = sorted(k for k, v in DATA.items() if v["role"] == "stacked")
CONTROLS = sorted(k for k, v in DATA.items() if v["role"] == "control")


def _strokes(case):
    out = []
    for s in case["strokes"]:
        out.append(Stroke(kind=s["kind"], box=tuple(s["box"]), area_sp2=s["area_sp2"], length_sp=s["length_sp"], angle_deg=s["angle_deg"],
                          thickness_sp=s["thickness_sp"], thickness_spread_sp=0.0, fill=0.0, sagitta_sp=None, hole_share=None,
                          ends=((0, 0), (0, 0)), profile=[], touches=[tuple(t) for t in s["touches"]]))
    return out


def _row(case):
    return AF.family_row(case["cls"], case["box"], _strokes(case), [tuple(x) for x in case["shares"]], case["sp"], blocked=case["blocked"],
                         rivals=case["rivals"])


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(AF.STACKED_FLAT_ENV, "1")


@pytest.fixture
def off(monkeypatch):
    monkeypatch.setenv(AF.STACKED_FLAT_ENV, "0")


def test_switch_truth_table(monkeypatch):
    """LANDED ON 2026-12-25: deny-list. Unset, empty, 1, on are ON; 0, off, false, no are OFF."""
    monkeypatch.delenv(AF.STACKED_FLAT_ENV, raising=False)
    assert AF.stacked_flat_enabled()
    for v in ("", "1", "on", "true", "yes", "ON"):
        monkeypatch.setenv(AF.STACKED_FLAT_ENV, v)
        assert AF.stacked_flat_enabled(), v
    for v in ("0", "off", "false", "no", "OFF"):
        monkeypatch.setenv(AF.STACKED_FLAT_ENV, v)
        assert not AF.stacked_flat_enabled(), v


def test_the_cases_are_his(off):
    assert len(STACKED) == 8 and all(DATA[k]["page_says"] == "flat" for k in STACKED)


@pytest.mark.parametrize("name", STACKED)
def test_stacked_flat_today_unclear(name, off):
    r = _row(DATA[name])
    assert (r["type"], r["why"]) == ("unclear", "right_stem_much_higher")
    assert (r["type"], r["why"], r["box"]) == (DATA[name]["today"]["type"], DATA[name]["today"]["why"], DATA[name]["today"]["box"])


@pytest.mark.parametrize("name", STACKED)
def test_stacked_flat_reads_flat_from_its_own_upright(name, on):
    case = DATA[name]
    r = _row(case)
    assert (r["type"], r["why"]) == ("flat", AF.STACKED_FLAT_WHY)
    assert AF.guess_of(r) is None                         # agrees with the lone flat box: written plain
    # the sign's place is measured on its own ink: the box no longer reaches up into the sign above
    assert r["box"][1] > case["today"]["box"][1]
    assert r["features"]["set_aside_upright_margin_sp"] > 0


@pytest.mark.parametrize("name", CONTROLS)
def test_controls_read_as_today_with_the_switch_on(name, on):
    case = DATA[name]
    r = _row(case)
    assert (r["type"], r["why"], r["box"]) == (case["today"]["type"], case["today"]["why"], case["today"]["box"])


# ── each guard taken out in turn: a real control must then fail (CLAUDE rule 7) ────────────────────────────────────────────────────────

def _members(case):
    strokes = _strokes(case)
    ext = AF.ink_members_and_extent(case["box"], strokes, [tuple(x) for x in case["shares"]], case["sp"], case["blocked"])
    all_st, mem = AF._expanded(strokes, ext["members"])
    return all_st, mem, ext


def _rule(name, without=()):
    case = DATA[name]
    all_st, mem, ext = _members(case)
    return AF.read_from_its_own_upright(all_st, mem, case["sp"], ext["refused_vertical"], without=without)


@pytest.mark.parametrize("name", STACKED)
def test_every_guard_passes_on_the_stacked_flats(name):
    got = _rule(name)
    assert got is not None and got["reading"]["type"] == "flat"


def test_guard_reaches_up():
    """A flat whose second upright starts LEVEL with its own (Brahms p4, system 2): refused only because that upright does not reach up."""
    assert _rule("brahms_p4_s1_flat_level_tops") is None
    got = _rule("brahms_p4_s1_flat_level_tops", without=("reaches_up",))
    assert got is not None and got["reading"]["type"] == "flat"


def test_guard_foot_above_the_bowl_on_the_natural_boxed_flat():
    """Litolff Bassoon 170, a NATURAL on his page boxed as a flat (the never-case): its right upright reaches the sign's foot. The foot test
    alone refuses it (reaches_up taken out: still refused); take the foot test out as well and the rule would read it a FLAT."""
    assert _rule("litolff_p5_bassoon170_natural_boxed_flat") is None
    assert _rule("litolff_p5_bassoon170_natural_boxed_flat", without=("reaches_up",)) is None
    got = _rule("litolff_p5_bassoon170_natural_boxed_flat", without=("reaches_up", "foot_above_bowl"))
    assert got is not None and got["reading"]["type"] == "flat"


def test_guard_what_is_left_must_read_flat():
    """The Litolff sharp whose right upright stands higher: with the foot test out, only 'what is left must read a flat' refuses it; take
    that out too and the rule would answer (unclear) where the sign is a sharp."""
    assert _rule("litolff_p7_cello220_sharp_right_higher", without=("foot_above_bowl",)) is None
    assert _rule("litolff_p7_cello220_sharp_right_higher", without=("foot_above_bowl", "reads_flat")) is not None


def test_natural_boxed_flat_never_reaches_the_rule(on):
    """Bassoon 170 reads `right_stem_lower_bottom_short` (its right upright starts lower): the rule is asked only of `right_stem_much_higher`."""
    r = _row(DATA["litolff_p5_bassoon170_natural_boxed_flat"])
    assert r["why"] == "right_stem_lower_bottom_short" and r["type"] == "unclear"


def test_only_a_box_labelled_flat(on):
    """The rule confirms a flat box only: the stacked Flute 61 flat relabelled a sharp by the detector keeps today's unclear reading."""
    case = dict(DATA["brahms_p4_flute61"], cls="accidentalSharp")
    r = _row(case)
    assert (r["type"], r["why"]) == ("unclear", "right_stem_much_higher")


def test_switch_off_is_today(off):
    for name in STACKED + CONTROLS:
        r = _row(DATA[name])
        assert (r["type"], r["why"], r["box"]) == (DATA[name]["today"]["type"], DATA[name]["today"]["why"], DATA[name]["today"]["box"]), name
