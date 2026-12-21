"""ROADMAP 2.608 -- A SLUR OR TIE END THE BINDER LEAVES OPEN IS READ FROM THE ARC'S OWN LINE. PATH: STAGED. PURE helpers (numpy only, no pipeline import).

Switch `OMR_ARC_OPEN_END_FROM_ITS_LINE`, default OFF (allow-list). Callers: GATHER `page_arcs.read_runs` / `gather_page_arcs` (the tip and the ink at it,
filed beside the run's old ends in `Q.PAGE_ARC`), ADJUDICATE `ownership.adjudicate_page_arc_binding` (whose note that ink is: `notes_of_page`, `witness_of_run`)
and `page_arc_bind.closest_binder` (the rule, `decide_open_end`, asked ONLY of an end the binder left open), EXPORT (an end bound only by the carried curve is
written GUESSED, `export._arc_follows_guess_index`).

THE CAUSE (Probe AK, `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`): most slur and tie ends the binder leaves open never stopped short of their note -- the
tip already touches it or stands straight over or under it. Two faults of ours hid that: GATHER's stroke runs on past the arc's own end (along a head's rim,
into a stem or accidental, into the next tie: `_extend_through_claims` carries every accepted run on through the claims for up to 4 spaces, and the run's own
`core_ends` stop where the tracker's columns stop, not where the slur's line ends); and the binder's "this end has reached its note" looks at HEADS only,
never at the note's stem or the beam where its stem meets it.

THE RULE, as a musician says it (the numbers stand beside it, never in it; each is sized from THIS arc's own stroke and the local staff space):
  * THE TIP (ours): the slur ends where its own line ends -- blank paper along it, ink more than about twice the slur's own middle thickness, or a line that
    turns sharply away and keeps turning, is not the slur. Never cut near the arc's middle.
  * REACHED (ours): the tip touches ONE note's ink -- its head, its stem, or the beam where that stem meets it -- or stands straight over or under one note's
    ink close by: that note is the end. Heads on one stem (a chord, two heads a second apart) are one note.
  * THE CARRIED CURVE (Sean 2026-12-19: *"create an imaginary extension of the slur, continuing the angle that it's at, and it will run into the correct
    note"*; 2026-12-20, asked whether the continued curve would ever point at the wrong note: *"No, trust it"*): only where the tip reached no note, the CURVE
    (never a straight line off the tip) is carried on a short way to the first note ink it meets.
  * NEVER: two notes' ink both within reach (silent: the refusal records both candidates and how close); never carried over another arc's own ink; never a
    note of another staff (silent); NEVER TO CHANGE AN END THE BINDER ALREADY BINDS (Probe AK: overriding changes 3 of 566 right ends and writes 7 wrong;
    filling only open ends changes 0); never a tie between two different pitches -- the KIND is the binder's existing rule, untouched here.
  * An end bound ONLY by the carried curve is GUESSED (blue, its candidates carried): Sean's "No, trust it" is not recorded as making it READ (DECIDED says
    nothing is built on it before a both-ways count), so it stays blue.

INK OR BOX, per value: the tip -- ink (the run's own points walked on the page raster); what the tip touches / stands over / the curve meets -- ink (the page
stroke map's own pixels, `page_strokes.PageMap.masks`); whose note that ink is -- ink (a head's own strokes, `page_stems.head_ink`, the box only says where to
look; a stem is a vertical stroke whose ink touches the head's ink, `tremolo_note.stem_ink`; a beam is a thick stroke a stem's ink touches); which member of a
chord -- the member whose ink centre is nearest the tip (ink where the page head found ink, else the box centre: a box answering, said so).

The numbers are Probe AK's, fixed on its four tune pages before its held-out count (`probe-AK/ak_frozen.py`); they are measurements, not conventions.
"""
from __future__ import annotations

import math
import os
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

import numpy as np

ENV = "OMR_ARC_OPEN_END_FROM_ITS_LINE"

#: THE TIP (Probe AK's frozen numbers)
GAP_SP = 0.15              # blank paper along the stroke longer than this ends the slur
THICK_RATIO = 2.0          # ink thicker than this many times the slur's own middle ...
THICK_ADD_SP = 0.20        # ... and at least this much thicker (the larger of the two) ...
THICK_RUN_SP = 0.5         # ... for longer than this is not the slur
TURN_DEG = 40.0            # the line turning away this sharply ...
TURN_WIN_SP = 0.5          # ... over this stretch, and again over the next, is not the slur
MIN_KEEP_SP = 0.5          # never cut within this of the stroke's middle
#: REACHED
TOUCH_SP = 0.7             # the tip touches note ink within this
OVER_SP = 2.0              # the tip stands straight over or under note ink within this
COLUMN_SP = 0.1            # half the width of the tip's column
TWO_NOTES_SP = 0.7         # a second note's ink this little farther than the first: two notes within reach, silent
#: THE CARRIED CURVE (Probe AI's)
CARRY_SP = 4.0             # how far the curve is carried
BAND_SP = 0.25             # how near the carried curve a note's ink must be
FIT_SP = 1.5               # the curve is fitted to at least this much of the stroke's end (or a third of the stroke)
#: whose note: a beam
BEAM_THICK_SP = 0.4        # a stroke at least this thick, touched by a stem, is a beam
BEAM_DX_SP = 1.0           # the stem the beam belongs to, at the tip, stands within this of the tip

#: the reason word of an end bound by the tip touching its note, standing over it, and by the carried curve
BY_TOUCH = "tip_touches_its_note"
BY_OVER = "tip_over_its_note"
BY_CARRY = "carried_curve_meets_its_note"
#: refusals (the end stays open; each records candidates and margin)
TWO_NOTES = "two_notes_in_reach"
OTHER_STAFF = "note_in_reach_on_another_staff"
NO_NOTE = "no_note_reached"
OVER_ANOTHER_ARC = "curve_meets_another_arc"
#: the blue words of a guessed end (written once, at the arc's first note) and the guess's rule name
GUESS_RULE = "arc_end_by_its_carried_curve"
GUESS_WORD = "slur end: its curve carried on"


def enabled() -> bool:
    """`OMR_ARC_OPEN_END_FROM_ITS_LINE` (ROADMAP 2.608), default OFF (allow-list: an empty value or a typo cannot switch a document onto it)."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


# ───────────────────────────── GATHER: the tip, walked on the raster ─────────────────────────────

def _resample(pts: np.ndarray) -> np.ndarray:
    out = [pts[0]]
    for p, q in zip(pts[:-1], pts[1:]):
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        n = max(1, int(d))
        for k in range(1, n + 1):
            out.append((p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n))
    return np.array(out, float)


def _thick_at(ink: np.ndarray, x: float, y: float, nx: float, ny: float, cap: int) -> int:
    """Ink across the line at (x, y) along its normal (px); 0 where the point is not on ink."""
    H, W = ink.shape

    def on(t: int) -> bool:
        xx, yy = int(round(x + nx * t)), int(round(y + ny * t))
        return 0 <= xx < W and 0 <= yy < H and bool(ink[yy, xx])
    s0 = None
    for t in (0, 1, -1, 2, -2):
        if on(t):
            s0 = t
            break
    if s0 is None:
        return 0
    a = b = s0
    while on(a - 1) and s0 - a < cap:
        a -= 1
    while on(b + 1) and b - s0 < cap:
        b += 1
    return b - a + 1


def _on_ink(raw: np.ndarray, x: float, y: float) -> bool:
    H, W = raw.shape
    xi, yi = int(round(x)), int(round(y))
    return bool(raw[max(0, yi - 1):min(H, yi + 2), max(0, xi - 1):min(W, xi + 2)].any())


def _angle(u: np.ndarray, v: np.ndarray) -> float:
    nu, nv = float(np.linalg.norm(u)), float(np.linalg.norm(v))
    if nu <= 0 or nv <= 0:
        return 0.0
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(u, v)) / (nu * nv)))))


def tip_of(pts: Sequence[Sequence[float]], core: Optional[Sequence[Sequence[float]]], ink: np.ndarray, raw: np.ndarray, sp: float
           ) -> Optional[Dict[str, Any]]:
    """THE TIP: the run's own points between its `core` ends (the reader's extension set aside), walked from the MIDDLE out on the staff-free page ink
    (`ink`, True = ink) until the slur's own line ends: blank paper on the page raster (`raw`, True = ink: a staff line is not a gap) longer than `GAP_SP`,
    ink thicker than the slur's middle (the larger of `THICK_RATIO` x and + `THICK_ADD_SP`) for longer than `THICK_RUN_SP`, or a turn of `TURN_DEG` over
    `TURN_WIN_SP` and again over the next. Never within `MIN_KEEP_SP` of the middle. Returns `{left, right, why: [left, right], thick_px, own}` (page px;
    `own` = the kept line, about one point per px) or None for a run too short to walk."""
    if sp <= 0 or not pts or len(pts) < 2:
        return None
    p = np.array([[float(a[0]), float(a[1])] for a in pts], float)
    if core and len(core) == 2:
        p = p[(p[:, 0] >= float(core[0][0]) - 0.5) & (p[:, 0] <= float(core[1][0]) + 0.5)]
    if len(p) < 2:
        return None
    q = _resample(p)
    n = len(q)
    w = max(2, int(0.25 * sp))
    tang = np.array([q[min(n - 1, i + w)] - q[max(0, i - w)] for i in range(n)], float)
    tang /= np.maximum(1e-6, np.linalg.norm(tang, axis=1))[:, None]
    cap = int(2 * sp)
    th = np.array([_thick_at(ink, q[i, 0], q[i, 1], -tang[i, 1], tang[i, 0], cap) for i in range(n)])
    on = np.array([_on_ink(raw, q[i, 0], q[i, 1]) for i in range(n)])
    mid = th[n // 4: 3 * n // 4]
    mid = mid[mid > 0]
    T = float(np.median(mid)) if len(mid) else (float(np.median(th[th > 0])) if (th > 0).any() else 3.0)
    lim = max(THICK_RATIO * T, T + THICK_ADD_SP * sp)
    m = n // 2
    keep = int(MIN_KEEP_SP * sp)
    ends, whys = [], []
    for sg in (-1, 1):
        last, gap, fat, why = m, 0, 0, "end_of_stroke"
        i = m
        while 0 <= i + sg < n:
            i += sg
            far = abs(i - m) > keep
            if not on[i]:
                gap += 1
                if far and gap > GAP_SP * sp:
                    why = "blank_paper"
                    break
                continue
            gap = 0
            if th[i] > lim:
                fat += 1
                if far and fat > THICK_RUN_SP * sp:
                    why = "thicker_than_the_slur"
                    break
                continue
            fat = 0
            j = i + sg * int(TURN_WIN_SP * sp)
            k0 = i - sg * int(1.0 * sp)
            if far and 0 <= j < n and 0 <= k0 < n:
                d1, d2 = q[i] - q[k0], q[j] - q[i]
                j2 = j + sg * int(TURN_WIN_SP * sp)
                d3 = q[j2] - q[j] if 0 <= j2 < n else d2
                if _angle(d1, d2) > TURN_DEG and _angle(d1, d3) > TURN_DEG:
                    last, why = i, "turns_away"
                    break
            last = i
        ends.append(last)
        whys.append(why)
    a, b = sorted(ends)
    own = q[a:b + 1]
    if len(own) < 2:
        return None
    return {"left": [round(float(own[0, 0]), 1), round(float(own[0, 1]), 1)], "right": [round(float(own[-1, 0]), 1), round(float(own[-1, 1]), 1)],
            "why": list(whys) if ends[0] <= ends[1] else list(reversed(whys)), "thick_px": round(T, 2), "own": own}


# ───────────────────────────── GATHER: the ink at the tip, in the page stroke map's own pixels ─────────────────────────────

def label_image(masks: Sequence[Tuple[np.ndarray, int, int]], shape: Tuple[int, int]) -> np.ndarray:
    """The page stroke map's ordinals per pixel, in its own reduced frame (`PageMap.masks`: `(mask, x0, y0)`); -1 = no stroke."""
    lab = np.full(shape, -1, np.int32)
    H, W = shape
    for i, (m, x0, y0) in enumerate(masks):
        if m is None or m.size == 0:
            continue
        h, w = m.shape
        y1, x1 = min(H, y0 + h), min(W, x0 + w)
        if y1 <= y0 or x1 <= x0:
            continue
        sub = lab[y0:y1, x0:x1]
        sub[m[:y1 - y0, :x1 - x0].astype(bool)] = i
    return lab


def _own_dist(own: np.ndarray, X0: int, Y0: int, w: int, h: int) -> np.ndarray:
    yy, xx = np.mgrid[Y0:Y0 + h, X0:X0 + w]
    d = np.full((h, w), 1e9)
    for px, py in own[::2]:
        d = np.minimum(d, (xx - px) ** 2 + (yy - py) ** 2)
    return np.sqrt(d)


def _fit(own: np.ndarray, side: str, sp: float) -> Tuple[np.ndarray, Optional[np.ndarray]]:
    span = own[-1, 0] - own[0, 0]
    if side == "left":
        tip = own[0]
        seg = own[own[:, 0] <= tip[0] + max(FIT_SP * sp, span / 3.0)]
    else:
        tip = own[-1]
        seg = own[own[:, 0] >= tip[0] - max(FIT_SP * sp, span / 3.0)]
    if len(seg) < 3 or np.ptp(seg[:, 0]) < 2:
        return tip, None
    return tip, np.polyfit(seg[:, 0] - tip[0], seg[:, 1], 2 if len(seg) >= 4 else 1)


def ink_at_tip(tip: Dict[str, Any], lab: np.ndarray, scale: float, sp_page: float, others: Sequence[np.ndarray] = ()) -> Dict[str, Any]:
    """What ink stands at each of the two tips (`tip_of`), named by its page stroke ordinal -- never what note it is (ADJUDICATE says that). Per side:
      `touch`: `[[ordinal, gap_spaces]]`, every stroke whose ink lies within `TOUCH_SP` of the tip, the slur's own ink set aside (nearest first);
      `over`: `[[ordinal, gap_spaces, "up"|"down"]]`, in each pixel column of the tip's column (`COLUMN_SP` each side) the FIRST ink straight above and
      straight below it within `OVER_SP`, the slur's own set aside;
      `carry`: `[[ordinal, spaces_along]]`, the strokes whose ink lies within `BAND_SP` of the CURVE carried on past the tip (a parabola fitted to the
      stroke's end, `FIT_SP` or a third of it), in the order the curve meets them, up to `CARRY_SP`; `carry_stop` = the distance at which the carried
      curve meets another arc's own line (`others`: the page's other runs' points, page px), where the carry ends.
    The test is on the map's own pixels (`lab`, reduced frame, `scale` = reduced px per page px)."""
    own = tip["own"] * scale
    sp = sp_page * scale
    T = float(tip.get("thick_px") or 3.0) * scale
    mine_r = T / 2.0 + 1.5
    H, W = lab.shape
    oth = [o * scale for o in others if o is not None and len(o)]
    out: Dict[str, Any] = {}
    for side in ("left", "right"):
        t = own[0] if side == "left" else own[-1]
        tx, ty = float(t[0]), float(t[1])
        near = own[np.abs(own[:, 0] - tx) < 3 * sp]
        # touch
        R = TOUCH_SP * sp
        rr = int(R) + 1
        X0, Y0 = max(0, int(round(tx)) - rr), max(0, int(round(ty)) - rr)
        X1, Y1 = min(W, int(round(tx)) + rr + 1), min(H, int(round(ty)) + rr + 1)
        touch: Dict[int, float] = {}
        if X1 > X0 and Y1 > Y0:
            win = lab[Y0:Y1, X0:X1]
            dd = _own_dist(near if len(near) else own, X0, Y0, X1 - X0, Y1 - Y0)
            yy, xx = np.mgrid[Y0:Y1, X0:X1]
            dt = np.hypot(xx - tx, yy - ty)
            sel = (win >= 0) & (dd > mine_r) & (dt <= R)
            for o, g in zip(win[sel].tolist(), dt[sel].tolist()):
                if o not in touch or g < touch[o]:
                    touch[o] = g
        # over / under
        over: List[List[Any]] = []
        cw = max(1, int(round(COLUMN_SP * sp)))
        for sg, word in ((-1, "up"), (1, "down")):
            for x in range(int(round(tx)) - cw, int(round(tx)) + cw + 1):
                if not (0 <= x < W):
                    continue
                for k in range(0, int(OVER_SP * sp) + 1):
                    y = int(round(ty)) + sg * k
                    if not (0 <= y < H):
                        break
                    o = int(lab[y, x])
                    if o < 0:
                        continue
                    if len(near) and float(np.min(np.hypot(near[:, 0] - x, near[:, 1] - y))) <= mine_r:
                        continue
                    over.append([o, round(k / sp, 3), word])
                    break
        # the carried curve
        carry: List[List[Any]] = []
        stop = None
        tip_pt, c = _fit(own, side, sp)
        if c is not None:
            sg = -1 if side == "left" else 1
            seen: Set[int] = set()
            band = BAND_SP * sp
            for k in range(1, int(CARRY_SP * sp)):
                x = int(round(tip_pt[0] + sg * k))
                if not (0 <= x < W):
                    break
                y = float(np.polyval(c, x - tip_pt[0]))
                if not (0 <= y < H):
                    break
                if oth and stop is None:
                    for o_ in oth:
                        close = o_[np.abs(o_[:, 0] - x) <= 1.0]
                        if len(close) and float(np.min(np.abs(close[:, 1] - y))) <= mine_r:
                            stop = round(k / sp, 3)
                            break
                if stop is not None:
                    break
                ya, yb = max(0, int(math.floor(y - band))), min(H, int(math.ceil(y + band)) + 1)
                for o in lab[ya:yb, x].tolist():
                    if o >= 0 and o not in seen:
                        seen.add(o)
                        carry.append([int(o), round(k / sp, 3)])
        out[side] = {"touch": [[int(o), round(g / sp, 3)] for o, g in sorted(touch.items(), key=lambda kv: kv[1])][:8],
                     "over": over[:16], "carry": carry[:12], "carry_stop": stop}
    return out


# ───────────────────────────── ADJUDICATE: whose note that ink is ─────────────────────────────

def notes_of_page(strokes: Dict[int, Dict[str, Any]], heads: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """The page's note ink, from the page stroke map (`Q.PAGE_STROKE`: `{ordinal: {kind, box, touches, thickness}}`) and its heads (`[{members, rep, box,
    strokes}]`, the head claims and the notehead boxes no claim holds -- `adjudicators/tremolo_binding`'s construction). A head's ink is
    `page_stems.head_ink`'s; a stem is a vertical stroke (with the strokes on its line, `tremolo_note.stem_ink`) whose ink touches a head's ink; a NOTE is
    the heads on one stem (a chord, two heads a second apart), or a head on no stem. Returns `{"owner": {ordinal: head index}, "stem_of": {ordinal: stem
    id}, "stem_heads": {stem id: [head index]}, "note_of_head": {head index: note id}, "keys": {note id: [glyph keys]}, "touch": ..., "strokes": ...,
    "heads": ...}`."""
    from .page_stems import head_ink
    from .tremolo_note import stem_ink
    touch: Dict[int, Set[int]] = {}
    for o, s in strokes.items():
        for j, *_r in (s.get("touches") or ()):
            touch.setdefault(int(o), set()).add(int(j))
            touch.setdefault(int(j), set()).add(int(o))
    hs = [{"id": i, "box": h["box"], "strokes": [int(o) for o in (h.get("strokes") or ())]} for i, h in enumerate(heads) if h.get("box")]
    ink = head_ink(hs, strokes, {})
    owner: Dict[int, Set[int]] = {}
    for i, mine in ink.items():
        for o in mine:
            owner.setdefault(int(o), set()).add(int(i))
    stem_of: Dict[int, int] = {}
    stem_heads: Dict[int, List[int]] = {}
    for o, s in strokes.items():
        if s.get("kind") != "vertical" or o in stem_of or o in owner:
            continue
        grp = stem_ink(o, strokes, touch)
        sid = min(grp)
        on: Set[int] = set()
        for g in grp:
            for j in touch.get(g, set()) | {g}:
                on |= owner.get(j, set())
        for g in grp:
            stem_of[int(g)] = sid
        stem_heads[sid] = sorted(on)
    note_of_head: Dict[int, str] = {}
    keys: Dict[str, List[str]] = {}
    for sid, hl in stem_heads.items():
        if not hl:
            continue
        nid = "stem:%d" % sid
        # a head on two stems (a unison of two voices) stays its own note: never two voices joined into one
        for i in hl:
            if i in note_of_head and note_of_head[i] != nid:
                note_of_head[i] = "head:%d" % i
            else:
                note_of_head.setdefault(i, nid)
    for i, h in enumerate(heads):
        note_of_head.setdefault(i, "head:%d" % i)
    for i, nid in note_of_head.items():
        keys.setdefault(nid, [])
        for k in heads[i].get("members") or ():
            if k not in keys[nid]:
                keys[nid].append(str(k))
    return {"owner": owner, "stem_of": stem_of, "stem_heads": stem_heads, "note_of_head": note_of_head, "keys": keys, "touch": touch,
            "strokes": strokes, "heads": heads}


def note_of_ink(notes: Dict[str, Any], ordinal: int, tip_x: float, sp: float) -> Optional[Tuple[str, str]]:
    """`(note id, how)` for one stroke of ink: `head` (a head's own ink), `stem` (a stem's ink whose stem touches a head), `beam` (a thick stroke that
    the stem of a note standing within `BEAM_DX_SP` of the tip touches); None for any other ink (an accidental, a dot, a letter, another arc)."""
    o = int(ordinal)
    own = notes["owner"].get(o)
    if own:
        ns = {notes["note_of_head"][i] for i in own}
        return (next(iter(ns)), "head") if len(ns) == 1 else None
    sid = notes["stem_of"].get(o)
    if sid is not None:
        hl = notes["stem_heads"].get(sid) or []
        ns = {notes["note_of_head"][i] for i in hl}
        return (next(iter(ns)), "stem") if len(ns) == 1 else None
    s = notes["strokes"].get(o)
    if s is None or s.get("kind") == "vertical":
        return None
    if float(s.get("thickness") or 0.0) < BEAM_THICK_SP:
        return None
    best = None
    for j in notes["touch"].get(o, ()):
        sid = notes["stem_of"].get(j)
        if sid is None:
            continue
        b = notes["strokes"][j]["box"]
        dx = abs((b[0] + b[2]) / 2.0 - tip_x)
        if dx <= BEAM_DX_SP * sp and (best is None or dx < best[0]):
            best = (dx, sid)
    if best is None:
        return None
    hl = notes["stem_heads"].get(best[1]) or []
    ns = {notes["note_of_head"][i] for i in hl}
    return (next(iter(ns)), "beam") if len(ns) == 1 else None


def witness_of_run(ink: Dict[str, Any], notes: Dict[str, Any], tips: Dict[str, Any], sp: float) -> Dict[str, Any]:
    """Each side's ink at the tip (`ink_at_tip`'s `touch` / `over` / `carry`) turned into the notes it is: `{side: {"touch": [[gap, note, how]], "over":
    [[gap, note, how]], "carry": [[along, note, how]], "carry_stop": ..., "tip": [x, y]}}` -- each note once, nearest first; `keys` = `{note: [glyph
    keys]}` for every note named."""
    out: Dict[str, Any] = {"keys": {}}
    for side in ("left", "right"):
        w = (ink or {}).get(side) or {}
        tip = (tips or {}).get(side)
        if not tip:
            continue
        tx = float(tip[0])
        res: Dict[str, Any] = {"tip": tip, "carry_stop": w.get("carry_stop")}
        for part in ("touch", "over", "carry"):
            best: Dict[str, Tuple[float, str]] = {}
            for item in w.get(part) or ():
                got = note_of_ink(notes, int(item[0]), tx, sp)
                if got is None:
                    continue
                nid, how = got
                g = float(item[1])
                if nid not in best or g < best[nid][0]:
                    best[nid] = (g, how)
                out["keys"][nid] = list(notes["keys"].get(nid) or ())
            res[part] = sorted([[round(g, 3), nid, how] for nid, (g, how) in best.items()])
        out[side] = res
    return out


# ───────────────────────────── the rule, at the binder, for an end it left open ─────────────────────────────

def decide_open_end(w: Dict[str, Any], keys: Dict[str, List[str]], home_keys: Set[str]) -> Dict[str, Any]:
    """THE RULE (module doc) on one open end's witness (`witness_of_run`'s side). Returns `{"note": id, "by": BY_*, "gap_spaces": g}` or
    `{"refused": why, "candidates": [...], "margin_spaces": m}`. A note none of whose heads is of the arc's own staff (`home_keys`) is another staff's: the
    end stays open (silent), never bound there."""
    def first(part: str) -> Optional[Dict[str, Any]]:
        cs = w.get(part) or []
        if not cs:
            return None
        if part != "carry" and len(cs) > 1 and cs[1][0] - cs[0][0] < TWO_NOTES_SP:
            return {"refused": TWO_NOTES, "candidates": [c[1] for c in cs[:3]], "margin_spaces": round(cs[1][0] - cs[0][0] - TWO_NOTES_SP, 3), "part": part}
        g, nid, how = cs[0]
        if not set(keys.get(nid) or ()) & home_keys:
            return {"refused": OTHER_STAFF, "candidates": [nid], "margin_spaces": None, "part": part}
        return {"note": nid, "by": BY_TOUCH if part == "touch" else BY_OVER if part == "over" else BY_CARRY, "gap_spaces": g, "how": how}
    for part in ("touch", "over"):
        r = first(part)
        if r is not None:
            return r
    cs = w.get("carry") or []
    stop = w.get("carry_stop")
    if cs and stop is not None and float(cs[0][0]) >= float(stop):
        return {"refused": OVER_ANOTHER_ARC, "candidates": [cs[0][1]], "margin_spaces": round(float(stop) - float(cs[0][0]), 3)}
    r = first("carry")
    if r is not None:
        return r
    return {"refused": NO_NOTE, "candidates": [], "margin_spaces": None}


def member_nearest(note_keys: Sequence[str], heads: Sequence[Dict[str, Any]], usable: Any, tip: Sequence[float]) -> Optional[Dict[str, Any]]:
    """The binder's head (of the arc's own staff, usable) of the note whose ink centre (else its box centre) stands nearest the tip."""
    ks = set(note_keys)
    cand = [h for h in heads if not h.get("tip") and h["key"] in ks and (usable is None or usable(h["key"]))]
    if not cand:
        return None
    tx, ty = float(tip[0]), float(tip[1])

    def d(h: Dict[str, Any]) -> float:
        cx = float(h.get("ink_cx") if h.get("ink_cx") is not None else h["cx"])
        cy = float(h.get("ink_cy") if h.get("ink_cy") is not None else h["cy"])
        return math.hypot(cx - tx, cy - ty)
    return min(cand, key=d)


ASKED_NOT = ("edge",)


def fill_open_ends(b: Dict[str, Any], d: Dict[str, Any], heads: Sequence[Dict[str, Any]], usable: Any) -> Dict[str, Any]:
    """`page_arc_bind.closest_binder`'s result `b`, each end it left OPEN (`unbound`, not the system's edge) asked by the rule; an end it bound is never
    touched. `d["open_ends"]` is `witness_of_run`'s witness for the run's own two ends (an end that is a cut piece's inner end has none). An end the rule
    binds is `{"head", "by_rule", "open_end": BY_*, "open_end_gap_spaces", "was": <the refusal>, "candidates_was": ...}`; one it refuses keeps its refusal
    and gains `open_end_refused`. Never both ends on one note."""
    wit = d.get("open_ends") or {}
    keys = wit.get("keys") or {}
    home_keys = {h["key"] for h in heads if not h.get("tip")}
    for s_ in ("left", "right"):
        e = b.get(s_) or {}
        if e.get("head") is not None or not e.get("unbound") or any(e.get(k) for k in ASKED_NOT):
            continue
        w = wit.get(s_)
        if not w:
            continue
        r = decide_open_end(w, keys, home_keys)
        if r.get("note") is None:
            b[s_] = dict(e, open_end_refused=r.get("refused"), open_end_candidates=r.get("candidates"), open_end_margin_spaces=r.get("margin_spaces"))
            continue
        hd = member_nearest(keys.get(r["note"]) or (), heads, usable, w.get("tip") or [0, 0])
        if hd is None:
            b[s_] = dict(e, open_end_refused="note_not_usable", open_end_candidates=[r["note"]])
            continue
        o_ = b.get("right" if s_ == "left" else "left") or {}
        if o_.get("head") is not None and (o_["head"] == hd["key"] or (hd.get("head_id") and hd.get("head_id") == next(
                (h.get("head_id") for h in heads if h["key"] == o_["head"]), None))):
            b[s_] = dict(e, open_end_refused="other_end_on_this_note", open_end_candidates=[hd["key"]])
            continue
        b[s_] = {"head": hd["key"], "by_rule": True, "open_end": r["by"], "open_end_how": r.get("how"), "open_end_gap_spaces": r.get("gap_spaces"),
                 "was": e.get("unbound"), "candidates_was": e.get("candidates"), "tip": w.get("tip")}
    return b


def guessed_sides(entry: Dict[str, Any]) -> List[str]:
    """The ends of a written run bound ONLY by the carried curve (GUESSED, blue)."""
    filled = entry.get("open_end") or {}
    return [s_ for s_ in ("left", "right") if filled.get(s_) == BY_CARRY]
