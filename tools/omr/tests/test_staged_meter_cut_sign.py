"""ROADMAP 2.528 (flag `OMR_METER_CUT_SIGN`, default OFF): a cut-time sign printed once on every staff of a movement's opening.

The rows are the REAL measurements of Mozart 40 / Baerenreiter p0 system 0 (`benchmarks/meter-cut-sign-2528-2026-12/
real_rows_mozart_p0_s0.json`, from `probe.py` over the print): nine staves whose best `C` match scores 0.447-0.512, two of which
cleared the template reader's 0.50 floor (and read `C|`), seven that did not; every one carries the stroke (fill 1.00) at one place.
"""
from __future__ import annotations

import json
import pathlib

import pytest

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Outcome, Q, READERS

ROWS = json.loads((pathlib.Path(__file__).resolve().parents[3] / "benchmarks" / "meter-cut-sign-2528-2026-12"
                   / "real_rows_mozart_p0_s0.json").read_text())


@pytest.fixture(autouse=True)
def _flag_on(monkeypatch):
    monkeypatch.setenv("OMR_METER_CUT_SIGN", "1")


def _system(rows=ROWS, n_staves=9, system=(0, 0), earlier_system=False, mutate=None):
    """A log holding the given staves' cut-sign rows (and the template reader's own rows where it cleared), decided on `system`."""
    log = Log()
    sysj = R.system(*system)
    log.record(adjudicate.Verdict(id=log._next_id("vrd"), subject=sysj, quantity=Q.SYSTEM_STAFF_COUNT, outcome=Outcome.DECIDED,
                                  value=n_staves, decider="t", reason="counted"))
    if earlier_system:
        log.observe(R.staff(0, 0, 0), Q.METER_TEMPLATE, (2, 2), reader=READERS.TEMPLATE, frame="header_window", score=0.7, raw="C|")
    for row in rows:
        sub = R.staff(system[0], system[1], row["staff"])
        fill = row["fill"]
        value = "cut" if fill >= 0.75 else "plain"
        det = dict(fill=fill, x_page=row["x_page"], space_page_px=row["space_page_px"], cleared=row["cleared"],
                   best_is_c=True)
        if mutate:
            value, det = mutate(row, value, det)
        log.observe(sub, Q.METER_CUT_SIGN, value, reader=READERS.TEMPLATE, frame="header_window", score=row["score"], **det)
        if row["cleared"]:
            log.observe(sub, Q.METER_TEMPLATE, (2, 2), reader=READERS.TEMPLATE, frame="header_window", score=row["score"], raw="C|")
    log.freeze()
    adjudicate._ensure_decisions()
    return adjudicate.adjudicate_one(log, adjudicate.REGISTRY[Q.METER], sysj)


def test_mozart_opening_reads_cut_time_from_the_sign():
    v = _system()
    assert v.outcome is Outcome.DECIDED
    assert (v.value["numerator"], v.value["denominator"], v.value["raw"]) == (2, 2, "C|")
    assert v.reason == "voted"
    assert v.detail["read_by"] == "cut_sign_at_one_place"
    assert v.detail["n_staves_cut"] == 9 and v.detail["n_cleared_the_floor"] == 2


def test_flag_off_is_the_strict_reading_unchanged(monkeypatch):
    monkeypatch.setenv("OMR_METER_CUT_SIGN", "0")
    v = _system()
    assert v.outcome is Outcome.ABSTAINED and v.reason == "too_few_staves_read_it"
    assert v.detail["n_staves_spoke"] == 2 and v.detail["n_staves_on_system"] == 9


def test_the_form_never_comes_from_the_bars():
    """The two cleared staves are the template reader's own `C|`; with the sign unread, no bar sum may supply 2/2 or 4/4."""
    v = _system(rows=[r for r in ROWS if not r["cleared"]][:6])
    assert v.outcome is Outcome.ABSTAINED


def test_no_staff_that_cleared_the_floor_means_no_read():
    rows = [dict(r, cleared=False) for r in ROWS]
    v = _system(rows=[r for r in rows])
    # the strict rows are gone too (none cleared): near-misses alone never decide a meter
    assert v.outcome is Outcome.ABSTAINED


def test_a_minority_of_staves_is_not_a_meter():
    v = _system(rows=[r for r in ROWS if r["staff"] in (5, 6, 7, 8)], n_staves=9)   # 4 of 9: two cleared the floor, two did not
    assert v.outcome is Outcome.ABSTAINED


def test_one_staff_showing_a_plain_C_at_that_place_makes_the_page_disagree_with_itself():
    def plain_on_one(row, value, det):
        if row["staff"] == 3:
            return "plain", dict(det, fill=0.0)
        return value, det
    v = _system(mutate=plain_on_one)
    assert v.outcome is Outcome.ABSTAINED
    # the abstention names the staff: it is a place to look, never a silent 4/4
    assert "staff/0/0/3" in str(v.detail)


def test_a_later_system_is_not_this_rules_to_read():
    """The movement's opening prints the meter; a later system's stray stroke-bearing C staves are never read as one (they carry)."""
    v = _system(system=(0, 1), earlier_system=True)
    assert not (v.outcome is Outcome.DECIDED and v.detail.get("read_by") == "cut_sign_at_one_place")


def test_signs_that_do_not_stand_at_one_place_are_not_one_sign():
    def spread(row, value, det):
        return value, dict(det, x_page=row["x_page"] + 40.0 * row["staff"])
    v = _system(mutate=spread)
    assert v.outcome is Outcome.ABSTAINED


BRAHMS = json.loads((pathlib.Path(__file__).resolve().parents[3] / "benchmarks" / "meter-cut-sign-2528-2026-12"
                     / "real_rows_brahms_controls.json").read_text())


def _brahms_system(rows):
    """Brahms 1 / Breitkopf's own rows (a plain-C system, p45; a cut-time system, p79) decided as a movement's OPENING with the flag ON."""
    log = Log()
    sysj = R.system(0, 0)
    log.record(adjudicate.Verdict(id=log._next_id("vrd"), subject=sysj, quantity=Q.SYSTEM_STAFF_COUNT, outcome=Outcome.DECIDED,
                                  value=len(rows), decider="t", reason="counted"))
    for i, row in enumerate(rows):
        sub = R.staff(0, 0, i)
        log.observe(sub, Q.METER_CUT_SIGN, "cut" if row["fill"] >= 0.75 else "plain", reader=READERS.TEMPLATE, frame="header_window",
                    score=row["score"], fill=row["fill"], x_page=row["x_page"], space_page_px=row["space_page_px"],
                    cleared=row["cleared"], best_is_c=row["best_is_c"])
        if row["read"]:
            raw = row["read"][0]
            log.observe(sub, Q.METER_TEMPLATE, (2, 2) if raw == "C|" else (4, 4), reader=READERS.TEMPLATE, frame="header_window",
                        score=row["read"][1], raw=raw)
    log.freeze()
    adjudicate._ensure_decisions()
    return adjudicate.adjudicate_one(log, adjudicate.REGISTRY[Q.METER], sysj)


def test_a_plain_C_system_stays_common_time():
    """Real: Brahms p45 system 0 prints a plain C (15 staves read it; one stray stroke-bearing match). The rule must say nothing."""
    v = _brahms_system(BRAHMS["brahms_p45_s0_plain_C"])
    assert v.outcome is Outcome.DECIDED
    assert v.value["raw"] == "C" and v.value["denominator"] == 4
    assert v.detail.get("read_by") != "cut_sign_at_one_place"


def test_a_cut_system_the_strict_reader_already_reads_is_read_the_same_way():
    v = _brahms_system(BRAHMS["brahms_p79_s0_cut_C"])
    assert v.outcome is Outcome.DECIDED and v.value["raw"] == "C|" and v.value["denominator"] == 2
