"""ROADMAP 2.378 stage 6n -- A HAIRPIN IS FILED ONCE, FOR THE STAFF ABOVE IT (STAGED GATHER; flag `OMR_HAIRPIN_STAFF_ABOVE`, default ON since 2026-12-07).

The rule, as a musician says it (page-facts; Sean 2026-10-31, 2026-11-02, 2026-12-07: *"hairpins are always on the bottom of a staff, always under a staff"*): a hairpin sits UNDER its
staff and is owned by the staff ABOVE it; never by the staff below, never by the notes nearest. The staff below's crop still cuts the wedge's arms into strokes, and those strokes stay
the hairpin's -- the staff below never reads them as a note, rest or beam -- but they ride on the ONE row of the wedge, not on a second row of their own.

The control is REAL: `fixtures/hairpin_rows_brahms_p8_2_378_s6n.json`, cut by `benchmarks/claim-order-2026-12/stage6n_fixture.py` from the saved Brahms p8 page -- all 79 hairpin claim
rows of its 42 hairpins (37 of them filed as two rows), the staff each wedge was read under, and the 134 cell strokes the rows name. It is built to FAIL on a filing that drops the
row of any staff but the first (`test_a_wedge_only_the_staff_below_cut_is_not_dropped`) or that loses the lower staff's strokes (`test_the_staff_below_still_owns...`).
"""
from __future__ import annotations

import collections
import json
import pathlib

import pytest

from tools.omr.staged import gather as G
from tools.omr.staged import hairpin_reach as HR
from tools.omr.staged import record as R
from tools.omr.staged.adjudicators import stroke_owner as ASO
from tools.omr.staged.record import Log, Q, READERS, Scope, Subject

FIX = json.loads(pathlib.Path(__file__).with_name("fixtures").joinpath("hairpin_rows_brahms_p8_2_378_s6n.json").read_text())


def _stroke_log() -> Log:
    log = Log()
    for s in FIX["strokes"]:
        link = s["page_stroke"]
        extra = {"page_stroke": link} if link is not None else {}
        log.observe(Subject.from_key(s["subject"]), Q.STROKE, s["value"], reader=READERS.CV_STROKE, frame="cell:%s" % s["subject"].split("/")[5], **extra)
    return log


def _hairpins():
    """`{owner_row: (wedge subject, per_staff, shares, px_tot, crossings)}` -- what `gather_hairpin_claim` holds for each wedge."""
    out = {}
    for r in FIX["claim_rows"]:
        _, p, s, t = r["subject"].split("/")
        h = (int(p), int(s), int(t))
        w = Subject.from_key(FIX["wedges"][r["owner_row"]]["subject"])
        ent = out.setdefault(r["owner_row"], (w, {}, {}, {}, {}))
        ent[1][h] = r["value"]
        ent[2][h] = r["shares"]
        if r["pixels"]:
            ent[3][h] = r["pixels"]
        ent[4][h] = r["crossings"]
    return out


def _rows(wid, on, log=None, page_ink=True, drop=()):
    w, per_staff, shares, px, cr = _hairpins()[wid]
    per_staff = {h: v for h, v in per_staff.items() if h not in drop}
    extras = G.hairpin_page_ink_fields(log or _stroke_log(), per_staff) if page_ink else {}
    return G.hairpin_claim_rows(w, per_staff, extras, shares, px, cr, staff_above_on=on, page_ink_on=page_ink)


def _above(w):
    return (w.page, w.system, w.staff)


class TestTheRealPage:
    def test_the_staff_the_wedge_was_read_under_is_the_staff_above_by_the_page_ink(self):
        """Who says it is the staff above: the page. The wedge's ink top lies below that staff's bottom line and below no other staff's, and that staff is the first of its rows."""
        for wid, (w, per_staff, *_r) in _hairpins().items():
            bb = FIX["wedges"][wid]["bbox_page_px"]
            lines = {int(k.split("/")[3]): max(v) for k, v in FIX["staff_lines"].items() if k.startswith("staff/%d/%d/" % (w.page, w.system))}
            above = max(t for t, bottom in lines.items() if bottom < bb[1])
            assert above == w.staff == min(h[2] for h in per_staff)

    def test_the_real_page_has_the_doubling(self):
        assert len(_hairpins()) == 42
        assert sum(len(v[1]) for v in _hairpins().values()) == 79
        assert collections.Counter(len(v[1]) for v in _hairpins().values()) == {2: 37, 1: 5}


class TestOnFilesOnceOnTheStaffAbove:
    def test_one_row_per_hairpin_and_it_is_the_staff_above(self):
        total = 0
        for wid, (w, per_staff, *_r) in _hairpins().items():
            rows, folded, not_filed = _rows(wid, True)
            assert len(rows) == 1 and not not_filed
            assert rows[0][0] == _above(w) and rows[0][1] == per_staff[_above(w)]
            assert folded == len(per_staff) - 1
            total += len(rows)
        assert total == 42                                          # 79 rows OFF

    def test_no_row_is_filed_for_the_staff_below(self):
        for wid, (w, per_staff, *_r) in _hairpins().items():
            below = {h for h in per_staff if h != _above(w)}
            assert not ({r[0] for r in _rows(wid, True)[0]} & below)

    def test_the_lower_staffs_strokes_ride_on_the_one_row_none_lost(self):
        for wid, (w, per_staff, *_r) in _hairpins().items():
            (home, got, fields), = _rows(wid, True)[0]
            if len(per_staff) == 1:
                assert "also" not in fields["own"]                  # one staff's crop cut it: nothing to fold
                continue
            also = fields["own"]["also"]
            assert set(also) == {"%d/%d/%d" % h for h in per_staff if h != home}
            for h, v in per_staff.items():
                if h != home:
                    assert also["%d/%d/%d" % h]["strokes"] == v
            assert fields["n_strokes"] == sum(len(v) for v in per_staff.values())

    def test_the_page_ink_is_still_named_once_and_is_what_the_two_rows_named(self):
        log = _stroke_log()
        for wid in _hairpins():
            off_rows = _rows(wid, False, log)[0]
            named_off = [i for _h, _g, f in off_rows for i in f["page_extra"].get("page_strokes") or ()]
            (_h, _g, f), = _rows(wid, True, log)[0]
            assert f["page_extra"]["page_strokes"] == named_off
            assert "page_strokes_named_on" not in f["page_extra"]

    def test_with_the_page_ink_flag_off_the_folded_row_names_no_page_strokes(self):
        (_h, _g, f), = _rows(next(iter(_hairpins())), True, page_ink=False)[0]
        assert "page_strokes" not in f["page_extra"] and f["page_extra"]["staves"]


class TestAWedgeIsNeverInventedAHomeOrDropped:
    def _two_row_wedge(self):
        return next(wid for wid, v in _hairpins().items() if len(v[1]) == 2)

    def test_a_wedge_only_the_staff_below_cut_is_not_dropped(self):
        """The control that can fail: the staff above's crop cut nothing of this real wedge, so the only filing is the staff below's. It is filed exactly as OFF files it, and counted."""
        wid = self._two_row_wedge()
        w = _hairpins()[wid][0]
        rows, folded, not_filed = _rows(wid, True, drop=(_above(w),))
        off_rows, _f, off_nf = _rows(wid, False, drop=(_above(w),))
        assert not_filed is True and folded == 0 and not off_nf
        assert [(h, g) for h, g, _f in rows] == [(h, g) for h, g, _f in off_rows] and len(rows) == 1
        assert rows[0][0] != _above(w)                              # filed on the staff below as today; the count says it was not given a home

    def test_a_wedge_one_staff_cut_is_filed_as_it_is_today(self):
        for wid, v in _hairpins().items():
            if len(v[1]) == 1:
                assert _rows(wid, True)[0] == _rows(wid, False)[0] and _rows(wid, True)[2] is False


class TestOffIsToday:
    def test_off_files_one_row_per_staff_as_the_6m_filing_does(self):
        for wid, (w, per_staff, *_r) in _hairpins().items():
            rows, folded, not_filed = _rows(wid, False)
            assert [(h, g) for h, g, _f in rows] == sorted(per_staff.items()) and folded == 0 and not_filed is False
            assert all("also" not in f["own"] for _h, _g, f in rows)

    def test_on_is_the_default_and_the_deny_list_disables(self, monkeypatch):
        monkeypatch.delenv(HR.STAFF_ABOVE_ENV, raising=False)
        assert HR.staff_above_enabled() is True
        for off in ("0", "", "off", "no", "false"):
            monkeypatch.setenv(HR.STAFF_ABOVE_ENV, off)
            assert HR.staff_above_enabled() is False, off
        monkeypatch.setenv(HR.STAFF_ABOVE_ENV, "1")
        assert HR.staff_above_enabled() is True
        monkeypatch.setenv(HR.ENV, "0")
        assert HR.staff_above_enabled() is False                    # no hairpin reach, no hairpin claim to file


class _Ev:
    """The part of `Evidence` `stroke_owner._hairpin_claims` reads: `rows` and the raw `log`."""

    def __init__(self, log):
        self.log = log

    def rows(self, quantity, *, scope=Scope.EXACT, subject=None):
        return self.log.rows(quantity, subject, scope=scope)


def _file(log, wid, on):
    w, per_staff, shares, px, cr = _hairpins()[wid]
    rows, _f, _n = G.hairpin_claim_rows(w, per_staff, {}, shares, px, cr, staff_above_on=on, page_ink_on=False)
    for h, got, fields in rows:
        log.observe(R.staff(*h), Q.CLAIMED_AREA, got, reader=READERS.CV_CLAIMED_REGISTER, frame="page", owner=HR.OWNER, owner_row=wid, unit="ink", scope="page_hairpin",
                    standing="READ", shares=shares[h], **fields["own"])


def _covers(log, h, cell):
    got = ASO._hairpin_claims(_Ev(log), R.cell(h[0], h[1], h[2], cell))
    return sorted(o for c in got for o in c.covers)


class TestTheStaffBelowStillOwnsItsStrokesOfTheWedge:
    def test_every_cell_of_every_staff_claims_the_same_strokes_ON_as_OFF(self, monkeypatch):
        monkeypatch.setenv(HR.STAFF_ABOVE_ENV, "1")
        seen = 0
        for wid, (w, per_staff, *_r) in _hairpins().items():
            off, on = Log(), Log()
            _file(off, wid, False)
            _file(on, wid, True)
            for h, v in per_staff.items():
                for cell in sorted({q[0] for q in v}):
                    want = sorted(q[1] for q in v if q[0] == cell)
                    assert _covers(off, h, cell) == want
                    assert _covers(on, h, cell) == want, (wid, h, cell)
                    seen += 1
        assert seen > 79 // 2

    def test_the_lower_staffs_cells_have_the_claim_and_it_is_not_the_upper_staffs(self, monkeypatch):
        """Control: the strokes are given to the cell of the staff that cut them, not to a same-numbered cell of another staff."""
        monkeypatch.setenv(HR.STAFF_ABOVE_ENV, "1")
        wid = next(wid for wid, v in _hairpins().items() if len(v[1]) == 2)
        w, per_staff, *_r = _hairpins()[wid]
        on = Log()
        _file(on, wid, True)
        below = next(h for h in per_staff if h != _above(w))
        cell = per_staff[below][0][0]
        other = (below[0], below[1], below[2] + 5)                  # a staff the wedge never touched
        assert _covers(on, below, cell)
        assert _covers(on, other, cell) == []

    def test_the_folded_claim_is_not_read_with_the_flag_off(self, monkeypatch):
        wid = next(wid for wid, v in _hairpins().items() if len(v[1]) == 2)
        w, per_staff, *_r = _hairpins()[wid]
        on = Log()
        monkeypatch.setenv(HR.STAFF_ABOVE_ENV, "1")
        _file(on, wid, True)
        monkeypatch.setenv(HR.STAFF_ABOVE_ENV, "0")
        below = next(h for h in per_staff if h != _above(w))
        assert _covers(on, below, per_staff[below][0][0]) == []     # the OFF reader ignores `also`: the flag is one switch for the filing AND its reader
