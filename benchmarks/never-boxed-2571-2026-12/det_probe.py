"""ROADMAP 2.571 step 2 and the stub test -- WHAT THE DETECTOR SAW on the pipeline's own bar picture, and is the mark joined to a stem or
barline by a staff-line stub on the erased picture. Read-only; the production detector alone on single bar pictures, serial, no OCR.

For every never-boxed mark (pop.json cat != boxed, lost) and every rescued read mark: rebuild its bar picture (cells.build; proved by
cells.verify against the record's production boxes at 0.25), run the production weights at 0.05, and list every box whose rectangle holds
at least half of the mark's own ink pixels. For EVERY mark in pop.json (lost and read right): the stub test on the erased picture.

    python3 det_probe.py         -> SCR/2571/det.json, SCR/2571/stub.json
"""
import collections
import json
import sys
import time

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, __import__("os").path.dirname(__file__))
import c2571 as C  # noqa: E402
import cells as K  # noqa: E402

FLOOR = 0.05
PROD = 0.25
COVER = 0.5
#: a box is "the size of one mark" when no side is longer than this many spaces (a head ~1.3 x 1; a quarter rest ~1 x 3)
MARK_W_SP, MARK_H_SP = 2.0, 3.5
#: stub test: the rows of a staff line (either side of its y), and the zone round the mark's own ink where its own stem joins it
LINE_HALF_SP = 0.25
OWN_ZONE_SP = 0.15
TALL_SP = 2.0


def boxes_on(c, dets, plate, page, ink_box, u):
    out = []
    for d in dets:
        pb = K.to_page(c, (d.x_canonical, d.y_canonical, d.width_canonical, d.height_canonical))
        if pb[2] < ink_box[0] or pb[0] > ink_box[2] or pb[3] < ink_box[1] or pb[1] > ink_box[3]:
            continue
        cv = C.cover(pb, ink_box, plate, page)
        if cv < 0.1:
            continue
        out.append(dict(cls=d.smufl_name, fam=C.fam(d.smufl_name), conf=round(float(d.confidence), 3), cover=round(cv, 2),
                        w_sp=round((pb[2] - pb[0]) / u, 2), h_sp=round((pb[3] - pb[1]) / u, 2), box=[round(v, 1) for v in pb]))
    out.sort(key=lambda b: (-(b["cover"] >= COVER), -b["conf"]))
    return out


def what_it_saw(kind, on):
    """low_score / wrong_class / swallowed / partial / nothing, with the box that says so"""
    own = "head" if kind == "note" else "rest"
    full = [b for b in on if b["cover"] >= COVER]
    sized = [b for b in full if b["w_sp"] <= MARK_W_SP and b["h_sp"] <= MARK_H_SP and b["fam"] != "span"]
    o = [b for b in sized if b["fam"] == own]
    if o:
        b = max(o, key=lambda b: b["conf"])
        return ("low_score" if b["conf"] < PROD else "at_production_score"), b
    if sized:
        return "wrong_class", max(sized, key=lambda b: b["conf"])
    big = [b for b in full if b["fam"] != "span" or b["cls"].startswith("beam")]
    if big:
        return "swallowed", max(big, key=lambda b: b["conf"])
    part = [b for b in on if b["fam"] == own]
    if part:
        return "partial", max(part, key=lambda b: b["cover"])
    return "nothing", (full[0] if full else None)


def edges(c, ink_box, u):
    x0, y0, x1, y1 = c.bbox_page_px
    return dict(left_sp=round((ink_box[0] - x0) / u, 2), right_sp=round((x1 - ink_box[2]) / u, 2),
                top_sp=round((ink_box[1] - y0) / u, 2), bottom_sp=round((y1 - ink_box[3]) / u, 2),
                inside=bool(ink_box[0] >= x0 and ink_box[2] <= x1 and ink_box[1] >= y0 and ink_box[3] <= y1))


def stub_test(c, ink_box):
    """On the erased picture: the mark's piece WITH the staff-line rows, and WITHOUT them (outside a thin zone round its own ink). Joined
    by a stub = the piece with the rows holds an upright at least TALL_SP high that the piece without them does not."""
    E = c.image_no_staff == 0
    h, w = E.shape
    ys = c.staff_line_ys_canonical
    sp = (ys[-1] - ys[0]) / 4.0
    b = [int(round(v)) for v in K.to_canon(c, ink_box)]
    b = [max(0, b[0]), max(0, b[1]), min(w - 1, b[2]), min(h - 1, b[3])]
    if b[2] <= b[0] or b[3] <= b[1]:
        return None
    core = np.zeros_like(E)
    core[b[1]:b[3] + 1, b[0]:b[2] + 1] = E[b[1]:b[3] + 1, b[0]:b[2] + 1]
    if not core.any():
        return dict(core_ink=0)
    rows = np.zeros(h, bool)
    for y in ys:
        rows[max(0, int(y - LINE_HALF_SP * sp)):min(h, int(y + LINE_HALF_SP * sp) + 1)] = True
    zone = np.zeros_like(E)
    z = int(round(OWN_ZONE_SP * sp))
    zone[max(0, b[1] - z):b[3] + z + 1, max(0, b[0] - z):b[2] + z + 1] = True
    E2 = E & ~(rows[:, None] & ~zone)
    st = np.ones((3, 3), int)

    def piece(img):
        lab, _ = ndi.label(img, structure=st)
        ids = set(np.unique(lab[core & img])) - {0}
        return np.isin(lab, list(ids)) if ids else np.zeros_like(img)

    def uprights(m):
        """columns of m holding a vertical run of at least TALL_SP: their x (canonical)"""
        out = []
        if not m.any():
            return out
        xs = np.nonzero(m.any(axis=0))[0]
        for x in xs:
            col = m[:, x]
            # longest run
            d = np.diff(np.concatenate(([0], col.astype(np.int8), [0])))
            st_, en = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
            if len(st_) and (en - st_).max() >= TALL_SP * sp:
                out.append(int(x))
        return out

    pw, pn = piece(E), piece(E2)
    uw, un = set(uprights(pw)), set(uprights(pn))
    extra = sorted(uw - un)
    kind = None
    if extra:
        xm = float(np.median(extra))
        kind = "barline_or_edge" if (xm < 0.6 * sp or xm > w - 0.6 * sp) else "stem_or_upright"
    return dict(core_ink=int(core.sum()), joined_by_stub=bool(extra), joined_kind=kind, piece_px_with=int(pw.sum()),
                piece_px_without=int(pn.sum()), upright_cols_with=len(uw), upright_cols_without=len(un))


def main():
    rows = json.load(open(C.OUT / "pop.json"))
    plates = {n: C.Plate(n) for n in ("litolff", "brahms")}
    probe = [r for r in rows if (r["group"] == "lost" and r["cat"] != "boxed") or (r["group"] == "read" and r.get("rescued"))]
    by_cell = collections.defaultdict(list)
    for r in rows:
        by_cell[(r["plate"], C.cell_key(r))].append(r)
    det_cells = {(r["plate"], C.cell_key(r)) for r in probe}
    det, stub = {}, {}
    t0 = time.time()
    for n, ((plate, ck), rs) in enumerate(sorted(by_cell.items())):
        P = plates[plate]
        if ck not in P.cellbox:
            continue
        c = K.build(plate, P, ck)
        u = P.sp["staff/%d/%d/%d" % tuple(int(v) for v in ck.split("/")[1:4])]
        for r in rs:
            stub[r["id"]] = stub_test(c, r["ink_box"])
        if (plate, ck) not in det_cells:
            continue
        d25 = K.detect(c, PROD)
        ver = K.verify(P, c, ck, [d for d in d25])
        d05 = K.detect(c, FLOOR)
        for r in rs:
            if r not in probe:
                continue
            on = boxes_on(c, d05, plate, r["page"], r["ink_box"], u)
            saw, b = what_it_saw(r["kind"], on)
            det[r["id"]] = dict(cell=ck, verify=ver, edges=edges(c, r["ink_box"], u), saw=saw, best=b, on=on[:8],
                                n_boxes_cell_05=len(d05), n_boxes_cell_25=len(d25))
        print("%d/%d %s %s %.0fs" % (n, len(by_cell), plate, ck, time.time() - t0), flush=True)
    # the neighbour staves' pictures that also hold a never-boxed mark (a far note can sit in the next staff's pad)
    for r in probe:
        if r["group"] != "lost":
            continue
        P = plates[r["plate"]]
        hits = []
        for ck, cb in P.cellbox.items():
            p = [int(v) for v in ck.split("/")[1:]]
            if p[0] != r["page"] or ck == C.cell_key(r):
                continue
            ib = r["ink_box"]
            if cb[0] <= ib[0] and ib[2] <= cb[2] and cb[1] <= ib[1] and ib[3] <= cb[3]:
                hits.append(ck)
        det[r["id"]]["also_inside"] = hits
    json.dump(det, open(C.OUT / "det.json", "w"), indent=0)
    json.dump(stub, open(C.OUT / "stub.json", "w"), indent=0)
    print("cells verified:", collections.Counter((v["verify"]["matched"] == v["verify"]["n_record"] - 0) for v in det.values()))


if __name__ == "__main__":
    main()
