"""ROADMAP 2.687 round 4 -- the count read at a decided stem's free end on the page (change 1), two fixes found on the Brahms page-4 proof read
(STAGED; `note_stems.tip_count`, `note_stems.tip_meets_claimed_ink`, `adjudicators/rhythm._PageTipRow`, `rhythm._stem_tip_flag_ink`).

Every value here is REAL: the readings the record kept at two of Sean's bars (Breitkopf page 4, Contrabass bars 77 and 78, his "G3/8" and
"Ab2/4"), and one Litolff page-9 head whose page beam reading is merely open.  Each test says what it can fail on (CLAUDE.md rule 7).
"""
from __future__ import annotations

import pytest

from tools.omr.staged import note_stems as NS
from tools.omr.staged.adjudicators import rhythm as RH


class _Row:
    def __init__(self, rid, tip, free):
        self.id = rid
        self.detail = {"tip": tip, "free": free}


#: Brahms p4, Contrabass bar 77, G3 eighth (his G3/8), its down stem's free end as the page read it (whole-page note_ink, round 4)
G3_TIP = {"kind": "flag", "hooks": 1, "line_runs_on": 0,
          "bands": [{"side": "right", "rows": [7092, 7104], "kind": "hook", "thick_sp": 0.47, "run_sp": 1.16, "met": []}]}
#: Brahms p4, Contrabass bar 78, Ab2 quarter (his Ab2/4): the cell's count of its stem, the page beam reader's reading kept beside it
AB2_CELL = {"stems": [{"stem": 42, "side": "up", "certain": 0, "possible": 0, "page_beam": None,
                       "page_beam_cannot_tell": {"state": "narrowed", "certain": 0, "possible": 1, "why": "claimed_ink_at_tip", "tip_y": 7009}}]}
#: Litolff p9 glyph/9/0/3/4/5: a page beam reading that is only OPEN (no other mark's ink), beside a stem read with one beam
OPEN_CELL = {"stems": [{"stem": 15, "side": "up", "certain": 0, "possible": 0, "page_beam": None,
                        "page_beam_cannot_tell": {"state": "narrowed", "certain": 2, "possible": 3, "why": "open", "tip_y": 1185}},
                       {"stem": 12, "side": "down", "certain": 1, "possible": 1, "page_beam": {"state": "read", "certain": 1, "possible": 1, "why": "", "tip_y": 1358},
                        "page_beam_cannot_tell": None}]}


#: Litolff p9 glyph/9/1/9/7/8, Viola bar 295 (his "D3+F3/8*2 ..."): the head's stem goes up with a real beam; the claimed ink is at the down stem
VIOLA_295_CELL = {"stems": [{"side": "up", "certain": 1, "possible": 1, "page_beam_cannot_tell": None},
                            {"side": "down", "certain": 0, "possible": 0, "page_beam_cannot_tell": {"state": "narrowed", "why": "claimed_ink_at_tip"}}]}


def _count(tip):
    return NS.tip_count({"outcome": "decided"}, [({"stem": 1362}, _Row("obs:1", tip, "bottom"))])


def test_a_flag_read_at_the_decided_stems_end_is_a_sure_flag():
    """The G3's flag, read on the page at its own stem's free end, was held as unsure and the note written a blue quarter (his eighth).  Fails
    when the page's flag is not sure, or when a flag whose stem's line runs on past the end (a ledger line, a word) is made sure."""
    row = RH._PageTipRow(_count(G3_TIP))
    assert row.value is True and row.detail["hooks"] == 1 and row.detail.get("why") == "shaped" and row.detail.get("witness") == "shape"
    runs_on = RH._PageTipRow(_count(dict(G3_TIP, line_runs_on=1)))
    assert runs_on.value is True and runs_on.detail.get("why") is None
    bare = RH._PageTipRow(_count({"kind": "bare", "line_runs_on": 0}))
    assert bare.value is False and bare.detail.get("why") is None


def test_another_marks_ink_at_the_tip_is_never_a_beam_from_the_page():
    """The Ab2: a slur from the next note crosses its stem's free end; the page beam reader found that claimed ink at the tip, the stem reader
    took it for a beam.  Fails when that tip is not set aside, or when a reading that is merely open (no other mark's ink) is."""
    assert NS.tip_meets_claimed_ink(AB2_CELL, ["up"]) is True
    assert NS.tip_meets_claimed_ink(OPEN_CELL, ["up", "down"]) is False
    assert NS.tip_meets_claimed_ink(VIOLA_295_CELL, ["up"]) is False        # the claimed ink is at the OTHER stem's tip
    assert NS.tip_meets_claimed_ink(AB2_CELL, []) is False                  # no side read: nothing set aside
    assert NS.tip_meets_claimed_ink(None, ["up"]) is False and NS.tip_meets_claimed_ink({"state": "silent"}, ["up"]) is False


def test_a_beam_at_the_tip_is_no_answer_about_a_flag(monkeypatch):
    """A band at the stem's end is a beam's reading: asked about a flag it says nothing ("cannot tell" never made "no flag", rule 8).  Fails when
    a beam-kind page count answers the flag question, or when a flag count stops answering it."""
    monkeypatch.setenv(NS.ENV_JOIN, "1")
    beam = _count({"kind": "beam", "levels": 1, "line_runs_on": 1})
    monkeypatch.setattr(RH, "_page_stem_tips", lambda ev, whole=False: {"count": beam})
    assert RH._stem_tip_flag_ink(None, None, (), "up") == (None, ())            # both ways: 2.714 ON (default) and OFF
    monkeypatch.setenv("OMR_FLAGS_COUNTED_FROM_THEIR_OWN_INK", "0")            # a page FLAG count answers only with 2.714 off; ON, flag_strokes owns the count
    assert RH._stem_tip_flag_ink(None, None, (), "up") == (None, ())
    flag = _count(G3_TIP)
    monkeypatch.setattr(RH, "_page_stem_tips", lambda ev, whole=False: {"count": flag})
    got, rows = RH._stem_tip_flag_ink(None, None, (), "down")
    assert got is True and rows[0].detail["why"] == "shaped"
