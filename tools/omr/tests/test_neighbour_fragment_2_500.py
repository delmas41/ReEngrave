"""ROADMAP 2.500, STAGED EXPORT (`_attach_unplaced` / `_fragment_of_another_staff`), flag `OMR_NEIGHBOUR_FRAGMENT_NOT_UNPLACED`, default OFF.

THE RULE, as a musician says it: "a mark that stands on another staff's lines says nothing about this staff's bar."
Its NEVER: not a glyph the page owner names THIS staff's, not one with ledger-line ink toward this staff, not ink nobody wrote on the other staff.

Controls are REAL glyphs of the 12-13 night record (Brahms p1 Clarinet bar 14 / Flute bar 9 pieces; a Litolff p4 piece with a ledger rung read toward its own
staff), their rows saved by `benchmarks/neighbour-fragments-2026-12/scripts/`. NOT a drawing of the case.
"""
import json
import pathlib

import pytest

from tools.omr.staged import export as E

FX = {c["frag"]: c for c in json.load(open(pathlib.Path(__file__).parent / "data" / "neighbour_fragments_2_500.json"))}
CLIPPED = "not_a_notehead:clipped_fragment"


def _rec(case, with_written=True):
    rows = [dict(r) for r in case["rows"]]
    verdicts = [dict(v) for v in case["verdicts"]]
    return E.Record({"record": {"observations": rows, "verdicts": verdicts, "abstentions": []}})


def _fates(case, with_written=True):
    f = {case["frag"]: CLIPPED}
    if case["written"] and with_written:
        f[case["written"]] = "written"
    return f


def _call(frag, with_written=True):
    case = FX[frag]
    rec = _rec(case)
    return E._fragment_of_another_staff(rec, frag, CLIPPED, _fates(case, with_written), {})


def test_flag_is_off_by_default(monkeypatch):
    monkeypatch.delenv(E.NEIGHBOUR_FRAGMENT_ENV, raising=False)
    assert E.neighbour_fragment_enabled() is False
    monkeypatch.setenv(E.NEIGHBOUR_FRAGMENT_ENV, "1")
    assert E.neighbour_fragment_enabled() is True


def test_a_piece_of_the_staff_above_written_there_is_not_this_bars():
    got = _call("glyph/1/0/2/6/22")
    assert got == {"owner": "staff/1/0/1", "how": "owner_decided"}


def test_control_it_can_fail_ink_nobody_wrote_stays_in_this_bar():
    """The same real piece, the other staff's mark not written: the ink is counted nowhere else, so it stays here."""
    assert _call("glyph/1/0/2/6/22", with_written=False) is None


def test_never_a_piece_the_page_owner_names_this_staffs():
    assert _call("glyph/1/0/0/1/30") is None


def test_never_where_ledger_line_ink_runs_to_this_staff():
    assert _call("glyph/4/1/0/14/12") is None


def test_only_a_piece_or_stroke_refusal_is_asked(monkeypatch):
    case = FX["glyph/1/0/2/6/22"]
    assert E._fragment_of_another_staff(_rec(case), case["frag"], "duration_narrowed", _fates(case), {}) is None
