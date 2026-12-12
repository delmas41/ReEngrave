"""ROADMAP 2.452 -- FROM THE PRINT: written plain notes with a dot-shaped piece of ink standing in their dot place.

A census probe, not a reader (it decides nothing in the pipeline). For every note the census's written file holds WITHOUT a dot, it looks
at the page ink to the right of the head, in the head's own space or the space above/below (an augmentation dot stands in a space, right
of its head: page-facts 2026-10-14), for one small, round, solid piece of ink standing apart from everything else (a dot does not touch
its note: page-facts 2026-11-26). Each hit is listed with whether the record holds a dot row there (any role) -- the split between
"never boxed" and "boxed, not joined". Our look at crops says which are real. Usage:
    python3 benchmarks/dot-binds-its-head-2026-12/probe.py PLATE CENSUS_PREFIX [CENSUS_PREFIX ...] OUT.json
"""
import json
import sys

import numpy as np
from scipy import ndimage

from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as LR


def main(plate, prefixes, out, control=False):
    """control=True looks at the DOTTED written notes instead: the probe must find their printed dots (rule 7: a control that can fail)."""
    u = LR.PLATES[plate]["unit"]
    pdf = str(LR.LIB / LR.PLATES[plate]["pdf"])
    hosts, dots = [], []
    for p in prefixes:
        hosts += json.load(open(p + ".hosts.json"))
        dots += json.load(open(p + ".dots.json"))
    by_page = {}
    for h in hosts:
        if h["box"]:
            by_page.setdefault(h["page"], []).append(h)
    dots_by_page = {}
    for d in dots:
        if d.get("box"):
            dots_by_page.setdefault(d["page"], []).append(d)
    hits = []
    n_plain = 0
    for pg in sorted(by_page):
        img = render_page(pdf, pg, dpi=600)
        g = np.asarray(img.rgb.mean(axis=2) if img.rgb.ndim == 3 else img.rgb)
        ink = g < 140
        H, W = ink.shape
        for h in by_page[pg]:
            if bool(h["dots"]) != control:
                continue
            n_plain += 1
            hb = h["box"]
            cy = (hb[1] + hb[3]) / 2
            # look window (the dot place) and a wider frame so a piece is judged whole
            wx0, wx1 = hb[2] + 0.05 * u, hb[2] + 1.4 * u
            wy0, wy1 = cy - 0.9 * u, cy + 0.9 * u
            fx0, fx1 = int(max(0, wx0 - 0.5 * u)), int(min(W, wx1 + 0.8 * u))
            fy0, fy1 = int(max(0, wy0 - 0.8 * u)), int(min(H, wy1 + 0.8 * u))
            crop = ink[fy0:fy1, fx0:fx1]
            lab, n = ndimage.label(crop)
            if not n:
                continue
            for sl_i, sl in enumerate(ndimage.find_objects(lab), 1):
                ys, xs = sl
                ph, pw = ys.stop - ys.start, xs.stop - xs.start
                if not (0.22 * u <= ph <= 0.62 * u and 0.22 * u <= pw <= 0.62 * u):
                    continue
                if ys.start == 0 or xs.start == 0 or ys.stop == crop.shape[0] or xs.stop == crop.shape[1]:
                    continue
                area = int((lab[sl] == sl_i).sum())
                fill = area / float(ph * pw)
                if fill < 0.6 or not (0.6 <= pw / ph <= 1.6):
                    continue
                pcx, pcy = fx0 + (xs.start + xs.stop) / 2, fy0 + (ys.start + ys.stop) / 2
                if not (wx0 <= pcx <= wx1 and wy0 <= pcy <= wy1):
                    continue
                pbox = [fx0 + xs.start, fy0 + ys.start, fx0 + xs.stop, fy0 + ys.stop]
                # is it some OTHER written note's dot place first (a nearer head to its left), or inside another note's box?
                nearer = False
                for o in by_page[pg]:
                    if o is h or not o["box"]:
                        continue
                    ob = o["box"]
                    if ob[0] - 2 <= pcx <= ob[2] + 2 and ob[1] - 2 <= pcy <= ob[3] + 2:
                        nearer = True
                        break
                    ocy = (ob[1] + ob[3]) / 2
                    if ob[2] <= pbox[0] + 2 and (pbox[0] - ob[2]) + 2 * abs(ocy - pcy) < (pbox[0] - hb[2]) + 2 * abs(cy - pcy) - 1 \
                            and pbox[0] - ob[2] <= 1.4 * u and abs(ocy - pcy) <= 0.9 * u:
                        nearer = True
                        break
                if nearer:
                    continue
                rows = [d for d in dots_by_page.get(pg, ()) if d["box"][0] - 3 <= pcx <= d["box"][2] + 3 and d["box"][1] - 3 <= pcy <= d["box"][3] + 3]
                hits.append(dict(page=pg, rg=h["rg"], type=h["type"], pitch=h["pitch"], part=h["part"], measure=h["measure"],
                                 blue=h["blue"], host_box=hb, dot_box=pbox, gap_sp=round((pbox[0] - hb[2]) / u, 2),
                                 dy_sp=round((pcy - cy) / u, 2), fill=round(fill, 2),
                                 rows=[dict(subject=d["subject"], role=d["role"], reason=d["reason"], attached=d["attached"]) for d in rows]))
    json.dump(dict(plate=plate, plain_notes=n_plain, hits=hits), open(out, "w"), indent=1)
    print(out, "plain notes", n_plain, "hits", len(hits), "with a dot row", sum(1 for h in hits if h["rows"]))


if __name__ == "__main__":
    ctl = "--control" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--control"]
    main(args[0], args[1:-1], args[-1], control=ctl)
