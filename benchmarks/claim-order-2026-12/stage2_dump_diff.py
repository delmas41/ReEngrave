"""ROADMAP 2.378 stage 2 -- what differs between two `stage2_settle_dump.py` files, by place and kind. Reading only.

    python3 benchmarks/claim-order-2026-12/stage2_dump_diff.py A.json B.json [--show N]

Prints the number of cell strokes and page strokes whose (state, family, owners, by) differ, the kinds of change (`a -> b`, counted), and the first N page
strokes (default 5) with both verdicts. Exit 0 whatever the result: it reports, `cmp` is the identity test.
"""
from __future__ import annotations

import collections
import json
import sys


def _v(x):
    return (x[0], x[1], tuple(x[2]), x[3])


def main(a: str, b: str, show: int = 5) -> None:
    A, B = json.load(open(a)), json.load(open(b))
    kinds = collections.Counter()
    n_cell = n_page = 0
    for ck, cv in A["cells"].items():
        for o, w in cv.items():
            w2 = B["cells"].get(ck, {}).get(o)
            if w2 is None or _v(w) != _v(w2):
                n_cell += 1
    shown = 0
    for o, w in A["page_strokes"].items():
        w2 = B["page_strokes"].get(o)
        if w2 is None or _v(w) != _v(w2):
            n_page += 1
            kinds["%s:%s -> %s:%s" % (w[0], w[1], w2[0] if w2 else None, w2[1] if w2 else None)] += 1
            if shown < show:
                shown += 1
                print("page stroke %s: %s  ->  %s" % (o, _v(w), _v(w2) if w2 else None))
    print("cell strokes changed: %d; page strokes changed: %d (of %d)" % (n_cell, n_page, len(A["page_strokes"])))
    for k, n in kinds.most_common():
        print("  %4d  %s" % (n, k))


if __name__ == "__main__":
    args = sys.argv[1:]
    show = 5
    if "--show" in args:
        i = args.index("--show")
        show = int(args[i + 1])
        del args[i:i + 2]
    main(args[0], args[1], show)
