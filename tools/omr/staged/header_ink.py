"""ROADMAP 2.378 stage 4c -- A CLEF, A KEY SIGNATURE AND A TIME SIGNATURE HOLD THEIR OWN INK, READ ONCE ON THE PAGE (STAGED GATHER; flag `OMR_HEADER_OWN_INK`, default OFF).

    benchmarks/claim-order-2026-12/FINDINGS.md "Stage 4 design" lane 4c and "Stage 4c".

Sean (2026-12-01): "I think we should build off of good concepts and keep moving forward to make sure everything is accounted for and all readers get the info
they need in the correct order." Once a clef or a key accidental is claimed its ink is known to every later reader; the page is not re-read for each symbol.

THE RULE, as a musician says it. A clef, a key signature's sharps / flats / naturals and a time signature's numbers each hold the ink of their own shape, read
once on the page-wide pass, including where the shape crosses a staff line or runs into a barline. Each is read from what the marks before it have left: the key
signature from what the staff lines, the barlines and the clef leave; the time signature from what the barlines leave.
NEVER: ink outside the shape because it lies inside the mark's rectangle (a real eighth rest just before a clef change, Brahms p7 `glyph/7/0/3/1/9`); never a
notehead whose stem touches the mark; never over blank paper; joining and separating go by INK, never by box edge, centre or overlap. The rectangle stays as
"where it looked".

THE CAUSE (FINDINGS "Stage 4c"). A header claim is a RECTANGLE and the settle (`adjudicators/stroke_owner._areas`) gives a CELL stroke to it when the stroke's CENTRE is
inside. The cell map FUSES what the page map keeps apart: on Brahms p7 the eighth rest beside the bass clef touches the clef's tail, the cell map makes one piece of
rest and tail, the piece's centre is in the clef's rectangle and the clef owns the rest. The page map has the rest as its own two strokes, outside the rectangle.

WHAT (two halves, both here, nothing else changed):
  1 NAMING (`after`, called after each header reader and by the replay): for each READ area claim a reader just filed -- the clef (`gather_clef_pagewide`), the header
    column, the key claim, the key object, the clef slot, the meter object -- one companion row (`unit: page_ink`, `source: header_ink`) naming the PAGE strokes
    that are the mark's own ink: the page strokes holding at least half of their own ink inside the rectangle (`claims.INSIDE_SHARE_MIN`, measured on the stroke's
    mask, never its box), a stroke an EARLIER header claim named is never named again (`held_by`), a near miss (a fifth to a half) is recorded (`refused_near`), and
    where the named ink runs across a staff line or into a barline the labelled overlap is a LIST on the row (`overlap`, `page_ledger.piece_ink`: a line stays one line,
    the barline stays whole, never a second owner). At ADJUDICATE `stroke_owner._areas` reads the companion INSTEAD of the rectangle (the rectangle row is superseded
    where the companion names a stroke; where it names none the rectangle stands, said on the row).
  2 READING WHAT IS LEFT (`what_is_left`, one line in `gather_key_signature_claim`, `gather_key_object`, `gather_meter_object`): under the flag these readers
    look at the page raster with the barline's labelled ink set aside (`page_strokes.StructureLayer`, overlap given back to the mark standing against it) and with the
    ink the marks claimed BEFORE them hold set aside (the clef and the header column for the key; the clef, the column and the key for the time signature, which the
    flag reads LAST of the header, stage 4e). One page map, no second scan of the page. Staff lines are NOT erased from the raster: these readers measure
    the line's own thickness on it and remove bare lines themselves (`meter_object._ink_without_bare_lines`).

OFF: nothing here runs, no row is filed, no reader's raster changes: byte-identical.

CONVENTION ASSUMED: a header mark's ink is the page strokes mostly inside its rectangle (the register's own `INSIDE_SHARE_MIN`, applied to the page map's strokes
instead of the cell map's centres). WHAT WOULD FALSIFY IT: a clef stroke the rectangle misses by more than half (named by nobody), or a rest stroke more than half
inside a clef rectangle. NOT CONFIRMED beyond Brahms p3 / p7 / p8 / p11 and Litolff p2 / p10.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

DERIVED_CHECK = False
ENV = "OMR_HEADER_OWN_INK"
SOURCE = "header_ink"
UNIT = "page_ink"
#: where the page map rides to the readers (set by `gather.gather` and by the replay; never saved)
ATTR = "header_page_map"
#: a stroke counts as the mark's own where at least this share of ITS ink lies inside the mark's rectangle (`claims.INSIDE_SHARE_MIN`, the register's one cut)
INSIDE_SHARE_MIN = 0.5
#: a stroke with at least this share inside is a recorded near miss (a refusal says how close it came)
NEAR_SHARE_MIN = 0.2
#: the header window `what_is_left` edits: the staff's own band, this many spaces beyond the outer lines
BAND_SPACES = 1.5

OWNER_CLEF, OWNER_COLUMN, OWNER_KEY, OWNER_METER = "clef", "leading_column", "key_signature", "meter"
#: per reader function: which READ area rows it files (owner, and the `source` or `reader` that tells it from another reader of the same owner)
FILES: Dict[str, Dict[str, Any]] = {
    "gather_meter_object": dict(owner=OWNER_METER, reader="cv_claimed_area"),
    "gather_clef_pagewide": dict(owner=OWNER_CLEF, source="clef_pagewide"),
    "gather_claimed_register": dict(owner=OWNER_COLUMN, reader="cv_claimed_register"),
    "gather_key_signature_claim": dict(owner=OWNER_KEY, reader="cv_key_signature_claim"),
    "gather_key_object": dict(owner=OWNER_KEY, reader="cv_key_object"),
    "gather_clef_slot_claim": dict(owner=OWNER_CLEF, source="clef_slot"),
}
#: what each reader that reads "what is left" sets aside: the owners of the marks claimed BEFORE it in `claim_order.CLAIM_ORDER` that hold ink in the header
#: (never its own owner: the key object is the same mark as the key claim). The barline's labelled ink is always set aside.
SET_ASIDE: Dict[str, Tuple[str, ...]] = {
    # ROADMAP 2.378 stage 4e: with the flag ON the time signature is read AFTER the clef and the key (`gather.gather`), so it is read from what they leave. (Stage 4c had
    # this empty because the tree read the meter first.) The arc and the hairpin stay before it in CLAIM_ORDER (a slur is shared, stage 5).
    "gather_meter_object": (OWNER_CLEF, OWNER_COLUMN, OWNER_KEY),
    "gather_key_signature_claim": (OWNER_CLEF, OWNER_COLUMN),
    "gather_key_object": (OWNER_CLEF, OWNER_COLUMN),
}


def enabled() -> bool:
    """`OMR_HEADER_OWN_INK` (ROADMAP 2.378 stage 4c), default OFF: allow-list, so an empty value or a typo cannot switch a document onto an unpriced change."""
    return os.environ.get(ENV, "0").strip().lower() in ("1", "true", "yes", "on")


# ───────────────────────────── the pure core ─────────────────────────────

def _boxes(page_map: Any) -> np.ndarray:
    """`[n, 4]` page-px boxes `(x0, y0, x1, y1)` of the map's strokes, cached on the map (it is one page's, never changed)."""
    got = getattr(page_map, "_header_ink_boxes", None)
    if got is None:
        got = np.array([[float(st.box[0]), float(st.box[1]), float(st.box[0]) + float(st.box[2]), float(st.box[1]) + float(st.box[3])]
                        for st in page_map.strokes], float).reshape(-1, 4)
        try:
            page_map._header_ink_boxes = got
        except Exception:
            pass
    return got


def ink_shares(page_map: Any, rect: Sequence[float]) -> Dict[int, float]:
    """`{page stroke ordinal: share of THAT stroke's own ink inside the page-px rectangle}` for every stroke whose ink is at least partly inside. Measured on the
    stroke's mask (reduced frame, `page_map.scale`), never its box: a stroke whose box reaches into the rectangle with a tip is not the mark's."""
    x0, y0, x1, y1 = (float(v) for v in rect)
    b = _boxes(page_map)
    if not len(b):
        return {}
    near = np.nonzero((b[:, 2] >= x0) & (b[:, 0] <= x1) & (b[:, 3] >= y0) & (b[:, 1] <= y1))[0]
    s = float(page_map.scale)
    out: Dict[int, float] = {}
    for i in near:
        m, mx, my = page_map.masks[int(i)]
        if getattr(m, "size", 0) == 0:
            continue
        ys, xs = np.nonzero(m)
        px = (mx + xs + 0.5) / s
        py = (my + ys + 0.5) / s
        inside = int(((px >= x0) & (px <= x1) & (py >= y0) & (py <= y1)).sum())
        if inside:
            out[int(i)] = inside / float(xs.size)
    return out


#: a level stroke at least this long (spaces) lying on one staff line (both ends within `LINE_STEP_TOL` of one even step from the top line) is the LINE's own remnant,
#: never a mark's: Sean 2026-11-10 "the crossing is the mark's, the line is one continuous line, never claimed twice". A flat's or a sharp's own bar is about one space long.
LINE_REMNANT_MIN_SPACES = 2.0
LINE_STEP_TOL = 0.45


def is_line_remnant(stroke: Any) -> bool:
    """A staff line's own remnant on the page map (module constants): a level stroke two spaces or longer whose two ends stand on the SAME line (`end_steps` = the ends in steps
    from the staff's top line, the line at every even step). Measured on the stroke's ends against its own staff's lines at its own x, not on a y that a wandering line would move."""
    steps = getattr(stroke, "end_steps", None)
    ln = getattr(stroke, "length_sp", None)
    if getattr(stroke, "kind", "") != "horizontal" or not steps or ln is None or float(ln) < LINE_REMNANT_MIN_SPACES:
        return False
    a, b = float(steps[0]), float(steps[1])
    line = round(a / 2.0) * 2.0
    return abs(a - line) <= LINE_STEP_TOL and abs(b - line) <= LINE_STEP_TOL


def own_strokes(page_map: Any, rect: Sequence[float], owner: str, held: Optional[Mapping[int, str]] = None) -> Dict[str, Any]:
    """The page strokes that are a header mark's own ink (module doc): `{named, held_by, refused_near, twins}`. PURE. `held` = `{stroke: owner}` of what earlier
    header claims named; a stroke an earlier OTHER owner named is `held_by` (never named twice), the same owner's is a twin (named again, counted)."""
    held = held or {}
    named: List[int] = []
    lines: List[int] = []
    held_by: List[List[Any]] = []
    near: List[List[Any]] = []
    twins = 0
    for i, sh in sorted(ink_shares(page_map, rect).items()):
        if getattr(page_map.strokes[i], "kind", "") == "barline":
            continue                                                # the carved rule is the barline's, never a mark's
        if is_line_remnant(page_map.strokes[i]):
            lines.append(i)                                         # a staff line's own remnant stands in the rectangle: the line stays the line's
            continue
        if sh < INSIDE_SHARE_MIN:
            if sh >= NEAR_SHARE_MIN:
                near.append([i, round(sh, 3)])
            continue
        h = held.get(i)
        if h is not None and h != owner:
            held_by.append([i, h])
            continue
        if h is not None:
            twins += 1
        named.append(i)
    return dict(named=named, held_by=held_by, refused_near=near, twins=twins, staff_line=lines)


def overlap_of(page_map: Any, named: Sequence[int]) -> List[Dict[str, Any]]:
    """The labelled ink (a staff line, a barline's rule) the named strokes stand across or against, as the list `page_ledger.piece_ink` gives it back
    (`[{"kind": "staff_line", "px"}, {"kind": "barline", "rule", "px"}]`). The label stays the line's: this is what the mark ALSO holds, never a second owner."""
    if not named or getattr(page_map, "structure", None) is None:
        return []
    from . import page_ledger as PL
    got = PL.piece_ink(page_map, pieces=list(named), with_structure=True)
    return [dict(r) for r in got["runs"]]


# ───────────────────────────── NAMING: the companion rows ─────────────────────────────

def _page_map(pws: Any) -> Any:
    return getattr(pws, ATTR, None)


def attach(pws: Any, page_map: Any) -> None:
    """Hand the page map to the header readers (`gather.gather`, the replay). Memory only."""
    try:
        setattr(pws, ATTR, page_map)
    except Exception:
        pass


def _companions(log: Any, p: int) -> List[Any]:
    from . import record as R
    from .record import Q, Scope
    return [r for r in log.rows(Q.CLAIMED_AREA, R.page(p), scope=Scope.SELF_AND_DESCENDANTS)
            if (r.detail or {}).get("source") == SOURCE and (r.detail or {}).get("unit") == UNIT]


def named_by(log: Any, p: int, owners: Optional[Sequence[str]] = None) -> Dict[int, str]:
    """`{page stroke: owner}` of what the companion rows on the log name (optionally only those owners')."""
    out: Dict[int, str] = {}
    for r in _companions(log, p):
        d = r.detail or {}
        if owners is not None and d.get("owner") not in owners:
            continue
        for i in d.get("page_strokes") or ():
            out.setdefault(int(i), str(d.get("owner")))
    return out


def _is_filed_by(r: Any, spec: Mapping[str, Any]) -> bool:
    d = r.detail or {}
    return d.get("owner") == spec["owner"] and d.get("unit") == "area" and d.get("standing") == "READ" \
        and isinstance(r.value, (list, tuple)) and len(r.value) == 4 \
        and (("source" not in spec) or d.get("source") == spec["source"]) and (("reader" not in spec) or r.reader == spec["reader"])


def after(log: Any, pws: Any, fn_name: str) -> int:
    """STAGED GATHER (flag `OMR_HEADER_OWN_INK`): AFTER the header reader `fn_name` has run, a companion row for each READ area claim it filed that has none yet.
    Idempotent. Returns the number of companion rows filed. Nothing here reads the raster: the page map's masks and the rows."""
    if not enabled() or fn_name not in FILES:
        return 0
    pm = _page_map(pws)
    if pm is None or not getattr(pm, "strokes", None):
        return 0
    from . import record as R
    from .record import Q, Scope
    spec = FILES[fn_name]
    p = int(getattr(pws.page, "page_index", 0))
    have = _companions(log, p)
    done = {(r.detail or {}).get("owner_row") for r in have}
    held: Dict[int, str] = {}
    for r in have:
        for i in (r.detail or {}).get("page_strokes") or ():
            held.setdefault(int(i), str((r.detail or {}).get("owner")))
    n = 0
    for r in list(log.rows(Q.CLAIMED_AREA, R.page(p), scope=Scope.SELF_AND_DESCENDANTS)):
        if r.id in done or not _is_filed_by(r, spec):
            continue
        d = r.detail or {}
        got = own_strokes(pm, [float(v) for v in r.value], str(d.get("owner")), held)
        for i in got["named"]:
            held.setdefault(i, str(d.get("owner")))
        log.observe(r.subject, Q.CLAIMED_AREA, list(got["named"]), reader=r.reader, frame="page", cell=d.get("cell"), owner=d.get("owner"), owner_row=r.id,
                    owner_glyph=None, unit=UNIT, standing="READ", source=SOURCE, how="ink_share_in_rectangle", page_strokes=list(got["named"]),
                    rect=[float(v) for v in r.value], replaces=r.id if got["named"] else None, held_by=got["held_by"], refused_near=got["refused_near"],
                    twins=got["twins"], staff_line=got["staff_line"], overlap=overlap_of(pm, got["named"]))
        n += 1
    return n


# ───────────────────────────── READING WHAT IS LEFT ─────────────────────────────

def _bit_masks() -> Tuple[int, int]:
    from .page_strokes import BARLINE_BIT, STAFF_LINE_BIT
    return BARLINE_BIT, STAFF_LINE_BIT


def left_in_window(binary: np.ndarray, page_map: Any, rect: Sequence[int], earlier: Sequence[int]) -> int:
    """EDITS `binary` (0 = ink) inside one page-px window `(x0, y0, x1, y1)`: the barline's labelled ink is set white EXCEPT what the pieces standing against the rule
    are given back (`piece_ink`, the overlap that is theirs), and the ink of the `earlier` page strokes (the marks claimed before the reader) with THEIR overlap is
    set white. Returns the number of pixels set white. Pure but for `binary`."""
    from . import page_ledger as PL
    st = getattr(page_map, "structure", None)
    H, W = binary.shape
    x0, y0, x1, y1 = (int(v) for v in rect)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if st is None or x1 <= x0 or y1 <= y0:
        return 0
    BARLINE_BIT, _ = _bit_masks()
    allp = PL.piece_ink(page_map, pieces=None, rect=(x0, y0, x1, y1), with_structure=True)
    ox, oy = allp["origin"]
    h, w = allp["ink"].shape
    rule = (st.bits[oy:oy + h, ox:ox + w] & BARLINE_BIT) > 0
    aside = rule & ~allp["given_back"]
    if len(earlier):
        mine = PL.piece_ink(page_map, pieces=list(earlier), rect=(x0, y0, x1, y1), with_structure=True)
        aside |= mine["ink"]
    sub = binary[oy:oy + h, ox:ox + w]
    hit = aside & (sub == 0)
    sub[hit] = 255
    return int(hit.sum())


def what_is_left(binary: Any, pws: Any, cells: Sequence[Any], log: Any, fn_name: str) -> Any:
    """The raster the key-signature and time-signature readers look at (module doc, half 2). With the flag OFF, no page map or no structure layer it returns `binary`
    ITSELF (nothing changes); otherwise a COPY with the barline's labelled ink and the earlier marks' ink set white in each staff's header band (cell 0). One page
    map: the windows are cut from the layer the page map already holds, the page is never re-scanned."""
    if not enabled() or binary is None or getattr(binary, "ndim", 0) != 2:
        return binary
    pm = _page_map(pws)
    if pm is None or getattr(pm, "structure", None) is None:
        return binary
    p = int(getattr(pws.page, "page_index", 0))
    earlier_owners = SET_ASIDE.get(fn_name, ())
    held = named_by(log, p, earlier_owners) if earlier_owners else {}
    out = np.array(binary, copy=True)
    set_white = 0
    staves = {int(getattr(st, "staff_index", i)): st for i, st in enumerate(getattr(pws, "staves", ()))}
    seen = set()
    for c in cells:
        if getattr(c, "measure_index", None) != 0 or not getattr(c, "bbox_page_px", None):
            continue
        st = staves.get(int(c.staff_index))
        lines = list(getattr(st, "line_ys", ()) or ())
        if st is None or len(lines) < 5:
            continue
        sp = float(getattr(st, "line_spacing_px", 0.0) or (lines[4] - lines[0]) / 4.0)
        win = (int(c.bbox_page_px[0]), int(lines[0] - BAND_SPACES * sp), int(c.bbox_page_px[2]), int(lines[4] + BAND_SPACES * sp))
        if win in seen:
            continue
        seen.add(win)
        boxes = _boxes(pm)
        mine = [i for i in held if boxes[i][2] >= win[0] and boxes[i][0] <= win[2] and boxes[i][3] >= win[1] and boxes[i][1] <= win[3]] if len(boxes) else []
        set_white += left_in_window(out, pm, win, mine)
    if not set_white:
        return binary
    return out
