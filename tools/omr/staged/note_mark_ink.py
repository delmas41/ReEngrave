"""ROADMAP 2.719 -- A STACCATO (DOT OR WEDGE), AN ACCENT AND A TRILL READ FROM THEIR OWN INK, ON THE WHOLE PAGE.
STAGED GATHER (this module) + ADJUDICATE (`note_mark_binding`, `adjudicators/note_mark_binding`) + EXPORT (`export._place_note_marks`).
Switch `OMR_NOTE_MARKS_BY_INK`, default ON (deny-list). Measurements: benchmarks/marks-by-ink-2719-2026-12/FINDINGS.md.

THE CAUSE. These marks were read only where the detector drew a box. Of the 128 staccatos, 36 accents and 7 trills Sean's truth pages hold and the file
lacked, most had plain ink and no box, or a box whose owner was guessed from the box. A box only says where to look; here nothing starts from one.

THE RULE, as a musician would say it (the WORDING IS OURS, not Sean's; his own words are below):
  * a staccato is a small dot or wedge of its own, the size this page prints its dots, just over or under a note;
  * an accent is two thin straight strokes that open about a space on the left and run together to one point on the right, paper between them;
  * a trill is the printed letters "tr" over a note, sometimes with a wavy line after them.
Sean: "Stacato and accents need to be attached to a specific note. It doesn't matter what pitch they are or how many heads are on the stem."
(2026-12-22); an accent is only ever for one note, above or below, and a wedge longer than one note is a hairpin; "a dot can not fully or mostly
overlap a flag but it can touch it" (2026-10-09); a staccato may touch a staff line (2026-11-26).

ITS NEVERS (each one is a function or a line below, each with a test on the pixels of a real judged case): never the end of a slur; never a fermata's
dot; never a full stop, the dot of an i or a piece of a letter; never the swelling of a staff line; never the dot beside a note (that lengthens it);
never one of a row of strokes; never the end of a stem that goes through a tremolo slash; never anything inside a clef or a time signature; an accent never over a notehead, never a hairpin, never with a level
stroke; a trill never on a notehead.

SUREST FIRST. The marks are filed and their ink claimed in the order `SUREST`: a clean dot or wedge standing alone, a clean accent, a plain "tr", then the
marks that touch a staff line or their own note, then the doubtful ones. A later mark never takes a stroke an earlier one holds.
NOTHING DROPPED. Everything that looked like one of these marks and was refused is filed too, with the reason (`standing="REFUSED"`), and so is every
detector box of these kinds this reader found no mark in (`no_such_mark_in_its_ink`): the box is not read, it is accounted for.

WHERE EACH VALUE IS READ. Kind, size, place, point: the mark's own ink (page raster, staff lines lifted). The noteheads: their own ink
(`Q.HEAD_INK.trimmed`). Stems: walked in the ink here. Clefs, time signatures, words, dynamics: the ink their claims hold (`Q.CLAIMED_AREA`). Slurs: the
page arc reader's ink (`Q.PAGE_ARC`). A head whose own ink another mark runs into keeps its box, cut to its ink, and says so (`how="box"`).
"""
from __future__ import annotations

import collections
import os
import re
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from . import note_mark_binding as NB

DERIVED_CHECK = False
ENV = "OMR_NOTE_MARKS_BY_INK"

STACCATO, WEDGE, ACCENT, TRILL = "staccato", "staccatissimo", "accent", "trill"
OWNER, SOURCE = "note_mark", "note_marks"
#: the order the marks are filed and claim their ink in
SUREST = ("clean_dot_or_wedge", "clean_accent", "printed_tr", "accent_under_a_staff_line", "dot_or_wedge_on_a_staff_line", "dot_touching_its_note", "doubtful")

#: the detector classes this reader stands in place of (switch ON: their boxes are read by nobody). Tenuto and marcato are not read here and keep their path.
BOX_KINDS: Dict[str, str] = {"articStaccatoAbove": STACCATO, "articStaccatoBelow": STACCATO, "articStaccatissimoAbove": WEDGE,
                             "articStaccatissimoBelow": WEDGE, "articAccentAbove": ACCENT, "articAccentBelow": ACCENT,
                             "ornamentTrill": TRILL}

#: darker than this is ink (the page's grey raster)
INK_GREY = 150


def enabled() -> bool:
    """`OMR_NOTE_MARKS_BY_INK` (ROADMAP 2.719), default ON: off only for 0, false, no or off."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def reads_class(name: Any) -> bool:
    """True with the switch ON for a detector class this reader replaces: its box readers do not speak (no old reader beside the new one)."""
    return enabled() and str(name) in BOX_KINDS


#: a test may name one never here to prove its control can fail (never set in a run)
_DISABLED: set = set()


# ═════════════════════════════════════════════ the page: its ink, and its ink with the staff lines lifted ═════════════════════════════════════════════

class Page:
    """The page as this reader sees it: `bw` all ink, `nl` ink with bare staff-line runs lifted, `line` the rows a staff line holds, `sp` the page's staff
    space, `T` its line thickness, `rows` each staff line's own row followed along the page, `lab`/`sta` the separate pieces of `nl`."""

    def __init__(self, gray: np.ndarray, staves: Dict[Any, Sequence[float]]):
        import cv2
        self.bw = (gray < INK_GREY).astype(np.uint8)
        self.sp = float(np.median([(v[-1] - v[0]) / 4 for v in staves.values()]))
        self.rows = follow_lines(self.bw, staves, self.sp)
        self.T = lift_lines(self.bw, self.rows, self.sp)[2]
        self.nl, self.line, _ = lift_lines(self.bw, self.rows, self.sp, self.T)
        _n, self.lab, self.sta, _c = cv2.connectedComponentsWithStats(self.nl, connectivity=8)
        self.arcs: List[Dict[str, Any]] = []
        self.areas: List[Dict[str, Any]] = []
        self.ev: List[Dict[str, Any]] = []
        self.pieces: List[Dict[str, Any]] = []


def follow_lines(bw: np.ndarray, staves: Dict[Any, Sequence[float]], sp: float) -> Dict[Any, Tuple[np.ndarray, np.ndarray]]:
    """Each staff line's own row, read in the ink window by window along the page."""
    H, W = bw.shape
    out = {}
    w = int(4 * sp)
    for k, ln in staves.items():
        for i, L in enumerate(ln):
            y0, y1 = int(L - .45 * sp), int(L + .45 * sp)
            if y0 < 0 or y1 >= H:
                continue
            xs, ys = [], []
            for x in range(0, W, w):
                pr = bw[y0:y1, x:x + w].mean(1)
                if pr.max() < .35:
                    continue
                xs.append(x + w / 2)
                ys.append(y0 + int(np.argmax(np.convolve(pr, np.ones(3) / 3, "same"))))
            if xs:
                out[(k, i)] = (np.array(xs), np.array(ys))
    return out


def lift_lines(bw: np.ndarray, rows: Dict[Any, Any], sp: float, T: Optional[float] = None) -> Tuple[np.ndarray, np.ndarray, float]:
    """The page with every bare run of a staff line taken out (a stroke crossing the line is thicker than the line there and stays), the rows the lines
    hold, and the lines' thickness (`T` None: only measure it)."""
    H, W = bw.shape
    out, th, M = bw.copy(), [], np.zeros_like(bw)
    w, far = int(4 * sp), int(sp * .6)
    for xs_, ys_ in rows.values():
        for xc, r in zip(xs_, ys_):
            r = int(r)
            x = int(xc - w / 2)
            xx = np.arange(x, min(W, x + w))
            xx = xx[bw[r, xx] > 0]
            if len(xx) < 5:
                continue
            up, dn = np.zeros(len(xx), int), np.zeros(len(xx), int)
            alive = np.ones(len(xx), bool)
            for k in range(1, far):
                if r - k < 0:
                    break
                alive &= bw[r - k, xx] > 0
                up += alive
            alive = np.ones(len(xx), bool)
            for k in range(1, far):
                if r + k >= H:
                    break
                alive &= bw[r + k, xx] > 0
                dn += alive
            t = up + dn + 1
            th.append(np.median(t))
            if T is None:
                continue
            thin = t <= max(T * 1.5, T + 2)
            for X, u, d in zip(xx[thin], up[thin], dn[thin]):
                out[r - u:r + d + 1, X] = 0
            hw = int(round(T / 2)) + 1
            M[max(0, r - hw):r + hw + 1, x:x + w] = 1
    return out, M, float(np.median(th)) if th else 0.0


# ═════════════════════════════════════════════ the notes, as GATHER knows them ═════════════════════════════════════════════

def head_columns(P: Page, heads: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The read noteheads that stand in one column on one stem (or touch), each column with its stems walked in the ink. `heads`: `{box, members, how}`."""
    nl, sp = P.nl, P.sp
    H: List[Dict[str, Any]] = []
    for h in sorted(heads, key=lambda t: (t["box"][1], t["box"][0])):
        b = h["box"]
        if b[2] - b[0] < .95 * sp:
            continue
        twin = next((c for c in H if NB.overlap(b, c["box"]) > .35       # one head read twice; two heads of a chord a third apart stand further apart than this
                     and abs(b[1] + b[3] - c["box"][1] - c["box"][3]) < sp), None)
        if twin is not None:
            twin["members"] = list(twin["members"]) + [m for m in h["members"] if m not in twin["members"]]
            continue
        H.append(dict(h, members=list(h["members"])))
    ev, used = [], set()
    for i, h in enumerate(H):
        if i in used:
            continue
        g = [h]
        used.add(i)
        b = h["box"]
        for j in range(i + 1, len(H)):
            c, last = H[j]["box"], g[-1]["box"]
            if j in used or abs((c[0] + c[2] - b[0] - b[2]) / 2) > 1.3 * sp or c[1] - last[3] > 4 * sp:
                continue
            y0, y1 = int(last[3]), int(c[1])
            for x in list(range(int(c[0]) - 3, int(c[0]) + 6)) + list(range(int(c[2]) - 6, int(c[2]) + 4)):
                if y1 <= y0 + 2 or (0 <= x < nl.shape[1] and nl[y0:y1, x].mean() > .95):
                    g.append(H[j])
                    used.add(j)
                    break
        ev.append(NB.column(g, dict(up=None, dn=None)))
    for e in ev:
        e["up"], e["dn"] = walk_stem(nl, e, sp, True), walk_stem(nl, e, sp, False)
    return ev


def walk_stem(nl: np.ndarray, e: Dict[str, Any], sp: float, up: bool) -> Optional[Tuple[float, int, int]]:
    """The stem that leaves this column on this side, walked in the ink: (length past the head in spaces, its x, the row it ends on)."""
    H_, W = nl.shape
    best = None
    x0, x1, T, B = e["x0"], e["x1"], e["T"], e["B"]
    xs = list(range(int(x0) - 3, int(x0) + 7)) + list(range(int(x1) - 7, int(x1) + 4))
    if x1 - x0 > 1.9 * sp:
        xs += list(range(int(e["X"]) - 4, int(e["X"]) + 5))
    for x in xs:
        if not 0 <= x < W:
            continue
        y = int(T if up else B)
        y += int(.35 * sp) if up else -int(.35 * sp)
        gap, s, last = 0, (-1 if up else 1), y
        while 0 < y < H_ - 1 and gap <= int(.3 * sp):
            if nl[y, x]:
                last, gap = y, 0
            else:
                gap += 1
            y += s
        L = ((T - last) if up else (last - B)) / sp
        if L > 1.0 and (best is None or L > best[0]):
            best = (float(L), int(x), int(last))
    return best


# ═════════════════════════════════════════════ staccatos: small pieces of ink of their own ═════════════════════════════════════════════

def small_pieces(P: Page) -> List[Dict[str, Any]]:
    """Every separate small piece of ink on the page (staff lines lifted), measured. Sizes in staff spaces."""
    sp, out = P.sp, []
    for i in range(1, len(P.sta)):
        x, y, w, h, a = map(int, P.sta[i])
        if w < .18 * sp or h < .18 * sp or w > .95 * sp or h > 1.25 * sp or a < .03 * sp * sp:
            continue
        out.append(measure_piece(P.lab[y:y + h, x:x + w] == i, x, y, P, i))
    return out


def measure_piece(m: np.ndarray, x: int, y: int, P: Page, i: int) -> Dict[str, Any]:
    import cv2
    sp = P.sp
    h, w = m.shape
    a = int(m.sum())
    yy, xx = np.nonzero(m)
    n3 = max(2, h // 3)
    wt, wb = m[:n3].sum(1).mean(), m[-n3:].sum(1).mean()
    ea, eb = (cv2.fitEllipse(np.stack([xx, yy], 1).astype(np.float32))[1]) if a >= 6 and h > 2 and w > 2 else (w, h)
    # does it stand clear of everything, the staff lines too?
    Y0, Y1, X0, X1 = max(0, y - 2), y + h + 2, max(0, x - 2), x + w + 2
    rim = P.bw[Y0:Y1, X0:X1].copy()
    k = np.zeros_like(rim)
    k[y - Y0:y - Y0 + h, x - X0:x - X0 + w] = m
    k = cv2.dilate(k, np.ones((3, 3), np.uint8))
    rim[k > 0] = 0
    ring = cv2.dilate(k, np.ones((3, 3), np.uint8)) > 0
    ring &= k == 0
    return dict(b=(x, y, x + w, y + h), w=w / sp, h=h / sp, fill=a / (w * h), cx=float(xx.mean() + x), cy=float(yy.mean() + y),
                ell=float(eb / max(ea, .1)), wt=float(wt / sp), wb=float(wb / sp), touch=float(P.bw[Y0:Y1, X0:X1][ring].mean()) if ring.any() else 0.0,
                online=float(P.line[y:y + h, x:x + w][m].mean()), lab=int(i), kind=None, point=None, row=None)


def dot_size(pieces: Sequence[Dict[str, Any]]) -> float:
    """The size THIS page prints its dots: the middle size of its clean, round, separate pieces (0.42 of a space where it has fewer than five)."""
    q = [p for p in pieces if .28 <= p["h"] <= .6 and .8 <= p["w"] / p["h"] <= 1.25 and p["fill"] >= .7 and p["touch"] == 0]
    return float(np.median([(p["w"] + p["h"]) / 2 for p in q])) if len(q) >= 5 else .42


#: a separate piece on this much staff line has part of its outline hidden by the line
ON_LINE = .12


def piece_kind(q: Dict[str, Any], D: float) -> Optional[str]:
    """A round dot, a wedge (one end a point: about a third narrower than the other), or neither. Sets `point` ("up"/"dn": where the wedge's point looks)."""
    w, h, on = q["w"], q["h"], q["online"] > ON_LINE
    tp = q["wt"] / max(q["wb"], .04)
    tp = max(tp, 1 / tp) if tp else 9
    q["taper"], q["point"] = float(tp), None
    side = "dn" if q["wt"] > q["wb"] else "up"
    if on:
        need = 1.3 if h >= .72 else 1.36 if h >= .58 else 9
    else:
        need = 1.3 if h >= .72 or h >= 1.2 * w else 1.65
    if .30 <= w <= .75 and .50 <= h <= 1.15 and q["fill"] >= .5 and h >= 1.0 * w and tp >= need:
        q["point"] = side
        return WEDGE
    if .2 <= w < .3 and .5 <= h <= 1.0 and q["fill"] >= .6 and tp >= 1.65 and not on:
        q["point"] = side
        return WEDGE
    rw, rh = w / D, h / D
    if .24 <= w and .24 <= h and rw <= 1.5 and rh <= 1.5 and .62 <= w / h <= 1.6 and q["fill"] >= .55:
        return STACCATO
    if .24 <= w and rw <= 1.5 and .62 <= rh <= 2.1 and q["fill"] >= .55 and on:
        return STACCATO
    return None


def mark_rows(Q_: Sequence[Dict[str, Any]], sp: float) -> None:
    """Four or more marks of one size in an even row at one height are named a row (`row`: the strokes of one repeated note)."""
    for q in Q_:
        q["row"] = None
    for q in sorted(Q_, key=lambda t: t["cx"]):
        if q["row"]:
            continue
        r = [q]
        while True:
            z0 = r[-1]
            n = [z for z in Q_ if z["row"] is None and .55 * sp < z["cx"] - z0["cx"] < 2.2 * sp
                 and min(abs(z["b"][1] - z0["b"][1]), abs(z["b"][3] - z0["b"][3])) < .15 * sp and abs(z["cy"] - z0["cy"]) < .3 * sp
                 and abs(z["h"] - q["h"]) < .35 and abs(z["w"] - q["w"]) < .25]
            if len(r) > 1:
                s0 = min(b_["cx"] - a_["cx"] for a_, b_ in zip(r, r[1:]))
                n = [z for z in n if min(abs((z["cx"] - z0["cx"]) - m * s0) for m in (1, 2, 3)) < .25 * sp]
            if not n:
                break
            r.append(min(n, key=lambda z: z["cx"]))
        if len(r) >= 4:
            for z in r:
                z["row"] = (r[0]["cx"], r[-1]["cx"], len(r))


# ─────────────────────────────── what a small piece of ink is instead (the nevers) ───────────────────────────────

_DOTTED = "ijäöüùúìíèéàòJ"
R_CLEF, R_FERMATA, R_SLUR, R_LINE = "inside_a_clef_or_time_signature", "dot_of_a_fermata", "end_of_a_slur", "swelling_of_a_line"
R_STOP, R_I, R_LETTER = "full_stop", "dot_of_an_i", "part_of_a_letter"
R_ONE, R_AUG = "one_piece_with_other_ink", "beside_a_notehead"
R_STEM = "end_of_a_stem_through_a_slash"


def line_at(P: Page, q: Dict[str, Any]) -> Optional[int]:
    """The row of the staff line that crosses or touches the piece at its own x."""
    y0, y1, best = q["b"][1], q["b"][3], None
    for xs, ys in P.rows.values():
        j = int(np.argmin(np.abs(xs - q["cx"])))
        r = ys[j]
        if abs(xs[j] - q["cx"]) > 5 * P.sp:
            continue
        if y0 - P.T / 2 - 3 <= r <= y1 + P.T / 2 + 3 and (best is None or abs(r - q["cy"]) < abs(best - q["cy"])):
            best = int(r)
    return best


def _beside_on_the_line(P: Page, q: Dict[str, Any], r: int, f: Dict[str, Any]) -> None:
    """On a staff line: does the ink beside the piece swell out of the line too (a slur running into the line), how far does the piece stand out of it, and
    is there a flat piece of other ink beside it just off the line (the rest of the slur the line was lifted out of)?"""
    import cv2
    sp, T, bw, lab = P.sp, P.T, P.bw, P.lab
    W = bw.shape[1]
    x0, y0, x1, y1 = q["b"]
    w, far, e = int(.4 * sp), int(.8 * sp), []
    top = max(0, r - far)
    m0 = r - top
    for xs in (range(x0 - 2 - w, x0 - 2), range(x1 + 3, x1 + 3 + w)):
        t = []
        for x in xs:
            if not 0 <= x < W:
                t.append(0)
                continue
            c = bw[top:r + far, x]
            k = [z for z in range(m0 - 2, m0 + 3) if 0 <= z < len(c) and c[z]]
            if not k:
                t.append(0)
                continue
            u = v = k[0]
            while u > 0 and c[u - 1]:
                u -= 1
            while v < len(c) - 1 and c[v + 1]:
                v += 1
            t.append(1 if .06 < (v - u + 1 - T) / sp <= .6 else 0)
        e.append(float(np.mean(t)))
    f["swell"] = max(e)
    f["stands_out"] = (max(0, (r - T / 2) - y0) + max(0, y1 - (r + T / 2))) / sp
    hw = T / 2 + 2
    ya, yb, xa, xb = max(0, int(r - .5 * sp)), int(r + .5 * sp), max(0, x0 - int(.32 * sp)), x1 + int(.32 * sp)
    z = bw[ya:yb, xa:xb].copy()
    z[lab[ya:yb, xa:xb] == q["lab"]] = 0
    z[max(0, int(r - hw) - ya):int(r + hw) - ya + 1] = 0
    z[:, x0 - xa - 1:x1 - xa + 1] = 0
    for c in P.ev:
        for b in c["bs"]:
            if b[0] < xb and b[2] > xa and b[1] < yb and b[3] > ya:
                z[max(0, int(b[1] - .12 * sp) - ya):max(0, int(b[3] + .12 * sp) - ya), max(0, int(b[0] - .12 * sp) - xa):max(0, int(b[2] + .12 * sp) - xa)] = 0
    n9, _l, s9, _ = cv2.connectedComponentsWithStats(z.astype(np.uint8), connectivity=8)
    f["rest_of_a_slur"] = sum(s9[i][4] for i in range(1, n9) if s9[i][2] >= s9[i][3]) / sp / sp


def _arch_over(P: Page, q: Dict[str, Any]) -> float:
    """How much of an arch stands over the piece (or, under a note, under it): a fermata's bow, seen along rays from the piece's middle."""
    sp, nl, lab = P.sp, P.nl, P.lab
    H, W = nl.shape
    rr = np.arange(int(.45 * sp), int(2.2 * sp))
    out = 0.0
    for s in ((-1,) if q["over"] else (-1, 1)):
        hit, who, thick = [], [], []
        for ang in range(12, 169, 6):
            c, sn = np.cos(np.radians(ang)), np.sin(np.radians(ang))
            X, Y = (q["cx"] + c * rr).astype(int), (q["cy"] + s * sn * rr).astype(int)
            ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
            v = nl[Y[ok], X[ok]]
            z = np.nonzero(v)[0]
            hit.append(rr[z[0]] / sp if len(z) else None)
            if len(z):
                who.append(int(lab[Y[ok][z[0]], X[ok][z[0]]]))
                e0 = np.nonzero(v[z[0]:] == 0)[0]
                thick.append(e0[0] / sp if len(e0) else 9)
        h = [v for v in hit if v and v >= .55]
        step = [abs(a - b) for a, b in zip(hit, hit[1:]) if a and b and a >= .55 and b >= .55]
        if len(h) >= .75 * len(hit) and max(h) <= 2.2 and .55 <= min(h) <= 1.15 and np.mean([v < .22 for v in step]) >= .8 \
                and max(h) - min(h) <= 1.0 and np.median(thick) <= .5 and sum(sorted(np.unique(who, return_counts=True)[1])[-2:]) >= .8 * len(who):
            out = max(out, len(h) / len(hit))
    return out


def text_at(P: Page, x: float, y: float) -> Optional[str]:
    """The text of a word or dynamic already read at this place, by the ink of its letters."""
    for a in P.areas:
        b = a["box"]
        if a["kind"] in ("word", "dynamic") and a.get("text") and b[0] - 3 < x < b[2] + 3 and b[1] < y < b[3]:
            return str(a["text"])
    return None


def _no_letter_with_a_dot(P: Page, q: Dict[str, Any]) -> bool:
    """Every claim of letters this piece stands in reads as nothing at all, or as "a 2": it names no letter with a dot, a knob or a full stop."""
    return all(not a.get("text") or re.fullmatch(r"a ?\d", str(a["text"]).strip()) for a in P.areas
               if a["kind"] in ("word", "dynamic") and a["box"][0] - 3 < q["cx"] < a["box"][2] + 3 and a["box"][1] - 3 < q["cy"] < a["box"][3] + 3)


#: ink this near (staff spaces, one to three pixels of a 600 dpi scan) all but touches
LETTER_TOUCH = .1


def letter_gap(P: Page, q: Dict[str, Any]) -> float:
    """How far (spaces) the piece stands from the ink of a word or dynamic that reads as letters; 9.0 where there is none near."""
    x0, y0, x1, y1 = q["b"]
    best = 9.0
    for a in P.areas:
        b = a["box"]
        if a["kind"] not in ("word", "dynamic") or not a.get("text") or max(b[0] - x1, x0 - b[2], b[1] - y1, y0 - b[3]) > .5 * P.sp:
            continue
        for t in a.get("ink") or [b]:
            best = min(best, max(t[0] - x1, x0 - t[2], t[1] - y1, y0 - t[3], 0) / P.sp)
    return float(best)


def inside_claimed(P: Page, q: Dict[str, Any]) -> Optional[str]:
    """What earlier reader's ink the piece stands inside: "clef" (or time signature), "word", "dynamic"; None."""
    sp = P.sp
    for a in P.areas:
        b, n = a["box"], a["kind"]
        if b[0] < q["cx"] < b[2] and b[1] < q["cy"] < b[3]:
            if a.get("ink") and n != "clef" and not any(t[0] - 2 <= q["cx"] <= t[2] + 2 and t[1] - 2 <= q["cy"] <= t[3] + 2 for t in a["ink"]):
                continue                                # between the letters or past the last one: none of the word's own ink is here
            return n
        if n == "word" and b[2] <= q["cx"] < b[2] + .5 * sp and b[3] - .6 * sp < q["cy"] < b[3] + .2 * sp and b[2] - b[0] > 2 * sp:
            return "word"
    return None


def _letters_under(P: Page, q: Dict[str, Any], f: Dict[str, Any]) -> None:
    """A line of letters under the piece, one on each side of it, or one narrow upright with a letter after it: the dot of an i (`f["i"]`)."""
    sp, lab, sta = P.sp, P.lab, P.sta
    x0, y0, x1, y1 = q["b"]
    f["i"] = 0
    hb = [b for e in P.ev for b in e["bs"] if abs(b[0] - x0) < 3 * sp and abs(b[1] - y0) < 3 * sp]

    def letters(xa: int, xb: int, ya: int, yb: int) -> List[Tuple[int, int, int, int]]:
        o = []
        for l in np.unique(lab[max(0, ya):yb, max(0, xa):xb]):
            if not l or l == q["lab"]:
                continue
            X, Y, w, h, a = map(int, sta[l])
            if .6 <= h / sp <= 2.3 and .25 <= w / sp <= 3.2 and Y > y0 - .05 * sp and a / (w * h) < .75 \
                    and not any(X < b[2] and X + w > b[0] and Y < b[3] and Y + h > b[1] for b in hb):
                o.append((X, Y, w, h))
        return o
    cx = int(q["cx"])
    u = letters(cx - int(.3 * sp), cx + int(.3 * sp) + 1, y1 + 1, y1 + int(.55 * sp))
    if not (u or q["w"] < .5):
        return
    ya, yb = y1 + int(.15 * sp), y1 + int(1.3 * sp)
    left, right = letters(cx - int(1.2 * sp), cx - int(.3 * sp), ya, yb), letters(cx + int(.3 * sp), cx + int(1.2 * sp), ya, yb)
    feet = [l_[1] + l_[3] for l_ in left + right + u if l_[3] < 1.5 * sp]
    near = [l_ for l_ in left + right if l_[1] - y1 < .2 * sp]
    n = len({l_ for l_ in left + right + u})
    txt = text_at(P, cx, y1 + .5 * sp)              # a word already read there says itself whether it has a dotted letter
    if txt is not None and not any(c in _DOTTED for c in txt):
        left = right = u = []
    pair = any(c is not q and abs(c["cy"] - q["cy"]) < .35 * sp and .3 * sp < abs(c["cx"] - q["cx"]) < 1.3 * sp and c["h"] < .8 and c["w"] < .7 for c in P.pieces)
    if (pair or txt is not None or not (q["zone"] == "head" and q["dx"] < .2)) and n >= 2 and left and right and near and feet and max(feet) - min(feet) < .35 * sp:
        f["i"] = 1
    elif right and any(l_[2] <= .72 * sp and l_[3] < 1.5 * sp and l_[1] - y1 < .3 * sp for l_ in u):
        f["i"] = 1


def stem_runs_on(P: Page, q: Dict[str, Any]) -> bool:
    """A round bit touching other ink, and past that ink a stem in the same line: the end of a stem that goes through a tremolo slash. Past the head a real
    dot touches there is paper (Litolff p12: four half notes with a slash; every touching dot Sean has judged has paper there)."""
    sp, x = P.sp, int(round(q["cx"]))
    k = int(1.3 * sp)
    y0, y1 = int(q["b"][1]), int(q["b"][3])
    for rows in (range(y1, min(P.bw.shape[0], y1 + 4 * int(sp))), range(y0 - 1, max(-1, y0 - 4 * int(sp)), -1)):
        w = []                                          # how wide the ink is on this mark's own upright line, row by row, staff lines lifted
        for y in rows:
            a = P.nl[y, max(0, x - k):x + k + 1] > 0
            c = min(k, x)
            near = [i for i in (c, c - 1, c + 1) if 0 <= i < len(a) and a[i]]
            if not near:
                w.append(0.0)
                continue
            i = j = near[0]
            while i > 0 and a[i - 1]:
                i -= 1
            while j < len(a) - 1 and a[j + 1]:
                j += 1
            w.append((j - i + 1) / sp)
        first = next((i for i, v in enumerate(w) if v > .8), None)
        if first is None or first > .8 * sp:
            continue
        past = next((i for i in range(first, len(w)) if w[i] <= .5), None)
        if past is None or past - first > 2 * sp:
            continue
        run = w[past:past + int(1.2 * sp)]
        if len(run) >= int(1.1 * sp) and sum(0 < v <= .5 for v in run) >= .7 * len(run):
            return True
    return False


def look_around(P: Page, q: Dict[str, Any]) -> Dict[str, Any]:
    """Everything the nevers ask about one small piece, read from the ink around it."""
    import cv2
    sp, nl, lab, sta = P.sp, P.nl, P.lab, P.sta
    x0, y0, x1, y1 = q["b"]
    f: Dict[str, Any] = {}
    m = lab[y0:y1, x0:x1] == q["lab"]
    n = max(2, (y1 - y0) // 3)

    def mid(a: np.ndarray) -> float:
        return float(np.nonzero(a)[1].mean()) if a.any() else (x1 - x0) / 2
    f["slant"] = abs(mid(m[:n]) - mid(m[-n:])) / sp
    R = int(.3 * sp)                                   # other ink on each side of it, at its own height
    a = max(0, x0 - R)
    s = (lab[y0:y1, a:x1 + R] > 0) & (lab[y0:y1, a:x1 + R] != q["lab"])
    f["sides"] = (float(s[:, :x0 - a].sum() / (y1 - y0) / R), float(s[:, x1 - a:].sum() / (y1 - y0) / R))
    f.update(swell=0.0, stands_out=9.0, rest_of_a_slur=0.0)
    r = line_at(P, q)
    if r is not None:
        _beside_on_the_line(P, q, r, f)
    f["arch"] = _arch_over(P, q)
    # a letter or digit just before it with its foot level with it, and none after it: a full stop
    f["stop"] = 0
    for l in np.unique(lab[max(0, y0 - int(.2 * sp)):y1, max(0, x0 - int(.8 * sp)):x0 - 1]):
        if l and l != q["lab"]:
            _X, Y, w, h, _a = sta[l]
            if .6 <= h / sp <= 2.4 and .3 <= w / sp <= 2.2 and abs(Y + h - y1) < .28 * sp and Y < y0 - .3 * sp:
                f["stop"] = 1
    if f["stop"]:
        for l in np.unique(lab[max(0, y0 - int(1.1 * sp)):y1, x1 + 1:x1 + int(.55 * sp)]):
            if l and .6 <= sta[l][3] / sp <= 2.4 and .25 <= sta[l][2] / sp <= 2.2 and abs(sta[l][1] + sta[l][3] - y1) > .28 * sp:
                f["stop"] = 0
    _letters_under(P, q, f)
    if q.get("part"):
        f["solid"] = 1.0
    else:
        big = cv2.resize(m.astype(np.uint8), None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
        ct, _ = cv2.findContours(big, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        f["solid"] = float(m.sum() * 16 / max(1, cv2.contourArea(cv2.convexHull(np.vstack(ct)))))
    # inside the outline of one letter-sized piece: a broken-off bit of it
    f["inside"] = 0
    g = int(.4 * sp)
    for l in np.unique(lab[max(0, y0 - g):y1 + g, max(0, x0 - g):x1 + g]):
        if l and l != q["lab"]:
            X, Y, w, h, a_ = sta[l]
            if .6 <= h / sp <= 2.4 and .35 <= w / sp <= 1.6 and a_ / (w * h) < .62 and x0 >= X - .2 * sp and x1 <= X + w + .2 * sp \
                    and y0 >= Y - .12 * sp and y1 <= Y + h + .12 * sp:
                f["inside"] = 1
    # beside a head, to its right and level with it: an augmentation dot's place
    f["aug"] = 9.0
    for e in P.ev:
        for b in e["bs"]:
            g_ = (x0 - b[2]) / sp
            if -.1 <= g_ <= 1.3 and b[1] - .55 * sp <= q["cy"] <= b[3] + .55 * sp:
                f["aug"] = min(f["aug"], float(g_))
    f["stem_runs_on"] = bool(q.get("part")) and stem_runs_on(P, q)
    f["claimed"], f["above"] = inside_claimed(P, q), 0
    f["spells_no_dot"] = bool(f["claimed"] in ("word", "dynamic") and _no_letter_with_a_dot(P, q))
    f["letter_gap"] = letter_gap(P, q)
    f["dot_sized"] = abs(q["w"] - P.dot) <= .12 and q["h"] <= P.dot + .12
    if f["claimed"]:                                    # over the letters of a word that has no dotted letter: not the word's
        w_ = text_at(P, q["cx"], y1 + .5 * sp)
        tops = [sta[l][1] for l in np.unique(lab[y0:y1 + int(.6 * sp), max(0, x0 - int(.1 * sp)):x1 + int(.1 * sp)])
                if l and l != q["lab"] and .6 <= sta[l][3] / sp <= 2.4 and .25 <= sta[l][2] / sp <= 3.2]
        f["above"] = int(bool(w_) and not any(c in _DOTTED for c in w_) and bool(tops) and y1 <= min(tops))
    ym = slice(int(q["cy"] - .12 * sp), int(q["cy"] + .12 * sp) + 1)     # how far to the next ink on each side at its own height
    L, Rr = nl[ym, max(0, x0 - int(.8 * sp)):x0 - 1].any(0)[::-1], nl[ym, x1 + 1:x1 + int(.8 * sp)].any(0)
    f["near"] = min((float(np.nonzero(v)[0][0] / sp) if v.any() else 9.0) for v in (L, Rr))
    if not f["stop"] and q["zone"] == "tip":            # the letter before it is broken or touches something else: read its foot, not its piece
        xa, ya = max(0, x0 - int(.75 * sp)), max(0, y0 - int(.9 * sp))
        z = nl[ya:y1 + int(.6 * sp), xa:x0 - 2]
        rr = np.nonzero(z.any(1))[0]
        if len(rr) and abs(rr[-1] + ya - y1) < .28 * sp and rr[0] + ya < y0 - .3 * sp and z.any(0).mean() > .4:
            f["stop"] = 2
    return f


def why_not_a_mark(q: Dict[str, Any], f: Dict[str, Any]) -> Optional[str]:
    """What this small piece is instead of a staccato (the first never that holds), or None: it is one."""
    for name in _nevers(q, f):
        if name not in _DISABLED:
            return name
    return None


def _nevers(q: Dict[str, Any], f: Dict[str, Any]):
    on = q["online"] > ON_LINE
    wedge = q["kind"] == WEDGE and q["h"] >= .7 and f["slant"] <= .06
    if q.get("row"):                                    # a row of strokes is judged as a row (the caller), not one by one
        return
    if f["claimed"] == "clef":
        yield R_CLEF
    if f["arch"] > 0:
        yield R_FERMATA
    if q.get("part"):
        if f["stem_runs_on"]:
            yield R_STEM
        if f["stop"] == 1:
            yield R_STOP
        if f["i"]:
            yield R_I
        if f["claimed"] and not f["above"]:
            yield R_LETTER
        return
    if q["ell"] > 1.3 and f["slant"] > .10:
        yield R_SLUR
    if on and not wedge:
        if f["slant"] > .10 or f["swell"] > .5 or f["rest_of_a_slur"] > .02 or (f["swell"] > .3 and f["stands_out"] < .38):
            yield R_SLUR
        if f["stands_out"] < .31:
            yield R_LINE
    if f["solid"] < .77:
        yield R_LETTER
    if f["stop"]:
        yield R_STOP
    if f["i"]:
        yield R_I
    # a claim of letters that reads as nothing, or as "a 2", names no letter this dot could be part of: a dot of the page's own size close at its note is the note's
    loose = f.get("spells_no_dot") and q["zone"] in ("head", "tip") and q["gap"] <= .45 and q["dx"] <= .3 and f["dot_sized"]
    if f["claimed"] == "word" and not f["above"] and not loose:
        yield R_LETTER
    if f["claimed"] and (f["near"] < .45 or on) and not loose:
        yield R_LETTER
    # at the end of a stem, all but touching the ink of a dynamic that reads as letters: the letter's own broken-off bit (Litolff p1, the s of an "sf" under a bassoon's stem)
    if q["zone"] == "tip" and not on and f.get("letter_gap", 9.0) <= LETTER_TOUCH:
        yield R_LETTER
    if min(f["sides"]) > .07 or f["inside"]:
        yield R_LETTER
    if max(f["sides"]) > .55:
        yield R_ONE
    if f["aug"] < 1.0 and f["aug"] < q["gap"] + q["dx"] + .1 and not (q["zone"] == "head" and q["gap"] < .95 and q["dx"] < .3):
        yield R_AUG


# ─────────────────────────────── a dot that touches other ink ───────────────────────────────

def _arms(lo: np.ndarray, cx: float, cy: float, rho: float) -> Tuple[float, List[Tuple[float, float]]]:
    """The ink crossing a circle round a point: the share of the circle, and each crossing's direction and width."""
    n = 64
    a = np.arange(n) * 2 * np.pi / n
    X = np.clip((cx + rho * np.cos(a)).round().astype(int), 0, lo.shape[1] - 1)
    Y = np.clip((cy + rho * np.sin(a)).round().astype(int), 0, lo.shape[0] - 1)
    v = lo[Y, X] > 0
    if v.all():
        return 1.0, [(0.0, 1.0)]
    s = int(np.nonzero(~v)[0][0])
    d = np.diff(np.concatenate([[0], np.roll(v, -s).astype(int), [0]]))
    st, en = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
    return float(v.mean()), [(float(((u + w) / 2 + s) * 360 / n % 360), float((w - u) / n)) for u, w in zip(st, en)]


def touching_dots(P: Page, D: float) -> List[Dict[str, Any]]:
    """The ROUND PART of a bigger piece of ink on a note's head side: a dot that touches its own notehead, the end of a slur or a staff line. Never where the
    ink runs through it (that is a line, not the end of one)."""
    import cv2
    nl, sp, M, lab, sta = P.nl, P.sp, P.line, P.lab, P.sta
    ends = [z for a in P.arcs if a["width"] >= 1.5 for z in a["ends"]]
    r0, pad, out = D / 2 * sp, int(.4 * sp), []
    for e in P.ev:
        for up in (True, False):
            if e["up"] if up else e["dn"]:
                continue                                # the head side only
            hx, edge = (e["Xt"], e["T"]) if up else (e["Xb"], e["B"])
            ya, yb = (int(edge - 1.15 * sp), int(edge + .12 * sp)) if up else (int(edge - .12 * sp), int(edge + 1.15 * sp))
            xa, xb = int(hx - 1.1 * sp), int(hx + 1.1 * sp)
            if ya - pad < 0 or yb + pad >= nl.shape[0] or xa < 0 or xb >= nl.shape[1]:
                continue
            lo, ln = nl[ya - pad:yb + pad, xa:xb], M[ya - pad:yb + pad, xa:xb]
            dt = cv2.distanceTransform(np.pad(lo, 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
            k = int(.35 * sp) | 1
            ys, xs = np.nonzero((dt == cv2.dilate(dt, np.ones((k, k), np.uint8))) & (dt >= .72 * r0) & (dt <= 1.35 * r0))
            best = None
            for y, x in zip(ys, xs):
                if not pad <= y < lo.shape[0] - pad or abs(x + xa - hx) > .36 * sp:
                    continue
                r = float(dt[y, x])
                f, A = _arms(lo & (1 - ln), x, y, r * 1.42 + 1)
                if f > .42 or len(A) > 2:
                    continue
                if len(A) == 2:
                    g = abs(A[0][0] - A[1][0])
                    if min(g, 360 - g) > 120:           # ink runs through it: no end, no dot
                        continue
                X0, Y0 = x + xa, y + ya - pad
                l = lab[Y0, X0]
                X, Y, w, h, _a = map(int, sta[l])
                if any(q["lab"] == l and q.get("kind") and q.get("why") != R_SLUR for q in P.pieces) and w < .7 * sp and h < .8 * sp and f == 0:
                    continue                            # a mark of its own already
                ir = int(r)
                yy, xx = np.ogrid[-ir:ir + 1, -ir:ir + 1]
                disk = (xx * xx + yy * yy) <= r * r * .8
                m = M[Y0 - ir:Y0 + ir + 1, X0 - ir:X0 + ir + 1]
                online = float(m[disk].mean())
                hb = min(e["bs"], key=lambda b: b[1]) if up else max(e["bs"], key=lambda b: b[3])
                toward = 90 if up else 270
                own = (not A or (len(A) == 1 and abs(A[0][0] - toward) <= 32 and A[0][1] <= .30)) and X <= (hb[0] + hb[2]) / 2 <= X + w \
                    and Y <= (hb[1] + hb[3]) / 2 <= Y + h and r >= .84 * r0 and online <= .3
                arc = any(abs(z[0] - X0) < .9 * sp and abs(z[1] - Y0) < .7 * sp for z in ends)
                free = online <= ON_LINE and len(A) <= 1 and r >= .84 * r0 and (
                    (w <= sp and h <= sp and online == 0 and (not A or A[0][1] <= .16)) or (arc and w > 1.9 * sp and bool(A) and A[0][1] <= .17 and not own))
                if not (own or free):
                    continue
                sc = (f, -r)
                if best is None or sc < best[0]:
                    best = (sc, X0, Y0, r, int(l), bool(own))
            if best:
                _s, x, y, r, l, own = best
                out.append(dict(b=(int(x - r), int(y - r), int(x + r) + 1, int(y + r) + 1), w=2 * r / sp, h=2 * r / sp, fill=.8, cx=float(x), cy=float(y),
                                ell=1.0, wt=1.0, wb=1.0, touch=1.0, online=0.0, lab=l, kind=STACCATO, point=None, taper=1.0, part=True,
                                host=e if own else None, row=None))
    return out


def read_staccatos(P: Page, dot: Optional[float] = None) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], float]:
    """The page's staccatos and wedges, what looked like one and was refused, and the page's own dot size."""
    sp = P.sp
    P.pieces = small_pieces(P)
    D = P.dot = dot or dot_size(P.pieces)
    for q in P.pieces:
        q["kind"] = piece_kind(q, D)
    cand = [q for q in P.pieces if q["kind"]]
    mark_rows(cand, sp)
    found: List[Dict[str, Any]] = []
    refused: List[Dict[str, Any]] = []
    held: set = set()

    def put(q: Dict[str, Any]) -> None:
        host = q.pop("host", None)
        c = [(0, NB.place(q, host, sp) or ("head", 0, True, 0), host)] if host is not None else NB.seats(q, P.ev, sp)
        if not c:
            q["why"] = R_NO_NOTE                        # over or under no note: not a mark on a note (filed only where the detector drew a box on it)
            return
        _g, z, e = c[0]
        q.update(zone=z[0], gap=float(z[1]), over=bool(z[2]), dx=float(z[3]))
        if q.get("part") and id(e) in held:
            return                                      # the note has its dot already; this is the round of something else
        f = look_around(P, q)
        q["why"] = why_not_a_mark(q, f)
        q["around"] = f
        if q["why"]:
            refused.append(q)
            return
        held.add(id(e))
        found.append(q)
    for q in cand:
        put(q)
    for q in touching_dots(P, D):
        put(q)
    return found, refused, D


# ═════════════════════════════════════════════ accents: two straight strokes meeting at a point ═════════════════════════════════════════════
K = 12.0                                               # the working scale: this many pixels to a staff space


def _accent_masks(w: float, h: float, t: float) -> Tuple[List[np.ndarray], Tuple[int, int, int]]:
    """The accent drawn from the wording, `w` by `h` px with strokes `t` thick: each stroke, the paper between them, the paper round them, the paper past the point."""
    P = int(.45 * K) + int(t)
    W, H = int(w) + 2 * P, int(h) + 2 * P
    ax, ay = P + w, P + h / 2
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)

    def seg(x0: float, y0: float, x1: float, y1: float) -> Tuple[np.ndarray, np.ndarray, float]:
        L = np.hypot(x1 - x0, y1 - y0)
        return ((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / L, np.abs((X - x0) * (y1 - y0) - (Y - y0) * (x1 - x0)) / L, L
    ua, va, L = seg(P, P, ax, ay)
    ub, vb, _ = seg(P, P + h, ax, ay)
    c = max(.6, t * .3)
    half = h / 2 * (1 - (X - P) / w)
    off = np.abs(Y - ay)
    up, dn = (va <= c) & (ua >= 0) & (ua <= L * .93), (vb <= c) & (ub >= 0) & (ub <= L * .93)
    inn = (X >= P) & (X <= P + w * .62) & (off < half - t * .95)
    out = (X >= P) & (X <= P + w * .85) & (off > half + t * 1.25) & (off < half + t * 1.25 + .22 * K)
    nose = (X > ax + t * 1.1) & (X < ax + t * 1.1 + .25 * K) & (off < .2 * K)
    return [m.astype(np.float32) / max(1, m.sum()) for m in (up, dn, inn, out, nose)], (P, W, H)


def accent_places(P: Page) -> List[Dict[str, Any]]:
    """Where the page's ink looks like an accent: where to look, nothing more (each place is then measured)."""
    import cv2
    sp, f = P.sp, K / P.sp

    def scaled(a: np.ndarray) -> np.ndarray:
        return (cv2.resize(a.astype(np.float32), None, fx=f, fy=f, interpolation=cv2.INTER_AREA) > .42).astype(np.float32)
    B, N = cv2.dilate(scaled(P.bw), np.ones((2, 2), np.uint8)), scaled(P.nl)
    N2 = cv2.dilate(N, np.ones((2, 2), np.uint8))
    t, C = max(1.6, P.T * f), []

    def g(I: np.ndarray, m: np.ndarray) -> np.ndarray:
        return cv2.filter2D(I, -1, m, anchor=(0, 0), borderType=cv2.BORDER_CONSTANT)
    for w in (1.5, 1.75, 2.05):
        for h in (.75, .9, 1.05):
            M, (pad, _W, _H) = _accent_masks(w * K, h * K, t)
            cov = np.minimum(g(B, M[0]), g(B, M[1]))
            i, o, n = g(N, M[2]), g(N, M[3]), g(N, M[4])
            s = cov - .9 * i - .45 * o - .25 * n
            ys, xs = np.nonzero((s == cv2.dilate(s, np.ones((3, 3), np.uint8))) & (s > .62) & (cov > .8))
            if not len(ys):
                continue
            na, nb = g(N2, M[0]), g(N2, M[1])
            for y, x in zip(ys, xs):
                C.append(dict(lift=float(min(na[y, x], nb[y, x])), s=float(s[y, x]), inn=float(i[y, x]), out=float(o[y, x]), w=w, h=h,
                              b=(int((x + pad) / f), int((y + pad) / f), int((x + pad + w * K) / f), int((y + pad + h * K) / f))))
    C.sort(key=lambda c: -(c["s"] + .12 * c["w"] + .05 * c["h"]))
    keep: List[Dict[str, Any]] = []
    for c in C:
        c["cx"], c["cy"] = (c["b"][0] + c["b"][2]) / 2, (c["b"][1] + c["b"][3]) / 2
        if c["lift"] >= .45 and not any(abs(c["cx"] - q["cx"]) < .2 * sp and abs(c["cy"] - q["cy"]) < .15 * sp for q in keep):
            keep.append(c)
    return keep


def measure_strokes(P: Page, c: Dict[str, Any], again: int = 0) -> Optional[Dict[str, Any]]:
    """The two strokes read from the ink column by column: how each slants, how straight, how thick, how far apart they open, where they begin and meet. Where a
    staff line runs through a stroke the stroke is what stands out of the line; where nothing stands out it is hidden, not absent."""
    bw, M, sp = P.bw, P.line, P.sp
    x0, y0, x1, y1 = c["b"]
    H, W = bw.shape
    w, h, my = x1 - x0, y1 - y0, (y0 + y1) / 2
    pad, th = int(.22 * sp), .2 * sp
    x0e = int(x0 - .35 * sp)
    if x0e < 0 or y0 - pad - 2 < 0 or x1 + sp >= W or y1 + pad + 2 >= H:
        return None
    ya, yb = y0 - pad, y1 + pad
    up: List[Tuple[float, float, float]] = []
    dn: List[Tuple[float, float, float]] = []
    hid = [0, 0]
    for x in range(x0e, x1 + int(.1 * sp)):
        hu = h / 2 * (1 - (x - x0) / w)
        a, ml = bw[ya:yb, x], M[ya:yb, x]
        q = np.flatnonzero(np.diff(np.concatenate([[0], a, [0]])))
        r, hidden = [], []
        for s, e in zip(q[::2], q[1::2]):
            L = np.nonzero(ml[s:e])[0]
            if not len(L):
                r.append((s + ya, e + ya))
                continue
            u, v = L[0], (e - s) - L[-1] - 1
            if max(u, v) <= max(2, .08 * sp):
                hidden.append((s + ya, e + ya))
                continue
            if u >= v:
                r.append((s + ya, int(min(e, s + max(th, u))) + ya))
            if v >= u or v > .12 * sp:
                r.append((int(max(s, e - max(th, v))) + ya, e + ya))
        for n_, (ex, lst) in enumerate(((my - hu, up), (my + hu, dn))):
            z = [(abs((s + e) / 2 - ex), s, e) for s, e in r if e - s <= .42 * sp]
            m = min(z) if z else None
            if m and m[0] <= .2 * sp:
                lst.append((x, (m[1] + m[2]) / 2, m[2] - m[1]))
            elif x >= x0 and any(s - .1 * sp <= ex <= e + .1 * sp for s, e in hidden):
                hid[n_] += 1
    o: Dict[str, Dict[str, Any]] = {}
    for n, lst, hh in (("u", up, hid[0]), ("d", dn, hid[1])):
        l = np.array(lst)
        much = hh > .2 * w
        if len(l) < (.15 if much else .3) * w:
            return None
        z = l[(l[:, 0] >= x0 - .1 * sp) & (l[:, 0] <= x0 + (.95 if much else .8) * w)]
        if len(z) < (.15 if much else .25) * w:
            return None
        F = np.polyfit(z[:, 0], z[:, 1], 1)
        res = np.abs(z[:, 1] - np.polyval(F, z[:, 0]))
        g = res <= max(.06 * sp, np.percentile(res, 80))
        F = np.polyfit(z[g, 0], z[g, 1], 1)
        res = np.abs(z[:, 1] - np.polyval(F, z[:, 0]))
        o[n] = dict(sl=float(F[0]), res=float(np.percentile(res, 85) / sp), th=float(np.median(z[:, 2]) / sp), n=float(len(z) / (.9 * w)),
                    hid=float(hh / (.9 * w)), F=F, x=float(z[:, 0].min()))
    a, b = o["u"]["F"], o["d"]["F"]
    if abs(a[0] - b[0]) < .02:
        return None
    meet = (b[1] - a[1]) / (a[0] - b[0])

    def on(F: Any, x: int) -> bool:                      # ink of the stroke itself (not a staff line) on its own path at x
        k0, k1 = max(0, int(np.polyval(F, x) - 2)), int(np.polyval(F, x) + 3)
        return bool(bw[k0:k1, x].any() and not M[k0:k1, x].any())
    ends, go = [], []
    for n in "ud":                                       # does each stroke go on past the open end, and how far?
        F, x = o[n]["F"], int(x0) - 1
        while x > x0 - .9 * sp and x > 0 and on(F, x):
            x -= 1
        go.append(x0 - 1 - x)
        ends.append(float(np.mean([on(F, x_) for x_ in np.arange(int(o[n]["x"] - .35 * sp), int(o[n]["x"] - .08 * sp)) if 0 <= x_ < W] or [0])))
    g_ = min(go)
    if again < 2 and g_ > .12 * sp:                      # the drawn shape fitted too short: begin where the strokes begin
        xn = int(x0 - g_)
        b2 = (xn, int(np.polyval(a, xn)), x1, int(np.polyval(b, xn)))
        if b2[3] - b2[1] > .4 * sp:
            return measure_strokes(P, dict(b=b2), again + 1)
    opens = (np.polyval(b, x0) - np.polyval(a, x0)) / sp
    u, d = o["u"], o["d"]
    return dict(up=u["sl"], down=d["sl"], bend_up=u["res"], bend_down=d["res"], thick=max(u["th"], d["th"]), seen=min(u["n"] + u["hid"], d["n"] + d["hid"]),
                opens=float(opens), long=float((meet - x0) / sp), ends=ends, hidden=max(u["hid"], d["hid"]), shown=min(u["n"], d["n"]),
                stagger=float(abs(u["x"] - d["x"]) / sp), b=(int(x0), int(np.polyval(a, x0)), int(meet), int(np.polyval(b, x0))))


R_LEVEL, R_BENT, R_THICK, R_WIDE, R_LONG, R_ON, R_INK, R_FAINT = ("a_level_stroke", "a_bent_stroke", "a_thick_stroke", "opens_too_little_or_too_wide",
                                                                 "too_short_or_too_long", "both_strokes_run_on", "ink_between_the_strokes", "too_little_of_it_seen")
R_HEAD, R_CLEF_A, R_WORD_A = "over_a_notehead", R_CLEF, "inside_a_word"


def accent_refusal(q: Dict[str, Any]) -> Optional[str]:
    """Why two strokes are not an accent (the first limit they miss), or None. Each stroke slants toward the other, straight and thin; they open about a space
    and meet within two and a half; nothing between them; not both going on past the open end (two slurs, a hairpin's middle)."""
    for name in _accent_nevers(q):
        if name not in _DISABLED:
            return name
    return None


def _accent_nevers(q: Dict[str, Any]):
    m = q["m"]
    if (m["shown"] < .28 or m["stagger"] > .45) and m["hidden"] > .2:      # a staff line hides the start of a stroke: what shows must be the plain accent
        if not (.2 <= m["up"] <= .42 and .1 <= -m["down"] <= .35):
            yield R_LEVEL
        if not .8 <= m["opens"] <= 1.05:
            yield R_WIDE
        if not 1.6 <= m["long"] <= 2.1:
            yield R_LONG
        if max(m["bend_up"], m["bend_down"]) > .045:
            yield R_BENT
        if m["thick"] > .3:
            yield R_THICK
        if m["seen"] < .65:
            yield R_FAINT
        if max(m["ends"]) > .2:
            yield R_ON
        if q["out"] > .15 or q["inn"] > .05:
            yield R_INK
        return
    lo, hi = sorted((m["bend_up"], m["bend_down"]))
    bend = .16 if q["s"] >= .88 and q["out"] <= .05 and lo <= .05 and max(m["ends"]) <= .2 else .05     # one stroke may bend where all else is plain
    if m["up"] < .10 or m["down"] > -.05 or not .36 <= m["up"] - m["down"] <= .75:
        yield R_LEVEL
    if not .75 <= m["opens"] <= 1.2:
        yield R_WIDE
    if not 1.4 <= m["long"] <= 2.4:
        yield R_LONG
    if hi > bend:
        yield R_BENT
    if m["thick"] > .34:
        yield R_THICK
    if m["shown"] < .28 or m["stagger"] > .45 or m["seen"] < .5:
        yield R_FAINT
    if min(m["ends"]) >= .75:
        yield R_ON
    if q["inn"] > .15:
        yield R_INK


def _accent_place_never(P: Page, q: Dict[str, Any]) -> Optional[str]:
    for a in P.areas:
        b = a["box"]
        if a["kind"] in ("clef", "word") and b[0] < q["cx"] < b[2] and b[1] < q["cy"] < b[3]:
            why = R_CLEF_A if a["kind"] == "clef" else R_WORD_A
            if why not in _DISABLED:
                return why
    if R_HEAD not in _DISABLED and any(NB.area_shared(b, q["b"]) > .12 * P.sp * P.sp for e in P.ev for b in e["bs"]):
        return R_HEAD
    return None


def read_accents(P: Page) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """The page's accents, and what looked like one and was refused."""
    sp = P.sp
    seats, refused = [], []
    for q in accent_places(P):
        q["m"] = measure_strokes(P, q) if q["inn"] <= .15 or R_INK in _DISABLED else None
        if not q["m"]:
            continue
        q["why"] = accent_refusal(q)
        if q["why"]:
            refused.append(q)
            continue
        q["b"] = q["m"]["b"]
        q["cx"], q["cy"] = (q["b"][0] + q["b"][2]) / 2, (q["b"][1] + q["b"][3]) / 2
        q["why"] = _accent_place_never(P, q)
        seats.append(q)
    # one accent, one reading: of the places that pass on the same ink keep the straightest and fullest
    seats.sort(key=lambda q: q["m"]["bend_up"] + q["m"]["bend_down"] - .1 * q["m"]["seen"] + .1 * max(q["m"]["ends"]))
    found: List[Dict[str, Any]] = []
    for q in seats:
        if any(abs(q["cx"] - z["cx"]) < 1.5 * sp and abs(q["cy"] - z["cy"]) < .8 * sp for z in found):
            continue
        found.append(q)
    out = [q for q in found if not q["why"]]
    refused = [q for q in found if q["why"]] + refused
    for q in out:
        q["kind"] = ACCENT
    kept: List[Dict[str, Any]] = []                      # one refusal per place
    for q in refused:
        q["kind"] = ACCENT
        if not any(abs(q["cx"] - z["cx"]) < 1.2 * sp and abs(q["cy"] - z["cy"]) < .8 * sp for z in out + kept):
            kept.append(q)
    return out, kept


# ═════════════════════════════════════════════ trills: the printed letters "tr" ═════════════════════════════════════════════
#: the printed "tr", at `K` pixels to a space, 36 steps of grey (0 paper, z ink): cut from Brahms p12, a page Sean has not judged; it finds the Litolff's too
_TR = """
000000000000000000000000000 000000000002980000000000000 0000000006gvzya000000000000 000000006wzzzzc000000000000 00000001nzzzzx4000000000000
0000000czzzzzk0000000000000 000000ayzzzzzn0000000000000 002d66xzzzzzzq6600000000000 00pzzzzzzzzzzzzzrqqjbboqqg0 00gzzzzzzzzzzzzzzzzzzzzzzm0
0008szzzzzzywzzzzzzzzzzzzm0 0000nzzzzzzf4yzzzzzzzzzzzm0 0001szzzzzi26yzzzzzzzzzzzm0 000bzzzzzx00mzzzzzzxguzzzm0 000mzzzzzg0axzzzzzw80drzuh0
005yzzzzz49xzzzzzzc00007200 00lzzzzzubyzzzzzzl100000000 06xzzzzykxzzzzzzl0000000000 09zzzzzxtzzzzzzv20000000000 09zzzzzzzzzzzzz900000000000
00izzzzzzzzzzzs300000000000 000aaaaaaaaaaa3000000000000 000000000000000000000000000
""".split()
#: sure where the letters fit this well (the best false fit on 36 pages is .77)
TR_SURE = .82
#: doubtful, and written blue, where they fit this well AND a wavy line follows (the best false fit with a wavy line after it is .68)
TR_WITH_WAVE = .70
TR_NEAREST_FALSE = {"plain": .77, "with_a_wavy_line": .68}
R_TR_WEAK, R_TR_HEAD = "the_letters_do_not_fit", "on_a_notehead"


def _tr_pattern() -> np.ndarray:
    return np.array([[int(c, 36) for c in r] for r in _TR], np.float32) / 35.0


def wavy_turns(P: Page, x: float, y: float) -> int:
    """How often a thin line beginning just after the letters, at their height, turns up and down."""
    sp, nl = P.sp, P.nl
    ya, yb = int(y - .75 * sp), int(y + .75 * sp)
    if ya < 0 or yb >= nl.shape[0]:
        return 0
    c: List[Optional[float]] = []
    for X in range(int(x + .75 * sp), int(x + 3.2 * sp)):
        if X >= nl.shape[1]:
            break
        q = np.flatnonzero(np.diff(np.concatenate([[0], nl[ya:yb, X], [0]])))
        r = [(s, e) for s, e in zip(q[::2], q[1::2]) if .08 * sp < e - s <= .42 * sp and s > 0 and e < yb - ya]
        last = c[-1] if c and c[-1] is not None else .75 * sp
        m = min(r, key=lambda t: abs((t[0] + t[1]) / 2 - last)) if r else None
        c.append((m[0] + m[1]) / 2 if m else None)
    v = np.array([z for z in c if z is not None]) / sp
    if len(v) < .8 * sp:
        return 0
    v = np.convolve(v, np.ones(5) / 5, "valid")
    t, last_, way = 0, v[0], 0                           # a turn is at least .08 of a space
    for z in v:
        if way >= 0 and z < last_ - .08:
            t += way != 0
            way, last_ = -1, z
        elif way <= 0 and z > last_ + .08:
            t += way != 0
            way, last_ = 1, z
        elif (way > 0 and z > last_) or (way < 0 and z < last_):
            last_ = z
    return int(t)


def read_trills(P: Page) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """The page's trills, and the nearest look-alikes refused."""
    import cv2
    sp, f, T = P.sp, K / P.sp, _tr_pattern()
    hb = np.array([[(b[0] + b[2]) / 2, (b[1] + b[3]) / 2] for e in P.ev for b in e["bs"]] or [[-9e9, -9e9]])
    C = []
    for img in (P.nl, P.bw):
        I = cv2.resize(img.astype(np.float32), None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
        for sc in (.94, 1.0, 1.06):
            t = cv2.resize(T, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
            r = cv2.matchTemplate(I, t, cv2.TM_CCOEFF_NORMED)
            ys, xs = np.nonzero((r == cv2.dilate(r, np.ones((7, 7)))) & (r > .55))
            C += [(float(r[y, x]), (x + t.shape[1] / 2) / f, (y + t.shape[0] / 2) / f) for y, x in zip(ys, xs)]
    C.sort(reverse=True)
    out: List[Dict[str, Any]] = []
    refused: List[Dict[str, Any]] = []
    for s, x, y in C:
        if any(abs(x - z["cx"]) < sp and abs(y - z["cy"]) < sp for z in out + refused):
            continue
        q = dict(kind=TRILL, s=s, cx=float(x), cy=float(y), b=ink_extent(P, x, y, 1.0, .85), why=None)
        q["turns"] = wavy_turns(P, x, y) if s < TR_SURE + .2 else 0
        if ((np.abs(hb[:, 0] - x) < .95 * sp) & (np.abs(hb[:, 1] - y) < .75 * sp)).any() and R_TR_HEAD not in _DISABLED:
            if s >= TR_SURE:
                refused.append(dict(q, why=R_TR_HEAD))
            continue
        if s >= TR_SURE or (s >= TR_WITH_WAVE and q["turns"] >= 1):
            q["doubt"] = s < TR_SURE
            out.append(q)
        elif s >= .66:
            refused.append(dict(q, why=R_TR_WEAK))
    return out, refused


def ink_extent(P: Page, x: float, y: float, rx: float, ry: float) -> Tuple[int, int, int, int]:
    """The outline of the ink (staff lines lifted) within `rx` by `ry` spaces of a place."""
    sp = P.sp
    x0, y0 = max(0, int(x - rx * sp)), max(0, int(y - ry * sp))
    ys, xs = np.nonzero(P.nl[y0:int(y + ry * sp), x0:int(x + rx * sp)])
    if not len(ys):
        return x0, y0, int(x + rx * sp), int(y + ry * sp)
    return int(xs.min() + x0), int(ys.min() + y0), int(xs.max() + x0 + 1), int(ys.max() + y0 + 1)


# ═════════════════════════════════════════════ the page read once ═════════════════════════════════════════════

def read_page(gray: np.ndarray, staves: Dict[Any, Sequence[float]], heads: Sequence[Dict[str, Any]], areas: Sequence[Dict[str, Any]],
              arcs: Sequence[Dict[str, Any]], dot: Optional[float] = None) -> Dict[str, Any]:
    """Every staccato, wedge, accent and trill of one page. `staves`: key -> its five line rows. `heads`: `{box, members, how}` (page px, their own ink).
    `areas`: `{kind: clef|word|dynamic, box, text}` (the ink earlier readers claimed). `arcs`: `{ends: [[x, y]..], width, sagitta}` in spaces.
    `dot`: the page's own dot size, given only where `gray` is a piece of a page. Returns `{marks, refused, dot, sp}`, the marks surest first."""
    P = Page(gray, staves)
    P.areas, P.arcs = list(areas), list(arcs)
    P.ev = head_columns(P, heads)
    dots, no_dots, D = read_staccatos(P, dot)
    accents, no_accents = read_accents(P)
    trills, no_trills = read_trills(P)
    marks = []
    for q in dots:
        on = q["online"] > ON_LINE
        # a pointed mark on a staff line: the line hides part of its outline, and Sean calls four in ten of them dots -- the one truly doubtful case
        q["doubt"] = q["kind"] == WEDGE and on
        q["sure"] = "doubtful" if q["doubt"] else "dot_touching_its_note" if q.get("part") else "dot_or_wedge_on_a_staff_line" if on else "clean_dot_or_wedge"
        q["candidates"] = [WEDGE, STACCATO] if q["doubt"] else [q["kind"]]
        marks.append(q)
    for q in accents:
        q["doubt"], q["candidates"] = False, [ACCENT]
        q["sure"] = "accent_under_a_staff_line" if q["m"]["hidden"] > .2 else "clean_accent"
        marks.append(q)
    for q in trills:
        q["sure"], q["candidates"] = ("doubtful" if q["doubt"] else "printed_tr"), [TRILL]
        marks.append(q)
    marks.sort(key=lambda q: (SUREST.index(q["sure"]), q["b"][1], q["b"][0]))
    for q in marks:
        q["near"] = NB.columns_near(q, P.ev, P.sp)
    return dict(marks=marks, refused=no_dots + no_accents + no_trills, dot=D, sp=P.sp, T=P.T, columns=len(P.ev), page=P)


# ═════════════════════════════════════════════ the record: what is read from it, what is filed on it ═════════════════════════════════════════════

R_NO_MARK = "no_such_mark_in_its_ink"
R_NO_NOTE = "over_or_under_no_note"
#: `Q.DOT_ROLE`'s two reasons with the switch ON: the dot is ink this reader holds; the dot stands where a staccato would and this reader did not take it
DOT_HELD, DOT_NOT_A_STACCATO = "ink_of_a_read_staccato", "not_a_staccato_by_its_ink"
#: a head box the detector is this unsure of is a head to measure from only where the head ink reader (`Q.HEAD_INK`) found one head's ink in it, or two of its
#: readings that differ on filled or hollow; ADJUDICATE drops any head it refuses
HEAD_SCORE_MIN = .4
HEAD_INK_SAYS_A_HEAD = ("readers_split",)
#: a claim takes a page stroke that lies at least this much inside the mark's own ink outline
STROKE_INSIDE = .8


def _page_rows(log: Any, p: int, quantity: str) -> List[Any]:
    from . import record as R
    return list(log.rows(quantity, R.page(p), scope=R.Scope.SELF_AND_DESCENDANTS))


def inputs_from_log(log: Any, p: int) -> Dict[str, Any]:
    """The staves, noteheads, claimed ink and slurs of page `p`, off the record: every place is ink where the record holds ink, and says `box` where not."""
    from .record import Observation, Q
    staves: Dict[Any, List[float]] = {}
    for r in _page_rows(log, p, Q.STAFF_LINES):
        if isinstance(r.value, (list, tuple)) and len(r.value) == 5:
            staves[(int(r.subject.system), int(r.subject.staff))] = [float(v) for v in r.value]
    sp = float(np.median([(v[-1] - v[0]) / 4 for v in staves.values()])) if staves else 0.0
    ink = {r.subject.to_key(): r for r in _page_rows(log, p, Q.HEAD_INK) if isinstance(r, Observation)}
    refusals = list(log.refusals(Q.HEAD_INK, _page(p), scope=_below()))
    not_one = {r.subject.to_key(): (r.detail or {}) for r in refusals}
    a_head = set(ink) | {r.subject.to_key() for r in refusals if r.reason in HEAD_INK_SAYS_A_HEAD}
    heads, boxes = [], []
    for r in _page_rows(log, p, Q.GLYPH_BOX):
        v, d = r.value, r.detail or {}
        name, b = (v[0] if isinstance(v, (list, tuple)) and v else v), d.get("bbox_page_px")
        if not b:
            continue
        k = r.subject.to_key()
        if str(name) in BOX_KINDS:
            boxes.append(dict(sub=k, cls=str(name), kind=BOX_KINDS[str(name)], box=[float(t) for t in b], score=float(r.score or 0)))
        if not str(name).startswith("notehead") or (float(r.score or 0) <= HEAD_SCORE_MIN and k not in a_head):
            continue
        own = ((ink[k].detail or {}) if k in ink else {}).get("trimmed")
        how = "ink"
        if not own:
            own, how = [float(t) for t in b], "box"
            t = (not_one.get(k) or {}).get("trimmed")
            if t and NB.area_shared(own, t) > 0:        # another mark runs into this head's ink: the box, cut to the ink it holds
                own = [max(own[0], t[0]), max(own[1], t[1]), min(own[2], t[2]), min(own[3], t[3])]
        heads.append(dict(box=[float(t) for t in own], members=[k], how=how))
    strokes = {}
    for r in _page_rows(log, p, Q.PAGE_STROKE):
        d = r.detail or {}
        if d.get("ordinal") is not None and d.get("bbox_page_px"):
            strokes[int(d["ordinal"])] = [float(t) for t in d["bbox_page_px"]]
    areas: List[Dict[str, Any]] = []
    held: Dict[int, str] = {}
    by_ink: set = set()
    claims = [r for r in log.rows(Q.CLAIMED_AREA, _page(p), scope=_below()) if (r.detail or {}).get("standing", "READ") == "READ"]
    for r in claims:
        d = r.detail or {}
        for o in list(d.get("page_strokes") or ()) + list((d.get("own_ink") or {}).get("page_strokes") or ()):
            held.setdefault(int(o), str(d.get("owner")))
    for r in claims:
        d = r.detail or {}
        kind = {"clef": "clef", "meter": "clef"}.get(str(d.get("owner"))) or \
            ({"direction_word": "word", "text_word_echo": "word", "dynamic_letters": "dynamic"}.get(str(d.get("source"))) if d.get("owner") == "word" else None)
        if kind is None:
            continue
        own = _claim_ink(d, strokes)
        b, how = _around(own), "ink"
        if b is None:
            a = d.get("rect") or (r.value if isinstance(r.value, (list, tuple)) and len(r.value) == 4 and d.get("unit") != "page_ink" and d.get("unit") != "ink" else None)
            if not a:
                continue
            b, how = [float(t) for t in a], "box"
        else:
            by_ink.add(d.get("replaces") or r.id)
        areas.append(dict(kind=kind, box=b, text=d.get("text"), how=how, id=r.id, ink=own))
    areas = [a for a in areas if a["how"] == "ink" or a["id"] not in by_ink]
    # ROADMAP 2.756 rule 3 (GATHER files `letter_pieces` only with OMR_WORD_LEAVES_THE_MARK_UNDER_ITS_FEET on): a word known by its shape claims nothing, but the ink of its
    # letters is still a word's ink to this reader
    for r in log.refusals(Q.DIRECTION_WORD, _page(p), scope=_below()):
        d = r.detail or {}
        own = d.get("letter_pieces")
        if d.get("word_there") and own:
            own = [[float(t) for t in b] for b in own]
            areas.append(dict(kind="word", box=_around(own), text=d.get("word_there"), how="ink", id=r.id, ink=own))
    arcs = []
    for r in _page_rows(log, p, Q.PAGE_ARC):
        d = r.detail or {}
        if d.get("ends"):
            arcs.append(dict(ends=[[float(z[0]), float(z[1])] for z in d["ends"]], width=float(d.get("width_spaces") or 0), sagitta=float(d.get("sagitta_spaces") or 0)))
    return dict(staves=staves, sp=sp, heads=heads, areas=areas, arcs=arcs, boxes=boxes, strokes=strokes, held=held)


def mark_on(rows: Sequence[Any], glyph_key: str) -> Any:
    """The `Q.NOTE_MARK` row of the mark whose ink the detector's box `glyph_key` stands on; None where this reader holds no mark there."""
    for r in rows:
        d = r.detail or {}
        if d.get("standing") in ("READ", "GUESSED") and glyph_key in (d.get("boxes") or ()):
            return r
    return None


def _page(p: int) -> Any:
    from . import record as R
    return R.page(p)


def _below() -> Any:
    from .record import Scope
    return Scope.SELF_AND_DESCENDANTS


def _claim_ink(d: Dict[str, Any], strokes: Dict[int, List[float]]) -> List[List[float]]:
    """The ink a claim holds, piece by piece: its letters' pixel rows, or its page strokes' outlines. Empty where it names neither."""
    runs = d.get("letter_ink_runs")
    if runs:
        return [[float(r[1]), float(r[0]), float(r[2]), float(r[0] + 1)] for r in runs]
    own = (d.get("own_ink") or {}).get("page_strokes") if d.get("own_ink") else d.get("page_strokes")
    return [strokes[int(o)] for o in own or () if int(o) in strokes]


def _around(bs: Sequence[Sequence[float]]) -> Optional[List[float]]:
    return [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)] if bs else None


def _strokes_inside(b: Sequence[float], strokes: Dict[int, List[float]]) -> List[int]:
    g = [b[0] - 1, b[1] - 1, b[2] + 1, b[3] + 1]
    return sorted(o for o, s in strokes.items() if s[0] < g[2] and s[2] > g[0] and s[1] < g[3] and s[3] > g[1]
                  and NB.area_shared(g, s) >= STROKE_INSIDE * max(1.0, (s[2] - s[0]) * (s[3] - s[1])))


def _r(v: Any) -> Any:
    if isinstance(v, (bool, str)) or v is None:
        return v
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        return round(float(v), 3)
    if isinstance(v, dict):
        return {k: _r(t) for k, t in v.items()}
    return [_r(t) for t in v]


#: what is filed about each mark's own ink, beside its place
_FILED = ("w", "h", "fill", "taper", "point", "online", "part", "s", "turns", "arch", "zone", "gap", "row")


def gather_note_marks(log: Any, p: int, gray: Any, *, progress: bool = False) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.719 (switch `OMR_NOTE_MARKS_BY_INK`, default ON; OFF files nothing and returns None). STAGED GATHER, the last claim of the page-wide pass: the
    heads, slurs, words, clefs and dynamics have claimed their ink. Files on the PAGE: `Q.NOTE_MARK`, one row per mark (`standing` READ, or GUESSED where
    doubtful, with its candidates) and one per refused look-alike (`standing` REFUSED, `reason`), a census row naming the notes near a mark (heads, stems, all from
    ink), and `Q.CLAIMED_AREA` (owner `note_mark`) for the page strokes each mark holds. Gives no mark to a note: that is ADJUDICATE's."""
    if not enabled():
        return None
    if gray is None:
        return None
    from .record import Q, READERS
    from .gather import FRAME_PAGE
    t0 = time.time()
    inp = inputs_from_log(log, p)
    if not inp["staves"]:
        return None
    gray = np.asarray(gray)
    if gray.ndim == 3:
        import cv2
        gray = cv2.cvtColor(gray, cv2.COLOR_BGR2GRAY)
    res = read_page(gray, inp["staves"], inp["heads"], inp["areas"], inp["arcs"])
    sub, sp, P = _page(p), res["sp"], res["page"]
    held = dict(inp["held"])
    tally: Dict[str, collections.Counter] = {"marks": collections.Counter(), "refused": collections.Counter()}
    near: set = set()
    used_boxes: set = set()

    def boxes_on(q: Dict[str, Any]) -> List[str]:
        out = []
        for bx in inp["boxes"]:
            b = bx["box"]
            if (abs((b[0] + b[2]) / 2 - q["cx"]) < .45 * sp and abs((b[1] + b[3]) / 2 - q["cy"]) < .5 * sp) or NB.overlap(b, q["b"]) > .5:
                out.append(bx["sub"])
                used_boxes.add(bx["sub"])
        return out
    for n, q in enumerate(res["marks"]):
        own = _strokes_inside(q["b"], inp["strokes"])
        won = [o for o in own if o not in held]
        near.update(q["near"])
        row = log.observe(sub, Q.NOTE_MARK, q["kind"], reader=READERS.CV_NOTE_MARKS, frame=FRAME_PAGE, mark=n, bbox_page_px=[int(v) for v in q["b"]],
                          standing="GUESSED" if q["doubt"] else "READ", sure=q["sure"], candidates=q["candidates"], near=q["near"],
                          page_strokes=won, contested=[[o, held[o]] for o in own if o in held], boxes=boxes_on(q),
                          nearest_false=(TR_NEAREST_FALSE if q["kind"] == TRILL else None), strokes_of=_r(q.get("m") and {k: v for k, v in q["m"].items() if k != "b"}),
                          **{k: _r(q.get(k)) for k in _FILED if q.get(k) is not None})
        for o in won:
            held[o] = OWNER
        if won:
            log.observe(sub, Q.CLAIMED_AREA, won, reader=READERS.CV_NOTE_MARKS, frame=FRAME_PAGE, owner=OWNER, unit="page_ink", standing="READ", source=SOURCE,
                        how=q["sure"], page_strokes=won, contested=[], area=[float(v) for v in q["b"]], kind=q["kind"], owner_row=row.id, owner_glyph=None)
        tally["marks"][q["kind"] + ("?" if q["doubt"] else "")] += 1
    n = len(res["marks"])
    refused = [(q["kind"], q["b"], q["why"], {k: _r(q.get(k)) for k in ("w", "h", "s", "turns", "online") if q.get(k) is not None}, boxes_on(q)) for q in res["refused"]]

    def why_none(bx: Dict[str, Any]) -> str:
        b = bx["box"]
        return R_NO_NOTE if any(t.get("why") == R_NO_NOTE and b[0] - 3 < t["cx"] < b[2] + 3 and b[1] - 3 < t["cy"] < b[3] + 3 for t in P.pieces) else R_NO_MARK
    refused += [(bx["kind"], [int(v) for v in bx["box"]], why_none(bx), {"cls": bx["cls"], "score": _r(bx["score"])}, [bx["sub"]])
                for bx in inp["boxes"] if bx["sub"] not in used_boxes]
    for i, (kind, b, why, more, bxs) in enumerate(refused):
        log.observe(sub, Q.NOTE_MARK, kind, reader=READERS.CV_NOTE_MARKS, frame=FRAME_PAGE, mark=n + i, bbox_page_px=[int(v) for v in b], standing="REFUSED",
                    reason=why, boxes=bxs, **more)
        tally["refused"][why] += 1
    cols = {str(i): dict(heads=[dict(box=_r(h["box"]), members=h["members"], how=h["how"]) for h in P.ev[i]["heads"]], up=_r(P.ev[i]["up"]), dn=_r(P.ev[i]["dn"]))
            for i in sorted(near)}
    out = dict(marks=dict(tally["marks"]), refused=dict(tally["refused"]), dot_size_sp=round(res["dot"], 3), heads=len(inp["heads"]),
               heads_from_box=sum(1 for h in inp["heads"] if h["how"] == "box"), areas=len(inp["areas"]), areas_from_box=sum(1 for a in inp["areas"] if a["how"] == "box"),
               space_page_px=round(sp, 3), line_px=res["T"], seconds=round(time.time() - t0, 1))
    log.observe(sub, Q.NOTE_MARK, "census", reader=READERS.CV_NOTE_MARKS, frame=FRAME_PAGE, standing="CENSUS", columns=cols, **out)
    if progress:
        print("  gather note marks (2.719) p%d: %s" % (p, out), flush=True)
    return out
