"""ROADMAP 2.476 mechanism counts (read only).
(a) SLIVER: for every census sign (accidental, clef) joined to the barline's claim: after the claim is taken out, how far does the mark's piece run on ALONG the
    rule, in the strip within 0.35 sp of the claim, beyond the mark's own box (vertically)? 0 = the claim's edge is where the join ends (a claim-stop rule
    separates it); > 0.5 sp = a ragged edge of the rule OUTSIDE the claim carries the join (2.472's sliver).
(b) WAIST: for two signs in one piece, the thinnest cross-section between their centres against the thicker sign's own thickness (< 0.5 = a narrow neck)."""
import sys, pickle, collections, json
import numpy as np, cv2
sys.path.insert(0, "benchmarks/ink-joined-to-a-barline-2026-12"); sys.path.insert(0, ".")
import units as U, inklib as I


def sliver(P, D, box, pad_sp=0.5):
    sp = P.sp
    pad = int(round(pad_sp * sp))
    bx0, by0, bx1, by1 = [int(round(v)) for v in box]
    X0, Y0, X1, Y1 = max(0, bx0 - pad), max(0, by0 - int(2.5 * sp)), min(P.er2.shape[1], bx1 + pad), min(P.er2.shape[0], by1 + int(2.5 * sp))
    sub = P.er2[Y0:Y1, X0:X1]; d = D[Y0:Y1, X0:X1]
    n, lab, st, _ = cv2.connectedComponentsWithStats(sub.astype(np.uint8), connectivity=8)
    inbox = np.zeros(sub.shape, bool); inbox[by0 - Y0:by1 - Y0, bx0 - X0:bx1 - X0] = True
    body = sub & inbox & (d > 0.25 * sp)
    if not body.any():
        return None
    v, c = np.unique(lab[body], return_counts=True); l = int(v[np.argmax(c)])
    strip = (lab == l) & (d <= 0.35 * sp)
    rows = np.flatnonzero(strip.any(axis=1))
    if rows.size == 0:
        return 0.0, 0
    ys = rows + Y0
    beyond = ys[(ys < by0 - 0.1 * sp) | (ys > by1 + 0.1 * sp)]
    return round(beyond.size / sp, 2), int(strip.sum())


def waist(P, A, B):
    sp = P.sp
    u = [min(A[0], B[0]), min(A[1], B[1]), max(A[2], B[2]), max(A[3], B[3])]
    X0, Y0, X1, Y1 = [int(round(v)) for v in u]
    sub = P.er2[Y0:Y1, X0:X1]
    n, lab, st, _ = cv2.connectedComponentsWithStats(sub.astype(np.uint8), connectivity=8)
    def own(bx, ot):
        m = np.zeros(sub.shape, bool); m[int(bx[1]) - Y0:int(bx[3]) - Y0, int(bx[0]) - X0:int(bx[2]) - X0] = True
        o = np.zeros(sub.shape, bool); o[int(ot[1]) - Y0:int(ot[3]) - Y0, int(ot[0]) - X0:int(ot[2]) - X0] = True
        v, c = np.unique(lab[sub & m & ~o], return_counts=True)
        return {int(a): int(b) for a, b in zip(v, c) if a > 0 and b >= 12}
    la, lb = own(A, B), own(B, A)
    sh = set(la) & set(lb)
    if not sh:
        return None
    l = max(sh, key=lambda k: la[k] + lb[k])
    m = lab == l
    ca, cb = ((A[0] + A[2]) / 2 - X0, (A[1] + A[3]) / 2 - Y0), ((B[0] + B[2]) / 2 - X0, (B[1] + B[3]) / 2 - Y0)
    horiz = abs(ca[0] - cb[0]) >= abs(ca[1] - cb[1])
    prof = m.sum(axis=0) if horiz else m.sum(axis=1)
    a, b = sorted([int(ca[0] if horiz else ca[1]), int(cb[0] if horiz else cb[1])])
    if b - a < 3:
        return None
    mid = prof[a:b + 1]
    left, right = prof[:a + 1], prof[b:]
    thick = min(left.max() if left.size else 0, right.max() if right.size else 0)
    if thick <= 0:
        return None
    return dict(axis="x" if horiz else "y", waist=int(mid.min()), thick=int(thick), ratio=round(float(mid.min()) / thick, 2))


if __name__ == "__main__":
    P1, P3, SAME = pickle.load(open(I.SCR / "p1p3.pkl", "rb"))
    out = dict(sliver=[], waist=[])
    pages = sorted(set((x["plate"], x["page"]) for x in P1 if x["kind"] in ("accidental", "clef")) | set((x["plate"], x["page"]) for x in P3))
    for plate, page in pages:
        P, rows = U.build(plate, page)
        D = cv2.distanceTransform((~P.mi).astype(np.uint8), cv2.DIST_L2, 3)
        for x in P1:
            if (x["plate"], x["page"]) == (plate, page) and x["kind"] in ("accidental", "clef", "rest", "dot"):
                s = sliver(P, D, x["box"])
                out["sliver"].append(dict(plate=plate, page=page, kind=x["kind"], cls=x["cls"], box=x["box"], d_px=x["d_px"], sliver=s))
        for x in P3:
            if (x["plate"], x["page"]) == (plate, page) and x["kinds"][0] in ("accidental", "key_accidental") and x["kinds"][1] in ("accidental", "key_accidental"):
                w = waist(P, x["boxes"][0], x["boxes"][1])
                out["waist"].append(dict(plate=plate, page=page, kinds=x["kinds"], cls=x["cls"], boxes=x["boxes"], waist=w))
        print(plate, page, flush=True)
    pickle.dump(out, open(I.SCR / "mechanism.pkl", "wb"))
