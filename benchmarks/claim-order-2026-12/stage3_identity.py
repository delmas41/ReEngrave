"""ROADMAP 2.378 stage 3 -- identity: the bench's DEFAULT-order replay of a page equals origin/main's, byte for byte (exported file) and value for value (stroke owner's
settle). Reading only.

    python3 benchmarks/claim-order-2026-12/stage3_identity.py MINE_DIR MAIN_DIR PLATE PAGE

MINE_DIR = a bench run's `default/` directory (`claim_order bench`); MAIN_DIR = the output of `stage2_page_run.py` + `stage2_settle_dump.py` (the stage-2 scripts, unchanged)
run with `STAGE2_TREE` = a `git archive` of origin/main. The settle compared is the cells' own settles and the page's, with each candidate's `claimant` key dropped (new in stage 2,
the old tree has no word for it). Exit 0 only if everything is identical; pointed at a NON-default order's directory it prints DIFFERENT and exits 1 (the control).
"""
from __future__ import annotations

import json
import pathlib
import sys


def norm(d):
    def own(w):
        return [w[0], w[1], w[2], w[3], w[4], [{k: v for k, v in c.items() if k != "claimant"} for c in w[5]]]
    page = d.get("page_strokes", d.get("page"))
    return {"cells": {c: {o: own(w) for o, w in v.items()} for c, v in d["cells"].items()}, "page": {o: own(w) for o, w in page.items()}}


def main(mine: str, main_: str, plate: str, page: int) -> int:
    a, b = pathlib.Path(mine), pathlib.Path(main_)
    stem = "%s.p%d" % (plate, page)
    xa, xb = (a / (stem + ".musicxml")).read_bytes(), (b / (stem + ".musicxml")).read_bytes()
    sa, sb = norm(json.loads((a / (stem + ".settle.json")).read_text())), norm(json.loads((b / (stem + ".settle.json")).read_text()))
    ok = xa == xb and sa["cells"] == sb["cells"] and sa["page"] == sb["page"]
    print("%s p%d: exported file identical %s (%d bytes); cell settles identical %s (%d cells); page settle identical %s (%d page strokes) -> %s" % (
        plate, page, xa == xb, len(xa), sa["cells"] == sb["cells"], len(sa["cells"]), sa["page"] == sb["page"], len(sa["page"]), "IDENTICAL" if ok else "DIFFERENT"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])))
