"""ROADMAP 2.377 copy of 2.369 r3_page_run.py (env SLICES_ROOT picks the slice root). ROADMAP 2.369 r3 -- re-adjudicate ONE saved page (a `r3_slices.py` slice) through EXPORT and keep what the file wrote. STAGED, micro test.

    OMR_X=1 python3 benchmarks/arc-unwitnessed-2026-11/r3_page_run.py PLATE PAGE OUTDIR

The same steps as `lane_report.run_arm --from adjudicate` (rebuild the saved GATHER rows, `pipeline.decide`, `export.to_musicxml` with every
`<note>` stamped with its glyph key), on one page. Writes OUTDIR/<plate>.p<N>.musicxml, .boxes.json (page box of every glyph key on the page,
so a written note has a place), .binding.json (the page-arc binding verdicts, for tracing a cause) and .env.json (every OMR_* in force).
Flags come from the environment; one fresh process per (page, arm), so an import-time read cannot hide a difference.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")

from tools.omr.staged import export as E  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged.review import rerun as RR  # noqa: E402

SLICES = pathlib.Path(os.environ.get("SLICES_ROOT", "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices"))   # 2.377: a patched slice root


def _load(plate: str, pages) -> dict:
    """r4: several consecutive pages in one record (a tie across a page turn needs both); rows naming no page sit in every slice -> kept once."""
    if len(pages) == 1:
        return LR.load_slices(SLICES / plate / ("p%d" % pages[0]))
    out: dict = {}
    for p in pages:
        one = LR.load_slices(SLICES / plate / ("p%d" % p))
        for kind, rows in one.items():
            seen = out.setdefault(kind, ({}, []))
            for r in rows:
                k = json.dumps(r, sort_keys=True, default=str)
                if k not in seen[0]:
                    seen[0][k] = 1
                    seen[1].append(r)
    return {k: v[1] for k, v in out.items()}


def main(plate: str, page_arg: str, out: pathlib.Path) -> None:
    t0 = time.time()
    pages = [int(x) for x in str(page_arg).split(",")]
    page = pages[0] if len(pages) == 1 else "-".join(map(str, pages))
    rec = _load(plate, pages)
    boxes = {k: v for k, v in LR.glyph_boxes(rec["observations"]).items() if v["page"] in pages}
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    del rec
    RR.run_stages(log)
    result = {"record": log.to_json(), "summary": log.summary()}
    del log
    with LR.traced_export():
        xml, report = E.to_musicxml(result)
    out.mkdir(parents=True, exist_ok=True)
    stem = out / ("%s.p%s" % (plate, page))
    pathlib.Path(str(stem) + ".musicxml").write_text(xml)
    pathlib.Path(str(stem) + ".boxes.json").write_text(json.dumps(boxes))
    bind = [v for v in result["record"]["verdicts"] if v["quantity"] in ("page_arc_binding",)]
    runs = [o for o in result["record"]["observations"] if o.get("quantity") == "page_arc" and o.get("value") == "run"]
    pathlib.Path(str(stem) + ".binding.json").write_text(json.dumps({"binding": bind, "runs": runs}, default=str))
    pathlib.Path(str(stem) + ".env.json").write_text(json.dumps(
        {"env": {k: v for k, v in os.environ.items() if k.startswith("OMR_")},
         "red_bars": LR._count((report.get("bars_written_red") or {}).get("bars") if isinstance(report.get("bars_written_red"), dict)
                               else report.get("bars_written_red")),
         "seconds": round(time.time() - t0, 1)}, default=str))
    print("%s p%s done %.0fs" % (plate, page, time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]))
