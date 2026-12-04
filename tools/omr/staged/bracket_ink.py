"""ROADMAP 2.378 stage 6c -- A BRACKET OR BRACE HOLDS ITS OWN INK, READ RIGHT AFTER THE BARLINES AND BEFORE THE CLEFS (STAGED GATHER; flag `OMR_BRACKET_OWN_INK`, default OFF).

    benchmarks/claim-order-2026-12/FINDINGS.md "Stage 6 design" lane 6c, and "Stage 6c".

Sean (2026-10-28): brackets and braces are "easy to see and determine from the big picture", so they are claimed first; (2026-12-01): "make sure everything is accounted
for and all readers get the info they need in the correct order." A tall mark at the left edge has nothing to wait for: it is read once the page is cut into strokes and
before the clef, the key and the header column, which stand to its right and used to be filed first.

THE RULE, as a musician says it. A bracket or a brace is the long line or curl that joins staves at the left edge of the system. It holds its own ink, read right after the
barlines and before the clefs; the header column takes what is left, never what the bracket holds.
NEVER: a clef, a staff line, a barline between bars or an instrument name is bracket ink; never ink outside the mark's own shape because it lies inside the rectangle the
reader looked in; joining and separating go by INK, never by box edge. The rectangle stays as "where it looked".

THE CAUSE (FINDINGS "Stage 6c"). The left-edge reader (`page_wide.system_rules`, read once by the barline pass) is the bracket's reader of record and read it as a RECTANGLE,
and `gather_page_claims` filed that rectangle AFTER the clef, the header column, the key and the time signature, because it stands in the function that files the words.
The header column's rectangle (the strip from left of the staff to the clef) lies over the bracket's ink, so the same page strokes were under two claims and the earlier one
won (the column), on every page with a bracket. The ink was never mis-read as a note on the saved pages (both claims refuse a box on it); the fault is a claim order that said
"bracket first" in the plan and "column first" in the code.

WHAT (this file; the rest is one guard in `gather_page_claims`'s bracket branch, one line in `stroke_owner._header_ink_claims`, the order data in `claim_order`):
  `gather_bracket_claim`  the bracket branch of `gather_page_claims`, lifted out and filed at the first moment the page map exists (right after the barline claim and the page
                          map, before the arc trace and every header reader): the same rectangle rows as before (same fields, same `boxes_inside`, same standing) and, for each READ
                          bracket or brace, ONE COMPANION ROW naming the page strokes that are its own ink (`header_ink.own_strokes`: at least half of the stroke's own ink inside
                          the rectangle, never a staff line's remnant, never a carved barline rule). It is the same row the header marks file (`source` "header_ink", `unit`
                          "page_ink"), so the header column's `header_ink.after`, which runs next, finds those strokes HELD (`held_by`) and does not name them: the column reads
                          what is left. At ADJUDICATE the companion REPLACES the rectangle (`stroke_owner._header_ink_claims`): the bracket owns the cell strokes linked to its
                          named page strokes, not the strokes whose centre lies in a rectangle. A systemic barline (the left-edge line the reader names `systemic_barline`) names
                          nothing: that mark IS a line, the rectangle stands as it did.
  `takes_over`            the one predicate `gather_page_claims` and `gather_bracket_claim` both ask, so the bracket is filed once, in one place: flag ON, the bracket claim
                          itself on, and a page map built. OFF (the default) = the bracket branch of `gather_page_claims`, byte for byte.

CONVENTION ASSUMED: the left-edge mark's ink is the page strokes mostly inside the rectangle the barline pass drew around the mark (the register's own half-share cut,
`header_ink.INSIDE_SHARE_MIN`). WHAT WOULD FALSIFY IT: a bracket stroke more than half outside its rectangle (named by nobody), or a stroke of a clef or a note more than half
inside one. NOT CONFIRMED beyond Brahms p0 / p5 / p8 and Litolff p2 / p4 / p8.
"""
from __future__ import annotations

import os
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

DERIVED_CHECK = False
ENV = "OMR_BRACKET_OWN_INK"
OWNER = "bracket"
#: the mark kinds whose ink is a SHAPE read by its strokes. The left-edge line (`systemic_barline`) is a line, not a shape: its rectangle stands as before.
NAMED_KINDS = ("bracket", "brace")


def enabled() -> bool:
    """`OMR_BRACKET_OWN_INK` (ROADMAP 2.378 stage 6c), default OFF: only an explicit 1/true/yes/on enables."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def takes_over(page_map: Any) -> bool:
    """True where the bracket is filed HERE (and `gather_page_claims` leaves it): the flag ON, the bracket claim itself on (`claims.brackets_first_enabled`) and a page map with
    strokes (the ink is named on it). Both callers hand it the same page map."""
    if not enabled():
        return False
    from . import claims as CL
    return bool(CL.brackets_first_enabled() and page_map is not None and getattr(page_map, "strokes", None))


#: where `gather_bracket_claim` leaves word that it filed this page's brackets in this log (memory only, never saved)
FILED_ATTR = "bracket_claim_log"


def filed_early(pws: Any, log: Any) -> bool:
    """True where `gather_bracket_claim` filed this page's brackets into THIS log: `gather_page_claims` then leaves its bracket branch. Asked by the later reader, not
    re-derived from the flag, so the two can never both file or both skip (the page map the early call saw is the one it asks about)."""
    return getattr(pws, FILED_ATTR, None) is log


#: the line that joins the staves at the left edge spans at least this share of the mark's height (a stroke or a carved rule)
LINE_MIN_SHARE_OF_HEIGHT = 0.8
#: a stroke whose left edge stands more than this many pixels right of the left line's right edge is not the bracket's
LINE_SLACK_PX = 1.0


def line_right_edge(page_map: Any, rect: Sequence[float]) -> Optional[float]:
    """The page x of the right edge of the long line that joins the staves at the left of a bracket's rectangle (the tall vertical stroke on the page map, or the carved rule the
    barline pass took out of it), or None where the rectangle holds no such line. PURE. Measured on the ink: the stroke's own box edge, the carved rule's own pixels."""
    x0, y0, x1, y1 = (float(v) for v in rect)
    h = max(1.0, y1 - y0)
    best: Optional[float] = None
    for st in page_map.strokes:
        bx, by, bw, bh = (float(v) for v in st.box)
        if getattr(st, "kind", "") == "vertical" and bh >= LINE_MIN_SHARE_OF_HEIGHT * h and bx + bw >= x0 and bx <= x1 and by < y1 and by + bh > y0:
            best = max(best if best is not None else -1e9, bx + bw)
    structure = getattr(page_map, "structure", None)
    if structure is not None:
        import numpy as np
        for rule in structure.rules:
            xs, ys = rule["xs"], rule["ys"]
            if not xs.size:
                continue
            inside = (xs >= x0) & (xs < x1) & (ys >= y0) & (ys < y1)
            if inside.any() and len(np.unique(ys[inside])) >= LINE_MIN_SHARE_OF_HEIGHT * h:
                best = max(best if best is not None else -1e9, float(xs[inside].max()) + 1.0)
    return best


def through_lines(page_map: Any, rect: Sequence[float], held: Optional[Dict[int, str]], named: Sequence[int], held_by: Sequence[Any]) -> List[int]:
    """The long vertical strokes that run along the whole of the mark inside its rectangle: the line that joins the staves at the left edge. THE RULE, as a musician says it: the line a
    bracket stands beside is the bracket's own, however much longer than the bracket it runs -- on a system of several groups one stroke is the left line of every group's bracket (Brahms
    p22, Sean's too-narrow tile 12, "part of a staff bracket": a box on the thin left line of a 3,032 px stroke, which a half-share rule cannot name because each group's rectangle holds
    less than half of it). A stroke counts where it lies inside the rectangle's width and covers at least `LINE_MIN_SHARE_OF_HEIGHT` of the rectangle's height. NEVER a stroke an earlier bracket
    named or an earlier claim holds (`held`, `held_by`), never one already named. Measured on the stroke's own box edges. PURE."""
    x0, y0, x1, y1 = (float(v) for v in rect)
    h = max(1.0, y1 - y0)
    skip = set(int(i) for i in named) | set(int(i) for i, _o in held_by) | set(int(i) for i in (held or {}))
    out: List[int] = []
    for i, st in enumerate(page_map.strokes):
        if i in skip or getattr(st, "kind", "") != "vertical":
            continue
        bx, by, bw, bh = (float(v) for v in st.box)
        if bx >= x0 - 1.0 and bx + bw <= x1 + 1.0 and min(by + bh, y1) - max(by, y0) >= LINE_MIN_SHARE_OF_HEIGHT * h:
            out.append(i)
    return out


def name_ink(page_map: Any, rect: Sequence[float], held: Optional[Dict[int, str]] = None) -> Dict[str, Any]:
    """The page strokes that are a bracket's or brace's own ink: `header_ink.own_strokes` (half of the stroke's own ink inside the rectangle, measured on its mask; never a
    staff line's remnant, never a carved barline rule; a stroke an earlier claim named is `held_by`), and never a stroke that stands wholly RIGHT of the long line that joins the
    staves (`line_right_edge`): that is the staff's own content, the tip of a clef the rectangle runs over by a few pixels (Litolff p2 `glyph` page stroke 154, a clef's left tip
    that the first replay named as bracket ink). Strokes so left out are `right_of_line`; `line_right` says where the line ends (None: no line found, nothing cut). PURE."""
    from . import header_ink as HI
    got = HI.own_strokes(page_map, rect, OWNER, held)
    got = dict(got, named=sorted(set(got["named"]) | set(through_lines(page_map, rect, held, got["named"], got["held_by"]))))
    line = line_right_edge(page_map, rect)
    beyond: List[int] = []
    if line is not None:
        keep = []
        for i in got["named"]:
            if float(page_map.strokes[i].box[0]) > line + LINE_SLACK_PX:
                beyond.append(int(i))
            else:
                keep.append(i)
        got = dict(got, named=keep)
    return dict(got, right_of_line=beyond, line_right=line)


def gather_bracket_claim(log: Any, pws: Any, cells: Sequence[Any], local: Dict[int, Tuple[int, int]], detections: Dict[str, List[Any]], *,
                         progress: bool = False, page_map: Any = None) -> None:
    """`Q.CLAIMED_AREA` rows of owner `bracket`, ONE PER MARK PER (page, system) -- the bracket branch of `gather_page_claims` (ROADMAP 2.221 m1b), filed early, with the ink
    named. PATH: STAGED GATHER; reads the left-edge marks the barline pass read (`gather._left_edge_marks`, no second scan), the detector's own `brace` / `bracket` boxes (the second
    witness; the only claimant of a thick brace the rule scan misses) and the page map. Files the same rectangle rows the branch filed, then a companion row per READ bracket or
    brace naming its page strokes (module doc). Decides nothing about any box. Does nothing unless `takes_over(page_map)`."""
    if not takes_over(page_map):
        return
    from . import claims as CL
    from . import gather as G
    from . import header_ink as HI
    R, Q, READERS, ABSTAIN, Subject = G.R, G.Q, G.READERS, G.ABSTAIN, G.Subject
    binary = getattr(getattr(pws, "page", None), "binary", None)
    if binary is None:
        return                                   # `gather_page_claims` files the page's `no_page_raster` abstention; nothing is invented here
    p = pws.page.page_index if hasattr(pws.page, "page_index") else 0
    page_sub = R.page(p)
    staff_of = {st.staff_index: st for st in pws.staves}
    sp_by_sys: Dict[int, List[float]] = {}
    start_of: Dict[int, List[float]] = {}
    systems: set = set()
    for st in pws.staves:
        key = local.get(st.staff_index)
        sp = G._spacing(st)
        lines = list(getattr(st, "line_ys", ()) or ())
        if key is not None and getattr(st, "x_start", None) is not None:
            start_of.setdefault(key[0], []).append(float(st.x_start))
        if key is None or not sp or len(lines) < 5:
            continue
        systems.add(key[0])
        sp_by_sys.setdefault(key[0], []).append(float(sp))
    cells_by_sys: Dict[int, List[Any]] = {}
    for c in cells:
        key = local.get(c.staff_index)
        if key is not None and getattr(c, "bbox_page_px", None) and c.staff_index in staff_of:
            cells_by_sys.setdefault(key[0], []).append(c)
    cell_of = {(local[c.staff_index][0], local[c.staff_index][1], c.measure_index): c for c in cells if local.get(c.staff_index) is not None}
    census: Dict[str, int] = {}

    def _count(what: str) -> None:
        census[what] = census.get(what, 0) + 1

    def _sp(sys_idx: int) -> float:
        sp = sp_by_sys.get(sys_idx) or [0.0]
        return sorted(sp)[len(sp) // 2]

    def _inside(sys_idx: int, area: Sequence[float]) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        for c in cells_by_sys.get(sys_idx, ()):
            if not CL.overlaps(area, c.bbox_page_px):
                continue
            st = staff_of[c.staff_index]
            li, k = local[c.staff_index][1], c.measure_index
            dets = detections.get(R.cell(p, sys_idx, li, k).to_key(), ())
            sub_of = (lambda gi, li=li, k=k: R.glyph(p, sys_idx, li, k, gi).to_key())
            out.update(G._claim_boxes_inside(binary, area, dets, c, sub_of, list(st.line_ys), G._spacing(st), skip=set()))
        return out

    def _page_boxes(sys_idx: int, names: Callable[[str], bool]) -> List[Tuple[List[float], str]]:
        got: List[Tuple[List[float], str]] = []
        for ck, dets in detections.items():
            sub = Subject.from_key(ck)
            if sub.system != sys_idx:
                continue
            c = cell_of.get((sub.system, sub.staff, sub.cell))
            if c is None:
                continue
            for d in dets:
                if names(str(d.smufl_name)):
                    pb = G._page_box(c, d)
                    if pb is not None:
                        got.append(([float(v) for v in pb], str(d.smufl_name)))
        return got

    held_strokes: Dict[int, str] = {}                       # page strokes a bracket of this page already named: never named twice

    def _file(sys_idx: int, area: Sequence[float], source: str, *, standing: str = "READ", name: bool = False, **extra: Any) -> None:
        bi = _inside(sys_idx, area)
        row = log.observe(R.system(p, sys_idx), Q.CLAIMED_AREA, [round(float(v), 1) for v in area], reader=READERS.CV_PAGE_CLAIMS,
                          frame=G.FRAME_PAGE, cell=None, scope="system", owner=CL.OWNER_BRACKET, owner_row=extra.pop("owner_row", None), owner_glyph=None,
                          unit="area", standing=standing, source=source, boxes_inside=bi, space_page_px=round(_sp(sys_idx), 3), **extra)
        _count(f"bracket:{source}:{'claimed' if standing == 'READ' else 'marked'}")
        if not (name and standing == "READ"):
            return
        got = name_ink(page_map, [float(v) for v in area], held_strokes)
        for i in got["named"]:
            held_strokes.setdefault(int(i), OWNER)
        # the SAME companion row a header mark files (`header_ink.after`): the header column, read next, finds these strokes held; the settle reads the strokes, not the rectangle
        log.observe(R.system(p, sys_idx), Q.CLAIMED_AREA, list(got["named"]), reader=READERS.CV_PAGE_CLAIMS, frame="page", cell=None, scope="system", owner=OWNER, owner_row=row.id,
                    owner_glyph=None, unit=HI.UNIT, standing="READ", source=HI.SOURCE, how="ink_share_in_rectangle", page_strokes=list(got["named"]),
                    rect=[round(float(v), 1) for v in area], replaces=row.id if got["named"] else None, held_by=got["held_by"], staff_line=got["staff_line"],
                    right_of_line=got["right_of_line"], line_right=got["line_right"])
        _count("bracket:ink_named" if got["named"] else "bracket:ink_named_none_rectangle_stands")

    det_by_sys: Dict[int, List[Tuple[List[float], str]]] = {}
    for s in sorted(systems):
        xs, spv = start_of.get(s), _sp(s)
        if not xs or not spv:
            continue
        x_start = sorted(xs)[len(xs) // 2]
        seen: List[List[float]] = []
        for pb, nm in _page_boxes(s, lambda n: n.startswith(("brace", "bracket"))):
            if (pb[3] - pb[1]) < CL.BRACKET_MIN_HEIGHT_SPACES * spv or pb[2] > x_start + CL.BRACKET_MAX_OFFSET_SPACES * spv:
                continue
            if any(CL._overlap_small(pb, q) >= 0.5 for q in seen):
                continue                              # one brace boxed from two cells: one witness
            seen.append(pb)
            det_by_sys.setdefault(s, []).append((pb, nm))
        marks = G._left_edge_marks(pws, s)
        if not marks and getattr(pws, "system_structure", None) is None:
            _count("bracket:left_edge:page_wide_pass_off")
        held = []
        for a in CL.left_edge_claims(marks, det_by_sys.get(s, ())):
            area, standing = a.pop("area"), a.pop("standing")
            held.append(area)
            _file(s, area, "left_edge_mark", standing=standing, name=(a.get("kind") in NAMED_KINDS), **a)
        for pb, nm in det_by_sys.get(s, ()):
            if not any(CL._overlap_small(pb, h) >= 0.5 for h in held):
                _file(s, pb, "detector_box", kind=nm)
    log.abstain(page_sub, Q.CLAIMED_AREA, reader=READERS.CV_PAGE_CLAIMS, frame=G.FRAME_PAGE, reason=ABSTAIN.OUT_OF_SCOPE,
                owner="page_claims", unit="area", why="bracket_claim_census", census=dict(sorted(census.items())))
    try:
        setattr(pws, FILED_ATTR, log)
    except Exception:
        pass
    if progress:
        print(f"  gather bracket claim p{p} {census}")
