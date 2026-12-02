"""2.372 r3: both sides of the 'a stem is not a rest' boundary on Sean's judged marks, several ink measures at once.
For each judged quarter rest / judged stem-box: the vertical stroke(s) under the box -- length inside the box, thickness, width of its
stroke box, fill -- and the other strokes the box covers (kinds). Brahms, 20261127-night slice. Run from the repo root."""
import json
import sys

sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged.record import STROKE_GLYPH_BASE  # noqa: E402

F = json.load(open("tools/omr/tests/fixtures/symbol_size_2372_brahms.json"))
K = json.load(open("out/print/size-rules-2372/key.json"))
A = json.load(open("out/print/size-rules-2372/answers_holds_17.json"))["answers"]
want = {}
for c in F["rests"]:
    if c["class"] == "restQuarter" and c["sean"] == "quarter rest":
        want[c["glyph"]] = "REST fixture"
for c in F["stems"]:
    if c["plate"] == "brahms":
        want[c["glyph"]] = "STEM fixture"
for t in K:
    if t["kind"] == "rest":
        want[t["glyph"]] = ("REST tile %d" if t["tile"] == 4 else "STEM+ tile %d") % t["tile"]
extra = {"glyph/5/1/0/2/16": "REST twin-of-2.145-tile1"}
want.update(extra)
cells = {}
for g in want:
    cells.setdefault("/".join(g.split("/")[1:5]), []).append(g)
d = LR.RECORDS / "lane-report-slices-20261127-night/brahms-keyed/875dfcc82245"
rows = {}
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
        if o["quantity"] in ("glyph_strokes", "glyph_box"):
            if s in want:
                rows.setdefault(s, {})[o["quantity"]] = o["value"]
        elif o["quantity"] == "stroke":
            rows.setdefault(cell, {}).setdefault("st", {})[int(s.split("/")[-1]) - STROKE_GLYPH_BASE] = o
out = []
for g, label in want.items():
    r = rows.get(g)
    if not r or "glyph_box" not in r:
        print("missing", g)
        continue
    st = rows.get("/".join(g.split("/")[1:5]), {}).get("st", {})
    _c, bx, by, bw, bh = r["glyph_box"]
    cov = sorted(r.get("glyph_strokes", []))
    verts = []
    kinds = []
    sp0 = 0
    for o in cov:
        s = st.get(o)
        if not s:
            continue
        dd = s["detail"]
        kinds.append(s["value"][0] + ("%.1f" % dd["length_spaces"]))
        sp = dd["staff_space_local_px"]
        sp0 = sp
        if s["value"] == "vertical":
            sx, sy, sw, sh = dd["stroke_box"]
            inside = max(0.0, min(sy + sh, by + bh) - max(sy, by)) / sp
            verts.append((inside, dd["thickness_spaces"], sw / sp, dd["fill"], dd["length_spaces"]))
    verts.sort(reverse=True)
    v = verts[0] if verts else (0, 0, 0, 0, 0)
    out.append((label, g, bh / sp0 if sp0 else 0, v, kinds))
for label, g, bhs, v, kinds in sorted(out):
    print("%-26s %-20s box %.2fsp | vert inside %.2f thick %.2f boxw %.2f fill %.2f len %.2f | ncov %d %s" % (
        label, g, bhs, v[0], v[1], v[2], v[3], v[4], len(kinds), " ".join(kinds)))
