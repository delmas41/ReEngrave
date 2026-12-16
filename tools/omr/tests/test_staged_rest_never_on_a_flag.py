"""ROADMAP 2.567 -- a rest stands free: ink that hangs from the free end of a note's stem is its flag, never a rest (`OMR_REST_NEVER_ON_A_FLAG`,
default ON, landed 2026-12-16). STAGED ADJUDICATE.

Controls are REAL rows (`benchmarks/rest-never-on-a-flag-2567-2026-12/real_rows.json`, cut by `cut_real_rows.py` from the saved Brahms p1 and Litolff
p2-p3 page records): the page strokes round each box, the ink of the cell's decided noteheads, and what says what the box is. Who says it is right:
the three `flag_written` boxes are the quarter-rest boxes lying on a note's flag that the file WROTE as quarter rests (lane 2.566, the owner's bar truth
finds each bar's later marks a quarter late; the lane's own look at the print, sheet A tiles 1-3); every `real_rest` is a rest written where the owner's
bar truth has a rest at that onset. Nothing here is a drawing of what we think the case is."""
import copy
import json
import pathlib

import pytest

from tools.omr.staged import rest_flag as RF

HERE = pathlib.Path(__file__).resolve().parents[3] / "benchmarks" / "rest-never-on-a-flag-2567-2026-12"
ROWS = json.loads((HERE / "real_rows.json").read_text())
BOTH = json.loads((HERE / "both_sides.json").read_text())


def _strokes(r):
    return {int(k): dict(v, touches=[tuple(t) for t in v["touches"]]) for k, v in r["strokes"].items()}


def _m(r, strokes=None, heads=None):
    return RF.measure(r["own"], _strokes(r) if strokes is None else strokes, r["heads"] if heads is None else heads)


def _by(role):
    return [r for r in ROWS if r["role"] == role]


def test_rows_are_there():
    assert len(_by("flag_written")) == 3 and len(_by("real_rest")) >= 6 and len(_by("real_rest_touching")) >= 1
    assert {r["subject"] for r in _by("flag_written")} == {"glyph/1/0/1/3/11", "glyph/1/0/3/3/41", "glyph/1/0/3/5/19"}      # Oboe c3; Bassoon c3 and c5
    assert all(r["truth"] for r in _by("real_rest"))                                                                          # each is a rest his bar truth has
    assert len({r["plate"] for r in _by("real_rest")}) == 2                                                                   # on both plates


@pytest.mark.parametrize("r", _by("flag_written"), ids=lambda r: r["subject"])
def test_the_three_flags_the_file_wrote_as_rests_are_refused(r):
    m = _m(r)
    assert m["state"] == "flag", m
    assert 0 < m["tip_gap_sp"] <= RF.FLAG_TIP_MAX_SP and m["margin_sp"] > 0.3 and m["tip_gap_sp"] < m["head_gap_sp"]      # near the free end, far from the head


@pytest.mark.parametrize("r", _by("real_rest") + _by("real_rest_touching"), ids=lambda r: r["subject"])
def test_a_real_rest_the_bar_truth_names_is_never_refused(r):
    assert _m(r)["state"] != "flag"


@pytest.mark.parametrize("r", _by("real_rest"), ids=lambda r: r["subject"])
def test_a_real_rest_standing_near_a_stem_is_free(r):
    """The ten real rests whose ink comes nearest a head-carrying stem's free end touch none (they stand 0.9 sp or more from it)."""
    assert _m(r)["state"] == "free" and r["nearest_tip_gap_sp"] > 0.5


@pytest.mark.parametrize("r", _by("real_rest_touching"), ids=lambda r: r["subject"])
def test_a_real_rest_that_touches_ink_abstains_and_says_how_close(r):
    m = _m(r)
    assert m["state"] == "cannot_tell" and m["why"] and m["touched"] >= 1


@pytest.mark.parametrize("r", _by("flag_written"), ids=lambda r: r["subject"])
def test_the_control_can_fail_on_the_ink_join(r):
    """Cut the contact between the flag stroke and its stem (the box stays where it was): the ink no longer joins, so it is no flag. The rule rests on
    the ink's contact, never on where the box lies."""
    m = _m(r)
    st = _strokes(r)
    st[m["stroke"]]["touches"] = [t for t in st[m["stroke"]]["touches"] if t[0] != m["stem"]]
    st[m["stem"]]["touches"] = [t for t in st[m["stem"]]["touches"] if t[0] != m["stroke"]]
    assert _m(r, strokes=st)["state"] != "flag"


@pytest.mark.parametrize("r", _by("flag_written"), ids=lambda r: r["subject"])
def test_the_control_can_fail_without_a_head(r):
    """A stem no decided head touches is not a stem that carries a notehead: the same ink abstains."""
    m = _m(r)
    st = _strokes(r)
    gone = set(m["heads"])
    st[m["stem"]]["touches"] = [t for t in st[m["stem"]]["touches"] if t[0] not in gone]
    out = _m(r, strokes=st, heads=[h for h in r["heads"] if h not in gone])
    assert out["state"] == "cannot_tell" and out["why"] == "touches_a_stem_no_head_is_seen_on"


@pytest.mark.parametrize("r", _by("flag_written"), ids=lambda r: r["subject"])
def test_the_control_can_fail_at_the_tip(r, monkeypatch):
    """Shut the tip cut below the measured gap: the same touching ink is beyond the tip, so the rule abstains and files how close it came."""
    m = _m(r)
    monkeypatch.setattr(RF, "FLAG_TIP_MAX_SP", m["tip_gap_sp"] - 0.05)
    out = _m(r)
    assert out["state"] == "cannot_tell" and out["closest"]["why"] == "touches_the_stem_beyond_its_tip" and out["closest"]["tip_gap_sp"] == m["tip_gap_sp"]


@pytest.mark.parametrize("r", _by("flag_written"), ids=lambda r: r["subject"])
def test_a_beam_or_a_head_in_the_boxs_ink_is_never_a_flag(r):
    m = _m(r)
    st = _strokes(r)
    st[m["stroke"]]["kind"] = "horizontal"           # the same contact, but the ink is a beam's shape: abstain
    assert _m(r, strokes=st)["state"] == "cannot_tell"
    out = _m(r, heads=list(r["heads"]) + [m["stroke"]])      # or a head's own ink
    assert out["state"] == "cannot_tell"


def test_the_box_overlap_test_this_rule_is_not_would_refuse_real_rests():
    """THE CONTROL THAT FAILS: the same stems tested by BOX overlap (the rest box against a stem box) refuse real rests the owner's bar truth names; the
    ink join refuses none. Joining goes by ink (Sean 2026-11-18), and this is the measured reason."""
    wrongly = 0
    for r in _by("real_rest") + _by("real_rest_touching"):
        st = _strokes(r)
        own = [st[o]["box"] for o in r["own"] if o in st]
        if not own:
            continue
        x0, y0, x1, y1 = min(b[0] for b in own), min(b[1] for b in own), max(b[2] for b in own), max(b[3] for b in own)
        pad = 0.5 * (st[r["own"][0]]["space_px"] or 27.0)           # a half space either side, the looseness of a box
        for j, s in st.items():
            if s["kind"] == "vertical" and s["length_sp"] >= RF.STEM_MIN_SP and j not in r["own"] and RF.stem_ends(st, set(r["heads"]), j):
                b = s["box"]
                if b[0] < x1 + pad and b[2] > x0 - pad and b[1] < y1 + pad and b[3] > y0 - pad:
                    wrongly += 1
                    break
    assert wrongly >= 1


def test_both_sides_of_the_boundary_over_every_written_rest_and_the_21_flag_boxes():
    flagbox = [b for b in BOTH if b["flag_box"]]
    written = [b for b in BOTH if b["written"] and not b["flag_box"]]
    assert len(flagbox) == 21
    assert sum(1 for b in flagbox if b["state"] == "flag") >= 6
    assert len(written) >= 470
    assert [b["subject"] for b in written if b["state"] == "flag"] == []         # no rest written where his bar truth has a rest is refused
    assert {"glyph/1/0/1/3/11", "glyph/1/0/3/3/41", "glyph/1/0/3/5/19"} <= {b["subject"] for b in flagbox if b["written"] and b["state"] == "flag"}


def test_flag_is_on_by_default_and_off_reads_nothing(monkeypatch):
    monkeypatch.delenv(RF.REST_NEVER_ON_A_FLAG_ENV, raising=False)
    assert RF.enabled()                                                       # default ON, landed 2026-12-16 (deny-list form)
    from tools.omr.staged.adjudicators import family_precision as FP
    for v in ("1", "true", "yes", "on"):
        monkeypatch.setenv(RF.REST_NEVER_ON_A_FLAG_ENV, v)
        assert RF.enabled()
    for v in ("0", "", "off", "no", "false"):
        monkeypatch.setenv(RF.REST_NEVER_ON_A_FLAG_ENV, v)
        assert not RF.enabled()
        assert FP._rest_is_the_flag_of_a_stem(None, None, {}) is None         # OFF (set to 0 explicitly): nothing is read, nothing said


def test_the_refusal_is_registered_and_its_reads_are_declared():
    from tools.omr.staged import margins
    from tools.omr.staged.adjudicate import REGISTRY
    from tools.omr.staged.record import Q
    spec = REGISTRY[Q.REST_IS_NOT_A_REST]
    assert "rest_is_the_flag_of_a_stem" in margins.PARTIAL["adjudicate_rest_is_not_a_rest"] and "rest_is_the_flag_of_a_stem" in spec.reasons
    for q in (Q.PAGE_STROKE, Q.GLYPH_STROKES, Q.NOTEHEAD_CLASS, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.GLYPH_BOX):
        assert q in spec.wants and q in spec.composed_from


def test_the_rows_are_not_changed_by_a_run():
    r = copy.deepcopy(_by("flag_written")[0])
    _m(r)
    assert r == _by("flag_written")[0]
