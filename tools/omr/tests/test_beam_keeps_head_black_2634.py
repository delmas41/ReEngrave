"""ROADMAP 2.634 (`OMR_BEAM_ON_THE_STEM_KEEPS_THE_HEAD_BLACK`, landed ON 2026-12-24, deny-list) -- A BEAM ON THE STEM KEEPS THE NOTEHEAD BLACK, UNLESS IT IS A
TREMOLO (STAGED ADJUDICATE `rhythm.adjudicate_duration`, the pure rule `rhythm.beam_keeps_the_head_black` and `rhythm.black_by_its_own_fill`).

Sean 2026-12-23: "Start the Beamon stems keeps noteheads black unless it is tremolando." His 2026-09-30 convention (2.43): "open noteheads are never
beamed except tremolo". OURS: the rule is that convention read the other way.

Controls from REAL marks (CLAUDE section 2 rule 7): every case is a head on a saved page read, with the rows the rule reads cut from the ON arm's run
(`beam_keeps_head_black_2634.json`: the one beam count, the cell's stroke map near the head, the tremolo-stroke rows, the bar's other heads with their
own fill) and the page pixels around it (`beam_keeps_head_black_2634.npz`, packed bits, the binarized page the gather read). `real_path` is what the
real pipeline's rule said for the head: each pure call must say the same. Each guard is shown to FAIL without it.
"""
import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import beam_strokes as BS
from tools.omr.staged.adjudicators import rhythm as R

FIX = pathlib.Path(__file__).parent / "fixtures"
CASES = json.loads((FIX / "beam_keeps_head_black_2634.json").read_text())
_Z = np.load(FIX / "beam_keeps_head_black_2634.npz")


def _views(c):
    out = []
    for d in c["views"]:
        d = dict(d)
        d["box"] = tuple(d["box"])
        d["touches"] = tuple(tuple(t) for t in d.get("touches") or ())
        for k in ("profile", "ends", "end_steps", "tip_columns"):
            d[k] = tuple(d.get(k) or ())
        out.append(BS.StrokeView(**d))
    return out


def _heads(c):
    return [dict(h, box=tuple(h["box"])) for h in c["heads"]]


def _rule(c, **over):
    args = dict(one_beam=c["one_beam"], views=_views(c), own_extra=c["own_extra"], slashed=c["slashed"], heads=_heads(c))
    args.update(over)
    return R.beam_keeps_the_head_black(args["one_beam"], args["views"], args["own_extra"], args["slashed"], args["heads"])


def _crop(name):
    c = CASES[name]
    h, w = c["crop_shape"]
    return np.unpackbits(_Z[name], axis=1)[:, :w].astype(bool)


def test_switch_is_a_deny_list(monkeypatch):
    monkeypatch.delenv(R.BEAM_KEEPS_HEAD_BLACK_ENV, raising=False)
    assert R.beam_keeps_head_black_enabled()                     # landed ON: unset is ON
    for v in ("", "1", "true", "yes", "on", "2", "maybe"):
        monkeypatch.setenv(R.BEAM_KEEPS_HEAD_BLACK_ENV, v)
        assert R.beam_keeps_head_black_enabled()
    for v in ("0", "no", "off", "false", " OFF ", "False"):
        monkeypatch.setenv(R.BEAM_KEEPS_HEAD_BLACK_ENV, v)
        assert not R.beam_keeps_head_black_enabled()


@pytest.mark.parametrize("name", sorted(CASES))
def test_each_real_case_says_what_the_real_path_said(name):
    c = CASES[name]
    got = json.loads(json.dumps(_rule(c), default=str))
    assert got["acted"] == c["real_path"]["acted"] and got["why"] == c["real_path"]["why"]


@pytest.mark.parametrize("name", sorted(CASES))
def test_each_case_carries_its_page_pixels(name):
    crop = _crop(name)
    assert crop.shape == tuple(CASES[name]["crop_shape"]) and crop.any() and not crop.all()


# ---- the rule acts: a worn black head on a beamed stem ------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name", ["worn_black_bassoon_248", "hollow_box_violin_243"])
def test_a_head_on_a_beamed_stem_is_black(name):
    """Litolff full size p8 Bassoon bar 248 (boxed black, its fill read hollow: worn) and p7 Violin bar 243 (boxed as a half): Sean's truth is eighths,
    main writes halves (2.43 zeroes the beams of a hollow head). The beam's ink meets this stem and another stem whose head is black by its own ink."""
    c = CASES[name]
    got = _rule(c)
    assert got["acted"] and got["why"] == "a_beam_joined_to_its_stem" and got["levels"] == 1
    assert set(got["beam_stems"]) - set(got["own_stem"])          # the beam's ink meets another stem than its own
    assert any(m["black"] and m["why"] == "its_ink_reads_black" for m in got["heads_on_the_beam"])
    # the fill it overrides is kept, with its margin: the head's own reading said hollow (the old path's answer)
    fo = c["fill_overridden"]
    assert fo is not None and (fo["open_by_class"] or (fo.get("head_fill_first") or {}).get("fill") == "hollow")


def test_without_a_black_mate_the_rule_is_silent():
    """Guard: another head on the beam must be black by its own fill. Remove the bar's other heads and the same worn head stays as read today."""
    c = CASES["worn_black_bassoon_248"]
    assert _rule(c, heads=[])["why"] == "no_other_head_on_the_beam"
    hollow = [dict(h, fill=dict(h["fill"], black=False, why="its_ink_reads_hollow")) for h in _heads(c)]
    assert _rule(c, heads=hollow)["why"] == "every_head_on_the_beam_reads_hollow"


# ---- NEVER (a): a tremolo stroke across this head's own stem --------------------------------------------------------------------------------------

def test_a_tremolo_stroke_on_its_stem_keeps_it_silent():
    """NEVER (a). No hollow head with a counted beam on a slashed stem occurs on the five pages read (Litolff full size pp 1,2,3,5,7,8,9, Brahms
    317803 pp 1,4 and 49): this control puts a REAL `Q.STEM_SLASH` row from the same page (Litolff p8, cell 8/0/0/2, one stroke) on the worn head.
    With the guard removed (no slash row) the same head acts -- the case above."""
    c = CASES["worn_black_bassoon_248"]
    got = _rule(c, slashed=["obs:089262"])
    assert not got["acted"] and got["why"] == "tremolo_stroke_on_its_stem" and got["stem_slash_rows"] == ["obs:089262"]
    assert _rule(c, slashed=[])["acted"]


# ---- NEVER (b): a two-note tremolo -- bars between two hollow heads ---------------------------------------------------------------------------

@pytest.mark.parametrize("name", ["two_note_tremolo_hollow_pair", "two_note_tremolo_black_class_hollow_ink"])
def test_a_two_note_tremolo_stays_hollow(name):
    """NEVER (b), a REAL two-note tremolo: Brahms Symphony 1 mvt 4, Piu Andante (Breitkopf 317803 pdf index 49), Violin I and II -- dotted halves joined by
    two tremolo bars; the reference encoding (`brahms--symphony-1--mvt4--gradus.mxl`, bars 31-60) writes `<tremolo type="start">` on them."""
    got = _rule(CASES[name])
    assert not got["acted"] and got["why"] == "every_head_on_the_beam_reads_hollow" and got["heads_on_the_beam"]


def test_the_mate_is_black_by_its_ink_not_its_box():
    """Violin II's mate is boxed `noteheadBlack` but its own ink reads hollow. A rule that took the box's class would turn the tremolo into eighths."""
    c = CASES["two_note_tremolo_black_class_hollow_ink"]
    mates = _rule(c)["heads_on_the_beam"]
    assert any(m["class"].startswith("noteheadBlack") and m["why"] == "its_ink_reads_hollow" for m in mates)
    by_class = [dict(h, fill=dict(h["fill"], black=str(h["fill"].get("class", "")).startswith("noteheadBlack"))) for h in _heads(c)]
    assert _rule(c, heads=by_class)["acted"]                     # guard removed: the control fails


@pytest.mark.parametrize("name", ["two_note_tremolo_hollow_pair", "two_note_tremolo_black_class_hollow_ink"])
def test_a_black_head_elsewhere_in_the_bar_is_not_on_the_beam(name, monkeypatch):
    """The tremolo bars hold black heads too (the next beat's notes). Only a head whose STEM'S ink meets this beam counts; a rule that took any black
    head in the bar would act."""
    c = CASES[name]
    assert any(h["fill"]["black"] for h in _heads(c))
    views = _views(c)
    beam_stem = next(v for v in views if v.ordinal in set(_rule(c)["beam_stems"]) - set(_rule(c)["own_stem"]))
    monkeypatch.setattr(BS, "stems_by_ink", lambda vs, box, side: {"stems": [(beam_stem, "up")]})
    assert _rule(c)["acted"]                                     # guard removed: the control fails


# ---- a real half stays a half ---------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name", ["real_half_bassoon_102", "real_half_clarinet_149"])
def test_a_real_half_stays_a_half(name):
    """Litolff full size p3 Bassoon bar 102 and p5 Clarinet bar 149: Sean's truth is halves. The one beam count reads a beam at the head (from the page's
    band ink), so a count alone would turn them black; no beam's ink meets their own stems, so the rule is silent."""
    c = CASES[name]
    ob = c["one_beam"]
    assert ob["state"] == "read" and int(ob["certain"]) >= 1      # the count alone says "beamed": without the stem's own beam ink this would act
    got = _rule(c)
    assert not got["acted"] and got["why"] == "no_beam_ink_at_its_stem"
    assert not any(st.get("stem_beamed") and st.get("beam_ink") for st in ob["stems"])


def test_the_reason_and_the_stroke_rows_are_declared():
    src = pathlib.Path(R.__file__).read_text()
    assert '"beam_joined_to_its_stem"' in src and R.BEAM_KEEPS_HEAD_BLACK_REASON == "beam_joined_to_its_stem"
    assert R.BEAM_KEEPS_HEAD_BLACK_ENV == "OMR_BEAM_ON_THE_STEM_KEEPS_THE_HEAD_BLACK"
