"""ROADMAP 2.507 round 3 -- run the round's two controls against the module BEFORE it (`<ref>` = the commit the branch left, default origin/main) to show
each FAILS there, then against the working tree to show each holds.

    python3 benchmarks/bar-truth-first-loss-2026-12/controls_2507_r3.py [REF]
"""
import importlib.util
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
ref = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
src = subprocess.run(["git", "show", "%s:tools/omr/staged/bar_truth.py" % ref], cwd=ROOT, capture_output=True, text=True, check=True).stdout
with tempfile.TemporaryDirectory() as t:
    f = pathlib.Path(t) / "bar_truth_before.py"
    f.write_text(src)
    sp = importlib.util.spec_from_file_location("bar_truth_before", f)
    before = importlib.util.module_from_spec(sp)
    sys.modules["bar_truth_before"] = before
    sp.loader.exec_module(before)
    from tools.omr.staged import bar_truth as now
    spec = importlib.util.spec_from_file_location("t3", ROOT / "tools/omr/tests/test_bar_truth_2_507_r3.py")
    T = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(T)
    for name, fn in (("trill", T.check_trill), ("table", T.check_table)):
        for label, mod in ((ref, before), ("working tree", now)):
            try:
                bad = fn(mod)
            except Exception as e:      # a control that cannot hold fails
                bad = ["%s: %s" % (type(e).__name__, e)]
            print("%-8s %-14s %s" % (name, label, "HOLDS" if not bad else "FAILS: " + " | ".join(bad)))
