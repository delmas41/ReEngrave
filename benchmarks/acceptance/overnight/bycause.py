"""ROADMAP 2.411: the overnight compare names the SWITCH that lost each note (STAGED; tooling, no pipeline code).

  python3 benchmarks/acceptance/overnight/bycause.py run --tag 20261208-night --base 20261202-night [--plates litolff,brahms]
          [--arms on,OMR_X,all | --arms auto] [--workers 2] [--out DIR] [--rank-dir DIR]
  BYCAUSE=1 TAG=.. BASE=.. bash benchmarks/acceptance/overnight/compare_20261029.sh      (the opt-in step 7 of the compare)

1. SORT every lost / gained note TAG vs BASE (the compare's own exported-file diff, `lane_report.diff_arms`) into
   MOVE (the same ink written again under a new id or place), COPY (a P12 copy on a doubled staff: no glyph),
   REPLACED (the glyph is written as another kind of mark), GONE (nothing written at that ink). Matched by glyph id, else by
   the same page and a centre within 8 px.
2. DERIVE the switch list, never hand-listed: every flag the flags doc (docs/flags-2026-09.md) shows ON at TAG's commit and not ON
   at BASE's commit (the commits are read from each night's summary.txt).
3. For the GONE / REPLACED notes: re-run ADJUDICATE `--through infer` on TAG's SAVED gather (`lane_report.run_arm`, --from
   adjudicate), only on the pages holding them: arm `on` (the control: every lost note must be absent), `all` (every derived
   switch OFF) and one arm per switch alone OFF. A note back in exactly one arm is that switch's. A switch whose rule acts in
   GATHER cannot be undone on a saved gather: it simply brings nothing back (the `all` arm says so). Each arm is one process
   whose command line carries `bycause_arm` (other lanes' machine-rule loop counts it); at most `--workers` (2) at once; its
   2.6 GB mini-record is deleted once symbols.json exists.
4. WRITE one plain table per plate: switch -> lost notes (page/system/staff/bar, head ids), plus the 'none' row.

Not a re-gather and not the frozen sample: a development control. Who says it is right: the print (crops of every row a lane
reports) and Sean; an arm's note count is not.
"""
import argparse, collections, json, os, pathlib, re, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records")
FLAGS_DOC = "docs/flags-2026-09.md"
CENTRE_PX = 8.0
DOC = {"litolff": "beethoven5-litolff", "brahms": "brahms1-breitkopf"}


# ---------------------------------------------------------------------------------------------------- 1. sort
def _near(h, c):
    return h.get("page") == c["page"] and abs(h["cx"] - c["cx"]) <= CENTRE_PX and abs(h["cy"] - c["cy"]) <= CENTRE_PX


def classify(changes, base_hosts, tag_hosts):
    """Each lost/gained NOTE change -> MOVE / COPY / REPLACED / GONE. Pure (the test drives it). `lost` looks for its glyph in TAG's hosts,
    `gained` in BASE's."""
    out = []
    for c in changes:
        if c.get("kind") != "note" or c.get("side") not in ("lost", "gained"):
            continue
        other = tag_hosts if c["side"] == "lost" else base_hosts
        r = dict(side=c["side"], rg=c.get("rg"), page=c["page"], cx=c["cx"], cy=c["cy"], value=c.get("value"))
        if c.get("rg") is None:
            r["cls"] = "COPY"
        else:
            same = [h for h in other if h.get("rg") == c["rg"]]
            if any(h["kind"] == "note" for h in same):
                r["cls"] = "MOVE"
            elif any(_near(h, c) and h["kind"] == "note" for h in other):
                r["cls"] = "MOVE"
            elif same:
                r["cls"] = "REPLACED"
            else:
                r["cls"] = "GONE"
        out.append(r)
    return out


# ---------------------------------------------------------------------------------------------------- 2. derive
def _git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout


def flags_on(commit):
    """{flag: its flags-doc row} for every flag whose default the flags doc shows ON at `commit`."""
    d = {}
    for l in _git("show", "%s:%s" % (commit, FLAGS_DOC)).splitlines():
        m = re.match(r"\|\s*`(OMR_[A-Z0-9_]+)`\s*\|\s*(.*?)\s*\|", l)
        if m and re.match(r"\*{0,2}ON\b", m.group(2)):
            d.setdefault(m.group(1), l)
    return d


def night_commit(tag):
    t = (SHARED / ("overnight-%s" % tag) / "summary.txt").read_text()
    return re.search(r"commit ([0-9a-f]{40})", t).group(1)


def derive_switches(base_commit, tag_commit):
    a, b = flags_on(base_commit), flags_on(tag_commit)
    return sorted(set(b) - set(a))


# ---------------------------------------------------------------------------------------------------- 3. arms
def arm_names(arms, switches):
    return ["on", "all"] + list(switches) if arms == "auto" else arms.split(",")


def arm_worker(plate, tag, work, arm, switches, sample_path):
    """ONE arm in this process (its command line carries `bycause_arm`): the saved gather's ADJUDICATE..EXPORT replayed with the
    named switch(es) set to 0, everything else as the night ran."""
    os.environ["LANE_REPORT_SAMPLE"] = str(sample_path)
    os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
    sys.path.insert(0, str(ROOT))
    from tools.omr.staged import lane_report as L
    sample = L.load_sample(pathlib.Path(sample_path))
    L.ensure_slices(plate, L.loaded_pages(sample, plate), tag)
    names = [] if arm == "on" else switches if arm == "all" else [arm]
    w = pathlib.Path(work) / arm
    w.mkdir(parents=True, exist_ok=True)
    L.run_arm(plate, "on" if arm == "on" else "off", [(n, "0", "1") for n in names], "adjudicate", tag, w,
              [int(p) for p in sample["plates"][plate]["pages"]])
    for f in w.glob("*mini-record.json"):                 # 2.6 GB each; symbols.json is all the table needs
        if (w / ("%s.%s.symbols.json" % (plate, "on" if arm == "on" else "off"))).exists():
            f.unlink()


def symbols_path(work, plate, arm):
    return pathlib.Path(work) / arm / ("%s.%s.symbols.json" % (plate, "on" if arm == "on" else "off"))


def launch(plate, tag, work, arms, switches, sample_path, workers):
    """Run the missing arms, at most `workers` at once, each as `python3 bycause.py bycause_arm ...`."""
    todo = [a for a in arms if not symbols_path(work, plate, a).exists()]
    running = []
    while todo or running:
        running = [p for p in running if p.poll() is None]
        while todo and len(running) < workers:
            a = todo.pop(0)
            w = pathlib.Path(work) / a
            w.mkdir(parents=True, exist_ok=True)
            cmd = [sys.executable, str(HERE / "bycause.py"), "bycause_arm", plate, tag, str(work), a, ",".join(switches), str(sample_path)]
            print("run", plate, a, flush=True)
            running.append(subprocess.Popen(cmd, cwd=str(ROOT), stdout=open(w / "log.txt", "w"), stderr=subprocess.STDOUT))
        time.sleep(5)
    for a in arms:
        print("done", plate, a, "ok" if symbols_path(work, plate, a).exists() else "NO symbols.json (see %s/log.txt)" % (pathlib.Path(work) / a), flush=True)


def back_in(notes, hosts):
    """Which of the lost notes (dicts with rg/page/cx/cy) are written as a note in an arm's hosts (glyph id, else same page + centre)."""
    ids = {h["rg"] for h in hosts if h["kind"] == "note" and h.get("rg")}
    return {i for i, n in enumerate(notes) if (n["rg"] in ids) or any(h["kind"] == "note" and _near(h, n) for h in hosts)}


def attribute(lost, arm_hosts, switches):
    """lost: GONE/REPLACED notes. arm_hosts: {arm: hosts}. -> (rows {switch|'none'|'several: a,b': [note]}, control problems)."""
    back = {a: back_in(lost, h) for a, h in arm_hosts.items()}
    problems = []
    if "on" in back and back["on"]:
        problems += [lost[i] for i in sorted(back["on"])]          # present in `on`: the arm does not reproduce the night
    rows = collections.defaultdict(list)
    singles = [a for a in arm_hosts if a not in ("on", "all")]
    for i, n in enumerate(lost):
        if "on" in back and i in back["on"]:
            rows["NOT LOST IN `on` (control fails)"].append(n)
            continue
        hit = [a for a in singles if i in back[a]]
        if len(hit) == 1:
            rows[hit[0]].append(n)
        elif len(hit) > 1:
            rows["several: " + ",".join(hit)].append(n)
        elif "all" in back and i in back["all"]:
            rows["combination (back only with all switches OFF)"].append(n)
        else:
            rows["none"].append(n)
    return rows, problems


def bars(notes):
    """glyph/page/system/staff/bar/head -> {'page/system/staff/bar': [heads]}"""
    d = collections.defaultdict(list)
    for n in notes:
        p = (n["rg"] or "").split("/")
        if len(p) >= 6:
            d["/".join(p[1:5])].append(int(p[5]))
        else:
            d["p%s@%.0f,%.0f" % (n["page"], n["cx"], n["cy"])].append(0)
    return {k: sorted(v) for k, v in sorted(d.items())}


def table(plate, rows, counts, arms):
    L = ["== %s  (arms run: %s)" % (plate, ", ".join(arms)),
         "lost/gained notes by kind: " + ", ".join("%s %s=%d" % (s, c, n) for (s, c), n in sorted(counts.items())),
         "switch -> lost notes (page/system/staff/bar: head ids)"]
    for k in sorted(rows, key=lambda k: (k == "none", -len(rows[k]), k)):
        L.append("  %-46s %3d  %s" % (k, len(rows[k]), "; ".join("%s: %s" % (b, ",".join(map(str, h))) for b, h in bars(rows[k]).items())))
    return "\n".join(L)


# ---------------------------------------------------------------------------------------------------- run
def run(a):
    sys.path.insert(0, str(ROOT))
    from tools.omr.staged import lane_report as L
    base_c, tag_c = night_commit(a.base), night_commit(a.tag)
    switches = derive_switches(base_c, tag_c)
    # the replay runs THIS tree's code on TAG's saved gather: a switch landed ON since TAG's commit is ON in arm `on` and hides its notes
    # (the control then says "NOT LOST IN `on`"). Name every flag ON now and not ON at TAG's commit; run from TAG's commit to avoid it.
    later = sorted(set(flags_on("HEAD")) - set(flags_on(tag_c)))
    if later:
        print("WARNING: this tree has %d flag(s) ON that were not ON at TAG's commit %s: %s" % (len(later), tag_c[:9], " ".join(later)), flush=True)
    print("derived %d switches ON between %s and %s: %s" % (len(switches), base_c[:9], tag_c[:9], " ".join(switches)), flush=True)
    rank = pathlib.Path(a.rank_dir) if a.rank_dir else SHARED / ("overnight-%s" % a.tag) / "compare" / "rank"
    sample0 = json.load(open(ROOT / "benchmarks" / "lane-report" / "sample.json"))
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    report = []
    for plate in a.plates.split(","):
        A = json.load(open(rank / ("%s.base-all.symbols.json" % plate)))
        B = json.load(open(rank / ("%s.tag-all.symbols.json" % plate)))
        d = L.diff_arms(A, B, tol=0.5 * L.PLATES[plate]["unit"])
        notes = classify(d["changes"], A["hosts"], B["hosts"])
        counts = collections.Counter((n["side"], n["cls"]) for n in notes)
        lost = [n for n in notes if n["side"] == "lost" and n["cls"] in ("GONE", "REPLACED")]
        if a.only_page:
            lost = [n for n in lost if n["page"] in a.only_page]
        pages = sorted({n["page"] for n in lost})
        (out / ("%s.sorted.json" % plate)).write_text(json.dumps(notes, indent=1))
        arms = arm_names(a.arms, switches)
        sample_path = out / ("sample-%s.json" % plate)
        sample_path.write_text(json.dumps({"what": "bycause replay pages (development control, not the frozen sample)", "seed": 0,
                                           "plates": {plate: {"candidates": pages, "pages": pages,
                                                              "context_pages": sample0["plates"][plate].get("context_pages", [])}}}))
        work = out / ("arms-" + plate)
        print("%s: %d GONE/REPLACED lost notes on pages %s; arms %s" % (plate, len(lost), pages, arms), flush=True)
        if lost and not a.table_only:
            launch(plate, a.tag, work, arms, switches, sample_path, a.workers)
        have = [x for x in arms if symbols_path(work, plate, x).exists()]
        hosts = {x: json.load(open(symbols_path(work, plate, x)))["hosts"] for x in have}
        rows, problems = attribute(lost, hosts, switches)
        report.append(table(plate, rows, counts, have))
        (out / ("%s.rows.json" % plate)).write_text(json.dumps({k: bars(v) for k, v in rows.items()}, indent=1))
    text = "\n\n".join(report) + "\n"
    (out / "bycause.txt").write_text(text)
    print(text)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "bycause_arm":
        plate, tag, work, arm, sw, sample = sys.argv[2:8]
        arm_worker(plate, tag, work, arm, [s for s in sw.split(",") if s], sample)
        return
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=["run"])
    ap.add_argument("--tag", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--plates", default="litolff,brahms")
    ap.add_argument("--arms", default="auto", help="auto = on, all, one per derived switch; or a comma list (on, all, OMR_X, ...)")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--out", default=None)
    ap.add_argument("--rank-dir", default=None, help="the compare's rank dir (default: the TAG night's compare/rank)")
    ap.add_argument("--only-page", type=int, action="append", default=[], help="restrict to the lost notes on this page (a check run)")
    ap.add_argument("--table-only", action="store_true", help="no arms: read the arms already in --out")
    a = ap.parse_args()
    a.out = a.out or str(SHARED / ("overnight-%s" % a.tag) / "compare" / "bycause")
    run(a)


if __name__ == "__main__":
    main()
