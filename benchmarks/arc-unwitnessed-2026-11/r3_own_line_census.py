"""ROADMAP 2.369 r3 (a) -- every arc end refused `unread_ink_at_end` on the replayed pages, and whether the "unread note" lies inside the arc's own traced
line (`page_arc_bind.on_own_line`, the rule `OMR_ARC_OWN_END_IS_NOT_A_NOTE` uses). Reading only, from an arm's `.binding.json` files.

    python3 benchmarks/arc-unwitnessed-2026-11/r3_own_line_census.py RUNDIR
"""
from __future__ import annotations

import collections
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.staged import page_arc_bind as PB  # noqa: E402


def main(rundir: pathlib.Path) -> None:
    n = collections.Counter()
    for f in sorted(rundir.glob("*.binding.json")):
        b = json.loads(f.read_text())
        runs = {r["id"]: r for r in b["runs"]}
        for v in b["binding"]:
            for e in (v.get("detail") or {}).get("runs") or ():
                for side in ("left", "right"):
                    s = e.get(side) or {}
                    if s.get("unbound") != "unread_ink_at_end" or not s.get("unread_xy"):
                        continue
                    r = runs[e["row"]]["detail"]
                    sp = float(r["space_page_px"])
                    d = PB.curve_detail(r, sp)
                    u = {"cx": s["unread_xy"][0], "cy": s["unread_xy"][1]}
                    narrowed = "narrowed:" in json.dumps(s.get("candidates"))
                    on = (not narrowed) and PB.on_own_line(u, d["trace"], sp)
                    wit = "witnessed" if e.get("witnesses") else "unwitnessed"
                    n[(wit, "on its own line" if on else "narrowed head" if narrowed else "off the line")] += 1
                    if on:
                        print("%-22s %-11s %s %s %s" % (f.name.split(".binding")[0], wit, e["row"], side, s["unread_xy"]))
    for k, c in sorted(n.items()):
        print("%-12s %-16s %d" % (k[0], k[1], c))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
