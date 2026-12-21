"""ROADMAP 2.605: a crop the word reader never answered is UNREAD, never "no text".

Every control here is a stub: no worker, no server, no venv. Each arm that
must fail on the old code says so (`OLD:`), and was run against it first.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from tools.omr import staff_labels_surya as SU

sys.path.insert(0, str(Path(SU.__file__).resolve().parent))
import _surya_worker as W                                    # noqa: E402


# ── 1. the worker: a failed request is a failure, an empty answer is empty ──

class _Out:
    def __init__(self, error):
        self.error = error


class _StubManager:
    """What surya's client hands back: `error=True` when the request raised
    (a dead server), `error=False` and nothing read for a blank crop."""

    def __init__(self, *, dead):
        self.dead = dead
        self.calls = 0

    def generate(self, batch):
        self.calls += len(batch)
        return [_Out(self.dead) for _ in batch]


class _StubPredictor:
    """`predictor([image], full_page=True)`: asks the manager, and -- exactly as
    surya does on a failed request -- returns an empty block list either way."""

    def __init__(self, manager):
        self.manager = manager

    def __call__(self, images, full_page=True):
        self.manager.generate([object() for _ in images])
        return [SimpleNamespace(blocks=[]) for _ in images]


class _Img:
    width, height = 100, 300

    def crop(self, box):
        return self

    def convert(self, mode):
        return self


class _Image:
    @staticmethod
    def open(_buf):
        return _Img()


def _systems_job(n=2):
    return {"systems": [{"png_b64": "", "staff_indices": [0, 1],
                         "tick_ys": [50.0, 150.0], "gutter_px": 0}
                        for _ in range(n)]}


def test_a_dead_server_makes_every_margin_crop_unread():
    """OLD: `{"labels": {}}` -- read as a margin that printed nothing."""
    pred = _StubPredictor(W._WatchedManager(_StubManager(dead=True)))
    out = W._handle(_systems_job(), pred, _Image)
    assert [e.get("unread") for e in out["systems"]] == ["request failed"] * 2
    assert all(e["labels"] == {} for e in out["systems"])


def test_a_dead_server_makes_every_word_crop_unread():
    pred = _StubPredictor(W._WatchedManager(_StubManager(dead=True)))
    out = W._handle({"crops": ["", ""]}, pred, _Image)
    assert [e.get("unread") for e in out["crops"]] == ["request failed"] * 2


def test_POSITIVE_CONTROL_a_live_server_answering_blank_is_an_empty_answer():
    """A blank crop on a live server is an honest empty reading and stays one."""
    pred = _StubPredictor(W._WatchedManager(_StubManager(dead=False)))
    out = W._handle({"crops": [""]}, pred, _Image)
    assert out == {"crops": [{"text": ""}]}
    sysout = W._handle(_systems_job(1), pred, _Image)
    assert "unread" not in sysout["systems"][0]
    assert sysout["systems"][0]["labels"] == {}


def test_a_server_that_fails_its_health_check_is_not_asked_again(monkeypatch):
    """Once the server is seen gone, the rest of the job is unread at once,
    without paying surya's retries per crop."""
    stub = _StubManager(dead=True)
    watch = W._WatchedManager(stub)
    monkeypatch.setattr(W._WatchedManager, "alive",
                        lambda self: stub.calls == 0)
    out = W._handle({"crops": ["", "", ""]}, _StubPredictor(watch), _Image)
    assert [e["unread"] for e in out["crops"]] == ["server unreachable"] * 3
    assert stub.calls == 1


def test_the_worker_can_be_given_a_private_state_dir(tmp_path, monkeypatch):
    """`--state-dir` points surya's sentinel/lock directory at the run's own."""
    fake = SimpleNamespace(_cache_dir=lambda: Path("~/.cache/datalab/surya"))
    pkg = SimpleNamespace(spawn=fake)
    monkeypatch.setitem(sys.modules, "surya", SimpleNamespace(inference=None))
    monkeypatch.setitem(sys.modules, "surya.inference",
                        SimpleNamespace(backends=pkg))
    monkeypatch.setitem(sys.modules, "surya.inference.backends", pkg)
    W._use_private_state(["--serve", "--state-dir", str(tmp_path / "s")])
    assert fake._cache_dir() == tmp_path / "s"
    assert (tmp_path / "s").is_dir()


# ── 2. the host: asked again on a fresh server, once ──

CROP = __import__("numpy").full((20, 40, 3), 255, "uint8")


def _fake_dispatch(monkeypatch, answers):
    """`_dispatch` answering from a queue; records how often the reader was
    thrown away and restarted."""
    seen = {"jobs": [], "fresh": 0}

    def fake(job, **kw):
        seen["jobs"].append(job)
        return answers.pop(0)
    monkeypatch.setattr(SU, "_dispatch", fake)
    monkeypatch.setattr(SU, "_fresh_reader",
                        lambda: seen.__setitem__("fresh", seen["fresh"] + 1))
    SU.drain_unread_events()
    return seen


def test_an_unread_word_crop_is_asked_again_and_read(monkeypatch):
    """OLD: the first answer stood -- `""` and no second ask."""
    seen = _fake_dispatch(monkeypatch, [
        {"crops": [{"text": "dolce"}, {"text": "", "unread": "server unreachable"}]},
        {"crops": [{"text": "cresc."}]}])
    out = SU.read_crops_text([CROP, CROP])
    assert out == ["dolce", "cresc."]
    assert seen["fresh"] == 1
    assert len(seen["jobs"][1]["crops"]) == 1          # only the unread crop
    ev = SU.drain_unread_events()
    assert ev == [{"kind": "text_crop", "reason": "server unreachable",
                   "retried": True, "read_on_retry": True}]


def test_a_crop_unread_twice_is_UnreadText_not_blank(monkeypatch):
    _fake_dispatch(monkeypatch, [
        {"crops": [{"text": "", "unread": "server unreachable"}]},
        {"crops": [{"text": "", "unread": "server unreachable"}]}])
    out = SU.read_crops_text([CROP])
    assert out == [""]                                  # writes no word ...
    assert isinstance(out[0], SU.UnreadText)            # ... but says why
    assert out[0].reason == "server unreachable"
    assert SU.drain_unread_events()[0]["read_on_retry"] is False


def test_POSITIVE_CONTROL_a_blank_answer_is_not_asked_again(monkeypatch):
    seen = _fake_dispatch(monkeypatch, [{"crops": [{"text": ""}]}])
    out = SU.read_crops_text([CROP])
    assert out == [""] and not isinstance(out[0], SU.UnreadText)
    assert seen["fresh"] == 0 and len(seen["jobs"]) == 1
    assert SU.drain_unread_events() == []


def test_the_per_crop_guard_path_asks_again_too(monkeypatch):
    monkeypatch.setattr(SU, "_SESSION", None)
    _fake_dispatch(monkeypatch, [
        {"crops": [{"text": "", "unread": "server unreachable"}]},
        {"crops": [{"text": "arco"}]}])
    assert SU.read_crops_text([CROP], crop_timeout_s=5) == ["arco"]


def _margin_pws(n_systems=2):
    staves = [SimpleNamespace(system_index=s, staff_index=2 * s + i,
                              top_y=100.0 * (2 * s + i), bottom_y=100.0 * (2 * s + i) + 40)
              for s in range(n_systems) for i in range(2)]
    return SimpleNamespace(staves=staves)


def _margin_stubs(monkeypatch, answers):
    monkeypatch.setattr(SU, "build_margin_crop", lambda pws, staves: SimpleNamespace(
        png=b"", staff_indices=[s.staff_index for s in staves],
        tick_ys=(50.0, 150.0), gutter_px=0))
    return _fake_dispatch(monkeypatch, answers)


def test_margin_crops_unread_twice_raise_SuryaUnread_with_what_was_read(monkeypatch):
    """OLD: `[]` for the unread system -- a margin that 'printed nothing'."""
    _margin_stubs(monkeypatch, [
        {"systems": [{"labels": {"0": "Flauti", "1": "Oboi"}},
                     {"labels": {}, "unread": "server unreachable"}]},
        {"systems": [{"labels": {}, "unread": "server unreachable"}]}])
    with pytest.raises(SU.SuryaUnread) as info:
        SU.read_staff_labels_surya(_margin_pws())
    assert info.value.unread_staff == {2, 3}
    assert [lab.text for lab in info.value.labels] == ["Flauti", "Oboi"]


def test_a_margin_crop_read_on_the_second_ask_is_a_normal_read(monkeypatch):
    seen = _margin_stubs(monkeypatch, [
        {"systems": [{"labels": {"0": "Flauti"}},
                     {"labels": {}, "unread": "request failed"}]},
        {"systems": [{"labels": {"2": "Viola"}}]}])
    labels = SU.read_staff_labels_surya(_margin_pws())
    assert sorted(lab.text for lab in labels) == ["Flauti", "Viola"]
    assert seen["fresh"] == 1


# ── 3. the cascade: an unread staff is never handed to Tesseract ──

def _cascade(monkeypatch, surya):
    from tools.omr import contextual, staff_labels_tesseract
    from tools.omr.assist import Assist
    from tools.omr.instruments import lookup
    from tools.omr.staff_labels import StaffLabel

    def lab(i, text):
        m = lookup(text)
        return StaffLabel(staff_index=i, text=text, instrument=m.instrument if m else None,
                          fifths_offset=m.fifths_offset if m else 0, y_center_px=100.0 + i,
                          confidence=m.confidence if m else "none", alias=m.alias if m else "")
    monkeypatch.setattr(SU, "available", lambda: True)
    monkeypatch.setattr(SU, "read_staff_labels_surya", lambda pws: surya(lab))
    monkeypatch.setattr(staff_labels_tesseract, "available", lambda: True)
    monkeypatch.setattr(staff_labels_tesseract, "read_staff_labels_tesseract",
                        lambda pws: [lab(0, "Fl."), lab(1, "Ob."), lab(2, "Vel.")])
    monkeypatch.setattr(contextual, "read_staff_labels", lambda pws: [])
    pws = SimpleNamespace(page=SimpleNamespace(page_index=0),
                          staves=[SimpleNamespace(system_index=0, staff_index=i) for i in range(3)])
    failures = []
    labels = contextual._read_labels_for_page(
        pws, Path("/nonexistent.pdf"), 0, assist=Assist("none"), budget=[0],
        surya_fallback=True, ocr_fallback=True, tiers=[0] * 5, sources={}, failures=failures)
    return {l.staff_index: l.text for l in labels}, failures


def test_tesseract_never_fills_a_staff_surya_could_not_read(monkeypatch):
    """OLD: staves 1 and 2 took Tesseract's `Ob.` / `Vel.` as though Surya had
    looked and found nothing."""
    def surya(lab):
        raise SU.SuryaUnread("server unreachable", [lab(0, "Flauti")], {1, 2})
    got, failures = _cascade(monkeypatch, surya)
    assert got == {0: "Flauti"}
    assert failures[0]["error"] == "SuryaUnread"
    assert failures[0]["unread_staff"] == [1, 2]


def test_POSITIVE_CONTROL_a_staff_surya_read_as_blank_still_goes_to_tesseract(monkeypatch):
    got, failures = _cascade(monkeypatch, lambda lab: [lab(0, "Flauti")])
    assert got == {0: "Flauti", 1: "Ob.", 2: "Vel."}
    assert failures == []


# ── 4. a run owns its server, and stops only that one ──

def test_the_stop_names_only_the_pid_in_our_own_directory(tmp_path, monkeypatch):
    killed = []

    def kill(pid, sig):
        killed.append((pid, sig))
        if sig == 0:
            raise OSError("gone")                      # stopped on the first look
    monkeypatch.setattr(SU, "_is_llama_server", lambda pid: True)
    monkeypatch.setattr(SU.os, "kill", kill)
    monkeypatch.setattr(SU.time, "sleep", lambda s: None)
    d = tmp_path / "run"
    d.mkdir()
    (d / "llamacpp_server.json").write_text(json.dumps({"pid": 4321, "port": 1}))
    SU._stop_private_server(str(d))
    assert killed[0] == (4321, SU.signal.SIGTERM)
    assert all(pid == 4321 for pid, _ in killed)
    assert not d.exists()


def test_a_directory_with_no_server_stops_nothing(tmp_path, monkeypatch):
    killed = []
    monkeypatch.setattr(SU.os, "kill", lambda *a: killed.append(a))
    d = tmp_path / "run"
    d.mkdir()
    SU._stop_private_server(str(d))
    assert killed == []


def test_the_session_never_reads_the_shared_sentinel(monkeypatch):
    """OLD: the teardown compared the SHARED sentinel's pid before and after
    and stopped one that had changed -- another run's server, with two runs."""
    class Proc:
        pid, returncode = 1, None
        def __init__(self):
            self.stdin = SimpleNamespace(close=lambda: None, write=lambda x: None, flush=lambda: None)
            self.stdout = SimpleNamespace(readline=lambda: json.dumps({"ready": True}) + "\n")
        def poll(self):
            return None
        def wait(self, timeout=None):
            return 0
        def kill(self):
            pass
    cmds, touched, stopped = [], [], []
    monkeypatch.setattr(SU, "available", lambda: True)
    monkeypatch.setattr(SU, "interpreter", lambda: Path("/py"))
    monkeypatch.setattr(SU.subprocess, "Popen", lambda cmd, **k: (cmds.append(cmd), Proc())[1])
    monkeypatch.setattr(SU, "resident_server", lambda: touched.append("read") or {"pid": 999})
    monkeypatch.setattr(SU, "stop_server", lambda: touched.append("stop"))
    real_stop = SU._stop_private_server
    monkeypatch.setattr(SU, "_stop_private_server", lambda d: (stopped.append(d), real_stop(d)))
    with SU.worker_session() as st:
        assert st["state_dir"]
    assert touched == []                                # the shared sentinel is never read or stopped
    assert cmds[0][-2:] == ["--state-dir", st["state_dir"]]
    assert stopped == [st["state_dir"]]
    assert not os.path.exists(st["state_dir"])


def test_a_one_shot_worker_gets_a_private_dir_unless_keep_alive(monkeypatch):
    cmds = []

    def run(cmd, **kw):
        cmds.append((cmd, kw["env"].get("SURYA_INFERENCE_KEEP_ALIVE")))
        return SimpleNamespace(returncode=0, stdout=json.dumps({"crops": []}), stderr="")
    monkeypatch.setattr(SU, "_SESSION", None)
    monkeypatch.setattr(SU, "interpreter", lambda: Path("/py"))
    monkeypatch.setattr(SU.subprocess, "run", run)
    monkeypatch.delenv("SURYA_INFERENCE_KEEP_ALIVE", raising=False)
    SU._dispatch({"crops": []}, timeout_s=5, keep_alive=False)
    SU._dispatch({"crops": []}, timeout_s=5, keep_alive=True)
    assert "--state-dir" in cmds[0][0] and cmds[0][1] is None
    assert "--state-dir" not in cmds[1][0] and cmds[1][1] == "true"


# ── 5. counted ──

def test_the_run_meter_counts_unread_crops_by_page_and_kind(monkeypatch, capsys):
    from tools.omr.staged import run_meter
    SU.drain_unread_events()
    m = run_meter.start()
    SU._UNREAD_EVENTS.extend([
        {"kind": "staff_label", "retried": True, "read_on_retry": False},
        {"kind": "text_crop", "retried": True, "read_on_retry": True}])
    m.page_done(1, 1, 2, 0.0, 0.0)
    m.page_done(2, 2, 2, 0.0, 0.0)
    summary = run_meter.finish()
    assert summary["pages"][0]["word_reader_unread"] == {
        "staff_label": {"asked_again": 1, "read_on_retry": 0, "unread": 1},
        "text_crop": {"asked_again": 1, "read_on_retry": 1, "unread": 0}}
    assert "word_reader_unread" not in summary["pages"][1]
    assert summary["word_reader_unread"]["staff_label"]["unread"] == 1


def test_POSITIVE_CONTROL_a_run_with_nothing_unread_has_no_key(monkeypatch):
    from tools.omr.staged import run_meter
    SU.drain_unread_events()
    m = run_meter.start()
    m.page_done(0, 1, 1, 0.0, 0.0)
    summary = run_meter.finish()
    assert "word_reader_unread" not in summary
    assert "word_reader_unread" not in summary["pages"][0]
