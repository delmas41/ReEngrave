"""r16 step 1 proof: ON-only page reads of Litolff pp 8, 10 and Brahms p 4 the way the lane read takes pages (lane_report.gather_one with the
master cell map and the shared detector cache, then lane_report's `arm` export)."""
import os, sys, subprocess, pathlib, time
ROOT = pathlib.Path(sys.argv[1]); SC = pathlib.Path(sys.argv[2])
sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
from tools.omr.staged import lane_report as L
L.CELL_MAP = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/cell-maps")
FLAGS = ["OMR_HEAD_PLACE_FROM_INK", "OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD", "OMR_OPEN_ARC_CHORD_MEMBERS", "OMR_CLEF_CHANGE_BAR_FROM_ITS_INK"]
def log(s):
    with open(SC / "SUMMARY.txt", "a") as f: f.write(time.strftime("%H:%M:%S ") + s + "\n")
for plate, pages in (("litolff", [8, 10]), ("brahms", [4])):
    work = SC / "on"; work.mkdir(parents=True, exist_ok=True)
    env0 = {k: v for k, v in os.environ.items() if k not in FLAGS}; env0["OMR_SURYA_KEEP_ALIVE"] = "0"
    fe = {f: "1" for f in FLAGS}
    t = time.time(); log("START %s %s" % (plate, pages))
    rp = L.gather_one(plate, "on", fe, pages, work, env0)
    log("gathered %s %.0fs" % (plate, time.time() - t))
    env = dict(env0); env.update(fe)
    r = subprocess.run([sys.executable, "-u", "-m", "tools.omr.staged.lane_report", "arm", "--plate", plate, "--arm", "on", "--pages",
                        ",".join(map(str, pages)), "--gathered", str(rp), "--from", "gather", "--work", str(work)], cwd=str(ROOT), env=env,
                       stdout=open(work / ("%s.arm.log" % plate), "w"), stderr=subprocess.STDOUT)
    log("exported %s rc=%d %.0fs" % (plate, r.returncode, time.time() - t))
log("DONE")
