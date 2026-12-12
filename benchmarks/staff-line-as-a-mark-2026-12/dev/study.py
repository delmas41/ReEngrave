"""2.430 study: LOST / FUSED by kind against ONE per-staff line model. Read-only; prints a JSON summary per page."""
import json, sys, collections, numpy as np
from scipy import ndimage
import linemodel as M
D = M.D
TOL = 1  # px either side of the modelled line: the line's ragged edge (99.7% of bare columns within it)

def kind_of(cls, cat):
    if cat == "accidental":
        return "flat" if "Flat" in cls else "accidental (other)"
    if cat == "notehead": return "head"
    if cat == "rest": return "rest"
    if cat == "clef": return "clef"
    if cat == "flag": return "flag"
    if cat in ("dynamic", "time_sig_digit"): return "letters/digits"
    if cls in ("slur", "tie"): return "slur/tie"
    if cls == "beam": return "beam"
    if cls in ("augmentationDot",) or cat == "ornament": return "dot/ornament"
    return None

PRIO = ["flat", "accidental (other)", "head", "rest", "clef", "flag", "letters/digits", "dot/ornament", "slur/tie", "beam"]

class Marks:
    def __init__(self, plate, p, sp):
        m = json.load(open(D + f"marks_{plate}_{p}.json"))
        self.boxes = []
        for g, (cls, cat, bb, sc) in m["boxes"].items():
            k = kind_of(cls, cat)
            if k: self.boxes.append((k, bb, g))
        self.arcs = m["arcs"]; self.bands = m["bands"]; self.sp = sp
        self.arcpts = [np.array(a["points"], float) for a in self.arcs]
        self.beams = {}
        for b in m["beams"]:
            self.beams[(b["stroke"])] = b
    def kind_at(self, x0, y0, x1, y1, pad=2):
        hits = set(); gl = []
        for k, bb, g in self.boxes:
            if bb[0] - pad <= x1 and x0 <= bb[2] + pad and bb[1] - pad <= y1 and y0 <= bb[3] + pad:
                hits.add(k); gl.append((k, g))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for pts in self.arcpts:
            if len(pts) >= 2:
                # distance to polyline segments
                a, b = pts[:-1], pts[1:]
                ab = b - a; L2 = (ab ** 2).sum(1); L2[L2 == 0] = 1
                t = np.clip(((cx - a[:, 0]) * ab[:, 0] + (cy - a[:, 1]) * ab[:, 1]) / L2, 0, 1)
                d = np.hypot(a[:, 0] + t * ab[:, 0] - cx, a[:, 1] + t * ab[:, 1] - cy).min()
                if d <= 0.5 * self.sp: hits.add("slur/tie"); break
        for bd in self.bands:
            bb = bd["bbox"]
            if bb[0] <= x1 and x0 <= bb[2] and bb[1] - pad <= y1 and y0 <= bb[3] + pad and bb[2] - bb[0] >= 1.0 * self.sp:
                hits.add("beam"); break
        for k in PRIO:
            if k in hits: return k, [g for kk, g in gl if kk == k]
        return "other (unboxed)", []

def run(plate, p):
    raw, er, ca, geo, mods = M.page_models(plate, p)
    sp = geo["sp"]; H, W = raw.shape
    marks = Marks(plate, p, sp)
    core = np.zeros_like(raw); tolb = np.zeros_like(raw); region = np.zeros_like(raw)
    interp = np.zeros_like(raw)  # band rows where the path is interpolated > 1 sp from a bare column
    for (si, a, b) in geo["bands"]:
        if si not in mods: continue
        ls = mods[si]
        if any(m is None for m in ls): continue
        x0, x1 = ls[0]["x0"], ls[0]["x1"]
        region[a:b, x0:x1] = True
        for m in ls:
            for i in range(x1 - x0):
                t, bt = int(round(m["top"][i])), int(round(m["bot"][i]))
                core[t:bt + 1, x0 + i] = True
                tolb[t - TOL:bt + TOL + 1, x0 + i] = True
                if m["near"][i] > sp: interp[t:bt + 1, x0 + i] = True
    erased = raw & ~er & region
    lost = erased & ~tolb
    kept_line = er & core & region
    # ---- LOST components
    lab, n = ndimage.label(lost, structure=np.ones((3, 3), bool))
    objs = ndimage.find_objects(lab)
    min_area = 0.02 * sp * sp; min_depth = max(2, int(round(0.1 * sp)))
    L = collections.Counter(); Lpx = collections.Counter(); Lglyph = collections.defaultdict(set); Lrec = []
    for j, sl in enumerate(objs, 1):
        if sl is None: continue
        mask = lab[sl] == j
        area = int(mask.sum())
        if area < min_area: continue
        y0, y1, x0, x1 = sl[0].start, sl[0].stop - 1, sl[1].start, sl[1].stop - 1
        # depth beyond the line band: rows of the component outside tolb at each column, max
        depth = int(mask.sum(axis=0).max())
        if depth < min_depth: continue
        k, gl = marks.kind_at(x0, y0, x1, y1)
        L[k] += 1; Lpx[k] += area
        for g in gl: Lglyph[k].add(g)
        # does the remaining canvas still hold ink beside it (mark survives in part)?
        Lrec.append(dict(kind=k, bbox=[int(x0), int(y0), int(x1), int(y1)], area=area, depth=depth, glyphs=gl[:3]))
    # shared rows: line-band erased px in columns where the erased run reaches beyond the band (the mark's overlap with the line, taken too)
    shared_px = -1
    # ---- FUSED: kept line rows, grouped by horizontal segments along each line
    F = collections.Counter(); Fpx = collections.Counter(); Fsub = collections.Counter(); Frec = []
    for (si, a, b) in geo["bands"]:
        if si not in mods or any(m is None for m in mods[si]): continue
        for li, m in enumerate(mods[si]):
            x0 = m["x0"]; Wd = m["x1"] - x0
            kept = np.zeros(Wd, bool); above = np.zeros(Wd, int); below = np.zeros(Wd, int)
            for i in range(Wd):
                t, bt = int(round(m["top"][i])), int(round(m["bot"][i]))
                x = x0 + i
                if er[t:bt + 1, x].any():
                    kept[i] = True
                    # raw ink contiguous above/below the band
                    u = t - 1
                    while u >= 0 and raw[u, x]: u -= 1
                    d = bt + 1
                    while d < H and raw[d, x]: d += 1
                    above[i] = t - 1 - u; below[i] = d - bt - 1
            lab1, n1 = ndimage.label(kept)
            for j, sl in enumerate(ndimage.find_objects(lab1), 1):
                s = sl[0]; w = s.stop - s.start
                xa, xb = x0 + s.start, x0 + s.stop - 1
                t = int(round(m["top"][s.start])); bt = int(round(m["bot"][s.stop - 1]))
                A_ = np.median(above[s]); B_ = np.median(below[s])
                if (w <= 1.0 * sp and A_ + B_ >= 1.5 * sp):
                    kind = "stem/barline crossing (narrow)"
                elif w <= 0.45 * sp:
                    kind, _ = marks.kind_at(xa, t - 2, xb, bt + 2, pad=1)
                    kind = "narrow: " + kind
                else:
                    kind, _ = marks.kind_at(xa, t - 2, xb, bt + 2, pad=1)
                    if kind == "other (unboxed)": kind = "other wide (unboxed)"
                A = np.median(above[s]); B = np.median(below[s])
                if A > 1 and B > 1: side = "line inside the mark (ink both sides)"
                elif A > 1 or B > 1: side = "line at the mark's edge (one side)"
                else: side = "no ink beyond the line (line alone kept)"
                F[kind] += 1; Fpx[kind] += int(kept[s].sum()) * (bt - t + 1); Fsub[(kind, side)] += 1
                if w > 0.45 * sp:
                    Frec.append(dict(x=[int(xa), int(xb)], y=[t, bt], line=li, staff=si, w=int(w), A=float(A), B=float(B), side=side,
                                     interp=bool(np.mean(m["near"][s] > sp) > 0.5), kind=kind))
    res = dict(plate=plate, page=p, sp=sp, erased_px=int(erased.sum()), lost_px=int(lost.sum()), shared_px=shared_px,
               kept_line_px=int(kept_line.sum()), core_px=int((raw & core & region).sum()), interp_core_share=float((interp & core).sum() / max(1, core.sum())),
               lost=dict(L), lost_px_by=dict(Lpx), lost_glyphs={k: len(v) for k, v in Lglyph.items()},
               fused=dict(F), fused_sub={f"{k} | {s}": v for (k, s), v in Fsub.items()})
    json.dump(dict(res=res, lost=Lrec, fused_beams=Frec, lost_glyphs={k: sorted(v) for k, v in Lglyph.items()}), open(D + f"study_{plate}_{p}.json", "w"))
    return res

if __name__ == "__main__":
    plate = sys.argv[1]
    for p in map(int, sys.argv[2].split(",")):
        r = run(plate, p)
        print(json.dumps(r, indent=1))
