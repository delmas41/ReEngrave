"""ROADMAP 2.507 round 2 -- every control of `tools/omr/tests/test_bar_truth_2_507_r2.py` must FAIL on the round-1 `bar_truth` and HOLD on the new one.
For each case it also prints what the round-1 module counted in the same bars (its slur ENDS, by verdict and seen).

    python3 benchmarks/bar-truth-first-loss-2026-12/controls_2507_r2.py [BASE_REF]      (default: origin/lane-2.507's round 1, the commit before round 2)
"""
import importlib.util
import pathlib
import subprocess
import sys
import tempfile
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "omr" / "tests"))
import test_bar_truth_2_507_r2 as T          # noqa: E402
from tools.omr.staged import bar_truth as NEW   # noqa: E402

ref = sys.argv[1] if len(sys.argv) > 1 else "origin/lane-2.507"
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
    plate, pages, places = T.CASES[name]
    r = OLD.score_file((T.DIR / (name + ".xml")).read_text(), plate, pages)
    c = Counter("%s %s%s" % (i["sub"].split(" #")[0] if i["kind"] == "mark:slur" else "", i["verdict"], " (%s)" % i["seen"] if i.get("seen") else "")
                for i in r["items"] if i["kind"] == "mark:slur" and (i["page"], i["system"], i["staff"], i["cell"]) in set(places))
    verdict = "ok" if (old_bad and not new_bad) else "NOT A CONTROL (holds on the base)" if not old_bad else "BROKEN on the new module"
    ok &= verdict == "ok"
    print("%-52s base: %s | new: %s -> %s" % (name, ("FAILS: " + old_bad[0][:80]) if old_bad else "holds", "holds" if not new_bad else new_bad, verdict))
    print("    round 1 counted in these bars (slur ends): %s" % (dict(c) or "nothing"))
sys.exit(0 if ok else 1)
