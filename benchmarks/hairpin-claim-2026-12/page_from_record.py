"""ROADMAP 2.369 r5b -- re-adjudicate ONE page of a REAL single-page gather record (`python3 -m tools.omr.staged PDF --pages N --out rec.json`, flags
in the env at GATHER) through EXPORT with every `<note>` stamped by its glyph key, so `score_judged_arcs.py` can match arcs by place. Same steps as
`page_run.py`, but the rows are the gather's own (never a patched slice).

    python3 benchmarks/hairpin-claim-2026-12/page_from_record.py PLATE PAGE REC.json OUTDIR
Writes OUTDIR/<plate>.p<N>.{musicxml,boxes.json,binding.json,env.json}. The ADJUDICATE flags are the env's (the same for both arms).
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmarks" / "hairpin-claim-2026-12"))

import page_run  # noqa: E402
from tools.omr.staged import record_io  # noqa: E402

if __name__ == "__main__":
    plate, page, rec_path, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    page_run._load = lambda _plate, _pages: record_io.load_record(rec_path)["record"]
    page_run.main(plate, page, pathlib.Path(out))
