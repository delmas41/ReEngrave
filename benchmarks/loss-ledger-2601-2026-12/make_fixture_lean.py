"""ROADMAP 2.601 round 2: the second fast-tier fixture, cut from a REAL saved read made the new way (its mini-record keeps `lean_reads`).

Litolff p6, system 0, Oboe / Clarinet / Bassoon (staves 1-3, parts P2-P4), bars 149-153 (cells 4-8), from the one-page proof read
`loss_ledger companion --pages litolff:6 --root DIR --like e05e3d7a6` (written file measures 1-25): the same cut as `make_fixture.py`,
plus the lean reads on those cells and staves.

    python3 benchmarks/loss-ledger-2601-2026-12/make_fixture_lean.py READ_DIR
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import make_fixture as F  # noqa: E402

from tools.omr.staged.judged import iter_array  # noqa: E402

F.BASE = pathlib.Path(sys.argv[1])
F.OUT = F.ROOT / "tools" / "omr" / "tests" / "data_loss_ledger_2_601_lean"
F.PAGE, F.SYSTEM, F.STAVES, F.CELLS, F.PARTS, F.LAST_MEASURE = 6, 0, (1, 2, 3), range(4, 9), ("P2", "P3", "P4"), 25


def keep_lean(subject):
    """A lean row on the cut's cells, or on one of its staves (clef, hairpin)."""
    return F.keep(subject) or subject in {"staff/%d/%d/%d" % (F.PAGE, F.SYSTEM, st) for st in F.STAVES}


if __name__ == "__main__":
    F.main()
    p = F.OUT / "fixture.mini-record.json"
    mini = json.loads(p.read_text())
    mini["lean_reads"] = [v for v in iter_array(F.BASE / "litolff.off.mini-record.json", "lean_reads") if keep_lean(v.get("subject"))]
    p.write_text(json.dumps(mini, default=str))
    print("lean reads:", len(mini["lean_reads"]))
