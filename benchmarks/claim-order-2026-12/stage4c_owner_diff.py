"""ROADMAP 2.378 stage 4c -- who owns each PAGE stroke, saved arm against the flag-ON arm of one replay (reads the replay's two `*.settle.json` files only).

    python3 benchmarks/claim-order-2026-12/stage4c_owner_diff.py OUTDIR PLATE PAGE

The replay's own "ink that changed owner" line compares claimants by name and key, so a header claim that keeps its row id and its name but owns a DIFFERENT set of
strokes (what the flag does) is invisible to it. This compares the settle's verdict per page stroke: (state, family) in `saved` and in `env`, and prints the strokes whose
verdict differs, by kind, plus how many strokes each header owner holds in each arm.
"""
from __future__ import annotations

import collections
import json
import pathlib
import sys

HDR = ("clef", "key_signature", "meter", "leading_column")


def main(out: str, plate: str, page: int) -> None:
    o = pathlib.Path(out)
    a = json.loads((o / "saved" / ("%s.p%d.settle.json" % (plate, page))).read_text())["page_strokes"]
    b = json.loads((o / "env" / ("%s.p%d.settle.json" % (plate, page))).read_text())["page_strokes"]
    kinds = collections.Counter()
    ex = collections.defaultdict(list)
    for k in sorted(set(a) | set(b), key=int):
        x, y = a.get(k), b.get(k)
        vx = (x[0], x[1]) if x else ("none", None)
        vy = (y[0], y[1]) if y else ("none", None)
        if vx != vy:
            key = "%s:%s -> %s:%s" % (vx + vy)
            kinds[key] += 1
            if len(ex[key]) < 4:
                ex[key].append(int(k))
    hold = {n: [sum(1 for v in d.values() if v[1] == f) for f in HDR] for n, d in (("saved", a), ("env", b))}
    print("%s p%d: %d page strokes; header owners (clef, key, meter, column) hold saved %s, flag ON %s" % (plate, page, len(a), hold["saved"], hold["env"]))
    if not kinds:
        print("  no stroke changed state or family")
    for key, n in kinds.most_common():
        print("  %4d  %s   e.g. strokes %s" % (n, key, ex[key]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
