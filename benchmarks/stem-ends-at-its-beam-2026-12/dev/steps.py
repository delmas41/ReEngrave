"""2.442 steps: every step the stem chain takes (capture.py rows), with what lies between the two pieces -- ink or paper on the RAW page,
a stroke both pieces touch, a beam the near piece meets -- so the cause is split by what the print shows, not by our numbers.
usage: PYTHONPATH=. python3 steps.py CAP.json OUT.json"""
import collections
import json
import sys

import numpy as np

from tools.omr.staged import beam_strokes as BS
from tools.omr.staged import lane_report as LR

cap = json.load(open(sys.argv[1]))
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
raws = {}


def raw(p):
    if p not in raws:
        from tools.omr.preprocessing import render_page
        raws[p] = render_page(pdf, p, dpi=600).binary == 0
    return raws[p]


def V(dct):
    dct = dict(dct)
    for k in ("box", "touches", "profile", "ends", "end_steps", "tip_columns"):
        if k in dct and dct[k] is not None:
            dct[k] = tuple(tuple(t) if isinstance(t, list) else t for t in dct[k])
    return BS.StrokeView(**dct)


out, seen = [], set()
tally = collections.Counter()
for c in cap["caught"]:
    views = [V(v) for v in c["views"]]
    by = {v.ordinal: v for v in views}
    cell = c["cell"]
    page = int(cell.split("/")[1])
    for e in c["events"]:
        if e["kind"] != "chain":
            continue
        sd = e["side"]
        for i in range(1, len(e["members"])):
            a, b = by[e["members"][i - 1]], by[e["members"][i]]
            key = (cell, a.ordinal, b.ordinal, sd)
            if key in seen:
                continue
            seen.add(key)
            sp = a.space_px or 1.0
            ay = BS._far_end(a, sd)[1]
            near = b.box[1] + b.box[3] if sd == "up" else b.box[1]
            gap = ((ay - near) if sd == "up" else (near - ay)) / sp
            ta, tb = {j for j, _ in a.touches}, {j for j, _ in b.touches}
            common = sorted((ta & tb) - {a.ordinal, b.ordinal})
            direct = b.ordinal in ta or a.ordinal in tb
            beams_a = [j for j in ta if j in by and by[j].kind == "horizontal" and c["roles"].get(str(j), {}).get("role") == "beam"]
            beam_shaped_a = [j for j in ta if j in by and by[j].kind == "horizontal" and BS.BEAM_MIN_THICKNESS_SP <= by[j].thickness
                             and by[j].length >= BS.BEAM_SHAPE_MIN_LENGTH_SPACES]
            # the beam a meets toward the tip: its band's outer face, and whether b starts beyond it
            past = []
            for j in set(beams_a) | set(beam_shaped_a):
                s = by[j]
                face = s.box[1] if sd == "up" else s.box[1] + s.box[3]
                beyond = (near <= face + 0.05 * sp) if sd == "up" else (near >= face - 0.05 * sp)
                tipward = (s.box[1] + s.box[3] / 2 < a.box[1] + a.box[3] / 2) if sd == "up" else (s.box[1] + s.box[3] / 2 > a.box[1] + a.box[3] / 2)
                if tipward:
                    past.append(dict(beam=j, b_beyond_face=bool(beyond), b_touches_it=j in tb, role=c["roles"].get(str(j), {}).get("role")))
            ink = None
            if cell in cellbox and cell in ratio:
                cb, up = cellbox[cell], ratio[cell]
                x = cb[0] + (BS._far_end(a, sd)[0]) / up
                y0, y1 = sorted((cb[1] + ay / up, cb[1] + near / up))
                R = raw(page)
                cols = R[int(y0):int(np.ceil(y1)) + 1, int(round(x)) - 1:int(round(x)) + 2]
                if cols.size and y1 - y0 >= 1:
                    ink = round(float(cols.any(axis=1).mean()), 2)     # share of the gap's rows with ink in the stem's column
            row = dict(head=c["head"], cell=cell, side=sd, a=a.ordinal, b=b.ordinal, gap_sp=round(gap, 2), direct=direct,
                       common=[(j, by[j].kind, by[j].family, c["roles"].get(str(j), {}).get("role")) for j in common if j in by],
                       past_beam=past, a_ends_at_beam=BS._ends_at_a_beam(views, a, ay), raw_gap_ink=ink, b_kind=b.kind, b_family=b.family,
                       b_len=round(b.length, 2), b_cut=b.cut, a_len=round(a.length, 2))
            out.append(row)
            pb = any(p["b_beyond_face"] and not p["b_touches_it"] for p in past)
            tally[("past_a_beam" if pb else "no_beam_passed", "paper" if (ink is not None and ink < 0.5) else "ink" if ink is not None else "?")] += 1
json.dump(dict(plate=plate, steps=out, tally={"|".join(k): v for k, v in tally.items()}), open(sys.argv[2], "w"), indent=0)
print(plate, "steps", len(out), dict(tally))
