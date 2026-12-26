"""ROADMAP 2.632 control, SLOW: replaying a saved gathered record on the code that read it gives the record back row for row, and a planted
change (a switch named as changed) changes rows while the same switch NOT named refuses. Reads a library PDF and a lane's saved record from
the scratchpad: skipped where they are absent. Run on the tree the record names (`provenance.commit`), or the code check refuses."""
from __future__ import annotations

import json
import os
import pathlib

import pytest

pytestmark = pytest.mark.slow

RECORD = pathlib.Path(os.environ.get("REPLAY_2632_RECORD", "/private/tmp/claude-501/s/939606582134/scratchpad/l2624/r6mgr/f0259.on.gathered.json"))
PAGE = int(os.environ.get("REPLAY_2632_PAGE", "0"))


def _prov():
    if not RECORD.exists():
        pytest.skip("no saved record at %s" % RECORD)
    with open(RECORD) as f:
        head = json.load(f)
    pdf = (((head.get("provenance") or {}).get("settings") or {}).get("args") or {}).get("pdf")
    if not pdf or not pathlib.Path(pdf).exists():
        pytest.skip("the record's PDF is not on this machine")
    return head["provenance"]


@pytest.fixture
def record_env(monkeypatch):
    prov = _prov()
    for k in [k for k in os.environ if k.startswith("OMR_")]:
        monkeypatch.delenv(k)
    for k, v in (prov["settings"]["env_overrides"] or {}).items():
        monkeypatch.setenv(k, v)
    return prov


def test_replay_unchanged_gives_the_record_back(record_env, tmp_path):
    from tools.omr.staged import claim_order_replay as C
    from tools.omr.staged import record_io as RIO
    out = tmp_path / "r.gathered.json"
    try:
        C.replay_record(str(RECORD), str(out), "gather_clef_pagewide", [PAGE])
    except C.Refused as e:
        if "differs from the record's commit" in str(e):
            pytest.skip("this tree is not the record's code: %s" % str(e)[:200])
        raise
    got = C.compare_records(RIO.load_record(str(RECORD))["record"], RIO.load_record(str(out))["record"])
    assert got["identical"], got["first_differences"]


def test_a_switch_not_named_refuses_and_named_changes_rows(record_env, tmp_path, monkeypatch):
    from tools.omr.staged import claim_order_replay as C
    from tools.omr.staged import record_io as RIO
    monkeypatch.setenv("OMR_PAGE_TREMOLO", "0")
    with pytest.raises(C.Refused, match="OMR_PAGE_TREMOLO"):
        C.replay_record(str(RECORD), str(tmp_path / "x.json"), "gather_page_tremolo", [PAGE])
    out = tmp_path / "t.gathered.json"
    try:
        C.replay_record(str(RECORD), str(out), "gather_page_tremolo", [PAGE], changed=["OMR_PAGE_TREMOLO"])
    except C.Refused as e:
        if "differs from the record's commit" in str(e):
            pytest.skip("this tree is not the record's code")
        raise
    got = C.compare_records(RIO.load_record(str(RECORD))["record"], RIO.load_record(str(out))["record"])
    assert not got["identical"]
