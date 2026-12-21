"""Read instrument labels off the page margin with Surya 2 — the free tier.

Three readers now sit under one question, "which instrument is this staff", and
they differ only in what they cost:

    staff_labels.read_staff_labels          PDF text layer   free, 18 of 65 PDFs
    staff_labels_surya.read_staff_labels_surya   Surya 2     free, needs a venv
    staff_labels_vision.read_staff_labels_vision  Claude     ~1 cent a system

`contextual._labels_for_page` runs them in that order and only pays when the
free ones come back empty.

## Why this is worth a rung of its own

Measured 2026-08-31 on the same crops and the same free ground truth as the
paid reader (`benchmarks/omr-margin-labels-2026-08/SURYA_BAKEOFF_2026-08-31.md`):
Surya and Claude both scored **zero disagreements** against the text layer, and
Surya resolved 49 staves to Claude's 55 — 89% of the yield, for nothing, locally,
at about 1.5 s a system against roughly a cent.

So this is not a worse reader that happens to be free. On everything the ground
truth can check it is exactly as accurate; what it gives up is a little reach.

## What it cannot do, and why the paid rung stays

Claude repairs a damaged label from the running order — it reads a clipped
"arinetti" as Clarinetti because Fl./Ob. sit above it. Surya transcribes what is
in the image and the lexicon then rejects the fragment. Widening the crop
(`MARGIN_SPACINGS`, 14 -> 20, then 20 -> 30 on 2026-09-02 when four more
publishers showed 20 still cutting) removed most of that, but the asymmetry is
structural: an OCR engine reads, a vision model reads *and infers*.

⚠️ **A clipped label is the free reader's problem and nobody else's**, which is
why it stayed invisible for so long: the paid reader scored byte-identical
tallies at every crop width ever tried. Do not read "Claude and Surya disagree
about nothing" as "the crop is wide enough".

## Setup

    python3 -m tools.omr.staff_labels_surya --bootstrap    # makes .venv-surya
    brew install llama.cpp                                 # the CPU backend

Surya auto-spawns the llama.cpp server and pulls a 650M GGUF on first use.
Everything is host-side: the backend container has no Node for the Maestro
bridge and it has no Surya either, by the same personal-use logic.
"""
from __future__ import annotations

import base64
import contextlib
import json
import logging
import os
import re
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from .instruments import lookup
from .staff_labels import StaffLabel
from .staff_labels_vision import MarginCrop, build_margin_crop
from .types import PageWithStaves, Staff

logger = logging.getLogger(__name__)

_REPO_ROOT = Path(__file__).resolve().parents[2]
_WORKER = Path(__file__).resolve().parent / "_surya_worker.py"

#: Where `--bootstrap` puts the venv, and where the bridge looks for it.
VENV_DIR = _REPO_ROOT / ".venv-surya"

REQUIREMENT = "surya-ocr>=0.22"

#: Generous because the FIRST call pays for spawning llama.cpp and loading a
#: 650M GGUF — about 70 s — while each system after it takes ~1.5 s.
DEFAULT_TIMEOUT_S = float(os.environ.get("OMR_SURYA_TIMEOUT_S", "900"))

#: Keep the llama.cpp server alive between runs. OFF by default because the
#: resident process holds ~1.7 GB and appearing unbidden on someone's machine is
#: not a decision a library gets to make. Measured on a 17-staff page, three
#: consecutive reads:
#:
#:     off (spawn + load + kill each time)   17.5s   15.9s   15.8s
#:     on  (server survives, next run attaches) 5.9s    4.7s    4.7s
#:
#: Surya implements the persistence itself — a sentinel file plus a health probe
#: (`surya.inference.backends.spawn.attach_or_spawn`) — so this is a flag, not a
#: server we have to write. The residue at 4.7 s is the worker's own torch
#: import, which only a long-lived PYTHON process would remove.
KEEP_ALIVE = os.environ.get("OMR_SURYA_KEEP_ALIVE", "").lower() in ("1", "true", "yes")

#: Where Surya records the running server. Read directly rather than through
#: surya's private `_sentinel_path`, because `--stop` has to work from the
#: host's 3.9 where surya is not importable.
SENTINEL = Path(os.environ.get(
    "OMR_SURYA_SENTINEL",
    os.path.expanduser("~/.cache/datalab/surya/llamacpp_server.json"),
))


#: Longest string `read_crops_text` will accept as a reading of one crop.
#:
#: The rung is a generative 650M model driven by llama.cpp, and it degenerates:
#: asked what a crop a few staff spaces tall says, it has returned an English
#: essay ("1. A statistical analysis of the data is conducted…", repeated to
#: item 64) and, on another page, `'- 8 - - 9 - - 10 - …'`. Neither is in the
#: crop. Nothing here controls decode — `temperature`, `top_p`, `seed`,
#: `n_predict` and `repeat_penalty` appear nowhere in `tools/omr` — so this is
#: a guard, not a fix for the cause.
#:
#: MEASURED over all committed transcriptions carrying a `direction_text` block
#: (113 files scanned, 45 have one; 438 strings reached the lexicon). The
#: distinct string lengths at 30 characters and above are
#:
#:     34, 41, 47, 48, 55, 144, 854
#:
#: Everything at or below 55 is a plausible reading of ink really on the page —
#: the 47/48s are a LilyPond fixture's own `CC0 1.0 Universal` footer, the 41s
#: and 55 a repeated `Cresc.` — while 144 and 854 are the two runaways. The
#: widest empty interval is (55, 144); ANY cap in 56..143 gives the identical
#: verdict on all 438 measured strings. 120 is chosen inside it.
#:
#: ⚠️ **The 55 is the wrong number to size the headroom against, and sizing
#: against it UNDERSTATES the margin.** 55 is itself a decoder repetition the
#: lexicon refuses; it is a plausible reading of ink, not a reading anything
#: kept. The collateral question — can this cap cost a real direction? — is
#: answered by the strings the pipeline ACCEPTED AND PLACED: n=86, lengths
#: 3..17 with distinct values {3,4,5,6,7,14,16,17}, the longest being
#: `'Un poco sostenuto'` and `'Allegro con brio.'` at 17 characters, and **none
#: over 120**. So against genuine directions the headroom is **7x**, not the
#: 2.2x a comparison with 55 suggests. That is the check that shows the cap
#: cannot cost a reading, and it is the one to re-run if the cap is ever moved.
#:
#: Unlike `_surya_worker._RUNAWAY_HEIGHT_FRACTION`, which had to be expressed
#: as a ratio to the system's own tick span, this needs no scale term: a
#: character count is already dimensionless, and a printed direction is a short
#: phrase whatever the DPI or the staff space.
#:
#: ⚠️ This is a READER-side sanity check and stops there. Whether a string is
#: MUSICAL is `direction_lexicon`'s question — including decoder repetition
#: (`'Cresc. Cresc. Cresc. …'`, 55 chars), which the lexicon already refuses by
#: name. Do not grow this into a semantic filter.
#:
#: ⚠️ **A live Surya run would not test this and is not the missing evidence.**
#: The guard is a pure length test AFTER the subprocess boundary and depends on
#: nothing the model does except how long its string is, which is why the tests
#: stub the worker. What a live run WOULD buy is a bigger sample of runaway
#: lengths, i.e. the only thing that could move this constant. To collect it:
#: on a PRIVATE `llama-server` — never the shared resident one, see the
#: keep-alive warning in CLAUDE.md — run `OMR_DIRECTION_READERS=surya` over the
#: 11 scan-benchmark pages N times and record the length of every string.
RUNAWAY_TEXT_MAX_CHARS = 120


def is_runaway_read(text: str) -> bool:
    """True when a crop's reading is too long to be a reading of that crop.

    Public so the boundary it draws can be tested directly, for the same reason
    `staff_labels_tesseract.strip_line_fragments` is —
    `TestThePredicateItself` in `tests/test_surya_runaway_read.py` does exactly
    that, separately from the tests that drive it through `read_crops_text`.
    """
    return len(text) > RUNAWAY_TEXT_MAX_CHARS


class SuryaLabelError(RuntimeError):
    """The reader could not run — bad input, or the venv is missing."""


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.605: a crop the reader never answered is UNREAD, never "no text"
# ─────────────────────────────────────────────────────────────────────────────

class UnreadText(str):
    """A word crop the reader never answered: equal to `""` (so every caller
    writes no word, exactly as before) but told apart by `isinstance` and
    carrying its `reason`."""

    reason: str = ""

    def __new__(cls, reason: str = ""):
        obj = super().__new__(cls, "")
        obj.reason = reason
        return obj


class UnreadLabels(dict):
    """A margin crop the reader never answered: an empty `{staff: label}` that
    is told apart from a crop that was read and printed nothing."""

    def __init__(self, reason: str = ""):
        super().__init__()
        self.reason = reason


class SuryaUnread(SuryaLabelError):
    """Some of the page's margin crops were never answered, after a second ask
    on a fresh server. `labels` holds what the answered crops read;
    `unread_staff` the staves of the crops that were not. The label cascade
    must not treat those staves as read-and-blank (it would hand them to
    Tesseract): they are "cannot tell"."""

    def __init__(self, reason: str, labels, unread_staff):
        super().__init__(f"unread: {reason} on {len(unread_staff)} staves")
        self.reason = reason
        self.labels = list(labels)
        self.unread_staff = frozenset(unread_staff)


#: Every crop that came back unread in this process, in order: `kind`
#: (`staff_label` for a margin crop, `text_crop` for a word-sized one),
#: `reason`, `retried`, and whether the second ask READ it. Drained per page
#: by `staged.run_meter.page_done`, which only reports it.
_UNREAD_EVENTS: list[dict] = []


def drain_unread_events() -> list[dict]:
    """The unread events since the last drain (and forget them)."""
    out = list(_UNREAD_EVENTS)
    del _UNREAD_EVENTS[:]
    return out


def _entry_unread(entry: dict) -> str | None:
    """Why a worker entry was never answered, or None if it was answered.
    A worker-side exception ("error") is also an answer nobody gave."""
    if entry.get("unread"):
        return str(entry["unread"])
    if entry.get("error"):
        return "reader error: " + str(entry["error"])[:120]
    return None


def interpreter() -> Path:
    """The Python that has surya, or an error saying how to make one."""
    override = os.environ.get("OMR_SURYA_PYTHON")
    for candidate in ([Path(override)] if override else []) + [VENV_DIR / "bin" / "python"]:
        if candidate.is_file():
            return candidate
    raise SuryaLabelError(
        "no surya interpreter found.\n"
        f"  expected: {VENV_DIR / 'bin' / 'python'}\n"
        "  create it with: python3 -m tools.omr.staff_labels_surya --bootstrap\n"
        "  and install the CPU backend: brew install llama.cpp\n"
        f"  or point OMR_SURYA_PYTHON at a Python >= 3.10 with {REQUIREMENT!r}."
    )


def available() -> bool:
    """True when the free reader can run — callers degrade rather than fail."""
    try:
        interpreter()
    except SuryaLabelError:
        return False
    return True


def _base_python_for_venv() -> str:
    for minor in range(14, 9, -1):
        found = shutil.which(f"python3.{minor}")
        if found:
            return found
    raise SuryaLabelError(
        "no Python >= 3.10 on PATH; surya-ocr requires it (the host's is 3.9). "
        "Install one, e.g. `brew install python@3.13`."
    )


def bootstrap(*, force: bool = False) -> Path:
    """Create `.venv-surya` and install surya-ocr into it."""
    python = VENV_DIR / "bin" / "python"
    if python.is_file() and not force:
        return python
    base = _base_python_for_venv()
    subprocess.run([base, "-m", "venv", str(VENV_DIR)], check=True)
    subprocess.run([str(python), "-m", "pip", "install", "--quiet",
                    "--upgrade", "pip"], check=True)
    subprocess.run([str(python), "-m", "pip", "install", "--quiet",
                    REQUIREMENT], check=True)
    if not shutil.which("llama-server"):
        logger.warning("surya venv is ready but llama.cpp is not installed; "
                       "run `brew install llama.cpp` before reading a page")
    return python


def resident_server() -> dict | None:
    """The keep-alive server Surya has running, or None.

    The sentinel outlives a crash, so a live PID is checked rather than trusted.
    """
    try:
        info = json.loads(SENTINEL.read_text())
        pid = int(info["pid"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    try:
        os.kill(pid, 0)          # signal 0 = "does this process exist"
    except OSError:
        return None
    return info


def stop_server() -> bool:
    """Stop the resident server and clear its sentinel. True if one was running."""
    import signal

    info = resident_server()
    if info is None:
        SENTINEL.unlink(missing_ok=True)
        return False
    try:
        os.kill(int(info["pid"]), signal.SIGTERM)
    except OSError as exc:
        raise SuryaLabelError(f"could not stop pid {info['pid']}: {exc}") from exc
    SENTINEL.unlink(missing_ok=True)
    return True


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.605: every worker this run starts owns its OWN llama-server
# ─────────────────────────────────────────────────────────────────────────────
#
# A worker is started with `--state-dir DIR` (a fresh temporary directory per
# worker), and surya keeps that server's sentinel there instead of in the
# machine-wide SENTINEL above. So a run never attaches to another run's
# server, never advertises its own, and the stop below can only ever name a
# pid that the sentinel in OUR directory names. The shared SENTINEL is now
# used only by the `--serve` / keep-alive path, which shares on purpose.

_PRIVATE_SENTINEL = "llamacpp_server.json"


def _new_state_dir() -> str:
    return tempfile.mkdtemp(prefix="omr-surya-run-")


def _worker_cmd(state_dir: str | None, *, serve: bool) -> list[str]:
    cmd = [str(interpreter()), str(_WORKER)]
    if serve:
        cmd.append("--serve")
    if state_dir:
        cmd += ["--state-dir", state_dir]
    return cmd


def _private_server(state_dir: str | None) -> dict | None:
    """The server named in OUR state directory, or None."""
    if not state_dir:
        return None
    try:
        return json.loads((Path(state_dir) / _PRIVATE_SENTINEL).read_text())
    except (OSError, ValueError):
        return None


def _private_server_alive(state_dir: str | None) -> bool | None:
    """True/False: does OUR server answer its health check; None: no server."""
    info = _private_server(state_dir)
    if not info or not info.get("port"):
        return None
    import urllib.request                                   # noqa: PLC0415
    try:
        with urllib.request.urlopen(
                f"http://127.0.0.1:{int(info['port'])}/health", timeout=2) as r:
            return r.status == 200
    except Exception:                                         # noqa: BLE001
        return False


def _stderr_file(state_dir: str):
    """The serving worker's error output goes to a file in its own state
    directory, never to a pipe nobody reads: a pipe fills (64 KB) with surya's
    per-request warnings against a dead server and then BLOCKS the worker,
    which reads exactly like a hung read. The parent's handle is closed when
    the child has it; the count of failed requests in it is logged at stop."""
    return open(Path(state_dir) / "worker.stderr.log", "ab")


def _is_llama_server(pid: int) -> bool:
    try:
        out = subprocess.run(["ps", "-p", str(pid), "-o", "comm="],
                             capture_output=True, text=True, timeout=5).stdout
    except Exception:                                         # noqa: BLE001
        return False
    return "llama-server" in out


def _stop_private_server(state_dir: str | None) -> None:
    """Stop the server OUR worker started (named only in our own directory),
    then remove the directory. A worker closed cleanly has already stopped it
    (surya's atexit); one that was KILLED has not, and this is what keeps it
    from outliving the run. Never touches a pid our directory does not name,
    and checks the pid is still a llama-server before signalling it."""
    if not state_dir:
        return
    info = _private_server(state_dir)
    pid = None
    try:
        pid = int(info["pid"]) if info and info.get("pid") else None
    except (TypeError, ValueError):
        pid = None
    if pid and _is_llama_server(pid):
        try:
            os.kill(pid, signal.SIGTERM)
            for _ in range(40):
                time.sleep(0.25)
                os.kill(pid, 0)
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
        logger.info("surya: stopped this run's own server (pid %s)", pid)
    try:
        log = (Path(state_dir) / "worker.stderr.log").read_text(errors="replace")
        n_fail = log.count("Inference error")
        if n_fail:
            logger.warning("surya: %d failed request(s) in this worker's log",
                           n_fail)
    except OSError:
        pass
    shutil.rmtree(state_dir, ignore_errors=True)


#: Surya writes a STACKED pair of numerals as a LaTeX fraction, because a stack
#: is what the page prints: Breitkopf's Brahms 1 puts the horn part numbers
#: "1." over "2." beside "in C", and the reader returns `in C \frac{1}{2}`.
#:
#: They are PART NUMBERS, which `instruments.normalize_label` already exists to
#: drop — but the CONTROL WORD is not a number, so it survives into the matched
#: string and dilutes `coverage`: `Clar. \frac{1}{2}` resolves to Clarinet at
#: **medium** where `Clar. 1.2.` resolves at high (coverage 0.5 against 1.0).
#:
#: This is folded HERE and not in the lexicon on purpose. LaTeX is Surya's
#: output format, not something a printed margin contains, and `_surya_worker`
#: already turns that worker's HTML into plain text at this same boundary; the
#: lexicon's job is to match printed strings, and teaching it markup would put a
#: reader's quirk in the one module every reader shares. It also means the raw
#: `StaffLabel.text` a human reads back is the label, not the markup.
_LATEX_CONTROL = re.compile(r"\\[dt]?frac(?![a-z])")

#: Only stripped from strings that actually carry the control word. `|` is a
#: character `instruments._OCR_FOLD` reads as an `i` — a part number `II.` comes
#: back as `||.` often enough to matter — so deleting bars everywhere would cost
#: more than the markup does.
_MATH_PUNCTUATION = re.compile(r"[{}|｜]+")


def _plain_text(text: str) -> str:
    """Fold Surya's LaTeX markup back to the characters it stands for."""
    if not _LATEX_CONTROL.search(text):
        return text
    folded = _MATH_PUNCTUATION.sub(" ", _LATEX_CONTROL.sub(" ", text))
    return re.sub(r"\s+", " ", folded).strip()



# ─────────────────────────────────────────────────────────────────────────────
# A worker the RUN owns, so the model load is paid once instead of per call
# ─────────────────────────────────────────────────────────────────────────────

#: The open session, or None. Module-level because the two consumers
#: (`read_staff_labels_surya` for margin labels, `read_crops_text` for
#: direction words) sit in different modules and must not have to thread a
#: handle through the whole pipeline to share one process.
_SESSION: dict | None = None


class _SessionGone(Exception):
    """The worker died or stopped answering. Never raised to a caller: the
    dispatcher falls back to a one-shot spawn, because losing a page to an
    optimisation is a strictly worse outcome than paying the model load."""


@contextlib.contextmanager
def worker_session(*, enabled: bool = True):
    """Keep ONE worker alive for the block, model loaded, jobs streamed to it.

    ⚠️⚠️ WHAT THIS IS FOR, MEASURED. The model load is paid PER SPAWN and
    nothing shares it: over 24 paired calls a second
    `read_staff_labels_surya` in the same python process costs **+0.12 s
    MORE** than the first (`benchmarks/omr-surya-staged-cost-2026-09/
    FINDINGS.md`). A staged page pays ~17 s twice -- margin labels, then
    direction words -- and the two calls are ADJACENT in `gather()` yet share
    nothing, because each spawns a fresh worker which spawns a fresh
    `llama-server`.

    ⚠️ IT DOES NOT TOUCH SHARED STATE, and that is the design constraint
    rather than a nicety. surya's own keep-alive writes a MACHINE-GLOBAL
    sentinel -- `surya.inference.backends.spawn._cache_dir()` hardcodes
    `~/.cache/datalab/surya` with no env override, checked in the venv -- so a
    keep-alive server is shared with every other session on the machine, which
    CLAUDE.md records costing a sibling agent a multi-hour run. Here the
    process tree is ours: our worker holds the model, its `llama-server` is
    its child, and surya's atexit kills that child when we close the session.
    `SURYA_INFERENCE_KEEP_ALIVE` is deliberately NOT set, so nothing outlives
    the block.

    ⚠️ FAILURE IS ALWAYS A FALLBACK, NEVER AN ERROR. If the worker will not
    start, dies, or answers with something unparseable, the session closes
    itself and every later call spawns one-shot exactly as before. An
    optimisation that can lose a page is not one.
    """
    global _SESSION
    if not enabled or _SESSION is not None or not available():
        yield None
        return
    # ROADMAP 2.605: the worker gets a state directory of its own, so the
    # server it spawns is this run's alone (see `_stop_private_server`). The
    # old teardown compared the SHARED sentinel's pid before and after and
    # stopped any pid that had changed -- which, with two runs on the machine,
    # stops the OTHER run's server.
    state_dir = _new_state_dir()
    proc = None
    try:
        with _stderr_file(state_dir) as err:
            proc = subprocess.Popen(
                _worker_cmd(state_dir, serve=True),
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=err, text=True, env=dict(os.environ))
        ready = proc.stdout.readline()
        if not ready or "ready" not in ready:
            raise _SessionGone("worker did not report ready")
        _SESSION = {"proc": proc, "jobs": 0, "fell_back": 0,
                    "state_dir": state_dir}
        logger.info("surya: worker session open (pid %s) -- the model load is "
                    "paid once for this run", proc.pid)
        yield _SESSION
    except Exception as exc:                                  # noqa: BLE001
        logger.warning("surya: could not open a worker session (%s); every "
                       "call will spawn one-shot as before", exc)
        yield None
    finally:
        st = _SESSION
        _SESSION = None
        if st is not None:
            logger.info("surya: worker session closing after %d job(s), "
                        "%d fell back", st["jobs"], st["fell_back"])
            if st["proc"] is not proc:
                # a session re-opened by `_reopen_session`
                _close_worker(st["proc"])
                _stop_private_server(st.get("state_dir"))
        if proc is not None:
            _close_worker(proc)
        _stop_private_server(state_dir)


def _close_worker(proc) -> None:
    if proc.poll() is not None:
        return
    try:
        proc.stdin.close()
        proc.wait(timeout=30)
    except Exception:                                         # noqa: BLE001
        proc.kill()


def _reopen_session(timeout_s: float = 120.0) -> bool:
    """Start a fresh serving worker after the crop wall-time guard killed the
    session, so the NEXT crop does not pay a one-shot spawn (model load, ~70 s)
    inside its own 20 s deadline and read as empty. Held-out run 2026-10-08:
    without this, every crop after the first abandoned one was lost."""
    global _SESSION
    if _SESSION is not None or not available():
        return _SESSION is not None
    state_dir = _new_state_dir()
    try:
        with _stderr_file(state_dir) as err:
            proc = subprocess.Popen(
                _worker_cmd(state_dir, serve=True),
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=err, text=True, env=dict(os.environ))
        ready, _, _ = select.select([proc.stdout], [], [], timeout_s)
        line = proc.stdout.readline() if ready else ""
        if "ready" not in (line or ""):
            proc.kill()
            _stop_private_server(state_dir)
            return False
        _SESSION = {"proc": proc, "jobs": 0, "fell_back": 0,
                    "state_dir": state_dir}
        return True
    except Exception as exc:                                  # noqa: BLE001
        logger.warning("surya: could not re-open the session (%s)", exc)
        _stop_private_server(state_dir)
        return False


def _session_dispatch(job: dict, timeout_s: float) -> dict | None:
    """Run `job` on the open session, or return None to mean "spawn one-shot"."""
    st = _SESSION
    if st is None:
        return None
    proc = st["proc"]
    try:
        if proc.poll() is not None:
            raise _SessionGone(f"worker exited {proc.returncode}")
        proc.stdin.write(json.dumps(job) + "\n")
        proc.stdin.flush()
        # ⚠️ A BLOCKING readline ON A DEAD WORKER IS A HANG, and CLAUDE.md
        # records a starved run reading exactly like one. The deadline makes
        # the failure a fallback instead.
        ready, _, _ = select.select([proc.stdout], [], [], timeout_s)
        if not ready:
            raise _SessionGone(f"worker silent for {timeout_s}s")
        line = proc.stdout.readline()
        if not line:
            raise _SessionGone("worker closed its output")
        st["jobs"] += 1
        return json.loads(line)
    except Exception as exc:                                  # noqa: BLE001
        logger.warning("surya: session job failed (%s); falling back to a "
                       "one-shot spawn and closing the session", exc)
        st["fell_back"] += 1
        global _LAST_BREAK
        # ROADMAP 2.605: asked BEFORE the session (and its server) is closed,
        # so a crop the guard abandoned can say whether the server was gone.
        _LAST_BREAK = ("server unreachable"
                       if _private_server_alive(st.get("state_dir")) is False
                       else f"no answer in {timeout_s:.0f}s")
        _close_broken_session()
        return None


#: Why the last session job failed (ROADMAP 2.605), for the per-crop guard.
_LAST_BREAK = ""


def _close_broken_session() -> None:
    global _SESSION
    st, _SESSION = _SESSION, None
    if st is None:
        return
    proc = st["proc"]
    if proc.poll() is None:
        try:
            proc.kill()
        except Exception:                                     # noqa: BLE001
            pass
    # A killed worker's atexit never runs: stop its server ourselves.
    _stop_private_server(st.get("state_dir"))


def _fresh_reader() -> None:
    """Before a second ask: throw away the worker AND its server, and start a
    new pair (ROADMAP 2.605). With no session open the second ask is a
    one-shot spawn, which is a fresh pair by construction."""
    if _SESSION is None:
        return
    _close_broken_session()
    if not _reopen_session():
        logger.warning("surya: could not start a fresh worker for the second "
                       "ask; it goes one-shot")


def _dispatch_answered(job: dict, key: str, kind: str, *,
                       timeout_s: float | None, keep_alive: bool | None,
                       one_shot_fallback: bool = True) -> list[dict]:
    """`_dispatch(job)[key]`, with every entry the reader never answered asked
    ONCE more on a fresh worker and server (ROADMAP 2.605). An entry still
    unanswered keeps its `unread` reason; each one is counted in
    `_UNREAD_EVENTS`."""
    entries = list(_dispatch(job, timeout_s=timeout_s, keep_alive=keep_alive,
                             one_shot_fallback=one_shot_fallback
                             ).get(key, []))
    bad = [i for i, e in enumerate(entries) if _entry_unread(e)]
    if not bad:
        return entries
    reasons = {i: _entry_unread(entries[i]) for i in bad}
    logger.warning("surya: %d of %d %s crop(s) unread (%s); asking again on a "
                   "fresh server", len(bad), len(entries), kind,
                   sorted(set(reasons.values())))
    _fresh_reader()
    again: list[dict] = []
    try:
        again = list(_dispatch(dict(job, **{key: [job[key][i] for i in bad]}),
                               timeout_s=timeout_s, keep_alive=keep_alive,
                               one_shot_fallback=one_shot_fallback
                               ).get(key, []))
    except SuryaLabelError as exc:
        logger.warning("surya: the second ask failed too (%s)", exc)
    for n, i in enumerate(bad):
        second = again[n] if n < len(again) else {"unread": "no second answer"}
        why = _entry_unread(second)
        _UNREAD_EVENTS.append({"kind": kind, "reason": reasons[i],
                               "retried": True, "read_on_retry": why is None,
                               **({} if why is None else {"reason_retry": why})})
        entries[i] = second if why is None else dict(second, unread=why)
    return entries


def _dispatch(job: dict, *, timeout_s: float | None,
              keep_alive: bool | None, one_shot_fallback: bool = True) -> dict:
    """The payload for one job: through the open session if there is one,
    else a one-shot spawn exactly as before.

    ⚠️ BOTH CALLERS GO THROUGH HERE so the session can never serve one of
    them and not the other -- which would leave the per-page saving half
    taken and make any timing of it meaningless.
    """
    timeout = timeout_s if timeout_s is not None else DEFAULT_TIMEOUT_S
    had_session = _SESSION is not None
    payload = _session_dispatch(job, timeout)
    if payload is not None:
        if "error" in payload:
            raise SuryaLabelError(payload["error"])
        return payload
    if had_session and not one_shot_fallback:
        # The per-crop wall-time guard: a session that ran out its deadline
        # is NOT re-asked from scratch (that would double the wait).
        raise SuryaLabelError(f"surya session gave no answer in {timeout}s")

    env = dict(os.environ)
    shared = KEEP_ALIVE if keep_alive is None else keep_alive
    # ROADMAP 2.605: a one-shot worker owns its server too, unless keep-alive
    # was asked for -- the one case that shares the machine-wide server on
    # purpose (`--serve`, OMR_SURYA_KEEP_ALIVE=1).
    state_dir = None if shared else _new_state_dir()
    if shared:
        env["SURYA_INFERENCE_KEEP_ALIVE"] = "true"
    try:
        proc = subprocess.run(
            _worker_cmd(state_dir, serve=False),
            input=json.dumps(job), capture_output=True, text=True, env=env,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise SuryaLabelError(f"surya timed out after {exc.timeout}s") from exc
    finally:
        _stop_private_server(state_dir)
    if proc.returncode != 0 and not proc.stdout.strip():
        raise SuryaLabelError(
            f"surya worker failed (exit {proc.returncode}):\n"
            f"{proc.stderr.strip()[-2000:]}"
        )
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise SuryaLabelError(
            "surya worker returned non-JSON:\n"
            f"stdout: {proc.stdout.strip()[:400]}\n"
            f"stderr: {proc.stderr.strip()[-1200:]}"
        ) from exc
    if "error" in payload:
        raise SuryaLabelError(payload["error"])
    return payload


def read_crops_surya(crops: list[MarginCrop], *,
                     timeout_s: float | None = None,
                     keep_alive: bool | None = None) -> list[dict[int, str]]:
    """`{staff_index: printed label}` per crop, in one subprocess.

    One process for every crop on the page on purpose: the model load dominates
    and is paid once.
    """
    return [labels for labels, _between in read_crops_surya_full(
        crops, timeout_s=timeout_s, keep_alive=keep_alive)]


def read_crops_surya_full(crops: list[MarginCrop], *,
                          timeout_s: float | None = None,
                          keep_alive: bool | None = None
                          ) -> list[tuple[dict[int, str], list[dict]]]:
    """`(labels, between)` per crop: `read_crops_surya`'s answer plus the
    blocks the worker found centred BETWEEN two adjacent staves (ROADMAP 2.95).
    """
    if not crops:
        return []
    job = {"systems": [{
        "png_b64": base64.standard_b64encode(crop.png).decode("ascii"),
        "staff_indices": list(crop.staff_indices),
        "tick_ys": list(crop.tick_ys),
        "gutter_px": crop.gutter_px,
    } for crop in crops]}

    entries = _dispatch_answered(job, "systems", "staff_label",
                                 timeout_s=timeout_s, keep_alive=keep_alive)

    out: list[tuple[dict[int, str], list[dict]]] = []
    for entry in entries:
        why = _entry_unread(entry)
        if why:
            # ROADMAP 2.605: never answered, even on a fresh server -- an
            # empty dict that says so, not a margin that printed nothing.
            logger.warning("surya: margin crop UNREAD: %s", why)
            out.append((UnreadLabels(why), []))
            continue
        out.append(({int(k): _plain_text(v)
                     for k, v in (entry.get("labels") or {}).items()},
                    [dict(b, text=_plain_text(str(b.get("text", ""))))
                     for b in (entry.get("between") or [])]))
    return out


#: A margin text that is a crook/key in parentheses and NOTHING ELSE --
#: `(C)`, `(Es)`, `(B)`. Same shape as `staged.adjudicators.identity.
#: _bare_crook`, restated here because this module is READER code and may not
#: import the staged package.
_BARE_CROOK = re.compile(r"[\s.,;:]*\(([^)]+)\)[\s.,;:]*")


def spread_shared_words(texts: dict[int, str], between: list[dict]
                        ) -> tuple[dict[int, str], dict[int, str]]:
    """Complete each half of a braced pair with the word printed between them.

    ROADMAP 2.95. `(C)` / `Hr.` / `(Es)` is ONE word and two crooks: an
    instrument word centred between two adjacent staves names both, each with
    its own crook, WORD FIRST (`Hr. (C)`, `Hr. (Es)`: `instruments.lookup`
    reads a crook only after the word, so `(C) Hr.` would read the horn's
    default F) (convention assumed, see `benchmarks/omr-staff-identity-
    2026-09/FINDINGS.md` section 2.95). Returns `(new_texts, shared)` where
    `shared` maps a staff index to the word it was completed with.

    Refuses (leaves both staves exactly as read) unless ALL of:

    * the block is centred between two ADJACENT staves of one system (the
      worker's own `between` report -- a word with no staff on both sides is
      never in it);
    * the word is a lexicon hit (`lookup`) -- an OCR fragment is not spread;
    * BOTH flanking staves read a bare crook, OR one reads a bare crook and
      the other already carries this very word with its crook (the worker
      handed the word to the nearer tick). A flanking staff with any OTHER
      text (its own full name) or none at all is a pair the word does not
      demonstrably name, so nothing is spread;
    * the same two staves are not claimed by two different words.
    """
    new = dict(texts)
    shared: dict[int, str] = {}
    claimed: set[int] = set()
    for blk in between:
        word = str(blk.get("text", "")).strip()
        up, lo = blk.get("upper"), blk.get("lower")
        if not word or up is None or lo is None:
            continue
        if _BARE_CROOK.fullmatch(word) or lookup(word) is None:
            continue
        if up in claimed or lo in claimed:
            continue

        def role(idx: int) -> str | None:
            t = (texts.get(idx) or "").strip()
            if _BARE_CROOK.fullmatch(t):
                return "bare"
            rest = t.replace(word, " ", 1)
            if word in t and (not rest.strip()
                              or _BARE_CROOK.fullmatch(rest.strip())):
                return "has_word"
            return None

        r_up, r_lo = role(up), role(lo)
        if r_up is None or r_lo is None or (r_up, r_lo) == ("has_word",
                                                              "has_word"):
            continue
        if r_up == "bare":
            new[up] = f"{word} {texts[up].strip()}"
            shared[up] = word
        if r_lo == "bare":
            new[lo] = f"{word} {texts[lo].strip()}"
            shared[lo] = word
        claimed.update((up, lo))
    return new, shared


def read_crops_text(crops: list, *,
                    timeout_s: float | None = None,
                    keep_alive: bool | None = None,
                    max_tokens: int | None = None,
                    crop_timeout_s: float | None = None) -> list[str]:
    """Plain OCR for a list of BGR image arrays — one string per crop.

    The second thing this venv is good for. `direction_text` needs to read a
    word out of a crop it cut itself, which is the same model on a different
    shape of input, so it goes through the same subprocess rather than standing
    up a second one: the 650M GGUF load dominates either caller's cost and is
    paid once per process, not once per crop.

    A crop that reads as nothing comes back as `""`, never as an exception —
    the caller's job is to gate what was read, and a blank crop is a legitimate
    answer to "what does this say".

    `max_tokens` (an int, or a callable crop -> int, asked per crop) caps what Surya may GENERATE per crop (the worker lowers
    `SURYA_MAX_TOKENS_FULL_PAGE` and the block ceiling for this job only; the
    margin-label reader never passes it). A crop that makes the decoder loop
    otherwise runs to 12,288 tokens, 100-290 s, and returns text the runaway
    gate then refuses anyway.

    `crop_timeout_s` is the belt-and-braces: with it, each crop is its own job
    with that wall-time deadline, and a crop that exceeds it reads as `""` (the
    session is closed and the next crop pays a respawn; no retry of the slow
    crop). Without it, behaviour is exactly as before.
    """
    if not crops:
        return []
    import cv2                                              # noqa: PLC0415

    encoded = []
    for crop in crops:
        ok, buf = cv2.imencode(".png", crop)
        encoded.append(base64.standard_b64encode(buf.tobytes()).decode("ascii")
                       if ok else "")

    job: dict[str, Any] = {"crops": encoded}
    if max_tokens is not None and not callable(max_tokens):
        job["max_tokens"] = int(max_tokens)
    if callable(max_tokens) and crop_timeout_s is None:
        job["max_tokens"] = max(int(max_tokens(c)) for c in crops)
    if crop_timeout_s is None:
        entries = _dispatch_answered(job, "crops", "text_crop",
                                     timeout_s=timeout_s, keep_alive=keep_alive)
    else:
        entries = []
        had_session = _SESSION is not None
        for b64 in encoded:
            one = dict(job, crops=[b64])
            if callable(max_tokens):
                one["max_tokens"] = int(max_tokens(crops[len(entries)]))
            if had_session and _SESSION is None:
                _reopen_session()
            try:
                got = _dispatch_answered(one, "crops", "text_crop",
                                         timeout_s=crop_timeout_s,
                                         keep_alive=keep_alive,
                                         one_shot_fallback=False)
                entries.append(got[0] if got else {"text": ""})
            except SuryaLabelError as exc:
                # ROADMAP 2.605: the guard's crop is UNREAD, with why. A dead
                # server is asked again once on a fresh one; a live server
                # that was merely slow is not (that would double the wait).
                why = _LAST_BREAK or "no answer"
                logger.warning("surya: crop abandoned (%s; %s)", exc, why)
                entry = {"text": "", "unread": why}
                if why == "server unreachable":
                    if _SESSION is None:
                        _reopen_session()
                    try:
                        got = _dispatch(one, timeout_s=crop_timeout_s,
                                        keep_alive=keep_alive,
                                        one_shot_fallback=False
                                        ).get("crops", [])
                        if got and not _entry_unread(got[0]):
                            entry = got[0]
                    except SuryaLabelError:
                        pass
                    _UNREAD_EVENTS.append({
                        "kind": "text_crop", "reason": why, "retried": True,
                        "read_on_retry": "unread" not in entry})
                else:
                    _UNREAD_EVENTS.append({"kind": "text_crop", "reason": why,
                                           "retried": False,
                                           "read_on_retry": False})
                entries.append(entry)

    out = []
    n_runaway = 0
    for entry in entries:
        why = _entry_unread(entry)
        if why:
            logger.warning("surya: word crop UNREAD: %s", why)
            out.append(UnreadText(why))
            continue
        text = entry.get("text") or ""
        # Refused LOUDLY and per crop, never quietly and never for the batch:
        # a runaway is the model generating instead of transcribing, and it is
        # indistinguishable downstream from a crop that legitimately says
        # nothing. `n_read` in the direction report counts a crop as read the
        # moment any rung returns a non-empty string, so leaving it in makes
        # "the OCR wrote an essay" look like "the OCR read this".
        #
        # ⚠️ THE WHOLE STRING GOES, INCLUDING A REAL-LOOKING PREFIX. The
        # 854-character essay opens `'cresc. '`, and that word was on the page,
        # so refusing it costs a direction. Keeping the prefix is still wrong
        # three ways: it would trust exactly the string this line has just
        # declared untrustworthy; nothing establishes that a runaway always
        # BEGINS with the real reading; and the other measured runaway (144
        # chars, `'- 8 - - 9 - …'`) has no real prefix at all — so the
        # counter-example is already in the corpus and the case that has one is
        # n=1. It is also `strip_line_fragments`' line: cleaning a reading and
        # REPAIRING one are different, and only the first is free. Revisit on a
        # measurement of how runaways begin, not on the next sighting.
        if is_runaway_read(text):
            n_runaway += 1
            logger.warning(
                "surya: REFUSED a runaway read — %d chars, cap %d. A crop a "
                "few staff spaces tall cannot print this, so the decoder "
                "generated rather than transcribed. First 60: %r",
                len(text), RUNAWAY_TEXT_MAX_CHARS, text[:60])
            out.append("")
            continue
        out.append(text)
    if n_runaway:
        logger.warning("surya: %d of %d crops refused as runaway reads",
                       n_runaway, len(out))
    return out


def read_staff_labels_surya(pws: PageWithStaves, *,
                            timeout_s: float | None = None,
                            keep_alive: bool | None = None) -> list[StaffLabel]:
    """Instrument labels for a page, read from the margin with Surya.

    Same return shape as `staff_labels.read_staff_labels` and
    `staff_labels_vision.read_staff_labels_vision`, so the three are
    interchangeable and a caller can fall through free -> free -> paid.
    """
    by_system: dict[int, list[Staff]] = {}
    for staff in sorted(pws.staves, key=lambda s: s.top_y):
        by_system.setdefault(staff.system_index, []).append(staff)

    ordered = sorted(by_system.items())
    crops, staves_for_crop = [], []
    for _system_index, staves in ordered:
        crop = build_margin_crop(pws, staves)
        if crop is None:
            continue
        crops.append(crop)
        staves_for_crop.append(staves)
    if not crops:
        return []

    per_crop = read_crops_surya_full(crops, timeout_s=timeout_s,
                                     keep_alive=keep_alive)

    out: list[StaffLabel] = []
    unread_staff: set[int] = set()
    unread_why = ""
    for staves, (texts, between) in zip(staves_for_crop, per_crop):
        if isinstance(texts, UnreadLabels):
            unread_staff.update(s.staff_index for s in staves)
            unread_why = texts.reason
            continue
        # ROADMAP 2.95: a word printed between two braced staves that each
        # carry only a crook names both. No flag (rule 9): it only ever fills
        # a staff that read a bare crook.
        texts, shared = spread_shared_words(texts, between)
        for staff in staves:
            text = texts.get(staff.staff_index)
            if not text:
                continue
            hit = lookup(text)
            out.append(StaffLabel(
                staff_index=staff.staff_index,
                text=text,
                instrument=hit.instrument if hit else None,
                fifths_offset=hit.fifths_offset if hit else 0,
                y_center_px=(staff.top_y + staff.bottom_y) / 2.0,
                confidence=hit.confidence if hit else "none",
                alias=hit.alias if hit else "",
                shared_word=shared.get(staff.staff_index, ""),
            ))
    if unread_staff:
        raise SuryaUnread(unread_why, out, unread_staff)
    return out


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bootstrap", action="store_true",
                    help="create .venv-surya and install surya-ocr, then exit")
    ap.add_argument("--force", action="store_true",
                    help="with --bootstrap, rebuild an existing venv")
    ap.add_argument("--check", action="store_true",
                    help="report whether the free reader is usable here")
    ap.add_argument("--serve", action="store_true",
                    help="start a persistent llama.cpp server and warm it, so "
                         "later runs skip the ~11s spawn-and-load. Holds about "
                         "1.7 GB until --stop.")
    ap.add_argument("--stop", action="store_true",
                    help="stop the persistent server started by --serve")
    args = ap.parse_args(argv)

    if args.bootstrap:
        print(f"surya venv ready: {bootstrap(force=args.force)}")
        return 0

    if args.stop:
        print("stopped the persistent server" if stop_server()
              else "no persistent server was running")
        return 0

    if args.serve:
        # Warming it here rather than telling the user to run a transcription
        # means --serve leaves the model LOADED, not merely the process up.
        from PIL import Image
        import io as _io

        buf = _io.BytesIO()
        Image.new("RGB", (240, 400), (255, 255, 255)).save(buf, format="PNG")
        warm = MarginCrop(png=buf.getvalue(), staff_indices=[0],
                          tick_ys=(200.0,), gutter_px=0)
        read_crops_surya([warm], keep_alive=True)
        info = resident_server()
        if info is None:
            print("server did not stay up — check `llama-server` is installed",
                  file=sys.stderr)
            return 1
        print(f"persistent server on port {info['port']} (pid {info['pid']})")
        print("set OMR_SURYA_KEEP_ALIVE=1 so runs attach to it instead of "
              "spawning their own; `--stop` when done.")
        return 0

    if args.check:
        ok = available()
        print(f"surya interpreter: {'yes' if ok else 'NO'}")
        print(f"llama.cpp backend: {'yes' if shutil.which('llama-server') else 'NO'}")
        info = resident_server()
        print(f"persistent server: "
              + (f"yes, port {info['port']} (pid {info['pid']})" if info else "no"))
        print(f"keep-alive default: {'on' if KEEP_ALIVE else 'off'} "
              "(OMR_SURYA_KEEP_ALIVE)")
        return 0 if ok else 1

    ap.error("give --bootstrap, --check, --serve or --stop")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
