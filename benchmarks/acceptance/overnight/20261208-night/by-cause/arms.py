"""Leave-one-out re-adjudication of the SAVED 12-08 gather: one arm = the record's ADJUDICATE..EXPORT replayed with the named
switch(es) set to 0 (everything else as 12-08 ran), one fresh process each. GATHER switches cannot be undone this way.
usage: arms.py PLATE(litolff|brahms) WORKDIR ARM[,ARM...]
ARM = on (the record's own state: the control) | all (the ten ADJUDICATE-side switches of ADJ off) | all2 (ADJ + EXTRA off) | one switch name (that switch off).
Sample (the pages replayed) = by-cause/sample-PLATE.json, passed to lane_report through LANE_REPORT_SAMPLE.
Not a re-gather, not the frozen sample: a development control (lane_report says so)."""
import json, os, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).parent
ADJ = ["OMR_SLASH_NO_PAPER", "OMR_DOUBLE_SHARP_NEEDS_A_HEAD", "OMR_STEM_GROUP_BY_INK",
       "OMR_STEM_GROUP_KEEPS_A_HEAD_BESIDE_ITS_STEM", "OMR_INK_GATE_NAMED_INK", "OMR_INK_GATE_MORE_DECIDERS",
       "OMR_BEAM_PIECE_IS_NOT_A_HEAD", "OMR_ACCIDENTAL_FOLLOWS_THE_WRITTEN_TWIN", "OMR_NO_STEM_SEEN_IS_NOT_READ",
       "OMR_WHITE_INSIDE_THE_HEAD"]
EXTRA = ["OMR_WHOLE_REST_HANGS_FROM_LOCAL_LINE", "OMR_BAR_AGAINST_NEEDS_MAJORITY"]   # also ON in 12-08, not in 12-02 (merged after 9d71ce490)
TAG = "20261208-night"

plate, work, arms = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3].split(",")
env = dict(os.environ, LANE_REPORT_SAMPLE=str(HERE / ("sample-%s.json" % plate)), OMRNED_PYTHON=os.environ.get("OMRNED_PYTHON", ""),
           OMR_SURYA_KEEP_ALIVE="0")
sys.path.insert(0, ".")
os.environ["LANE_REPORT_SAMPLE"] = env["LANE_REPORT_SAMPLE"]
from tools.omr.staged import lane_report as L
sample = L.load_sample(pathlib.Path(env["LANE_REPORT_SAMPLE"]))
L.ensure_slices(plate, L.loaded_pages(sample, plate), TAG)
pages = ",".join(map(str, sample["plates"][plate]["pages"]))
for a in arms:
    w = work / a
    if (w / ("%s.off.symbols.json" % plate)).exists() or (w / ("%s.on.symbols.json" % plate)).exists():
        print("have", a, flush=True)
        continue
    w.mkdir(parents=True, exist_ok=True)
    names = [] if a == "on" else (ADJ if a == "all" else ADJ + EXTRA if a == "all2" else [a])
    cmd = [sys.executable, "-m", "tools.omr.staged.lane_report", "arm", "--tag", TAG, "--work", str(w), "--from", "adjudicate",
           "--plate", plate, "--arm", "on" if a == "on" else "off", "--pages", pages]
    for n in names:
        cmd += ["--flag", "%s=0:1" % n]
    print("run", a, flush=True)
    r = subprocess.run(cmd, env=env, stdout=open(w / "log.txt", "w"), stderr=subprocess.STDOUT)
    print("done", a, r.returncode, flush=True)
