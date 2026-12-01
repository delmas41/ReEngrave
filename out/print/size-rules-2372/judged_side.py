"""2.372 r2: the long vertical stroke under every judged quarter rest and judged stem, and how much of it stands INSIDE the box:
both sides of the 'a stem is not a rest' boundary, from the 20261127-night slice. Run from the repo root."""
import json
import sys

sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged.record import STROKE_GLYPH_BASE  # noqa: E402

F = json.load(open("tools/omr/tests/fixtures/symbol_size_2372_brahms.json"))
K = json.load(open("out/print/size-rules-2372/key.json"))
A = json.load(open("out/print/size-rules-2372/answers_holds_17.json"))["answers"]
d = LR.RECORDS / "lane-report-slices-20261127-night/brahms-keyed/875dfcc82245"
want = {c["glyph"]: "judged %s" % (c.get("sean") or "")[:26] for c in F["rests"] + F["stems"] if c["class"] == "restQuarter"}
for t in K:
    if t["kind"] == "rest":
        want[t["glyph"]] = "tile %d %s" % (t["tile"], A[str(t["tile"])][:24])
cells = {"/".join(g.split("/")[1:5]): g for g in want}
rows = {}
with open(d / "observations.jsonl") as fh:
    for line in fh:
        if '"stroke"' not in line and '"glyph_strokes"' not in line and '"glyph_box"' not in line:
            continue
        o = json.loads(line)
        s = o["subject"]
        if not s.startswith("glyph/"):
            continue
        if o["quantity"] in ("glyph_strokes", "glyph_box") and s in want:
            rows.setdefault(s, {})[o["quantity"]] = o["value"]
        elif o["quantity"] == "stroke":
            cell = "/".join(s.split("/")[1:5])
            if cell in cells:
                rows.setdefault(cells[cell], {}).setdefault("st", {})[int(s.split("/")[-1]) - STROKE_GLYPH_BASE] = o
for g, r in sorted(rows.items(), key=lambda kv: want[kv[0]]):
    if "glyph_box" not in r:
        continue
    _c, bx, by, bw, bh = r["glyph_box"]
    for o in sorted(r.get("glyph_strokes", [])):
        s = r.get("st", {}).get(o)
        if s and s["value"] == "vertical" and s["detail"]["length_spaces"] > 1.9:
            dd = s["detail"]
            sx, sy, sw, sh = dd["stroke_box"]
            inside = max(0.0, min(sy + sh, by + bh) - max(sy, by))
            sp = dd["staff_space_local_px"]
            print("%-36s %-18s stroke %.2f sp, inside its box %.2f sp (%.0f%%), past top %.2f past bottom %.2f; box %.2f sp" % (
                want[g], g, dd["length_spaces"], inside / sp, 100 * inside / sh, max(0, by - sy) / sp, max(0, sy + sh - by - bh) / sp, bh / sp))
