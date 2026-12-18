"""2.598 r2: every GATHER row of the named PAGES of a saved whole record (READ ONLY, streamed), no verdicts, as one json record -- a page-sized input for readj_pages.py's
re-adjudication (never a movement).   python3 r2_cut_pages.py WHOLE.record.json OUT.json PAGE[,PAGE...]"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.omr.staged.judged import iter_array
src, out, pages = sys.argv[1], sys.argv[2], set(sys.argv[3].split(","))
def keep(s):
    p = (s or "").split("/")
    return len(p) < 2 or p[1] in pages or p[0] == "document"
rows = {"observations": [], "abstentions": [], "verdicts": []}
for kind in ("observations", "abstentions"):
    for o in iter_array(pathlib.Path(src), kind):
        if keep(o.get("subject")):
            rows[kind].append(o)
pathlib.Path(out).write_text(json.dumps(rows))
print(out, {k: len(v) for k, v in rows.items()})
