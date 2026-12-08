"""2.386: for one head, why `stems_by_ink` refuses a free upright on the PAGE map (pure, from the slice's saved rows; owners not applied).
    python3 out/print/stem-2386/why_d.py PLATE GLYPH"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "out/print/note-length-2381"))
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import probe as P  # noqa: E402
import probe386 as P386  # noqa: E402
from tools.omr.staged import beam_strokes as BS  # noqa: E402

plate, glyph = sys.argv[1], sys.argv[2]
pg = int(glyph.split("/")[1])
obs, head = [], None
for line in open(P.cut(plate, pg) / "observations.jsonl"):
    if '"page_stroke"' in line or glyph in line:
        o = json.loads(line)
        obs.append(o)
        if o.get("quantity") == "glyph_box" and o.get("subject") == glyph:
            head = o["detail"]["bbox_page_px"]
views = P386.page_views(BS, obs, pg, {})
x0, y0, x1, y1 = head
hb = (x0, y0, x1 - x0, y1 - y0)
near = [v for v in views if v.box[0] < x1 + 200 and v.box[0] + v.box[2] > x0 - 200 and v.box[1] < y1 + 200 and v.box[1] + v.box[3] > y0 - 200]
own = BS._head_ink_ordinals(near, hb)
reach = BS._head_reach(near, hb)
print("head", [round(v) for v in head], "own ink", sorted(own), "reach", sorted(reach))
for v in near:
    if v.kind == "vertical" and v.length >= 2.0 and (v.ordinal in reach or any(j in reach for j, _c in v.touches) or BS._covers_head(v, hb)):
        sp = v.space_px
        fx, fy = BS._far_end(v, "down")
        print(" V%d box %s len %.2f touches %s covers %s far(down)=(%.0f,%.0f) dx/sp %.2f limit %.2f" % (
            v.ordinal, [round(a) for a in v.box], v.length, v.touches, BS._covers_head(v, hb), fx, fy, abs(fx - (x0 + x1) / 2) / sp,
            ((x1 - x0) / 2) / sp + BS.STEM_HEAD_X_SLACK_SPACES))
print(BS.stems_by_ink(near, hb, None))
