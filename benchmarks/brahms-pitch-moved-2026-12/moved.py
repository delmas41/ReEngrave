"""ROADMAP 2.467 Part A: every Brahms pitch that differs between the 20261210-night and 20261213-night records, both
exported by the SAME tree (adb758760 == origin/main b103295d6 under tools/omr) from saved verdicts; place-matched by
lane_report.diff_arms on the night compare's own symbol files. Read only.

    PYTHONPATH=. python3 benchmarks/brahms-pitch-moved-2026-12/moved.py > out.json
"""
import json, sys, pathlib
from tools.omr.staged import lane_report as LR

R = pathlib.Path("library/_shared-records/overnight-20261213-night/compare/rank")


def main():
    plate = sys.argv[1] if len(sys.argv) > 1 else "brahms"
    a = json.load(open(R / f"{plate}.base-all.symbols.json"))
    b = json.load(open(R / f"{plate}.tag-all.symbols.json"))
    d = LR.diff_arms(a, b, tol=0.5 * LR.PLATES[plate]["unit"])
    byrg = {h["rg"]: h for h in b["hosts"] if h.get("rg")}
    rows = []
    for c in d["changes"]:
        if c["kind"] != "pitch":
            continue
        h = byrg.get(c["rg"], {})
        rows.append(dict(page=c["page"], rg=c["rg"], part=h.get("part"), measure=h.get("measure"), onset=h.get("onset"),
                         voice=h.get("voice"), was=c["was"], now=c["value"], blue=h.get("blue"), cx=c["cx"], cy=c["cy"],
                         box=c["box"]))
    json.dump(dict(n=len(rows), counts=d["counts"].get("pitch"), rows=rows), sys.stdout, indent=0)


if __name__ == "__main__":
    main()
