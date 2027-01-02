"""ROADMAP 2.757 round 2 (switch `OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK`): the ink count never makes a bar sure while a letter of that bar runs
into writing nobody read. Every row of the first half is a real row of the 2027-01-01 page read (`fixtures/letters_2757_r2.json`): the two losses (Brahms p19 bar 364,
"piu f" on the contrabassoon's and a violin's staff, the word unread) and one bar the count must still settle (Litolff p6 clarinet, a printed ff
under three boxes). The four places of the same bar with a word READ are the control that fails: then the word is accounted and the count stands."""
import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged import dynamic_mark as DM
from tools.omr.staged import record as R
from tools.omr.staged.adjudicators import text as T
from tools.omr.staged.record import Log, Q, READERS, Subject

FX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "letters_2757_r2.json").read_text())
LOSSES = ["bra_364_contrabassoon", "bra_364_violin"]


def _bar(name, monkeypatch, on, word=None):
    if on:
        monkeypatch.setenv(DM.LETTER_INK_SWITCH, "1")
    else:
        monkeypatch.delenv(DM.LETTER_INK_SWITCH, raising=False)
    case, log = FX[name], Log()
    for r in case["rows"]:
        if r["quantity"] == Q.DYNAMIC_LETTER_INK and not on:
            continue
        detail = dict(r["detail"])
        sub = Subject.from_key(r["subject"])
        if r["kind"] == "obs":
            log.observe(sub, r["quantity"], r["value"], reader=r["reader"], frame=r["frame"],
                        **({"score": r["score"]} if r["score"] is not None else {}), **detail)
        else:
            log.abstain(sub, r["quantity"], reader=r["reader"], frame=r["frame"], reason=r["reason"], **detail)
    cell = Subject.from_key(case["bar"])
    if word:
        g = R.glyph(cell.page, cell.system, cell.staff, cell.cell, 900)
        log.observe(g, Q.DIRECTION_WORD, word[0], reader=READERS.TESSERACT, frame="page", bbox_page_px=word[1], category="expression")
    log.freeze()
    adjudicate.run(log)
    return log.verdict(Q.DYNAMIC, cell)


@pytest.mark.parametrize("name", LOSSES)
def test_a_bar_with_a_word_nobody_read_stays_as_it_was(name, monkeypatch):
    off = _bar(name, monkeypatch, False)
    on = _bar(name, monkeypatch, True)
    assert off.value is None and on.value is None            # never the plain "p f" the page read wrote
    assert on.reason == off.reason
    assert on.detail["letter_ink_count_not_used"]["why"] == "a_letter_of_the_bar_runs_into_writing_nobody_read"


@pytest.mark.parametrize("name", LOSSES)
def test_control_without_the_never_the_count_writes_p_and_f(name, monkeypatch):
    """The loss itself: the same rows, the check for unread writing switched out."""
    monkeypatch.setattr(T, "_letters_running_into_unread_writing", lambda *a: [])
    assert _bar(name, monkeypatch, True).value == ["p", "f"]


def test_a_word_that_was_read_accounts_its_writing(monkeypatch):
    """The contrabassoon's bar with "piu" read (its box as the word reader's): the p is the word's, the f counted once from its ink."""
    word = ("pi\u00f9", [1988.0, 5185.0, 2102.0, 5300.0])
    assert _bar("bra_364_contrabassoon", monkeypatch, True, word).value == ["f"]
    assert _bar("bra_364_contrabassoon", monkeypatch, False, word).value != ["f"]      # by boxes the f counts twice


def test_a_printed_ff_standing_clear_is_still_counted_by_its_ink(monkeypatch):
    on = _bar("lit_clarinet_ff", monkeypatch, True)
    off = _bar("lit_clarinet_ff", monkeypatch, False)
    assert on.value == ["ff"]
    assert "letter_ink_count_not_used" not in on.detail
    assert off.value != ["ff"] or off.detail.get("words") != on.detail.get("words")


# ── one letter boxed twice (Sean 2027-01-01: "the same ink boxed twice is one letter, two separate letters stay two") ──
Z = np.load(pathlib.Path(__file__).parent / "fixtures" / "letters_boxed_twice_2757_r2.npz")
TWICE = json.loads(str(Z["meta"]))
ONE = ["bra364_contrabassoon_one_f", "bra364_violin_one_f", "litolff_sf_one_f_boxed_twice"]
TWO = ["litolff_ff_two_letters", "breitkopf_ff_two_letters", "litolff_whole_ff_boxed_twice", "litolff_ff_second_f_boxed_twice"]


def _joined(name, monkeypatch):
    meta, shape = TWICE[name], tuple(Z[name + "__shape"])
    ink = np.unpackbits(Z[name])[:shape[0] * shape[1]].reshape(shape).astype(np.uint8)
    monkeypatch.setattr(DM, "page_sizes", lambda *a: dict(meta["sizes"]))      # the whole page's own sizes: a crop has none
    return DM.one_letter_boxed_twice(ink, meta["letters"], {tuple(k): v for k, v in meta["staves"]})


@pytest.mark.parametrize("name", ONE)
def test_the_same_ink_boxed_twice_is_one_letter(name, monkeypatch):
    a, b = (L["key"] for L in TWICE[name]["letters"])
    assert _joined(name, monkeypatch) == {a: [b], b: [a]}


@pytest.mark.parametrize("name", TWO)
def test_never_two_letters(name, monkeypatch):
    assert _joined(name, monkeypatch) == {}


def test_control_without_the_width_of_the_whole_mark_an_ffs_second_f_would_be_joined(monkeypatch):
    monkeypatch.setattr(DM, "ONE_LETTER_INK_MAX_SPACES", 99.0)
    assert _joined("litolff_ff_second_f_boxed_twice", monkeypatch)


def test_the_join_alone_gives_one_f_with_no_score_model(monkeypatch):
    """Contrabassoon 364 with "piu" read and NO letter model row: only GATHER's same-ink finding on its two f boxes."""
    case = FX["bra_364_contrabassoon"]
    rows = [r for r in case["rows"] if r["quantity"] != Q.DYNAMIC_LETTER_INK]
    a, b = "glyph/19/1/4/2/6", "glyph/19/1/4/2/17"
    for me, other in ((a, b), (b, a)):
        rows.append({"kind": "abst", "subject": me, "quantity": Q.DYNAMIC_LETTER_INK, "reader": READERS.DYNAMIC_MARK, "frame": "page",
                     "reason": R.ABSTAIN.NO_READING, "detail": {"why": "no_two_models_to_tell_apart", "same_ink_as": [other]}})
    monkeypatch.setitem(FX, "bra_364_no_model", {"bar": case["bar"], "rows": rows})
    word = ("pi\u00f9", [1988.0, 5185.0, 2102.0, 5300.0])
    assert _bar("bra_364_no_model", monkeypatch, True, word).value == ["f"]
    assert _bar("bra_364_contrabassoon", monkeypatch, False, word).value != ["f"]
