"""ROADMAP 2.369 r3 -- what changed in the EXPORTED files between two arms of `r3_page_run.py`, for ties and slurs, page by page. Reading only.

    python3 benchmarks/arc-unwitnessed-2026-11/r3_arc_diff.py RUNDIR_OFF RUNDIR_ON [--list]

An arc is matched across the arms by PLACE: its two end notes' page boxes (the glyph key a note was written from names its box; a key that exists in
one arm only is still matched by its box centre within 0.5 staff space). Counts per plate: ties / slurs gained, lost, kind changed; red bars per arm.
"""
from __future__ import annotations

import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score_judged_arcs as S  # noqa: E402

UNIT = {"litolff": 15.75, "brahms": 27.5}


def arcs_of(stem: pathlib.Path):
    boxes = json.loads(pathlib.Path(str(stem) + ".boxes.json").read_text())
    xml = pathlib.Path(str(stem) + ".musicxml").read_text()
    out = []
    for a in S.written_arcs(xml, boxes):
        ends = []
        for h in (a["start"], a["stop"]):
            b = (h or {}).get("box")
            ends.append(None if not b else ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2))
        out.append(dict(kind=a["kind"], ends=ends, start=(a["start"] or {}).get("rg"), stop=(a["stop"] or {}).get("rg"),
                        pitches=((a["start"] or {}).get("pitch"), (a["stop"] or {}).get("pitch"))))
    red = json.loads(pathlib.Path(str(stem) + ".env.json").read_text()).get("red_bars")
    return out, red


def same_place(a, b, u) -> bool:
    for p, q in zip(a["ends"], b["ends"]):
        if (p is None) != (q is None):
            return False
        if p is not None and (abs(p[0] - q[0]) > 0.5 * u or abs(p[1] - q[1]) > 0.5 * u):
            return False
    return True


def main(off: pathlib.Path, on: pathlib.Path, listing: bool) -> None:
    tot = collections.defaultdict(collections.Counter)
    for f in sorted(off.glob("*.musicxml")):
        stem = f.name[:-len(".musicxml")]
        if not (on / f.name).exists():
            continue
        plate = stem.split(".")[0]
        u = UNIT[plate]
        A, ra = arcs_of(off / stem)
        B, rb = arcs_of(on / stem)
        tot[plate]["red_off"] += ra or 0
        tot[plate]["red_on"] += rb or 0
        usedb = set()
        for a in A:
            j = next((j for j, b in enumerate(B) if j not in usedb and same_place(a, b, u)), None)
            if j is None:
                tot[plate][a["kind"] + " lost"] += 1
                if listing:
                    print("%-12s LOST   %s %s->%s %s" % (stem, a["kind"], a["start"], a["stop"], a["pitches"]))
                continue
            usedb.add(j)
            if B[j]["kind"] != a["kind"]:
                tot[plate]["%s -> %s" % (a["kind"], B[j]["kind"])] += 1
                if listing:
                    print("%-12s KIND   %s->%s %s->%s %s" % (stem, a["kind"], B[j]["kind"], a["start"], a["stop"], a["pitches"]))
        for j, b in enumerate(B):
            if j not in usedb:
                tot[plate][b["kind"] + " gained"] += 1
                if listing:
                    print("%-12s GAINED %s %s->%s %s" % (stem, b["kind"], b["start"], b["stop"], b["pitches"]))
    for plate, c in tot.items():
        print("%s: %s" % (plate, ", ".join("%s %d" % kv for kv in sorted(c.items()))))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), "--list" in sys.argv)
