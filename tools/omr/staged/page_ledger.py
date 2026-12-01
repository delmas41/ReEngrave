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
         false_heads: frozenset = frozenset(), barline_first: bool = False) -> Tuple[Dict[int, Any], Dict[str, int]]:
    """PURE. `cell_views` = `{cell key: {ordinal: stroke_owner.Ownership}}` (each cell's own settle); `links` = `{cell key: {ordinal: (page id, share[, cover, cut by the cell edge])}}`.
    Returns (`{page id: Ownership}` -- the one settle of the pooled candidates of every LINKED cell stroke, ordinal = the page id --, census).
    A claimant is pooled once per (key, how); candidates are ordered by claim tier, then key, as `own_strokes` lists them."""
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
        cs.sort(key=lambda c: (ti.get(str(c["family"]), 0 if c.get("how") == "area" else 99),
                               0 if (barline_first and str(c["family"]) == "barline" and c.get("how") == "area") else 1, str(c["key"])))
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
