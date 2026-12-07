"""ROADMAP 2.378 stage 6m -- A HAIRPIN'S INK IS FILED ONCE (STAGED GATHER; flag `OMR_HAIRPIN_PAGE_INK`, default ON since 2026-12-07).

The rule, as a musician says it: a hairpin is one mark, so its ink is named once, however many staves' crops cut it; never the same ink under two claims. A wedge between two
staves is NOT given to either staff here (its owner is ADJUDICATE's, its notes ROADMAP 2.223's): both staves stay on the row as candidates.

The control is REAL: `fixtures/hairpin_rows_brahms_p8_2_378_s6m.json`, cut by `benchmarks/claim-order-2026-12/stage6m_fixture.py` from the saved Brahms p8 page -- all 79 hairpin
claim rows of its 42 hairpins (37 of them filed as two rows) and the 134 cell strokes they name with the page stroke each lies on. It is built to FAIL on the 6k filing (each row
names its own staff's page strokes: `_filed_as_6k`): 42 page strokes named twice there, none now.
"""
from __future__ import annotations

import collections
import json
import pathlib

from tools.omr.staged import gather as G
from tools.omr.staged.record import Log, Q, Subject, READERS

FIX = json.loads(pathlib.Path(__file__).with_name("fixtures").joinpath("hairpin_rows_brahms_p8_2_378_s6m.json").read_text())


def _log() -> Log:
    log = Log()
    for s in FIX["strokes"]:
        link = s["page_stroke"]
        extra = {"page_stroke": link} if link is not None else {}
        log.observe(Subject.from_key(s["subject"]), Q.STROKE, s["value"], reader=READERS.CV_STROKE, frame="cell:%s" % s["subject"].split("/")[5], **extra)
    return log


def _hairpins():
    """`{owner_row: {(page, system, staff): [[cell, ordinal], ...]}}` -- what `gather_hairpin_claim` holds as `per_staff` for each wedge."""
    out = collections.defaultdict(dict)
    for r in FIX["claim_rows"]:
        _, p, s, t = r["subject"].split("/")
        out[r["owner_row"]][(int(p), int(s), int(t))] = r["value"]
    return out


def _filed_as_6k(log, per_staff):
    """The 6k filing: each row names the page strokes its own staff's arm strokes lie on."""
    return {h: {"page_strokes": G.hairpin_page_strokes(log, h, got)[0]} for h, got in per_staff.items()}


def _named_more_than_once(fields_of):
    """(page strokes named by a hairpin claim row in more than one row of ONE hairpin, distinct page strokes named, hairpins, rows)."""
    log, twice, distinct, rows = _log(), 0, set(), 0
    hp = _hairpins()
    for per_staff in hp.values():
        seen = collections.Counter()
        for fields in fields_of(log, per_staff).values():
            rows += 1
            for i in fields.get("page_strokes") or ():
                seen[i] += 1
        twice += sum(1 for n in seen.values() if n > 1)
        distinct |= set(seen)
    return twice, len(distinct), len(hp), rows


class TestTheInkIsNamedOnce:
    def test_the_real_page_has_the_doubling_the_6k_filing_makes(self):
        """The control can fail: on the 6k filing the saved page's wedges name 42 page strokes in two rows."""
        twice, distinct, hairpins, rows = _named_more_than_once(_filed_as_6k)
        assert (hairpins, rows, distinct) == (42, 79, 65)
        assert twice == 42

    def test_every_page_stroke_a_hairpin_names_is_named_by_exactly_one_row(self):
        twice, distinct, hairpins, rows = _named_more_than_once(G.hairpin_page_ink_fields)
        assert twice == 0
        assert (hairpins, rows, distinct) == (42, 79, 65)           # the same 65 strokes as the 6k filing: nothing lost, nothing added

    def test_across_the_whole_page_no_stroke_is_named_by_two_hairpins_either(self):
        log, owners = _log(), collections.defaultdict(set)
        for hid, per_staff in _hairpins().items():
            for fields in G.hairpin_page_ink_fields(log, per_staff).values():
                for i in fields.get("page_strokes") or ():
                    owners[i].add(hid)
        assert owners and all(len(v) == 1 for v in owners.values())

    def test_the_union_is_what_the_6k_filing_named_over_all_rows(self):
        log = _log()
        for per_staff in _hairpins().values():
            old = {i for f in _filed_as_6k(log, per_staff).values() for i in f["page_strokes"]}
            new = [i for f in G.hairpin_page_ink_fields(log, per_staff).values() for i in f.get("page_strokes") or ()]
            assert sorted(new) == sorted(old) and len(new) == len(set(new))


class TestTheRowsAreOtherwiseWhatTheyWere:
    def test_the_per_staff_rows_stay_one_per_staff_and_the_cell_strokes_are_not_touched(self):
        log = _log()
        for per_staff in _hairpins().values():
            before = {h: [list(x) for x in v] for h, v in per_staff.items()}
            fields = G.hairpin_page_ink_fields(log, per_staff)
            assert set(fields) == set(per_staff)                     # one row per staff, as filed OFF
            assert per_staff == before                               # the helper reads the arm strokes, never edits them

    def test_the_first_staff_names_the_ink_and_the_other_says_where(self):
        log = _log()
        two = [ps for ps in _hairpins().values() if len(ps) == 2]
        assert len(two) == 37
        for per_staff in two:
            first, second = sorted(per_staff)
            f = G.hairpin_page_ink_fields(log, per_staff)
            assert "page_strokes" in f[first] and "page_strokes" not in f[second]
            assert f[second]["page_strokes_named_on"] == list(first)
            assert f[first]["staves"] == f[second]["staves"] == [list(first), list(second)]      # both candidate staves stay on the rows; none is chosen

    def test_a_wedge_one_staff_sees_names_its_strokes_and_has_no_pointer(self):
        log = _log()
        one = [ps for ps in _hairpins().values() if len(ps) == 1]
        assert len(one) == 5
        for per_staff in one:
            (h, got), = per_staff.items()
            f = G.hairpin_page_ink_fields(log, per_staff)[h]
            assert f["page_strokes"] == G.hairpin_page_strokes(log, h, got)[0]
            assert "staves" not in f and "page_strokes_named_on" not in f

    def test_a_stroke_with_no_link_stays_on_its_own_row_and_is_not_filled_in(self):
        log = _log()
        bad = None
        for per_staff in _hairpins().values():
            for h, got in per_staff.items():
                if G.hairpin_page_strokes(log, h, got)[1]:
                    bad = (per_staff, h)
        assert bad is not None                                      # the saved page has one such stroke
        per_staff, h = bad
        f = G.hairpin_page_ink_fields(log, per_staff)
        assert f[h]["page_strokes_unlinked"] == G.hairpin_page_strokes(log, h, per_staff[h])[1]
        assert sum(len(x.get("page_strokes_unlinked", ())) for x in f.values()) == len(f[h]["page_strokes_unlinked"])
