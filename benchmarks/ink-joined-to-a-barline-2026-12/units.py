"""ROADMAP 2.476: the join census on one page (read only). A UNIT = a piece of ink (the page's staff-line-free ink with the barline's claimed ink taken out)
that stands against the barline's claimed ink and is wider than a ragged edge. Its members are the detector boxes whose own ink lies in it."""
import sys, time, json, collections
import numpy as np, cv2
sys.path.insert(0, "benchmarks/ink-joined-to-a-barline-2026-12"); sys.path.insert(0, ".")
import inklib as I, rasters as R

THIN_W, MIN_AREA = 0.45, 0.10   # in staff spaces / spaces^2


def _unpack(z, k, sh):
    return np.unpackbits(z[k])[:sh[0] * sh[1]].reshape(sh).astype(bool)


def build(plate, page):
    rows = I.rows_of(plate, page); st = I.staves_of(rows); bl = I.barlines_of(rows); bx = I.boxes_of(rows)
    ink = R.cached(I.SCR, plate, page)
    f = I.SCR / f"{plate}.{page}.masks.npz"
    if f.exists():
        z = np.load(f, allow_pickle=True); sh = tuple(z["shape"])
        er, mi, ma = _unpack(z, "er", sh), _unpack(z, "mi", sh), _unpack(z, "ma", sh)
        import pickle; cols = pickle.loads(z["cols"].tobytes())
    else:
        er, L = I.erase_staff_lines(ink, st); mi, ma, cols = I.barline_masks(ink, st, bl)
        import pickle
        np.savez_compressed(f, er=np.packbits(er), mi=np.packbits(mi), ma=np.packbits(ma), shape=np.array(er.shape),
                            cols=np.frombuffer(pickle.dumps(cols), dtype=np.uint8))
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


def _local(P, box, pad):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    X0, Y0 = max(0, x0 - pad), max(0, y0 - pad)
    X1, Y1 = min(P.er2.shape[1], x1 + pad), min(P.er2.shape[0], y1 + pad)
    return X0, Y0, X1, Y1


def p1(P):
    """Boxed marks joined to the barline, by ink and locally: inside the box widened by half a space, the mark's body (ink farther than a ragged
    edge's width, 0.25 sp, from the barline's claim) and ink hugging the claim (within that width) are ONE piece. d_px = the nearest the piece's
    ink comes to the claim. `line_px` = how much of the hugging ink is staff-line residue (rows within 3 px of a line)."""
    D = cv2.distanceTransform((~P.mi).astype(np.uint8), cv2.DIST_L2, 3)
    sp = P.sp
    edge = 0.25 * sp
    pad = int(round(0.5 * sp))
    out = []
    for b in P.boxes:
        bx0, by0, bx1, by1 = [int(round(v)) for v in b["box"]]
        X0, Y0, X1, Y1 = _local(P, b["box"], pad)
        d = D[Y0:Y1, X0:X1]
        if float(d.min()) > edge + 3:           # no claim ink anywhere near: nothing to be joined to
            continue
        sub = P.er2[Y0:Y1, X0:X1]
        n, lab, st, _ = cv2.connectedComponentsWithStats(sub.astype(np.uint8), connectivity=8)
        inbox = np.zeros(sub.shape, bool)
        inbox[max(0, by0 - Y0):by1 - Y0, max(0, bx0 - X0):bx1 - X0] = True
        body = sub & inbox & (d > edge)
        if int(body.sum()) < 12:
            continue
        v, c = np.unique(lab[body], return_counts=True)
        l = int(v[np.argmax(c)])
        if c.max() < 0.5 * body.sum():
            continue
        m = lab == l
        hug = m & (d <= edge)
        if int(hug.sum()) < 4:
            continue
        out.append(dict(plate=P.plate, page=P.page, kind=b["kind"], cls=b["cls"], box=[round(v) for v in b["box"]], d_px=round(float(d[m].min()), 1),
                        hug_px=int(hug.sum()), body_px=int(c.max()), id=b["id"]))
    return out


SIGNY = ("accidental", "rest", "clef", "dot", "dynamic", "meter", "key_accidental")


def p3(P):
    """Two boxes of the census kinds whose own ink is ONE piece (locally: inside the pair's boxes widened by 0.3 sp, the barline's claim taken out),
    boxes not on each other (overlap under half the smaller: a twin or a nested reading is the same ink boxed twice, counted apart as `same_ink`).
    Notehead+notehead and notehead+dot are the beam / chord / dot's normal state and are left out."""
    sp = P.sp
    pad = int(round(0.3 * sp))
    bs = P.boxes
    out, same = [], []
    for i, a in enumerate(bs):
        for b in bs[i + 1:]:
            ka, kb = a["kind"], b["kind"]
            if not (ka in SIGNY or kb in SIGNY):
                continue
            if {ka, kb} <= {"notehead", "dot"} or (ka == kb == "dot"):
                continue
            A, B = a["box"], b["box"]
            if A[2] + pad < B[0] or B[2] + pad < A[0] or A[3] + pad < B[1] or B[3] + pad < A[1]:
                continue
            ix = max(0, min(A[2], B[2]) - max(A[0], B[0])); iy = max(0, min(A[3], B[3]) - max(A[1], B[1]))
            small = min((A[2] - A[0]) * (A[3] - A[1]), (B[2] - B[0]) * (B[3] - B[1]))
            ov = ix * iy / small if small > 0 else 0
            if ov > 0.5:
                if ka != kb:
                    same.append(dict(plate=P.plate, page=P.page, kinds=(ka, kb), cls=(a["cls"], b["cls"]), boxes=[[round(v) for v in A], [round(v) for v in B]]))
                continue
            u = [min(A[0], B[0]), min(A[1], B[1]), max(A[2], B[2]), max(A[3], B[3])]
            X0, Y0, X1, Y1 = _local(P, u, pad)
            sub = P.er2[Y0:Y1, X0:X1]
            n, lab, st, _ = cv2.connectedComponentsWithStats(sub.astype(np.uint8), connectivity=8)

            def own(bx, other):
                m = np.zeros(sub.shape, bool)
                m[max(0, int(bx[1]) - Y0):int(bx[3]) - Y0, max(0, int(bx[0]) - X0):int(bx[2]) - X0] = True
                o = np.zeros(sub.shape, bool)
                o[max(0, int(other[1]) - Y0):int(other[3]) - Y0, max(0, int(other[0]) - X0):int(other[2]) - X0] = True
                ink = sub & m & ~o                 # only ink in its OWN box, not in the other's
                v, c = np.unique(lab[ink], return_counts=True)
                return {int(x): int(y) for x, y in zip(v, c) if x > 0 and y >= 12}
            la, lb = own(A, B), own(B, A)
            shared = set(la) & set(lb)
            if not shared:
                continue
            out.append(dict(plate=P.plate, page=P.page, kinds=(ka, kb), cls=(a["cls"], b["cls"]), boxes=[[round(v) for v in A], [round(v) for v in B]],
                            ids=(a["id"], b["id"]), union=[round(v) for v in u]))
    return out, same


def p2(P, rows):
    """UNBOXED sign-sized ink standing against the barline's claim: ink the page's detector boxes (any class but the staff and brace) do not cover,
    in a piece that also holds ink against the claim, with a body (farther than a ragged edge from the claim) the size of one sign or rest."""
    sp = P.sp
    cov = np.zeros_like(P.er, bool)
    for b in I.boxes_of(rows):
        if b["cls"] in ("staff", "brace"):
            continue
        x0, y0, x1, y1 = [int(round(v)) for v in b["box"]]
        cov[max(0, y0 - 2):y1 + 3, max(0, x0 - 2):x1 + 3] = True
    D = cv2.distanceTransform((~P.mi).astype(np.uint8), cv2.DIST_L2, 3)
    R = P.er2 & ~cov & (D > 0.25 * sp)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(R.astype(np.uint8), connectivity=8)
    out = []
    near = I.dil(P.mi, int(round(1.6 * sp)))
    for l in range(1, n):
        x, y, w, h, a = [int(v) for v in stats[l]]
        if a < 0.12 * sp * sp or w < 0.4 * sp or h < 0.7 * sp or w > 2.6 * sp or h > 4.5 * sp:
            continue
        if w > 2.0 * h or a < 0.22 * w * h:          # a hairpin / tie piece or a hollow scrap, not a sign
            continue
        m = lab == l
        if not (near & m).any():
            continue
        # the piece it belongs to is adjacent to the claim
        pl = np.unique(P.lab[m]); pl = [int(v) for v in pl if v > 0]
        if not any(v in P.adj for v in pl):
            continue
        out.append(dict(plate=P.plate, page=P.page, bbox=[x, y, x + w, y + h], w_sp=round(w / sp, 2), h_sp=round(h / sp, 2), area=a))
    return out
