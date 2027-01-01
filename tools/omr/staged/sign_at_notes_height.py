"""ROADMAP 2.751 -- THE SIGN BEFORE EACH NOTE OF A CHORD, READ AT THAT NOTE'S OWN HEIGHT WITH THE STAFF LINES LEFT IN
(switch `OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT`, default ON 2027-01-01: switched off nothing is filed and the written file is what it was).

CONVENTION ASSUMED: each sharp, flat or natural printed before a chord belongs to the note of the chord level with it.
WHAT WOULD FALSIFY IT: a stack of signs on our plates where a sign stands at the height of no note of its chord.
NOT CONFIRMED by Sean (the Brahms stacks looked at agree).

PATH: STAGED. GATHER `measure_page` (called inside `sign_before_note_ink.gather_signs_before_notes`, after every page-wide mark is claimed) files one
`Q.SIGN_AT_NOTES_HEIGHT_INK` row per note of a column of two or more heads: every place left of the chord where a sign's uprights fit at that
note's height. ADJUDICATE `adjudicate_sign_at_notes_height` reads the stem's notes TOGETHER (`read_chord`). EVALUATE
`consequences.narrow_sign_at_notes_height` opens the note's spelling, INFER `choose_sign_at_notes_height` chooses the sign, EXPORT writes it blue.

THE CAUSE IT ANSWERS (Probes EG, EH): the signs of a chord touch, or stand inside one box, so a reader that asks "what is this blob" gets two
signs in one or none; the strokes are clean, but only at the right note's height, and with the staff lines rubbed out an upright is lost.

THE RULE, as a musician says it: look left from each note of the chord, at that note's own height; the sign standing there is that note's sign. A
flat is one upright standing tall above the note with a small bowl at its foot that falls away; a natural is two uprights, the left one going up
and the right one going down; a sharp is two uprights that both go up and down.
NEVERS: never one sign to two notes (one upright serves one sign, and a sign that fits another note of the chord better, at that note's height, is
not this note's); never a sign from a rest, a dynamic, a word, the key signature, the clef, the meter, a barline or the note before; never a sharp or natural from the
two edges of one stroke; never over a sign read from its own ink for this note alone; never a note that shares no stem with another; never
plain -- every reading is a GUESS (blue) with both spellings; seen and not told apart, the note keeps its spelling and is blue with the signs it could be.

INK AND BOX ([4.9]): kind -- INK (how far each upright runs up and down from the note's height, on the raw page); place -- INK (the
uprights' own columns); owner -- INK (the height of the note, its line or space on the five lines at its own x; the notes of a chord by the
stem their ink touches, `Q.NOTE_STEM_AT`). A BOX only says where to look: the right end of the search is the chord's left edge.
THE NUMBERS ([4.7]): every one is in staff spaces or in the spread of this page's own signs and was tuned on our two plates, so none
DECIDES: a reading is NARROWED and written blue.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

ENV = "OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT"
DECIDER = "narrow_sign_at_notes_height"
REASON_OPEN = "another_sign_stands_level_with_this_note"
REASON_FOLLOWS = "follows_a_sign_level_with_its_note"
REASONS = (REASON_OPEN, REASON_FOLLOWS)
INFER_REASON = "the_sign_level_with_the_note"
RULE_WORDS = ("each sign before a chord belongs to the note level with it: the sign standing at this note's own height is written, blue, with the "
              "spelling it had beside it")
ALTERATION_OF_KIND = {"sharp": "#", "flat": "b", "natural": "natural"}

KINDS = ("flat", "natural", "sharp")
#: how far a sign's uprights run up and down from its note's height, in staff spaces, as engraving fonts draw them: the shape every page starts from
START = {"natural": dict(L=(1.7, .9), R=(.9, 1.7), d=.6), "sharp": dict(L=(1.35, 1.4), R=(1.5, 1.25), d=.5), "flat": dict(L=(1.95, .7), R=None, d=0.0)}
START_SPREAD = (.2, .15)
SPREAD_MAX = 0.3        # a page whose own examples of a kind differ by more than this is no guide for it: the starting shape stands
EXAMPLES_MIN = 3
LEFT, RIGHT = 3.2, 0.05     # how far left of the chord a sign is looked for
HALF = 3.6
BRIDGE = 0.42               # an upright broken by less than this is one upright
KEEP = 9.0                  # a fit worse than this is not filed
ACCEPT, MARGIN = 6.0, 2.0   # the uprights are this close to the kind's, and the next kind this much worse: NARROWS (the note is written blue)
SAME_X = 0.13
NEAR_X = 0.25               # uprights nearer than this are one sign's
COLUMN = 1.35               # heads nearer than this stand in one column
UPPER_INK_MAX = 0.4         # a flat has nothing at its upper right: more ink there than this and it is a broken natural or sharp
#: page-wide marks a sign never stands to the left of (claimed by an earlier reader, [3.4])
LIMIT_OWNERS = ("barline", "leading_column", "clef", "key_signature", "meter", "bracket")
#: marks whose ink is never a sign's: looked past where they stand at the note's height
BARRED_CLASSES = ("rest8th", "rest16th", "rest32nd", "rest64th", "restQuarter")


def enabled() -> bool:
    """`OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT` (ROADMAP 2.751), ON by default since 2027-01-01 (Sean's standing rule of 2026-12-31); 0/false/no/off turns it off."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _reach(m: np.ndarray, sp: float) -> np.ndarray:
    z = ~m
    return np.where(z.any(0), z.argmax(0), m.shape[0]) / sp


def _bridged(m: np.ndarray, sp: float) -> np.ndarray:
    G = int(round(BRIDGE * sp))
    out = np.zeros(m.shape[1])
    for x in range(m.shape[1]):
        r = np.nonzero(m[:, x])[0]
        if not len(r) or r[0] > G:
            continue
        j = np.nonzero(np.diff(r) > G + 1)[0]
        out[x] = (r[j[0]] if len(j) else r[-1]) / sp
    return out


def _widen(a: np.ndarray, c: int) -> np.ndarray:
    w = a.copy()
    for d in range(1, c + 1):
        w[:, d:] |= a[:, :-d]
        w[:, :-d] |= a[:, d:]
    return w


def profile(ink: np.ndarray, staff: np.ndarray, sp: float, left: float, y: float, rests: Sequence[Sequence[float]] = ()) -> Optional[Dict[str, Any]]:
    """PURE. The columns of ink just left of a chord, each measured up and down from ONE note's own height `y`, in staff spaces."""
    H, W = ink.shape
    yy, h, c = int(round(y)), int(HALF * sp), max(1, int(round(0.06 * sp)))
    x0, x1 = max(0, int(left - LEFT * sp)), min(W, int(left + RIGHT * sp))
    if x1 - x0 < 4 or yy < 0 or yy >= H:
        return None
    a = np.zeros((2 * h + 1, x1 - x0), bool)
    st = np.zeros_like(a)
    ya, yb = max(0, yy - h), min(H, yy + h + 1)
    a[ya - yy + h: yb - yy + h] = ink[ya:yb, x0:x1]
    st[ya - yy + h: yb - yy + h] = staff[ya:yb, x0:x1]
    w = _widen(a, c)
    b = _widen(a & ~st, c)
    k = int(.3 * sp)
    core = a[h - k: h + k + 1].mean(0)
    b2 = _widen(a & ~st, max(1, int(.06 * sp)))
    bare = a & ~st
    xs = np.arange(x0, x1)
    rest = np.zeros(x1 - x0, bool)
    for r in rests:
        if r[1] - .5 * sp <= y <= r[3] + .5 * sp and left - LEFT * sp < r[2] <= left + .1 * sp:
            rest |= (xs >= r[0] - .05 * sp) & (xs <= r[2] + .05 * sp)
    on = (core >= .6) & ~rest                                                    # another mark's columns hold no sign's upright
    return dict(px=xs, x=(xs - left) / sp, on=on, U=np.where(on, _reach(w[:h + 1][::-1], sp), 0.), D=np.where(on, _reach(w[h:], sp), 0.),
                Ub=np.where(rest, 0., _bridged(b[:h + 1][::-1], sp)), Db=np.where(rest, 0., _bridged(b[h:], sp)), F=b2[h + int(.95 * sp): h + int(1.95 * sp)].sum(0) / sp,
                T=bare[h - int(1.3 * sp): h - int(.62 * sp)].sum(0) / sp)


def _err(p: Dict[str, Any], m: Sequence[float], s: Sequence[float]) -> np.ndarray:
    """How far each column's reach is from an upright's, in spreads: the unbroken ink, or (one spread worse) the ink with a break bridged and the staff lines set aside."""
    a = np.where(p["on"], np.abs(p["U"] - m[0]) / s[0] + np.abs(p["D"] - m[1]) / s[1], 99.)
    return np.minimum(a, np.abs(p["Ub"] - m[0]) / s[0] + np.abs(p["Db"] - m[1]) / s[1] + 1.0)


def fits(p: Dict[str, Any], shapes: Dict[str, Dict[str, Any]], lim: float = -9.0, keep: float = KEEP) -> Dict[str, List[List[float]]]:
    """{kind: [[cost, left upright px, right upright px or None], ...]} -- every place left of the chord where a kind's uprights fit at this height."""
    x, lo = p["x"], max(-2.7, lim - .02)
    out: Dict[str, List[List[float]]] = {k: [] for k in KINDS}
    step = x[1] - x[0]
    # flat: one upright, long above, a real bowl at its right that falls away
    M = shapes["flat"]
    on, U, D, Ub, Db = p["on"], p["U"], p["D"], p["Ub"], p["Db"]
    e = _err(p, M["L"], M["sL"])
    for i in np.nonzero((x >= lo) & (x <= -.25) & (e <= keep))[0]:
        m = (x >= x[i] + .3) & (x <= x[i] + .85) & (x < -.03)
        if not m.any():
            continue
        ok = (U[m] <= 1.05) & (D[m] <= .85) & on[m] & (U[m] + D[m] >= .45)
        c = e[i] + (0 if ok.sum() * step >= .08 else 8)
        m2 = m & (x <= x[i] + .75)
        if ((Db[m] >= 1.15) & (Db[m] <= 2.6)).any() or (p["F"][m2] >= .22).any():
            c += 6
        if ((Ub[m] >= 1.15) & (Ub[m] <= 2.6)).any():
            c += 3
        if (on[m2] & (U[m2] >= .95) & (D[m2] >= .6)).any():
            c += 6
        up = (x >= x[i] + .3) & (x < x[i] + .8)
        if up.any() and p["T"][up].max() > UPPER_INK_MAX:
            c += 4
        if c <= keep:
            out["flat"].append([float(c), int(p["px"][i]), None])
    t = np.where(p["on"], p["U"] + p["D"], 0.)
    for kind in ("natural", "sharp"):
        M = shapes[kind]
        e1, e2 = _err(p, M["L"], M["sL"]), _err(p, M["R"], M["sR"])
        for i in np.nonzero((x >= lo) & (x <= -.25) & (e1 <= keep))[0]:
            for j in np.nonzero((x >= x[i] + M["d"] - .22) & (x <= x[i] + M["d"] + .22) & (x < -.03))[0]:
                c = e1[i] + e2[j]
                if c > keep:
                    continue
                low = min(t[i], t[j]) if min(t[i], t[j]) > 0 else 1.8
                if (t[i + 1:j] < min(1.7, .8 * low)).any():                  # two strokes, not two edges of one
                    out[kind].append([float(c), int(p["px"][i]), int(p["px"][j])])
    return out


def starting_shapes() -> Dict[str, Dict[str, Any]]:
    return {k: dict(START[k], sL=START_SPREAD, sR=START_SPREAD, n=0) for k in KINDS}


def learn(examples: Sequence[Tuple[str, Dict[str, Any], float]]) -> Dict[str, Dict[str, Any]]:
    """The reach of each sign's uprights as THIS page prints them, from its own named single signs: [(kind, profile, lim)]."""
    shapes = starting_shapes()
    for _ in range(2):
        new = dict(shapes)
        for k in KINDS:
            F = []
            for kind, p, lim in examples:
                if kind != k:
                    continue
                got = fits(p, shapes, lim)[k]
                if not got:
                    continue
                c, a, b = min(got, key=lambda g: g[0])
                if c > 8:
                    continue
                ia = int(a - p["px"][0])
                r = [p["U"][ia], p["D"][ia]]
                if b is not None:
                    ib = int(b - p["px"][0])
                    r += [p["U"][ib], p["D"][ib], p["x"][ib] - p["x"][ia]]
                F.append(r)
            if len(F) < EXAMPLES_MIN:
                continue
            A = np.array(F)
            md = np.median(A, 0)
            s = np.maximum(1.48 * np.median(np.abs(A - md), 0), .1)
            new[k] = dict(L=tuple(md[:2]), sL=tuple(s[:2]), R=None if k == "flat" else tuple(md[2:4]), sR=None if k == "flat" else tuple(s[2:4]),
                          d=0. if k == "flat" else float(md[4]), n=len(F))
        shapes = new
    first = starting_shapes()
    return {k: (first[k] if shapes[k]["n"] and max(tuple(shapes[k]["sL"]) + tuple(shapes[k]["sR"] or ())) > SPREAD_MAX else shapes[k]) for k in KINDS}


def thin(got: Dict[str, List[List[float]]], sp: float) -> Dict[str, List[List[Any]]]:
    """The best fit of each place (one per tenth of a space of each upright), so a row stays small."""
    out: Dict[str, List[List[Any]]] = {}
    for k, v in got.items():
        best: Dict[Tuple[int, int], List[Any]] = {}
        for c, a, b in v:
            q = (int(a / (.1 * sp)), int((b or 0) / (.1 * sp)))
            if q not in best or c < best[q][0]:
                best[q] = [round(c, 2), a, b]
        if best:
            out[k] = sorted(best.values(), key=lambda g: (g[0], g[1]))
    return out


def key_areas(areas: Sequence[Sequence[float]]) -> List[Sequence[float]]:
    """Of two readings of one printed key signature the NARROWER stands: a run of boxes may take in the first chord's own flats."""
    out: List[Sequence[float]] = []
    for a in sorted(areas, key=lambda a: a[2] - a[0]):
        if not any(a[0] < b[2] and b[0] < a[2] for b in out):
            out.append(a)
    return out


def y_of(head: Mapping[str, Any], place: int) -> float:
    return head["top"] + place * head["sp"] / 2


def measure_page(ink: np.ndarray, staff: np.ndarray, heads: Sequence[Dict[str, Any]], signs: Sequence[Tuple[str, float, float, str]],
                 limits: Sequence[Tuple[str, Sequence[float]]], barred: Sequence[Sequence[float]]) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Any]]:
    """PURE (GATHER). `heads`: [{key, staff, cell, box, place, lines, by_ink}] of the page; `signs`: the page's own signs, named by the ink layer's whole shape
    [(kind, cx, cy, staff)], which teach the page's shapes; `limits`: [(staff key, area)] of the marks a sign never stands left of; `barred`: the
    boxes of rests, dynamics and words. Returns (one row per head of a column of two or more, the census). Decides nothing."""
    from .head_place_ink import local_lines
    for h in heads:
        sp0 = (h["lines"][-1] - h["lines"][0]) / 4
        h["x"] = (h["box"][0] + h["box"][2]) / 2
        ll = local_lines(ink, h["lines"], sp0, h["x"])
        h["top"], h["sp"] = float(ll[0]), float((ll[-1] - ll[0]) / 4)
    by_staff: Dict[str, List[Dict[str, Any]]] = {}
    for h in heads:
        by_staff.setdefault(h["staff"], []).append(h)
    lim_of: Dict[str, List[Sequence[float]]] = {}
    for st, area in limits:
        lim_of.setdefault(st, []).append(area)

    def before(h: Dict[str, Any], left: float, y: float) -> List[List[Any]]:
        """The notes just before: each says how far left a sign may stand (ADJUDICATE drops one that is no note)."""
        out = []
        for m in by_staff[h["staff"]]:
            b, sp = m["box"], h["sp"]
            if .7 * sp <= b[2] - b[0] <= 2.2 * sp and m["x"] < left - .45 * sp and b[2] > left - LEFT * sp and abs((b[1] + b[3]) / 2 - y) < 4 * sp:
                out.append([m["key"], round(b[2], 1)])
        return out

    def limit(h: Dict[str, Any], left: float) -> float:
        return max([(a[2] - left) / h["sp"] for a in lim_of.get(h["staff"], ()) if (a[0] + a[2]) / 2 < left] or [-9.0])

    examples = []
    for kind, cx, cy, st in signs:
        best = None
        for h in by_staff.get(st, ()):
            dx, dy = (h["box"][0] - cx) / h["sp"], (cy - y_of(h, h["place"])) / h["sp"]
            if kind in KINDS and .2 <= dx <= 2.2 and ((-1.0 <= dy <= .1) if kind == "flat" else abs(dy) <= .45) and (best is None or dx < best[0]):
                best = (dx, h)
        if best is None:
            continue
        h = best[1]
        if any(m is not h and abs(m["x"] - h["x"]) < COLUMN * h["sp"] and 0 < abs(m["place"] - h["place"]) < 12 for m in by_staff[st]):
            continue                                   # a single note's sign teaches; a chord's never does
        left, y = h["box"][0], y_of(h, h["place"])
        p = profile(ink, staff, h["sp"], left, y, barred)
        if p is not None:
            examples.append((kind, p, max([limit(h, left)] + [(r - left) / h["sp"] for _k, r in before(h, left, y)])))
    page_shapes, first = learn(examples), starting_shapes()
    models = [("page", page_shapes), ("print", first)]
    rows: Dict[str, Dict[str, Any]] = {}
    for h in heads:
        column = [m for m in by_staff[h["staff"]] if m["cell"] == h["cell"] and abs(m["x"] - h["x"]) < COLUMN * h["sp"]]
        if len(column) < 2:
            continue
        left = min(m["box"][0] for m in column if m is h or m["by_ink"])
        lim, places = limit(h, left), {}
        for d in (-1, 0, 1):
            y = y_of(h, h["place"] + d)
            p = profile(ink, staff, h["sp"], left, y, barred)
            if p is not None:
                got = {name: thin(fits(p, shapes, lim), h["sp"]) for name, shapes in models}
                if any(got.values()):
                    places[str(h["place"] + d)] = got
        rows[h["key"]] = dict(place=int(h["place"]), top=round(h["top"], 2), space=round(h["sp"], 3), left=round(left, 1), x=round(h["x"], 1), fits=places,
                              before=before(h, left, y_of(h, h["place"])), column=sorted(m["key"] for m in column if m is not h), values_from="ink")
    census = dict(shapes={k: dict(left=[round(float(v), 3) for v in m["L"]], right=[round(float(v), 3) for v in m["R"]] if m["R"] else None,
                                  apart=round(float(m["d"]), 3), examples=int(m["n"])) for k, m in page_shapes.items()},
                  examples={k: sum(1 for e in examples if e[0] == k) for k in KINDS}, notes=len(rows))
    return rows, census


def gather_signs_at_notes_height(log: Any, pws: Any, cells: Sequence[Any], ink: np.ndarray, staff: np.ndarray, keep: Mapping[str, Any]) -> int:
    """STAGED GATHER, called by `sign_before_note_ink.gather_signs_before_notes` (after the page-wide pass) with this rule's switch on: reads the log's rows and the
    ink layer's reading of the page (`keep`: its named signs, the heads found by their ink) into `measure_page` and files its rows. Claims
    nothing (the ink is claimed by the sign readers before it), decides nothing."""
    from . import ink_shape_layer as L
    from . import record as R
    from .gather import FRAME_PAGE
    from .record import Observation, Q, READERS, Subject
    p = int(getattr(pws.page, "page_index", 0) or 0)
    boxes: Dict[str, Tuple[str, List[float]]] = {}
    place: Dict[str, Dict[str, Any]] = {}
    keys: Dict[str, List[Sequence[float]]] = {}
    barred: List[Sequence[float]] = []
    limits: List[Tuple[str, Sequence[float]]] = []
    for o in log.all_rows():
        if not isinstance(o, Observation) or o.quantity not in (Q.GLYPH_BOX, Q.CLAIMED_AREA, Q.NOTEHEAD_STAFF_POSITION, Q.NOTEHEAD_STAFF_POSITION_INK):
            continue
        key, det = o.subject.to_key(), o.detail or {}
        if key.split("/")[1:2] != [str(p)] or key.startswith("document"):
            continue
        if o.quantity == Q.GLYPH_BOX:
            b = det.get("bbox_page_px")
            if isinstance(b, (list, tuple)) and len(b) == 4 and isinstance(o.value, (list, tuple)) and o.value:
                boxes[key] = (str(o.value[0]), [float(v) for v in b])
        elif o.quantity == Q.CLAIMED_AREA:
            if det.get("unit") != "area" or det.get("standing") != "READ" or not isinstance(o.value, (list, tuple)) or len(o.value) != 4:
                continue
            own = det.get("owner")
            if own == "key_signature":
                keys.setdefault(key, []).append([float(v) for v in o.value])
            elif own in LIMIT_OWNERS:
                limits.append((key, [float(v) for v in o.value]))
            elif own == "word":
                barred.append([float(v) for v in o.value])
        elif isinstance(o.value, (int, float)):
            place.setdefault(key, {})[o.quantity] = float(o.value)
    limits += [(st, a) for st, v in sorted(keys.items()) for a in key_areas(v)]
    barred += [b for c, b in boxes.values() if c in BARRED_CLASSES or c.startswith("dynamic")]
    where, count = {}, {}
    for st in pws.staves:                                       # the staff's place in its system, as every subject of the page is keyed
        k = count.get(st.system_index, 0)
        where[st.staff_index], count[st.system_index] = (st.system_index, k), k + 1
    lines = {(p,) + where[c.staff_index] + (c.measure_index,): [c.bbox_page_px[1] + float(v) / c.upscale_factor for v in c.staff_line_ys_canonical]
             for c in cells if c.staff_index in where and len(getattr(c, "staff_line_ys_canonical", None) or ()) == 5}
    by_ink = {h["subject"] for h in keep["heads"]}
    heads = []
    for key, (cls, b) in sorted(boxes.items()):
        q = place.get(key) or {}
        at = q.get(Q.NOTEHEAD_STAFF_POSITION_INK, q.get(Q.NOTEHEAD_STAFF_POSITION))
        ids = tuple(int(v) for v in key.split("/")[1:5])
        if cls.startswith("notehead") and at is not None and ids in lines:
            heads.append(dict(key=key, staff="staff/%d/%d/%d" % ids[:3], cell=ids[3], box=b, place=int(round(at)), lines=lines[ids], by_ink=key in by_ink))
    signs = [(m.kind, float(m.centre[0]), float(m.centre[1]), "staff/" + "/".join(m.subject.split("/")[1:4])) for m in keep["reading"].marks
             if m.kind in KINDS and m.verdict == L.READ and not m.cls.startswith("key") and m.centre is not None]
    rows, census = measure_page(ink, staff, heads, signs, limits, barred)
    for key, row in sorted(rows.items()):
        log.observe(Subject.from_key(key), Q.SIGN_AT_NOTES_HEIGHT_INK, len(row["fits"]), reader=READERS.INK_SHAPE_LAYER, frame=FRAME_PAGE, **row)
    log.observe(R.page(p), Q.SIGN_AT_NOTES_HEIGHT_INK, "census", reader=READERS.INK_SHAPE_LAYER, frame=FRAME_PAGE, **census)
    return len(rows)


# ───────────────────────────── ADJUDICATE, pure ─────────────────────────────

def _read_chord(heads: Sequence[Dict[str, Any]], accept: float = ACCEPT, margin: float = MARGIN) -> List[Dict[str, Any]]:
    """PURE. `heads`: [{y, sp, fits, beside}] of ONE stem and of the notes beside it. The signs before the chord read together: the surest first, its uprights then belong to that note and to
    no other. Returns per head {kind or None, costs {kind: best}, at [xL, xR]}."""
    used: List[Tuple[float, float, float]] = []
    out: List[Optional[Dict[str, Any]]] = [None] * len(heads)
    todo = list(range(len(heads)))

    def better_elsewhere(i: int, g: Sequence[Any]) -> bool:
        """Another note of the chord, at its own height, fits one of these same uprights better: the sign is level with THAT note."""
        mine = [x for x in g[1:] if x is not None]
        return any(q[0] < g[0] and any(abs(x - u) <= NEAR_X * heads[i]["sp"] for u in mine for x in q[1:] if x is not None)
                   for j in todo if j != i for f in (heads[j]["fits"], *(heads[j].get("beside") or ())) for v in f.values() for q in v)

    while todo:
        best = None
        table = {}
        for i in todo:
            h = heads[i]
            sp, y = h["sp"], h["y"]
            taken = [x for x, top, foot in used if (foot - y) / sp > -.45 and (top - y) / sp < .45]
            row = {}
            for k in KINDS:
                free = [g for g in h["fits"].get(k, ()) if all(abs(x - u) > NEAR_X * sp for u in taken for x in g[1:] if x is not None)]
                row[k] = min(free, key=lambda g: g[0]) if free else [99., None, None]
            table[i] = row
            o = sorted((row[k][0], k) for k in KINDS)
            if o[0][0] <= accept and o[1][0] - o[0][0] >= margin and (best is None or o[0][0] < best[0]) and not better_elsewhere(i, row[o[0][1]]):
                best = (o[0][0], i, o[0][1])
        if best is None:
            for i in todo:
                out[i] = dict(kind=None, costs={k: round(table[i][k][0], 2) for k in KINDS}, at=None,
                              seen=[k for k in KINDS if table[i][k][0] <= accept and not better_elsewhere(i, table[i][k])])
            break
        _c, i, k = best
        h, g = heads[i], table[i][k]
        out[i] = dict(kind=k, costs={q: round(table[i][q][0], 2) for q in KINDS}, at=g[1:], seen=[k])
        todo.remove(i)
        for x, side in ((g[1], "L"), (g[2], "R")):
            if x is not None:
                up, dn = START[k][side]
                used.append((x, h["y"] - up * h["sp"], h["y"] + dn * h["sp"]))
    return out                                                                   # type: ignore[return-value]


def _fits_at(row: Mapping[str, Any], place: int, model: str, lim: float) -> Dict[str, List[List[Any]]]:
    got = ((row.get("fits") or {}).get(str(place)) or {}).get(model) or {}
    return {k: [g for g in v if g[1] >= lim - .02 * float(row["space"])] for k, v in got.items()}


def read_notes(notes: Sequence[Dict[str, Any]], not_notes: Any = ()) -> Dict[str, Dict[str, Any]]:
    """PURE (ADJUDICATE). `notes`: [{key, row, place, stem}] -- the standing notes of one column, `stem` True for the notes of the stem that is read, False for the notes
    beside it (never read, but a sign level with one of them is not this stem's); `not_notes`: heads that are none. Each sign is read by this
    page's shapes and by the shapes signs are printed in; where the two name different signs, or neither names one, nothing is named.
    Returns {key: {kind or None, costs, at, seen}}; two boxes of one head share one answer."""
    reps: List[Dict[str, Any]] = []
    same: Dict[str, str] = {}
    for n in sorted(notes, key=lambda n: (not n["stem"], n["key"])):
        twin = next((m for m in reps if abs(m["row"]["x"] - n["row"]["x"]) < .5 * n["row"]["space"] and m["place"] == n["place"]), None)
        same[n["key"]] = twin["key"] if twin else n["key"]
        if twin is None:
            reps.append(n)
    if sum(1 for n in reps if n["stem"]) < 2:
        return {}
    drop, answers = set(not_notes), []
    lim = max([r for n in reps if n["stem"] for k, r in n["row"].get("before") or () if k not in drop] or [-1e9])
    for model in ("page", "print"):
        heads = [dict(y=n["row"]["top"] + n["place"] * n["row"]["space"] / 2, sp=n["row"]["space"], fits=_fits_at(n["row"], n["place"], model, lim),
                      beside=[_fits_at(n["row"], n["place"] + d, model, lim) for d in (-1, 1)]) for n in reps]
        answers.append(_read_chord(heads))
    out: Dict[str, Dict[str, Any]] = {}
    for n, a, b in zip(reps, *answers):
        if not n["stem"]:
            continue
        kinds = {a["kind"], b["kind"]} - {None}
        got = a if a["kind"] else b
        costs = {k: min(a["costs"][k], b["costs"][k]) for k in KINDS}
        out[n["key"]] = dict(kind=got["kind"] if len(kinds) == 1 else None, at=got["at"] if len(kinds) == 1 else None, costs=costs,
                             by=[m for m, q in (("page", a), ("print", b)) if q["kind"]] if len(kinds) == 1 else [],
                             seen=sorted(set(a["seen"]) | set(b["seen"]), key=lambda k: (costs[k], k)))
    return {k: dict(out[r]) for k, r in same.items() if r in out}
