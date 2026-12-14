"""ROADMAP 2.507 -- every control of `tools/omr/tests/test_bar_truth_2_507.py` must FAIL on 2.485's `bar_truth` (origin/main before this lane)
and HOLD on the new one.

    python3 benchmarks/bar-truth-first-loss-2026-12/controls_2507.py [BASE_REF]      (default: the merge base with origin/main's bar_truth)
"""
import importlib.util
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "omr" / "tests"))
import test_bar_truth_2_507 as T          # noqa: E402
from tools.omr.staged import bar_truth as NEW   # noqa: E402

ref = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
src = subprocess.run(["git", "show", "%s:tools/omr/staged/bar_truth.py" % ref], cwd=ROOT, capture_output=True, text=True, check=True).stdout
f = pathlib.Path(tempfile.mkdtemp()) / "bar_truth_base.py"
f.write_text(src)
spec = importlib.util.spec_from_file_location("bar_truth_base", f)
OLD = importlib.util.module_from_spec(spec)
spec.loader.exec_module(OLD)
OLD.TRUTH_DIR = NEW.TRUTH_DIR
ok = True
for name in sorted(T.CASES):
    old_bad, new_bad = T.check_case(OLD, name), T.check_case(NEW, name)
    verdict = "ok" if (old_bad and not new_bad) else "NOT A CONTROL (holds on the base)" if not old_bad else "BROKEN on the new module"
    ok &= verdict == "ok"
    print("%-45s base: %s | new: %s -> %s" % (name, ("FAILS: " + old_bad[0][:70]) if old_bad else "holds", "holds" if not new_bad else new_bad, verdict))
sys.exit(0 if ok else 1)
