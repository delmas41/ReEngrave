"""The whole fast tier once, unattended, with a short summary (ROADMAP 2.771).

    bash tools/omr/tests/nightly.sh

Runs in its OWN throwaway worktree of origin/main, which it makes and removes.
It merges nothing and changes nothing in anyone's tree. Writes
`library/_nightly-suite/<date>/summary.txt` (at most 15 lines) and refreshes
`library/_nightly-suite/timings.json`, which `covering` reads. Exit 0 pass,
1 something failed, 2 not run.

env: NIGHTLY_LOAD (15), NIGHTLY_WAIT_MIN (240), NIGHTLY_TIMEOUT_MIN (180),
NIGHTLY_WORKERS (4), NIGHTLY_REF (origin/main), NIGHTLY_SUITE_DIR.
"""
from __future__ import annotations

import collections
import datetime
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional, Tuple

from tools.omr.tests import covering as C

LOCK_STALE_S = 8 * 3600        # our own lock
RECORD_LOCK_STALE_S = 3600     # lane_report's: older than this is reported, never removed
MAX_FAILURE_LINES = 7
MAX_LINES = 15


def env(name: str, default: str) -> str:
    return os.environ.get(name) or default


def age_s(path: pathlib.Path) -> float:
    return time.time() - path.stat().st_mtime


def take_lock(lock: pathlib.Path) -> bool:
    """Our own lock: a directory holding the pid. A dead or very old one is taken over."""
    for _ in range(2):
        try:
            lock.mkdir(parents=True)
            (lock / "pid").write_text(str(os.getpid()))
            return True
        except FileExistsError:
            try:
                pid = int((lock / "pid").read_text())
                os.kill(pid, 0)
                alive = True
            except (OSError, ValueError):
                alive = False
            if alive and age_s(lock) < LOCK_STALE_S:
                return False
            shutil.rmtree(lock, ignore_errors=True)
    return False


def wait_for_load(limit: float, minutes: float, sleep=time.sleep, load=os.getloadavg) -> Tuple[bool, float]:
    """(the 1-minute load came under `limit`, minutes waited)."""
    start = time.time()
    waited = 0.0
    while load()[0] >= limit:
        if waited >= minutes:
            return False, waited
        sleep(60)
        waited = max((time.time() - start) / 60.0, waited + 1)
    return True, waited


def stale_record_lock(main_root: pathlib.Path) -> Optional[str]:
    lock = main_root / "library" / "_shared-records" / ".record-load.lock"
    if lock.exists() and age_s(lock) > RECORD_LOCK_STALE_S:
        return (f"WARNING stale record-load lock, {age_s(lock) / 3600:.1f} h old (a test or lane_report may idle "
                f"on it; not removed): {lock}")
    return None


def test_file_of(classname: str, root: pathlib.Path) -> str:
    parts = classname.split(".")
    for i in range(len(parts), 0, -1):
        p = "/".join(parts[:i]) + ".py"
        if (root / p).is_file():
            return p
    return classname


def read_junit(xml: pathlib.Path, root: pathlib.Path) -> Dict[str, Any]:
    counts = collections.Counter()
    failed: Dict[str, List[str]] = collections.defaultdict(list)
    seconds: Dict[str, float] = collections.defaultdict(float)
    for case in ET.parse(xml).getroot().iter("testcase"):
        f = test_file_of(case.get("classname") or case.get("name") or "", root)
        seconds[f] += float(case.get("time") or 0)
        kinds = {c.tag for c in case}
        if kinds & {"failure", "error"}:
            counts["failed"] += 1
            failed[f].append(case.get("name") or "")
        elif "skipped" in kinds:
            counts["skipped"] += 1
        else:
            counts["passed"] += 1
    return dict(counts=counts, failed=dict(failed), seconds={k: round(v, 2) for k, v in seconds.items()})


def owners(failing: List[str], graph: C.Graph, commits: List[Tuple[str, List[str]]]) -> Dict[str, str]:
    """{test file: "likely <commit>"}. `commits` is newest first, (label, files).

    The newest commit touching the test or a module it names itself; failing
    that, the newest one touching anything it reaches.
    """
    out = {}
    for t in failing:
        m = C.module_name(t)
        direct = {graph.path.get(n[0]) for n in graph.edges.get((m, C.BODY), ())} | {t}
        seen, todo = set(), [(m, C.BODY)]
        while todo:
            x = todo.pop()
            if x not in seen:
                seen.add(x)
                todo.extend(graph.edges.get(x, ()))
        reached = {graph.path.get(n[0]) for n in seen}
        for near in (direct, reached):
            hit = next((label for label, files in commits if near & set(files)), None)
            if hit:
                out[t] = hit
                break
        else:
            out[t] = f"unknown (newest commit: {commits[0][0][:30]})" if commits else "unknown"
    return out


def recent_commits(root: pathlib.Path, since: Optional[str]) -> List[Tuple[str, List[str]]]:
    rng = [f"{since}..HEAD"] if since else ["-60"]
    out = C.git("log", "--first-parent", "-m", "--name-only", "--format=@%h %s", *rng, root=root, check=False)
    commits: List[Tuple[str, List[str]]] = []
    for line in out.splitlines():
        if line.startswith("@"):
            commits.append((line[1:61], []))
        elif line and commits:
            commits[-1][1].append(line)
    return commits


def previous(base: pathlib.Path, today: pathlib.Path) -> Dict[str, Any]:
    for d in sorted((p for p in base.glob("20*") if p.is_dir() and p.name < today.name), reverse=True):
        try:
            return json.loads((d / "result.json").read_text())
        except (OSError, ValueError):
            continue
    return {}


def summary_lines(r: Dict[str, Any]) -> List[str]:
    """At most MAX_LINES plain lines."""
    head = [f"{'PASS' if r['ok'] else 'FAIL'}  whole fast tier  {r['date']}  commit {r['commit']}",
            f"passed {r['passed']}  failed {r['failed']}  skipped {r['skipped']}"]
    for note in r.get("notes", []):
        head.append(note)
    old = r.get("check_before")
    head.append(f"staged.check open={r['check']} (last run: {'none' if old is None else old})  "
                f"docindex --check {'ok' if r['docindex_ok'] else 'FAILED'}")
    tail = [f"{r['minutes']:.0f} min  peak load {r['peak_load']:.0f}  log {r['log']}"]
    room = min(MAX_FAILURE_LINES, MAX_LINES - len(head) - len(tail))
    files = list(r.get("failures", {}).items())
    body = []
    shown = files if len(files) <= room else files[:room - 1]
    for f, (names, owner) in shown:
        more = f" +{len(names) - 1}" if len(names) > 1 else ""
        body.append(f"x {f.rsplit('/', 1)[-1]}::{names[0][:50]}{more}  likely: {owner}")
    if len(shown) < len(files):
        body.append(f"x ... and {len(files) - len(shown)} more failing files (result.json)")
    return (head + body + tail)[:MAX_LINES]


def make_worktree(main_root: pathlib.Path, ref: str, name: str) -> pathlib.Path:
    wt = main_root / ".claude" / "worktrees" / name
    C.git("worktree", "add", "-q", "--detach", str(wt), ref, root=main_root)
    for rel in (".venv-surya", ".venv-omrned", "library", "omr-weights", "tools/omr/training/data/weights"):
        src, dst = main_root / rel, wt / rel
        if src.exists() and not os.path.lexists(dst):
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.symlink_to(src)
    return wt


def run_logged(cmd: List[str], cwd: pathlib.Path, log: pathlib.Path, envv: Dict[str, str],
               timeout_s: float) -> Tuple[Optional[int], float]:
    """(exit code or None on timeout, peak 1-minute load). Kills the whole process group."""
    peak = os.getloadavg()[0]
    with open(log, "a") as fh:
        p = subprocess.Popen(cmd, cwd=str(cwd), env=envv, stdout=fh, stderr=subprocess.STDOUT,
                             start_new_session=True)
        start = time.time()
        try:
            while p.poll() is None:
                if time.time() - start > timeout_s:
                    return None, peak
                time.sleep(5)
                peak = max(peak, os.getloadavg()[0])
        finally:
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGKILL)
    return p.returncode, peak


def run(main_root: pathlib.Path) -> int:
    base = C.nightly_dir(main_root)
    base.mkdir(parents=True, exist_ok=True)
    lock = base / ".lock"
    if not take_lock(lock):
        print("another nightly run holds the lock", file=sys.stderr)
        return 2
    now = datetime.datetime.now()
    out = base / now.strftime("%Y-%m-%d")
    out.mkdir(exist_ok=True)
    summary = out / "summary.txt"
    wt = None
    try:
        ready, waited = wait_for_load(float(env("NIGHTLY_LOAD", "15")), float(env("NIGHTLY_WAIT_MIN", "240")))
        if not ready:
            summary.write_text(f"NOT RUN  {now:%F}: load stayed at or above {env('NIGHTLY_LOAD', '15')} "
                               f"for {waited:.0f} min\n")
            return 2
        notes = [n for n in [stale_record_lock(main_root)] if n]
        ref = env("NIGHTLY_REF", "origin/main")
        if ref == "origin/main":
            if subprocess.run(["git", "-C", str(main_root), "fetch", "-q", "origin", "main"]).returncode:
                notes.append("WARNING git fetch failed; origin/main may be old")
        wt = make_worktree(main_root, ref, f"nightly-suite-{now:%Y%m%d-%H%M%S}")
        envv = {k: v for k, v in os.environ.items() if not k.startswith("OMR_")}
        envv.update(OMR_SURYA_KEEP_ALIVE="0", OMRNED_PYTHON=str(main_root / ".venv-omrned/bin/python"))
        log, xml = out / "pytest.log", out / "junit.xml"
        for p in (log, xml):
            if p.exists():
                p.unlink()
        start = time.time()
        code, peak = run_logged(
            ["nice", "-n", "19", sys.executable, "-m", "pytest", "-m", "not slow", "tools/omr/tests", "-q",
             "-p", "no:cacheprovider", "-n", env("NIGHTLY_WORKERS", "4"), f"--junitxml={xml}"],
            wt, log, envv, float(env("NIGHTLY_TIMEOUT_MIN", "180")) * 60)
        res = read_junit(xml, wt) if xml.exists() else dict(counts={}, failed={}, seconds={})
        if code is None:
            notes.append(f"FAILED the suite was killed after {env('NIGHTLY_TIMEOUT_MIN', '180')} min")
            late = stale_record_lock(main_root)
            if late and late not in notes:
                notes.append(late)
        elif code not in (0, 1) or not res["counts"]:
            notes.append(f"FAILED pytest exit {code}: see the log")

        check = subprocess.run(["nice", "-n", "19", sys.executable, "-m", "tools.omr.staged.check"],
                               cwd=str(wt), env=envv, capture_output=True, text=True)
        found = re.findall(r"open=(\d+)", check.stdout)
        doc = subprocess.run(["nice", "-n", "19", sys.executable, "-m", "tools.docindex", "--check"],
                             cwd=str(wt), env=envv, capture_output=True, text=True)
        with open(log, "a") as fh:
            fh.write("\n== staged.check\n" + check.stdout + check.stderr + "\n== docindex --check\n"
                     + doc.stdout + doc.stderr)

        before = previous(base, out)
        n_check = int(found[-1]) if found else None
        failed = res["failed"]
        who = owners(sorted(failed), C.Graph(C.read_tree(wt)),
                     recent_commits(wt, before.get("green_commit"))) if failed else {}
        commit = C.git("rev-parse", "--short=9", "HEAD", root=wt).strip()
        counts = res["counts"]
        worse = n_check is None or (before.get("check") is not None and n_check > before["check"])
        if worse:
            notes.append("FAILED staged.check " + ("did not report" if n_check is None else "number rose"))
        ok = code == 0 and not failed and doc.returncode == 0 and not worse
        result = dict(
            ok=ok, date=f"{now:%F}", commit=commit, passed=counts.get("passed", 0), failed=counts.get("failed", 0),
            skipped=counts.get("skipped", 0), notes=notes, check=n_check, check_before=before.get("check"),
            docindex_ok=doc.returncode == 0, minutes=(time.time() - start) / 60, peak_load=peak, log=str(log),
            failures={f: [names, who.get(f, "?")] for f, names in sorted(failed.items())},
            green_commit=commit if ok else before.get("green_commit"))
        (out / "result.json").write_text(json.dumps(result, indent=1))
        summary.write_text("\n".join(summary_lines(result)) + "\n")
        if code in (0, 1) and res["seconds"]:
            (base / "timings.json").write_text(json.dumps(res["seconds"], indent=0, sort_keys=True))
        print(summary.read_text(), end="")
        return 0 if ok else 1
    except Exception as e:           # the summary must say so, whatever broke
        summary.write_text(f"NOT RUN  {now:%F}: {type(e).__name__}: {str(e)[:300]}\n")
        raise
    finally:
        if wt is not None and wt.exists():
            C.git("worktree", "remove", "--force", str(wt), root=main_root, check=False)
        shutil.rmtree(lock, ignore_errors=True)


def main() -> int:
    common = C.git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    # a signal must still run `finally`: remove the worktree and the lock
    for s in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, lambda *_: sys.exit(2))
    return run(pathlib.Path(common).parent)


if __name__ == "__main__":
    sys.exit(main())
