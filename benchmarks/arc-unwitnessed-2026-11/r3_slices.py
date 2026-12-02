"""ROADMAP 2.369 r3 -- per-PAGE slices of the 20261127-night records, cut from the lane-report slices already on the machine, so one
judged page can be re-adjudicated alone (a micro test: one page, one process). STAGED, reading only.

    python3 benchmarks/arc-unwitnessed-2026-11/r3_slices.py brahms 2,3,5 [--src DIR ...]

Writes `library/_shared-records/lane-2.369-r3-slices/<plate>/p<N>/{observations,abstentions,verdicts}.jsonl` + stamp.json. A row is kept when its
subject is on page N or names no page (document-level rows, kept in every slice -- the same rule as `lane_report.ensure_slices`). The source
slice must hold the page (its stamp says so) or the page is refused, never cut empty.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.staged.lane_report import page_of  # noqa: E402

RECS = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records")
OUT = RECS / "lane-2.369-r3-slices"
SRC = RECS / "lane-report-slices-20261127-night"


def sources(plate: str):
    out = []
    for d in [SRC / plate] + sorted((SRC / (plate + "-keyed")).glob("*")):
        st = d / "stamp.json"
        if st.exists():
            out.append((d, set(json.loads(st.read_text())["pages"])))
    return out


def cut(plate: str, pages):
    pages = sorted(set(pages))
    todo = [p for p in pages if not (OUT / plate / ("p%d" % p) / "stamp.json").exists()]
    srcs = sources(plate)
    while todo:
        src, have = max(srcs, key=lambda s: len(s[1] & set(todo)))
        take = sorted(have & set(todo))
        if not take:
            raise SystemExit("no source slice holds pages %s" % todo)
        dirs = {p: OUT / plate / ("p%d" % p) for p in take}
        for d in dirs.values():
            d.mkdir(parents=True, exist_ok=True)
        for kind in ("observations", "abstentions", "verdicts"):
            fhs = {p: open(d / ("%s.jsonl" % kind), "w") for p, d in dirs.items()}
            with open(src / ("%s.jsonl" % kind)) as fh:
                for line in fh:
                    # the subject is near the front of every row; parse only what is needed
                    i = line.find('"subject": "')
                    sub = line[i + 12:line.find('"', i + 12)] if i >= 0 else None
                    pg = page_of(sub)
                    if pg is None:
                        for f in fhs.values():
                            f.write(line)
                    elif pg in fhs:
                        fhs[pg].write(line)
            for f in fhs.values():
                f.close()
        for p, d in dirs.items():
            (d / "stamp.json").write_text(json.dumps({"plate": plate, "page": p, "source": str(src)}))
            print("cut %s p%d from %s" % (plate, p, src.name))
        todo = [p for p in todo if p not in take]


if __name__ == "__main__":
    cut(sys.argv[1], [int(x) for x in sys.argv[2].split(",")])
