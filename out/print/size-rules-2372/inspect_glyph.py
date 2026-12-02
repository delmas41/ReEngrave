"""Print the stroke map under one glyph box from the saved 20261127-night slice: python3 inspect_glyph.py glyph/12/0/2/9/0"""
import json
import sys

sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged.record import STROKE_GLYPH_BASE  # noqa: E402

g = sys.argv[1]
page = int(g.split("/")[1])
d = LR.RECORDS / "lane-report-slices-20261127-night/brahms-keyed/875dfcc82245"
rows = []
with open(d / "observations.jsonl") as fh:
    for line in fh:
        if ("/%d/" % page) in line:
            o = json.loads(line)
            if LR.page_of(o.get("subject")) == page:
                rows.append(o)
cellpref = "/".join(g.split("/")[:5])      # glyph/P/S/ST/C
print("rows page", len(rows))
mine = [o for o in rows if o["subject"] == g]
for o in mine:
    print(o["quantity"], json.dumps(o.get("value"))[:300], json.dumps(o.get("detail"))[:200] if o["quantity"] != "stroke" else "")
cov = next((o["value"] for o in mine if o["quantity"] == "glyph_strokes"), [])
print("covered", cov)
cellsub = "/".join(g.split("/")[1:5])
for o in rows:
    s = o["subject"]
    if o["quantity"] == "stroke" and s.startswith("glyph/" + cellsub + "/"):
        gl = int(s.split("/")[-1])
        ord_ = gl - STROKE_GLYPH_BASE
        d_ = o.get("detail") or {}
        print("stroke", ord_, "cov" if ord_ in cov else "   ", o["value"], {k: (round(v, 2) if isinstance(v, float) else v) for k, v in d_.items() if k in ("length_spaces", "stroke_box", "staff_space_local_px", "fill", "hole_share", "width_spaces", "thickness_spaces")})
