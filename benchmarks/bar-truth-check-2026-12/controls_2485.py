"""ROADMAP 2.485 -- every real control must be able to FAIL: run the tests' `check_case` against 2.475's module (a git ref, default
origin/main before this lane) and against this tree's. The module from the ref is read with `git show` into a temp file (never checked out).

    PYTHONPATH=. python3 benchmarks/bar-truth-check-2026-12/controls_2485.py [--old-ref REF]
"""
import argparse
import importlib.util
import pathlib
import subprocess
import sys
import tempfile

from tools.omr.staged import bar_truth as NEW
from tools.omr.tests import test_bar_truth_2_485 as T


#: a slash lost with its note right: 2.475's module said unread too -- it must STAY unread when `<tremolo>` is read
GUARDS = {"litolff_cello_bass_54_slash_lost"}


def old_module(ref):
    src = subprocess.run(["git", "show", "%s:tools/omr/staged/bar_truth.py" % ref], capture_output=True, text=True, cwd=NEW.ROOT, check=True).stdout
    src = src.replace("ROOT = pathlib.Path(__file__).resolve().parents[3]", "ROOT = pathlib.Path(%r)" % str(NEW.ROOT))
    f = pathlib.Path(tempfile.mkdtemp(prefix="bt485-")) / "bar_truth_old.py"
    f.write_text(src)
    spec = importlib.util.spec_from_file_location("bar_truth_old", f)
    m = importlib.util.module_from_spec(spec)
    sys.modules["bar_truth_old"] = m
    spec.loader.exec_module(m)
    return m


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--old-ref", default="origin/main")
    a = ap.parse_args()
    old = old_module(a.old_ref)
    bad = 0
    for name in sorted(T.PLACES):
        try:
            fo = T.check_case(old, name)
        except Exception as e:      # a module without the split fails by KeyError: that is a failure too
            fo = ["%s: %s" % (type(e).__name__, e)]
        fn = T.check_case(NEW, name)
        guard = name in GUARDS      # a case both modules score the same (right answer: unread): it guards against a scorer that over-credits
        ok = (bool(fo) or guard) and not fn
        bad += not ok
        print("%-46s old (%s): %-4s  new: %-4s  %s" % (name, a.old_ref, "FAIL" if fo else "pass", "FAIL" if fn else "pass",
                                                      ("GUARD OK (old agrees)" if guard else "CONTROL OK") if ok else "CONTROL CANNOT FAIL OR NEW FAILS"))
    print("CONTROLS 2.485 %s (%d of %d)" % ("PASS" if not bad else "FAIL", len(T.PLACES) - bad, len(T.PLACES)))
    sys.exit(int(bool(bad)))
