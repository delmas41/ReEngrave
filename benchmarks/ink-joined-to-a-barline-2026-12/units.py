"""ROADMAP 2.476: the join census on one page (read only). A UNIT = a piece of ink (the page's staff-line-free ink with the barline's claimed ink taken out)
that stands against the barline's claimed ink and is wider than a ragged edge. Its members are the detector boxes whose own ink lies in it."""
import sys, time, json, collections
import numpy as np, cv2
sys.path.insert(0, "benchmarks/ink-joined-to-a-barline-2026-12"); sys.path.insert(0, ".")
import inklib as I, rasters as R

THIN_W, MIN_AREA = 0.45, 0.10   # in staff spaces / spaces^2


def build(plate, page):
    rows = I.rows_of(plate, page); st = I.staves_of(rows); bl = I.barlines_of(rows); bx = I.boxes_of(rows)
    ink = R.cached(I.SCR, plate, page); er, L = I.erase_staff_lines(ink, st); mi, ma, cols = I.barline_masks(ink, st, bl)
    return I.Page(plate, page, ink, er, mi, ma, cols, st, bx), rows


def units(P):
    out = []
    sp = P.sp
    for l in sorted(P.adj):
        x, y, w, h, a = [int(v) for v in P.stats[l]]
        if w <= THIN_W * sp or a <= MIN_AREA * sp * sp:
            continue
        mem = []
        for b in P.boxes:
            bx0, by0, bx1, by1 = b["box"]
            if bx1 < x or bx0 > x + w or by1 < y or by0 > y + h:
                continue
            n = P.labels_in(b["box"]).get(l, 0)
            if n:
                mem.append((b["kind"], b["cls"], n, [round(v) for v in b["box"]]))
        out.append(dict(label=l, bbox=[x, y, x + w, y + h], area=a, w_sp=round(w / sp, 2), h_sp=round(h / sp, 2), members=mem))
    return out


if __name__ == "__main__":
    plate, page = sys.argv[1], int(sys.argv[2])
    P, rows = build(plate, page)
    U = units(P)
    c = collections.Counter()
    for u in U:
        ks = tuple(sorted(set(k for k, *_ in u["members"])))
        c[ks] += 1
    print(plate, page, len(U), dict(c.most_common(12)))


def p1(P):
    """Boxed marks whose ink stands against the barline's claimed ink: distance (px, spaces) from the mark's own ink in the piece to the claim."""
    D = cv2.distanceTransform((~P.mi).astype(np.uint8), cv2.DIST_L2, 3)
    sp = P.sp
    out = []
    for b in P.boxes:
        if b["kind"] in ("notehead", "dynamic", "meter", "key_accidental", "accidental", "clef", "rest", "dot") or True:
            x0, y0, x1, y1 = [int(round(v)) for v in b["box"]]
            x0, y0 = max(0, x0), max(0, y0)
            sub = P.lab[y0:y1, x0:x1]
            if sub.size == 0:
                continue
            labs = [l for l in P.adj if (sub == l).sum() >= 10]
            best = None
            for l in labs:
                m = sub == l
                d = float(D[y0:y1, x0:x1][m].min())
                if best is None or d < best[0]:
                    best = (d, l, int(m.sum()))
            if best is not None and best[0] <= 0.3 * sp:
                out.append(dict(plate=P.plate, page=P.page, kind=b["kind"], cls=b["cls"], box=[round(v) for v in b["box"]], d_px=round(best[0], 1),
                                d_sp=round(best[0] / sp, 2), label=best[1], px=best[2], id=b["id"]))
    return out


SIGNY = ("accidental", "rest", "clef", "dot", "dynamic", "meter", "key_accidental")


def p3(P):
    """Pieces (barline's claim taken out) that hold the ink of two or more boxes of the census kinds, the piece no bigger than those boxes together
    (+0.5 sp): two signs, or a sign and a head / dynamic / rest, in one lump. Notehead+notehead and notehead+dot are the beam / chord / dot's normal state."""
    sp = P.sp
    by = {}
    for b in P.boxes:
        for l, n in P.labels_in(b["box"], 10).items():
            by.setdefault(l, []).append((b, n))
    out = []
    for l, mem in by.items():
        if len(mem) < 2:
            continue
        kinds = [m[0]["kind"] for m in mem]
        if not any(k in SIGNY for k in kinds):
            continue
        if set(kinds) <= {"notehead", "dot"}:
            continue
        x, y, w, h, a = [int(v) for v in P.stats[l]]
        ux0 = min(m[0]["box"][0] for m in mem) - 0.5 * sp; ux1 = max(m[0]["box"][2] for m in mem) + 0.5 * sp
        uy0 = min(m[0]["box"][1] for m in mem) - 0.5 * sp; uy1 = max(m[0]["box"][3] for m in mem) + 0.5 * sp
        if x < ux0 or x + w > ux1 or y < uy0 or y + h > uy1:
            continue                       # the piece runs on past these marks (a tie, a beam, a chain): not a pair
        out.append(dict(plate=P.plate, page=P.page, label=l, bbox=[x, y, x + w, y + h], area=a, adj=l in P.adj,
                        members=[(m[0]["kind"], m[0]["cls"], [round(v) for v in m[0]["box"]], m[1], m[0]["id"]) for m in mem]))
    return out
