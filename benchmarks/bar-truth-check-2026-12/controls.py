"""ROADMAP 2.475 -- the four controls of the bar-truth check, from REAL saved records (each can fail: it prints DIFF / FAIL).

    PYTHONPATH=. python3 benchmarks/bar-truth-check-2026-12/controls.py a --read DIR --plate litolff --page 2 [--context-note ...]
        (a) tools.omr.staged.bar_truth scores a `read_page.py` page read with the SAME totals as the 2.448 session's own score.py,
            extracted read-only with `git show` from origin/claude/bar-truth-2448-e2cf67 (never checked out, merged or written to).
            DIR holds <plate>-p<page>.musicxml. p3 needs a `--context 2` read; its key.json is the session's out/print/2448-bar-truth/<plate>-p<page>/key.json.
    PYTHONPATH=. python3 benchmarks/bar-truth-check-2026-12/controls.py b --page-read FILE --whole FILE --plate litolff --page 2
        (b) the page read and the whole-movement file give the same items by place.
    PYTHONPATH=. python3 benchmarks/bar-truth-check-2026-12/controls.py c --off A.musicxml --on B.musicxml --plate litolff [--kind tie]
        (c) forward and SWAPPED arms: every wrong->right must be a right->wrong at the same place when swapped.
    PYTHONPATH=. python3 benchmarks/bar-truth-check-2026-12/controls.py d --symbols SYMBOLS.json --plate brahms
        (d) Sean's 12 naturals: how many the file writes natural.
"""
import argparse
import json
import pathlib
import subprocess
import sys
import tempfile

from tools.omr.staged import bar_truth as BT

BRANCH = BT.SESSION_BRANCH


def _show(path: str) -> str:
    r = subprocess.run(["git", "show", "%s:%s" % (BRANCH, path)], capture_output=True, text=True, cwd=BT.ROOT)
    if r.returncode:
        raise SystemExit("git show %s:%s failed" % (BRANCH, path))
    return r.stdout


def control_a(a) -> int:
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="bt475-"))
    (tmp / "bt").mkdir()
    for f in ("score.py", "fill.py"):
        (tmp / "bt" / f).write_text(_show("benchmarks/bar-truth-2026-12/" + f))
    sheet = tmp / "sheet"
    sheet.mkdir()
    (sheet / "key.json").write_text(_show("out/print/2448-bar-truth/%s-p%d/key.json" % (a.plate, a.page)))
    ed = BT.EDITION_OF[a.plate]
    out = tmp / "theirs.json"
    subprocess.run([sys.executable, str(tmp / "bt" / "score.py"), "--sheet-dir", str(sheet), "--read", a.read, "--truth",
                    str(BT.TRUTH_DIR / ed / ("%d.json" % a.page)), "--json", str(out)], capture_output=True, text=True, check=True)
    theirs = {k: (v.get("wrong", 0), v.get("unread", 0), v.get("right", 0)) for k, v in json.load(open(out))["program"].items()}
    xml = pathlib.Path(a.read) / ("%s-p%d.musicxml" % (a.plate, a.page))
    bad = 0
    for legacy in (True, False):
        mine = {k: (v.get("wrong", 0), v.get("unread", 0), v.get("right", 0))
                for k, v in BT.tally(BT.score_file(xml.read_text(), a.plate, [a.page], legacy_chord_tie=legacy)["items"]).items()}
        diff = [k for k in sorted(set(theirs) | set(mine)) if theirs.get(k, (0, 0, 0)) != mine.get(k, (0, 0, 0)) and k != "natural"]
        print("legacy_chord_tie=%s: %d kinds, differing: %s" % (legacy, len(theirs), ", ".join("%s score.py %s mine %s" % (k, theirs.get(k), mine.get(k)) for k in diff) or "none"))
        if legacy:
            bad += len(diff)
    print("CONTROL (a) %s" % ("PASS" if not bad else "FAIL"))
    return int(bool(bad))


def control_b(a) -> int:
    t = lambda p: {(i["kind"], i["sub"], i["system"], i["staff"], i["cell"]): i["verdict"]
                   for i in BT.score_file(pathlib.Path(p).read_text(), a.plate, [a.page])["items"]}
    x, y = t(a.page_read), t(a.whole)
    d = [k for k in set(x) | set(y) if x.get(k) != y.get(k)]
    print("%d items, %d differ" % (len(set(x) | set(y)), len(d)))
    for k in sorted(d, key=str):
        print("   ", k, x.get(k), "|", y.get(k))
    print("CONTROL (b) %s" % ("PASS" if not d else "differences listed: explain each"))
    return 0


def control_c(a) -> int:
    off, on = pathlib.Path(a.off).read_text(), pathlib.Path(a.on).read_text()
    fw = BT.compare_files(off, on, a.plate)
    sw = BT.compare_files(on, off, a.plate)
    f = {(r["page"], r["where"], r["sub"]) for r in fw["rows"] if r["kind"] == a.kind and r["move"] == "wrong->right"}
    s = {(r["page"], r["where"], r["sub"]) for r in sw["rows"] if r["kind"] == a.kind and r["move"] == "right->wrong"}
    print("%s wrong->right forward %d | right->wrong swapped %d | same places %s" % (a.kind, len(f), len(s), f == s))
    print("CONTROL (c) %s" % ("PASS" if f and f == s else "FAIL"))
    return int(not (f and f == s))


def control_d(a) -> int:
    r = BT.score_naturals(json.loads(pathlib.Path(a.symbols).read_text())["hosts"], a.plate)
    t = BT.tally(r["items"]).get("natural", {})
    print("naturals on %s: %s; not held %s" % (a.plate, t, r["not_covered"]))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="c", required=True)
    pa = sub.add_parser("a"); pa.add_argument("--read", required=True); pa.add_argument("--plate", required=True); pa.add_argument("--page", type=int, required=True)
    pb = sub.add_parser("b"); pb.add_argument("--page-read", required=True); pb.add_argument("--whole", required=True); pb.add_argument("--plate", required=True); pb.add_argument("--page", type=int, required=True)
    pc = sub.add_parser("c"); pc.add_argument("--off", required=True); pc.add_argument("--on", required=True); pc.add_argument("--plate", required=True); pc.add_argument("--kind", default="tie")
    pd = sub.add_parser("d"); pd.add_argument("--symbols", required=True); pd.add_argument("--plate", required=True)
    a = ap.parse_args()
    return dict(a=control_a, b=control_b, c=control_c, d=control_d)[a.c](a)


if __name__ == "__main__":
    raise SystemExit(main())
