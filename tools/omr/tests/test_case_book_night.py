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

    def fake_build(name, reads, log=print, **kw):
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


# ───────────── ROADMAP 2.700: the update (unchanged cases carried byte-identical, changed ones redone) ─────────────

def _gathered(path, shift=0, bar2_value="A"):
    """A tiny whole-read: one truth page (1), two bars in two systems (system 0 cell 1; system 1 cell 3), ids renumbered by `shift`."""
    n = [shift]

    def row(subject, value=None, quantity="q", basis=()):
        n[0] += 1
        return {"id": "obs:%06d" % n[0], "subject": subject, "quantity": quantity, "value": value, "reader": "t", "frame": "page", "score": None,
                "detail": {}, "basis": list(basis)}
    obs = [row("document")]
    for s_ in (0, 1):
        obs += [row("staff/1/%d/0" % s_), row("system/1/%d" % s_), row("glyph/1/%d/0/0/1" % s_)]
    g1 = row("glyph/1/0/0/1/5", value="head")
    obs.append(g1)
    obs.append(row("glyph/1/0/0/1/6", value={"of": g1["id"]}))               # names the row above: ids inside values must not matter
    obs.append(row("glyph/1/1/1/3/5", value=bar2_value))
    prov = {"commit": "c" * 40, "settings": {"args": {"pdf": "/x/score--imslp999", "dpi": 600}}}
    path.write_text(json.dumps({"record": {"format": 2, "verdicts": [], "observations": obs, "abstentions": []}, "provenance": prov}))


def _truth(tmp_path, monkeypatch):
    from tools.omr.staged import bar_truth as BT
    td = tmp_path / "truth" / "imslp999"
    td.mkdir(parents=True)
    bars = [dict(place=dict(system=0, staff=0, cell=1, bar=1, staff_name="Oboe")), dict(place=dict(system=1, staff=1, cell=3, bar=2, staff_name="Flute"))]
    (td / "1.json").write_text(json.dumps(dict(plate="plt", pdf_page_index=1, bars=bars)))
    monkeypatch.setattr(BT, "TRUTH_DIR", tmp_path / "truth")


def _fake_children(monkeypatch):
    calls = []

    def fake_run_child(job, env=None, log=print):
        calls.append(job["pages"])
        keys = [tuple(k) for k in job["keys"]]
        oc = {"%d/%d/%d/%d" % k: dict(written={}, verdicts={}, header=[dict(clef="G2", key="0", meter="2/4")]) for k in keys}
        led = [dict(page=k[0], system=k[1], staff=k[2], cell=k[3], where="w", kind="pitch", bt_kind="pitch", sub="glyph/1/%d/%d/%d/5" % k[1:], his="C5", ours="D5",
                    verdict="wrong", loss="note one step off", stage="ADJUDICATE", reader="r", reason="x", first_loss=True, hanging=None, who=None) for k in keys]
        return dict(read=job["read"], page=job["pages"][0], context_rows=1, seconds_decide=1.0, seconds=1.0, peak_rss_mb=1, outcomes=oc, written={},
                    far=[], signed=[], boxes={}, ledger=led, items=[], our_to_his={}, cuts=[], xml="<score-partwise/>", ledger_info={})
    monkeypatch.setattr(CB, "run_child", fake_run_child)
    return calls


def test_update_carries_unchanged_cases_byte_identical_and_redoes_changed_ones(monkeypatch, tmp_path):
    monkeypatch.setenv("CASE_BOOK_ROOT", str(tmp_path / "books"))
    _truth(tmp_path, monkeypatch)
    calls = _fake_children(monkeypatch)
    for d in "abc":
        (tmp_path / d).mkdir()
    _gathered(tmp_path / "a" / "r.gathered.json")
    _gathered(tmp_path / "b" / "r.gathered.json", shift=7)                       # every id renumbered, nothing else changed
    _gathered(tmp_path / "c" / "r.gathered.json", shift=7, bar2_value="B")       # bar 2's own row changed
    CB.build("va", [tmp_path / "a" / "r"], slice_level="light")
    old = CB.load_manifest("va")
    assert [x["role"] for x in old["cases"]] == ["wrong", "wrong"] and all(x["slice"]["case_hash"] for x in old["cases"])
    for x in old["cases"]:                                     # as if admitted
        x["admission"] = dict(status="admitted", seconds=1.0)
    CB._wjson(CB.book_dir("va") / "manifest.json", old)
    n_calls = len(calls)

    # 1. nothing changed but the ids: every case carried, NO page decided again, the case as it was
    carry = dict(**{"from": "va"}, old=CB.load_manifest("va"), report={})
    new = CB.build("vb", [tmp_path / "b" / "r"], slice_level="light", carry=carry)
    assert len(calls) == n_calls, "a fully carried page was decided again"
    assert carry["report"]["r"]["carried"] == 2 and carry["report"]["r"]["redone"] == 0 and carry["report"]["r"]["pages_decided"] == []
    for x, y in zip(old["cases"], new["cases"]):
        keep = {k: v for k, v in y.items() if k not in ("carried_from", "slice", "gather_commit", "truth_commit")}
        assert keep == {k: v for k, v in x.items() if k not in ("carried_from", "slice", "gather_commit", "truth_commit")}
        assert y["admission"] == x["admission"] and y["carried_from"] == "va"
        assert y["slice"]["case_hash"] == x["slice"]["case_hash"]       # the same rows, whatever their ids
    ids_new = json.loads(__import__("gzip").open(CB.book_dir("vb") / new["cases"][0]["slice"]["file"]).read())
    assert all(i.startswith("obs:0000") and int(i.split(":")[1]) > 7 for i in ids_new)    # re-cut from the NEWER read's ids

    # 2. one bar's own row changed: that case redone (page decided again, admission not tried), the other carried
    carry2 = dict(**{"from": "va"}, old=CB.load_manifest("va"), report={})
    new2 = CB.build("vc", [tmp_path / "c" / "r"], slice_level="light", carry=carry2)
    r = carry2["report"]["r"]
    assert (r["carried"], r["redone"], r["added"], r["dropped"], r["pages_decided"]) == (1, 1, 0, 0, [1])
    by = {x["id"]: x for x in new2["cases"]}
    assert by["r.p1.s0.st0.c1"]["carried_from"] == "va" and by["r.p1.s0.st0.c1"]["admission"]["status"] == "admitted"
    assert "carried_from" not in by["r.p1.s1.st1.c3"] and by["r.p1.s1.st1.c3"]["admission"] == dict(status="not tried")
    assert len(calls) == n_calls + 1


def test_compare_ignores_the_row_ids_a_verdict_names():
    """2.700 (found on the light copy of v2): a verdict naming a shared stem carries an `obs:` id numbered by what the slice holds; a slice and
    the page it was cut from differ in that id and in nothing written."""
    a = dict(written={}, verdicts={"k": ["decided", '{"shared_stem": "obs:031100", "written": 1.0}']}, header=[])
    b = dict(written={}, verdicts={"k": ["decided", '{"shared_stem": "obs:016615", "written": 1.0}']}, header=[])
    assert CB.compare(a, b) == []
    c = dict(written={}, verdicts={"k": ["decided", '{"shared_stem": "obs:016615", "written": 0.5}']}, header=[])
    assert len(CB.compare(a, c)) == 1
