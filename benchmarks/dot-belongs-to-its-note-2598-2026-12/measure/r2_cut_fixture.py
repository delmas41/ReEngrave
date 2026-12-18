"""2.598 r2: cut a real-pixel test fixture from a saved WHOLE record (READ ONLY, streamed): every GATHER row of the named cells and of their
staff, system, page and the document -- no verdicts (the test re-decides them). The same cut as `value-marks-joined-2026-12/make_fixture.py`
but from a whole-movement record file rather than a night slice.
    python3 r2_cut_fixture.py WHOLE.record.json OUT.json.gz CELL [CELL ...]      # CELL = page/system/staff/cell"""
import gzip, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.omr.staged.judged import iter_array
_ID = re.compile(r'"((?:obs|abs|vrd):\d+)"')

def keep(subject, cells):
    s = subject or ""
    for c in cells:
        pg, sy, st, _ce = c.split("/")
        if s in ("page/%s" % pg, "system/%s/%s" % (pg, sy), "staff/%s/%s/%s" % (pg, sy, st)) or s == "cell/" + c or s.startswith("cell/%s/" % c) \
                or s.startswith("glyph/%s/" % c):
            return True
    return not s or s.startswith("document")

src, out, cells = sys.argv[1], sys.argv[2], sys.argv[3:]
rows = {"observations": [], "abstentions": [], "verdicts": []}
for kind in ("observations", "abstentions"):
    for o in iter_array(pathlib.Path(src), kind):
        if keep(o.get("subject"), cells):
            rows[kind].append(o)
while True:
    kept = {o["id"] for k in ("observations", "abstentions") for o in rows[k]}
    before = sum(len(v) for v in rows.values())
    for k in ("observations", "abstentions"):
        rows[k] = [o for o in rows[k] if all(i in kept or i == o["id"] for i in _ID.findall(json.dumps({x: y for x, y in o.items() if x != "id"})))]
    if sum(len(v) for v in rows.values()) == before:
        break
with gzip.open(out, "wt") as fh:
    json.dump(rows, fh)
print(out, {k: len(v) for k, v in rows.items()})
