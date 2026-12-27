"""lane 2.697 unattended runner: ONE job at a time. A job marked LOCK takes the shared heavy-job lock (mkdir) for its own length only and gives it back;
while another agent holds it the runner goes on with jobs that need no lock (never waits idle, never removes a lock it did not make)."""
import os, subprocess, sys, time, pathlib
S = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/lane-2697")
LOCK = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/heavy-job.lock.d")
F = "/private/tmp/claude-501/s/939606582134/scratchpad/fresh-1225"
NIGHT = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/brahms1-breitkopf-mvt1-whole-20261226-night.record.json"
ROOT = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae2cfa10eb66d0e71"
PR = str(S / "page_run.py")
def page(read, p, arm, out="runs_final", root=None, dump=True):
    env = {"LANE_OUT": str(S / out)}
    if dump: env["LANE_DUMP"] = "1"
    if root: env["LANE_ROOT"] = root
    val = {"unset": None, "one": "one", "two": "two", "both": "1"}[arm]
    need = (S / "brn.gathered.json") if read == "brn" else None
    return dict(name="%s.p%d.%s -> %s" % (read, p, arm, out), cmd=["python3", PR, read, str(p), arm], env=env, switch=val, lock=False, need=need)
def ink(rec, tag, p, need=None):
    return dict(name="ink %s.p%d" % (tag, p), cmd=["python3", str(S / "ink_page.py"), rec, str(p), str(S / "ink" / ("%s.p%d.json" % (tag, p)))], env={}, switch=None, lock=True, need=need)
jobs = []
LIT = [("f013", 3), ("f0259", 9), ("f0259", 2), ("f078", 7), ("f078", 8), ("f0259", 5), ("f013", 1)]
for r, p in LIT:
    for arm in ("unset", "both"): jobs.append(page(r, p, arm))
jobs.append(page("f013", 3, "unset", out="runs_base", root=str(S / "base"), dump=False))
for r, p in LIT: jobs.append(ink("%s/%s.gathered.json" % (F, r), r, p))
jobs.append(dict(name="cut the fresh Brahms night record, pages 0 1 4", cmd=["python3", str(S / "mk_brn.py"), NIGHT, str(S / "brn.gathered.json")], env={}, switch=None, lock=True, need=None))
for p in (1, 4): jobs.append(ink(NIGHT, "brn", p, need=S / "brn.gathered.json"))
for p in (1, 4):
    for arm in ("unset", "both", "one", "two"): jobs.append(page("brn", p, arm))
for r, p in LIT:
    for arm in ("one", "two"): jobs.append(page(r, p, arm))
for p in (4, 5, 8):
    for arm in ("unset", "both"): jobs.append(page("nov", p, arm))
jobs.append(page("br014", 4, "both", out="runs")); jobs.append(page("br014", 4, "unset", out="runs"))
jobs.append(page("br014", 1, "unset", out="runs_base", root=str(S / "base"), dump=False))
def say(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)
# the queue this replaces: wait for its last page job to end (it prints DRIVE DONE)
while "DRIVE DONE" not in (S / "runs" / "queue.log").read_text():
    time.sleep(10)
while jobs:
    ran = False
    for j in list(jobs):
        if j["need"] is not None and not pathlib.Path(j["need"]).exists():
            continue
        mine = False
        if j["lock"]:
            try:
                LOCK.mkdir(); mine = True
                (LOCK / "owner").write_text("lane 2.697 %s, runner pid %d\n" % (j["name"], os.getpid())); (LOCK / "pid").write_text(str(os.getpid()))
            except FileExistsError:
                continue
        env = dict(os.environ); env.pop("OMR_CHORD_TWO_TIES_READ_AS_A_PAIR", None); env.pop("LANE_DUMP", None); env.pop("LANE_OUT", None); env.pop("LANE_ROOT", None)
        env.update(j["env"])
        if j["switch"]: env["OMR_CHORD_TWO_TIES_READ_AS_A_PAIR"] = j["switch"]
        t = time.time()
        try:
            r = subprocess.run(j["cmd"], cwd=ROOT, env=env, capture_output=True, text=True)
            tail = [l for l in (r.stdout + r.stderr).splitlines() if "Warning" not in l and l.strip()][-2:]
            say("rc", r.returncode, j["name"], "| %ds |" % (time.time() - t), " // ".join(tail)[-400:])
        finally:
            if mine:
                for f in ("owner", "pid"):
                    try: (LOCK / f).unlink()
                    except FileNotFoundError: pass
                LOCK.rmdir()
        jobs.remove(j); ran = True
        break
    if not ran:
        time.sleep(30)
say("RUNNER DONE")
