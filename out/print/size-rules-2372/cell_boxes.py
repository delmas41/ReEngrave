"""2.372 r2: every detector box in one cell (cls, box, overlap with a glyph's box) and whether each is written in DIR/pPAGE.{off,on}.musicxml.
python3 cell_boxes.py DIR glyph/P/S/ST/C/N"""
import json
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR  # noqa: E402

d, g = sys.argv[1], sys.argv[2]
page = int(g.split("/")[1])
cell = "/".join(g.split("/")[1:5])
written = {}
for arm in ("off", "on"):
    try:
        root = ET.fromstring(open("%s/p%d.%s.musicxml" % (d, page, arm)).read())
    except OSError:
        continue
    for n in root.iter("note"):
        written.setdefault(n.get("rg"), {})[arm] = "%s%s %s" % (
            (n.findtext("pitch/step") or "rest"), (n.findtext("pitch/octave") or ""), n.findtext("type"))
sl = LR.RECORDS / "lane-report-slices-20261127-night/brahms-keyed/875dfcc82245"
with open(sl / "observations.jsonl") as fh:
    for line in fh:
        if '"glyph_box"' in line and cell in line:
            o = json.loads(line)
            s = o["subject"]
            if o["quantity"] == "glyph_box" and "/".join(s.split("/")[1:5]) == cell and len(s.split("/")) == 6:
                print(s, o["value"], "WRITTEN", written.get(s))
