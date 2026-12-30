"""ROADMAP 2.710 -- letter molds fill (switch `OMR_LETTER_MOLDS_FILL`, ON since landing run 16; `tools/omr/staged/letter_molds.py`, `gather.gather_letter_mold_page`
/ `gather_letter_mold_fills`, `adjudicators/text._letter_mold_words`).

Controls built from REAL page pixels (CLAUDE.md rule 7): Litolff imslp575951 (full size), the 12-26 night pages, cut to five windows with the page's
own held ink and reading places, and molds built from this score's own clean copies (`data_letter_molds_2710.npz`, made by the lane's
`make_fixture.py`):
  sf    -- p9 Flute bar 283: the "sf" Sean's truth names, which the readers wrote nothing for (lost -> read right);
  cresc -- p1 Violin I bar 34: the "cresc." Sean's truth names, lost (read right);
  vcl   -- p5 the "Vcl." printed between two staves (a part name: never written as a word, page fact 2026-12-19);
  head  -- p3 system 0 staff 1 bar 13: a head with its stem, which an earlier build read as a "p" before the detector's note boxes held their ink;
  round 3's windows (`data_letter_molds_2710_r3.npz`) are named in the `r3` fixture;
  ffpart -- p3 Clarinet bar 94: a printed ff whose first f alone fits the f mold (a piece of a larger mark).
Each rule and each never has a test that fails without it.
"""
import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import gather as G
from tools.omr.staged import letter_molds as LM
from tools.omr.staged.record import Log, Q, Subject

DATA = pathlib.Path(__file__).with_name("data_letter_molds_2710.npz")


@pytest.fixture(scope="module")
def fx():
    z = np.load(DATA)
    meta = json.loads(bytes(z["meta"]).decode())
    molds = {k: z["mold_" + k.replace(":", "_")].astype(np.float32) for k in meta["molds"]}
    return z, meta, molds


def _win(fx, name):
    z, meta, _m = fx
    w = meta["windows"][name]
    H, W = w["shape"]
    un = lambda a: np.unpackbits(a, count=H * W).reshape(H, W).astype(bool)
    staves = {tuple(int(t) for t in k.split("/")): v for k, v in w["staves"].items()}
    cells = {tuple(int(t) for t in k.split("/")): v for k, v in w["cells"].items()}
    wib = {tuple(int(t) for t in k.split("/")): v for k, v in w["words_in_bar"].items()}
    dib = {tuple(int(t) for t in k.split("/")): v for k, v in w["dynamics_in_bar"].items()}
    return dict(ink=un(z["w_%s_ink" % name]), held=un(z["w_%s_held" % name]), read=un(z["w_%s_read" % name]), staves=staves, cells=cells,
                wib=wib, dib=dib, meta=w)


def _fills(fx, w, *, held=None, read=None, molds=None, u0=LM.FREE_SHARE_MIN):
    return LM.page_fills(w["ink"], w["held"] if held is None else held, w["read"] if read is None else read, w["staves"], w["cells"],
                         fx[2] if molds is None else molds, u0=u0)


def _at(fills, box, kind=None):
    def ov(b):
        return min(b[2], box[2]) - max(b[0], box[0]) > 0 and min(b[3], box[3]) - max(b[1], box[1]) > 0
    return [f for f in fills if ov(f["box"]) and (kind is None or f["kind"] == kind)]


def _local(w, box):
    ox, oy = w["meta"]["origin"]
    return [box[0] - ox, box[1] - oy, box[2] - ox, box[3] - oy]


# ── the switch ───────────────────────────────────────────────────────────────

@pytest.mark.parametrize("env, is_on", [(LM.ENV, LM.enabled), (LM.PLAYERS_ENV, LM.players_enabled)])
def test_switch_is_on_unset_and_deny_list(monkeypatch, env, is_on):
    monkeypatch.delenv(env, raising=False)
    assert is_on()
    for v in ("", "0", "false", "no", "off", "OFF"):
        monkeypatch.setenv(env, v)
        assert not is_on()
    for v in ("1", "true", "yes", "on", "ON"):
        monkeypatch.setenv(env, v)
        assert is_on()


def test_switches_at_zero_gather_steps_file_nothing(monkeypatch):
    monkeypatch.setenv(LM.ENV, "0")
    monkeypatch.setenv(LM.PLAYERS_ENV, "0")
    log = Log()
    st = LM.LetterMoldState()
    assert G.gather_letter_mold_page(log, 0, np.zeros((50, 50), np.uint8), st) == 0
    assert G.gather_letter_mold_fills(log, st) == 0
    assert not list(log.all_rows())


# ── the rule: read whole from its own ink, in this score's own type ─────────

def test_lost_sf_is_read_whole_from_its_own_ink(fx):
    w = _win(fx, "sf")
    hit = _at(_fills(fx, w), _local(w, w["meta"]["fill"]), "dynamic")
    assert [f["text"] for f in hit if "stop" not in f] == ["sf"]
    f = hit[0]
    assert f["U"] >= LM.FREE_SHARE_MIN and f["R"] >= LM.R_MIN and f["O"] <= LM.O_MAX


def test_lost_cresc_is_read_whole_and_spelled_as_its_copies(fx):
    w = _win(fx, "cresc")
    hit = [f for f in _at(_fills(fx, w), _local(w, w["meta"]["fill"]), "word") if "stop" not in f]
    assert [LM.fold(f["text"]) for f in hit] == ["cresc"]
    assert fx[1]["molds"]["word:cresc"]["spelling"] == "cresc."       # written as the score's own copies were read, never made up


def test_no_mold_of_its_shape_no_fill(fx):
    """In this score's own type: with the sf mold taken away the same ink is read as nothing (or as another of the score's shapes, never sf)."""
    w = _win(fx, "sf")
    molds = {k: v for k, v in fx[2].items() if k != "dyn:sf"}
    assert not [f for f in _at(_fills(fx, w, molds=molds), _local(w, w["meta"]["fill"]), "dynamic") if f["text"] == "sf" and "stop" not in f]


# ── the cut: at least three quarters of its ink held by no claim ────────────

def test_ink_held_by_a_claim_is_not_free(fx):
    """Hold a third of the sf's ink (as a claim row would) and the fill falls under the cut -- the 0.75 cut refuses it."""
    w = _win(fx, "sf")
    b = [int(v) for v in _local(w, w["meta"]["fill"])]
    held = w["held"].copy()
    cut = b[0] + (b[2] - b[0]) // 3
    held[b[1]:b[3], b[0]:cut] |= w["ink"][b[1]:b[3], b[0]:cut]
    only_sf = {"dyn:sf": fx[2]["dyn:sf"]}
    assert [f["text"] for f in _at(_fills(fx, w, molds=only_sf), b, "dynamic") if "stop" not in f] == ["sf"]
    assert not [f for f in _at(_fills(fx, w, held=held, molds=only_sf), b, "dynamic") if "stop" not in f]


def test_the_cut_only_narrows(fx):
    """A lower cut reads at least what the 0.75 cut reads; the cut is ours and may only narrow."""
    w = _win(fx, "sf")
    hi = {(f["text"], tuple(f["box"])) for f in _fills(fx, w) if "stop" not in f}
    lo = {(f["text"], tuple(f["box"])) for f in _fills(fx, w, u0=0.6) if "stop" not in f}
    assert hi <= lo


# ── the nevers ───────────────────────────────────────────────────────────────

def test_never_over_a_reading(fx):
    w = _win(fx, "sf")
    b = [int(v) for v in _local(w, w["meta"]["fill"])]
    read = w["read"].copy()
    read[b[1]:b[3], b[0]:b[2]] = True                                  # the page reader read a dynamic at this place
    assert [f["text"] for f in _at(_fills(fx, w), b, "dynamic") if "stop" not in f] == ["sf"]
    assert not [f for f in _at(_fills(fx, w, read=read), b, "dynamic") if "stop" not in f]
    part = w["read"].copy()                                             # a reading over half of it (a lower cut lets it be found): stopped, its why named
    part[b[1]:b[3], b[0]:b[0] + (b[2] - b[0]) // 2] = True
    stopped = [f for f in LM.page_fills(w["ink"], np.zeros_like(w["held"]), part, w["staves"], w["cells"], {"dyn:sf": fx[2]["dyn:sf"]}, u0=0.2)
               if f["kind"] == "dynamic" and _at([f], b)]
    assert stopped and all(f.get("stop") == "over_a_reading" for f in stopped)


def test_never_a_second_copy_of_a_word_in_the_bar(fx):
    w = _win(fx, "cresc")
    fills = [f for f in _fills(fx, w) if f["kind"] == "word" and "stop" not in f]
    k = (fills[0]["system"], fills[0]["staff"], fills[0]["cell"])
    LM.apply_bar_nevers(fills, {k: ["cresc."]}, {})
    assert fills[0]["stop"] == "second_copy_of_a_word_in_the_bar"
    fills2 = [f for f in _fills(fx, w) if f["kind"] == "word" and "stop" not in f]
    LM.apply_bar_nevers(fills2, {}, {})
    assert "stop" not in fills2[0]


def test_never_a_second_copy_of_a_dynamic_read_in_the_bar(fx):
    w = _win(fx, "sf")
    fills = [f for f in _at(_fills(fx, w), _local(w, w["meta"]["fill"]), "dynamic") if "stop" not in f]
    k = (fills[0]["system"], fills[0]["staff"], fills[0]["cell"])
    LM.apply_bar_nevers(fills, {}, {k: ["sf"]})
    assert fills[0]["stop"] == "second_copy_of_a_dynamic_read_in_the_bar"


def test_never_a_shape_with_fewer_than_three_clean_copies(fx):
    three = [(c.astype(np.float32), (0, [0, 0, 1, 1], "sf")) for c in fx[0]["three_sf"]]
    assert "dyn:sf" in LM.build_molds({"dyn:sf": three})
    assert "dyn:sf" not in LM.build_molds({"dyn:sf": three[:2]})


def test_never_a_dot(fx):
    three = [(c.astype(np.float32), (0, [0, 0, 1, 1], ".")) for c in fx[0]["three_sf"]]
    assert "dot" not in LM.build_molds({"dot": three})


def test_never_a_piece_of_a_larger_mark(fx):
    """Litolff p3 Clarinet bar 94: the f mold fits the first f of a printed ff whose second f stands free a letter's gap away -- a piece of a larger
    mark, never filled. Without the never (BESIDE_MAX lifted) the piece is filled as "f"."""
    w = _win(fx, "ffpart")
    box = _local(w, w["meta"]["fill"])
    only_f = {"dyn:f": fx[2]["dyn:f"]}
    hit = [f for f in _at(_fills(fx, w, molds=only_f), box, "dynamic") if f["text"] == "f"]
    assert hit and all(f.get("stop") == "part_of_a_larger_mark" for f in hit)
    assert hit[0]["beside"] > LM.BESIDE_MAX
    keep = LM.BESIDE_MAX
    try:
        LM.BESIDE_MAX = 10.0
        assert [f["text"] for f in _at(_fills(fx, w, molds=only_f), box, "dynamic") if "stop" not in f] == ["f"]
    finally:
        LM.BESIDE_MAX = keep


def test_a_whole_mark_alone_is_not_a_piece(fx):
    """The lost sf of Litolff p9 Flute bar 283 has nothing letter-sized beside it."""
    w = _win(fx, "sf")
    hit = [f for f in _at(_fills(fx, w), _local(w, w["meta"]["fill"]), "dynamic") if "stop" not in f]
    assert hit and hit[0]["beside"] <= LM.BESIDE_MAX


def test_never_a_part_name(fx):
    """The "Vcl." between two staves matches its mold (four clean copies) but a part name is never written as a word."""
    w = _win(fx, "vcl")
    hit = _at(_fills(fx, w), _local(w, w["meta"]["fill"]), "word")
    assert hit and all(f.get("stop") == "part_name_or_tempo_word" for f in hit if LM.fold(f["text"]) == "vcl")


def test_the_detectors_note_boxes_hold_their_ink(fx, monkeypatch):
    """GATHER `_lm_held`: the ink inside the detector's head, stem, beam, flag, rest, accidental ... boxes is held. Without that hold the head
    with its stem on Litolff p3 reads as a "p"; with it, nothing is read there."""
    w = _win(fx, "head")
    log = Log()
    for g in w["meta"]["glyph_boxes"]:
        log.observe(Subject.from_key(g["subject"]), Q.GLYPH_BOX, g["value"], reader="detector", frame="page", category=g.get("category"),
                    bbox_page_px=g["bbox_page_px"])
    page = Subject.from_key(w["meta"]["glyph_boxes"][0]["subject"]).page
    nb = G._lm_held(log, page, w["ink"], np.where(w["ink"], 0, 255).astype(np.uint8), w["staves"], w["cells"])
    box = _local(w, w["meta"]["invented_at"])
    H, W = w["meta"]["shape"]
    before = np.unpackbits(fx[0]["w_head_held_without_note_boxes"], count=H * W).reshape(H, W).astype(bool)   # held as the build before the hold
    without = _at(_fills(fx, w, held=before), box, "dynamic")
    assert {f.get("stop") for f in without} == {"its_bowl_is_solid_a_notehead"}      # round 3: its solid bowl alone names it a notehead
    monkeypatch.setattr(LM, "bowl_filled", lambda *a, **k: None)
    without = _at(_fills(fx, w, held=before), box, "dynamic")
    assert [f["text"] for f in without if "stop" not in f] == ["p"]           # the invention, without the hold
    assert not [f for f in _at(_fills(fx, w, held=before | nb), box, "dynamic") if "stop" not in f]
    assert not [f for f in _at(_fills(fx, w), box, "dynamic") if "stop" not in f]


# ── ADJUDICATE: a filled word is written GUESSED, never over this staff's own reading ──

CELL = "cell/1/0/2/34"                     # Litolff p1 Violin I bar 34, where the lost "cresc." was found (the "cresc" window)
CRESC_BOX = [926.0, 5825.0, 1134.0, 5882.0]


def _word_ev(*rows):
    from tools.omr.staged import adjudicate, adjudicators  # noqa: F401
    from tools.omr.staged.record import READERS
    log = Log()
    cell = Subject.from_key(CELL)
    for value, sub, kw in rows:
        if sub == "fill":
            log.observe(cell, Q.LETTER_MOLD_FILL, value, reader=READERS.LETTER_MOLDS, frame="page", kind="word", owner=CELL, **kw)
        else:
            log.observe(Subject.from_key(sub), Q.DIRECTION_WORD, value, reader=READERS.SURYA, frame="page", **kw)
    return adjudicate.Evidence(log, cell, adjudicate.REGISTRY[Q.DIRECTION])


def test_adjudicate_writes_a_filled_word_guessed(monkeypatch):
    from tools.omr.staged.adjudicators import text as T
    monkeypatch.setenv(LM.ENV, "1")
    out = T._letter_mold_words(_word_ev(("cresc.", "fill", dict(bbox_page_px=CRESC_BOX, free_share=0.95))), "staff/1/0/2", [])
    assert [(g["text"], g["rule"]) for g in out] == [("cresc.", "letter_mold")]
    assert out[0]["guess_candidates"] == [{"value": "cresc.", "support": 0.95}]          # one candidate, carried (written blue)
    monkeypatch.setenv(LM.ENV, "0")
    assert T._letter_mold_words(_word_ev(("cresc.", "fill", dict(bbox_page_px=CRESC_BOX))), "staff/1/0/2", []) == []


def test_adjudicate_never_a_second_copy_of_a_word_in_the_bar(monkeypatch):
    from tools.omr.staged.adjudicators import text as T
    monkeypatch.setenv(LM.ENV, "1")
    ev = _word_ev(("cresc.", "fill", dict(bbox_page_px=CRESC_BOX)), ("cresc.", "glyph/1/0/2/34/9", dict(bbox_page_px=[1500.0, 5825.0, 1700.0, 5882.0])))
    assert T._letter_mold_words(ev, "staff/1/0/2", []) == []
    guessed = [{"text": "cresc.", "box": [1500.0, 5825.0, 1700.0, 5882.0]}]               # an echo already guessed it in this bar
    assert T._letter_mold_words(_word_ev(("cresc.", "fill", dict(bbox_page_px=CRESC_BOX))), "staff/1/0/2", guessed) == []


def test_adjudicate_never_pizz_on_a_staff_not_known_to_be_strings(monkeypatch):
    from tools.omr.staged.adjudicators import text as T
    monkeypatch.setenv(LM.ENV, "1")
    assert T._letter_mold_words(_word_ev(("pizz.", "fill", dict(bbox_page_px=CRESC_BOX))), "staff/1/0/2", []) == []


# ── the fill's own letter boxes: covered, and what they spell sets READ or GUESSED ──

def test_the_letter_boxes_on_a_fills_ink_spell_it_or_not():
    """Litolff p5 Bassoon bar 146 (the lost p the mold reads): the detector boxed its ink three times from two crops -- p, p and f. The same ink named
    two ways spells nothing (GUESSED); an sf boxed s then f spells sf (READ by 2.694's bar)."""
    bassoon = [([1199, 1403, 1259, 1467], "p"), ([1199, 1406, 1260, 1468], "p"), ([1199, 1406, 1260, 1467], "f")]
    assert LM.boxes_spell(bassoon) == "?"
    assert LM.boxes_spell(bassoon[:2]) == "p"                              # one place drawn twice counts once
    assert LM.boxes_spell([([12, 0, 22, 10], "f"), ([0, 0, 10, 10], "s")]) == "sf"
    assert LM.boxes_spell([([0, 0, 10, 10], "")]) == ""
    assert G._lm_letter(["dynamicP", 7, 997, 264, 295]) == "p" and G._lm_letter("dynamicF") == "f" and G._lm_letter("noteheadBlackOnLine") == ""


def test_gather_files_the_fill_guessed_and_hands_the_dynamic_on(fx, monkeypatch):
    """GATHER `gather_letter_mold_fills` on the real p9 Flute bar 283 look, molds from three real sf copies: one `Q.LETTER_MOLD_FILL` (GUESSED, its
    owner bar), and a `Q.DYNAMIC_PAGE_READ` of reader letter_molds covering the detector letter box on its ink (level READ only if the boxes spell it)."""
    from tools.omr.staged.record import READERS
    monkeypatch.setenv(LM.ENV, "1")
    w = _win(fx, "sf")
    page = w["meta"]["page"]
    st = LM.LetterMoldState()
    st.copies = {"dyn:sf": [(c.astype(np.float32), (page, [0, 0, 1, 1], "sf")) for c in fx[0]["three_sf"]]}
    st.pages = [LM.PageLook(page=page, shape=w["ink"].shape, ink_bits=LM.pack(w["ink"]), held_bits=LM.pack(w["held"]), read_bits=LM.pack(w["read"]),
                            staves=w["staves"], cells=w["cells"], words_in_bar={}, dynamics_in_bar={})]
    b = _local(w, w["meta"]["fill"])
    (sy, stf, ce), = [k for k, v in w["cells"].items() if v[0] <= (b[0] + b[2]) / 2 < v[2] and k[1] == max(s for (_y, s) in w["staves"] if w["staves"][(_y, s)][0] < b[1])]
    log = Log()
    log.observe(Subject.from_key("glyph/%d/%d/%d/%d/99" % (page, sy, stf, ce)), Q.DYNAMIC_LETTER, "dynamicF", reader=READERS.DETECTOR, frame="page",
                bbox_page_px=[(b[0] + b[2]) / 2 - 10, b[1] + 5, (b[0] + b[2]) / 2 + 30, b[3] - 5])
    assert G.gather_letter_mold_fills(log, st) == 1
    fill, = [r for r in log.all_rows() if getattr(r, "quantity", None) == Q.LETTER_MOLD_FILL and hasattr(r, "value")]
    assert fill.value == "sf" and fill.detail["standing"] == "GUESSED" and fill.detail["owner"] == "cell/%d/%d/%d/%d" % (page, sy, stf, ce)
    pr, = [r for r in log.all_rows() if getattr(r, "quantity", None) == Q.DYNAMIC_PAGE_READ]
    assert pr.reader == READERS.LETTER_MOLDS and pr.detail["letters"] == ["glyph/%d/%d/%d/%d/99" % (page, sy, stf, ce)]
    assert pr.detail["boxes_say"] == "f" and pr.detail["level"] == "guessed"   # one f box does not spell sf


# ── ROUND 2: a fill is always GUESSED (its boxes are the same ink, [4.7]); and it reaches the file in a system with no letter box ──

def test_r2_a_fill_stays_guessed_where_its_own_boxes_spell_it(fx, monkeypatch):
    """Litolff p9 Flute bar 283 sf, real look: with an s box and an f box on its own ink the boxes spell sf. Round 1 wrote that READ (plain) -- the
    same ink read twice, which [4.7] counts once (the case: Litolff p1 Flute bar 2 f, plain through its two f boxes). Round 2: GUESSED (blue)."""
    from tools.omr.staged.record import READERS
    monkeypatch.setenv(LM.ENV, "1")
    w = _win(fx, "sf")
    page = w["meta"]["page"]
    st = LM.LetterMoldState()
    st.copies = {"dyn:sf": [(c.astype(np.float32), (page, [0, 0, 1, 1], "sf")) for c in fx[0]["three_sf"]]}
    st.pages = [LM.PageLook(page=page, shape=w["ink"].shape, ink_bits=LM.pack(w["ink"]), held_bits=LM.pack(w["held"]), read_bits=LM.pack(w["read"]),
                            staves=w["staves"], cells=w["cells"], words_in_bar={}, dynamics_in_bar={})]
    b = _local(w, w["meta"]["fill"])
    (sy, stf, ce), = [k for k, v in w["cells"].items() if v[0] <= (b[0] + b[2]) / 2 < v[2] and k[1] == max(s for (_y, s) in w["staves"] if w["staves"][(_y, s)][0] < b[1])]
    log = Log()
    xm = (b[0] + b[2]) / 2
    for i, (cls, x0, x1) in enumerate((("dynamicS", b[0], xm), ("dynamicF", xm, b[2]))):
        log.observe(Subject.from_key("glyph/%d/%d/%d/%d/%d" % (page, sy, stf, ce, 90 + i)), Q.DYNAMIC_LETTER, cls, reader=READERS.DETECTOR, frame="page",
                    bbox_page_px=[x0 + 2, b[1] + 5, x1 - 2, b[3] - 5])
    assert G.gather_letter_mold_fills(log, st) == 1
    pr, = [r for r in log.all_rows() if getattr(r, "quantity", None) == Q.DYNAMIC_PAGE_READ]
    assert pr.detail["boxes_say"] == "sf"                       # the boxes spell it ...
    assert pr.detail["level"] == "guessed"                      # ... and it is still one witness: blue


BRAHMS_OBOE_9 = "cell/1/0/1/1"                          # Brahms p1 Oboe bar 9: his p, no detector letter box anywhere on the system
OBOE_9_BOX = [2055.2, 974.9, 2126.7, 1039.6]            # the fitted p's own ink (lane 2.710 round 1 arm, bra p1)


def _dyn_ev(*page_reads):
    from tools.omr.staged import adjudicate, adjudicators  # noqa: F401
    log = Log()
    sysub = Subject.from_key("system/1/0")
    for reader, owner, text in page_reads:
        log.observe(sysub, Q.DYNAMIC_PAGE_READ, text, reader=reader, frame="page", kind="dynamic", letters=[], bbox_page_px=OBOE_9_BOX,
                    owner=owner, staff=[0, 1], boxes_say="", level="guessed", candidates=[text], why="test")
    cell = Subject.from_key(BRAHMS_OBOE_9)
    return adjudicate.Evidence(log, cell, adjudicate.REGISTRY[Q.DYNAMIC])


def test_r2_a_fill_in_a_system_with_no_letter_box_is_written_guessed(monkeypatch):
    """Round 1: `adjudicate_dynamic` returned `no_letters` before it read the page-read rows, so the p the mold read at Brahms p1 Oboe 9 never
    reached the file. Round 2 connects it: written as the page read's, GUESSED (an ink guess, blue)."""
    from tools.omr.staged.adjudicators import text as T
    from tools.omr.staged.record import READERS
    monkeypatch.setenv(LM.ENV, "1")
    r = T.adjudicate_dynamic(_dyn_ev((READERS.LETTER_MOLDS, BRAHMS_OBOE_9, "p")))
    assert r.value == ["p"] and r.reason == "read_once_from_the_page"
    w, = r.detail["words"]
    assert w["ink_guess"]["candidates"] == [{"value": "p", "support": None, "from": "ink"}]
    monkeypatch.setenv(LM.ENV, "0")                                  # switch at 0: the earlier answer
    r = T.adjudicate_dynamic(_dyn_ev((READERS.LETTER_MOLDS, BRAHMS_OBOE_9, "p")))
    assert r.value == [] and r.reason == "no_letters"


def test_r2_the_connection_reads_only_the_molds_rows(monkeypatch):
    """Never another reader's page-read row (2.665's or 2.694's rules stand), never a fill owned by another bar."""
    from tools.omr.staged.adjudicators import text as T
    from tools.omr.staged.record import READERS
    monkeypatch.setenv(LM.ENV, "1")
    assert T.adjudicate_dynamic(_dyn_ev((READERS.DYNAMIC_MARK, BRAHMS_OBOE_9, "p"))).reason == "no_letters"
    assert T.adjudicate_dynamic(_dyn_ev((READERS.LETTER_MOLDS, "cell/1/0/1/5", "p"))).reason == "no_letters"


# ── r2: a technique word standing in its own staff's empty top ──────────────────

ARCO = pathlib.Path(__file__).with_name("data_letter_molds_2710_arco.npz")


def test_r2_an_arco_on_its_staffs_top_line_is_that_staffs():
    """REAL pixels (Brahms imslp317803 p1 system 1, his bar 15; `data_letter_molds_2710_arco.npz`, this score's own 24 copies of "arco"): each
    "arco" stands ON its staff's top line. Sean's bar truth: Violin II, Viola and Cello bar 15 carry arco, the Contrabass none. Round 1 asked for
    a top line below the box centre and gave each arco to the staff under it (Contrabass 15 written arco: right->wrong in the 2.710-alone arm).
    The held ink is cleared: in the gather it is 2.707's echo claim, and this test is of the owner alone."""
    z = np.load(ARCO)
    meta = json.loads(bytes(z["meta"]).decode())
    H, W = meta["shape"]
    un = lambda a: np.unpackbits(a, count=H * W).reshape(H, W).astype(bool)
    staves = {tuple(int(t) for t in k.split("/")): v for k, v in meta["staves"].items()}
    cells = {tuple(int(t) for t in k.split("/")): v for k, v in meta["cells"].items()}
    ink = un(z["ink"])
    fills = LM.page_fills(ink, np.zeros_like(ink), un(z["read"]), staves, cells, {"word:arco": z["mold_word_arco"].astype(np.float32)})
    hit = [f for f in fills if LM.fold(f["text"]) == "arco" and not f.get("stop")]
    assert sorted(f["staff"] for f in hit) == [9, 10, 11]
    assert all(f["cell"] == 0 for f in hit)


# ── round 3: what the mark is is read from ALL the printed ink; a claim only says whether it may be written ──

R3 = pathlib.Path(__file__).with_name("data_letter_molds_2710_r3.npz")


@pytest.fixture(scope="module")
def r3():
    """REAL pixels of six places round 2 filled wrongly (its own fire state: ink, held ink and reading places of the 12-26 night pages), with this
    score's own shapes, and Brahms' three "mp" and nine "espr." copies (`mkfix.py` in the lane's scratch)."""
    z = np.load(R3)
    return z, json.loads(bytes(z["meta"]).decode())


def _r3_fills(r3, name, *, writes=None, shapes=None):
    z, meta = r3
    w = meta["windows"][name]
    H, W = w["shape"]
    un = lambda k: np.unpackbits(z["w_%s_%s" % (name, k)], count=H * W).reshape(H, W).astype(bool)
    key = lambda d: {tuple(int(t) for t in k.split("/")): v for k, v in d.items()}
    al = {k: z["shape_%s_%s" % (w["plate"], k.replace(":", "_"))].astype(np.float32) / 255.0 for k in w["molds"]}
    molds = {k: al[k] for k in (writes or w["molds"][:1])}
    fills = LM.page_fills(un("ink"), un("held"), un("read"), key(w["staves"]), key(w["cells"]), molds, shapes=al if shapes is None else {k: al[k] for k in shapes})
    ox, oy = w["origin"]
    b = w["fill"]
    return _at(fills, [b[0] - ox, b[1] - oy, b[2] - ox, b[3] - oy]), un


def _written(fills):
    return [f["text"] for f in fills if "stop" not in f]


def test_r3_a_word_mold_never_fits_inside_a_longer_word(r3, monkeypatch):
    """Brahms p14 bar 274: "p dolce sempre", the "e" of "sempre" boxed a half note by the detector (so held). Round 2 wrote "marc." on the "mpre".
    With no "sempre" shape at all, the "e" standing beside the "m" stops it, whoever holds it; without that never the word is written."""
    assert _written(_r3_fills(r3, "sempre", shapes=["word:marc"])[0]) == []
    hit = _r3_fills(r3, "sempre", shapes=["word:marc"])[0]
    assert {f["stop"] for f in hit} == {"part_of_a_larger_mark"}
    monkeypatch.setattr(LM, "letter_beside", lambda *a, **k: None)
    assert _written(_r3_fills(r3, "sempre", shapes=["word:marc"])[0]) == ["marc"]            # round 2's invention


def test_r3_a_shape_seen_once_may_refuse(r3, monkeypatch):
    """The same place with the beside never lifted: this score's one clean "sempre" explains more of the ink there than "marc." does. It never writes."""
    monkeypatch.setattr(LM, "letter_beside", lambda *a, **k: None)
    hit = _r3_fills(r3, "sempre")[0]
    assert _written(hit) == [] and {f["rival"]["shape"] for f in hit} == {"word:sempre"}
    one = {"word:sempre": [(np.zeros((8, 8), np.float16), (1, [0, 0, 1, 1], "sempre"))]}
    assert LM.build_molds(one) == {} and sorted(LM.build_shapes(one)) == ["word:sempre"]


@pytest.mark.parametrize("name,text,rival", [("one_f", "f", "dyn:ff"), ("f_of_sf", "f", "dyn:sf"), ("pizz", "div", "word:pizz")])
def test_r3_a_mold_that_fits_part_of_a_mark_reads_nothing(r3, monkeypatch, name, text, rival):
    """One f of an ff whose other f a claim holds (Brahms p19), the f of an sf (Litolff p14), "div." on a "pizz." whose last letters a claim holds
    (Brahms p8): another shape explains more of the ink printed there. Without the never each is written."""
    hit = _r3_fills(r3, name)[0]
    assert hit and _written(hit) == []
    assert any(f.get("rival", {}).get("shape") == rival or f["stop"] == "part_of_a_larger_mark" for f in hit)
    monkeypatch.setattr(LM, "_explained_better", lambda *a, **k: None)
    monkeypatch.setattr(LM, "letter_beside", lambda *a, **k: None)
    assert _written(_r3_fills(r3, name)[0]) == [text]


def test_r3_the_whole_mark_is_not_refused_by_its_own_part(r3, fx):
    """The other side: where the whole mark's mold may write, the smaller shape inside it is no rival -- the f does not refuse the ff of Brahms p19
    once its ink is free, nor the f the lost sf of Litolff p9 Flute bar 283 (his truth)."""
    z, meta = r3
    w = meta["windows"]["one_f"]
    H, W = w["shape"]
    un = lambda k: np.unpackbits(z["w_one_f_%s" % k], count=H * W).reshape(H, W).astype(bool)
    key = lambda d: {tuple(int(t) for t in k.split("/")): v for k, v in d.items()}
    al = {k: z["shape_bra_%s" % k.replace(":", "_")].astype(np.float32) / 255.0 for k in w["molds"]}
    lines_only = LM.bare_staff_line_ink(un("ink"), key(w["staves"]), {k: (0, W) for k in key(w["staves"])}, {})
    fills = LM.page_fills(un("ink"), lines_only, np.zeros((H, W), bool), key(w["staves"]), key(w["cells"]), {"dyn:ff": al["dyn:ff"]}, shapes=al)
    assert "ff" in _written(fills)
    sf = _win(fx, "sf")
    assert {"dyn:f", "dyn:sf"} <= set(fx[2])
    assert "sf" in _written(_at(_fills(fx, sf), _local(sf, sf["meta"]["fill"]), "dynamic"))


def test_r3_an_arco_on_a_staffs_own_bottom_line_is_that_staffs(r3):
    """Brahms p25 bar 478: the "arco" stands on the Viola's bottom line, the Viola's "p" beneath it. Round 2 gave it to the Cello."""
    hit = [f for f in _r3_fills(r3, "viola_arco")[0] if "stop" not in f]
    assert [(f["text"], f["staff"], f["why_staff"]) for f in hit] == [("arco", 11, "on_the_staffs_own_line")]


def test_r3_a_technique_word_in_the_gap_is_the_lower_staffs(r3):
    """Sean 2026-10-08 ("It belongs to the staff below"): the same word's ink moved off the line into the gap is the lower staff's, wherever in the gap;
    one that only touches the upper staff's bottom line with its top is in the gap still."""
    z, meta = r3
    ink = np.zeros((400, 600), bool)
    staves = {(0, 0): [40, 65, 90, 115, 140], (0, 1): [260, 285, 310, 335, 360]}
    for v in staves.values():
        for y in v:
            ink[y - 1:y + 2, :] = True
    at = lambda y0: LM.technique_word_staff(ink, [200, y0, 330, y0 + 35], 25.0, 0, staves)
    assert at(120) == (0, "on_the_staffs_own_line")
    assert at(243) == (1, "on_the_staffs_own_line")
    assert [at(y)[0] for y in (138, 150, 190, 220)] == [1, 1, 1, 1]


def test_r3_a_word_misread_as_a_dynamic_makes_no_mold(r3):
    """Brahms' three "mp" copies are three "espr." the page reader read as mp: a mold of them would write mp on an "espr."."""
    z, _m = r3
    copies = {k: [(a.astype(np.float16) / 255.0, (i, [0, 0, 1, 1], k.split(":")[1])) for i, a in enumerate(z["copies_" + k.replace(":", "_")])]
              for k in ("dyn:mp", "word:espr")}
    assert sorted(LM.build_molds({"dyn:mp": copies["dyn:mp"]})) == ["dyn:mp"]                # alone it would be a mold
    assert sorted(LM.build_molds(copies)) == ["word:espr"] and sorted(LM.build_shapes(copies)) == ["word:espr"]


def test_r3_a_notehead_with_its_stem_is_never_a_p(r3, monkeypatch):
    """Brahms p16: a sharp beside a notehead with its stem, which no detector box names, fits the p mold. The p's bowl is open; this one is solid.
    The bowl alone stops it (no other shape given); without that never the p is written -- an invention."""
    assert {f["stop"] for f in _r3_fills(r3, "note", shapes=["dyn:p"])[0]} == {"its_bowl_is_solid_a_notehead"}
    monkeypatch.setattr(LM, "bowl_filled", lambda *a, **k: None)
    assert _written(_r3_fills(r3, "note", shapes=["dyn:p"])[0]) == ["p"]


def test_r3_a_weakly_printed_rival_refuses_nothing(r3, monkeypatch):
    """The f of an sf whose s a claim holds (Litolff p14) is refused by the sf because the s IS printed; a rival printed much worse than the fill has no
    say (Brahms p17: a barline beside an sf stood in for the m of an mf). Same place, a demand no rival meets: nothing refuses."""
    monkeypatch.setattr(LM, "RIVAL_WORSE", -0.2)
    assert _written(_r3_fills(r3, "f_of_sf")[0]) == ["f"]


# ── "a 2": its own rule and switch (Sean 2026-12-28: yes) ──

A2 = pathlib.Path(__file__).with_name("data_letter_molds_2710_a2.npz")


@pytest.fixture(scope="module")
def a2():
    """REAL pixels: Brahms' own "a 2" mold (the mean of its clean copies) and seven places of the 12-26 night pages. Printed, unread, Sean's truth names
    them: p5 Flute 91 (free ink), p19 Flute 358 (its "a" broken), p5 Oboe 79 (left of its note, over the key flats), p19 Bassoon 352 (the detector boxed
    the "2" as a double sharp). Printed, on ink a "p" letter box holds: p25 Bassoon 473. Not printed: p3 Flute system 0 bar index 3 (a natural and a hollow head) and
    p26 "Allegro", among the best wrong places of 43 pages (`a2fix.py` in the lane's scratch)."""
    z = np.load(A2)
    return z, json.loads(bytes(z["meta"]).decode())


def _a2(a2, name, *, cut=LM.PLAYERS_MIN, held="marks"):
    z, meta = a2
    w = meta["windows"][name]
    H, W = w["shape"]
    un = lambda k: np.unpackbits(z["w_%s_%s" % (name, k)], count=H * W).reshape(H, W).astype(bool)
    staves = {tuple(int(t) for t in k.split("/")): v for k, v in w["staves"].items()}
    fits = LM.player_marks(un("ink"), un(held), un("read"), staves, z["mold"].astype(np.float32) / 255.0, w["heads"], cut=cut)
    b = w["fit"]
    return [f for f in fits if min(f["box"][2], b[2]) > max(f["box"][0], b[0]) and min(f["box"][3], b[3]) > max(f["box"][1], b[1])], w, staves


@pytest.mark.parametrize("name", ["free", "broken", "left_of_its_note", "boxed_as_a_double_sharp"])
def test_a2_printed_over_a_note_is_read(a2, name):
    fits, w, _s = _a2(a2, name)
    assert len(fits) == 1 and "stop" not in fits[0] and fits[0]["head"] == w["head"], fits


def test_a2_belongs_to_the_note_under_it_or_right_of_it():
    """Never to a note left of it, and to the note under it before one beside it (Brahms p5 Clarinet 85: the chord before it, then three sixteenths)."""
    ink = np.zeros((300, 520), bool)
    ink[60:100, 200:290] = True                                                             # a stand-in for the marking: the binding reads only its place
    mold = np.zeros((60, 110), np.float32)
    mold[10:50, 10:100] = 1.0
    lines = [140.0 + 27.25 * i for i in range(5)]
    hs = [dict(key=k, system=0, staff=0, cell=0, x=float(x), y=float(y)) for k, x, y in (("before", 150, 80), ("under", 238, 165), ("beside", 330, 152))]
    none = np.zeros_like(ink)
    assert [f["head"] for f in LM.player_marks(ink, none, none, {(0, 0): lines}, mold, hs)] == ["under"]
    assert [f["head"] for f in LM.player_marks(ink, none, none, {(0, 0): lines}, mold, [hs[0], hs[2]])] == ["beside"]


def test_a2_a_sign_box_does_not_hide_it_but_a_letter_claim_does(a2):
    assert [f.get("stop") for f in _a2(a2, "boxed_as_a_double_sharp", held="held")[0]] == ["ink_another_mark_holds"]     # the hold the other fills use
    assert [f.get("stop") for f in _a2(a2, "a_p_box_holds_it")[0]] == ["ink_another_mark_holds"]


@pytest.mark.parametrize("name", ["not_printed_natural_and_head", "not_printed_allegro"])
def test_a2_never_where_the_ink_does_not_show_it(a2, name):
    assert _a2(a2, name)[0] == [] or all("stop" in f for f in _a2(a2, name)[0])
    assert _a2(a2, name, cut=0.40)[0], "the place is asked and fits best of all wrong places: a lower cut reads it"


def test_a2_company_counts_only_heads_read_from_ink(a2):
    fits, w, staves = _a2(a2, "free")
    f = fits[0]
    lines = staves[(f["system"], f["staff"])]
    own = next(h for h in w["heads"] if h["key"] == f["head"])
    assert LM.note_company(f, w["heads"], [], lines)["second_heads"] == []
    mate = dict(own, key="glyph/9/9/9/9/9", y=own["y"] + 2 * f["sp"], by="ink")
    assert LM.note_company(f, w["heads"] + [mate], [], lines)["second_heads"] == [mate["key"]]
    assert LM.note_company(f, w["heads"] + [dict(mate, by="box")], [], lines)["second_heads"] == []           # a box with no head's ink is no second note
    assert LM.note_company(f, w["heads"] + [dict(mate, y=own["y"] + 9 * f["sp"])], [], lines)["second_heads"] == []   # a neighbour staff's note
    rest = dict(key="glyph/9/9/9/9/8", system=f["system"], staff=f["staff"], cell=f["cell"], whole=False, x=own["x"], y=lines[2])
    assert LM.note_company(f, w["heads"], [rest], lines)["rests"] == [rest["key"]]
    assert LM.note_company(f, w["heads"], [dict(rest, x=own["x"] + 4 * f["sp"])], lines)["rests"] == []
    assert LM.note_company(f, w["heads"], [dict(rest, x=own["x"] + 4 * f["sp"], whole=True)], lines)["rests"] == [rest["key"]]


@pytest.mark.parametrize("name,said", [("Flute", False), ("Horn", False), ("Contrabassoon", True), ("Piccolo", True), ("Violin", None), ("Timpani", None),
                                       ("no such name", None), (None, None)])
def test_a2_only_on_a_staff_two_players_share(name, said):
    assert LM.one_player_staff(name) is said


def _a2_ev(name="Flute", fill=None, words=()):
    from tools.omr.staged import adjudicate, adjudicators  # noqa: F401
    from tools.omr.staged.record import READERS, Outcome, Verdict
    log = Log()
    cell = Subject.from_key("cell/5/1/0/4")
    if name:
        log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key("staff/5/1/0"), quantity=Q.INSTRUMENT, outcome=Outcome.DECIDED,
                           value={"name": name, "family": "woodwind"}, decider="adjudicate_instrument", reason="r", considered=(), basis=()))
    d = dict(kind="players", owner="cell/5/1/0/4", bbox_page_px=[2997.0, 3913.0, 3081.0, 3957.0], head="glyph/5/1/0/4/2", head_x_page=3040.0, likeness=0.92,
             second_heads=[], rests=[], stem="down", last_two_heads_x=None)
    log.observe(Subject.from_key("system/5/1"), Q.LETTER_MOLD_FILL, "a 2", reader=READERS.LETTER_MOLDS, frame="page", **{**d, **(fill or {})})
    for value, sub, box in words:
        log.observe(Subject.from_key(sub), Q.DIRECTION_WORD, value, reader=READERS.SURYA, frame="page", bbox_page_px=box)
    return adjudicate.Evidence(log, cell, adjudicate.REGISTRY[Q.DIRECTION])


def test_a2_is_written_guessed_and_only_with_its_own_switch(monkeypatch):
    from tools.omr.staged.adjudicators import text as T
    monkeypatch.setenv(LM.ENV, "1")
    monkeypatch.setenv(LM.PLAYERS_ENV, "0")
    assert T._letter_mold_players(_a2_ev(), "staff/5/1/0", []) == []                      # the other fills' switch does not turn it on
    monkeypatch.setenv(LM.PLAYERS_ENV, "1")
    out = T._letter_mold_players(_a2_ev(), "staff/5/1/0", [])
    assert [(g["text"], g["rule"], g["x_page"]) for g in out] == [("a 2", "letter_mold_players", 3040.0)]          # at its note
    assert out[0]["guess_candidates"] == [{"value": "a 2", "support": 0.92}]


@pytest.mark.parametrize("kw", [dict(name="Violin"), dict(name="Timpani"), dict(name="Contrabassoon"), dict(name=None), dict(fill=dict(stem="both")),
                                dict(fill=dict(second_heads=["glyph/5/1/0/4/7"])), dict(fill=dict(rests=["glyph/5/1/0/4/8"])),
                                dict(words=[("a 2", "glyph/5/1/0/4/9", [3300.0, 3913.0, 3380.0, 3957.0])]),
                                dict(words=[("a2", "glyph/5/1/0/2/9", [1300.0, 3913.0, 1380.0, 3957.0])])])
def test_a2_nevers(monkeypatch, kw):
    from tools.omr.staged.adjudicators import text as T
    monkeypatch.setenv(LM.PLAYERS_ENV, "1")
    assert T._letter_mold_players(_a2_ev(**kw), "staff/5/1/0", []) == []


def test_a2_an_earlier_marking_that_no_longer_holds_does_not_refuse(monkeypatch):
    from tools.omr.staged.adjudicators import text as T
    monkeypatch.setenv(LM.PLAYERS_ENV, "1")
    before = [1300.0, 3913.0, 1380.0, 3957.0]
    ev = _a2_ev(fill=dict(last_two_heads_x=2200.0), words=[("a 2", "glyph/5/1/0/2/9", before)])          # two heads in a column since: divided again
    assert len(T._letter_mold_players(ev, "staff/5/1/0", [])) == 1
    ev = _a2_ev(words=[("1.", "glyph/5/1/0/2/9", before)])                                              # "1." holds until the next marking: this one
    assert len(T._letter_mold_players(ev, "staff/5/1/0", [])) == 1


def test_a2_switch_at_zero_files_nothing(monkeypatch):
    monkeypatch.setenv(LM.PLAYERS_ENV, "0")
    monkeypatch.setenv(LM.ENV, "1")
    log, st = Log(), LM.LetterMoldState(pages=[object()])
    assert G.gather_letter_mold_players(log, st) == 0 and not list(log.all_rows())


@pytest.mark.parametrize("rule, says", [("letter_mold", "its own ink matches"), ("letter_mold_players", "over a lone note on a staff two players share"), (None, "another staff of the system")])
def test_the_file_says_what_a_guessed_word_was_read_from(rule, says):
    """A word read from its own ink never claims in the file that a neighbour staff's word gave it; the sibling rule's own words keep their note."""
    import types
    from tools.omr.staged import export as SX
    g = {"text": "a 2", "x_page": 5.0, "guess_candidates": [{"value": "a 2", "support": 0.8}], **({"rule": rule} if rule else {})}
    rec = types.SimpleNamespace(value=lambda q, s: None, verdict=lambda q, s: {"detail": {"guessed_words": [g]}},
                                verdicts_of=lambda q: [])
    run = types.SimpleNamespace(page=0, system=0, staff=0, n_measures=1, cells={})
    SX._place_direction_words(rec, {"k": run})
    _x, kind, text = run.cells[0].directions[0]
    guess = json.loads(text)["guess"]
    assert kind == "words_guess" and says in guess["evidence"] and guess["rule"] == (rule or "unread_word_sibling")
