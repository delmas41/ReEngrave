"""ROADMAP 2.378 stage 2 -- the stroke owner's settle on ONE saved page, dumped so two trees can be compared byte for byte. STAGED ADJUDICATE, reading only.

    [STAGE2_TREE=/path/to/another/tree] python3 benchmarks/claim-order-2026-12/stage2_settle_dump.py PLATE PAGE OUT.json [--order names.json]

PLATE = brahms | litolff; PAGE = a page of the 2.369 r3 slices (`library/_shared-records/lane-2.369-r3-slices/<plate>/p<N>`, cut from the 20261127-night
records by `benchmarks/arc-unwitnessed-2026-11/r3_slices.py`). The same rebuild as `r3_page_run.py` (the saved GATHER rows, no verdicts), then ONLY the stroke
owner's two settles are run, for every cell of the page:

  * `cells`: each cell's own settle (`_cell_view` -> `_settle_view`): per stroke, state / family / owners / by / row ids / every candidate in the order tried;
  * `page`: the page's one settle (`_page_ledger`: every cell's view pooled per linked page stroke): the same fields per PAGE stroke.

`STAGE2_TREE` puts another tree (a `git archive` of origin/main) first on the path, so the SAME script is run against both and the two files compared with
`cmp`. A candidate's `claimant` key (new in stage 2, the name in CLAIM_ORDER) is dropped from the dump: it is bookkeeping the old tree has no word for.
`--order FILE` hands the settle another claim order (a JSON list of claimant names; stage 2's bench file) -- only on a tree that has `claim_order.ranking`.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(os.environ.get("STAGE2_TREE") or pathlib.Path(__file__).resolve().parents[2])
sys.path.insert(0, str(ROOT))
os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")

from tools.omr.staged import adjudicators  # noqa: E402,F401
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged.adjudicate import REGISTRY, Evidence  # noqa: E402
from tools.omr.staged.adjudicators import stroke_owner as A  # noqa: E402
from tools.omr.staged.record import Kind, Q  # noqa: E402
from tools.omr.staged.review import rerun as RR  # noqa: E402
from tools.omr.staged import stroke_owner as SO  # noqa: E402

SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")


def _own(w) -> list:
    return [w.state, w.family, list(w.owners), w.by, list(w.row_ids),
            [{k: v for k, v in c.items() if k != "claimant"} for c in w.candidates]]


def main(plate: str, page: int, out: pathlib.Path, order_file: str = "") -> None:
    t0 = time.time()
    if order_file:
        os.environ["OMR_CLAIM_ORDER_FILE"] = order_file
    rec = LR.load_slices(SLICES / plate / ("p%d" % page))
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    del rec
    spec = REGISTRY[Q.STROKE_OWNER]
    cells = sorted({s.at(Kind.CELL) for s in log.subjects(Kind.GLYPH) if s.page == page and s.at(Kind.CELL) is not None}, key=lambda s: s.to_key())
    dump = {"plate": plate, "page": page, "cells": {}, "page_strokes": {}}
    first = None
    for c in cells:
        ev = Evidence(log, c, spec)
        v = A._cell_view(ev, c)
        if v is None:
            continue
        v = A._settle_view(v, A.shape_vetoes(ev, c, v["inks"], v["claims"]) if SO.owner_shape_enabled() else None)
        dump["cells"][c.to_key()] = {str(o): _own(w) for o, w in sorted(v["owned"].items())}
        first = first or c
    A.clear_page_memo()
    led = A._page_ledger(Evidence(log, first, spec), first) if first is not None else None
    if led is not None:
        dump["page_strokes"] = {str(o): _own(w) for o, w in sorted(led["owned"].items())}
        dump["census"] = led["census"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(dump, sort_keys=True, indent=0, default=str))
    print("%s p%d: %d cells, %d page strokes, %.0fs -> %s" % (plate, page, len(dump["cells"]), len(dump["page_strokes"]), time.time() - t0, out))


if __name__ == "__main__":
    a = sys.argv[1:]
    order = ""
    if "--order" in a:
        i = a.index("--order")
        order = a[i + 1]
        del a[i:i + 2]
    main(a[0], int(a[1]), pathlib.Path(a[2]), order)
