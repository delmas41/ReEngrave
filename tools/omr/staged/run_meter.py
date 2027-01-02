"""How long each stage and each page of ONE staged run took, and how much memory it held (ROADMAP 2.249).

⚠️ MEASURES, NEVER DECIDES. Nothing here reads or writes the `Log`; a run with the meter is the same run without it.
It exists because the 20261031-night Brahms gather ran 12 h 49 min with an EMPTY log (every print buffered, nothing
flushed) and was killed with no record and no way to tell "more work" from "same work, swapping" (2.246).

* `start()` opens a meter for the run (`pipeline.run_staged_on`); `stage(name)` times a stage; `page_done(...)` is
  called by `pipeline.PreparedPages` as each page's GATHER finishes. Every event prints ONE flushed line to STDERR
  (`[run] ...`) -- page, stage, seconds, RSS now, peak RSS -- so an overnight log can be watched as it goes.
* `finish()` closes it; `last()` is the closed meter's summary, which the CLI stamps into `provenance["run"]`
  (timing and memory are facts about the RUN, like the settings, never about the reading).
"""
from __future__ import annotations

import contextlib
import gc
import resource
import sys
import time
from typing import Any, Dict, Iterator, List, Optional

_CURRENT: Optional["Meter"] = None
_LAST: Optional[Dict[str, Any]] = None


def rss_bytes() -> Optional[int]:
    """Resident memory now, or None when psutil is missing."""
    try:
        import psutil
        return int(psutil.Process().memory_info().rss)
    except Exception:
        return None


def peak_rss_bytes() -> int:
    """The process's peak resident memory so far (`ru_maxrss` is bytes on macOS, KiB on Linux)."""
    m = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(m if sys.platform == "darwin" else m * 1024)


def _gb(b: Optional[int]) -> Optional[float]:
    return None if b is None else round(b / 1e9, 2)


class Meter:
    def __init__(self) -> None:
        self.t0 = time.time()
        self.stages: Dict[str, float] = {}
        self.stage_peak_gb: Dict[str, Optional[float]] = {}
        self.pages: List[Dict[str, Any]] = []

    def line(self, text: str) -> None:
        now = rss_bytes()
        print(f"[run] {time.time() - self.t0:8.0f}s  {text}  rss {_gb(now)} GB  peak {_gb(peak_rss_bytes())} GB",
              file=sys.stderr, flush=True)

    def page_done(self, page_index: Any, n: int, total: int, prepare_s: float, gather_s: float) -> None:
        row = {"page": page_index, "prepare_s": round(prepare_s, 1), "gather_s": round(gather_s, 1),
               "rss_gb": _gb(rss_bytes()), "peak_rss_gb": _gb(peak_rss_bytes())}
        unread = _unread_on_this_page()
        if unread:
            row["word_reader_unread"] = unread
        self.pages.append(row)
        self.line(f"page {page_index} ({n}/{total}) prepare {prepare_s:.0f}s gather {gather_s:.0f}s"
                  + ("" if not unread else "  word reader UNREAD " + " ".join(
                      f"{k}={v['unread']}/{v['asked_again']}" for k, v in sorted(unread.items()))))


def _unread_on_this_page() -> Dict[str, Dict[str, int]]:
    """ROADMAP 2.605: the word reader's crops that came back unanswered on the page just gathered, by kind
    (`staff_label` / `text_crop`): `asked_again` (asked a second time on a fresh server), `read_on_retry` (the second
    ask read it), `unread` (still unread: no word written, no label). Empty when nothing went unread."""
    try:
        from .. import staff_labels_surya
        events = staff_labels_surya.drain_unread_events()
    except Exception:                                                 # noqa: BLE001
        return {}
    out: Dict[str, Dict[str, int]] = {}
    for e in events:
        k = out.setdefault(str(e.get("kind")), {"asked_again": 0, "read_on_retry": 0, "unread": 0})
        k["asked_again"] += int(bool(e.get("retried")))
        k["read_on_retry"] += int(bool(e.get("read_on_retry")))
        k["unread"] += int(not e.get("read_on_retry"))
    return out


def start() -> Meter:
    global _CURRENT
    _CURRENT = Meter()
    return _CURRENT


def current() -> Optional[Meter]:
    return _CURRENT


@contextlib.contextmanager
def stage(name: str) -> Iterator[None]:
    """Time one stage of the current run (a no-op when no run is open)."""
    m = _CURRENT
    if m is None:
        yield
        return
    m.line(f"{name} start")
    t = time.time()
    try:
        yield
    finally:
        m.stages[name] = round(m.stages.get(name, 0.0) + time.time() - t, 1)
        m.stage_peak_gb[name] = _gb(peak_rss_bytes())
        m.line(f"{name} done {time.time() - t:.0f}s")


def finish() -> Dict[str, Any]:
    """Close the current meter; its summary is `last()`."""
    global _CURRENT, _LAST
    m = _CURRENT
    _CURRENT = None
    if m is None:
        return {}
    _LAST = {"wall_s": round(time.time() - m.t0, 1), "stage_s": dict(m.stages),
             "peak_rss_gb_after_stage": dict(m.stage_peak_gb), "peak_rss_gb": _gb(peak_rss_bytes()),
             "pages": list(m.pages)}
    total: Dict[str, Dict[str, int]] = {}
    for row in m.pages:
        for kind, c in (row.get("word_reader_unread") or {}).items():
            t = total.setdefault(kind, {"asked_again": 0, "read_on_retry": 0, "unread": 0})
            for key in t:
                t[key] += int(c.get(key, 0))
    if total:                                   # ROADMAP 2.605: absent when nothing went unread
        _LAST["word_reader_unread"] = total
        m.line("word reader UNREAD over the run: " + " ".join(
            f"{k}: {v['unread']} unread, {v['read_on_retry']} read on a second ask" for k, v in sorted(total.items())))
    return _LAST


def last() -> Optional[Dict[str, Any]]:
    return _LAST


@contextlib.contextmanager
def fewer_collections():
    """ROADMAP 2.770, SPEED ONLY: look for garbage cycles less often while deciding. The record is millions of live
    objects, and Python re-walked all of them again and again (9 of 69 s on Litolff p4-5, 7 of them in 21 full passes).
    A collection frees only what nothing can reach, so how often it runs cannot change an answer. The thresholds found
    are put back; a collector that was switched off stays off."""
    was = gc.get_threshold()
    if was[0]:
        gc.set_threshold(max(was[0], 50_000), max(was[1], 20), max(was[2], 100))
    try:
        yield
    finally:
        gc.set_threshold(*was)
