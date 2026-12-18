"""2.598 A: re-adjudicate SELECTED PAGES of the frozen-sample whole record of 2026-11-05 on THIS tree's defaults (an OLDER gather than the 12-17 read: see FINDINGS limits),
to read the dot's whole trace (dot_role, claims, ink rows) for the six judged bars. Only the gathered rows of the named pages are kept; verdicts are re-decided.
    python3 readj_pages.py SRC.record.json PAGES(5,8) OUT.readj.record.json"""
import json, os, sys, pathlib
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
src, pages, out = sys.argv[1], set(sys.argv[2].split(",")), sys.argv[3]
res = load_record(src)
rec = res["record"] if "record" in res else res
def keep(s):
    p = s.split("/")
    return len(p) < 2 or p[1] in pages or p[0] == "document"
rec["observations"] = [o for o in rec["observations"] if keep(o["subject"])]
rec["verdicts"] = []
rec["abstentions"] = []
print("kept observations", len(rec["observations"]), flush=True)
log, _ = RR.rebuild_gather(rec)
del rec, res
RR.run_stages(log)
pathlib.Path(out).write_text(json.dumps({"record": log.to_json(), "summary": {}}, default=str))
print("done")
