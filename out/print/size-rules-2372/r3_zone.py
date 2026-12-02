"""2.372 r3: for every restored quarter-rest-class mark (r3_work/restored.json), the straight stroke inside its box and the pieces beside it:
which marks the rule keeps only through the rest's own pieces (inside length above the 3.0 r2 bound). Run from the repo root."""
import json
import sys

sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged.record import STROKE_GLYPH_BASE  # noqa: E402

rows = [r for r in json.load(open("out/print/size-rules-2372/r3_work/restored.json")) if r["cls"] == "restQuarter"]
cells = {}
for r in rows:
    cells.setdefault("/".join(r["glyph"].split("/")[1:5]), []).append(r["glyph"])
want = {r["glyph"]: r for r in rows}
d = LR.RECORDS / "lane-report-slices-20261127-night/brahms-keyed/875dfcc82245"
st, cov, box = {}, {}, {}
with open(d / "observations.jsonl") as fh:
    for line in fh:
        if '"stroke"' not in line and '"glyph_strokes"' not in line and '"glyph_box"' not in line:
            continue
        o = json.loads(line)
        s = o["subject"]
        if not s.startswith("glyph/"):
            continue
        cell = "/".join(s.split("/")[1:5])
        if cell not in cells:
            continue
        if o["quantity"] == "stroke":
            st.setdefault(cell, {})[int(s.split("/")[-1]) - STROKE_GLYPH_BASE] = o
        elif o["quantity"] == "glyph_strokes" and s in want:
            cov[s] = o["value"]
        elif o["quantity"] == "glyph_box" and s in want:
            box[s] = o["value"]
res = []
for g, r in want.items():
    _c, bx, by, bw, bh = box[g]
    best, kinds = 0.0, []
    for o in cov[g]:
        s = st["/".join(g.split("/")[1:5])].get(o)
        if not s:
            continue
        dd = s["detail"]
        kinds.append(s["value"][0])
        if s["value"] == "vertical":
            sy, sh, sp = dd["stroke_box"][1], dd["stroke_box"][3], dd["staff_space_local_px"]
            best = max(best, max(0.0, min(sy + sh, by + bh) - max(sy, by)) / sp)
    res.append((best, r["n"], g, "".join(kinds)))
for best, n, g, k in sorted(res, reverse=True):
    print("#%-3d %-20s inside %.2f  %s" % (n, g, best, k))
