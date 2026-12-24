"""ROADMAP 2.614 -- A HALF NOTE'S HEAD IS READ ALONG ITS STEM (flag `OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM`, default ON since 2026-12-22). STAGED.

THE RULE (ours, in Sean's words on seconds; built from Probe AY rounds 1-7 and lane 2.614 rounds 1-2, loss-ledger FINDINGS):
    Along every stem that touches the note, at each line and space the stem passes, a half note's head is there where the ink at that
    place, beside the stem, looks like this page's own half-note heads. Two heads a second apart (a neighbouring line and space) on
    OPPOSITE sides of the stem are two notes -- a second (Sean 2026-10-26, 2026-12-22: "any 2 notes that are a step away will always be
    on opposite sides of the stem"); on the SAME side they are ONE head seen twice, and which of the two places it is, is read from the
    ink (the better likeness), never chosen by a box. A head reached from two stems is one head.
    NEVER beyond the staff: a far head is placed by its ledger lines only (rulings 2026-10-27 / 11-02) -- this reader is silent on any
    unit with a head box beyond the space next to the staff. NEVER a head where the page has no ink like its own half-note heads; never
    on ink that is mostly another mark's claimed ink; never where, with the staff line and a PASSING arc's ink taken away, nothing
    head-sized is left; never a black head; never an answer for a place the page gave no picture to ask ("cannot tell"); never more
    heads than the unit has boxes (it corrects heads already filed, it never adds one).

THE NUMBERS BESIDE IT (each sized from this page's own ink, never a pixel constant): the pictures and the likeness cut per kind and per
line/space (halfway between the page's own plain lone heads' 10th percentile and the same picture one place off their 95th); the head
half-width by kind, read off the page's own half-note picture; the search around a place (`JIT_X_SP`, `JIT_Y_SP` of the local space);
a stem at most `STEM_MAX_TH_SP` thick reaching `STEM_REACH_SP` past the heads; claimed ink at most `CLAIM_MOST`; the remainder at least
`REMAINDER_SHARE` of the page's own lone half-note heads' median.

STAGES. GATHER (`gather.gather_half_note_heads_along_stem` -> `read_page` here) files `Q.HALF_NOTE_HEADS_ALONG_STEM` on each hollow head
box of a unit it read; decides nothing. ADJUDICATE (`adjudicators/position.adjudicate_half_note_head_place`) turns one box's row into its
place (`Q.HALF_NOTE_HEAD_PLACE`): the step read from the ink, or the head this box doubles. EVALUATE `consequences.restate_pitch` reads a
DECIDED place ahead of the box's row (as it reads a far head's ledger place); EXPORT `_place_notes` writes a doubling box once.

FUTURE READER OF: this page's own head sizes by kind (ROADMAP 2.616, one gathered fact). Until it lands the page's own half-note picture
and its width are measured here (`page_model`).

CONVENTION ASSUMED (ours): the rule above, in a musician's words; the side rule is Sean's (2026-10-26, 2026-12-22). WHAT WOULD FALSIFY IT:
a printed half note a second from its mate on the same side of one stem; a half-note head whose ink fits no picture of the page's own.
NOT CONFIRMED: the rule's wording as a whole has not been put back to Sean.
"""
from __future__ import annotations

import collections
import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

ENV = "OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM"

JIT_X_SP = 0.15            # a place is asked within this much of the local space across ...
JIT_Y_SP = 0.2             # ... and up and down
STEM_MAX_TH_SP = 0.4       # a stem is thin
STEM_REACH_SP = 1.5        # and reaches past its heads
SECOND_STEM_SHORT_SP = 1.0  # a second's stem starts AT its heads: it leaves them on one side only (less than this on the other)
CLAIM_MOST = 0.5           # a yes whose oval ink is more than this share another mark's is refused
REMAINDER_SHARE = 0.25     # of the page's own lone half-note heads' median remainder
UNIT_GAP_SP = 1.6          # head boxes in one cell closer than this across are one unit (boxes only say where to look)
EDGE_STEPS = (-1, 9)
BOX_INK_SOME = 0.25        # ... and a box answers for a head at all only where at least this share of its ink is in the head's oval
BOX_INK_SHARE = 0.5        # a box is a read head's where at least this share of the ink inside the box lies in that head's oval       # inside the staff and the space next to it; beyond is the ledger reader's

TRACE_OWNERS = ("arc", "hairpin")      # a spanner's trace MARKS ink, never takes it
OTHER_KINDS = ("arc", "accidental_ink", "rest", "whole_rest", "hairpin", "tremolo", "clef", "key_signature", "meter", "bracket",
               "leading_column")

#: abstentions, recorded on the row (`why`)
WHY_NO_PICTURE = "page_has_no_half_note_picture_for_this_place"
WHY_NO_HEAD = "no_half_note_head_read"
WHY_MORE_HEADS = "more_heads_read_than_boxes"
WHY_BEYOND = "a_head_beyond_the_staff"


def enabled() -> bool:
    """`OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM` (ROADMAP 2.614), ON by default (landed 2026-12-22; deny-list: 0, empty, false, no or off disables)."""
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


# ROADMAP 2.626 round 3 (switch `OMR_HALF_NOTE_PLACE_UNDECIDED_IS_BLUE`, LANDED ON 2026-12-24, default ON). A HALF-NOTE HEAD WHOSE PLACE WAS READ ALONG ITS
# STEM BUT NOT DECIDED IS NEVER WRITTEN PLAIN AT ITS BOX'S PLACE. The one undecided answer that still names ONE place is "held back only by an
# unbound accidental beside it" (`adjudicate_half_note_head_place`, `place_read`): the ink names a place, the alteration nobody read. Where that
# place and the box's place give two different names, EVALUATE `consequences.restate_pitch` writes the head GUESSED (blue, CLAUDE.md section 4)
# at the place read from its ink, the box's name beside it as the other candidate; EXPORT `stacked_upper_guess_of` paints it. NEVER where the two
# places give one name (today's verdict stands, byte for byte); never a far head (placed by its ledger lines only); never where the reader named
# no single place (contested, silent, a second left as it is); never a box ADJUDICATE refused as a head. The ink's name is written first because
# the dry run (lane 2.626 r3, both publishers' truth pages) found it his place on every judged case (3 of 3) and no head right today among them.
UNDECIDED_BLUE_ENV = "OMR_HALF_NOTE_PLACE_UNDECIDED_IS_BLUE"
UNDECIDED_PITCH_REASON = "position_and_clef_half_note_place_read_not_decided"
UNDECIDED_REASON = "half_note_place_read_not_decided"
UNDECIDED_SOURCES = ("half_note_place_along_its_stem", "box_centre")


def undecided_blue_enabled() -> bool:
    """`OMR_HALF_NOTE_PLACE_UNDECIDED_IS_BLUE` (ROADMAP 2.626 round 3), LANDED ON 2026-12-24 (ROADMAP 2.626); a deny-list: unset = ON, 0/false/no/off is the old reader."""
    return os.environ.get(UNDECIDED_BLUE_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def undecided_place(outcome: Any, reason: Any, detail: Any) -> Optional[int]:
    """Pure. The ONE place a `Q.HALF_NOTE_HEAD_PLACE` verdict read along the stem but did not decide -- held back only by an unbound accidental
    (`place_read`) -- inside the staff and the space next to it; else None (decided, silent, contested, a far head, nothing read)."""
    from .adjudicators.position import HALF_NOTE_ACCIDENTAL_UNBOUND
    o = getattr(outcome, "value", outcome)
    if o != "abstained" or reason != HALF_NOTE_ACCIDENTAL_UNBOUND:
        return None
    p = (detail or {}).get("place_read")
    if p is None:
        return None
    p = int(p)
    return p if EDGE_STEPS[0] <= p <= EDGE_STEPS[1] else None


def _poh():
    from . import page_own_hollow_heads as POH
    return POH


# ---------------------------------------------------------------- the page's facts, read once per page


class PageInk:
    """One page: its ink, the page stroke label map, and the record's rows the reader uses (strokes, claims, head boxes and their
    strokes, the staff at x). Built from rows the same way at GATHER and in a replay (`from_rows`)."""

    def __init__(self, ink: Any, lab: Any, scale: float, rows: Sequence[Dict[str, Any]], frames: Dict[int, Tuple[Any, Any]],
                 staff_of: Dict[Tuple[int, int], int], tot: Any = None):
        self.ink = ink
        self.inkf = ink.astype(np.float32)
        self.lab = lab
        self.sc = float(scale)
        self.frames = frames                      # page staff index -> (xs, lines[N, 5])
        self.staff_of = staff_of                  # (system, staff in system) -> page staff index
        F = facts_from_rows(rows)
        self.F = F
        if tot is None:          # each page stroke's whole ink (a control built from a crop of the page passes the page's own)
            tot = np.bincount(lab[lab >= 0].ravel()) if (lab >= 0).any() else np.zeros(1, int)
        self.tot = tot
        self.heads = {k: g for k, g in F["glyph"].items() if str(g["cls"]).startswith("notehead") and g["bbox"]}

        def owned(k):
            out = set()
            for o, px in F["gstrokes"].get(k, []):
                if o < len(tot) and tot[o] and px >= 0.5 * tot[o]:
                    out.add(o)
            return out
        hs = set()
        for k in self.heads:
            hs |= owned(k)
        self.head_strokes = hs
        self.owner = collections.defaultdict(set)
        for o, kinds in F["claims"].items():
            for kd in kinds:
                if kd in OTHER_KINDS:
                    self.owner[o].add(kd)
        for k, g in F["glyph"].items():
            c = str(g["cls"])
            kd = "flag" if c.startswith("flag") else "beam" if c == "beam" else "dynamic" if c.startswith("dynamic") and "Hairpin" not in c else None
            if kd is None:
                continue
            for o in owned(k) - hs:
                if F["strokes"].get(o, {}).get("kind") == "vertical":
                    continue          # a flag hangs from its stem: the stem is never the flag's (nor the beam's)
                self.owner[o].add(kd)
        self.vert = {i: s for i, s in F["strokes"].items() if s["kind"] == "vertical" and (s["L"] or 0) >= 2.0}
        self.touch = collections.defaultdict(set)
        for i, s in self.vert.items():
            for t in s["touches"]:
                self.touch[t].add(i)

    def lines_at(self, staff: int, x: float) -> List[float]:
        xs, L = self.frames[staff]
        return [float(np.interp(x, xs, L[:, i])) for i in range(5)]

    def claimed_share(self, x: float, y: float, M: Any) -> Tuple[float, Optional[str]]:
        """Of the oval's ink at (x, y): the share in page strokes another mark owns (a spanner's trace excepted), and which mark most."""
        h, w = M.shape
        x0, y0 = int(round(x)) - w // 2, int(round(y)) - h // 2
        if x0 < 0 or y0 < 0 or x0 + w > self.ink.shape[1] or y0 + h > self.ink.shape[0]:
            return 0.0, None
        ys, xs = np.nonzero(self.ink[y0:y0 + h, x0:x0 + w] & (M > 0))
        if len(xs) == 0:
            return 0.0, None
        L = self._labels(ys + y0, xs + x0)
        L = L[L >= 0]                     # the staff lines' ink is in no stroke: neither the head's nor another mark's
        if len(L) == 0:
            return 0.0, None
        c = collections.Counter()
        has_head = any("head" in self.F["claims"].get(int(o), ()) for o in set(L.tolist()))
        n_own = 0
        for o in L:
            o = int(o)
            kinds = set(self.owner.get(o, ())) - set(TRACE_OWNERS)
            if o in self.vert and o not in self.head_strokes and not has_head:
                kinds.add("stem")         # a stem stroke is the stem's ink, never a head's
            for kd in kinds:
                c[kd] += 1
            n_own += bool(kinds)
        return n_own / float(len(L)), (c.most_common(1)[0][0] if c else None)

    def remainder(self, x: float, y: float, M: Any) -> Tuple[int, int]:
        """Of the oval's ink at (x, y): how much is neither a staff line's (in no stroke) nor an arc PASSING the place (an arc-claimed
        stroke whose ink runs on past the oval on both sides). An arc that ends at the place -- its ink leaves the oval on one side only --
        is the head's own slur or tie: its stroke is often one with the head's ink, and it is never evidence against the head."""
        h, w = M.shape
        x0, y0 = int(round(x)) - w // 2, int(round(y)) - h // 2
        if x0 < 0 or y0 < 0 or x0 + w > self.ink.shape[1] or y0 + h > self.ink.shape[0]:
            return 0, 0
        ys, xs = np.nonzero(self.ink[y0:y0 + h, x0:x0 + w] & (M > 0))
        if len(xs) == 0:
            return 0, 0
        L = self._labels(ys + y0, xs + x0)
        through: Dict[int, bool] = {}
        keep = 0
        for o in L:
            o = int(o)
            if o < 0:
                continue
            if "arc" in self.F["claims"].get(o, ()):
                if o not in through:
                    left, right = self._sides(o, x, y, w, h)
                    through[o] = left and right
                if through[o]:
                    continue
            keep += 1
        return keep, len(L)

    def _labels(self, ys: Any, xs: Any) -> Any:
        ly = np.clip((ys * self.sc).astype(int), 0, self.lab.shape[0] - 1)
        lx = np.clip((xs * self.sc).astype(int), 0, self.lab.shape[1] - 1)
        return self.lab[ly, lx]

    def _sides(self, o: int, x: float, y: float, w: int, h: int) -> Tuple[bool, bool]:
        lab, sc = self.lab, self.sc
        X0 = int(max(0, (x - 3 * w) * sc)); X1 = int(min(lab.shape[1], (x + 3 * w) * sc))
        Y0 = int(max(0, (y - 2 * h) * sc)); Y1 = int(min(lab.shape[0], (y + 2 * h) * sc))
        _ys, xs = np.nonzero(lab[Y0:Y1, X0:X1] == o)
        xs = (xs + X0) / sc
        return bool((xs < x - w / 2.0).any()), bool((xs > x + w / 2.0).any())


def facts_from_rows(rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """The record rows of ONE page this reader reads: page strokes, glyph boxes, glyph strokes, ink claims."""
    F: Dict[str, Any] = dict(strokes={}, glyph={}, gstrokes={}, claims=collections.defaultdict(set))
    for o in rows:
        q, d = o["quantity"], o.get("detail") or {}
        if q == "page_stroke":
            F["strokes"][d["ordinal"]] = dict(kind=o["value"], bbox=d["bbox_page_px"], th=d.get("thickness_spaces"),
                                             L=d.get("length_spaces"), touches=[t[0] for t in d.get("touches") or []],
                                             sp=d.get("staff_space_local_px"))
        elif q == "glyph_box":
            v = o["value"]
            F["glyph"][o["subject"]] = dict(cls=v[0] if isinstance(v, (list, tuple)) else v, bbox=d.get("bbox_page_px"),
                                            conf=o.get("score"))
        elif q == "glyph_strokes":
            F["gstrokes"][o["subject"]] = [(int(p[0]), int(p[1])) for p in d.get("page_ink") or []]
        elif q == "claimed_area":
            own, unit, ps = d.get("owner"), d.get("unit"), d.get("page_strokes")
            if ps and unit in ("page_ink", "ink"):
                for s in ps:
                    F["claims"][int(s)].add(own)
    return F


def label_map(page_map: Any, shape: Tuple[int, int]) -> Any:
    """The page stroke map as one label image at the map's own scale: each pixel the ordinal of the page stroke holding it, -1 none."""
    sc = float(page_map.scale)
    H, W = shape
    lab = np.full((int(np.ceil(H * sc)) + 2, int(np.ceil(W * sc)) + 2), -1, np.int32)
    for i, (m, x0, y0) in enumerate(page_map.masks):
        h, w = m.shape
        sub = lab[y0:y0 + h, x0:x0 + w]
        sub[m.astype(bool) & (sub < 0)] = i
    return lab


def staff_frames(pws: Any, page_map: Any) -> Dict[int, Tuple[Any, Any]]:
    """The pipeline's own staff at x (`page_strokes.PageStaff`), sampled along each staff: index -> (xs, lines[N, 5])."""
    from . import page_strokes as PS, stroke_map as SM
    sc = float(page_map.scale)
    sp_small = SM.TARGET_SP_PX if sc < 1.0 else float(page_map.sp)
    staff = PS.PageStaff(SM._reduce_float(pws.page.binary, sc), pws.staves, sc, sp_small)
    out = {}
    for st in pws.staves:
        xs = np.arange(int(st.x_start), int(st.x_end), 8)
        yc = (st.line_ys[0] + st.line_ys[-1]) / 2.0 * sc
        L = np.array([staff.lines_at(x * sc, yc) for x in xs]) / sc
        out[st.staff_index] = (xs, L)
    return out


# ---------------------------------------------------------------- the page's own pictures


def _masked_ncc(win: Any, T: Any, M: Any) -> Any:
    import cv2
    M = M.astype(np.float32); n = float(M.sum())
    tbar = float((T * M).sum()) / n
    tp = ((T - tbar) * M).astype(np.float32)
    st2 = float((tp * tp).sum())
    num = cv2.matchTemplate(win, tp, cv2.TM_CCORR)
    s1 = cv2.matchTemplate(win, M, cv2.TM_CCORR)
    s2 = cv2.matchTemplate(win * win, M, cv2.TM_CCORR)
    var = s2 - s1 * s1 / n
    out = np.full(num.shape, -1.0, np.float32)
    ok = var > 1e-3 * n
    out[ok] = num[ok] / np.sqrt(var[ok] * st2)
    return out


def score_place(inkf: Any, T: Any, M: Any, x: float, y: float, rx: int, ry: int) -> Tuple[float, float, float]:
    """The best likeness of picture T, counted inside the oval M, with its centre within (rx, ry) of (x, y): (score, x, y)."""
    import cv2
    hw, hh = T.shape[1] // 2, T.shape[0] // 2
    win = _poh()._crop(inkf, x, y, hw + rx, hh + ry)
    res = _masked_ncc(win, T, M)
    _, mv, _, ml = cv2.minMaxLoc(res)
    return float(mv), x + ml[0] - rx, y + ml[1] - ry


def _step_at(ink, staves, cx, cy, sp):
    POH = _poh()
    s = POH.staff_at(staves, cx, cy, sp)
    if s is None:
        return None
    ys = POH.local_lines(ink, s["ys"], cx, sp)
    half = (ys[-1] - ys[0]) / 8.0
    return (cy - ys[0]) / half


def _learn_kind(ink, staves, cents, sp):
    """One kind's two pictures {0 on a line, 1 in a space} from the page's own plain heads, and the heads they were learned from."""
    POH = _poh()
    pics, used = {}, {}
    if len(cents) < POH.LEARN_MIN:
        return pics, used
    _T, aligned = POH.learn(ink, cents, sp)
    groups = {0: [], 1: []}
    for cx, cy in aligned:
        st = _step_at(ink, staves, cx, cy, sp)
        if st is None or abs(st - round(st)) > POH.STEP_TOL:
            continue
        groups[int(round(st)) % 2].append((cx, cy))
    for par, cs in groups.items():
        if len(cs) < POH.LEARN_MIN:
            continue
        T, cs2 = POH.learn(ink, cs, sp)
        plain = [c for c in cs2 if POH.likeness(ink, T, c, sp) >= POH.ACCEPT]
        if len(plain) >= POH.LEARN_MIN:
            T2, c3 = POH.learn(ink, plain, sp)
            pics[par] = T2; used[par] = c3
    return pics, used


def _head_shape(pics, sp, lt):
    import cv2
    T = pics["black"].get(1)
    if T is None:
        T = pics["hollow"].get(1)
    if T is None:
        T = next(iter(pics["black"].values()))
    h, w = T.shape; cy, cx = h // 2, w // 2
    row = T[cy] > 0.5; col = T[:, cx] > 0.5

    def run(v, c):
        a = b = c
        if not v[c]:
            return 0
        while a > 0 and v[a - 1]: a -= 1
        while b < len(v) - 1 and v[b + 1]: b += 1
        return b - a + 1
    hw = run(row, cx) or int(1.3 * sp)
    hh = min(run(col, cy) or int(sp), int(round(1.0 * sp)))
    g = max(1, int(round(lt)))
    M = np.zeros(T.shape, np.uint8)
    cv2.ellipse(M, (cx, cy), (hw // 2 + g, hh // 2 + g), 0, 0, 360, 1, -1)
    return {"w": hw, "h": hh, "mask": M.astype(np.float32)}


def _kind_halfwidth(Mdl, k):
    """half the page's own head width for one kind, read off its learned space picture: the ink across the centre rows"""
    ws = []
    for par, T in Mdl["pics"][k].items():
        if par != 1:
            continue        # a line picture's centre row is the staff line itself
        h = T.shape[0] // 2
        for r in range(h - 1, h + 2):
            xs_ = np.nonzero(T[r] > 0.5)[0]
            if len(xs_):
                ws.append(xs_[-1] - xs_[0] + 1)
    return float(np.median(ws)) / 2.0 if ws else None


def page_model(page: PageInk, staves: Sequence[Dict[str, Any]], sp: float) -> Optional[Dict[str, Any]]:
    """The page's own pictures of a half-note head and a black head (line, space), the oval, and each cut; None where the page gives
    no picture at all. Lone plain head boxes only say where to look; the picture is learned from their ink."""
    POH = _poh()
    glyphs = [(g["cls"], g["bbox"], g.get("conf")) for g in page.F["glyph"].values()]
    heads = [(c, b) for c, b, s in glyphs if str(c).startswith("notehead") and b and (s is None or s >= 0.25)]
    cen = [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for c, b in heads]
    lone: Dict[str, list] = {"hollow": [], "black": []}
    for i, (c, b) in enumerate(heads):
        x, y = cen[i]
        if any(j != i and abs(cen[j][0] - x) < 1.5 * sp and abs(cen[j][1] - y) < 1.5 * sp for j in range(len(cen))):
            continue
        k = "hollow" if POH.is_hollow_class(c) else ("black" if POH.is_black_class(c) else None)
        if k:
            lone[k].append((x, y))
    ink = page.ink
    lt = POH.line_thickness(ink, staves, sp)
    M: Dict[str, Any] = {"pics": {}, "used": {}, "cut": {}, "sides": {}, "lt": lt}
    for k in ("hollow", "black"):
        M["pics"][k], M["used"][k] = _learn_kind(ink, staves, lone[k], sp)
    if not M["pics"]["hollow"] or not (M["pics"]["black"] or M["pics"]["hollow"]):
        return None
    M["shape"] = _head_shape(M["pics"], sp, lt)
    rx = max(1, int(round(JIT_X_SP * sp))); ry = max(1, int(round(JIT_Y_SP * sp)))
    for k in ("hollow", "black"):
        for par, T in M["pics"][k].items():
            own = [score_place(page.inkf, T, M["shape"]["mask"], c[0], c[1], rx, ry)[0] for c in M["used"][k][par]]
            off = [score_place(page.inkf, T, M["shape"]["mask"], c[0], c[1] + d * sp / 2, rx, ry)[0]
                   for kk in ("hollow", "black") for c in M["used"][kk].get(1 - par, []) for d in (-1, 1)]
            lo = float(np.percentile(own, 10)); hi = float(np.percentile(off, 95)) if off else None
            M["cut"][(k, par)] = lo if hi is None else (lo + hi) / 2
            M["sides"]["%s/%s" % (k, "line" if par == 0 else "space")] = dict(own_p10=round(lo, 3), off_p95=None if hi is None else round(hi, 3),
                                                                              cut=round(M["cut"][(k, par)], 3), n=len(own))
    M["hollow_half_w"] = _kind_halfwidth(M, "hollow") or M["shape"]["w"] / 2.0
    rem = [page.remainder(c[0], c[1], M["shape"]["mask"])[0] for cs in M["used"]["hollow"].values() for c in cs]
    M["remainder_cut"] = REMAINDER_SHARE * float(np.median(rem)) if rem else 0.0
    return M


# ---------------------------------------------------------------- one unit


def _stems(page: PageInk, subs: Sequence[str], boxes, sp):
    """every vertical page stroke touching (or being) a head stroke of the unit, with the stem tests' answers"""
    own = set()
    for k in subs:
        own |= {o for o, px in page.F["gstrokes"].get(k, [])}
    cand = {}
    for o in own:
        for v in page.touch.get(o, set()):
            if v in page.vert:
                cand[v] = "touches"
        if o in page.vert:
            cand[o] = "is_head_stroke"
    y0 = min(b[1] for b in boxes); y1 = max(b[3] for b in boxes); hx = np.mean([(b[0] + b[2]) / 2 for b in boxes])
    bxc = [(b[0] + b[2]) / 2 for b in boxes]
    out = []
    for i, why in sorted(cand.items()):
        s = page.vert[i]; bx = s["bbox"]
        up, dn = y0 - bx[1], bx[3] - y1
        sx = (bx[0] + bx[2]) / 2.0; d = "up" if up > dn else "down"
        ends_here = (y0 - 0.5 * sp <= bx[1] <= y1 + 0.5 * sp) or (y0 - 0.5 * sp <= bx[3] <= y1 + 0.5 * sp)
        side_ok = not ((d == "up" and sx < min(bxc)) or (d == "down" and sx > max(bxc)))
        c = dict(i=i, why=why, th=s["th"], up_sp=up / sp, dn_sp=dn / sp, sx=sx, d=d, ends_here=ends_here, side_ok=side_ok,
                 w=max(1.0, bx[2] - bx[0]), dx=abs(sx - hx))
        ok, no = True, ""
        if (c["th"] or 1) > STEM_MAX_TH_SP:
            ok, no = False, "thick"
        elif max(c["up_sp"], c["dn_sp"]) < STEM_REACH_SP:
            ok, no = False, "short"
        elif not side_ok:
            if min(c["up_sp"], c["dn_sp"]) < SECOND_STEM_SHORT_SP:
                ok, no = True, "wrong_side_allowed"     # a second's stem starts AT its heads, leaving them on one side only
            else:
                ok, no = False, "wrong_side"
        c["ok"], c["no"] = ok, no
        out.append(c)
    return out


def _ask(page, Mdl, s, y, xs, rx, ry):
    yes = []
    for x, side in xs:
        best = None
        for k in ("hollow", "black"):
            T = Mdl["pics"][k].get(s % 2)
            if T is None or (k, s % 2) not in Mdl["cut"]:
                continue
            sc, bx, by = score_place(page.inkf, T, Mdl["shape"]["mask"], x, y, rx, ry)
            cut = Mdl["cut"][(k, s % 2)]
            if sc >= cut and (best is None or sc - cut > best["m"]):
                best = {"step": s, "side": side, "kind": k, "m": sc - cut, "x": bx, "y": by, "sc": sc}
        if best:
            yes.append(best)
    return yes


def _heads_on_stem(page, Mdl, lines, boxes, sp, stem, x_centre):
    """ask every line and space along ONE stem (or the unit's ink column where no stem stands): the half-note heads it carries"""
    w = Mdl["shape"]["w"]; hw = Mdl["hollow_half_w"]
    rx = max(1, int(round(JIT_X_SP * sp))); ry = max(1, int(round(JIT_Y_SP * sp)))
    if stem is None:
        xs = [(x_centre, "c")]
    else:
        sx, th, d = stem
        # the own side's head overlaps the stem; the far side's (a second's mate) stands BESIDE it, its edge at the stem's outer edge
        xs = [(sx + th / 2.0 - hw, "L"), (sx + th / 2.0 + hw, "R")] if d == "up" else [(sx - th / 2.0 - hw, "L"), (sx - th / 2.0 + hw, "R")]
    half = (lines[-1] - lines[0]) / 8.0
    ya = min(b[1] for b in boxes); yb = max(b[3] for b in boxes)
    q0 = int(np.floor((ya - lines[0]) / half)) - 1; q1 = int(np.ceil((yb - lines[0]) / half)) + 1
    yes, refused = [], []
    for s in range(q0, q1 + 1):
        y = lines[0] + s * half
        for h in _ask(page, Mdl, s, y, xs, rx, ry):
            if h["kind"] != "hollow":
                continue
            sh, kd = page.claimed_share(h["x"], h["y"], Mdl["shape"]["mask"])
            if sh > CLAIM_MOST:
                refused.append(dict(step=s, side=h["side"], why="claimed", share=round(sh, 2), by=kd)); continue
            k_, _n = page.remainder(h["x"], h["y"], Mdl["shape"]["mask"])
            if k_ < Mdl["remainder_cut"]:
                refused.append(dict(step=s, side=h["side"], why="remainder", left=int(k_), cut=round(Mdl["remainder_cut"], 1))); continue
            yes.append(h)
    kept, merged = _referee(yes, w, stem)
    kept = _side_rule(kept, stem)
    return kept, merged, refused


def _referee(yes, w, stem):
    """one head per place; two yeses a second apart are one head on the same side of a stem (the better likeness is its place), two
    notes on opposite sides"""
    kept, merged = [], []
    for h in sorted(yes, key=lambda h: -h["m"]):
        def same(k):
            if k["step"] == h["step"]:
                return True
            if abs(k["step"] - h["step"]) == 1 and abs(k["x"] - h["x"]) < 0.5 * w:
                return not (stem is not None and k["side"] != h["side"] and "c" not in (k["side"], h["side"]))
            return False
        mate = next((k for k in kept if same(k)), None)
        if mate is None:
            kept.append(h)
        else:
            merged.append(dict(step=h["step"], side=h["side"], margin=round(h["m"], 3), into=mate["step"], into_margin=round(mate["m"], 3)))
            mate.setdefault("contested", []).append(h["step"]) if h["step"] != mate["step"] else None
    return kept, merged


def _side_rule(kept, stem):
    """stem up -> heads on its left, down -> right; a head on the other side stands only as a second's mate"""
    if not stem:
        return kept
    own = "L" if stem[2] == "up" else "R"
    mates = [k for k in kept if k["side"] == own]
    return [k for k in kept if k["side"] == own or any(abs(m["step"] - k["step"]) == 1 for m in mates)]


def _ink_centre_x(ink, boxes):
    x0 = int(min(b[0] for b in boxes)); x1 = int(max(b[2] for b in boxes)); y0 = int(min(b[1] for b in boxes)); y1 = int(max(b[3] for b in boxes))
    ys, xs = np.nonzero(ink[y0:y1 + 1, x0:x1 + 1])
    return (x0 + x1) / 2 if len(xs) == 0 else x0 + float(xs.mean())


def read_unit(page: PageInk, Mdl: Dict[str, Any], subs: Sequence[str], staff: int, sp: float) -> Dict[str, Any]:
    """The half-note heads along the stems of one unit (head boxes of one cell standing together): each head's step (0 = the top line,
    8 = the bottom line, counted at the stem's own x), side and margin over the cut; refusals with how close they came."""
    boxes = [page.F["glyph"][k]["bbox"] for k in subs]
    cands = _stems(page, subs, boxes, sp)
    ok = [c for c in cands if c["ok"]]
    if any(c["no"] == "" for c in ok):
        ok = [c for c in ok if c["no"] == ""]          # a stem on the 'wrong' side only where none passes the side test
    ok.sort(key=lambda c: (0 if c["ends_here"] else 1, c["dx"]))
    walk = [c for c in ok if c["ends_here"]] or ok[:1]
    kept: List[Dict[str, Any]] = []
    merged, refused, walks = [], [], []
    if not walk:
        xc = _ink_centre_x(page.ink, boxes)
        k_, m_, r_ = _heads_on_stem(page, Mdl, page.lines_at(staff, xc), boxes, sp, None, xc)
        kept, merged, refused = k_, m_, r_
        walks.append(dict(stem=None, got=[h["step"] for h in k_]))
    else:
        for c in walk:
            st = (c["sx"], c["w"], c["d"])
            k_, m_, r_ = _heads_on_stem(page, Mdl, page.lines_at(staff, c["sx"]), boxes, sp, st, None)
            merged += m_; refused += r_
            walks.append(dict(stem=c["i"], dir=c["d"], got=[h["step"] for h in k_]))
            for h in k_:
                if not any(h["step"] == k["step"] for k in kept):      # a head reached from two stems is one head (a unison)
                    kept.append(h)
    kept.sort(key=lambda h: h["step"])
    return dict(heads=[dict(step=int(h["step"]), side=h["side"], x=round(float(h["x"]), 1), y=round(float(h["y"]), 1),
                            margin=round(float(h["m"]), 3), contested=sorted(set(h.get("contested") or ()))) for h in kept],
                merged=merged, refused=refused, walks=walks,
                stems=[dict(i=c["i"], ok=c["ok"], no=c["no"], up_sp=round(c["up_sp"], 2), dn_sp=round(c["dn_sp"], 2)) for c in cands])


# ---------------------------------------------------------------- the page


def _units(page: PageInk, sp: float) -> List[Tuple[int, List[str]]]:
    """head boxes of one cell joined by their INK into one unit: two boxes are one unit where they hold a page stroke in common (one
    head boxed twice, touching heads) or both touch one thin vertical stroke (one stem); never by box overlap or box distance"""
    POH = _poh()
    by_cell: Dict[str, List[str]] = collections.defaultdict(list)
    for k, g in page.heads.items():
        if POH.is_hollow_class(g["cls"]) or POH.is_black_class(g["cls"]):
            by_cell[k.rsplit("/", 1)[0]].append(k)
    out = []
    for cell, ks in by_cell.items():
        parts = cell.split("/")
        staff = page.staff_of.get((int(parts[2]), int(parts[3])))
        if staff is None:
            continue
        links: Dict[str, set] = {}
        for k in ks:
            own = {o for o, px in page.F["gstrokes"].get(k, [])}
            stems = set()
            for o in own:
                stems |= {v for v in page.touch.get(o, set()) if (page.vert[v]["th"] or 1) <= STEM_MAX_TH_SP}
                if o in page.vert and (page.vert[o]["th"] or 1) <= STEM_MAX_TH_SP:
                    stems.add(o)
            # a stroke two boxes both hold is one piece of ink (one head boxed twice; a stem run on into its head), unless it is another
            # mark's (a slur, a beam, a hairpin passing through both)
            links[k] = {("s", o) for o in own if o not in page.vert and not page.owner.get(o)} | {("v", v) for v in stems}
        parent = {k: k for k in ks}

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]; a = parent[a]
            return a
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                if links[a] & links[b]:
                    parent[find(a)] = find(b)
        comps: Dict[str, List[str]] = collections.defaultdict(list)
        for k in ks:
            comps[find(k)].append(k)
        for c in comps.values():
            out.append((staff, sorted(c)))
    return out


def read_page(page: PageInk, staves: Sequence[Dict[str, Any]], sp: float,
              model: Optional[Dict[str, Any]] = None) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Any]]:
    """Every hollow unit of the page: head box -> its row (`Q.HALF_NOTE_HEADS_ALONG_STEM`): the unit's boxes, the heads read, which head
    this box is (by its own ink), or why the reader is silent. Returns (rows by subject, a page summary)."""
    POH = _poh()
    Mdl = page_model(page, staves, sp) if model is None else model      # a control built from a crop passes the whole page's pictures
    summary: Dict[str, Any] = collections.Counter()
    rows: Dict[str, Dict[str, Any]] = {}
    if Mdl is None:
        summary["no_page_model"] += 1
        return rows, dict(summary)
    for staff, subs in _units(page, sp):
        hollow = [k for k in subs if POH.is_hollow_class(page.heads[k]["cls"])]
        if not hollow or len(hollow) * 2 < len(subs):
            continue
        boxes = [page.heads[k]["bbox"] for k in subs]
        summary["units"] += 1
        why = None
        lines0 = page.lines_at(staff, float(np.mean([(b[0] + b[2]) / 2 for b in boxes])))
        half0 = (lines0[-1] - lines0[0]) / 8.0
        bsteps = [((b[1] + b[3]) / 2 - lines0[0]) / half0 for b in boxes]
        if all(s < EDGE_STEPS[0] - 0.5 or s > EDGE_STEPS[1] + 0.5 for s in bsteps):
            why = WHY_BEYOND
        elif any(round(s) % 2 not in Mdl["pics"]["hollow"] for k, s in zip(subs, bsteps)
                 if EDGE_STEPS[0] - 0.5 <= s <= EDGE_STEPS[1] + 0.5 and POH.is_hollow_class(page.heads[k]["cls"])):
            why = WHY_NO_PICTURE
        res = read_unit(page, Mdl, subs, staff, sp) if why is None else dict(heads=[], merged=[], refused=[], walks=[], stems=[])
        heads = res["heads"]
        if why is None and not heads:
            why = WHY_NO_HEAD
        if why is None and len(heads) > len(subs):
            why = WHY_MORE_HEADS
        if why is None and any(not (EDGE_STEPS[0] <= h["step"] <= EDGE_STEPS[1]) for h in heads):
            why = WHY_BEYOND
        in_staff = {k: EDGE_STEPS[0] - 0.5 <= st <= EDGE_STEPS[1] + 0.5 for k, st in zip(subs, bsteps)}
        own, keeper = _which_head(page, Mdl, subs, heads, in_staff) if why is None else ({}, {})
        # a box beyond the staff stays the ledger reader's (its `head` is None: left as it is) unless its own ink is MOSTLY one head read
        # inside the staff -- that head seen again
        summary[why or "read"] += 1
        for k in subs:
            rows[k] = dict(unit=list(subs), staff=staff, heads=heads, head=own.get(k), keeper=keeper.get(own.get(k)), why=why, merged=res["merged"],
                           refused=res["refused"][:8], walks=res["walks"], stems=res["stems"])
    summary["model"] = {k: v for k, v in Mdl["sides"].items()}
    summary["hollow_half_w"] = round(float(Mdl["hollow_half_w"]), 2)
    summary["remainder_cut"] = round(float(Mdl["remainder_cut"]), 1)
    return rows, dict(summary)


def _which_head(page: PageInk, Mdl: Dict[str, Any], subs: Sequence[str], heads: Sequence[Dict[str, Any]],
                in_staff: Dict[str, bool]) -> Tuple[Dict[str, Optional[int]], Dict[int, str]]:
    """each HOLLOW box -> the read head it is (boxes identify; the ink joins): the share of the ink inside the box that lies in each head's
    oval. First every head takes the box holding the largest share of its ink (one box per head, a box inside the staff); then a box
    left over is that head seen again where at least `BOX_INK_SHARE` of its ink lies in the head's oval. A black box, and any box no head
    holds, is None: left as it is. (First: each head takes the box whose ink centre stands nearest it, among boxes with at least
    `BOX_INK_SOME` of their ink in its oval.)"""
    POH = _poh()
    M = Mdl["shape"]["mask"]; h, w = M.shape
    share: Dict[str, List[float]] = {}
    cen: Dict[str, Tuple[float, float]] = {}
    for k in subs:
        if not POH.is_hollow_class(page.F["glyph"][k]["cls"]):
            continue
        b = page.F["glyph"][k]["bbox"]
        x0, y0, x1, y1 = (int(round(v)) for v in b)
        ys, xs = np.nonzero(page.ink[max(0, y0):y1 + 1, max(0, x0):x1 + 1])
        if len(xs) == 0:
            continue
        ys = ys + max(0, y0); xs = xs + max(0, x0)
        row = []
        cen[k] = (float(xs.mean()), float(ys.mean()))
        for hd in heads:
            dx = (xs - hd["x"] + w // 2).astype(int); dy = (ys - hd["y"] + h // 2).astype(int)
            ok = (dx >= 0) & (dx < w) & (dy >= 0) & (dy < h)
            row.append(int((M[dy[ok], dx[ok]] > 0).sum()) / float(len(xs)))
        share[k] = row
    out: Dict[str, Optional[int]] = {k: None for k in subs}
    keeper: Dict[int, str] = {}
    taken = set()
    # one box per head: nearest by the centre of the ink inside the box, where the head's oval holds some of that ink
    pairs = sorted(((float(np.hypot(cen[k][0] - heads[j]["x"], cen[k][1] - heads[j]["y"])), k, j)
                    for k, row in share.items() for j, v in enumerate(row) if in_staff.get(k) and v >= BOX_INK_SOME))
    for _d, k, j in pairs:
        if j in taken or out[k] is not None:
            continue
        out[k] = j; taken.add(j); keeper[j] = k
    for k, row in share.items():
        if out[k] is None and row:
            j = int(np.argmax(row))
            if row[j] >= BOX_INK_SHARE and j in keeper:
                out[k] = j
    return out, keeper


# ---------------------------------------------------------------- filing (GATHER) and the replay


def rows_from_log(log: Any, page: int) -> List[Dict[str, Any]]:
    """the log's observation rows of one page as plain dicts, the shape a saved record holds"""
    from .record import Observation
    want = {"page_stroke", "glyph_box", "glyph_strokes", "claimed_area"}
    out = []
    for o in log.all_rows():
        if not isinstance(o, Observation) or o.quantity not in want:
            continue
        key = o.subject.to_key()
        parts = key.split("/")
        if len(parts) < 2 or parts[0] == "document" or parts[1] != str(page):
            continue
        out.append(dict(quantity=o.quantity, subject=key, value=o.value, detail=dict(o.detail or {}), score=o.score))
    return out


def read_from(pws: Any, page_map: Any, local: Dict[int, Tuple[int, int]], rows: Sequence[Dict[str, Any]]):
    """the reader on one page: its ink and staves (`pws`), the page stroke map, and the page's rows -> (rows by subject, summary)"""
    ink = (pws.page.binary == 0)
    lab = label_map(page_map, ink.shape)
    frames = staff_frames(pws, page_map)
    staff_of = {tuple(v): k for k, v in local.items()}
    page = PageInk(ink, lab, page_map.scale, rows, frames, staff_of)
    staves = [{"x0": 0.0, "x1": float(ink.shape[1]), "ys": [float(v) for v in st.line_ys]} for st in pws.staves]
    sp = float(np.median([(s["ys"][4] - s["ys"][0]) / 4.0 for s in staves]))
    return read_page(page, staves, sp)


def file_rows(log: Any, found: Dict[str, Dict[str, Any]], *, reader: str, frame: str) -> int:
    """the replay's copy of `gather.gather_half_note_heads_along_stem`'s filing (a saved record, no page gather): `Q.HALF_NOTE_HEADS_ALONG_STEM`
    on each box of a unit the reader looked at; value the step of the head the box is, `NO_HEAD` none"""
    from .record import Q, Subject
    n = 0
    for k, r in sorted(found.items()):
        hd = r.get("head")
        val = int(r["heads"][hd]["step"]) if hd is not None and not r.get("why") else NO_HEAD
        log.observe(Subject.from_key(k), Q.HALF_NOTE_HEADS_ALONG_STEM, val, reader=reader, frame=frame, **r)
        n += 1
    return n


#: the row's value where the box is no read head's (left as it is) or the reader was silent
NO_HEAD = -1000
