"""readj15.py PLATE ARM OUTDIR -- re-ADJUDICATE the saved full-read ON gathered record (r13read) of PLATE with the round-15 second-look
facts (computed by r15b/facts.py with head_place_second's own functions on the pipeline's raster) filed on each two-step head's ink
row, as a gather would. ARM 'ctl' = the pass off (must reproduce r14 litolff-ink2 / brahms-ink), 'on' = the pass on."""
import sys, json, pathlib
sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR
from tools.omr.staged import head_place_ink as H
from tools.omr.staged import head_place_second as HPS
from tools.omr.staged.record_io import load_record
plate, arm, out = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
PAGES = {"litolff": [1, 2, 4, 6, 8, 9, 10, 11, 16], "brahms": [0, 4, 5, 8, 12, 14, 19, 25]}[plate]
H.ARC_ENDS_FROM_INK_PLACE = True
HPS.SECOND_LOOK = (arm == "on")
F = json.load(open("/private/tmp/claude-501/s/939606582134/scratchpad/r15b/facts_%s.json" % plate))
r = load_record("/private/tmp/claude-501/s/939606582134/scratchpad/r13read/out/work/%s.on.gathered.record.json" % plate); r = r.get("record", r)
n = 0
for o in r["observations"]:
    if o.get("quantity") == "notehead_staff_position_ink" and o.get("subject") in F:
        o["detail"] = dict(o.get("detail") or {}, **{HPS.FACTS_KEY: F[o["subject"]]}); n += 1
print("facts filed", n, "pass", HPS.enabled(), flush=True)
LR.load_slices = lambda _d: r
LR.sample_slice_dir = lambda *a, **k: None
out.mkdir(parents=True, exist_ok=True)
LR.run_arm(plate, "on", [], "adjudicate", "x", out, PAGES)
print("done", plate, arm)
