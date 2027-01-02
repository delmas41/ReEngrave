"""ROADMAP 2.756 -- the five rules for the words reader (Probe EL 2.755), each behind its own switch, all default OFF.

Controls are REAL page pixels and real rows of the cases the probe names (`data_words_rules_2756.npz`, cut by
`benchmarks/words-reader-2755-2026-12/scripts/make_fixture.py`; the rows below are copied from the saved records):
  barline -- Brahms p1, system 0: the barline between two staves, where a "1." was laid on it;
  pizz    -- Brahms p25: `pizz.` over a staccato dot; cresc -- Litolff p8, a `cresc.` whose letters all stay;
  a2      -- Brahms p19: an `a 2` known only from the clean copies of page 4;
  espr    -- Brahms p8 Clarinet 148: the `p` of `p espr.`;
  piu f   -- Brahms p19: the `ù` of `più` and the `f` read as one `mf`."""
import json
import pathlib
from types import SimpleNamespace as NS

import numpy as np
import pytest

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged import gather as G
from tools.omr.staged import note_mark_ink as NM
from tools.omr.staged import page_words as PW
from tools.omr.staged import record as R
from tools.omr.staged.record import ABSTAIN, Log, Q, READERS

DATA = pathlib.Path(__file__).with_name("data_words_rules_2756.npz")
ALL = (PW.ENV_BARLINE, PW.ENV_EARLIER, PW.ENV_FEET, PW.ENV_NO_DYNAMIC, PW.ENV_GIVES_BACK)


@pytest.fixture(scope="module")
def fx():
    z = np.load(DATA)
    return z, json.loads(bytes(z["meta"]).decode())


@pytest.fixture(autouse=True)
def unset(monkeypatch):
    for e in ALL:
        monkeypatch.setenv(e, "0")      # ON by default since 2027-01-01: each test turns on what it tests


def test_five_switches_are_on_unset_and_deny_lists(monkeypatch):
    preds = (PW.barline_ink_enabled, PW.earlier_pages_enabled, PW.feet_enabled, PW.no_dynamic_enabled, PW.gives_back_enabled)
    for env, on in zip(ALL, preds):
        monkeypatch.delenv(env, raising=False)
        assert on()
        for v in ("0", "false", "no", "off", "OFF"):
            monkeypatch.setenv(env, v)
            assert not on()
        for v in ("", "1", "true", "yes", "on"):
            monkeypatch.setenv(env, v)
            assert on()


# ── rule 1: a word is never placed on ink a barline owns ─────────────────────

def _barline_log(m):
    log = Log()
    for o, kind, box, slope, intercept in m["strokes"]:
        log.observe(R.page(0), Q.PAGE_STROKE, kind, reader=READERS.CV_PAGE_STROKES, frame=G.FRAME_PAGE, ordinal=o, stroke_box=box,
                    **({"slope": slope, "intercept": intercept, "system": 0} if slope is not None else {}))
    for i, c in enumerate(m["claims"]):
        log.observe(R.staff(0, 0, i), Q.CLAIMED_AREA, c, reader=READERS.CV_CLAIMED_REGISTER, frame="cell:0", owner="barline", unit="area", standing="READ")
    return log


def _held(fx, monkeypatch, on):
    z, meta = fx
    m = meta["barline"]
    H, W = m["shape"]
    ink = np.unpackbits(z["barline"], count=H * W).reshape(H, W).astype(bool)
    monkeypatch.setenv(PW.ENV_BARLINE, "1" if on else "0")
    return ink, G._lm_held(_barline_log(m), 0, ink, np.where(ink, 0, 255).astype(np.uint8), {}, {}), m


def test_the_barline_between_two_staves_is_held(fx, monkeypatch):
    ink, off, m = _held(fx, monkeypatch, False)
    _i, on, _m = _held(fx, monkeypatch, True)
    x0, y0, x1, y1 = m["false_one"]
    box = (slice(y0, y1), slice(x0, x1))
    total = ink[box].sum()
    # a fill needs three quarters of its ink free: today the "1." has it, with the barline held it does not
    assert (ink[box] & ~off[box]).sum() / total >= 0.75
    assert (ink[box] & ~on[box]).sum() / total < 0.75


def test_CONTROL_only_the_barline_column_is_held_not_the_ink_beside_it(fx, monkeypatch):
    ink, off, m = _held(fx, monkeypatch, False)
    _i, on, _m = _held(fx, monkeypatch, True)
    cols = np.nonzero((on & ~off).any(axis=0))[0]
    assert cols.size and cols.max() - cols.min() < 40
    assert (ink & ~on).sum() > 0.5 * ink.sum()


# ── rule 2: a word printed clearly three times is known on later pages; `a 2` is a word ──

def _a2(fx):
    import cv2
    z, meta = fx
    m = meta["a2"]
    png = cv2.imencode(".png", 255 - z["a2_page"])[1].tobytes()
    lk = PW.PageLook(page=19, png=png, scale=m["scale"], staves=[PW.Staff(s["i"], s["sys"], s["lines"], s["x0"]) for s in m["staves"]], boxes=[], sure=[], mac=True)
    before = NS(own_copies=[(k, z["copy%d" % i], t) for i, (k, t) in enumerate(m["copies"])])
    return lk, before, m["want"]


def _has_a2(words, want):
    return any(w.text == "a 2" and PW.overlap(w.box, want) > 0.6 for w in words)


def test_an_a_2_is_known_from_an_earlier_pages_copies(fx, monkeypatch):
    lk, before, want = _a2(fx)
    monkeypatch.setenv(PW.ENV_EARLIER, "1")
    assert _has_a2(PW.words_there(lk, [before]), want)


def test_CONTROL_without_earlier_pages_or_without_the_switch_a_2_is_not_told(fx, monkeypatch):
    lk, before, want = _a2(fx)
    monkeypatch.setenv(PW.ENV_EARLIER, "1")
    assert not _has_a2(PW.words_there(lk, []), want)
    monkeypatch.setenv(PW.ENV_EARLIER, "0")
    lk, before, want = _a2(fx)
    assert not _has_a2(PW.words_there(lk, [before]), want)


def test_CONTROL_two_copies_are_not_three(fx, monkeypatch):
    lk, before, want = _a2(fx)
    monkeypatch.setenv(PW.ENV_EARLIER, "1")
    two = [c for c in before.own_copies if c[0] == "a2"][:2]
    assert not _has_a2(PW.words_there(lk, [NS(own_copies=two)]), want)


# ── rule 3: a word claims its letters' ink, never a mark under their feet ───

def _word(fx, name):
    z, meta = fx
    m = meta[name]
    im = z[name]
    return NS(ink=lambda: im, scale=m["scale"]), {int(k): v for k, v in m["strokes"].items()}, m


def test_the_staccato_under_pizz_is_given_back(fx):
    lk, strokes, _m = _word(fx, "pizz")
    under = PW.strokes_under_the_feet(lk, strokes)
    assert under
    for i in under:
        x0, y0, x1, y1 = strokes[i]
        assert max(x1 - x0, y1 - y0) < 20          # a dot, never a letter


def test_CONTROL_every_letter_of_cresc_stays(fx):
    lk, strokes, _m = _word(fx, "cresc")
    assert PW.strokes_under_the_feet(lk, strokes) == []


def test_CONTROL_a_full_stop_stands_on_the_line_and_stays():
    letters = [[0, 0, 10, 20], [12, 6, 20, 20], [22, 6, 30, 20]]
    assert PW.under_the_feet([*letters, [32, 16, 36, 20]]) == []
    assert PW.under_the_feet([*letters, [14, 24, 18, 28]]) == [3]


def test_a_shape_known_words_letters_are_a_words_ink_to_the_note_mark_reader():
    log = Log()
    log.abstain(R.glyph(0, 0, 0, 0, 90001), Q.DIRECTION_WORD, reader=READERS.PAGE_WORDS, frame="page", reason=ABSTAIN.NO_READING, word_there="pizz.",
                letter_pieces=[[10.0, 10.0, 20.0, 30.0], [22.0, 10.0, 30.0, 30.0]])
    areas = NM.inputs_from_log(log, 0)["areas"]
    assert [(a["kind"], a["box"]) for a in areas] == [("word", [10.0, 10.0, 30.0, 30.0])]


# ── rule 4: a letter of a known word is never spelled as a dynamic ──────────
# Brahms p8 Clarinet 148 (`p espr.`): the real rows of that bar

P_ESPR = [  # (glyph, letter, box, (ink left, ink right))
    (1, "f", [5256.275, 1330.65, 5301.1, 1382.075], (False, True)),
    (2, "p", [5366.0, 1363.1, 5411.925, 1415.075], (True, True)),
    (5, "p", [5256.55, 1331.2, 5305.5, 1382.35], (False, True)),
    (6, "f", [5263.15, 1330.65, 5313.75, 1373.275], (False, True)),
    (8, "p", [5259.85, 1330.65, 5314.025, 1372.45], (False, True)),
    (12, "m", [5311.55, 1361.175, 5373.425, 1397.475], (False, True)),
]


INK_HEIGHT = {1: 1.927, 2: 1.927, 5: 1.927, 6: 1.636, 8: 1.6, 12: 1.345}


def _espr_bar():
    log = Log()
    for gi, letter, box, (left, right) in P_ESPR:
        g = R.glyph(8, 0, 2, 12, gi)
        log.observe(g, Q.DYNAMIC_LETTER, "dynamic" + letter.upper(), reader=READERS.DETECTOR, frame=G.FRAME_PAGE, score=0.8, letter=letter, cell_frame="cell:12",
                    bbox_page_px=list(box), x_center_page=(box[0] + box[2]) / 2.0, y_center_page=(box[1] + box[3]) / 2.0, staff_bottom_line_page=1318.0,
                    staff_spacing_px=27.5, band_offset_spaces=1.4, in_hairpin_band=True, ink_height_spaces=INK_HEIGHT[gi])
        log.observe(g, Q.DYNAMIC_LETTER_NEIGHBOURS, {"left": left, "right": right, "left_spaces": None, "right_spaces": None},
                    reader=READERS.CV_LETTER_NEIGHBOURS, frame=G.FRAME_PAGE)
    # the word known by its shape: no direction-word row, only the `word_there` refusal
    log.abstain(R.glyph(8, 0, 2, 12, 90500), Q.DIRECTION_WORD, reader=READERS.PAGE_WORDS, frame=G.FRAME_PAGE, reason=ABSTAIN.NO_READING, word_there="espr.",
                bbox_page_px=[5312.4, 1361.5, 5454.6, 1415.2])
    for box, keys in (([5366.0, 1363.0, 5413.0, 1415.0], [2]), ([5311.55, 1361.175, 5373.425, 1397.475], [12])):
        log.observe(R.system(8, 0), Q.DYNAMIC_PAGE_READ, "", reader=READERS.DYNAMIC_MARK, frame="page", kind="word", level="refused",
                    why="a_letter_of_a_word_the_word_reader_read", bbox_page_px=box, letters=["glyph/8/0/2/12/%d" % k for k in keys])
    adjudicate.run(log)
    return log.verdict(Q.DYNAMIC, R.cell(8, 0, 2, 12))


def test_the_p_of_p_espr_is_the_words_not_the_bars_dynamic(monkeypatch):
    monkeypatch.setenv(PW.ENV_NO_DYNAMIC, "1")
    v = _espr_bar()
    assert v.value == ["p"]


def test_CONTROL_without_the_switch_that_bar_does_not_spell_p():
    v = _espr_bar()
    assert v.value != ["p"]


# ── rule 5: a dynamic that starts inside a word gives the word its letters back ──
# Brahms p19: the reader's own mark (`mf`) and letter boxes, and `più` where the word reader knows it

MF = dict(kind="dynamic", spelling="mf", level="read", bbox=[2062.0, 4485.0, 2168.0, 4557.0],
          letters=["glyph/19/1/1/2/1", "glyph/19/1/1/2/13", "glyph/19/1/2/2/0"])
LETTERS = [dict(key="glyph/19/1/1/2/1", bbox=[2101.35, 4484.43, 2167.84, 4556.37]), dict(key="glyph/19/1/1/2/13", bbox=[2059.66, 4491.25, 2101.62, 4536.75]),
           dict(key="glyph/19/1/2/2/0", bbox=[2101.04, 4484.87, 2167.37, 4556.47])]
PIU = [dict(bbox=[1982.0, 4488.0, 2102.0, 4551.0], text="più")]


def test_the_m_that_was_the_u_of_piu_goes_back_to_the_word(monkeypatch):
    monkeypatch.setenv(PW.ENV_GIVES_BACK, "1")
    monkeypatch.delenv("OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK", raising=False)   # 2.756's box division; the ink's is test_letters_by_ink_2757
    got = PW.the_words_letters([dict(MF)], LETTERS, PIU)
    dyn = [r for r in got if r["kind"] == "dynamic"]
    assert [(r["spelling"], r["letters"]) for r in dyn] == [("f", ["glyph/19/1/1/2/1", "glyph/19/1/2/2/0"])]
    assert dyn[0]["bbox"][0] >= PIU[0]["bbox"][2]
    assert [r["letters"] for r in got if r["kind"] == "word"] == [["glyph/19/1/1/2/13"]]


def test_CONTROL_without_the_switch_mf_stays():
    assert [r.get("spelling") for r in PW.the_words_letters([dict(MF)], LETTERS, PIU) if r["kind"] == "dynamic"] == ["mf"]


def test_CONTROL_a_dynamic_standing_outside_the_word_is_untouched(monkeypatch):
    monkeypatch.setenv(PW.ENV_GIVES_BACK, "1")
    before = [dict(bbox=[1700.0, 4488.0, 2040.0, 4551.0], text="cresc.")]        # ends left of where the mark starts
    assert [r.get("spelling") for r in PW.the_words_letters([dict(MF)], LETTERS, before) if r["kind"] == "dynamic"] == ["mf"]
