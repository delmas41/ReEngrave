"""ROADMAP 2.593 landing (STAGED ADJUDICATE/EVALUATE): a record gathered BEFORE the lane carries no ink place for any head, and is read
exactly as with the lane's four switches `0` -- the pitch, the accidental, the tie or slur, every standing verdict.

The cause this holds shut: with `OMR_HEAD_PLACE_FROM_INK` ON every reader of a head's place read ONLY `Q.NOTEHEAD_STAFF_POSITION_INK`, which
GATHER files only with the switch ON, so a pre-lane record lost nearly every pitch, tie and accidental with nothing raised (the saved Brahms
slice of the 20261029-night gather: 4,764 pitched notes to 6). The one definition is `head_place_ink.place_rows`.

THE CONTROL IS REAL ROWS, unchanged: the three Litolff fixtures cut from the 20261123-night record's GATHER rows (`test_tie_same_sounding_2_344_r2`),
gathered before the lane, so no head has an ink place. It fails on 86484da6f (the switches flipped ON, the readers ink-only).
"""
import copy
import json
import os

import pytest

from tools.omr.staged.record import Q
from tools.omr.staged.review import rerun as RR

DATA = os.path.join(os.path.dirname(__file__), "data")
FIXTURES = ("rule_tie_sounding_p3s6_2_344_r2.json", "rule_tie_carried_p1s3_2_344_r2.json", "rule_tie_unread_p7s9_2_344_r2.json")
SWITCHES = ("OMR_HEAD_PLACE_FROM_INK", "OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD", "OMR_OPEN_ARC_CHORD_MEMBERS", "OMR_CLEF_CHANGE_BAR_FROM_ITS_INK")


def _standing(monkeypatch, fx, off):
    for s in SWITCHES:
        if off:
            monkeypatch.setenv(s, "0")
        else:
            monkeypatch.delenv(s, raising=False)
    log, _ = RR.rebuild_gather({"observations": copy.deepcopy(fx["observations"]),
                                "abstentions": copy.deepcopy(fx["abstentions"]), "verdicts": []})
    RR.run_stages(log)
    vs = log.to_json()["verdicts"]
    superseded = {v["supersedes"] for v in vs if v.get("supersedes")}
    return {(v["quantity"], v["subject"]): (v.get("outcome"), json.dumps(v.get("value"), sort_keys=True, default=str))
            for v in vs if v["id"] not in superseded}


@pytest.mark.parametrize("name", FIXTURES)
def test_a_pre_lane_record_reads_as_with_the_switches_off(monkeypatch, name):
    with open(os.path.join(DATA, name)) as f:
        fx = json.load(f)
    assert not [r for r in fx["observations"] if r["quantity"] == Q.NOTEHEAD_STAFF_POSITION_INK], "the fixture must be pre-lane"
    heads = {r["subject"] for r in fx["observations"] if r["quantity"] == Q.NOTEHEAD_STAFF_POSITION}
    assert heads
    on, off = _standing(monkeypatch, fx, off=False), _standing(monkeypatch, fx, off=True)
    pitched = [k for k in off if k[0] == Q.PITCH and k[1] in heads and off[k][0] == "decided"]
    assert pitched, "the control must have pitched heads to lose"
    diff = sorted(k for k in set(on) | set(off) if on.get(k) != off.get(k))
    assert diff == [], "defaults ON and switches 0 differ on a pre-lane record: %s" % diff[:12]
