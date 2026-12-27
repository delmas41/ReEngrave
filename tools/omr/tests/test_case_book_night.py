"""ROADMAP 2.700 -- a case book built from one night's records (`case_book build-night`). Fast: a tiny synthetic whole-movement record
(the shape the night writes: `{"record": {...rows...}, "provenance": {...}}`), no page is read and nothing is decided."""
from __future__ import annotations

import json
import pathlib
from unittest import mock

import pytest

from tools.omr.staged import case_book as CB


def _row(i, subject, value=None, kind="obs"):
    return {"id": "%s:%06d" % (kind, i), "subject": subject, "quantity": "q", "value": value, "reader": "t", "frame": "page", "score": None,
            "detail": {}, "basis": []}


def _record(path: pathlib.Path, commit="abc123") -> None:
    obs = [_row(1, "document"),
           _row(2, "staff/0/0/0"), _row(3, "staff/3/0/0"), _row(4, "glyph/3/0/0/0/1"),          # headers of pages 0 and 3
           _row(5, "glyph/1/0/0/4/7", value={"rows": ["obs:000009"]}),                           # page 1, names a row
           _row(6, "glyph/2/0/0/4/7"),                                                           # page 2: not asked for
           _row(9, "glyph/2/0/0/4/8"), ]                                                         # page 2 row named by a page-1 row
    rec = {"format": 2, "observations": obs, "abstentions": [_row(7, "glyph/1/0/0/5/1", kind="abs")], "verdicts": [{"id": "v1"}]}
    prov = {"commit": commit, "dirty": False, "settings": {"args": {"pdf": "/x/y--imslp575951", "dpi": 600}}}
    path.write_text(json.dumps({"record": rec, "provenance": prov, "other": {"provenance_not": 1}}))


def test_provenance_read_from_the_end(tmp_path):
    p = tmp_path / "r.record.json"
    _record(p, "deadbeef")
    assert CB.record_provenance(p)["commit"] == "deadbeef"


def test_cut_keeps_asked_page_headers_and_closure_and_drops_verdicts(tmp_path):
    p = tmp_path / "r.record.json"
    _record(p)
    out = tmp_path / "g" / "x.gathered.json"
    info = CB.cut_night_read(p, [1], out, log=lambda *a: None)
    g = json.loads(out.read_text())
    ids = {r["id"] for r in g["record"]["observations"]} | {r["id"] for r in g["record"]["abstentions"]}
    assert "obs:000005" in ids and "abs:000007" in ids                   # the asked page
    assert {"obs:000002", "obs:000003", "obs:000004"} <= ids             # every page's header (staff rows, first bar)
    assert "obs:000009" in ids                                           # closure: a row a kept row names
    assert "obs:000006" not in ids                                       # page 2's own rows are not asked for
    assert g["record"]["verdicts"] == [] and g["provenance"]["commit"] == "abc123"
    assert info["commit"] == "abc123"


def _stub_build(monkeypatch, tmp_path, fail=None, proof_ok=True):
    monkeypatch.setenv("CASE_BOOK_ROOT", str(tmp_path / "books"))
    rdir = tmp_path / "rec"
    rdir.mkdir()
    for d in CB.NIGHT_DOCS:
        _record(rdir / ("%s-mvt1-whole-T1.record.json" % d))

    def fake_build(name, reads, log=print):
        if fail:
            raise RuntimeError(fail)
        CB._wjson(CB.book_dir(name) / "manifest.json", dict(name=name, reads={}, cases=[], refused_at_build=[]))
        return dict(cases=[], refused_at_build=[])

    monkeypatch.setattr(CB, "build", fake_build)
    monkeypatch.setattr(CB, "admit", lambda name, controls, jobs=None, log=print: dict(cases=[], refused_at_build=[]))
    monkeypatch.setattr(CB, "prove_book", lambda name, jobs=2, log=print: dict(ok=proof_ok, problems=[] if proof_ok else ["STALE: x"]))
    from tools.omr.staged import bar_truth as BT
    td = tmp_path / "truth" / "imslp575951"
    td.mkdir(parents=True)
    (td / "1.json").write_text("{}")
    monkeypatch.setattr(BT, "TRUTH_DIR", tmp_path / "truth")
    return rdir


def test_build_night_writes_a_version_named_after_the_night(monkeypatch, tmp_path):
    rdir = _stub_build(monkeypatch, tmp_path)
    s = CB.build_night("T1", records_dir=rdir, log=lambda *a: None)
    assert s["ok"] and (CB.book_dir("T1") / "night-summary.json").exists()
    with pytest.raises(SystemExit):                                       # never rebuilt in place
        CB.build_night("T1", records_dir=rdir, log=lambda *a: None)


def test_a_failed_proof_parks_the_new_version_and_leaves_the_old_one(monkeypatch, tmp_path):
    rdir = _stub_build(monkeypatch, tmp_path, proof_ok=False)
    old = CB.book_dir("v1")
    old.mkdir(parents=True)
    (old / "manifest.json").write_text("{}")
    s = CB.build_night("T1", records_dir=rdir, log=lambda *a: None)
    assert not s["ok"] and not CB.book_dir("T1").exists() and pathlib.Path(s["parked"]).exists()
    assert (old / "manifest.json").read_text() == "{}"
    assert CB.main(["build-night", "--tag", "T1", "--name", "T2", "--records-dir", str(rdir)]) == 1


def test_a_build_that_raises_is_a_failure_not_a_crash(monkeypatch, tmp_path):
    rdir = _stub_build(monkeypatch, tmp_path, fail="boom")
    s = CB.build_night("T1", records_dir=rdir, log=lambda *a: None)
    assert not s["ok"] and "boom" in s["error"]


def test_a_missing_record_stops_before_anything_is_made(monkeypatch, tmp_path):
    monkeypatch.setenv("CASE_BOOK_ROOT", str(tmp_path / "books"))
    with pytest.raises(SystemExit):
        CB.build_night("NOPE", records_dir=tmp_path, log=lambda *a: None)
    assert not CB.book_dir("NOPE").exists()


def test_prove_book_fails_when_stale_or_when_no_case(monkeypatch, tmp_path):
    monkeypatch.setenv("CASE_BOOK_ROOT", str(tmp_path))
    man = dict(name="p", reads={"r": {"gather_commit": "c1"}}, cases=[], refused_at_build=[])
    CB._wjson(CB.book_dir("p") / "manifest.json", man)
    with mock.patch.object(CB, "stale_lines", return_value=["abc 2026-12-27 a GATHER commit"]):
        r = CB.prove_book("p")
    assert not r["ok"] and any("STALE" in x for x in r["problems"]) and any("no admitted case" in x for x in r["problems"])


def test_night_script_keeps_its_safeguards_and_the_case_book_stage_cannot_fail_the_night():
    """Static check of `tools/omr/night/night.sh` (the launcher is not run in a test): every safeguard of the 12-26 launcher is present, the
    case-book stage comes after the night's status is settled, runs only for status ok, and assigns STATUS never again."""
    import subprocess
    d = pathlib.Path(__file__).resolve().parents[1] / "night"
    t = (d / "night.sh").read_text()
    for needle in ("reengrave-replay.lock", "lane_report", "-lt 70 ]", "DISK_ABORT", "gather.pid", "summary.txt", "ALLDONE $STATUS",
                   "git status --porcelain", "--through \"$THROUGH\""):
        assert needle in t, needle
    after = t.split("# ---- last stage (2.700)", 1)[1]
    assert 'if [ "$STATUS" = ok ]' in after and "case_book build-night" in after
    assert "STATUS=" not in after.replace('"$STATUS"', "")
    assert after.rstrip().endswith("exit 0")
    assert t.index("STATUS=ok;") < t.rindex("build-night")
    for f in ("night.sh", "wrap.sh", "start.sh"):
        assert subprocess.run(["bash", "-n", str(d / f)]).returncode == 0, f
