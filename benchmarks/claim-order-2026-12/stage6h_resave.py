"""ROADMAP 2.378 stage 6h -- RE-SAVE the one-page bench's saved pages from the tree as it is today. STAGED GATHER, one plate at a time.

    python3 benchmarks/claim-order-2026-12/stage6h_resave.py PLATE [--out DIR] [--work DIR] [--pages 1,2,4,8]

Gathers PLATE's frozen-sample pages (the pages the sample LOADS: its counted pages plus the context page, together in one process, as the night record that
made the old slices did: a page's far-head ledger rows differ with which other pages are gathered with it) with every switch at main's default, on the MASTER
cell map and the shared detector cache (`lane_report.gather_one`, the same call a lane report makes), then cuts the record into per-page slices exactly as
`benchmarks/arc-unwitnessed-2026-11/r3_slices.py` cut the old ones: `<out>/<plate>/p<N>/{observations,abstentions,verdicts}.jsonl` + `stamp.json`. A row is kept
when its subject is on page N or names no page; verdicts keep `lane_report.STORED_QUANTITIES` (what `ensure_slices` keeps).

The stamp says WHEN and FROM WHAT it was saved (date, git commit, pages gathered together, seconds): the replay prints it in its header.
Take the lock first (`mkdir /private/tmp/claude-501/reengrave-replay.lock`); this script does not.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")

from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged.record_io import load_record  # noqa: E402

DEFAULT_OUT = LR.RECORDS / "lane-2.378-slices-20261203"
#: the frozen sample's loaded pages (counted + the plate's context page), as `landing_run/short/short-sample.json` names them
LOADED = {"litolff": [1, 2, 4, 8], "brahms": [0, 5, 8]}


def commit() -> str:
    p = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    return p.stdout.strip() or "unknown"


def cut(rec: dict, plate: str, pages, out: pathlib.Path, *, source: str, seconds: float, loaded) -> None:
    """The record's rows, one folder per page (+ every row naming no page)."""
    obs, abst, verd = rec["observations"], rec["abstentions"], rec["verdicts"]
    keep_v = [v for v in verd if v.get("quantity") in LR.STORED_QUANTITIES]
    for p in pages:
        d = out / plate / ("p%d" % p)
        d.mkdir(parents=True, exist_ok=True)
        n = {}
        for kind, rows in (("observations", obs), ("abstentions", abst), ("verdicts", keep_v)):
            with open(d / ("%s.jsonl" % kind), "w") as fh:
                k = 0
                for it in rows:
                    pg = LR.page_of(it.get("subject"))
                    if pg is None or pg == p:
                        fh.write(json.dumps(it, default=str) + "\n")
                        k += 1
            n[kind] = k
        gs = [o for o in obs if o.get("quantity") == "glyph_strokes" and LR.page_of(o.get("subject")) == p]
        stamp = dict(plate=plate, page=p, saved=time.strftime("%Y%m%d"), commit=commit(), source=source, gathered_together=list(loaded),
                     gather_seconds_total=round(seconds, 1), rows=n, glyph_strokes=len(gs),
                     glyph_strokes_with_page_ink=sum(1 for o in gs if (o.get("detail") or {}).get("page_ink") is not None))
        (d / "stamp.json").write_text(json.dumps(stamp, indent=1))
        print("saved %s p%d: page_ink on %d of %d glyph_strokes rows" % (plate, p, stamp["glyph_strokes_with_page_ink"], stamp["glyph_strokes"]), flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("plate", choices=sorted(LOADED))
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--work", default=str(ROOT / "out" / "lane-report" / "s6h"))
    ap.add_argument("--pages", default=None, help="pages to gather together (default: the sample's loaded pages)")
    a = ap.parse_args()
    loaded = [int(x) for x in a.pages.split(",")] if a.pages else LOADED[a.plate]
    LR.CELL_MAP = LR.CELL_MAP_ROOT                      # the master cells, never a fresh cut (like the replay)
    work = pathlib.Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    rp = LR.gather_one(a.plate, "resave", {}, loaded, work, dict(os.environ))
    secs = time.time() - t0
    print("gathered %s pages %s in %.0f s (%.0f s per page)" % (a.plate, loaded, secs, secs / len(loaded)), flush=True)
    res = load_record(str(rp))
    rec = res["record"] if "record" in res else res
    cut(rec, a.plate, loaded, pathlib.Path(a.out), source="%s (gathered %s)" % (rp, time.strftime("%Y-%m-%d %H:%M")), seconds=secs, loaded=loaded)
    return 0


if __name__ == "__main__":
    sys.exit(main())
