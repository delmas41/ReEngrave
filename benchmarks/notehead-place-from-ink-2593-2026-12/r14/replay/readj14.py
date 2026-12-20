"""readj14.py PLATE ARM OUTDIR -- re-ADJUDICATE the saved full-read ON gathered record (r13read) of PLATE under the flags in the environment,
export as lane_report's adjudicate arm does. ARM 'base' = the r14 binder change off (control: must reproduce the full read's ON file),
'ink' = on. Every arc whose end steps the ink moved is collected through `head_place_ink.note_arc_end_steps`."""
import sys, json, pathlib
sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR
from tools.omr.staged import head_place_ink as H
from tools.omr.staged.record_io import load_record
plate, arm, out = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
PAGES = {"litolff": [1, 2, 4, 6, 8, 9, 10, 11, 16], "brahms": [0, 4, 5, 8, 12, 14, 19, 25]}[plate]
H.ARC_ENDS_FROM_INK_PLACE = (arm == "ink")
seen = []
def hook(b, box_steps, ink_steps, heads):
    seen.append((b, list(box_steps), list(ink_steps), list(heads)))
H.note_arc_end_steps = hook
r = load_record("/private/tmp/claude-501/s/939606582134/scratchpad/r13read/out/work/%s.on.gathered.record.json" % plate); r = r.get("record", r)
LR.load_slices = lambda _d: r
LR.sample_slice_dir = lambda *a, **k: None
out.mkdir(parents=True, exist_ok=True)
LR.run_arm(plate, "on", [], "adjudicate", "x", out, PAGES)
moved = [dict(heads=h, box=bs, ink=ik, kind=b.get("kind"), rule=b.get("rule"), why=b.get("why"), relation=b.get("relation"),
              relation_source=b.get("relation_source")) for b, bs, ik, h in seen if bs != ik]
json.dump(moved, open(out / "arc_end_steps_moved.json", "w"), indent=0)
print("done", plate, arm, "arcs seen", len(seen), "ends moved", len(moved))
