"""ROADMAP 2.563 -- export ONE small saved page slice (traced: every written note carries rg="glyph/..."), read-only on the record.
Writes OUT.musicxml, OUT.symbols.json (written hosts with page boxes) and OUT.report.json (the export report's per-bar lists).

    python3 export_slice.py SLICE.record.json OUT_STEM 2,3

The slice is small (a few pages), so it is read whole here; the whole-movement records are never read this way."""
import json
import pathlib
import resource
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.omr.staged import export as E  # noqa: E402
from tools.omr.staged import lane_report as L  # noqa: E402
from tools.omr.staged.record_io import load_record  # noqa: E402


def main(src, stem, pages):
    t = time.time()
    result = load_record(src)
    if "record" not in result:
        result = {"record": result, "summary": {}}
    obs = result["record"]["observations"]
    boxes = L.glyph_boxes(obs)
    with L.traced_export():
        xml, report = E.to_musicxml(result)
    sym = L.parse_symbols(xml, boxes)
    cp = set(pages)
    sym["hosts"] = [h for h in sym["hosts"] if h["page"] is None or h["page"] in cp]
    pathlib.Path(stem + ".musicxml").write_text(xml)
    pathlib.Path(stem + ".symbols.json").write_text(json.dumps(sym, default=str))
    keep = {}
    for k, v in report.items():
        s = json.dumps(v, default=str)
        keep[k] = v if len(s) < 3_000_000 else "<%d chars>" % len(s)
    pathlib.Path(stem + ".report.json").write_text(json.dumps(keep, default=str))
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9
    print("done %.0fs hosts=%d peak_rss_gb=%.2f" % (time.time() - t, len(sym["hosts"]), rss), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")])
