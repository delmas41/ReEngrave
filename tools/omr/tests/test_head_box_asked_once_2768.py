"""ROADMAP 2.768 (STAGED GATHER, speed only): the head-box search for a note outside the staff is asked once per page for each distinct
question. Controls are REAL page pixels from both publishers with the question the page asked and the answer `origin/main` gave before the
change (`fixtures/head_box_2768/`, `make_fixture.py` there)."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.annotate import far_head_reader as FH
from tools.omr.staged import head_extent as HE

HERE = pathlib.Path(__file__).parent / "fixtures" / "head_box_2768"
CASES = json.loads((HERE / "cases.json").read_text())
CROPS = np.load(HERE / "crops.npz")


def _plain(v):
    if isinstance(v, dict):
        return {str(k): _plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    if isinstance(v, np.generic):
        return v.item()
    return v


def _page(name):
    q = CASES[name]
    page = FH.FarHeadPage(CROPS[name], [], [], {})
    page.thickness, page.med_sp = q["thickness"], q["med_sp"]
    assert page.adopt(q["shape"], "fixture")
    page.nh = [(s, tuple(b)) for s, b in q["nh"]]
    page.acc = [(s, tuple(b)) for s, b in q["acc"]]
    return page


def _question(name):
    q = CASES[name]
    return dict(subject=q["subject"], box=tuple(q["box"]), kind=q["kind"]), list(q["lines"]), q["spacing"]


def _ask(page, h, lines, spacing):
    return _plain(page._standard_box(h, lines, spacing))


def _fresh(page, h, lines, spacing):
    """The same question with nothing kept."""
    page.drop_answers()
    out = _ask(page, h, lines, spacing)
    page.drop_answers()
    return out


@pytest.fixture
def searches(monkeypatch):
    n = []
    real = FH.search_standard_box
    monkeypatch.setattr(FH, "search_standard_box", lambda *a: n.append(1) or real(*a))
    return n


def test_the_cases_cover_both_publishers_and_both_kinds_of_head():
    assert {n.split("_")[0] for n in CASES} == {"litolff", "brahms"}
    assert {CASES[n]["kind"] for n in CASES} == {"filled", "hollow"}
    assert {CASES[n]["answer"]["pass"] for n in CASES} == {True, False}


@pytest.mark.parametrize("name", sorted(CASES))
def test_kept_and_fresh_answers_are_the_ones_main_gave(name, searches):
    page = _page(name)
    first = _ask(page, *_question(name))
    again = _ask(page, *_question(name))
    assert first == again == CASES[name]["answer"]
    assert len(searches) == 1


def test_a_caller_cannot_change_the_kept_answer():
    name = sorted(CASES)[0]
    page = _page(name)
    got = page._standard_box(*_question(name))
    got["box"], got["match"]["shift_scores"] = None, None
    assert _ask(page, *_question(name)) == CASES[name]["answer"]


def test_dropped_answers_and_a_newly_adopted_shape_are_searched_again(searches):
    name = sorted(CASES)[0]
    page = _page(name)
    _ask(page, *_question(name))
    page.drop_answers()
    _ask(page, *_question(name))
    assert len(searches) == 2
    assert page.adopt(CASES[name]["shape"], "adopted again")        # new templates object
    _ask(page, *_question(name))
    assert len(searches) == 3


def test_the_answer_does_not_depend_on_the_half_note_height_the_page_hands_round():
    """`_read_once` reads a hollow head under `head_extent.page_head_height`; the kept answer is not keyed on it, so it may not move."""
    for name in sorted(CASES):
        page = _page(name)
        h = _question(name)
        out = _fresh(page, *h)
        with HE.page_head_height(1.7):
            assert _fresh(page, *h) == out


def _cover(q):
    """A second head laid over the right half of this one."""
    x0, y0, x1, y1 = q["box"]
    return ("glyph/9/9/9/9/9", ((x0 + x1) / 2.0, y0 - 2.0, x1 + (x1 - x0), y1 + 2.0))


def _vary(part, page, q, h, lines, spacing):
    """The same head asked with one thing changed; `undo` puts the page back."""
    sp = spacing
    if part == "box":
        h = dict(h, box=(h["box"][0] + 0.5 * sp, h["box"][1] + 0.5 * sp, h["box"][2] + 0.5 * sp, h["box"][3] + 0.5 * sp))
    elif part == "kind":
        h = dict(h, kind="hollow" if h["kind"] == "filled" else "filled")
    elif part == "spacing":
        spacing = sp * 1.2
    elif part == "thickness":
        page.thickness *= 3.0
    elif part == "shape":
        page.shape = dict(page.shape, width_sp=page.shape["width_sp"] * 1.3)
    elif part == "lines":
        lines = [v + 0.5 * sp for v in lines]
    elif part == "others":
        page.nh = page.nh + [_cover(q)]
    return h, lines, spacing


#: the question's parts, in the order of `search_standard_box`'s arguments after the raster and the templates
PARTS = ["box", "kind", "spacing", "thickness", "shape", "lines", "others"]


def test_every_argument_of_the_search_is_varied_below():
    import inspect
    names = list(inspect.signature(FH.search_standard_box).parameters)
    assert names[:2] == ["gray", "templates"]
    assert [n.replace("shape_items", "shape") for n in names[2:]] == PARTS


def _wrong_answers(part):
    """Over every real case: ask, change `part`, ask again on the same page. The cases where the second answer is not the fresh one."""
    wrong, moved = [], []
    for name in sorted(CASES):
        page = _page(name)
        q = CASES[name]
        h, lines, spacing = _question(name)
        first = _ask(page, h, lines, spacing)
        h2, lines2, spacing2 = _vary(part, page, q, h, lines, spacing)
        kept = _ask(page, h2, lines2, spacing2)
        fresh = _fresh(page, h2, lines2, spacing2)
        if fresh != first:
            moved.append(name)
        if kept != fresh:
            wrong.append(name)
    return wrong, moved


@pytest.mark.parametrize("part", PARTS)
def test_a_changed_question_gets_its_own_answer(part):
    wrong, moved = _wrong_answers(part)
    assert moved, "the control is empty: changing %s moved no answer" % part
    assert not wrong


@pytest.mark.parametrize("part", PARTS)
def test_a_key_that_forgets_a_part_is_caught(part, monkeypatch):
    """THE PLANTED ERROR: the same comparison with that part left out of the key must fail."""
    i = PARTS.index(part)
    monkeypatch.setattr(FH, "_box_question_key", lambda q: q[:i] + q[i + 1:])
    wrong, moved = _wrong_answers(part)
    assert moved and wrong
