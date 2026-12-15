"""ROADMAP 2.470 copy of 2.448 read_page.py (origin/claude/bar-truth-2448-e2cf67), plus the adjudicated record dumped beside the file.

2.448 step 2: OUR reading of one page, re-adjudicated from a night record on this tree, exported traced.

    PYTHONPATH=. python3 benchmarks/bar-truth-2026-12/read_page.py --plate litolff --page 2 --tag 20261210-night --out DIR

The night record is cut to the page plus the plate's opening page (meter/key context, never counted) with the lane
report's own slicer, then ADJUDICATE..EXPORT run on this tree exactly as `lane_report --from adjudicate` runs an arm
(no flags set: today's defaults). Writes DIR/<plate>-p<page>.musicxml (every <note> stamped rg="glyph key", so a written
note has a place on the page), DIR/<plate>-p<page>.boxes.json (glyph key -> page box at 600 dpi) and a provenance file.
Our reading is a PRE-FILL for Sean's tiles, never truth.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import time

from tools.omr.staged import lane_report as LR


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plate", default="litolff")
    ap.add_argument("--page", type=int, required=True)
    ap.add_argument("--context", default="1")
    ap.add_argument("--tag", default="20261210-night")
    ap.add_argument("--out", required=True)
    ap.add_argument("--all-pages", action="store_true",
                    help="write a page file for EVERY page read (the context pages too): one run reads a plate's "
                         "whole frozen sample from its cached slice, no new slice on disk")
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    pages = sorted({a.page} | {int(x) for x in a.context.split(",") if x})
    t0 = time.time()
    sd = LR.ensure_slices(a.plate, pages, a.tag)
    from tools.omr.staged import export as E
    from tools.omr.staged.review import rerun as RR
    rec = LR.load_slices(sd)
    boxes = LR.glyph_boxes(rec["observations"])
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    result = {"record": log.to_json(), "summary": log.summary()}
    (out / ("%s.record.json" % a.plate)).write_text(json.dumps(result["record"], default=str))
    with LR.traced_export():
        xml, report = E.to_musicxml(result)
    head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain", "tools/"], capture_output=True, text=True).stdout.strip())
    for pg in (pages if a.all_pages else [a.page]):
        stem = "%s-p%d" % (a.plate, pg)
        (out / (stem + ".musicxml")).write_text(xml)
        (out / (stem + ".boxes.json")).write_text(json.dumps({k: v for k, v in boxes.items() if v.get("page") == pg}))
        (out / (stem + ".report.json")).write_text(json.dumps(report, default=str, indent=1))
        (out / (stem + ".provenance.json")).write_text(json.dumps(dict(
            plate=a.plate, page=pg, context_pages=pages, tag=a.tag, slice=str(sd), commit=head, tools_dirty=dirty,
            stages="ADJUDICATE..EXPORT re-run on the night GATHER", seconds=round(time.time() - t0, 1)), indent=1))
        print("wrote", out / (stem + ".musicxml"), round(time.time() - t0, 1), "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
