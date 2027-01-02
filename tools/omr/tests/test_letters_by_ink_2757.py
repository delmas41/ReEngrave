"""ROADMAP 2.757 (switch `OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK`, default ON 2027-01-02): one printed letter is counted once, and whether a mark holds one
f or two is told by comparing its ink with the score's own f, ff, sf, p, pp (Sean 2026-12-31). Every case is the real ink of a printed mark and the
real letter boxes on it (`fixtures/letters_2757.npz`: cleaned page ink of both publishers, the models as means of the copier's clean copies)."""
import json
import pathlib
from types import SimpleNamespace

import numpy as np
import pytest

from tools.omr.staged import dynamic_mark as DM
from tools.omr.staged.adjudicators import text as T

Z = np.load(pathlib.Path(__file__).parent / "fixtures" / "letters_2757.npz")
META = json.loads(bytes(Z["meta"]).decode())


def _case(name):
    c = META["cases"][name]
    h, w = c["shape"]
    ink = np.unpackbits(Z["ink_" + name])[:h * w].reshape(h, w).astype(bool)
    models = {k.split("_", 2)[2]: Z[k].astype(np.float32) for k in Z.files if k.startswith("model_%s_" % c["publisher"])}
    staves = {(a, b): v for a, b, v in c["staves"]}
    return c, ink, staves, models, META["copies"][c["publisher"]]


def _told(name, models=None):
    c, ink, staves, mm, copies = _case(name)
    got = DM.letters_ink(ink, c["letters"], staves, mm if models is None else models(mm), copies, c["sizes"])
    return c, {k: got[k] for k in c["keys"] if k in got}


def _letters(got):
    return {(tuple(v["piece"]), v["slot"]) for v in got.values()}


@pytest.mark.parametrize("name,n", [
    ("bra_one_f_three_boxes", 1),       # Brahms p19 contrabassoon bar 364, "piu f": three boxes on one f
    ("lit_one_f_across_a_barline", 1),  # Litolff p6 horn: one f, boxed once each side of the barline
    ("lit_ff", 2), ("bra_ff", 2), ("lit_f", 1), ("bra_f", 1), ("lit_sf", 1), ("bra_pp", 2), ("bra_p", 1), ("lit_pp", 2)])
def test_printed_letters_are_counted_by_their_ink(name, n):
    c, got = _told(name)
    assert set(got) == set(c["keys"])
    assert not any(v["why"] for v in got.values())
    assert len(_letters(got)) == n
    assert {v["n"] for v in got.values()} == {n}


def test_control_with_one_model_only_nothing_is_answered():
    c, got = _told("bra_one_f_three_boxes", lambda m: {"f": m["f"]})
    assert got and all(v["slot"] is None and v["why"] == "no_two_models_to_tell_apart" for v in got.values())


@pytest.mark.parametrize("name,own,other", [("lit_ff", "ff", "f"), ("bra_ff", "ff", "f"), ("lit_f", "f", "ff"), ("bra_f", "f", "ff")])
def test_the_misfit_is_wide_on_both_sides(name, own, other):
    """Scored on what the model does not explain AND what the ink does not fill, so neither the bigger nor the smaller model is favoured."""
    _c, got = _told(name)
    lo = next(iter(got.values()))["leftover"]
    assert lo[other] - lo[own] > 3 * DM.MODEL_MARGIN


def test_ink_above_the_letters_is_not_counted_as_a_third_letter():
    """Litolff p3: a printed ff under a half note, with one box reaching up round the note (today's per-bar reading of it is fff). The note's ink
    stands over the letters, not beside them."""
    _c, got = _told("lit_ff_under_a_wide_box")
    assert len(_letters({k: v for k, v in got.items() if v["slot"] is not None})) == 2


@pytest.mark.parametrize("name", ["lit_ff_box_round_both_a", "lit_ff_box_round_both_b"])
def test_a_box_round_an_ff_and_a_box_on_its_second_f_stay_two(name):
    """Litolff p1 and p3: printed ff whose first f has no box of its own -- only a box round both. The first build of this rule read them f."""
    _c, got = _told(name)
    bars = {}
    for k, v in got.items():
        bars.setdefault(k.rsplit("/", 1)[0], []).append(v["slot"])
    assert any(len(s) > 1 for s in bars.values())
    assert all(len(set(s)) == 2 for s in bars.values() if len(s) > 1)       # counted bar by bar: each bar's boxes still say two


@pytest.mark.parametrize("name", ["lit_ff", "bra_ff"])
def test_a_mark_with_one_letter_more_than_any_model_is_not_answered(name):
    """The real-ink control for "never a count the ink does not hold": with no model of two letters, a printed ff is answered by nothing."""
    _c, got = _told(name, lambda m: {w: v for w, v in m.items() if w in ("f", "sf")})
    assert got and all(v["slot"] is None for v in got.values())


def _rows(c, got):
    rows = [SimpleNamespace(id=L["key"], value="dynamic" + L["letter"].upper(), subject=L["key"],
                            detail={"bbox_page_px": L["bbox"], "letter": L["letter"], "staff_spacing_px": L["sp"]})
            for L in c["letters"] if L["key"] in c["keys"]]
    ink_of = {k: (tuple(v["piece"]), v["slot"]) for k, v in got.items() if v["slot"] is not None}
    return rows, ink_of


def test_boxes_on_one_printed_f_make_one_group_and_without_the_ink_they_do_not():
    c, got = _told("bra_one_f_three_boxes")
    rows, ink_of = _rows(c, got)
    assert len({frozenset(r.id for r in g) for g in T._same_ink_groups(rows, ink_of).values()}) == 1
    assert len({frozenset(r.id for r in g) for g in T._same_ink_groups(rows).values()}) > 1      # the control: the box rules count two


def test_two_printed_letters_are_never_joined_by_their_ink():
    c, got = _told("lit_ff")
    rows, ink_of = _rows(c, got)
    groups = T._same_ink_groups(rows, ink_of)
    assert all(len({ink_of[r.id] for r in g}) == 1 for g in groups.values())
    assert len({ink_of[r.id] for r in rows}) == 2


def _halves(c, ink_of):
    """The two bars' marks of Litolff p6, each spelled "f" from its own boxes."""
    marks = []
    for cell in (4, 5):
        ls = [L for L in c["letters"] if L["key"] in c["keys"] and int(L["key"].split("/")[4]) == cell]
        m = {"text": "f", "x0": min(L["bbox"][0] for L in ls), "x1": max(L["bbox"][2] for L in ls), "detected_in_cell": cell,
             "letters": [L["key"] for L in ls], "_sp": ls[0]["sp"], "_sources": []}
        m["_ink"] = {ink_of[L["key"]] for L in ls} if ink_of else None
        marks.append(m)
    return marks


def test_one_f_a_barline_cuts_is_one_mark():
    c, got = _told("lit_one_f_across_a_barline")
    _rows_, ink_of = _rows(c, got)
    out = T._join_letter_halves(_halves(c, ink_of), two_letters=True)
    assert [m["text"] for m in out[0]] == ["f"] if isinstance(out, tuple) else [m["text"] for m in out] == ["f"]
    ctl = T._join_letter_halves(_halves(c, None), two_letters=True)                               # the control: by widths it reads ff
    assert [m["text"] for m in (ctl[0] if isinstance(ctl, tuple) else ctl)] == ["ff"]


def test_a_word_and_a_dynamic_are_divided_by_their_ink(monkeypatch):
    """Brahms p19: the reader's "mf" is the u of "piu" and an f. The word's right edge is still the word reader's box; which side each letter is on
    is its own printed piece."""
    from tools.omr.staged import page_words as PW
    c, ink, staves, _m, _n = _case("bra_piu_mf")
    monkeypatch.setattr(DM, "page_sizes", lambda *a: c["sizes"])
    pieces = DM.letter_piece_boxes(ink, c["letters"], staves)
    ox, oy = c["offset"]
    letters = [dict(key=L["key"], bbox=[L["bbox"][0] + ox, L["bbox"][1] + oy, L["bbox"][2] + ox, L["bbox"][3] + oy],
                    ink=[pieces[L["key"]][0] + ox, pieces[L["key"]][1] + oy, pieces[L["key"]][2] + ox, pieces[L["key"]][3] + oy]) for L in c["letters"]]
    mark = dict(kind="dynamic", spelling="mf", level="read", bbox=[2062.0, 4485.0, 2168.0, 4557.0],
                letters=["glyph/19/1/1/2/1", "glyph/19/1/1/2/13", "glyph/19/1/2/2/0"])
    piu = [dict(bbox=[1982.0, 4488.0, 2102.0, 4551.0], text="pi\u00f9")]
    monkeypatch.setenv(PW.ENV_GIVES_BACK, "1")
    monkeypatch.setenv(DM.LETTER_INK_SWITCH, "1")
    got = PW.the_words_letters([dict(mark)], letters, piu)
    assert [(r["spelling"], r["letters"]) for r in got if r["kind"] == "dynamic"] == [("f", ["glyph/19/1/1/2/1", "glyph/19/1/2/2/0"])]
    assert [r["letters"] for r in got if r["kind"] == "word"] == [["glyph/19/1/1/2/13"]]
    got = PW.the_words_letters([dict(mark)], [{k: v for k, v in L.items() if k != "ink"} for L in letters], piu)
    assert [r.get("spelling") for r in got if r["kind"] == "dynamic"] == ["mf"]                  # the control: no ink told, nothing is divided


@pytest.mark.parametrize("raw,on", [("", True), ("0", False), ("off", False), ("false", False), ("no", False), ("1", True), ("true", True), ("on", True)])
def test_the_switch_is_on_unless_an_off_word(monkeypatch, raw, on):
    monkeypatch.setenv(DM.LETTER_INK_SWITCH, raw)
    assert DM.letter_ink_enabled() is on
    monkeypatch.delenv(DM.LETTER_INK_SWITCH)
    assert DM.letter_ink_enabled() is True
