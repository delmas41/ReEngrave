"""ROADMAP 2.522 -- every control of `tools/omr/tests/test_bar_truth_2_522.py` must FAIL on the module before this change and HOLD on the new one.
Faults (1) slur-end-on-another-note and (2) the cell-stamped whole-bar rest are 2.522's; fault (3) chord pairing and the other part of (1) (a slur
counted once) landed as 2.507 rounds 1 and 2: their controls are `controls_2507.py` and `controls_2507_r2.py`, run here against the module just before
each (`--all`).

    python3 benchmarks/bar-truth-first-loss-2026-12/controls_2522.py [BASE_REF]      (default: origin/main before 2.522)
"""
import importlib.util
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "omr" / "tests"))
import test_bar_truth_2_522 as T          # noqa: E402
from tools.omr.staged import bar_truth as NEW   # noqa: E402

ref = sys.argv[1] if len(sys.argv) > 1 else "c60680049"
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
    print("%-52s base: %s | new: %s -> %s" % (name, ("FAILS: " + old_bad[0][:90]) if old_bad else "holds", "holds" if not new_bad else new_bad, verdict))
sys.exit(0 if ok else 1)
