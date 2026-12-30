"""ROADMAP 2.722 -- the words are read off the untouched page (switch `OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE`, default OFF; `tools/omr/staged/page_words.py`,
`gather.gather_direction_words`, `gather.gather_page_word_fills`).

Controls are REAL page pixels with the readers' own readings of them (`data_page_words_2722.npz`, cut by
`benchmarks/words-from-scratch-2716-2026-12/scripts/build_2722/make_fixture.py`):
  sempre -- Litolff p7, first system, bars 217-218: `sempre piu` under eight staves; the reader spells it exactly on five, `senpre` under the Flute, and
            nothing of `sempre` under the staff above the last;
  ten    -- Litolff p8 bar 252: `ten.` over the Violins' fermata note, the note of the staff above touching its `e`;
  arco   -- Brahms p25 bar 478: `arco` standing on the lowest line of its own staff (Viola);
  pdolce -- Brahms p14, last staves: `p dolce` twice, each read as one box `pdolce`;
  piu    -- Brahms p4, bars 57-60: three `pesante` over their staves and an "a 2".
The readers themselves are not run here: their words are handed in. Each never has a test that fails without it."""
import json
import pathlib
from types import SimpleNamespace as NS

import numpy as np
import pytest

from tools.omr import direction_text as DT
from tools.omr.staged import gather as G
from tools.omr.staged import page_words as PW
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Q

DATA = pathlib.Path(__file__).with_name("data_page_words_2722.npz")


@pytest.fixture(scope="module")
def fx():
    z = np.load(DATA)
    out = {}
    for n, m in json.loads(bytes(z["meta"]).decode()).items():
        H, W = m["shape"]
        ink = np.unpackbits(z[n], count=H * W).reshape(H, W).astype(bool)
        out[n] = NS(gray=np.where(ink, 0, 255).astype(np.uint8), staves=[PW.Staff(s["i"], s["sys"], s["lines"], s["x0"]) for s in m["staves"]], V=m["V"], T=m["T"])
    return out


def _look(w, **kw):
    a = dict(mac=True, first=w.V, whole=w.T)
    a.update(kw)
    return PW.read_page(w.gray, w.gray, w.staves, 0, **a)


@pytest.fixture(scope="module")
def sempre(fx):
    lk = _look(fx["sempre"])
    cs = PW.copies([lk])
    return NS(look=lk, pats=PW.patterns(cs), printed=PW.printed_forms(cs))


def test_switch_is_off_unset_and_an_allow_list(monkeypatch):
    monkeypatch.delenv(PW.ENV, raising=False)
    assert not PW.enabled()
    for v in ("", "0", "false", "no", "off", "2"):
        monkeypatch.setenv(PW.ENV, v)
        assert not PW.enabled()
    for v in ("1", "true", "yes", "on", "ON"):
        monkeypatch.setenv(PW.ENV, v)
        assert PW.enabled()


# ── the rule ─────────────────────────────────────────────────────────────────

def test_an_exactly_spelled_word_is_sure_and_a_phrase_is_whole(sempre):
    ws = PW.written_words(sempre.look)
    assert sorted(PW.owner_of(w, sempre.look.staves)[0] for w in ws if w.words == ("sempre", "piu")) == [1, 2, 3, 5, 8]
    assert all(w.how in ("exact", "whole_page", "mixed") for w in ws)


def test_the_scores_own_sure_words_find_the_rest(sempre):
    got, _ = PW.guessed_words(sempre.look, sempre.pats, sempre.printed)
    assert sorted((PW.owner_of(w, sempre.look.staves)[0], w.text, w.how) for w in got) == [(0, "sempre", "misspelled"), (7, "sempre", "pattern")]


def test_a_misspelling_is_never_a_word_on_spelling_alone(sempre):
    no = [p for p in sempre.pats if p[0] != "sempre"]
    assert not [w for w in PW.guessed_words(sempre.look, no, sempre.printed)[0] if "sempre" in w.words]


def test_a_misspelling_over_other_ink_is_not_a_word(sempre, fx):
    """The same reading laid over the notes of the staff above: the pattern does not agree with that ink."""
    w = fx["sempre"]
    s = w.staves[4]
    lie = dict(t="senpre", b=[120, int(s.top), 366, int(s.top + 60)])
    lk = _look(w, first=list(w.V) + [lie])
    got = PW.guessed_words(lk, sempre.pats, sempre.printed)[0]
    assert not [g for g in got if PW.overlap(g.box, lie["b"]) > 0.2]


def test_never_part_of_a_longer_word(sempre):
    """The first letters of the printed `sempre`, as if they were the whole pattern of `arco`: another letter stands against every fit."""
    m = next(p[1] for p in sempre.pats if p[0] == "sempre")
    piece = [("arco", m[:, :int(m.shape[1] * 0.45)], 3)]
    got, refused = PW.guessed_words(sempre.look, piece, {})
    assert not got and "part_of_a_longer_word" in {q["why"] for q in refused}


def test_never_against_the_readers_own_spelling(sempre):
    m = next(p[1] for p in sempre.pats if p[0] == "sempre")
    lk = sempre.look
    box = next(q["b"] for q in lk.boxes if PW.fold(q["t"]) == "senpre")
    # the ink fits `sempre` at 0.64 only; ask the never itself at the look's own cut
    old, PW.FIT_MIN = PW.FIT_MIN, 0.60
    try:
        got, refused = PW.guessed_words(lk, [("pesante", m, 3)], {})
    finally:
        PW.FIT_MIN = old
    assert not [g for g in got if PW.overlap(g.box, box) > 0.3]
    assert any(q["why"] == "the_reader_spells_another_word" and PW.overlap(q["b"], box) > 0.3 for q in refused)


def test_two_copies_are_not_a_pattern(sempre):
    cs = [c for c in PW.copies([sempre.look]) if c[0] == "sempre"][:2]
    assert not PW.patterns(cs)


@pytest.mark.parametrize("text, word", [("cresc.", "cresc"), ("piùf", "piu"), ("a2.", "a2"), ("1.", "1"), ("brio.d", "brio"),
                                        ("senpre", None), ("tên", None), ("f", None), ("ff", None), ("a", None), ("108.", None)])
def test_exact_spelling(text, word):
    assert PW.exact(text) == word


# ── ink, not the reader's box ────────────────────────────────────────────────

def test_the_word_stands_where_its_own_ink_stands(sempre):
    """Move the reader's boxes half a space and widen them: the word's place, read from its letters, stays."""
    im, s = sempre.look.ink(), sempre.look.scale
    w = next(w for w in sempre.look.sure if w.words == ("sempre",) and w.reader == "apple")
    a = PW.letter_ink(im, s, w.box)
    b = PW.letter_ink(im, s, [w.box[0] - 6, w.box[1] - 6, w.box[2] + 6, w.box[3] + 6])
    assert a[1] == b[1] == "ink" and max(abs(p - q) for p, q in zip(a[0], b[0])) <= 2.5


def test_other_ink_in_the_words_box_is_not_the_words(sempre):
    """`sempre piu` under a slur or a stem claims its letters' pieces, not the box."""
    ws = [w for w in PW.written_words(sempre.look) if w.words == ("sempre", "piu")]
    assert any(w.letters for w in ws) and any(not w.letters for w in ws)
    for w in ws:
        assert all(l[0] >= w.box[0] - 8 and l[2] <= w.box[2] + 8 and l[3] - l[1] < 0.9 * (w.box[3] - w.box[1]) + 20 for l in w.letters)


def test_whose_word(fx):
    lk = _look(fx["piu"])
    got = {w.words[0]: PW.owner_of(w, lk.staves) for w in PW.written_words(lk)}
    assert got["a2"] == (5, "above")                       # a player mark is printed over its staff


@pytest.mark.parametrize("window, word, which", [("ten", "ten", 1), ("arco", "arco", 0)])
def test_a_word_on_its_own_staffs_line_is_that_staffs(fx, window, word, which):
    """`arco`: the staff's line runs through its letters, so it is not the staff's below. `ten.`: only the note that touches it meets the line; it is over the next staff."""
    lk = _look(fx[window])
    w = next(w for w in PW.written_words(lk) if w.words == (word,))
    assert PW.owner_of(w, lk.staves)[0] == lk.staves[which].index


def test_a_part_name_goes_with_the_bar_most_of_it_stands_in(fx):
    lk = _look(fx["piu"])
    lk.spans = {0: [(7, 0, 100), (8, 100, 400)]}
    at = lambda words: PW.bar_of(PW.Word(words, "", [60.0, 0.0, 260.0, 40.0], "exact", "apple"), lk, 0)
    assert at(("basso",)) == 8 and at(("cresc",)) == 7


def test_without_the_macs_reader_an_a_due_is_never_sure_alone(fx):
    lk = _look(fx["piu"], mac=False)
    assert not [w for w in lk.sure if w.words[0] in ("a2", "1")]


# ── the stage ────────────────────────────────────────────────────────────────

def _pws(w):
    staves = [NS(staff_index=s.index, system_index=s.system, line_ys=s.lines, x_start=s.x0, top_y=s.top, bottom_y=s.bottom, line_spacing_px=s.sp) for s in w.staves]
    return NS(page=NS(page_index=0, binary=w.gray, rgb=np.repeat(w.gray[:, :, None], 3, 2)), staves=staves)


def _gather(monkeypatch, w):
    monkeypatch.setenv(PW.ENV, "1")
    monkeypatch.setattr(PW, "readers_available", lambda: ["apple", "tesseract"])
    monkeypatch.setattr(PW, "apple_tool", lambda: "handed in")
    monkeypatch.setattr(PW, "tesseract_tool", lambda: "handed in")
    monkeypatch.setattr(PW, "_read", lambda _g, _p, _s, reader: w.V if reader == "apple" else w.T)

    def old(*_a, **_k):
        raise AssertionError("the wiped-page reader ran beside the new one")
    monkeypatch.setattr(DT, "find_candidates", old)
    monkeypatch.setattr(DT, "read_directions", old)
    monkeypatch.setattr(DT, "_measure_spans", lambda sd: [(0, 0, w.gray.shape[1])])
    monkeypatch.setattr(DT, "_staff_dicts", lambda pd: {s.index: {} for s in w.staves})
    log, pws = Log(), _pws(w)
    local = {s.index: (0, n) for n, s in enumerate(w.staves)}
    G.gather_direction_words(log, pws, [], local, {})
    return log, pws


def test_on_the_page_is_read_untouched_and_the_old_reader_does_not_run(monkeypatch, fx):
    log, _ = _gather(monkeypatch, fx["sempre"])
    rows = [r for r in log.all_rows() if r.quantity == Q.DIRECTION_WORD and getattr(r, "value", None)]
    assert sum(r.value.lower().startswith("sempre pi") for r in rows) == 5
    # the misspelling is on the record as refused, under a key the near-spelling rules do not read
    refused = [a for a in log.all_rows() if a.quantity == Q.DIRECTION_WORD and not getattr(a, "value", None) and (a.detail or {}).get("page_readings")]
    assert ["senpre"] in [a.detail["page_readings"] for a in refused] and not any((a.detail or {}).get("readings") for a in refused)


def test_the_fills_are_guessed_and_claim_nothing(monkeypatch, fx):
    log, pws = _gather(monkeypatch, fx["sempre"])
    st = PW.State([pws.page_words_look])
    assert G.gather_page_word_fills(log, st, None) == 2
    rows = [r for r in log.all_rows() if r.quantity == Q.LETTER_MOLD_FILL and getattr(r, "value", None)]
    # `senpre piu` under the Flute is ONE phrase, guessed whole; its sure `piu` is not also written plain
    assert sorted(PW.fold(r.value) for r in rows) == ["sempre", "semprepiu"] and all(r.detail["standing"] == "GUESSED" and r.detail["kind"] == "word" for r in rows)
    assert {r.quantity for r in log.all_rows()} == {Q.DIRECTION_WORD, Q.LETTER_MOLD_FILL}      # no claim row


def test_a_held_word_is_written_as_it_is_where_the_phrase_does_not_come_together(monkeypatch, fx):
    log, pws = _gather(monkeypatch, fx["sempre"])
    assert [w.words for w, _f in pws.page_words_look.held] == [("piu",)]
    monkeypatch.setattr(PW, "patterns", lambda _c: [])
    assert {w.words[0] for w in pws.page_words_look.alone} == {"sempre"}
    pws.page_words_look.alone = []
    seen = {r.id for r in log.all_rows()}
    assert G.gather_page_word_fills(log, PW.State([pws.page_words_look]), None) == 0
    new = [r for r in log.all_rows() if r.id not in seen]
    assert [(r.quantity, PW.fold(r.value)) for r in new] == [(Q.DIRECTION_WORD, "piu")]


def test_unset_the_fills_file_nothing(monkeypatch, sempre):
    monkeypatch.delenv(PW.ENV, raising=False)
    log = Log()
    assert G.gather_page_word_fills(log, PW.State([sempre.look]), None) == 0 and not list(log.all_rows())


def test_a_dynamic_read_in_one_box_with_a_word_keeps_its_own_ink(fx, sempre):
    glued = {w["t"]: w["b"] for n in ("pdolce", "sempre") for w in fx[n].V if PW.fold(w["t"]) in ("pdolce", "piup")}
    assert len(glued) == 3
    looks = (_look(fx["pdolce"]), sempre.look)
    for t, b in glued.items():
        lk = looks[0] if PW.fold(t) == "pdolce" else looks[1]
        (w,) = [w for w in PW.written_words(lk) for bb in [w.box] if min(bb[2], b[2]) - max(bb[0], b[0]) > 0 and min(bb[3], b[3]) - max(bb[1], b[1]) > 30]
        dyn = (b[0], w.box[0]) if PW.fold(t) == "pdolce" else (w.box[2], b[2])
        assert dyn[1] - dyn[0] > 1.3 * lk.staves[0].sp, (t, b, w.box)             # the p stands outside the word's place
        assert w.text in ("dolce", "più", "sempre più")


def test_a_word_known_by_its_shape_is_text_before_the_dynamics_are_read(sempre):
    """`sempre` is misspelled under the Flute and the Violas: its p is no dynamic (`dynamic_mark.file_page` reads `word_there`)."""
    got = PW.words_there(sempre.look)
    assert sorted((PW.owner_of(w, sempre.look.staves)[0], w.words[0]) for w in got) == [(0, "sempre"), (7, "sempre")]
    assert PW.words_there(NS(**{**vars(sempre.look), "own_copies": []})) == []                 # no pattern, nothing said


def test_a_guessed_dynamic_beside_its_word_is_not_written_twice(monkeypatch):
    """Litolff p1 bar 18, Clarinets: `p cresc.`, the p a blue guess of its own ink: with the switch on the word stands beside it, no second, plain p."""
    from tools.omr.tests.test_staged_word_dynamic_marking import _run_with
    markings = [{"text": "p cresc.", "word": "cresc.", "dynamics": ["p"], "word_first": False, "absorbs_dynamics": ["p"], "reason": "beside_it"}]
    guess = json.dumps({"text": "p", "guess": {"rule": "x"}})
    for on, want in (("1", [(10.0, "dynamics_guess"), (40.0, "words")]), ("", [(10.0, "dynamics_guess"), (40.0, "marking")])):
        monkeypatch.setenv(PW.ENV, on)
        _SX, cell = _run_with([(10.0, "dynamics_guess", guess), (40.0, "words", "cresc.")], markings)
        assert [(x, k) for x, k, _t in cell.directions] == want


def test_a_letter_inside_a_known_word_is_the_words_and_the_f_beside_it_is_not():
    """Brahms p4 bar 63 (`più f`) and p25 bar 480 (`poco a poco`): one word letter nobody could name sent the whole bar back to the letter boxes."""
    texts = [dict(text="più", bbox=[2519, 1412, 2639, 1477]), dict(text=None, bbox=[0, 0, 100, 100])]
    f = dict(kind="dynamic", letters=["f"], bbox=[2645, 1407, 2711, 1476], level="read")
    odd = dict(kind="silent", letters=["u"], bbox=[2590, 1430, 2625, 1470], level="refused", why="no_f_or_p_stroke_in_it")
    out = PW.the_words_letters([f, odd], [dict(key="p", bbox=[2517, 1428, 2560, 1479]), dict(key="q", bbox=[10, 10, 50, 50])], texts)
    assert out[0] == f
    assert [(r["kind"], r["letters"]) for r in out[1:]] == [("word", ["u"]), ("word", ["p"])]             # an unread text (no word known there) covers nothing


def test_sempre_after_a_marking_is_its_own_word():
    w = lambda t, x: PW.Word((PW.fold(t),), t, [x, 100.0, x + 200.0, 160.0], "exact", "apple")
    assert [p.text for p in PW.phrases([w("dolce", 0.0), w("sempre", 230.0)], [], 27.0)] == ["dolce", "sempre"]
    assert [p.text for p in PW.phrases([w("sempre", 0.0), w("più", 230.0)], [], 27.0)] == ["sempre più"]


def test_sempre_after_a_marking_stands_in_that_markings_bar():
    """Brahms p14 bars 273-274: `p dolce sempre`, the barline between the two words. One instruction, begun in 273."""
    w = lambda t, x: PW.Word((PW.fold(t),), t, [x, 100.0, x + 100.0, 160.0], "exact", "apple")
    look = NS(staves=[NS(sp=27.0)], spans={0: [(273, 0, 115), (274, 115, 600)]})
    dolce, sempre = PW.phrases([w("dolce", 0.0), w("sempre", 130.0)], [], 27.0)
    assert [PW.bar_of(p, look, 0) for p in (dolce, sempre)] == [273, 273]
    assert PW.bar_of(PW.phrases([w("sempre", 130.0)], [], 27.0)[0], look, 0) == 274          # alone it stands where it is printed


def _bar_with(directions, box, monkeypatch, on=True):
    from tools.omr.staged import export as SX
    monkeypatch.setenv(PW.ENV, "1" if on else "")
    cell = SX.Cell(0, 0, 0, 0)
    cell.directions = list(directions)
    rec = NS(verdict=lambda q, s: {"detail": {"guessed_words": [{"box": box}]}} if q == SX.Q.DIRECTION else {})
    SX._place_markings(rec, {"a": NS(page=0, system=0, staff=0, n_measures=1, cells={0: cell})})
    return cell.directions


def test_a_guessed_piu_is_written_with_the_dynamic_after_it(monkeypatch):
    """page-facts: `più f` is ONE dynamic (Brahms p4 bar 63, Bassoons and Violin II)."""
    import json
    import xml.etree.ElementTree as ET
    from tools.omr.staged import bar_truth as BT, export as SX
    g = lambda t: json.dumps({"text": t, "guess": {"rule": "letter_mold_word"}})
    box = [100.0, 10.0, 230.0, 70.0]
    got = _bar_with([(100.0, "words_guess", g("più")), (240.0, "dynamics", "f")], box, monkeypatch)
    assert len(got) == 1
    el = ET.fromstring(SX._direction_xml(got[0][1], got[0][2], ""))
    assert BT.modifier_dynamic(el) == ("piu", "f") and el.find("direction-type/words").get("color") == SX.GUESS_COLOR
    over = _bar_with([(100.0, "words_guess", g("più")), (120.0, "words", "unis."), (240.0, "dynamics", "p")], box, monkeypatch)       # Brahms p14 bar 281: `unis.` over the staff
    assert [k for _x, k, _t in over] == ["words_guess", "words"] and json.loads(over[0][2])["dynamics"] == ["p"]
    for other in ([(100.0, "words_guess", g("dolce")), (240.0, "dynamics", "f")], [(100.0, "words_guess", g("più")), (400.0, "dynamics", "f")],
                  [(50.0, "dynamics", "f"), (100.0, "words_guess", g("più"))]):
        assert _bar_with(other, box, monkeypatch) == other
    two = [(100.0, "words_guess", g("più")), (240.0, "dynamics", "f")]
    assert _bar_with(two, box, monkeypatch, on=False) == two


def test_a_word_known_while_its_page_was_read_is_never_dropped(monkeypatch, fx):
    log, pws = _gather(monkeypatch, fx["sempre"])
    monkeypatch.setattr(PW, "patterns", lambda _c: [])
    assert G.gather_page_word_fills(log, PW.State([pws.page_words_look]), None) == 2


def test_a_misspelled_box_where_another_staffs_word_is_found_by_its_ink_is_that_word():
    """The measured echoes of Brahms p14 bar 281 on the Violas' printed `più p`, read `pirep`."""
    e = lambda box, score, staff="staff/14/1/9": dict(staff=staff, box=box, score=score, cell=8)
    dim, piu = ("dim.", [e([5261, 6620, 5408, 6672], 0.657)]), ("piu", [e([5251, 6619, 5376, 6685], 0.948)])
    line = [5238, 6615, 5443, 6697]
    assert PW.word_found_again([dim, piu, ("unis.", None)], "staff/14/1/9", line) == ("piu", [5251, 6619, 5376, 6685], 8)
    assert PW.word_found_again([dim], "staff/14/1/9", line) is None                                    # never below the bar for writing a word
    assert PW.word_found_again([piu], "staff/14/1/8", line) is None
    assert PW.word_found_again([piu], "staff/14/1/9", [4700, 6615, 5443, 6697]) is None               # a longer line of type is not that one word
    semp = ("sempre più", [e([3036, 2707, 3435, 2772], 0.803, "staff/7/0/7")])                         # Litolff p7, the Violas: `sempre` found, `più p` read `pruy`
    assert PW.word_found_again([semp], "staff/7/0/7", [3302, 2701, 3508, 2781])[0] == "sempre più"


# ── a word's ink is its letters: the note's dot beside it is not the word's ──
# `data_word_dots_2722.npz`: windows of the saved page pictures (as the reader sees them), each with one small mark named by eye: `a2_dot` is Brahms p4
# Clarinet bar 75, a staccato dot under `a 2`; the `stop_` windows are words with their own full stop, both publishers.

DOTS = pathlib.Path(__file__).with_name("data_word_dots_2722.npz")
_META = json.loads(bytes(np.load(DOTS)["meta"]).decode())


def _has(name):
    """(the mark lies in the word's place, the word's place, the mark)."""
    m = _META[name]
    box, by, letters = PW.letter_ink(np.load(DOTS)[name], m["scale"], m["box"], m["text"])
    assert by == "ink"
    x, y = (m["mark"][0] + m["mark"][2]) / 2, (m["mark"][1] + m["mark"][3]) / 2
    return any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for b in (letters or [box])), box, m


@pytest.mark.parametrize("name", ["a2_dot", "under_pizz", "under_cresc_lit", "over_cresc", "after_dim"])
def test_a_notes_dot_by_the_word_is_not_the_words(name):
    has, box, m = _has(name)
    assert not has
    assert box[2] - box[0] > 0.8 * (m["box"][2] - m["box"][0])      # and the letters all stay


@pytest.mark.parametrize("name", sorted(n for n in _META if n.startswith("stop_")))
def test_a_words_own_full_stop_stays(name):
    has, box, m = _has(name)
    assert has and abs(box[2] - m["mark"][2]) <= 3                   # the full stop is the last ink of the word


def test_the_dot_of_an_i_stays():
    """`pizz.` and `dim.`: the word's place still begins at the dot of its i, over the short letters."""
    for name in ("stop_bra_pizz", "stop_bra_dim", "stop_lit_dimin"):
        m = _META[name]
        im, s = np.load(DOTS)[name], m["scale"]
        assert PW.letter_ink(im, s, m["box"], m["text"]) == PW.letter_ink(im, s, m["box"], "")


@pytest.mark.parametrize("name", ["bit_p", "bit_a"])
def test_a_broken_bit_of_a_letter_stays(name):
    """The foot broken off the p of `pizz.` (Litolff p8) and the left half broken off the a of `a 2` (Brahms p16) are the word's."""
    assert _has(name)[0]
