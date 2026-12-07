"""ROADMAP 2.386 r4 -- A STEM THAT ENDS AT A BEAM HAS ITS TIP THERE (`OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG`). STAGED ADJUDICATE `Q.STEM_DIRECTION`.

Controls are REAL rows of the 20261202-night Litolff gather (stem / glyph_box / stroke rows of whole cells), the heads Sean judged on the 24-tile sheet
`out/print/stem-2386-r2/ovh_changes_24.png` (his answers: `answers_ovh_changes_24.json`):
  * KEEP (tiles 1, 5, 10, 18: real eighth notes the flag stopped writing): the stem ends at its beam, so the direction stays. Before r4 it was withdrawn
    (`stem_ends_in_its_heads`) and the chord's heads then read different values (`chord_value_undecided`).
  * CORRECTIONS (tiles 3, 8, 4: quarters Sean says are eighths): the withdrawal that corrects them is untouched.
"""
import json
import os
import pathlib

import pytest

from tools.omr.staged import stem_group_ink as G

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "stem_tip_by_beam_2386.json").read_text())


def _direction(key, glyph, on, beam=True):
    from tools.omr.staged import adjudicate, adjudicators, record as R  # noqa: F401
    old_env = os.environ.get(G.ENV_OVERHANG)
    # These controls were judged with the stem group read by BOX (`OMR_STEM_GROUP_BY_INK` off). That switch landed ON 2026-12-06; the overhang
    # switch is still OFF and has not been re-measured beside it, so its controls are pinned to the state they were judged in.
    old_group = os.environ.get(G.ENV)
    os.environ[G.ENV] = "0"
    old_fn = G.tip_by_beam
    try:
        os.environ[G.ENV_OVERHANG] = "1" if on else "0"
        if not beam:
            G.tip_by_beam = lambda *a, **k: None        # the rule as it stood before r4
        log = R.Log()
        p, a, b, c = (int(v) for v in key.split("/"))
        cell = R.cell(p, a, b, c)
        for r in FIX[key]:
            n = int(r["subject"].split("/")[-1]) if r["quantity"] != "stem" else 0
            if r["quantity"] == "stem":
                log.observe(cell, R.Q.STEM, tuple(r["value"]), reader=R.READERS.CV_LINES, frame="cell:0", **(r.get("detail") or {}))
            elif r["quantity"] == "glyph_box":
                log.observe(R.glyph(p, a, b, c, n), R.Q.GLYPH_BOX, tuple(r["value"]), reader=R.READERS.DETECTOR, frame="cell:0", score=0.8,
                            category=r["detail"]["category"])
            else:
                log.observe(R.glyph(p, a, b, c, n), R.Q.STROKE, r["value"], reader=R.READERS.CV_LINES, frame="cell:0", **r["detail"])
        log.freeze()
        adjudicate._ensure_decisions()
        return adjudicate.adjudicate_one(log, adjudicate.REGISTRY[R.Q.STEM_DIRECTION], R.glyph(p, a, b, c, glyph))
    finally:
        G.tip_by_beam = old_fn
        if old_group is None:
            os.environ.pop(G.ENV, None)
        else:
            os.environ[G.ENV] = old_group
        if old_env is None:
            os.environ.pop(G.ENV_OVERHANG, None)
        else:
            os.environ[G.ENV_OVERHANG] = old_env


# (cell, glyph, tile, direction the stem keeps): each a real eighth Sean named, whose stem stands under its beam
KEEP = [("6/1/7/6", 1, 1, "down"), ("6/1/7/4", 1, 5, "down"), ("12/1/9/7", 3, 10, "up"), ("12/0/8/12", 1, 18, "up")]
# a correction the withdrawal makes (quarter -> eighth, Sean's tiles 3, 8, 4): the stem ends within its heads and no beam is at one end
CORRECTIONS = [("6/0/7/12", 10, 3), ("6/1/3/9", 2, 8), ("12/0/9/14", 10, 4)]


@pytest.mark.parametrize("key,glyph,tile,want", KEEP)
def test_before_r4_the_direction_was_withdrawn_from_a_real_eighth(key, glyph, tile, want):
    v = _direction(key, glyph, on=True, beam=False)
    assert v.outcome.name == "ABSTAINED" and v.reason == "stem_ends_in_its_heads"       # the cause: the stem ends at its beam, which is within its heads


@pytest.mark.parametrize("key,glyph,tile,want", KEEP)
def test_a_stem_ending_at_its_beam_keeps_its_direction(key, glyph, tile, want):
    v = _direction(key, glyph, on=True)
    assert v.outcome.name == "DECIDED" and v.value == want
    assert v.value == _direction(key, glyph, on=False).value                             # and it is the answer the flag off gives: nothing moved


@pytest.mark.parametrize("key,glyph,tile", CORRECTIONS)
def test_the_corrections_stay_withdrawn(key, glyph, tile):
    assert _direction(key, glyph, on=False).outcome.name == "DECIDED"                    # off: an answer from two zeros
    v = _direction(key, glyph, on=True)
    assert v.outcome.name == "ABSTAINED" and v.reason == "stem_ends_in_its_heads"


def test_a_beam_at_neither_or_both_ends_tells_nothing():
    assert G.tip_by_beam([], (0, 0, 10, 10)) is None
