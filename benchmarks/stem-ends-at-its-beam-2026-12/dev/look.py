"""2.442 look: for each captured head (capture.py), the stem's pieces as the chain joined them -- where each step goes, across what
(ink or paper), past which beam -- and a print-only crop of the stem (nothing drawn).
usage: PYTHONPATH=. python3 look.py CAP.json OUTDIR [--all]"""
import json
import os
import sys

import numpy as np
from PIL import Image

from tools.omr.staged import beam_strokes as BS
from tools.omr.staged import lane_report as LR

cap = json.load(open(sys.argv[1]))
outd = sys.argv[2]
show_all = "--all" in sys.argv
os.makedirs(outd, exist_ok=True)
plate = cap["plate"]
d = LR.ensure_slices(plate, sorted(set(cap["pages"]) | {{"litolff": 1, "brahms": 0}[plate]}), cap["tag"])
cellbox, ratio = {}, {}
for line in open(d / "observations.jsonl"):
    if '"cell_box"' in line:
        r = json.loads(line)
        if r["quantity"] == "cell_box":
            cellbox[r["subject"]] = r["value"]
    elif '"quantity": "stroke"' in line and '"bbox_page_px"' in line:
        r = json.loads(line)
        cell = "cell/" + "/".join(r["subject"].split("/")[1:5])
        if cell not in ratio:
            b, pb = r["detail"]["stroke_box"], r["detail"]["bbox_page_px"]
            if b[2] > 20 and pb[2] - pb[0] > 3:
                ratio[cell] = b[2] / (pb[2] - pb[0])
pdf = str(LR.LIB / LR.PLATES[plate]["pdf"])
pages = {}


def page_img(p):
    if p not in pages:
        from tools.omr.preprocessing import render_page
        pages[p] = render_page(pdf, p, dpi=600).rgb
    return pages[p]


def to_page(cell, x, y):
    cb, up = cellbox[cell], ratio[cell]
    return cb[0] + x / up, cb[1] + y / up


def V(dct):
    dct = dict(dct)
    for k in ("box", "touches", "profile", "ends", "end_steps", "tip_columns"):
        if k in dct and dct[k] is not None:
            dct[k] = tuple(tuple(t) if isinstance(t, list) else t for t in dct[k])
    return BS.StrokeView(**dct)


rows = []
for c in cap["caught"]:
    before, after = c.get("before") or {}, c.get("after") or {}
    dis = [(s.get("certain"), s.get("possible")) for s in after.get("stems") or ()] != \
          [((s.get("was") or [None, None])[0], (s.get("was") or [None, None])[1]) for s in after.get("stems") or ()]
    if not (dis or show_all):
        continue
    views = [V(v) for v in c["views"]]
    by = {v.ordinal: v for v in views}
    cell = c["cell"]
    lines = ["%s cell %s side %s  count after join %s-%s (was %s)" % (c["head"], cell, c["side"], after.get("certain"), after.get("possible"),
                                                                    [s.get("was") for s in after.get("stems") or ()])]
    for e in c["events"]:
        if e["kind"] == "chain":
            sd = e["side"]
            for i, o in enumerate(e["members"]):
                m = by[o]
                beams = [j for j, _c in m.touches if j in by and by[j].kind == "horizontal" and c["roles"].get(str(j), {}).get("role") == "beam"]
                lines.append("   piece %d ord %d %s fam=%s box=%s len %.2f th %.2f ang %.0f  beams touched %s  page_beam %s" % (
                    i, o, m.kind, m.family, [round(x) for x in m.box], m.length, m.thickness, m.angle,
                    [(j, [round(x) for x in by[j].box], round(by[j].thickness, 2)) for j in beams],
                    {k: (v or {}).get("certain"), } if False else {k: ((v or {}).get("state"), (v or {}).get("certain"), (v or {}).get("possible"))
                                                                     for k, v in (m.page_beam or {}).items()}))
                if i:
                    prev = by[e["members"][i - 1]]
                    py = BS._far_end(prev, sd)[1]
                    near = m.box[1] + m.box[3] if sd == "up" else m.box[1]
                    touch = any(j == prev.ordinal for j, _c in m.touches)
                    lines.append("      step: gap %.2f sp, %s" % (((py - near) if sd == "up" else (near - py)) / (m.space_px or 1), "ink joins" if touch else "no ink join"))
        else:
            lines.append("   CUT at its beam: stem %d box %s" % (e["stem"], [round(x) for x in e["box"]]))
    print("\n".join(lines))
    # crop: the union of the pieces, padded
    allo = [o for e in c["events"] if e["kind"] == "chain" for o in e["members"]] + [e["stem"] for e in c["events"] if e["kind"] == "cut"]
    if cell in cellbox and cell in ratio and pdf:
        x0 = min(by[o].box[0] for o in allo); y0 = min(by[o].box[1] for o in allo)
        x1 = max(by[o].box[0] + by[o].box[2] for o in allo); y1 = max(by[o].box[1] + by[o].box[3] for o in allo)
        (X0, Y0), (X1, Y1) = to_page(cell, x0, y0), to_page(cell, x1, y1)
        sp = LR.PLATES[plate]["unit"]
        a = page_img(int(cell.split("/")[1]))
        X0, Y0, X1, Y1 = int(X0 - 4 * sp), int(Y0 - 1.5 * sp), int(X1 + 4 * sp), int(Y1 + 1.5 * sp)
        crop = a[max(0, Y0):Y1, max(0, X0):X1]
        k = 4 if plate == "litolff" else 2
        Image.fromarray(crop).resize((crop.shape[1] * k, crop.shape[0] * k), Image.NEAREST).save(
            os.path.join(outd, c["head"].replace("/", "_") + ".png"))
        # OURS, for the lane's own diagnosis only (never a tile): pieces green -> red in chain order, beams they touch blue, the head orange
        from PIL import ImageDraw
        im = Image.fromarray(crop).convert("RGB").resize((crop.shape[1] * k, crop.shape[0] * k), Image.NEAREST)
        dr = ImageDraw.Draw(im)

        def rect(b, col):
            (a0, b0), (a1, b1) = to_page(cell, b[0], b[1]), to_page(cell, b[0] + b[2], b[1] + b[3])
            dr.rectangle([(a0 - max(0, X0)) * k, (b0 - max(0, Y0)) * k, (a1 - max(0, X0)) * k, (b1 - max(0, Y0)) * k], outline=col, width=2)
        rect(c["head_box"], (255, 140, 0))
        cols = [(0, 170, 0), (220, 0, 0), (160, 0, 160), (0, 160, 160)]
        for e in c["events"]:
            if e["kind"] != "chain":
                continue
            for i, o in enumerate(e["members"]):
                rect(by[o].box, cols[min(i, 3)])
                for j, _c in by[o].touches:
                    if j in by and by[j].kind == "horizontal" and c["roles"].get(str(j), {}).get("role") == "beam":
                        rect(by[j].box, (0, 0, 255))
        for e in c["events"]:
            if e["kind"] == "cut":
                rect(e["box"], (255, 0, 255))
        im.save(os.path.join(outd, "ours_" + c["head"].replace("/", "_") + ".png"))
        lines.append("   crop page px %s" % [X0, Y0, X1, Y1])
        print(lines[-1])
