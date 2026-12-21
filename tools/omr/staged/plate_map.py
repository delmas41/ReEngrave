"""ROADMAP 2.606 (step 3 groundwork): a PLACE MAP between two scans of the SAME engraving.

The Beethoven 5 plate moves from the pocket Litolff printing (imslp984073) to the full-size one (imslp575951; Sean
2026-12-20). Both are one engraving, page for page (full-size pdf page N = pocket pdf page N+1). Everything Sean has given
us on this work is tied to PLACES on the pocket pages, in the pixels of the pipeline's own page render
(`preprocessing.render_page(pdf, page, dpi=600)`: binarized and DESKEWED -- the deskew turns each page by its own angle
in 0.25-degree steps, so the two renders of one page can differ by a rotation as well as a scale).

What this does: carries a PLACE from one render to the other. It never carries a pipeline id (page/system/cell index,
box id): those exist on the full-size plate only after it is gathered, and a carried place is matched to the new plate's
own bars BY WHERE IT IS (CLAUDE.md §5: twins; a cell index restarts per system).

How the map is fitted, from the ink (CLAUDE.md §4 "boxes identify; the ink is read", §5 "measure against the staff
locally"): the pipeline's own CV staff and barline detection only says WHERE to look; at each place the staff line's own
ink gives its height (a local centroid every staff space along the line) and each barline's own ink, inside each staff,
gives its x. Staves are paired by order within their system (the structure must agree on both pages or the pair is
refused); barlines are paired by nearest place after a first scale-and-shift. Then per SYSTEM an affine map
(x' from the barlines, y' from the staff lines, each in x, y and a gentle bow along the system) absorbs scale, shift, the deskew turn and
the paper's own stretch. The residual -- after mapping, how far each pocket line sample lands from the full-size line's own
ink, and each barline from its barline -- is stored with the map; a map whose residual is over the limit REFUSES to map.

Not a stage: files no row, names no quantity, decides nothing (`reach.NOT_A_STAGE`). The fit is pure on measured anchors
(fast-tier testable); only `anchors_from_pdf` and the CLI render pages.

CLI::

    python3 -m tools.omr.staged.plate_map build      # render both plates, fit every pair, write data/plate-maps/..., print the table
    python3 -m tools.omr.staged.plate_map table      # print the residual table of the saved maps
    python3 -m tools.omr.staged.plate_map build --pairs 4:4   # a deliberately wrong pair: the control that must refuse
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

REPO = Path(__file__).resolve().parents[3]
MAP_DIR = REPO / "data" / "plate-maps"

#: The refusal limit, in staff spaces of the TARGET page, set before the first fit was seen: a carried place must land
#: within a quarter of a staff space of the ink it names (half the distance from a line to the next space, so a carried
#: pitch place can never change step), and nothing anywhere may be off by half a space.
LIMIT_P95_SP = 0.25
LIMIT_WORST_SP = 0.5

#: The one pair this map was built for (ROADMAP 2.606).
POCKET = "imslp984073"
FULL = "imslp575951"
LITOLFF_DIR = "library/editions/beethoven/symphony-5-op67"
PDFS = {
    POCKET: "beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
    FULL: "beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf",
}
#: First movement: pocket pdf pages 1-16 = full-size pdf pages 0-15 (each pair checked by structure and residual).
FIRST_MOVEMENT_PAIRS = tuple((p, p - 1) for p in range(1, 17))


class MapRefused(ValueError):
    """The pair's map is over the residual limit, or the two pages' structure differs: no place is carried."""


# ───────────────────────────── measuring the ink ─────────────────────────────


def staff_space(line_ys: Sequence[float]) -> float:
    ys = sorted(line_ys)
    return float(np.median(np.diff(ys))) if len(ys) > 1 else float("nan")


def local_line_y(binary: np.ndarray, x: float, y_guess: float, sp: float) -> Optional[float]:
    """The height of ONE staff line at x, from its own ink: the ink-weighted centre of the thin dark run nearest the
    guess, in a strip one staff space wide. None where something thicker than a line sits on it (a head, a beam)."""
    h, w = binary.shape
    hw = max(2, int(round(sp * 0.5)))
    x0, x1 = int(round(x)) - hw, int(round(x)) + hw + 1
    y0, y1 = int(round(y_guess - 0.45 * sp)), int(round(y_guess + 0.45 * sp)) + 1
    if x0 < 0 or y0 < 0 or x1 > w or y1 > h:
        return None
    ink = (binary[y0:y1, x0:x1] < 128).mean(axis=1)
    on = ink >= 0.6
    if not on.any():
        return None
    runs, start = [], None
    for i, v in enumerate(list(on) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            runs.append((start, i))
            start = None
    gi = y_guess - y0
    s, e = min(runs, key=lambda r: abs((r[0] + r[1] - 1) / 2 - gi))
    if (e - s) > max(3.0, 0.3 * sp):
        return None
    lo, hi = max(0, s - 1), min(len(ink), e + 1)
    wts = ink[lo:hi]
    return float(y0 + (np.arange(lo, hi) * wts).sum() / wts.sum())


def local_barline_x(binary: np.ndarray, x_guess: float, y_top: float, y_bottom: float, sp: float) -> Optional[float]:
    """The x of a barline INSIDE one staff, from its own ink: the ink-weighted centre of the nearest run of columns
    that are ink over (nearly) the whole height between the staff's top and bottom lines. None if no such column."""
    h, w = binary.shape
    x0, x1 = int(round(x_guess - sp)), int(round(x_guess + sp)) + 1
    y0, y1 = int(round(y_top + 0.15 * sp)), int(round(y_bottom - 0.15 * sp)) + 1
    if x0 < 0 or y0 < 0 or x1 > w or y1 > h or y1 <= y0:
        return None
    col = (binary[y0:y1, x0:x1] < 128).mean(axis=0)
    on = col >= 0.9
    if not on.any():
        return None
    runs, start = [], None
    for i, v in enumerate(list(on) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            runs.append((start, i))
            start = None
    gi = x_guess - x0
    s, e = min(runs, key=lambda r: abs((r[0] + r[1] - 1) / 2 - gi))
    if (e - s) > 0.7 * sp:
        return None
    lo, hi = max(0, s - 1), min(len(col), e + 1)
    wts = col[lo:hi]
    return float(x0 + (np.arange(lo, hi) * wts).sum() / wts.sum())


def _comb_offset(binary: np.ndarray, line_ys: Sequence[float], x: float, sp: float) -> float:
    """Where the five lines really are at x: the shift (within 1.2 spaces of the detector's page-wide heights) at
    which five rows a staff space apart are all ink across a strip four spaces wide. A ledger line is too short to
    fill the strip, so it cannot pull the comb one line off."""
    h, w = binary.shape
    hw = int(round(2 * sp))
    x0, x1 = max(0, int(x) - hw), min(w, int(x) + hw + 1)
    rng = int(round(1.2 * sp))
    y0, y1 = max(0, int(min(line_ys)) - rng - 2), min(h, int(max(line_ys)) + rng + 3)
    prof = (binary[y0:y1, x0:x1] < 128).mean(axis=1)
    best, best_off = -1.0, 0.0
    for off in range(-rng, rng + 1):
        sc = 0.0
        for ly in line_ys:
            i = int(round(ly)) + off - y0
            if 1 <= i < len(prof) - 1:
                sc += float(prof[i - 1:i + 2].max())
        if sc > best + 1e-9 or (abs(sc - best) <= 1e-9 and abs(off) < abs(best_off)):
            best, best_off = sc, float(off)
    return best_off


def _track_staff(binary: np.ndarray, line_ys: Sequence[float], x_start: float, x_end: float,
                 sp: float) -> List[List[Tuple[float, float]]]:
    """The five lines followed ALONG the staff, every staff space, from the middle outwards: a scanned staff tilts and
    bows (a 0.25-degree deskew step is ~0.4 sp across a pocket page), so each sample is looked for where the staff's
    five lines were last seen (the median drift of the five), never at one staff-wide height."""
    xs = list(np.arange(x_start + sp, x_end - sp + 1e-6, sp))
    if not xs:
        return [[] for _ in line_ys]
    mid = len(xs) // 2
    drift0 = _comb_offset(binary, line_ys, xs[mid], sp)
    got: Dict[int, List[Optional[float]]] = {}
    for order in (range(mid, len(xs)), range(mid - 1, -1, -1)):
        drift = drift0
        for i in order:
            ys = [local_line_y(binary, xs[i], ly + drift, sp) for ly in line_ys]
            got[i] = ys
            d = [y - ly for y, ly in zip(ys, line_ys) if y is not None]
            if len(d) >= 3:
                drift = float(np.median(d))
            # a sample that disagrees with the other lines' drift by more than a quarter space is something else
            got[i] = [y if (y is not None and abs((y - ly) - drift) <= 0.25 * sp) else None
                      for y, ly in zip(ys, line_ys)]
    out = []
    for li in range(len(line_ys)):
        pts = [(float(xs[i]), got[i][li]) for i in range(len(xs)) if got[i][li] is not None]
        # a line is smooth: a sample off its neighbours' median by more than 0.15 space is a tie or slur lying on it
        keep = []
        for j, (x, y) in enumerate(pts):
            nb = [q[1] for q in pts[max(0, j - 3):j + 4] if q is not (x, y)]
            if len(nb) < 3 or abs(y - float(np.median(nb))) <= 0.15 * sp:
                keep.append((round(x, 2), round(y, 3)))
        out.append(keep)
    return out


def measure_anchors(binary: np.ndarray, staves: Sequence[dict], barlines: Sequence[dict]) -> dict:
    """The surest ink on a page, measured locally: for each staff, each of its five lines sampled every staff space
    (x, y) from the line's own ink; for each barline the detector named, its x inside each staff of its system.

    `staves`: [{"system", "line_ys", "x_start", "x_end"}] (where to look: the pipeline's staff detection);
    `barlines`: [{"system", "x"}] (where to look: the pipeline's barline detection)."""
    out_staves = []
    for k, st in enumerate(staves):
        sp = staff_space(st["line_ys"])
        lines = _track_staff(binary, st["line_ys"], st["x_start"], st["x_end"], sp)
        out_staves.append({"k": k, "system": int(st["system"]), "line_ys": [float(v) for v in st["line_ys"]],
                           "x_start": float(st["x_start"]), "x_end": float(st["x_end"]), "sp": sp, "lines": lines})
    bars = []
    for b in barlines:
        one = []
        for st in out_staves:
            if st["system"] != int(b["system"]):
                continue
            # the staff's own top and bottom lines at this x (it tilts), from the tracked samples
            top = _interp_line(st["lines"][0], b["x"], 6 * st["sp"])
            bot = _interp_line(st["lines"][-1], b["x"], 6 * st["sp"])
            if top is None or bot is None:
                top, bot = st["line_ys"][0], st["line_ys"][-1]
            x = local_barline_x(binary, b["x"], top, bot, st["sp"])
            if x is not None:
                one.append({"staff": st["k"], "x": round(x, 3), "y": round((top + bot) / 2, 2), "sp": st["sp"]})
        # a barline is ONE straight stroke down its system: a staff whose nearest full-height column is off that
        # stroke (a stem beside the barline) is not a barline anchor. Needs three staves to say where the stroke is.
        if len(one) >= 3:
            ys = np.array([r["y"] for r in one])
            xv = np.array([r["x"] for r in one])
            for _ in range(2):
                c = np.polyfit(ys, xv, 1) if np.ptp(ys) > 0 else np.array([0.0, float(np.median(xv))])
                off = np.abs(xv - np.polyval(c, ys))
                ok = off <= 0.3 * np.array([r["sp"] for r in one])
                if ok.sum() >= 3:
                    ys, xv, one = ys[ok], xv[ok], [r for r, k in zip(one, ok) if k]
            bars += [{"staff": r["staff"], "x": r["x"], "y": r["y"]} for r in one]
    # one barline per staff per place (two detector barlines can name one stroke)
    seen, uniq = set(), []
    for b in sorted(bars, key=lambda r: (r["staff"], r["x"])):
        key = (b["staff"], round(b["x"] / 2))
        if key in seen:
            continue
        seen.add(key)
        uniq.append(b)
    return {"staves": out_staves, "barlines": uniq}


# ───────────────────────────── fitting the map ─────────────────────────────


def _systems(anchors: dict) -> List[List[int]]:
    by: Dict[int, List[int]] = {}
    for st in anchors["staves"]:
        by.setdefault(st["system"], []).append(st["k"])
    return [sorted(v, key=lambda k: anchors["staves"][k]["line_ys"][0]) for _, v in sorted(by.items())]


def _structure(anchors: dict) -> List[int]:
    return [len(s) for s in _systems(anchors)]


def _interp_line(pts: Sequence[Tuple[float, float]], x: float, max_gap: float) -> Optional[float]:
    """The target line's measured height at x, from its two nearest samples either side (never across a gap wider
    than `max_gap`: where a head or beam sits on the line there is no measurement, and none is invented)."""
    if not pts:
        return None
    xs = np.fromiter((p[0] for p in pts), float)
    i = int(np.searchsorted(xs, x))
    if i == 0 or i == len(xs):
        j = 0 if i == 0 else len(xs) - 1
        return pts[j][1] if abs(xs[j] - x) <= max_gap / 2 else None
    xa, ya = pts[i - 1]
    xb, yb = pts[i]
    if xb - xa > max_gap:
        return None
    return ya + (yb - ya) * (x - xa) / (xb - xa)


#: The per-system map's terms: x, y, 1, and a gentle bow along the system (x*x, x*y), in thousands of pixels so the
#: fit is well conditioned. Measured need (2.606): with x, y, 1 alone the barline residual on pocket page 2 ran
#: smoothly from -0.3 sp at the left of the system to +0.18 sp in its middle and back -- the paper stretches unevenly
#: across a page, and a straight-line map cannot follow it.
_K = 1000.0


def _feat(x: float, y: float) -> List[float]:
    return [x, y, 1.0, x * x / _K, x * y / _K]


@dataclass
class SystemMap:
    system: int                  # index among the SOURCE page's systems, top to bottom
    src_band: Tuple[float, float]  # source y range this map answers for
    dst_band: Tuple[float, float]  # the same band on the target page (for the inverse)
    ax: Tuple[float, ...]        # x' = ax . (x, y, 1, x*x/K, x*y/K)
    ay: Tuple[float, ...]        # y' = ay . (x, y, 1, x*x/K, x*y/K)

    def fwd(self, x: float, y: float) -> Tuple[float, float]:
        f = _feat(x, y)
        ax = list(self.ax) + [0.0] * (5 - len(self.ax))
        ay = list(self.ay) + [0.0] * (5 - len(self.ay))
        return float(np.dot(ax, f)), float(np.dot(ay, f))

    def inv(self, xp: float, yp: float) -> Tuple[float, float]:
        """Newton's method from the straight-line inverse; the bow terms are small, so it converges in a few steps."""
        m = np.array([[self.ax[0], self.ax[1]], [self.ay[0], self.ay[1]]])
        x, y = np.linalg.solve(m, np.array([xp - self.ax[2], yp - self.ay[2]]))
        for _ in range(20):
            fx, fy = self.fwd(x, y)
            e = np.array([fx - xp, fy - yp])
            if np.abs(e).max() < 1e-6:
                break
            h = 1e-3
            j = np.array([[(self.fwd(x + h, y)[0] - fx) / h, (self.fwd(x, y + h)[0] - fx) / h],
                          [(self.fwd(x + h, y)[1] - fy) / h, (self.fwd(x, y + h)[1] - fy) / h]])
            dx, dy = np.linalg.solve(j, e)
            x, y = x - dx, y - dy
        return float(x), float(y)

    def to_json(self) -> dict:
        return {"system": self.system, "src_band": list(self.src_band), "dst_band": list(self.dst_band),
                "terms": "x, y, 1, x*x/1000, x*y/1000", "x_map": list(self.ax), "y_map": list(self.ay)}

    @classmethod
    def from_json(cls, d: dict) -> "SystemMap":
        return cls(d["system"], tuple(d["src_band"]), tuple(d["dst_band"]), tuple(d["x_map"]), tuple(d["y_map"]))


def _lstsq(rows: List[List[float]], rhs: List[float]) -> Tuple[float, ...]:
    sol, *_ = np.linalg.lstsq(np.array(rows, float), np.array(rhs, float), rcond=None)
    return tuple(float(v) for v in sol)


def _bands(anchors: dict, systems: List[List[int]]) -> List[Tuple[float, float]]:
    """Each system answers for the page from halfway to the system above to halfway to the system below."""
    tops = [anchors["staves"][s[0]]["line_ys"][0] for s in systems]
    bots = [anchors["staves"][s[-1]]["line_ys"][-1] for s in systems]
    bands = []
    for i in range(len(systems)):
        lo = -1e9 if i == 0 else (bots[i - 1] + tops[i]) / 2
        hi = 1e9 if i == len(systems) - 1 else (bots[i] + tops[i + 1]) / 2
        bands.append((lo, hi))
    return bands


def fit_pair(src: dict, dst: dict) -> dict:
    """Fit the per-system map from `src` anchors onto `dst` anchors and measure its residual. Returns the map record
    (JSON-ready); `record["ok"]` is False -- with `record["refused"]` saying why -- where the structure differs or the
    residual is over the limit."""
    s_sys, d_sys = _systems(src), _systems(dst)
    rec: dict = {"structure": {"src": _structure(src), "dst": _structure(dst)},
                 "limit_sp": {"p95": LIMIT_P95_SP, "worst": LIMIT_WORST_SP}}
    if _structure(src) != _structure(dst) or not s_sys:
        rec.update(ok=False, refused=f"structure differs: staves per system {_structure(src)} vs {_structure(dst)}",
                   systems=[], residual=None)
        return rec
    pair = {sk: dk for ss, ds in zip(s_sys, d_sys) for sk, dk in zip(ss, ds)}
    # 1. one scale-and-shift for the page, from the paired staff lines (detector heights: only to start the pairing)
    sy = [y for sk in pair for y in src["staves"][sk]["line_ys"]]
    dy = [y for sk, dk in pair.items() for y in dst["staves"][dk]["line_ys"]]
    scale, ty = np.polyfit(sy, dy, 1)
    tx = float(np.median([dst["staves"][dk]["x_start"] - scale * src["staves"][sk]["x_start"] for sk, dk in pair.items()]
                         + [dst["staves"][dk]["x_end"] - scale * src["staves"][sk]["x_end"] for sk, dk in pair.items()]))
    rec["page_scale_shift"] = {"scale": float(scale), "tx": tx, "ty": float(ty)}
    s_bands, d_bands = _bands(src, s_sys), _bands(dst, d_sys)
    maps: List[SystemMap] = []
    resid_lines_sp: List[float] = []
    resid_bars_sp: List[float] = []
    per_system = []
    for si, ss in enumerate(s_sys):
        m = SystemMap(si, s_bands[si], d_bands[si], (float(scale), 0.0, tx, 0.0, 0.0), (0.0, float(scale), float(ty), 0.0, 0.0))
        bar_pairs: List[Tuple[float, float, float]] = []
        line_pairs: List[Tuple[float, float, float]] = []
        for it in range(3):
            tol = (1.5, 0.6, 0.35)[it]
            bar_pairs, line_pairs = [], []
            for sk in ss:
                dk = pair[sk]
                dsp = dst["staves"][dk]["sp"]
                dbars = [b for b in dst["barlines"] if b["staff"] == dk]
                for b in (b for b in src["barlines"] if b["staff"] == sk):
                    xp, _ = m.fwd(b["x"], b["y"])
                    near = min(dbars, key=lambda r: abs(r["x"] - xp), default=None)
                    if near is not None and abs(near["x"] - xp) <= tol * dsp:
                        bar_pairs.append((b["x"], b["y"], near["x"]))
                for li, pts in enumerate(src["staves"][sk]["lines"]):
                    dpts = dst["staves"][dk]["lines"][li]
                    for x, y in pts:
                        xp, yp = m.fwd(x, y)
                        yd = _interp_line(dpts, xp, 2.5 * dsp)
                        if yd is not None and abs(yd - yp) <= tol * dsp:
                            line_pairs.append((x, y, yd))
            if len({round(b[0]) for b in bar_pairs}) < 2 or len(line_pairs) < 10:
                break
            # the bow terms only once the straight map has paired the anchors, and only where barlines spread enough
            bow = it > 0 and len({round(b[0] / 50) for b in bar_pairs}) >= 4
            nf = 5 if bow else 3
            m = SystemMap(si, s_bands[si], d_bands[si],
                          _lstsq([_feat(x, y)[:nf] for x, y, _ in bar_pairs], [xd for _, _, xd in bar_pairs]),
                          _lstsq([_feat(x, y)[:nf] for x, y, _ in line_pairs], [yd for _, _, yd in line_pairs]))
        dsp_sys = float(np.median([dst["staves"][pair[sk]]["sp"] for sk in ss]))
        # the residual, against EVERY sample the target page measured (not only the ones kept by the last fit)
        rl, rb = [], []
        for sk in ss:
            dk = pair[sk]
            dsp = dst["staves"][dk]["sp"]
            dbars = [b for b in dst["barlines"] if b["staff"] == dk]
            for b in (b for b in src["barlines"] if b["staff"] == sk):
                xp, _ = m.fwd(b["x"], b["y"])
                near = min(dbars, key=lambda r: abs(r["x"] - xp), default=None)
                if near is not None and abs(near["x"] - xp) <= 1.5 * dsp:   # a barline with no partner is not a residual
                    rb.append(abs(near["x"] - xp) / dsp)
            for li, pts in enumerate(src["staves"][sk]["lines"]):
                for x, y in pts:
                    xp, yp = m.fwd(x, y)
                    yd = _interp_line(dst["staves"][dk]["lines"][li], xp, 2.5 * dsp)
                    if yd is not None:
                        rl.append(abs(yd - yp) / dsp)
        resid_lines_sp += rl
        resid_bars_sp += rb
        per_system.append({"system": si, "n_line_samples": len(rl), "n_barline_points": len(rb),
                           "n_barlines_fitted": len(bar_pairs), "dst_sp_px": dsp_sys,
                           "lines": _stats(rl, dsp_sys), "barlines": _stats(rb, dsp_sys)})
        maps.append(m)
    allr = resid_lines_sp + resid_bars_sp
    summ = {"lines": _stats(resid_lines_sp), "barlines": _stats(resid_bars_sp), "all": _stats(allr)}
    rec.update(systems=[m.to_json() for m in maps], per_system=per_system, residual=summ)
    why = []
    if not allr:
        why.append("no anchor pairs")
    else:
        if summ["all"]["p95_sp"] > LIMIT_P95_SP:
            why.append(f"95th percentile residual {summ['all']['p95_sp']:.3f} sp > {LIMIT_P95_SP}")
        if summ["all"]["worst_sp"] > LIMIT_WORST_SP:
            why.append(f"worst residual {summ['all']['worst_sp']:.3f} sp > {LIMIT_WORST_SP}")
        unpaired = [s["system"] for s in per_system if s["n_barlines_fitted"] < 2]
        if unpaired:
            why.append(f"systems {unpaired}: fewer than two barlines paired")
    rec["ok"] = not why
    rec["refused"] = "; ".join(why) or None
    return rec


def _stats(v_sp: Sequence[float], sp_px: Optional[float] = None) -> dict:
    if not v_sp:
        return {"n": 0, "median_sp": None, "p95_sp": None, "worst_sp": None}
    a = np.asarray(v_sp, float)
    d = {"n": int(a.size), "median_sp": round(float(np.median(a)), 4), "p95_sp": round(float(np.percentile(a, 95)), 4),
         "worst_sp": round(float(a.max()), 4)}
    if sp_px:
        d.update(median_px=round(d["median_sp"] * sp_px, 2), p95_px=round(d["p95_sp"] * sp_px, 2),
                 worst_px=round(d["worst_sp"] * sp_px, 2))
    return d


# ───────────────────────────── using a saved map ─────────────────────────────


class PlateMap:
    """One page pair's saved map. `map_point`/`map_box` carry a place from the source page to the target page,
    `inverse_point`/`inverse_box` carry it back. A refused map raises `MapRefused` on every call."""

    def __init__(self, rec: dict):
        self.rec = rec
        self.systems = [SystemMap.from_json(s) for s in rec.get("systems", [])]

    @classmethod
    def load(cls, src_page: int, src: str = POCKET, dst: str = FULL, map_dir: Path = MAP_DIR) -> "PlateMap":
        p = map_dir / f"{src}-to-{dst}" / f"p{src_page}.json"
        return cls(json.loads(p.read_text()))

    @property
    def dst_page(self) -> int:
        return int(self.rec["dst_page"])

    def _check(self) -> None:
        if not self.rec.get("ok"):
            raise MapRefused(f"{self.rec.get('src')} p{self.rec.get('src_page')} -> {self.rec.get('dst')} "
                             f"p{self.rec.get('dst_page')}: {self.rec.get('refused')}")

    def _sys_for(self, y: float, inverse: bool = False) -> SystemMap:
        for m in self.systems:
            lo, hi = m.dst_band if inverse else m.src_band
            if lo <= y < hi:
                return m
        return self.systems[-1]

    def map_point(self, x: float, y: float) -> Tuple[int, float, float]:
        self._check()
        xp, yp = self._sys_for(y).fwd(x, y)
        return self.dst_page, xp, yp

    def inverse_point(self, xp: float, yp: float) -> Tuple[int, float, float]:
        self._check()
        x, y = self._sys_for(yp, inverse=True).inv(xp, yp)
        return int(self.rec["src_page"]), x, y

    def map_box(self, box: Sequence[float]) -> Tuple[int, List[float]]:
        """(x0, y0, x1, y1) on the source page -> the target page's box holding its four mapped corners. A box that
        spans two systems' bands is mapped by the system of its centre (a box is one place)."""
        self._check()
        x0, y0, x1, y1 = box
        m = self._sys_for((y0 + y1) / 2)
        pts = [m.fwd(x, y) for x in (x0, x1) for y in (y0, y1)]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return self.dst_page, [min(xs), min(ys), max(xs), max(ys)]

    def inverse_box(self, box: Sequence[float]) -> Tuple[int, List[float]]:
        self._check()
        x0, y0, x1, y1 = box
        m = self._sys_for((y0 + y1) / 2, inverse=True)
        pts = [m.inv(x, y) for x in (x0, x1) for y in (y0, y1)]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return int(self.rec["src_page"]), [min(xs), min(ys), max(xs), max(ys)]


def map_point(src_page: int, x: float, y: float, **kw) -> Tuple[int, float, float]:
    """Pocket (page, x, y) -> full-size (page, x, y), in the pipeline's 600-dpi render pixels."""
    return PlateMap.load(src_page, **kw).map_point(x, y)


def map_box(src_page: int, box: Sequence[float], **kw) -> Tuple[int, List[float]]:
    """Pocket (page, box) -> full-size (page, box)."""
    return PlateMap.load(src_page, **kw).map_box(box)


def inverse_point(src_page: int, xp: float, yp: float, **kw) -> Tuple[int, float, float]:
    """Full-size place on the page paired with pocket page `src_page` -> pocket (page, x, y)."""
    return PlateMap.load(src_page, **kw).inverse_point(xp, yp)


def inverse_box(src_page: int, box: Sequence[float], **kw) -> Tuple[int, List[float]]:
    return PlateMap.load(src_page, **kw).inverse_box(box)


# ───────────────────────────── building from the PDFs (not fast tier) ─────────────────────────────


def anchors_from_pdf(pdf: Path, page: int, dpi: int = 600) -> Tuple[dict, np.ndarray]:
    """Render with the PIPELINE's own page render and staff/barline CV (no model), then measure the ink locally."""
    from ..preprocessing import render_page
    from ..staff_detector import detect_staves
    from ..measure_extractor import detect_barlines

    img = render_page(str(pdf), page, dpi=dpi)
    pws = detect_staves(img)
    pws.staged_page_wide = True
    detect_barlines(pws)
    staves = [{"system": s.system_index, "line_ys": list(s.line_ys), "x_start": s.x_start, "x_end": s.x_end}
              for s in pws.staves]
    bars = [{"system": b.system_index, "x": b.x} for b in pws.barlines]
    a = measure_anchors(img.binary, staves, bars)
    a.update(shape=list(img.binary.shape), skew_deg=float(img.skew_correction_deg))
    return a, img.binary


def build(pairs: Sequence[Tuple[int, int]] = FIRST_MOVEMENT_PAIRS, out_dir: Path = MAP_DIR, save: bool = True,
          anchors_dir: Optional[Path] = None, reuse_anchors: bool = False) -> List[dict]:
    lib = REPO / LITOLFF_DIR
    if not lib.exists():
        lib = Path("/Users/seanjohnson/Desktop/ReEngrave") / LITOLFF_DIR
    recs = []
    cache: Dict[Tuple[str, int], dict] = {}

    def anc(ed: str, p: int) -> dict:
        if (ed, p) not in cache and reuse_anchors and anchors_dir and (anchors_dir / f"{ed}-{p}.json").exists():
            cache[(ed, p)] = json.loads((anchors_dir / f"{ed}-{p}.json").read_text())
        if (ed, p) not in cache:
            cache[(ed, p)] = anchors_from_pdf(lib / PDFS[ed], p)[0]
            if anchors_dir:
                anchors_dir.mkdir(parents=True, exist_ok=True)
                (anchors_dir / f"{ed}-{p}.json").write_text(json.dumps(cache[(ed, p)]))
        return cache[(ed, p)]

    for sp_, dp_ in pairs:
        a, b = anc(POCKET, sp_), anc(FULL, dp_)
        rec = fit_pair(a, b)
        rec = {"_what": "ROADMAP 2.606 place map between two scans of one engraving, in the pipeline's 600-dpi "
                        "render pixels (preprocessing.render_page). GENERATED by `python3 -m tools.omr.staged.plate_map "
                        "build`; never edit.",
               "src": POCKET, "src_page": sp_, "dst": FULL, "dst_page": dp_,
               "src_shape": a["shape"], "dst_shape": b["shape"], "src_skew_deg": a["skew_deg"],
               "dst_skew_deg": b["skew_deg"], **rec}
        recs.append(rec)
        if save and (sp_, dp_) in FIRST_MOVEMENT_PAIRS:
            d = out_dir / f"{POCKET}-to-{FULL}"
            d.mkdir(parents=True, exist_ok=True)
            (d / f"p{sp_}.json").write_text(json.dumps(rec, indent=1) + "\n")
    return recs


def table(recs: Sequence[dict]) -> str:
    out = ["pocket full  scale   systems  line med/p95/worst sp   barline med/p95/worst sp  n_lines n_bars  verdict"]
    for r in recs:
        res = r.get("residual") or {}
        L, B = res.get("lines") or {}, res.get("barlines") or {}
        f = lambda d: ("%.3f/%.3f/%.3f" % (d["median_sp"], d["p95_sp"], d["worst_sp"])) if d.get("n") else "-"
        sc = (r.get("page_scale_shift") or {}).get("scale")
        out.append(f"{r['src_page']:>6} {r['dst_page']:>4}  {sc if sc is None else round(sc, 4)!s:>6}  "
                   f"{len(r.get('systems', [])):>7}  {f(L):>22}  {f(B):>24}  {L.get('n', 0):>7} {B.get('n', 0):>6}  "
                   + ("ok" if r.get("ok") else "REFUSED: " + str(r.get("refused"))))
    return "\n".join(out)


def main(argv: Optional[Sequence[str]] = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="python3 -m tools.omr.staged.plate_map", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="render both plates, fit, save the maps, print the table")
    b.add_argument("--pairs", default="", help="pocket:full,... (default: the first movement, pocket 1-16 = full 0-15); "
                                               "pairs outside the first movement are fitted and printed, never saved")
    b.add_argument("--anchors-dir", type=Path, default=None, help="also save each page's measured anchors here")
    b.add_argument("--reuse-anchors", action="store_true", help="read anchors saved in --anchors-dir instead of rendering")
    sub.add_parser("table", help="print the residual table of the saved maps")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        pairs = [tuple(int(v) for v in s.split(":")) for s in a.pairs.split(",") if s] or list(FIRST_MOVEMENT_PAIRS)
        print(table(build(pairs, anchors_dir=a.anchors_dir, reuse_anchors=a.reuse_anchors)))
    else:
        d = MAP_DIR / f"{POCKET}-to-{FULL}"
        recs = [json.loads(p.read_text()) for p in sorted(d.glob("p*.json"), key=lambda p: int(p.stem[1:]))]
        print(table(recs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
