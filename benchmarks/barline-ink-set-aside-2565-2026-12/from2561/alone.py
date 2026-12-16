"""ROADMAP 2.561 Step 0 point 3 (the danger side) and the gain of the one reading Step 0 points at: a rest-sized piece of ink
read ALONE, not joined to the pieces beside it.

    python3 alone.py EXTRACT.pkl CENSUS.json OUTDIR --pages 2,3 [--cells STEP0.json]

The STAGED GATHER reader `gather.gather_unboxed_rest_ink` joins every piece within a quarter space of another into one
cluster (`NARROW_BOX_JOIN_GAP_SPACES`), so an eighth rest whose tail comes within a quarter space of an `ff` below it, a
clef change after it, or a beam's stem is measured together with that mark and falls out of the rest's size window: nothing
is filed (Step 0: 5 of 23 printed rests in the seeded 40). This script re-runs the reader on cells rebuilt from the 600 dpi
page raster (as `step0.py` does) twice -- as it stands, and with the join turned off -- and keeps the clusters the second run
files that the first did not. Each is put through the decision's own shape tests (`unboxed_rest.eighth_rest_shaped`,
`quarter_rest_shaped`) and its coverage cut (a cluster any detector box touches by `TOUCHED_SHARE` is never decided).
For each page it reports every such NEW rest by the census state of its bar (adds up / short / ...), and writes a scratch
look (the piece boxed) for every one, to say on the print what it is. READ-ONLY; no record is opened.
"""
import json
import pathlib
import pickle
import sys
import types

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import step0 as S0  # noqa: E402
from step0 import G, render_page  # noqa: E402
from tools.omr.staged.adjudicators import unboxed_rest as U  # noqa: E402


def run(c, cell, dets, sys_i, st_i, gap):
    old = G.NARROW_BOX_JOIN_GAP_SPACES
    G.NARROW_BOX_JOIN_GAP_SPACES = gap
    try:
        log = S0.FakeLog()
        G.gather_unboxed_rest_ink(log, [c], {0: (sys_i, st_i)}, {cell: dets})
    finally:
        G.NARROW_BOX_JOIN_GAP_SPACES = old
    return log.obs


def main(pkl, census, outdir, pages):
    K = pickle.load(open(pkl, "rb"))["kept"]
    C = json.load(open(census))
    state = {b["cell"]: (b.get("group") or b["state"]) for b in C["bars"]}
    out = pathlib.Path(outdir)
    (out / "look").mkdir(parents=True, exist_ok=True)
    pdf = S0.LIB / K["document_identity"][0]["detail"]["edition_path"]
    cb = {r["subject"]: [float(v) for v in r["value"]] for r in K["cell_box"]}
    lines = {r["subject"]: [float(x) for x in r["value"]] for r in K["staff_lines"]}
    boxes = {}
    for r in K["glyph_box"]:
        p = r["subject"].split("/")
        if int(p[5]) < 100000:
            boxes.setdefault("cell/" + "/".join(p[1:5]), []).append(r)
    hits = []
    for page in pages:
        P = render_page(str(pdf), page, dpi=600)
        im = None
        for cell in sorted((k for k in cb if int(k.split("/")[1]) == page), key=lambda k: [int(v) for v in k.split("/")[1:]]):
            p = [int(v) for v in cell.split("/")[1:]]
            staff = "staff/%d/%d/%d" % tuple(p[:3])
            if staff not in lines or len(lines[staff]) != 5:
                continue
            c = S0.build_cell(P.binary, cb[cell], lines[staff], *p)
            dets = [types.SimpleNamespace(smufl_name=r["value"][0], x_canonical=float(r["value"][1]), y_canonical=float(r["value"][2]),
                                          width_canonical=float(r["value"][3]), height_canonical=float(r["value"][4]),
                                          confidence=float(r.get("score") or 0), category="") for r in boxes.get(cell, [])]
            base = run(c, cell, dets, p[1], p[2], G.NARROW_BOX_JOIN_GAP_SPACES)
            alone = run(c, cell, dets, p[1], p[2], -1.0)
            seen = {tuple(round(v) for v in kw["bbox_page_px"]) for _s, _v, kw in base}
            for _s, _v, kw in alone:
                key = tuple(round(v) for v in kw["bbox_page_px"])
                if key in seen:
                    continue
                kind = "eighth" if U.eighth_rest_shaped(kw) else ("quarter" if U.quarter_rest_shaped(kw) else None)
                if not kind:
                    continue
                decided = kw["coverage"] < U.TOUCHED_SHARE
                hits.append({"cell": cell, "bar_state": state.get(cell), "kind": kind, "decided": decided,
                             "coverage": kw["coverage"], "covered_by": kw["covered_by"], "bbox_page_px": kw["bbox_page_px"],
                             "w": kw["width_spaces"], "h": kw["height_spaces"], "step": kw["staff_step"]})
                if im is None:
                    im = Image.fromarray(P.rgb).convert("RGB")
                bb = kw["bbox_page_px"]
                S = (lines[staff][-1] - lines[staff][0]) / 4.0
                x0, y0 = int(bb[0] - 6 * S), int(lines[staff][0] - 4 * S)
                crop = im.crop((x0, y0, int(bb[2] + 6 * S), int(lines[staff][-1] + 4 * S)))
                crop = crop.resize((crop.width * 4, crop.height * 4), Image.LANCZOS)
                d = ImageDraw.Draw(crop)
                d.rectangle((4 * (bb[0] - x0) - 3, 4 * (bb[1] - y0) - 3, 4 * (bb[2] - x0) + 3, 4 * (bb[3] - y0) + 3), outline=(0, 160, 255), width=2)
                name = "%03d_%s.png" % (len(hits), cell.replace("/", "-"))
                crop.save(out / "look" / name)
                hits[-1]["look"] = name
        print("page", page, "new rest-shaped pieces so far", len(hits), flush=True)
        del P
    json.dump(hits, open(out / "alone.json", "w"), indent=1, default=float)
    for h in hits:
        print(h["look"], h["cell"], h["bar_state"], h["kind"], "decided" if h["decided"] else "touched %s %s" % (h["coverage"], h["covered_by"]))


if __name__ == "__main__":
    a = sys.argv[1:]
    i = a.index("--pages")
    pages = [int(v) for v in a[i + 1].split(",")]
    del a[i:i + 2]
    main(a[0], a[1], a[2], pages)
