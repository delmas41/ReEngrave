"""ROADMAP 2.380 -- the system's key-change decision (STAGED ADJUDICATE `Q.KEY_CHANGE`), tested through the registry so the health check sees it.

Controls are made of the shape of Brahms p10's real finding (most staves print the group, most of those read it clean, fifths +2); the real
page marks are in `test_key_change_midline_2_380.py`. A group shown on too few staves must abstain (a chord's accidentals are not a key).
"""
from __future__ import annotations

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators          # noqa: F401 -- registers
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Q, READERS


def _log(n_staves, shown, clean):
    log = Log()
    sysj = R.system(0, 0)
    log.observe(sysj, Q.SYSTEM_STAFF_COUNT, n_staves, reader=READERS.GEOMETRY, frame="system")
    for st in range(shown):
        log.observe(sysj, Q.KEY_CHANGE_GROUP, [100.0, 0.0, 130.0, 40.0], reader=READERS.CV_KEY_CHANGE, frame="cell",
                    staff=st, cell=3, clean=st < clean, why=None, naturals=3, acc="#", count=2,
                    fifths=2 if st < clean else None, fits=[], members=[], marks=[], first_note_x=140.0, space_page_px=10.0)
    return log, sysj


def _rule(log, sysj):
    ev = adjudicate.Evidence(log, sysj, adjudicate.REGISTRY[Q.KEY_CHANGE])
    return adjudicate.REGISTRY[Q.KEY_CHANGE].fn(ev)


def test_a_group_most_staves_print_and_most_read_clean_is_decided_two_sharps():
    log, sysj = _log(14, 9, 7)
    r = _rule(log, sysj)
    assert r.value is not None, "DECIDED: a change is ruled"
    ch = r.value["changes"][0]
    assert ch["established"]
    assert ch["staves"]["0"]["state"] == "read" and ch["staves"]["0"]["fifths"] == 2
    assert ch["staves"]["12"]["state"] == "none_printed"
    assert ch["staves"]["8"]["state"] == "unread"


def test_control_a_group_on_too_few_staves_abstains_and_records_why():
    log, sysj = _log(14, 3, 3)
    r = _rule(log, sysj)
    assert r.value is None, "abstains"
    assert r.reason == "too_few_staves"
    assert r.detail["cells"] == [{"cell": 3, "shown": 3, "clean": 3}]      # what it records: how close it came
