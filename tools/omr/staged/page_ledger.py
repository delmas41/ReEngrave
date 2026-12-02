"""ROADMAP 2.284 -- THE PAGE LEDGER OWNS THE INK: one owner per PAGE stroke, resolved once; every cell view reads it (flag `OMR_PAGE_LEDGER_OWNS`,
default ON (Sean 2026-11-10 "Yes, land it"; "0" turns it off)). STAGED, GATHER (the link) + ADJUDICATE (the one settle).

    Sean 2026-11-09 ("Fix 2", after the 2.283 audit): "the page ledger owns the ink, one owner per page stroke, one consult for every box family ...".
    CLAUDE north star: all ink is accounted for ONE time. CLAUDE §3 claim order; docs/plan-2026-11-03-page-ledger.md §B (the page is the ledger, a
    cell is a view).

THE CAUSE (benchmarks/page-ledger-owns-2026-11/FINDINGS.md, step 1). Ownership is settled per PADDED CELL (`adjudicators/stroke_owner`): the same
page ink is a stroke in two cells' maps, and each cell settles it from the claims IT can see. A barline's area claim and an arc's traced ink
(`[[cell, ordinal]]`) are filed for ONE cell, so the neighbour cell's copy of the same ink stands unclaimed there, and that cell's stem / beam / flag
consumers may read it. Measured on fresh gathers (`disagree_probe.py`): two cells name different owners for the same page pixel on a few percent of
the non-staff ink, almost all of it "an owner in one cell, none in the other".

WHAT, in two halves.

  GATHER (`link_cell_strokes`, inside `gather.gather_stroke_map`): each cell stroke is LINKED to the page stroke (`Q.PAGE_STROKE`, the page map built
  before the arcs, 2.260b M3) that holds its ink: its pixels mapped into the page map's frame, the page stroke holding the most of them, and that
  share, and the share of the page stroke's ink the piece holds (`cover`). Filed on the cell's `Q.STROKE` row as `page_stroke: [ordinal, share, cover]`. Pure geometry; decides nothing. A carved barline rule
  (`page_strokes.carve_columns`, no mask) holds the carved rows of its column box.

  ADJUDICATE (`settle_page`, called once per page before the cells' `Q.STROKE_OWNER` verdicts are made): every cell's candidates (the same
  `stroke_owner.own_strokes`, unchanged: boxes, register areas, arc / hairpin traces, layers, vetoes, shapes) are pooled PER PAGE STROKE over the
  cells that see it -- a claimant counted once by its key; only the views that see the stroke whole where one does (`WHOLE_VIEW_MIN`) -- and settled ONCE by the same table (`stroke_owner._settle`). Each cell's verdict then
  READS that one ownership for every linked stroke; it never re-derives it. Box verdicts, the claim-final census and every consumer read the cell
  verdict as before, so nothing downstream changes its code.

THE LINK RULE (`LINK_SHARE_MIN`). A cell stroke joins a page stroke only where at least this share of ITS ink lies on that one page stroke: a piece
the cell edge cut (all of its ink on the one page stroke) joins; a piece the cell fused from two page strokes (a head touching a barline the page map
carved) does not, and keeps its cell's own verdict -- a fused piece's claims would otherwise be given to the other mark's ink in another cell.
CONVENTION ASSUMED: one page stroke is one mark's ink (the page map's own split, the same finders as the cell map). WHAT WOULD FALSIFY IT: a page
stroke that is two marks fused while one cell cut them apart (then two owners pool on one stroke and it reads contested: counted, never chosen).
NOT CONFIRMED by Sean.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

DERIVED_CHECK = False
ENV = "OMR_PAGE_LEDGER_OWNS"
#: a cell stroke joins a page stroke when at least this share of its own ink lies on that one page stroke (module doc)
LINK_SHARE_MIN = 0.8
#: a cell SEES a page stroke WHOLE when its piece holds at least this share of the page stroke's ink: where some cell sees it whole, only the whole views'
#: claims are pooled. A claim on a piece the cell edge cut is not a claim on the mark: round 1 (Litolff p4) a neighbour staff's head box "could" on a 0.2-sp
#: sliver of a stem took the whole stem; round 3 (Litolff p6, Sean's judged eighth, 2.78 tile 11) a barline area's CENTRE rule on the cut edge of a head
#: took the whole head. A stroke no cell sees whole (a system-tall rule, a long slur) pools every view.
WHOLE_VIEW_MIN = 0.8


def is_view(ln: Sequence[float]) -> bool:
    """ROADMAP 2.284 r5: a linked cell piece is a VIEW of its page stroke -- the same ink, as one frame shows it -- only where it sees the stroke whole
    (`cover` >= `WHOLE_VIEW_MIN`) or the CELL EDGE cut it (`ln[3]` = 1: the stroke map's `cut` fact, an edge of the crop the piece touches). A piece the
    cell's own finders split off INSIDE the crop, holding a small share of the page stroke, is a different SPLIT of the ink, not a view of it: the page
    map fused it with another mark the cell keeps apart (Litolff p6 cell 6/1/8/10: a beam-stem blob the page map fused with a dynamic `f`; the f's
    claim reached the blob through the page stroke and the chord's beam read went ambiguous, Sean's 2.284 tiles 3-4). Such a piece neither feeds the
    page settle nor takes it: it keeps its cell's own verdict, exactly as a piece the CELL fused (`LINK_SHARE_MIN`) does. No new cut: the whole-view
    share and the stroke map's own cut fact. A link filed without the cut fact (`len(ln) < 4`, an r1-r4 record) is read as before (a view)."""
    if len(ln) < 4:
        return True
    return float(ln[2]) >= WHOLE_VIEW_MIN or float(ln[3]) > 0.0


def enabled() -> bool:
    """`OMR_PAGE_LEDGER_OWNS` (ROADMAP 2.284), default ON (Sean 2026-11-10 "Yes, land it"; "0" turns it off): the same opt-out as `OMR_PAGE_TREMOLO`."""
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "false", "no", "off")


# ───────────────────────────── GATHER: the link ─────────────────────────────

class PageLabels:
    """The page map's strokes painted into one label image in the map's reduced frame (0 = no stroke, i + 1 = `Q.PAGE_STROKE` ordinal i), the carved
    barline rules painted where no stroke stands inside their column box, and one pixel of dilation into the background (a stroke's edge in the cell's
    reduced frame lies a fraction of a pixel off the page's)."""

    def __init__(self, page_map: Any, shape_px: Sequence[int]):
        import cv2
        s = float(page_map.scale)
        h, w = int(np.ceil(shape_px[0] * s)) + 2, int(np.ceil(shape_px[1] * s)) + 2
        lab = np.zeros((h, w), np.int32)
        n = len(page_map.strokes)
        for i, (m, x0, y0) in enumerate(page_map.masks):
            if getattr(m, "size", 0) == 0:
                continue
            mh, mw = m.shape
            y1, x1 = min(h, y0 + mh), min(w, x0 + mw)
            if y1 <= y0 or x1 <= x0:
                continue
            sub = lab[y0:y1, x0:x1]
            sub[m[:y1 - y0, :x1 - x0].astype(bool)] = i + 1
        for k, b in enumerate(getattr(page_map, "barlines", None) or ()):
            bx0, by0, bx1, by1 = (float(v) for v in b["box"][:4])
            a0, a1 = max(0, int(np.floor(by0 * s))), min(h, int(np.ceil(by1 * s)) + 1)
            c0, c1 = max(0, int(np.floor(bx0 * s))), min(w, int(np.ceil(bx1 * s)) + 1)
            if a1 > a0 and c1 > c0:
                sub = lab[a0:a1, c0:c1]
                sub[sub == 0] = n + k + 1
        d = cv2.dilate(lab.astype(np.float32), np.ones((3, 3), np.uint8)).astype(np.int32)
        self.lab = np.where(lab == 0, d, lab)
        self.raw = lab                                  # ROADMAP 2.373: the labels WITHOUT the dilation -- only ink is counted as ink
        self.n_strokes = n
        self.scale = s
        self.ink = np.bincount(lab.ravel())             # each page stroke's own ink, px of the map's frame (index = ordinal + 1)


def labels_of(page_map: Any, shape_px: Sequence[int]) -> "PageLabels":
    """ROADMAP 2.373: ONE `PageLabels` per page map (memoised on it): the stroke map's link and the box ink below read the same labels."""
    got = getattr(page_map, "_page_labels_2373", None)
    if got is None:
        got = PageLabels(page_map, shape_px)
        try:
            setattr(page_map, "_page_labels_2373", got)
        except Exception:
            pass
    return got


#: ROADMAP 2.373: the page-stroke ordinal a carved barline rule's label stands for in `box_page_ink` (the labels paint it `n + k + 1`): -1 -- a barline, not a stroke
BARLINE_INK = -1


#: ROADMAP 2.373: a vertical page stroke at least this long is a LINE (a stem or a rule) in `box_page_ink`'s third field (`page_heads.STEM_MIN_LEN_SP`, 1.5)
LINE_MIN_LEN_SP = 1.5


def line_strokes(page_map: Any) -> set:
    """ROADMAP 2.373: the ordinals of the page map's LINES -- a vertical stroke at least `LINE_MIN_LEN_SP` long (a stem, a barline, a bracket's rule)."""
    got = getattr(page_map, "_line_strokes_2373", None)
    if got is None:
        got = {i for i, st in enumerate(getattr(page_map, "strokes", None) or ())
               if getattr(st, "kind", "") == "vertical" and float(getattr(st, "length_sp", 0.0) or 0.0) >= LINE_MIN_LEN_SP}
        try:
            setattr(page_map, "_line_strokes_2373", got)
        except Exception:
            pass
    return got


def box_page_ink(page_box: Sequence[float], labels: "PageLabels", lines: Any = (), extents: Any = None) -> List[List[Any]]:
    """ROADMAP 2.373 (STAGED GATHER, decides nothing): the INK inside one box, by the page stroke it is: `[[page stroke ordinal, px, line], ...]`, most ink
    first, counted on the page map's own labels (its reduced frame, no dilation: paper is never counted). A carved barline rule's ink is ordinal
    `BARLINE_INK`. `line` is 1 for a LINE (`line_strokes`: a stem, a rule; a barline's carved rule), so a reader can leave a stem out of a mark's own ink
    without reading the page strokes. The question it lets a later reader ask is "whose ink is this box standing on?", by ink and never by the box
    (Sean 2026-11-18: "We use the boxes to identify something, but then claim only the ink")."""
    s = labels.scale
    H, W = labels.raw.shape
    y0, y1 = max(0, int(np.floor(float(page_box[1]) * s))), min(H, int(np.ceil(float(page_box[3]) * s)))
    x0, x1 = max(0, int(np.floor(float(page_box[0]) * s))), min(W, int(np.ceil(float(page_box[2]) * s)))
    if y1 <= y0 or x1 <= x0:
        return []
    cnt = np.bincount(labels.raw[y0:y1, x0:x1].ravel())
    out: Dict[int, int] = {}
    for lab_id in np.nonzero(cnt)[0]:
        if lab_id == 0:
            continue
        o = int(lab_id) - 1
        o = o if o < labels.n_strokes else BARLINE_INK
        out[o] = out.get(o, 0) + int(cnt[lab_id])
    rows = [[o, n, 1 if (o == BARLINE_INK or o in lines) else 0] for o, n in sorted(out.items(), key=lambda t: (-t[1], t[0]))]
    if extents is not None:          # ROADMAP 2.373 r2: each page stroke's whole extent (page px), so an AREA claim can be asked "is all of this ink yours?"
        for r in rows:
            e = extents.get(r[0]) if r[0] != BARLINE_INK else None
            if e is not None:
                r.extend(round(float(v), 1) for v in e)
    return rows


def stroke_extents(page_map: Any) -> Dict[int, Tuple[float, float, float, float]]:
    """ROADMAP 2.373 r2: `{page stroke ordinal: (x0, y0, x1, y1)}` in page px -- the whole extent of each stroke's ink (`Q.PAGE_STROKE` `bbox_page_px`),
    memoised on the page map. A stroke whose extent lies inside an area holds ALL its ink inside it: the area claim's ink, asked by ink."""
    got = getattr(page_map, "_extents_2373", None)
    if got is None:
        got = {}
        for i, st in enumerate(getattr(page_map, "strokes", None) or ()):
            x, y, w, h = st.box
            got[i] = (float(x), float(y), float(x + w), float(y + h))
        try:
            setattr(page_map, "_extents_2373", got)
        except Exception:
            pass
    return got


def link_cell_strokes(res: Any, cell_rect: Sequence[float], upscale: float, labels: PageLabels) -> List[Optional[Tuple[int, float, float]]]:
    """Per cell stroke (ordinal = index of `res.strokes`): `(page stroke ordinal, share of the cell stroke's ink on it, share of the PAGE stroke's ink the
    piece holds)` or None (no page stroke under it). `res` = the cell's `stroke_map.CellStrokes` (masks in its reduced frame, `res.scale` reduced / canonical); `cell_rect` / `upscale` = the
    cell's `bbox_page_px` and `upscale_factor` (canonical px = page px x upscale)."""
    out: List[Optional[Tuple[int, float]]] = []
    rs = float(res.scale)
    k = labels.scale / (rs * float(upscale))
    H, W = labels.lab.shape
    ox, oy = float(cell_rect[0]) * labels.scale, float(cell_rect[1]) * labels.scale
    for (m, x0, y0) in res.masks:
        ys, xs = np.nonzero(m)
        if xs.size == 0:
            out.append(None)
            continue
        px = np.clip(((x0 + xs + 0.5) * k + ox).astype(np.int64), 0, W - 1)
        py = np.clip(((y0 + ys + 0.5) * k + oy).astype(np.int64), 0, H - 1)
        ids = labels.lab[py, px]
        cnt = np.bincount(ids)
        cnt[0] = 0
        if cnt.size <= 1 or cnt.max() == 0:
            out.append(None)
            continue
        best = int(cnt.argmax())
        page_ink = float(labels.ink[best]) if best < labels.ink.size else 0.0
        cover = min(1.0, float(cnt[best]) * k * k / page_ink) if page_ink > 0 else 0.0
        out.append((best - 1, round(float(cnt[best]) / float(xs.size), 3), round(cover, 3)))
    return out


# ───────────────────────────── ADJUDICATE: one settle per page ─────────────────────────────

def tier_index(tiers: Sequence[Sequence[str]]) -> Dict[str, int]:
    return {f: i for i, t in enumerate(tiers) for f in t}


def pool(cell_views: Dict[Any, Dict[int, Any]], links: Dict[Any, Dict[int, Tuple[float, ...]]], tiers: Sequence[Sequence[str]],
         false_heads: frozenset = frozenset(), barline_first: bool = False, rank: Any = None) -> Tuple[Dict[int, Any], Dict[str, int]]:
    """PURE. `cell_views` = `{cell key: {ordinal: stroke_owner.Ownership}}` (each cell's own settle); `links` = `{cell key: {ordinal: (page id, share[, cover, cut by the cell edge])}}`.
    Returns (`{page id: Ownership}` -- the one settle of the pooled candidates of every LINKED cell stroke, ordinal = the page id --, census).
    A claimant is pooled once per (key, how); candidates are ordered by claim tier, then key, as `own_strokes` lists them -- or, with `rank` (ROADMAP 2.378 stage 2,
    a `claim_order.Ranking`), by the rank the claim-order list gives their claimant, then key."""
    from . import stroke_owner as SO
    ti = tier_index(tiers)
    cands: Dict[int, List[Dict[str, Any]]] = {}
    seen: Dict[int, set] = {}
    members: Dict[int, int] = {}
    whole: set = set()
    census: Dict[str, int] = {}
    views: List[Tuple[int, bool, Any]] = []
    for ck, view in cell_views.items():
        lk = links.get(ck) or {}
        for o, w in view.items():
            ln = lk.get(o)
            if ln is None or ln[1] < LINK_SHARE_MIN:
                census["unlinked_strokes"] = census.get("unlinked_strokes", 0) + 1
                continue
            if not is_view(ln):
                census["split_differently"] = census.get("split_differently", 0) + 1
                continue
            pid = int(ln[0])
            members[pid] = members.get(pid, 0) + 1
            is_whole = len(ln) < 3 or float(ln[2]) >= WHOLE_VIEW_MIN
            if is_whole:
                whole.add(pid)
            views.append((pid, is_whole, w))
    for pid, is_whole, w in views:
        cs = cands.setdefault(pid, [])
        sn = seen.setdefault(pid, set())
        for c in w.candidates:
            if pid in whole and not is_whole:
                census["cut_view_claims_left_out"] = census.get("cut_view_claims_left_out", 0) + 1
                continue
            key = (str(c["key"]), str(c.get("how", "")))
            if key in sn:
                # ROADMAP 2.365 (`OMR_BEAM_INK_NOT_HELD`): a view that saw the stroke join its stems' ends refused this claim on it; that refusal
                # stands over a view (a neighbour's crop) that could not see the stems. Flag OFF: no candidate carries the word.
                if str(c.get("why", "")).startswith(SO.BEAM_WHY):
                    for k_, e in enumerate(cs):
                        if (str(e["key"]), str(e.get("how", ""))) == key and not str(e.get("why", "")).startswith(SO.BEAM_WHY):
                            cs[k_] = dict(c)
                continue
            sn.add(key)
            cs.append(dict(c))
    out: Dict[int, Any] = {}
    for pid, cs in cands.items():
        cs[:] = SO.release_beam_claims(cs, false_heads)          # ROADMAP 2.365 (flag OFF: no view carries the beam mark; unchanged); 2.366 (b) false heads
        # ROADMAP 2.371 r2 (`barline_first`, flag `OMR_PAGE_CLAIM_TAKES_ITS_STROKES`; False = as before): the barline is read first on the page
        # (claim_order.LAYERS: barline / bracket, then clef / key / meter) and its claim stands first among the first tier's -- a neighbouring staff's
        # time-signature box drawn over a sliver of the carved column no longer contests the whole column (Brahms tile 17, Sean "part of a barline").
        # NEVER any other area (round 1's "every area decides first" gave a page accidental's ink to a written head, Litolff p6 6/0/2/10).
        bl = lambda c: 0 if (barline_first and str(c["family"]) == "barline" and c.get("how") == "area") else 1
        if rank is None:
            cs.sort(key=lambda c: (ti.get(str(c["family"]), 0 if c.get("how") == "area" else 99), bl(c), str(c["key"])))
        else:
            # ROADMAP 2.378 stage 2: the rank the list gives (`claim_order.Ranking`), not the family's tier; the barline rule above is the one explicit exception and
            # stands first of all (as it stood first of the first tier: the barline is a first-tier claim, so the default order is the same)
            cs.sort(key=lambda c: (bl(c), rank.of_candidate(c), str(c["key"])))
        out[pid] = SO._settle(pid, {pid: cs}, {**ti, **{str(c["family"]): 0 for c in cs if str(c["family"]) not in ti}})
    census["linked"] = len(members)
    census["seen_twice"] = sum(1 for n in members.values() if n > 1)
    census["seen_whole"] = len(whole)
    return out, census


def apply(view: Dict[int, Any], link: Dict[int, Tuple[float, ...]], page: Dict[int, Any]) -> Tuple[Dict[int, Any], Dict[str, int]]:
    """PURE. One cell's ownership with every LINKED stroke given the page's one settle (ordinal restored to the cell's). Returns (view, what changed)."""
    from dataclasses import replace
    out = dict(view)
    ch: Dict[str, int] = {}
    for o, w in view.items():
        ln = link.get(o)
        if ln is None or ln[1] < LINK_SHARE_MIN or not is_view(ln) or int(ln[0]) not in page:
            continue
        p = page[int(ln[0])]
        nw = replace(p, ordinal=o)
        if (nw.state, nw.family) != (w.state, w.family):
            k = "%s:%s->%s:%s" % (w.state, w.family or "", nw.state, nw.family or "")
            ch[k] = ch.get(k, 0) + 1
        out[o] = nw
    return out, ch


# ───────────────────────────── ROADMAP 2.378 stage 4b: the see-through structure layer ─────────────────────────────
#
# Sean 2026-12-01: "I would want things like staff lines and bar lines to be seen first, but where something else overlaps that like say a sharp
# sign ... or a [clef] sign runs into a bar line the ink where they cross over would need to belong to the new symbol not the old symbol ... if
# something really needs the ink to be identified correctly. It should claim the ink."
#
# The page map's pieces are made from a raster with the barline's rule cut out and the staff lines erased (`page_strokes`); what the cut and the
# eraser took is kept as LABELS (`page_strokes.StructureLayer`, on the page map, memory only). A label is not an owner: nothing here moves a piece's
# ink or a claim, and a mark never gains more than the overlap itself from a label. NOTHING READS THESE TWO FUNCTIONS YET (test tooling and the stage-4
# readers to come); they are pure.
#
#   piece_ink       the page-pixel ink of a set of pieces (or of a page rectangle), WITHOUT the labelled ink (what a reader sees today) or WITH the
#                   overlap given back, and which labelled runs that overlap was
#   label_share     how much of a page rectangle's ink is labelled barline / staff line, and how much stands as pieces
#
# THE OVERLAP RULE (the same words for both kinds, the 2.376 staff-line test turned around):
#   * a staff line: where a piece's ink stands directly above AND directly below a labelled stretch of one column (a stem, a head or a sign running
#     across the line), that stretch is the piece's; a line is never given to a piece that only lies against it; NEVER a stretch longer than half a
#     space (that is a barline or a stem, not the line's own thickness).
#   * a barline: on a row where the piece's ink stands against the rule on BOTH sides, the whole carved run between is the piece's (it crosses the
#     rule); where it stands against ONE side, only the carved ink beyond the rule's own measured width on that side (the cut's one-pixel pad and any
#     bulge) is the piece's. Inside the rule's own width the ink cannot be told from the rule's, and stays the rule's.
# CONVENTION ASSUMED: Sean's ruling above, read as "the later mark takes what it overlaps, the line still stands whole". WHAT WOULD FALSIFY IT: a
# neighbouring head's edge given to a barline or a clef given a rule's pixels beyond the overlap (the controls measure both). NOT CONFIRMED beyond
# the two plates.

#: a staff-line stretch given back is at most this many spaces tall (the line's own thickness, never a stem)
LINE_GIVE_BACK_MAX_SPACES = 0.5
#: how far past a rule's carved extent a piece's ink counts as standing against it (px)
RULE_TOUCH_PX = 2


def _footprints(page_map: Any, rect: Sequence[int], wanted: Optional[Sequence[int]]) -> Tuple[np.ndarray, np.ndarray]:
    """`(wanted, other)`: boolean page-pixel footprints inside `rect` (x0, y0, x1, y1) of the requested pieces and of every other piece. A reduced-frame
    mask pixel covers the page pixels `[r / scale, (r + 1) / scale)`; the requested pieces' footprints are also grown by one reduced pixel into
    ground no other piece covers (the reduction rounds a thin edge away)."""
    import cv2
    x0, y0, x1, y1 = (int(v) for v in rect)
    s = float(page_map.scale)
    px = ((np.arange(x0, x1) + 0.5) * s).astype(np.int64)
    py = ((np.arange(y0, y1) + 0.5) * s).astype(np.int64)
    rx0, rx1, ry0, ry1 = int(px[0]), int(px[-1]) + 1, int(py[0]), int(py[-1]) + 1
    lab = np.zeros((ry1 - ry0, rx1 - rx0), np.int32)
    for i, (m, mx, my) in enumerate(page_map.masks):
        if getattr(m, "size", 0) == 0:
            continue
        a0, a1, b0, b1 = max(mx, rx0), min(mx + m.shape[1], rx1), max(my, ry0), min(my + m.shape[0], ry1)
        if a1 <= a0 or b1 <= b0:
            continue
        sub = m[b0 - my:b1 - my, a0 - mx:a1 - mx].astype(bool)
        lab[b0 - ry0:b1 - ry0, a0 - rx0:a1 - rx0][sub] = i + 1
    want = np.zeros(len(page_map.masks) + 1, bool)
    for i in (wanted if wanted is not None else range(len(page_map.masks))):
        want[int(i) + 1] = True
    is_want = want[lab] & (lab > 0)
    is_other = (~want[lab]) & (lab > 0)
    grown = cv2.dilate(is_want.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~is_other
    ci, cj = np.ix_(py - ry0, px - rx0)
    return grown[ci, cj], is_other[ci, cj]


def _crop(a: np.ndarray, rect: Sequence[int]) -> np.ndarray:
    x0, y0, x1, y1 = (int(v) for v in rect)
    return a[y0:y1, x0:x1]


def piece_ink(page_map: Any, pieces: Optional[Sequence[int]] = None, rect: Optional[Sequence[float]] = None, with_structure: bool = True) -> Dict[str, Any]:
    """The page-pixel ink of `pieces` (`Q.PAGE_STROKE` ordinals; None = every piece in `rect`) inside `rect` (x0, y0, x1, y1 page px; None = the pieces'
    boxes, padded 4 px), as `{origin: (x0, y0), ink: bool[h, w], given_back: bool[h, w], runs: [...], pieces: [...]}`. WITHOUT the structure (`with_structure`
    False) `ink` is what the pieces hold today (the carved raster under their footprints) and `given_back` is empty. WITH it, `ink` also holds the labelled
    pixels the pieces overlap (module comment), and `given_back` is exactly those pixels (`ink_with & ~ink_without`); `runs` says which labelled run
    each came from: `{"kind": "barline", "rule": k, "px": n}` / `{"kind": "staff_line", "px": n}`. Pure: no page map field is changed."""
    canvas = page_map.assembly.canvas
    H, W = canvas.shape
    if rect is None:
        if not pieces:
            raise ValueError("piece_ink needs pieces or a rect")
        boxes = [page_map.strokes[i].box for i in pieces]
        rect = (min(b[0] for b in boxes) - 4, min(b[1] for b in boxes) - 4, max(b[0] + b[2] for b in boxes) + 4, max(b[1] + b[3] for b in boxes) + 4)
    x0, y0, x1, y1 = (int(round(v)) for v in rect)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    r = (x0, y0, x1, y1)
    if pieces is None:
        s = float(page_map.scale)
        pieces = [i for i, (m, mx, my) in enumerate(page_map.masks)
                  if getattr(m, "size", 0) and mx < x1 * s + 1 and mx + m.shape[1] > x0 * s - 1 and my < y1 * s + 1 and my + m.shape[0] > y0 * s - 1]
    mine, _other = _footprints(page_map, r, list(pieces))
    base = (_crop(canvas, r) == 0) & mine
    ink = base.copy()
    given = np.zeros_like(ink)
    runs: List[Dict[str, Any]] = []
    st = getattr(page_map, "structure", None)
    if with_structure and st is not None:
        from .page_strokes import BARLINE_BIT, STAFF_LINE_BIT
        bits = _crop(st.bits, r)
        # a staff line: a labelled stretch of one column with this ink directly above and below
        line = (bits & STAFF_LINE_BIT) > 0
        if line.any():
            cap = max(1, int(LINE_GIVE_BACK_MAX_SPACES * float(page_map.sp)))
            up = np.zeros_like(base)
            dn = np.zeros_like(base)
            up[1:] = base[:-1]                                  # ink one row above
            dn[:-1] = base[1:]                                  # ink one row below
            start = line & ~np.vstack([np.zeros((1, line.shape[1]), bool), line[:-1]])
            end = line & ~np.vstack([line[1:], np.zeros((1, line.shape[1]), bool)])
            rid = (np.cumsum(start, axis=0) + np.arange(line.shape[1])[None, :] * (line.shape[0] + 1)) * line
            ids = rid[line]
            uniq, inv = np.unique(ids, return_inverse=True)
            n = uniq.size
            length = np.bincount(inv, minlength=n)
            has_up = np.zeros(n, bool)
            has_dn = np.zeros(n, bool)
            s_line, e_line = start[line], end[line]
            has_up[inv[s_line]] = up[line][s_line]
            has_dn[inv[e_line]] = dn[line][e_line]
            take = (length <= cap) & has_up & has_dn
            sel = np.zeros_like(line)
            sel[line] = take[inv]
            if sel.any():
                given |= sel
                runs.append({"kind": "staff_line", "px": int(sel.sum())})
        # a barline: row by row, against each carved rule
        for k, rule in enumerate(st.rules):
            ry = rule["rows_y"]
            m = (ry >= y0) & (ry < y1)
            if not m.any():
                continue
            hw = rule["rule_width_px"] / 2.0
            n_k = 0
            for y, xc in zip(ry[m], rule["xc"][m]):
                lo, hi = max(0, int(xc) - int(hw) - 4 - x0), min(x1 - x0, int(xc) + int(hw) + 5 - x0)
                if hi <= lo:
                    continue
                row = (bits[int(y) - y0, lo:hi] & BARLINE_BIT) > 0
                if not row.any():
                    continue
                xs = np.nonzero(row)[0] + lo
                a, b = int(xs.min()), int(xs.max())
                left = bool(base[int(y) - y0, max(0, a - RULE_TOUCH_PX):a].any())
                right = bool(base[int(y) - y0, b + 1:min(base.shape[1], b + 1 + RULE_TOUCH_PX)].any())
                if not (left or right):
                    continue
                if left and right:
                    pick = xs
                else:
                    off = (xs + x0) - float(xc)
                    pick = xs[off < -hw] if left else xs[off > hw]
                if pick.size:
                    n_k += int((~given[int(y) - y0, pick]).sum())
                    given[int(y) - y0, pick] = True
            if n_k:
                runs.append({"kind": "barline", "rule": k, "px": n_k})
        ink = base | given
    return {"origin": (x0, y0), "ink": ink, "given_back": given & ~base, "runs": runs, "pieces": [int(i) for i in pieces]}


def label_share(page_map: Any, rect: Sequence[float]) -> Dict[str, Any]:
    """The ink of a page rectangle, by what it is: `{total, piece, barline, staff_line, barline_rules: {rule: px}}` in page pixels, where `piece` is raster
    ink the pieces hold and `barline` / `staff_line` the labelled ink the carve and the eraser took out. `total` is their sum: the page's own ink
    in the rectangle (the carved raster plus what was taken). Measures the mark's rectangle, never decides who owns it."""
    from .page_strokes import BARLINE_BIT, STAFF_LINE_BIT
    canvas = page_map.assembly.canvas
    H, W = canvas.shape
    x0, y0, x1, y1 = (int(round(v)) for v in rect)
    r = (max(0, x0), max(0, y0), min(W, x1), min(H, y1))
    out: Dict[str, Any] = {"piece": int((_crop(canvas, r) == 0).sum()), "barline": 0, "staff_line": 0, "barline_rules": {}}
    st = getattr(page_map, "structure", None)
    if st is not None:
        bits = _crop(st.bits, r)
        out["barline"] = int(((bits & BARLINE_BIT) > 0).sum())
        out["staff_line"] = int(((bits & STAFF_LINE_BIT) > 0).sum())
        for k, rule in enumerate(st.rules):
            m = (rule["ys"] >= r[1]) & (rule["ys"] < r[3]) & (rule["xs"] >= r[0]) & (rule["xs"] < r[2])
            if m.any():
                out["barline_rules"][k] = int(m.sum())
    out["total"] = out["piece"] + out["barline"] + out["staff_line"]
    return out


# ───────────────────────────── ROADMAP 2.378 stage 6a: the ledger at GATHER ─────────────────────────────
#
# Sean (2026-12-01): "what we need is the ability to have everything access the information and read it and then be able to move them around to see which
# order they should be in"; "all readers get the info they need in the correct order".
#
# RULE, as a musician says it: every reader on the page-wide pass is handed the same page and the same running list of ink already held; a reader that
# claims ink adds it to the list at once, so the next reader sees it. NEVER: a reader edits another's entry; a staff line or a barline's label becomes an
# owner; the order lives in two places.
#
# `GatherLedger` is that running list, by PAGE stroke (`Q.PAGE_STROKE` ordinal; a carved barline rule stands at `len(strokes) + k`, as the record files it). It is
# built by `page_pass.run_page_pass` (flag `OMR_GATHER_LEDGER`, default OFF) from the claim rows each step filed, in memory only: NO row of the record, NOTHING
# READS IT YET (stage 6a), so the written file is the same with it ON or OFF. `left` is the question a reader will ask: what of this rectangle did nobody earlier
# hold, with the staff lines and barlines seen through (stage 4b's `piece_ink`).
#
# HOW A ROW BECOMES STROKES (`strokes_of_row`; the same words the settle and `header_ink` use, never the rectangle's box alone):
#   * a row that NAMES page strokes (`detail.page_strokes`, or a `page_ink` row whose value is the list): those strokes -- `how` "named";
#   * a barline's rectangle: every carved rule that has carved ink inside it -- `how` "rule inside the rectangle";
#   * any other rectangle (a header mark, a word, a bracket): the strokes holding at least half THEIR OWN ink inside it, never a staff line's remnant, never a
#     carved rule (`header_ink.own_strokes`) -- `how` "ink share in the rectangle";
#   * a row that names no page stroke (a slur or hairpin traced as `[[cell, ordinal]]`; a census row): not placed; counted per claimant in `unplaced`.
# `overlap` (the labelled ink a header mark also holds, header_ink's overlap function) is filled for the header owners only (`OVERLAP_OWNERS`): it costs a piece_ink per
# row, and nothing else needs it tonight. `shared` (Sean 2026-12-01: a slur crossing a stem / barline / letter is BOTH marks') is carried but never filled yet
# (stage 5 does the crossings); `left(share_with=...)` is where a reader will say whose holds it shares.
#
# SEAM, lane 2.373 (not landed): `box_page_ink` / `area_claims_by_ink` / `ink_owner.py` plug in at `GatherLedger.box_family_hook`, a callable
# `(ledger, claimant, row) -> {stroke: how}` that `strokes_of_row` calls for a row that no rule above places. Unset today; this lane neither uses nor copies them.

#: the owners whose holds carry `overlap` (a clef, a column, a key, a time signature: the marks that stand across a staff line or against a barline)
OVERLAP_OWNERS = ("clef", "leading_column", "key_signature", "meter")


class Hold:
    """One claimant's hold on one page stroke. Plain data; never edited after it is filed."""
    def __init__(self, claimant: str, standing: str, how: str, row: str, overlap: Sequence[Any] = (), shared: Sequence[str] = ()) -> None:
        self.claimant, self.standing, self.how, self.row = claimant, standing, how, row
        self.labelled, self.shared = tuple(overlap), tuple(shared)          # `labelled`: the staff-line / barline ink this hold also stands across (the overlap, stage 4b)

    def as_dict(self) -> Dict[str, Any]:
        return dict(claimant=self.claimant, standing=self.standing, how=self.how, row=self.row, overlap=list(self.labelled), shared=list(self.shared))


class GatherLedger:
    """The running list of page ink held so far (module comment). Append-only: a claimant that comes later never edits an earlier entry; `held_by` is the FIRST
    holder (the one who came earlier in the pass), `holders` is everyone, in the order they filed."""

    #: SEAM for lane 2.373 (module comment): `(ledger, claimant, row) -> {page stroke ordinal: how}` or None. Unset today.
    box_family_hook: Optional[Any] = None

    def __init__(self, page_map: Any, page: int = 0) -> None:
        self.pm = page_map
        self.page = int(page)
        self.n_strokes = len(getattr(page_map, "strokes", ()) or ())
        self.holds: Dict[int, List[Hold]] = {}
        self.seen: set = set()
        self.unplaced: Dict[str, int] = {}
        self.rows_by_claimant: Dict[str, int] = {}
        self.steps: List[str] = []

    # ── filing ──
    def hold(self, stroke: int, claimant: str, *, standing: str = "READ", how: str = "named", row: str = "", overlap: Sequence[Any] = (), shared: Sequence[str] = ()) -> None:
        self.holds.setdefault(int(stroke), []).append(Hold(claimant, standing, how, row, overlap, shared))

    def held_by(self, stroke: int) -> Optional[str]:
        h = self.holds.get(int(stroke))
        return h[0].claimant if h else None

    def holders(self, stroke: int) -> List[str]:
        return [h.claimant for h in self.holds.get(int(stroke), ())]

    def rule_ordinal(self, k: int) -> int:
        """The page ordinal of carved barline rule `k` (`PageMap.barlines[k]`, filed after the strokes)."""
        return self.n_strokes + int(k)

    def strokes_of_row(self, row: Any, claimant: str) -> Dict[int, str]:
        """`{page stroke ordinal: how}` the row holds (module comment). PURE of the ledger's holds."""
        d = getattr(row, "detail", None) or {}
        v = getattr(row, "value", None)
        owner = str(d.get("owner") or "")
        if v == "census" or str(d.get("unit") or "").endswith("census"):
            return {}
        named = d.get("page_strokes")
        if isinstance(named, (list, tuple)):
            return {int(i): "named" for i in named if isinstance(i, int)}
        if d.get("unit") == "page_ink" and isinstance(v, (list, tuple)) and all(isinstance(i, int) for i in v):
            return {int(i): "named" for i in v}
        if d.get("unit") == "area" and isinstance(v, (list, tuple)) and len(v) == 4:
            rect = [float(t) for t in v]
            if owner == "barline":
                st = getattr(self.pm, "structure", None)
                out: Dict[int, str] = {}
                if st is not None:
                    for k, rule in enumerate(st.rules):
                        xs, ys = rule["xs"], rule["ys"]
                        if xs.size and bool(((xs >= rect[0]) & (xs < rect[2]) & (ys >= rect[1]) & (ys < rect[3])).any()):
                            out[self.rule_ordinal(k)] = "rule inside the rectangle"
                return out
            from . import header_ink as HI
            got = HI.own_strokes(self.pm, rect, owner)
            return {int(i): "ink share in the rectangle" for i in got["named"]}
        hook = self.box_family_hook
        if hook is not None:
            got2 = hook(self, claimant, row)
            if got2:
                return {int(i): str(h) for i, h in got2.items()}
        return {}

    @staticmethod
    def claimant_of_row(owner: str, reader: str) -> str:
        """The claimant (a `CLAIM_ORDER` name) that files a row with this `owner` and row `reader`: among the claimants that READ at GATHER (not a detector box family) and
        file that owner, the one whose `row_reader` is the row's (the clef and the clef slot, the key claim and the key object file one owner each); else the first. An owner no
        such claimant files is named `?owner`. (Not `claim_order.claimant_of`: that is the SETTLE's identification by family, which calls a page rest "rest_box".)"""
        from . import claim_order as CO
        cands = [c for c in CO.CLAIM_ORDER if c.reader != CO.SETTLE and owner in c.owners]
        if not cands:
            return "?" + owner
        for c in cands:
            if c.row_reader and c.row_reader == reader:
                return c.name
        return cands[0].name

    def absorb(self, log: Any, step: str = "") -> int:
        """File every `Q.CLAIMED_AREA` row of the page the ledger has not seen yet, under the claimant that filed it (`claim_order.claimant_of`), in the order the log
        holds them. A rectangle row that a companion row (`header_ink.after`) REPLACES is skipped: the companion names the strokes. Returns the rows placed."""
        from . import claim_order as CO
        from . import record as R
        from .record import Q, Scope
        new = [r for r in log.rows(Q.CLAIMED_AREA, R.page(self.page), scope=Scope.SELF_AND_DESCENDANTS) if r.id not in self.seen]
        companions = {(c.detail or {}).get("replaces") for c in new if (c.detail or {}).get("page_strokes") and (c.detail or {}).get("replaces")}
        n = 0
        self.steps.append(step)
        for r in new:
            self.seen.add(r.id)
            d = r.detail or {}
            owner = str(d.get("owner") or "")
            if r.id in companions or r.value == "census" or str(d.get("unit") or "").endswith("census"):
                continue                                              # a census row names no ink; a replaced rectangle row's companion names the strokes
            claimant = self.claimant_of_row(owner, str(getattr(r, "reader", "") or ""))
            strokes = self.strokes_of_row(r, claimant)
            self.rows_by_claimant[claimant] = self.rows_by_claimant.get(claimant, 0) + 1
            if not strokes:
                self.unplaced[claimant] = self.unplaced.get(claimant, 0) + 1
                continue
            overlap: List[Any] = []
            if owner in OVERLAP_OWNERS:                # measured here from the strokes, not read back from the companion row's `overlap` (that detail key is still read by nothing)
                from .header_ink import overlap_of as _labelled_ink_of
                real = [i for i in strokes if i < self.n_strokes]
                overlap = _labelled_ink_of(self.pm, real) if real else []
            for i, how in sorted(strokes.items()):
                self.hold(i, claimant, standing=str(d.get("standing") or "READ"), how=how, row=str(r.id), overlap=overlap)
            n += 1
        return n

    # ── asking ──
    def left(self, rect: Sequence[float], see_through: Sequence[str] = ("staff", "barline"), share_with: Sequence[str] = ()) -> Dict[str, Any]:
        """What of the page rectangle `rect` (x0, y0, x1, y1 page px) nobody earlier holds: `{pieces: [ordinals], held: {ordinal: [claimants]}, held_rules, ink,
        given_back, origin, labels}`. A piece held by a claimant NOT named in `share_with` is `held` and left out; one held only by claimants in `share_with` stays
        in (the crossing is both marks'). `see_through` ("staff", "barline"; any other word is refused): non-empty = the structure layer's overlap is given to the
        pieces that stand across or against it (`piece_ink`) and `labels` says how much of the rectangle is labelled line / rule ink (`label_share`); the labels are
        SEEN, never held, never an owner (not split by kind tonight: either word turns both on). Empty = the pieces' carved ink as today. Pure: the ledger is not changed."""
        bad = [w for w in see_through if w not in ("staff", "barline")]
        if bad:
            raise ValueError("left(): see_through names 'staff' and 'barline', not %s" % bad)
        base = piece_ink(self.pm, pieces=None, rect=rect, with_structure=False)
        share = set(share_with)
        free: List[int] = []
        held: Dict[int, List[str]] = {}
        for i in base["pieces"]:
            who = [h.claimant for h in self.holds.get(int(i), ())]
            if who and not set(who) <= share:
                held[int(i)] = who
            else:
                free.append(int(i))
        if free:
            got = piece_ink(self.pm, pieces=free, rect=rect, with_structure=bool(see_through))
        else:
            got = dict(base, ink=np.zeros_like(base["ink"]), given_back=np.zeros_like(base["given_back"]), pieces=[])
        labels = label_share(self.pm, rect) if see_through else None
        rules: Dict[int, List[str]] = {}
        if labels:
            for k in labels.get("barline_rules", {}):
                o = self.rule_ordinal(k)
                if o in self.holds:
                    rules[o] = self.holders(o)
        return dict(pieces=free, held=held, held_rules=rules, ink=got["ink"], given_back=got["given_back"], origin=got["origin"], labels=labels)

    # ── saying ──
    def summary(self) -> Dict[str, Any]:
        """A small, JSON-able account: strokes held per claimant (first holder), strokes held by two or more claimants, rows that named no stroke."""
        first: Dict[str, int] = {}
        multi = 0
        for hs in self.holds.values():
            first[hs[0].claimant] = first.get(hs[0].claimant, 0) + 1
            if len({h.claimant for h in hs}) > 1:
                multi += 1
        return dict(strokes_held=len(self.holds), first_holder=dict(sorted(first.items())), held_by_two_or_more=multi,
                    rows=dict(sorted(self.rows_by_claimant.items())), unplaced_rows=dict(sorted(self.unplaced.items())), steps=list(self.steps))

    def dump(self) -> Dict[str, List[Dict[str, Any]]]:
        """Every hold, by page stroke ordinal (string keys), for a saved report."""
        return {str(i): [h.as_dict() for h in hs] for i, hs in sorted(self.holds.items())}
