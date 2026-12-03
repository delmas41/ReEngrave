"""ROADMAP 2.378 stage 5 -- A PRINTED WORD HOLDS THE INK OF ITS OWN LETTERS, NOT THE OCR RECTANGLE (STAGED GATHER; flag `OMR_WORD_OWN_INK`, default OFF).

    benchmarks/claim-order-2026-12/FINDINGS.md "Stage 5".

THE RULE, as a musician says it. A printed word holds the ink of its own letters -- every letter, and nothing that is not a letter. The OCR rectangle is only where
to look. A letter is ink that stands on the word's own line of text with the height and weight of its neighbours.
NEVER: a notehead, stem, beam, slur or staff line because it lies inside the rectangle; a note read as a letter (ink that sits ON the staff as a head with a stem is
a note -- the register's rule 2.221, `adjudicators/claimed_by`: a head a stem stands on is a note's reading); a letter left out because the rectangle stopped short
of it (the final `o` of `legato`, Brahms p21); ink over blank paper. Where a slur passes through a letter, the crossing is BOTH marks' (Sean 2026-12-01): the
slur is not cut there -- a stroke that is a slur's piece is never named, so the pixels where a letter and a slur touch stay in the slur's stroke.
The rectangle stays as "where it looked" (the claim row's `value`); the letters are the strokes named on the same row (`detail.own_ink`).

WHY (FINDINGS "Stage 5", two verified cases, both a word claiming a RECTANGLE instead of its ink): (1) Brahms p21 tile 20 -- one slur read as two because
`page_arcs.blank_mask` takes only ink COMPONENTS wholly inside the word's rectangle (the letters and the slur are ONE component, so nothing is blanked) and the OCR
rectangle stops before the final `o`. (2) Litolff p4 / p8 -- an OCR box that runs over music (the `Fag.` margin label's box reaches into bars 1-2; `sempre A`
where OCR read a NOTE as the letter A) claims five real half notes Sean judged on 2026-12-01.

WHAT (this file is the pure core and the row; the readers are called out in the FINDINGS):
  `name_letters` -- the page strokes (`page_strokes.PageMap`) that are a word's own letters: the strokes with at least half of their own ink inside the rectangle
    (measured on the stroke's mask, never its box), plus the letters that stand beside the rectangle's edge on the same line within a letter gap and have the
    neighbours' height and weight (the final `o`), MINUS the strokes that are not letters: a staff-line remnant, a stem, a stroke taller or wider than a letter, ink an
    earlier header claim holds, and a notehead a stem touches (a detector rest / accidental / dot box is NOT a reason: Litolff p2 `cresc.`, Sean's claim tile 2.288 r1 #10, has a rest box over its `cr`).
    An instrument name (a margin label) stands LEFT of the staff, so its rectangle is cut at the staff's start (the `Fag.` box that runs over bars 1-2).
  `ink_mask` -- the named strokes as page pixels (what `page_arcs.blank_mask` blanks).
OFF: nothing here runs; no row gains a field; byte-identical.

CONVENTION ASSUMED: a letter is a small stroke of the word's own line (`LETTER_MAX_*`, `GAP_SPACES`, `NEIGHBOUR_*`: measured on Brahms p21 `legato`, Litolff p4 `Fag.`,
p8 `sempre`, NOT CONFIRMED beyond those two plates). WHAT WOULD FALSIFY IT: a real letter named by nobody (a capital taller than `LETTER_MAX_H_SPACES`, an `m` wider
than `LETTER_MAX_W_SPACES`), or a mark that is not a letter named by a word (an unboxed accidental or dot on the word's line).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

DERIVED_CHECK = False
ENV = "OMR_WORD_OWN_INK"
#: ROADMAP 2.378 stage 5b (Sean 2026-12-02): a word gives up the ink that touches a note (flag `OMR_WORD_YIELDS_TOUCH`, default OFF)
ENV_YIELD = "OMR_WORD_YIELDS_TOUCH"
#: the detector classes that are a note's own ink (a head, a flag, a beam, a stem): the strokes a letter may not keep when its ink runs into one
NOTE_PART_CLASSES = ("notehead", "flag", "beam", "stem")
#: the shortest contact (staff spaces, the page map's own measure) that is ink touching: the map reads 16 px a space, so under about a pixel is no contact (word_touch.py: Brahms
#: p16 `a 2`, 0.06 sp, is no touch to the eye). Measured on the saved pages' 144 touching words (benchmarks/claim-order-2026-12/FINDINGS.md "Words touching notes").
YIELD_MIN_CONTACT_SPACES = 0.15
#: a stroke counts as the word's own where at least this share of ITS ink lies inside the rectangle (`claims.INSIDE_SHARE_MIN`, the register's one cut)
INSIDE_SHARE_MIN = 0.5
#: a stroke with at least this share inside (or beside) is a recorded near miss (a refusal says how close it came)
NEAR_SHARE_MIN = 0.2
#: a letter is at most this tall and this wide (staff spaces); a stem, a beam, a slur or a tie is bigger. Measured: Brahms `legato` 1.9 sp tall (sp 27.5), Litolff `Fag.` / `sempre` 1.9 sp.
LETTER_MAX_H_SPACES = 2.7
LETTER_MAX_W_SPACES = 2.6
#: a vertical stroke at least this long and no thicker than this is a stem, whatever its width (a letter's own vertical bar is at most 1.9: `F`, `l`; a stem is 2.5-6)
STEM_MIN_SPACES = 2.4
STEM_MAX_THICK_SPACES = 0.45
#: a stem touching a notehead's stroke makes the head a note (the register's 2.221 rule): the stem's own length
HEAD_STEM_MIN_SPACES = 2.4
#: the final letter beyond the rectangle: how far (spaces) past an edge to look, and the widest letter gap that still chains it to the word
REACH_SPACES = 1.2
GAP_SPACES = 0.45
#: the stretch of the word's line (spaces) that decides whether a stroke beside the rectangle is level with it
LINE_STRETCH_SPACES = 2.5
#: a neighbour joins the word with the word's own height and weight: between these multiples of the named letters' median height / at most this multiple of their median thickness
NEIGHBOUR_H_MIN, NEIGHBOUR_H_MAX = 0.4, 2.0
NEIGHBOUR_THICK_MAX = 2.5
#: the vertical slack (spaces) given the rectangle when asking which strokes lie on its line
LINE_PAD_SPACES = 0.3
#: a rectangle taller than this (spaces) is not one text line (the `sempre A` box, 5 spaces, holds the word and the notes above it): the word's line is the band of this height
#: that holds the most letter ink, and a stroke whose centre stands off it is not on the line
LINE_RECT_MAX_SPACES = 3.4
LINE_BAND_SPACES = 3.2
#: a staff line's own remnant on the page map (`header_ink.is_line_remnant`'s measure): a level stroke this long (spaces) lying on one staff line
LINE_REMNANT_MIN_SPACES = 2.0
LINE_STEP_TOL = 0.45
#: the detector classes of another mark whose box holds ink that is not a letter (`gather.DYNAMIC_SPARES`: the same list the word's in-staff claim spares)
SPARES = ("notehead",)
#: the register's earlier header claims, whose ink an earlier claim already holds
HELD_OWNERS = ("clef", "key_signature", "meter")
CLEF_OF_PLAIN_HEAD = "notehead"
#: the word claims that name their letters: a printed direction word and an instrument name (a dynamic's spelled letters, a bar number and a heading keep the rectangle: not changed here)
SOURCES = ("direction_word", "margin_label")


def yields_enabled() -> bool:
    """`OMR_WORD_YIELDS_TOUCH` (ROADMAP 2.378 stage 5b), default OFF: only an explicit 1/true/yes/on enables."""
    return os.environ.get(ENV_YIELD, "").strip().lower() in ("1", "true", "yes", "on")


def enabled() -> bool:
    """`OMR_WORD_OWN_INK` (ROADMAP 2.378 stage 5), default ON since 2026-12-03 (Sean: "Switch on"; an explicit 0/false/no/off/empty disables)."""
    return os.environ.get(ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


# ───────────────────────────── the page map, as arrays ─────────────────────────────

def _boxes(pm: Any) -> np.ndarray:
    """`[n, 4]` page-px boxes `(x0, y0, x1, y1)` of the map's strokes, cached on the map (one page's, never changed)."""
    got = getattr(pm, "_word_ink_boxes", None)
    if got is None:
        got = np.array([[float(st.box[0]), float(st.box[1]), float(st.box[0]) + float(st.box[2]), float(st.box[1]) + float(st.box[3])]
                        for st in pm.strokes], float).reshape(-1, 4)
        try:
            pm._word_ink_boxes = got
        except Exception:
            pass
    return got


def _pixels(pm: Any, i: int) -> Tuple[np.ndarray, np.ndarray]:
    """The page-px centres `(x, y)` of the ink of stroke `i` (its mask is in the map's reduced frame)."""
    m, mx, my = pm.masks[i]
    if getattr(m, "size", 0) == 0:
        return np.zeros(0), np.zeros(0)
    ys, xs = np.nonzero(m)
    s = float(pm.scale)
    return (mx + xs + 0.5) / s, (my + ys + 0.5) / s


def share_in(pm: Any, i: int, rect: Sequence[float]) -> float:
    """The share of stroke `i`'s OWN ink (its mask, never its box) that lies inside the page-px rectangle."""
    px, py = _pixels(pm, i)
    if not px.size:
        return 0.0
    x0, y0, x1, y1 = (float(v) for v in rect)
    return float(((px >= x0) & (px <= x1) & (py >= y0) & (py <= y1)).sum()) / float(px.size)


def _is_line_remnant(st: Any) -> bool:
    steps = getattr(st, "end_steps", None)
    ln = getattr(st, "length_sp", None)
    if getattr(st, "kind", "") != "horizontal" or not steps or ln is None or float(ln) < LINE_REMNANT_MIN_SPACES:
        return False
    a, b = float(steps[0]), float(steps[1])
    line = round(a / 2.0) * 2.0
    return abs(a - line) <= LINE_STEP_TOL and abs(b - line) <= LINE_STEP_TOL


def _is_stem(st: Any, sp: float) -> bool:
    return getattr(st, "kind", "") == "vertical" and float(st.length_sp or 0.0) >= STEM_MIN_SPACES and float(st.thickness_sp or 0.0) <= STEM_MAX_THICK_SPACES


def _touching(pm: Any, i: int) -> List[int]:
    """The strokes stroke `i` touches, either way (the map lists each contact on the stroke that found it)."""
    adj = getattr(pm, "_word_ink_adj", None)
    if adj is None:
        adj = {}
        for k, st in enumerate(pm.strokes):
            for j, _c in (getattr(st, "touches", None) or ()):
                adj.setdefault(k, set()).add(int(j))
                adj.setdefault(int(j), set()).add(k)
        try:
            pm._word_ink_adj = adj
        except Exception:
            pass
    return sorted(adj.get(i, ()))


# ───────────────────────────── the pure core ─────────────────────────────

def name_letters(pm: Any, rect: Sequence[float], sp: float, *, notes: Sequence[Tuple[str, Sequence[float]]] = (), held_rects: Sequence[Sequence[float]] = (),
                 held_strokes: Optional[Mapping[int, Any]] = None, clip_right: Optional[float] = None,
                 note_parts: Optional[Sequence[Tuple[str, Sequence[float]]]] = None) -> Dict[str, Any]:
    """`_name_letters` (the rule of the module doc), and -- with `note_parts` (ROADMAP 2.378 stage 5b, flag `OMR_WORD_YIELDS_TOUCH`) -- the strokes the word GIVES UP because their ink
    touches a note part's: `yielded` = `[stroke, the part's kind, the part's stroke, contact in spaces]` for exactly the strokes the word would have named without the rule and does
    not with it (a stroke that was never the word's is not "given up"; a letter lost only because its neighbour went is `[stroke, "chain", -1, 0.0]`). With `note_parts` None: the
    plain naming, no key added, byte-identical."""
    if note_parts is None:
        return _name_letters(pm, rect, sp, notes=notes, held_rects=held_rects, held_strokes=held_strokes, clip_right=clip_right)
    base = _name_letters(pm, rect, sp, notes=notes, held_rects=held_rects, held_strokes=held_strokes, clip_right=clip_right)
    out = _name_letters(pm, rect, sp, notes=notes, held_rects=held_rects, held_strokes=held_strokes, clip_right=clip_right, note_parts=note_parts)
    gone = sorted(set(base["named"]) - set(out["named"]))
    cand = {int(e[0]): e for e in out.get("yielded", [])}
    out["yielded"] = [cand.get(i, [int(i), "chain", -1, 0.0]) for i in gone]
    for k in [k for k in out["refused"] if k.startswith("yields_to_a_")]:          # a refusal is recorded only for a stroke the word would have held
        out["refused"][k] = [i for i in out["refused"][k] if i in gone]
        if not out["refused"][k]:
            del out["refused"][k]
    return out


def _name_letters(pm: Any, rect: Sequence[float], sp: float, *, notes: Sequence[Tuple[str, Sequence[float]]] = (), held_rects: Sequence[Sequence[float]] = (),
                 held_strokes: Optional[Mapping[int, Any]] = None, clip_right: Optional[float] = None,
                 note_parts: Optional[Sequence[Tuple[str, Sequence[float]]]] = None) -> Dict[str, Any]:
    """The page strokes that are the word's own letters (module doc). PURE. `rect` = the OCR rectangle (page px); `sp` = the system's staff space; `notes` =
    `(detector class, page box)` of the marks of the word's system; `held_rects` = the rectangles earlier header claims hold; `held_strokes` = `{stroke: owner}` of what an
    earlier word named; `clip_right` = where the rectangle is cut (an instrument name stands left of the staff). Returns `{named, grown, refused: {reason: [ids]},
    near: [[stroke, reason, share]], rect}`. A stroke is named at most once; nothing is named for a rectangle that holds no letter.

    `note_parts` (ROADMAP 2.378 stage 5b, flag `OMR_WORD_YIELDS_TOUCH`; None = the rule is off and nothing below changes, no key is added) = `(detector class, page box)` of every
    head, flag, beam and stem box of the word's system. THE RULE, as a musician says it (Sean 2026-12-02): "Where a word's or dynamic's ink runs into a notehead, stem, beam or flag,
    the touching ink is the note's; the word gives it up. The word is still read and written, from its shape and the letters that stand clear." Here: a stroke that would be a letter
    but whose ink touches a note part's ink (a contact of at least `YIELD_MIN_CONTACT_SPACES`, the page map's own touch) is not named (`yields_to_a_<kind>`); it is left for the note
    readers, and the row says which stroke gave way to which kind of part and how close the contact was (`yielded`). NEVER a reason to drop the word: the letters that stand clear are
    named as before, and the word's text is read from the OCR, not from these strokes. NEVER a slur or tie crossing (an arc stroke is no note part, so it stays both marks')."""
    held_strokes = held_strokes or {}
    x0, y0, x1, y1 = (float(v) for v in rect)
    if clip_right is not None:
        x1 = min(x1, float(clip_right))
    out: Dict[str, Any] = dict(named=[], grown=[], refused={}, near=[], rect=[x0, y0, x1, y1])
    if note_parts is not None:
        out["yielded"] = []
    if x1 <= x0 or y1 <= y0 or not getattr(pm, "strokes", None) or not sp:
        return out
    b = _boxes(pm)
    reach = REACH_SPACES * sp
    pad = LINE_PAD_SPACES * sp
    rx1 = x1 if clip_right is not None else x1 + reach
    near_ids = np.nonzero((b[:, 2] >= x0 - reach) & (b[:, 0] <= rx1) & (b[:, 3] >= y0 - pad) & (b[:, 1] <= y1 + pad))[0]
    inside = (x0, y0 - pad, x1, y1 + pad)
    refused: Dict[str, List[int]] = {}
    near: List[List[Any]] = []

    def _no(i: int, why: str, share: float = 1.0) -> None:
        refused.setdefault(why, []).append(int(i))
        if NEAR_SHARE_MIN <= share and len(near) < 24:
            near.append([int(i), why, round(float(share), 3)])

    letters: List[int] = []
    part_memo: Dict[int, Optional[str]] = {}
    head_of: Dict[int, List[int]] = {}               # detector head box index -> strokes inside it
    head_boxes = [(c, bx) for c, bx in notes if str(c).startswith(CLEF_OF_PLAIN_HEAD)]
    other_boxes = [(c, bx) for c, bx in notes if str(c).startswith(SPARES) and not str(c).startswith(CLEF_OF_PLAIN_HEAD)]
    for i in (int(v) for v in near_ids):
        st = pm.strokes[i]
        if getattr(st, "kind", "") == "barline":
            continue
        sh = share_in(pm, i, inside)
        w_sp, h_sp = (b[i, 2] - b[i, 0]) / sp, (b[i, 3] - b[i, 1]) / sp
        if i in held_strokes:
            _no(i, "held_by_word", sh)
            continue
        if any(h[0] <= (b[i, 0] + b[i, 2]) / 2.0 <= h[2] and h[1] <= (b[i, 1] + b[i, 3]) / 2.0 <= h[3] for h in held_rects):
            _no(i, "held_by_header", sh)
            continue
        if _is_line_remnant(st):
            _no(i, "staff_line", sh)
            continue
        if _is_stem(st, sp):
            _no(i, "stem", sh)
            continue
        if h_sp > LETTER_MAX_H_SPACES or w_sp > LETTER_MAX_W_SPACES:
            _no(i, "bigger_than_a_letter", sh)
            continue
        ob = next((c for c, bx in other_boxes if _meets(b[i], bx) and share_in(pm, i, bx) >= INSIDE_SHARE_MIN), None)
        if ob is not None:
            _no(i, "inside_a_%s_box" % _family(ob), sh)
            continue
        hb = next((k for k, (c, bx) in enumerate(head_boxes) if _meets(b[i], bx) and share_in(pm, i, bx) >= INSIDE_SHARE_MIN), None)
        if hb is not None:
            head_of.setdefault(hb, []).append(i)
            continue
        if any(_is_head_stem(pm.strokes[j], sp) for j in _touching(pm, i) if j < len(pm.strokes)):
            _no(i, "touches_a_stem", sh)          # a head, a flag or a beam end stands on a stem: that ink joins the stem's mark by ink, never the word's
            continue
        if note_parts is not None:
            gave = _touches_a_note_part(pm, i, note_parts, sp, part_memo)
            if gave is not None:
                _no(i, "yields_to_a_%s" % gave[1], sh)
                out["yielded"].append([int(i), gave[1], int(gave[0]), round(float(gave[2]), 3)])
                continue
        letters.append(i)
    # a notehead a stem touches is a note, whatever the rectangle holds (register rule 2.221); a head no stem touches is as it was: the word takes it
    for hb, members in head_of.items():
        stemmed = any(_is_head_stem(pm.strokes[j], sp) for i in members for j in _touching(pm, i) if j < len(pm.strokes))
        for i in members:
            if stemmed:
                _no(i, "notehead_with_a_stem", share_in(pm, i, inside))
            else:
                letters.append(i)
    if letters and (y1 - y0) > LINE_RECT_MAX_SPACES * sp:
        # a rectangle taller than a text line holds one or more LINES of text (an instrument name over two staves: `Klar.` / `(B)`) and may hold stray ink: the letters are
        # chained by the gaps between their boxes (at most `GAP_SPACES`), and a chain is the word's where it holds at least two strokes or a third of the densest chain's ink
        ink = {i: float(pm.masks[i][0].sum()) for i in letters}
        parent = {i: i for i in letters}

        def _root(i: int) -> int:
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        g = GAP_SPACES * sp
        for ai, i in enumerate(letters):
            for j in letters[ai + 1:]:
                if b[i, 0] - g <= b[j, 2] and b[j, 0] - g <= b[i, 2] and b[i, 1] - g <= b[j, 3] and b[j, 1] - g <= b[i, 3]:
                    parent[_root(i)] = _root(j)
        chains: Dict[int, List[int]] = {}
        for i in letters:
            chains.setdefault(_root(i), []).append(i)
        heavy = max(sum(ink[j] for j in ln) for ln in chains.values())
        for ln in chains.values():
            if len(ln) >= 2 or sum(ink[j] for j in ln) >= heavy / 3.0:
                continue
            for i in ln:
                letters.remove(i)
                _no(i, "off_the_words_line", share_in(pm, i, inside))
    core = [i for i in letters if share_in(pm, i, inside) >= INSIDE_SHARE_MIN]
    out["refused"] = {k: sorted(set(v)) for k, v in refused.items()}
    out["near"] = near
    if not core:
        return out
    named = sorted(core)
    # the letters standing beside the rectangle's edge on the same line within a letter gap, with the neighbours' height and weight (the `o` the OCR box stopped short of)
    med_h = float(np.median([b[i, 3] - b[i, 1] for i in named]))
    med_t = float(np.median([float(pm.strokes[i].thickness_sp or 0.0) for i in named])) or 0.0
    rest = [i for i in letters if i not in set(named)]
    grown: List[int] = []
    changed = True
    while changed and rest:
        changed = False
        for i in list(rest):
            h = b[i, 3] - b[i, 1]
            # beside the word's line: a named letter a letter gap away at most, and at least half of this stroke's height level with the stretch of the line near it
            # (the named strokes within `LINE_STRETCH_SPACES`, so a letter's own parts that are only a corner of it do not decide)
            gap_of = {j: max(b[j, 0] - b[i, 2], b[i, 0] - b[j, 2]) for j in named}
            near_j = [j for j in named if gap_of[j] <= LINE_STRETCH_SPACES * sp]
            beside = bool(near_j) and min(gap_of[j] for j in near_j) <= GAP_SPACES * sp \
                and min(max(b[j, 3] for j in near_j), b[i, 3]) - max(min(b[j, 1] for j in near_j), b[i, 1]) >= 0.5 * h
            if not beside:
                continue
            if clip_right is not None and b[i, 0] > clip_right:
                continue
            if not (NEIGHBOUR_H_MIN * med_h <= h <= NEIGHBOUR_H_MAX * med_h) or float(pm.strokes[i].thickness_sp or 0.0) > NEIGHBOUR_THICK_MAX * max(med_t, 0.2):
                _no(i, "not_the_neighbours_height_or_weight", 0.5)
                rest.remove(i)
                continue
            named.append(i)
            grown.append(i)
            rest.remove(i)
            changed = True
    out["named"] = sorted(named)
    out["grown"] = sorted(grown)
    return out


def _contact(pm: Any, i: int, j: int) -> float:
    """The contact (staff spaces, the page map's own measure) between strokes `i` and `j`, whichever of the two found it."""
    a = max([float(c) for k, c in (getattr(pm.strokes[i], "touches", None) or ()) if int(k) == j] or [0.0])
    b = max([float(c) for k, c in (getattr(pm.strokes[j], "touches", None) or ()) if int(k) == i] or [0.0])
    return max(a, b)


#: a beam is a straight bar: the centre line of a stroke that bows more than this (staff spaces) is a slur or a tie, never a beam (Brahms p2: the detector's beam box ran over a slur
#: 0.84 sp deep and over the letters of `cresc.` -- a slur crossing a word is both marks', never the note's). Measured on the saved pages' strokes in a beam box: beams bow 0-0.2.
BEAM_MAX_BOW_SPACES = 0.25
#: a head is a body, not a hairline: the page map's cut seams are strokes under a pixel thick (Brahms p5: a 0.06 sp seam through a head and the `C` of `Cresc` stood in a head box with most
#: of its ink). A head's ink is at least this thick (staff spaces, the stroke's median run across its axis); a head the staff lines cut into pieces still runs 0.3 sp and more.
HEAD_MIN_THICK_SPACES = 0.2


def _box_kind(pm: Any, j: int, note_parts: Sequence[Tuple[str, Sequence[float]]], sp: float) -> Optional[str]:
    """`'head' | 'flag' | 'beam'` where most of stroke `j`'s own ink lies inside a detector box of that class (`share_in`, never box overlap) and the shape agrees: a beam is at least a
    space long, not upright and straight (`BEAM_MAX_BOW_SPACES`); a flag is not a stem-long upright. The box says where to look; `note_part_kind` asks the ink."""
    st = pm.strokes[j]
    b = _boxes(pm)
    w_sp, h_sp = (b[j, 2] - b[j, 0]) / sp, (b[j, 3] - b[j, 1]) / sp
    for kind, test in (("head", lambda c: str(c).startswith("notehead")), ("flag", lambda c: str(c).startswith("flag")), ("beam", lambda c: str(c) == "beam")):
        if not any(test(c) and _meets(b[j], bx) and share_in(pm, j, bx) >= INSIDE_SHARE_MIN for c, bx in note_parts):
            continue
        if kind == "beam" and not (max(w_sp, h_sp) >= 1.0 and getattr(st, "kind", "") != "vertical" and float(getattr(st, "sagitta_sp", None) or 0.0) <= BEAM_MAX_BOW_SPACES):
            continue
        if kind == "flag" and getattr(st, "kind", "") == "vertical" and h_sp >= 2.4:
            continue
        if kind == "head" and float(getattr(st, "thickness_sp", 0.0) or 0.0) < HEAD_MIN_THICK_SPACES:
            continue
        return kind
    return None


def note_part_kind(pm: Any, j: int, note_parts: Sequence[Tuple[str, Sequence[float]]], sp: float, memo: Optional[Dict[int, Optional[str]]] = None) -> Optional[str]:
    """`'head' | 'stem' | 'flag' | 'beam'` where page stroke `j` is a note's own ink, else None -- by INK, never by box overlap. THE RULE, as a musician says it: a head, flag or beam is
    a note's where a stem stands on it (the register's 2.221: a head a stem stands on is a note; a detector box over a word's letters, or over a slur, does not make them one),
    and a stem is a thin upright run a head, flag or beam stands on (or a stem box holds). The box only says where to look: most of the stroke's own ink lies in a detector
    box of that class (`_box_kind`). NEVER a letter, a slur, a tie or a staff line, because a box lies over it. The same box-and-shape definition `benchmarks/claim-order-2026-12/
    word_touch.py` counted the 144 touching words with, tightened by the two cases it let through (Brahms p2 `cresc.` and a slur under a false beam box)."""
    if memo is not None and j in memo:
        return memo[j]
    st = pm.strokes[j]
    got: Optional[str] = None
    if getattr(st, "kind", "") != "barline" and not _is_line_remnant(st):
        stemmed = [k for k in _touching(pm, j) if k < len(pm.strokes) and k != j and _is_head_stem(pm.strokes[k], sp)]
        if _is_head_stem(st, sp):
            b = _boxes(pm)
            if any(str(c) == "stem" and _meets(b[j], bx) and share_in(pm, j, bx) >= INSIDE_SHARE_MIN for c, bx in note_parts) \
                    or any(k < len(pm.strokes) and k != j and _box_kind(pm, k, note_parts, sp) is not None for k in _touching(pm, j)):
                got = "stem"
        elif stemmed:
            got = _box_kind(pm, j, note_parts, sp)
    if memo is not None:
        memo[j] = got
    return got


def _touches_a_note_part(pm: Any, i: int, note_parts: Sequence[Tuple[str, Sequence[float]]], sp: float, memo: Dict[int, Optional[str]]) -> Optional[Tuple[int, str, float]]:
    """`(the note-part stroke, its kind, the contact in spaces)` of the nearest-in-contact note part stroke `i`'s ink touches (at least `YIELD_MIN_CONTACT_SPACES`), else None."""
    best: Optional[Tuple[int, str, float]] = None
    for j in _touching(pm, i):
        if j >= len(pm.strokes) or j == i:
            continue
        c = _contact(pm, i, j)
        if c < YIELD_MIN_CONTACT_SPACES:
            continue
        k = note_part_kind(pm, j, note_parts, sp, memo)
        if k is not None and (best is None or c > best[2]):
            best = (int(j), k, c)
    return best


def yield_touch(pm: Any, rect: Sequence[float], sp: float, note_parts: Sequence[Tuple[str, Sequence[float]]]) -> Dict[str, Any]:
    """ROADMAP 2.378 stage 5b, for a mark that keeps the rectangle (a dynamic's spelled letters): `{page_strokes, yielded}` -- the page strokes wholly inside the rectangle (+1 px,
    the page-wide claim's own predicate) whose ink touches a note part's ink (`_touches_a_note_part`) and so are the note's, not the dynamic's. `yielded` = `[stroke, the note
    part's kind, the note part's stroke, contact in spaces]`. PURE. THE RULE (Sean 2026-12-02): where a word's or dynamic's ink runs into a notehead, stem, beam or flag, the touching
    ink is the note's; the word gives it up. NEVER a reason to drop the dynamic: it is still read from the detector's own letters; only the ink moves."""
    x0, y0, x1, y1 = (float(v) for v in rect)
    out: Dict[str, Any] = dict(page_strokes=[], yielded=[])
    if not getattr(pm, "strokes", None) or not sp:
        return out
    b = _boxes(pm)
    memo: Dict[int, Optional[str]] = {}
    for i in np.nonzero((b[:, 0] >= x0 - 1) & (b[:, 2] <= x1 + 1) & (b[:, 1] >= y0 - 1) & (b[:, 3] <= y1 + 1))[0]:
        i = int(i)
        st = pm.strokes[i]
        if getattr(st, "kind", "") == "barline" or _is_line_remnant(st) or note_part_kind(pm, i, note_parts, sp, memo) is not None:
            continue
        gave = _touches_a_note_part(pm, i, note_parts, sp, memo)
        if gave is not None:
            out["page_strokes"].append(i)
            out["yielded"].append([i, gave[1], int(gave[0]), round(float(gave[2]), 3)])
    return out


def _meets(a: Sequence[float], bx: Sequence[float]) -> bool:
    return a[2] >= bx[0] and a[0] <= bx[2] and a[3] >= bx[1] and a[1] <= bx[3]


def _family(cls: str) -> str:
    for k in ("accidental", "rest", "augmentationDot", "dot", "flag", "beam", "ledger", "stem"):
        if str(cls).startswith(k):
            return "dot" if k == "augmentationDot" else k
    return "mark"


def _is_head_stem(st: Any, sp: float) -> bool:
    """A stroke that can be a notehead's stem: vertical, at least `HEAD_STEM_MIN_SPACES` long and thin."""
    return getattr(st, "kind", "") == "vertical" and float(st.length_sp or 0.0) >= HEAD_STEM_MIN_SPACES and float(st.thickness_sp or 0.0) <= STEM_MAX_THICK_SPACES


# ───────────────────────────── what the readers ask ─────────────────────────────

def window_mask(pm: Any, strokes: Sequence[int], win: Tuple[int, int, int, int], grow_px: int = 1) -> np.ndarray:
    """The named strokes as page pixels inside the page-px window `(xa, ya, xb, yb)` (bool, `(yb - ya, xb - xa)`): each stroke's mask resampled from the map's reduced
    frame and grown by `grow_px` (the quantisation of the reduced frame)."""
    import cv2
    xa0, ya0, xb0, yb0 = (int(v) for v in win)
    out = np.zeros((max(0, yb0 - ya0), max(0, xb0 - xa0)), bool)
    if not out.size:
        return out
    s = float(pm.scale)
    k = np.ones((2 * grow_px + 1, 2 * grow_px + 1), np.uint8)
    boxes = _boxes(pm)
    for i in strokes:
        m, mx, my = pm.masks[int(i)]
        if getattr(m, "size", 0) == 0:
            continue
        bx0, by0, bx1, by1 = boxes[int(i)]
        xa, xb = max(xa0, int(np.floor(bx0)) - 1 - grow_px), min(xb0, int(np.ceil(bx1)) + 2 + grow_px)
        ya, yb = max(ya0, int(np.floor(by0)) - 1 - grow_px), min(yb0, int(np.ceil(by1)) + 2 + grow_px)
        if xb <= xa or yb <= ya:
            continue
        rr = np.floor((np.arange(ya, yb) + 0.5) * s).astype(int) - my
        cc = np.floor((np.arange(xa, xb) + 0.5) * s).astype(int) - mx
        okr, okc = (rr >= 0) & (rr < m.shape[0]), (cc >= 0) & (cc < m.shape[1])
        sub = np.zeros((yb - ya, xb - xa), bool)
        sub[np.ix_(okr, okc)] = m[np.ix_(rr[okr], cc[okc])]
        if grow_px > 0:
            sub = cv2.dilate(sub.astype(np.uint8), k) > 0
        out[ya - ya0:yb - ya0, xa - xa0:xb - xa0] |= sub
    return out


def ink_mask(pm: Any, strokes: Sequence[int], shape: Tuple[int, int], ink: Optional[np.ndarray] = None, grow_px: Optional[int] = None) -> np.ndarray:
    """The named strokes as PAGE pixels (bool, `shape` = the page raster's), kept only where the page has ink when `ink` is given -- never over blank paper."""
    H, W = shape
    out = window_mask(pm, strokes, (0, 0, W, H), grow_px if grow_px is not None else max(1, int(np.ceil(1.0 / float(pm.scale)))))
    if ink is not None:
        out &= ink
    return out


def share_on_letters(pm: Any, named: Sequence[int], binary: np.ndarray, box: Sequence[float]) -> float:
    """The share of the page ink inside a detector box (page px; `binary` 0 = ink) that lies on the named letters' ink: what the register asks of a word that
    holds a box (`claims.INSIDE_SHARE_MIN`). 0.0 where the box holds no ink."""
    H, W = binary.shape
    xa, ya, xb, yb = max(0, int(np.floor(box[0]))), max(0, int(np.floor(box[1]))), min(W, int(np.ceil(box[2])) + 1), min(H, int(np.ceil(box[3])) + 1)
    if xb <= xa or yb <= ya:
        return 0.0
    ink = binary[ya:yb, xa:xb] == 0
    n = int(ink.sum())
    if not n:
        return 0.0
    b = _boxes(pm)
    mine = [i for i in named if b[i, 2] >= xa and b[i, 0] <= xb and b[i, 3] >= ya and b[i, 1] <= yb]
    if not mine:
        return 0.0
    return float((window_mask(pm, mine, (xa, ya, xb, yb)) & ink).sum()) / float(n)


def cell_pieces_of_letters(links: Mapping[int, Sequence[float]], named: Sequence[int]) -> List[int]:
    """The cell strokes that are the word's letters, given the cell's links `{cell stroke: (page stroke, share, cover, cut)}` and the named page strokes.

    THE RULE, as a musician says it: a piece of a letter is the letter's -- a cell piece most of whose OWN ink lies on a letter the word named. NEVER a piece most of whose ink
    lies on something else (a piece the cell edge cut off a neighbour), never a piece of a stroke no word named. Boundary measured on Litolff p2: the `cr` of `cresc.` (Sean's claim
    tile 2.288 r1 #10) was cut by the cell into pieces holding 75% and 100% of their ink on the named letters (kept); the pieces most of whose ink lay on a neighbour held
    0.29-0.42 (left out). The ledger's link rule (80% of the piece's ink, and a whole or edge-cut view) is a rule for pooling a MARK across cells; a letter is small and named, so the
    word's own cut is the register's (`INSIDE_SHARE_MIN`, half of the piece's own ink). Flag OFF: never called."""
    want = {int(i) for i in named}
    return sorted(int(o) for o, ln in links.items() if int(ln[0]) in want and float(ln[1]) >= INSIDE_SHARE_MIN)
