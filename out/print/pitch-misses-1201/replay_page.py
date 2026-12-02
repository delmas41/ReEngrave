"""One-page re-adjudication of a saved Brahms gather slice (20261127-night), export to MusicXML.
usage: python3 -m out.print.pitch_misses_1201... (run as: python3 out/print/pitch-misses-1201/replay_page.py PAGE OUTXML) with flags in the environment."""
import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")
from tools.omr.staged import lane_report as L  # noqa: E402
from tools.omr.staged.review import rerun as RR  # noqa: E402
from tools.omr.staged import export as E  # noqa: E402

page = int(sys.argv[1])
outxml = sys.argv[2]
root = pathlib.Path(L.RECORDS) / "lane-report-slices-20261127-night" / "brahms-keyed"
d = None
for s in root.glob("*/stamp.json"):
    if page in json.load(open(s))["pages"]:
        d = s.parent


def keep(r):
    p = L.page_of(r.get("subject"))
    return p is None or p == page


rec = L.load_slices(d)
rec = {k: [r for r in v if keep(r)] for k, v in rec.items()}
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
with L.traced_export():
    xml, report = E.to_musicxml(result)
pathlib.Path(outxml).write_text(xml)
if len(sys.argv) > 3:
    pathlib.Path(sys.argv[3]).write_text(json.dumps(result["record"], default=str))
print("written", outxml, len(xml))
