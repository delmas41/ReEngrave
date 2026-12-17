"""Driver (no repo change): per plate and arm, gather the pages with lane_report.gather_one, then export with lane_report's `arm` worker."""
import os, sys, subprocess, pathlib, json, time
ROOT = pathlib.Path(sys.argv[1]); SC = pathlib.Path(sys.argv[2]); FLAGS = sys.argv[3].split(","); OPEN_LAST = sys.argv[4:]
sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
from tools.omr.staged import lane_report as L
PLAN = [("litolff", [1, 2, 3], [2, 3]), ("brahms", [0, 1], [1])]   # (plate, gather pages incl. opening context page, counted pages)
summary = SC / "SUMMARY.txt"
def log(s):
    with open(summary, "a") as f: f.write(time.strftime("%H:%M:%S ") + s + "\n")
for plate, gpages, cpages in [x for x in PLAN if x[0] in os.environ.get('PLATES', 'litolff,brahms').split(',')]:
    for arm in [a for a in ("off", "on") if a == os.environ.get("ONLY_ARM", a)]:
        work = SC / arm; work.mkdir(parents=True, exist_ok=True)
        env0 = {k: v for k, v in os.environ.items() if k not in FLAGS}
        env0["OMR_SURYA_KEEP_ALIVE"] = "0"
        flag_env = {f: ("0" if arm == "off" else "1") for f in FLAGS}
        t = time.time(); log("START gather %s %s pages %s flags %s" % (plate, arm, gpages, flag_env))
        rp = L.gather_one(plate, arm, flag_env, gpages, work, env0)
        log("gathered %s %s in %.0fs" % (plate, arm, time.time() - t))
        env = dict(env0); env.update(flag_env)
        cmd = [sys.executable, "-u", "-m", "tools.omr.staged.lane_report", "arm", "--plate", plate, "--arm", arm, "--pages", ",".join(map(str, cpages)),
               "--gathered", str(rp), "--from", "gather", "--work", str(work)]
        r = subprocess.run(cmd, cwd=str(ROOT), env=env, stdout=open(work / ("%s.arm.log" % plate), "w"), stderr=subprocess.STDOUT)
        log("exported %s %s rc=%d total %.0fs" % (plate, arm, r.returncode, time.time() - t))
log("DONE")
