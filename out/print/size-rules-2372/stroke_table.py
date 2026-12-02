"""2.372 r2: the covered stroke ink under each held rest box -- length, box width, fill (ink share of the stroke's own box).
Run from the repo root: python3 out/print/size-rules-2372/stroke_table.py"""
import json
import pathlib
import sys

sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged.record import STROKE_GLYPH_BASE  # noqa: E402

here = pathlib.Path(__file__).parent
key = json.load(open(here / "key.json"))
ans = json.load(open(here / "answers_holds_17.json"))["answers"]
d = LR.RECORDS / "lane-report-slices-20261127-night/brahms-keyed/875dfcc82245"


def strokes_of(g, rows):
    cov = next((o["value"] for o in rows if o["subject"] == g and o["quantity"] == "glyph_strokes"), [])
    cell = "/".join(g.split("/")[1:5])
    out = {}
    for o in rows:
        if o["quantity"] == "stroke" and o["subject"].startswith("glyph/" + cell + "/"):
            out[int(o["subject"].split("/")[-1]) - STROKE_GLYPH_BASE] = o
    return cov, out


def table(rows, g, label):
    cov, st = strokes_of(g, rows)
    for o in sorted(cov):
        s = st.get(o)
        if not s or s["value"] != "vertical":
            continue
        dd = s["detail"]
        sp = dd["staff_space_local_px"]
        b = dd["stroke_box"]
        print("%-28s %-14s stroke %-3d len %.2f sp  box_w %.2f sp  thick %.2f  fill %.2f ang %s sag %s spread %s ends %s" % (
            label, g, o, dd["length_spaces"], b[2] / sp, dd["thickness_spaces"], dd["fill"], dd.get("angle_deg"),
            dd.get("sagitta_spaces"), dd.get("thickness_spread_spaces"), dd.get("ends")))


if __name__ == "__main__":
    pages = sorted({t["page"] for t in key if t["kind"] == "rest"})
    for p in pages:
        rows = []
        with open(d / "observations.jsonl") as fh:
            for line in fh:
                if ("/%d/" % p) in line:
                    o = json.loads(line)
                    if LR.page_of(o.get("subject")) == p:
                        rows.append(o)
        for t in key:
            if t["kind"] == "rest" and t["page"] == p:
                table(rows, t["glyph"], "tile %d: %s" % (t["tile"], ans[str(t["tile"])][:22]))
