"""Stream a night record once and keep the rows of the pages this lane reads (2.467). Read only.
    PYTHONPATH=. python3 benchmarks/brahms-pitch-moved-2026-12/slice.py RECORD OUTDIR PAGES(comma)"""
import json, sys, pathlib, time
from tools.omr.staged.judged import iter_array
from tools.omr.staged.lane_report import page_of

rp, out, pages = sys.argv[1], pathlib.Path(sys.argv[2]), {int(p) for p in sys.argv[3].split(",")}
out.mkdir(parents=True, exist_ok=True)
t0 = time.time()
for kind in ("observations", "abstentions", "verdicts"):
    n = 0
    with open(out / f"{kind}.jsonl", "w") as fh:
        for it in iter_array(rp, kind):
            pg = page_of(it.get("subject"))
            if pg is None and kind == "verdicts" and it.get("subject") != "document":
                continue
            if pg is None or pg in pages:
                fh.write(json.dumps(it, default=str) + "\n"); n += 1
    print(kind, n, round(time.time() - t0), flush=True)
