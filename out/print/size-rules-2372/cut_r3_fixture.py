"""2.372 r3: cut the real-pixel controls of every Sean-judged Brahms quarter rest (fixture symbol_size_2372_brahms.json) plus the
twin of the 2.145-review tile 1 mark (glyph/5/1/0/2/16, written as a rest OFF, held ON in r2) from the 20261127-night slice into
tools/omr/tests/fixtures/symbol_size_2372_r3_rests.json. Run from the repo root."""
import json
import sys

sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged.record import STROKE_GLYPH_BASE  # noqa: E402

F = json.load(open("tools/omr/tests/fixtures/symbol_size_2372_brahms.json"))
want = {c["glyph"]: c["sean"] for c in F["rests"] if c["class"] == "restQuarter" and c["sean"] == "quarter rest"}
want["glyph/5/1/0/2/16"] = "quarter rest (twin of Sean's 2.145-review tile 1 mark glyph/5/1/0/2/10, '4 rest')"
cells = {}
for g in want:
    cells.setdefault("/".join(g.split("/")[1:5]), []).append(g)
d = LR.RECORDS / "lane-report-slices-20261127-night/brahms-keyed/875dfcc82245"
per = {g: {"strokes": {}} for g in want}
with open(d / "observations.jsonl") as fh:
    for line in fh:
        if not any(q in line for q in ('"stroke"', '"glyph_strokes"', '"glyph_box"')):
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
                        "stroke_box", "staff_space_local_px", "length_spaces", "thickness_spaces", "fill", "hole_share")
                        if k in dd} | {"kind": o["value"]}
        elif q == "glyph_strokes" and s in per:
            per[s]["covered"] = [int(v) for v in o["value"]]
        elif q == "glyph_box" and s in per:
            per[s]["box"] = o["value"]
out = [dict(glyph=g, sean=want[g], cls=p["box"][0], box=p["box"][1:5], covered=p["covered"], strokes=p["strokes"],
            space=p["strokes"][str(p["covered"][0])]["staff_space_local_px"]) for g, p in per.items()]
json.dump(out, open("tools/omr/tests/fixtures/symbol_size_2372_r3_rests.json", "w"))
print(len(out), "cases")
