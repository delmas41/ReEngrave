"""ROADMAP 2.602 round 2: the catalog near miss, no word outside the score's languages, no lone `a`, Basso/Bassi on the lowest staff.

Controls are REAL rows (the reader's own strings on Sean's truth pages): `c7esc.` / `CTES&C.` (Litolff p2 / p10, cresc.), `sempre pre`
(Litolff p8, a phrase -- not this rule's), `faster` (Litolff p6 bar 168, admitted from another language), `sempre A` (Litolff p8) and
`A PIZZ.` (Brahms p1): the `A` is a notehead. Each rule must leave three right words alone."""
import dataclasses
from types import SimpleNamespace

import pytest

from tools.omr.staged import word_admission as WA
from tools.omr.staged import word_near_miss as WN

SCOPE = ["German", "Italian", "Latin"]


# ---- A1: the near miss of a catalog word ----

def test_catalog_switch_is_off_by_default(monkeypatch):
    monkeypatch.delenv(WN.CATALOG_ENV, raising=False)
    assert not WN.catalog_near_miss_enabled()


@pytest.mark.parametrize("reading", ["c7esc.", "CTES&C.", "CTESC.", "Crese."])
def test_real_misreadings_of_cresc_reach_cresc(reading):
    assert WN.catalog_near_miss([reading], WN.catalog(SCOPE)) == ["cresc"]


def test_dimtn_reaches_dimin():
    assert WN.catalog_near_miss(["dimtn."], WN.catalog(SCOPE)) == ["dimin"]


def test_a_phrase_with_a_broken_short_token_stays_refused():
    # Litolff p8 `sempre pre`: `pre` is no connective and no dynamic -- the reading is not one word, so nothing is written
    assert WN.catalog_near_miss(["sempre pre"], WN.catalog(SCOPE)) == []


def test_close_to_nothing_stays_refused():
    for junk in ("faster", "Paolce", "y RES 4", "ptcz"):
        assert WN.catalog_near_miss([junk], WN.catalog(SCOPE)) == []


@pytest.mark.parametrize("word", ["cresc.", "espressivo", "dolce"])
def test_right_words_are_themselves(word):
    assert WN.catalog_near_miss([word], WN.catalog(SCOPE)) == [WN.fold(word)]


def test_two_close_words_stay_two():
    # `legro` (Mozart p0, the tail of `Allegro`) is as close to `legato` as to `legno`: both stay, neither is chosen
    assert len(WN.catalog_near_miss(["legro"], WN.catalog(SCOPE))) == 2


def test_four_letter_reach_is_marked_short():
    # `mine` (Litolff p8) reaches `fine`: four letters, so the adjudicator writes it only with a sibling staff's READ `fine` there
    ws = WN.catalog_near_miss(["mine"], WN.catalog(SCOPE))
    assert ws == ["fine"] and all(len(w) < WN.CATALOG_MIN_LETTERS for w in ws)


# ---- A2 / A3 / Basso: GATHER rules on READ words ----

def _d(text, staff=0, ci=0, category="expression", other=False, x=100):
    return SimpleNamespace(text=text, staff_index=staff, measure_index=0, x_page=x, category=category, other_language=other,
                           candidate_index=ci, terms=())


def _replace(obj, **kw):
    return SimpleNamespace(**{**vars(obj), **kw})


@pytest.fixture
def page(monkeypatch):
    monkeypatch.setattr(dataclasses, "replace", _replace)
    staves = [SimpleNamespace(staff_index=i, top_y=100 * i, system_index=0 if i < 3 else 1) for i in range(5)]
    page_dict = {"systems": [{"staves": [{"staff_index": i, "measures": [{"measure_index": 0, "bbox_page_px": [0, 0, 1000, 10]}]}
                                         for i in range(5)]}]}
    return SimpleNamespace(staves=staves), page_dict


def test_all_three_off_by_default(monkeypatch):
    for e in (WA.OTHER_LANGUAGE_ENV, WA.LONE_A_ENV, WA.BASSO_ENV):
        monkeypatch.delenv(e, raising=False)
    assert not WA.any_enabled()


def test_faster_is_refused_and_kept_as_a_reading(monkeypatch, page):
    monkeypatch.setenv(WA.OTHER_LANGUAGE_ENV, "1")
    pws, pd = page
    info = {"candidates": [SimpleNamespace(staff_index=0, measure_index=0)] * 4, "seen": {}}
    found, notes = WA.apply(pws, pd, [_d("faster", ci=0, other=True), _d("cresc.", ci=1), _d("dolce", ci=2), _d("a tempo", ci=3)], info)
    assert [d.text for d in found] == ["cresc.", "dolce", "a tempo"]
    assert info["seen"][0] == ["faster"] and notes[0] == {"refused_other_language": "faster"}


@pytest.mark.parametrize("read,written", [("sempre A", "sempre"), ("A PIZZ.", "PIZZ."), ("piu a", "piu")])
def test_lone_a_from_a_note_is_dropped(read, written):
    assert WA.drop_lone_a(read) == written


@pytest.mark.parametrize("read", ["a 2", "a 2.", "poco a poco cresc.", "a tempo", "A due", "a poco cresc.", "poco a p", "a r c o"])
def test_an_a_that_joins_stays(read):
    assert WA.drop_lone_a(read) == read


def test_basso_goes_to_the_lowest_staff_of_its_system(monkeypatch, page):
    monkeypatch.setenv(WA.BASSO_ENV, "1")
    pws, pd = page
    info = {"candidates": [SimpleNamespace(staff_index=1, measure_index=0), SimpleNamespace(staff_index=1, measure_index=0),
                           SimpleNamespace(staff_index=3, measure_index=0)], "seen": {}}
    found, notes = WA.apply(pws, pd, [_d("Basso", staff=1, ci=0, category="part"), _d("Vcl.", staff=1, ci=1, category="part"),
                                      _d("Bassi.", staff=3, ci=2, category="part")], info)
    assert [d.staff_index for d in found] == [2, 1, 4]          # Basso -> lowest of system 0; Vcl. stays; Bassi -> lowest of system 1
    assert info["candidates"][0].staff_index == 2 and notes[0]["moved_to_the_lowest_staff"] == [1, 2]


def test_basso_already_on_the_lowest_staff_stays(monkeypatch, page):
    monkeypatch.setenv(WA.BASSO_ENV, "1")
    pws, pd = page
    info = {"candidates": [SimpleNamespace(staff_index=4, measure_index=0)], "seen": {}}
    found, notes = WA.apply(pws, pd, [_d("Bassi.", staff=4, ci=0, category="part")], info)
    assert found[0].staff_index == 4 and not notes


def test_a_technique_or_tempo_near_miss_follows_todays_staff_below_rule():
    # Litolff p9 bar 254: `ptcz` -> `pizz` found under the violins belongs to the viola below (Sean 2026-10-08, the READ word's rule)
    from tools.omr.staged.adjudicators.text import _printed_above_its_staff_word
    assert _printed_above_its_staff_word("pizz") and _printed_above_its_staff_word("arco")
    assert not _printed_above_its_staff_word("cresc") and not _printed_above_its_staff_word("dolce")
