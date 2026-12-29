"""ROADMAP 2.707 -- text marks claim all their own ink (switch `OMR_TEXT_MARKS_CLAIM_THEIR_OWN_INK`, ON since landing run 16; `tools/omr/staged/text_marks_claim.py`).

Controls built from REAL page pixels and the GATHER rows of the cases Probe DW named (CLAUDE.md rule 7): Brahms p1 (imslp317803, the 12-26 night gather),
the claim_readout canvas of the page, cut to two windows (`data_text_marks_claim_2707.npz`, made by the lane's `make_fixture.py`):
  (a) system 0's header, staves 4-6: the printed 9/8 the detector boxed as heads -- the Horn's 9 (`glyph/1/0/5/0/32`) was written a half note D5;
  (b) the "cresc." between the Viola and Cello staves of system 1, refused by the OCR's lexicon and found again by its ink -- its "e" (`glyph/1/1/11/1/22`)
      was written a half note D4.
Each rule's test FAILS with the switch unset (nothing is filed, the box is held by nothing) and passes with it ON.
"""
import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import gather as G
from tools.omr.staged import text_marks_claim as TMC
from tools.omr.staged import word_ink as WI
from tools.omr.staged.record import Log, Q, Subject

DATA = pathlib.Path(__file__).with_name("data_text_marks_claim_2707.npz")
NINE = "glyph/1/0/5/0/32"          # the Horn's 9 of 9/8, boxed noteheadHalfInSpace
EIGHT = ("glyph/1/0/5/0/10", "glyph/1/0/5/0/17")
E_OF_CRESC = "glyph/1/1/11/1/22"   # the "e" of cresc., boxed noteheadHalfInSpace


def _load():
    z = np.load(DATA)
    rows = json.loads(bytes(z["rows"]).decode())
    wa, wb = [int(v) for v in z["wa"]], [int(v) for v in z["wb"]]
    H, W = max(wa[3], wb[3]) + 10, max(wa[2], wb[2]) + 10
    ink = np.zeros((H, W), dtype=bool)
    ink[wa[1]:wa[3], wa[0]:wa[2]] = z["a"]
    ink[wb[1]:wb[3], wb[0]:wb[2]] = z["b"]
    binary = np.where(ink, 0, 255).astype(np.uint8)
    log = Log()
    for r in rows:
        d = dict(r.get("detail") or {})
        for k in ("score", "derived_from"):
            d.pop(k, None)
        log.observe(Subject.from_key(r["subject"]), r["quantity"], r["value"], reader=r.get("reader") or "test", frame=r.get("frame") or "page", **d)
    return log, binary


def _claims(log, source):
    return [r for r in log.all_rows() if getattr(r, "quantity", None) == Q.CLAIMED_AREA and (r.detail or {}).get("source") == source
            and hasattr(r, "value")]


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(TMC.ENV, "1")


def test_switch_is_on_unset_and_deny_list(monkeypatch):
    monkeypatch.delenv(TMC.ENV, raising=False)
    assert TMC.enabled()
    for v in ("0", "false", "no", "off"):
        monkeypatch.setenv(TMC.ENV, v)
        assert not TMC.enabled()
    for v in ("", "1", "true", "yes", "on"):
        monkeypatch.setenv(TMC.ENV, v)
        assert TMC.enabled()


def test_switch_zero_files_nothing(monkeypatch):
    monkeypatch.setenv(TMC.ENV, "0")
    log, binary = _load()
    assert G.gather_text_meter_claims(log, 1, binary) == 0
    assert G.gather_text_word_echo_claims(log, 1, binary) == 0
    assert not _claims(log, TMC.SOURCE_METER) and not _claims(log, TMC.SOURCE_ECHO)


def test_header_reads_agree_real_counts():
    # Brahms p1 system 0: the template read 9/8 on 13 of 14 staves (the 9/8 is printed); on the headers with no meter it read 1-3 of 14 (4/4)
    assert TMC.agreed_header_meter([(i, [9, 8]) for i in range(13)], 14)["value"] == [9, 8]
    assert TMC.agreed_header_meter([(i, [4, 4]) for i in range(3)], 14) is None
    assert TMC.agreed_header_meter([(i, [4, 4]) for i in range(9)], 14) is None          # 9 of 14 is under two thirds: never
    assert TMC.agreed_header_meter([(0, [9, 8]), (0, [9, 8]), (1, [9, 8])], 4) is None   # one vote per staff: 2 of 4, never 3
    assert TMC.agreed_header_meter([(i, "9/8") for i in range(14)], 14) is None          # not a pair: no read


def test_rule1_the_header_meter_holds_the_horns_nine(on):
    log, binary = _load()
    n = G.gather_text_meter_claims(log, 1, binary)
    rows = {r.subject.to_key(): r for r in _claims(log, TMC.SOURCE_METER)}
    assert n == 3 and set(rows) == {"staff/1/0/4", "staff/1/0/5", "staff/1/0/6"}
    horn = rows["staff/1/0/5"]
    d = horn.detail
    assert d["owner"] == "meter" and d["standing"] == "READ" and d["unit"] == "area" and d["cell"] == 0
    assert d["agreed"]["value"] == [9, 8] and d["form"] == "stacked_pair"
    assert d["boxes_inside"][NINE]["ink_share_inside"] >= 0.95                     # the 9's own ink lies in the numerals' area
    for k in EIGHT:
        assert d["boxes_inside"][k]["ink_share_inside"] >= 0.95
    # the area is the numerals' measured ink (2.177): about two spaces wide, the staff's height -- never the cell, never the key
    sp = (1876 - 1745) / 4.5
    assert (horn.value[2] - horn.value[0]) < 2.8 * sp
    # NEVER a box beside the column: the Horn's first real note (glyph/1/0/5/0/14, the C4 after the meter) holds nothing inside it
    assert d["boxes_inside"].get("glyph/1/0/5/0/14", {"ink_share_inside": 0.0})["ink_share_inside"] < 0.5


def test_rule1_never_where_the_meter_object_claimed_the_head(on):
    log, binary = _load()
    log.observe(Subject.from_key("staff/1/0/4"), Q.CLAIMED_AREA, [871.0, 1551.0, 927.0, 1682.0], reader="cv_claimed_area", frame="cell0", cell=0,
                owner="meter", unit="area", standing="READ")
    assert G.gather_text_meter_claims(log, 1, binary) == 0


def test_rule1_never_without_agreeing_reads(on):
    log, binary = _load()
    log2 = Log()
    for r in log.all_rows():
        if getattr(r, "quantity", None) in (Q.METER_TEMPLATE, Q.METER_OCR):
            continue                                   # the header reads are the witness: without them nothing is claimed
        if hasattr(r, "value"):
            log2.observe(r.subject, r.quantity, r.value, reader=r.reader, frame=r.frame, **dict(r.detail or {}))
    assert G.gather_text_meter_claims(log2, 1, binary) == 0


def test_rule2_the_echo_holds_the_e_of_cresc(on):
    log, binary = _load()
    n = G.gather_text_word_echo_claims(log, 1, binary)
    rows = _claims(log, TMC.SOURCE_ECHO)
    assert n == len(rows) >= 1
    cello = [r for r in rows if r.value[1] > 6690 and r.value[3] < 6740]
    assert len(cello) == 1
    d = cello[0].detail
    assert d["owner"] == "word" and d["standing"] == "READ" and d["scope"] == "system"
    assert d["boxes_inside"][E_OF_CRESC]["ink_share_inside"] >= 0.9


def test_rule2_never_a_piece_bigger_than_a_letter_nor_outside_the_place():
    """The real crop: the hairpins printed just above the cello's cresc. (one piece each, wider than a letter) are never the word's; every letter piece
    lies in the echo's place."""
    log, binary = _load()
    place = [1745.0, 6699.0, 1916.0, 6734.0]
    sp = (6880.0 - 6767.0) / 4.0
    mask, (ox, oy), counts = TMC.letter_mask(binary, place, sp, [], 3.0)
    ys, xs = np.nonzero(mask)
    assert counts["letters"] >= 5 and len(ys)
    assert (ys + oy).min() >= place[1] - TMC.PLACE_PAD_SPACES * sp - 1
    assert (ys + oy).max() <= place[3] + TMC.PLACE_PAD_SPACES * sp + 1
    # the crescendo hairpin above (page y 6667-6693) is not on the mask
    assert not mask[max(0, 6667 - oy):6693 - oy, :].any()


def test_letter_size_is_word_inks():
    assert TMC.LETTER_MAX_H_SPACES == WI.LETTER_MAX_H_SPACES and TMC.LETTER_MAX_W_SPACES == WI.LETTER_MAX_W_SPACES


# ───────────── the product runs them: `gather.gather()` at its defaults ─────────────

def _default_gather(monkeypatch, switch):
    """`gather.gather()` itself on the real fixture, every flag at its default but this lane's switch: the page's saved rows stand on the log, every OTHER `gather_*` reader of the
    package is replaced by one that files nothing (they need the detector, the OCR and the cells), and the two readers of this lane run as they are, from wherever `gather()` calls them."""
    import importlib
    import os
    import pkgutil
    from unittest import mock
    import tools.omr.staged as SP
    from tools.omr.staged import header_ink as HI
    for k in [k for k in os.environ if k.startswith("OMR_")]:
        monkeypatch.delenv(k)
    if switch is not None:
        monkeypatch.setenv(TMC.ENV, switch)
    log, binary = _load()
    ours = ("gather_text_meter_claims", "gather_text_word_echo_claims")
    for mi in [None] + [m for m in pkgutil.iter_modules(SP.__path__) if not m.ispkg and m.name not in ("check", "flow_map", "wiring", "reach")]:
        try:
            m = G if mi is None else importlib.import_module("tools.omr.staged." + mi.name)
        except Exception:                                      # a module that does not import here is not one gather() calls
            continue
        for n, v in list(vars(m).items()):
            if (n.startswith("gather_") or n == "file_one_claims") and n not in ours and callable(v) and getattr(v, "__module__", None) == m.__name__:
                monkeypatch.setattr(m, n, lambda *a, **k: mock.MagicMock())
    monkeypatch.setattr(HI, "_page_map", lambda pws: None)      # no page strokes here: the companion rows are the page read's own test
    pws = mock.MagicMock(name="pws")
    pws.page.page_index, pws.page.binary = 1, binary
    G.gather([(pws, [mock.MagicMock(name="cell")])], log=log)
    return log


def test_a_default_gather_files_both_text_claims(monkeypatch):
    """ROADMAP 2.707 round 2: `OMR_GATHER_LEDGER` is ON by default, so `gather()` runs the page-wide pass through `page_pass.run_page_pass`; round 1 called the two readers only on the
    old call lines and no gather ever ran them (this test finds 0 rows on d49dd44ce). Set to 0: the same run files neither."""
    log = _default_gather(monkeypatch, None)
    assert {r.subject.to_key() for r in _claims(log, TMC.SOURCE_METER)} == {"staff/1/0/4", "staff/1/0/5", "staff/1/0/6"}
    assert any(E_OF_CRESC in (r.detail.get("boxes_inside") or {}) for r in _claims(log, TMC.SOURCE_ECHO))


def test_a_default_gather_files_neither_with_the_switch_at_zero(monkeypatch):
    log = _default_gather(monkeypatch, "0")
    assert not _claims(log, TMC.SOURCE_METER) and not _claims(log, TMC.SOURCE_ECHO)
