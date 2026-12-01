"""ROADMAP 2.369 r4 (A) -- the control data for `test_arc_other_line_2_369r4.py`: the OTHER page-arc runs of the staff of Sean's Litolff tiles 5 and 23
(his ties), as the saved one-page replay of Litolff p5 filed them (the r3c arm's `.binding.json`; the same record r3's fixture captured the binder's
inputs from). Reading only.

    python3 benchmarks/arc-unwitnessed-2026-11/r4_fixture.py RUNDIR
"""
from __future__ import annotations

import gzip
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "tools" / "omr" / "tests" / "data" / "arc_other_line_2_369r4.json.gz"
TILES = ((5, "obs:030510", [1, 1]), (23, "obs:030483", [0, 2]))


def main(rundir: pathlib.Path) -> None:
    b = json.loads((rundir / "litolff.p5.binding.json").read_text())
    out = {}
    for tile, own, staff in TILES:
        peers = [dict(r["detail"], row=r["id"]) for r in b["runs"] if r["id"] != own and list(r["detail"].get("staff") or []) == staff]
        out[str(tile)] = {"own_row": own, "staff": staff, "peers": peers}
        print(tile, len(peers), [p["row"] for p in peers])
    OUT.write_bytes(gzip.compress(json.dumps(out).encode()))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
