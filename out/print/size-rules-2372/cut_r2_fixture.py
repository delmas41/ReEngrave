"""2.372 r2: cut the real-pixel controls for the 17 judged holds from the 20261127-night slice into
tools/omr/tests/fixtures/symbol_size_2372_r2_holds.json (stroke map of each cell, the box, the cell's other head boxes, Sean's answer).
Run from the repo root: python3 out/print/size-rules-2372/cut_r2_fixture.py"""
import json
import sys

sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged.record import STROKE_GLYPH_BASE  # noqa: E402

K = json.load(open("out/print/size-rules-2372/key.json"))
A = json.load(open("out/print/size-rules-2372/answers_holds_17.json"))["answers"]
d = LR.RECORDS / "lane-report-slices-20261127-night/brahms-keyed/875dfcc82245"
want = {t["glyph"]: t for t in K}
cells = {}
for g in want:
    cells.setdefault("/".join(g.split("/")[1:5]), []).append(g)
per = {g: {"strokes": {}, "fit": False} for g in want}
heads_in_cell = {c: [] for c in cells}
with open(d / "observations.jsonl") as fh:
    for line in fh:
        if not any(q in line for q in ('"stroke"', '"glyph_strokes"', '"glyph_box"', '"stacked_head_fit"')):
            continue
        o = json.loads(line)
        s, q = o["subject"], o["quantity"]
        if not s.startswith("glyph/"):
            continue
        cell = "/".join(s.split("/")[1:5])
        if cell not in cells:
            continue
        if q == "stroke":
            gl = int(s.split("/")[-1])
            if STROKE_GLYPH_BASE <= gl < 400000:
                dd = o["detail"]
                for g in cells[cell]:
                    per[g]["strokes"][str(gl - STROKE_GLYPH_BASE)] = {k: dd[k] for k in (
                        "stroke_box", "staff_space_local_px", "length_spaces", "thickness_spaces", "angle_deg", "fill", "hole_share")
                        if k in dd} | {"kind": o["value"]}
        elif q == "glyph_strokes" and s in per:
            per[s]["covered"] = [int(v) for v in o["value"]]
        elif q == "glyph_box" and len(s.split("/")) == 6:
            if s in per:
                per[s]["box"] = o["value"]
            if str(o["value"][0]).lower().startswith("notehead"):
                heads_in_cell[cell].append((s, [float(v) for v in o["value"][1:5]]))
        elif q == "stacked_head_fit" and s in per:
            per[s]["fit"] = True
out = []
for t in K:
    g = t["glyph"]
    p = per[g]
    cell = "/".join(g.split("/")[1:5])
    out.append(dict(tile=t["tile"], glyph=g, kind=t["kind"], sean=A[str(t["tile"])], cls=p["box"][0], box=p["box"][1:5],
                    space=p["strokes"][str(p["covered"][0])]["staff_space_local_px"] if p.get("covered") else 100.0,
                    covered=p.get("covered", []), on_a_stem=p["fit"], strokes=p["strokes"],
                    others=[b for sg, b in heads_in_cell[cell] if sg != g]))
json.dump(out, open("tools/omr/tests/fixtures/symbol_size_2372_r2_holds.json", "w"))
print(len(out), "cases")
