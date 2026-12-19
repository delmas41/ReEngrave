"""readj.py OUTDIR -- re-ADJUDICATE the saved wide-read Litolff ON gathered record (verdicts dropped, gather rebuilt, stages run) under the
flags in the environment, then export, exactly as lane_report's `--from adjudicate` arm does, but from this record instead of the sample slices."""
import sys, pathlib
sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR
from tools.omr.staged.record_io import load_record
G = "/private/tmp/claude-501/s/939606582134/scratchpad/r11/wide-litolff/work/litolff.on.gathered.record.json"
r = load_record(G); r = r.get("record", r)
LR.load_slices = lambda _d: r
LR.sample_slice_dir = lambda *a, **k: None
LR.run_arm("litolff", "on", [], "adjudicate", "x", pathlib.Path(sys.argv[1]), [2, 4, 6, 8, 9, 10])
print("done", sys.argv[1])
