"""ROADMAP 2.687 round 2 (STAGED, GATHER page-wide step after the heads are read; three switches, each default ON) --
THE STEM OF A NOTE, FILED ONCE FROM ITS INK.

Sean, 2026-12-26: *"Put a fable agent on the ink joining now."*  His standing words: *"boxes are only for identifying and the read
must come from the ink itself"* (12-16); *"when joining things or separating things, we use the ink to distinguish or connect, not
the boxes"* (11-18); *"In the simplest and clearest form, I want all ink accounted for and all ink claimed."* (12-24); *"I don't want
anything that's boxed or seen to be lost in the process"* (12-24).

WHAT THIS FILE IS.  `note_ink.py` is the reading (pure: numpy and cv2).  This file is its place in the pipeline:

  MOVE 1 (`OMR_NOTE_STEMS_BY_INK`, GATHER, decides nothing): one row per stem of the page (`Q.NOTE_STEM`, on the page's subject):
    where its ink stands, the heads its ink touches and HOW (touch / hair / rim / end / break), its free end, what hangs there (beam
    to another stem / hook / nothing / cannot tell, with why), the boxes drawn on its own ink.  One row per box it concerns
    (`Q.NOTE_STEM_AT`, on the box's subject): a HEAD box -- the stems that touch it, each with the cell's `Q.STEM` row that is that
    ink, or an abstention where no stem's ink touches it; ANY OTHER box whose own ink is mostly a stem's -- MARKED as that stem's
    ink, never taken (the box keeps its name: [4.2]).  The stem's ink is CLAIMED on the page ledger (`Q.CLAIMED_AREA`, owner `stem`,
    unit `page_ink`, the page strokes that are its ink), at the coarsest kind the reader is sure of: a stem.

  MOVE 2 (`OMR_HEAD_STEM_FROM_THE_NOTE_STEM`, ADJUDICATE; needs move 1's rows): `stem_value.adjudicate_head_stem` answers from the
    head's `Q.NOTE_STEM_AT` row and from nothing else (`head_stem_ruling` here is its rule).  A direct touch FOLLOWS; a hair, a rim,
    an end or a break only NARROWS (one candidate) until a third publisher confirms the cut; two stems are two candidates; no stem's
    ink at the head is an abstention -- never "no stem, so a whole note" ([2.8]).

  MOVE 4 (`OMR_BOX_ON_A_STEM_IS_THE_STEMS`, ADJUDICATE; needs move 1's rows): a box the detector called a rest or a sign whose own
    ink is a note's stem is refused under ONE reason that names the stem (`box_on_stem` here is its rule); the row keeps what the box
    was called and why it went ([4.2]).  Never a sign or a rest with ink of its own beside the stem (a flat's own upright, a quarter
    rest): the share of the box's own ink that is the stem's, and the ink left over, decide it.

WHAT IT RETIRES (with move 2 ON, not consulted): the box join (`geometry.stem_touches_head`), `page_stems` (`_page_stem_join`,
`_page_stem_abstained`), `stem_ink_join` (`_head_stem_by_ink`), `_stem_of_a_second`, and the tie-breaks among box-touching stems
(reach / side / flush / one-per-head).  They stay in the tree until the landing removes them ("no old reader left beside the new one").

SIZES ARE THE PAGE'S OWN (2.616; `note_ink`'s doc).  THE RASTER: the page's original raster, Otsu-thresholded once (`binarise`, the
same reading `far_chord_stem_walk` and `first_ledger_ink` make) -- NOT a second witness of anything those readers saw ([4.7]).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

DERIVED_CHECK = False

ENV = "OMR_NOTE_STEMS_BY_INK"
ENV_JOIN = "OMR_HEAD_STEM_FROM_THE_NOTE_STEM"
ENV_BOX = "OMR_BOX_ON_A_STEM_IS_THE_STEMS"
SOURCE = "note_stems"
OWNER = "stem"
UNIT = "page_ink"
#: A box that is not a head is MARKED as a stem's ink where this share of its own ink (the page less thin level ink, inside the box)
#: is one joined stem's.  Move 4 refuses on a higher bar and on what is left over (`box_on_stem`).
MARK_SHARE_MIN = 0.35
#: Move 4: the box is the stem's where most of its own ink is the stem's ...
BOX_SHARE_MIN = 0.6
#: ... and what is left once the stem's column is taken out is too little to be a sign or a rest of its own (share of the box's ink).
BOX_LEFT_OVER_MAX = 0.35
#: Touches that FOLLOW; every other way a stem meets a head only narrows.
#: ("line", round 5: the stem's own line, cut by one hair of paper, runs on into the head -- `note_ink._join_across_a_hair`, a head no other stem holds.)
FOLLOWS = ("touch", "line")
#: The boxes that say "a sign stands here" (the box only says where to look; what is asked of the ink is below).
SIGN_CLASSES = ("keyFlat", "keySharp", "keyNatural")
#: An upright is filed as standing INSIDE a sign's box where this share of the upright's own ink lies in the box ...
SIGN_LEG_INSIDE_MIN = 0.8
#: ... and it is the LESSER part of the box's ink (a sharp's or a natural's leg beside its other leg and its bars; a flat's back beside its
#: bowl).  A box most of whose ink is the upright is a box drawn on a stem (move 4), not a sign with a leg.  Both shares are measurements on
#: Litolff and Breitkopf ([4.7]); on his nine pages the uprights the rule sets aside sit at 0.92-1.0 and 0.10-0.34.
SIGN_LEG_SHARE_MAX = 0.5
#: Round 6 (`curve_at_the_flag`), in spaces: a curve starts AT a stem where its line begins no farther right of it than this, and at the place a "flag"
#: meets the stem where it runs this near it.
CURVE_START_SP = 1.5
CURVE_ROOT_SP = 0.5
#: ... and the stub a cut curve leaves beside the stem reaches less than this from it: 0.29-0.55 on twelve slurs at a stem (Brahms pages 15, 16, 21), 0.86 and
#: more on the ten real flags a curve also starts at (pages 1, 4, 21).  Breitkopf only: it says "cannot tell", never a value ([4.7]).
CURVE_STUB_SP = 0.7
#: A stem's own line "stops a head short" of a head where it ends this far from the head's rows, in the head's own heights (-1.0 = one whole
#: head lies between); it "ends at" the head where it comes nearer than that.
A_HEAD_SHORT = -0.5
#: The page-wide marks that claim FIRST ([3.4]): an upright all of whose ink one of them claimed is that mark's and no head's stem.  NOT a
#: rest's or a sign's claim: those come from a detector box, and a box drawn on a stem is exactly what move 4 refuses.
CLAIMS_FIRST = ("barline", "bracket", "brace", "clef", "key_signature", "meter", "leading_column")


def _on(env: str) -> bool:
    return os.environ.get(env, "").strip().lower() not in ("0", "false", "no", "off")


def enabled() -> bool:
    """`OMR_NOTE_STEMS_BY_INK` (ROADMAP 2.687 move 1), LANDED ON 2026-12-29 (landing run 19), default ON: only `0/false/no/off` turns it OFF."""
    return _on(ENV)


def join_enabled() -> bool:
    """`OMR_HEAD_STEM_FROM_THE_NOTE_STEM` (ROADMAP 2.687 move 2), LANDED ON 2026-12-29 (landing run 19), default ON: only `0/false/no/off` turns it OFF.  Needs move 1's rows."""
    return _on(ENV_JOIN)


def box_enabled() -> bool:
    """`OMR_BOX_ON_A_STEM_IS_THE_STEMS` (ROADMAP 2.687 move 4), LANDED ON 2026-12-29 (landing run 19), default ON: only `0/false/no/off` turns it OFF.  Needs move 1's rows."""
    return _on(ENV_BOX)


def binarise(raster: Any) -> np.ndarray:
    """the page's ink: Otsu's threshold on the page's own grey raster (True = ink), as `first_ledger_ink.binarise` reads it"""
    import cv2
    from ..annotate.first_ledger_ink import binarise as _b
    g = np.asarray(raster)
    if g.ndim == 3:
        g = cv2.cvtColor(g, cv2.COLOR_RGB2GRAY)
    return _b(g)


# ---------------------------------------------------------------- what the log already holds (boxes only say where to look)

def boxes_from_log(log: Any, page: int) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """(head boxes, every other box) of the page from `Q.GLYPH_BOX`: key, class, category, page-px box, and the box in its cell's own px."""
    from .record import Observation, Q
    heads, boxes = [], []
    for o in log.all_rows():
        if not isinstance(o, Observation) or o.quantity != Q.GLYPH_BOX:
            continue
        s = o.subject
        if getattr(s, "page", None) != page or getattr(s, "glyph", None) is None:
            continue
        d = o.detail or {}
        bb = d.get("bbox_page_px")
        v = o.value
        if not bb or not isinstance(v, (list, tuple)) or len(v) < 5:
            continue
        rec = dict(key=s.to_key(), cls=str(v[0]), cat=d.get("category"), box=[float(x) for x in bb], cell_box=[float(x) for x in v[1:5]], row=o.id)
        (heads if rec["cat"] == "notehead" else boxes).append(rec)
    return heads, boxes


def barlines_from_log(log: Any, page: int) -> List[Tuple[float, float, float]]:
    """(x, y top, y bottom) of every barline the page-wide pass claimed (`Q.CLAIMED_AREA`, owner `barline`)"""
    from . import record as R
    from .record import Q, Scope
    out = []
    for o in log.rows(Q.CLAIMED_AREA, R.page(page), scope=Scope.SELF_AND_DESCENDANTS):
        d, v = o.detail or {}, o.value
        if d.get("owner") == "barline" and isinstance(v, (list, tuple)) and len(v) == 4:
            out.append((float(d.get("barline_x", (float(v[0]) + float(v[2])) / 2.0)), float(v[1]), float(v[3])))
    return out


def page_strokes_from_log(log: Any, page: int) -> List[Tuple[int, str, Tuple[float, float, float, float]]]:
    """(ordinal, kind, page-px box) of the page stroke map's strokes (`Q.PAGE_STROKE`)"""
    from .record import Observation, Q
    out = []
    for o in log.all_rows():
        if not isinstance(o, Observation) or o.quantity != Q.PAGE_STROKE or getattr(o.subject, "page", None) != page:
            continue
        d = o.detail or {}
        bb = d.get("bbox_page_px")
        if bb and "ordinal" in d and len(bb) == 4:
            out.append((int(d["ordinal"]), str(o.value), tuple(float(x) for x in bb)))
    return out


def claimed_page_strokes(log: Any, page: int) -> Dict[int, str]:
    """page stroke ordinal -> the owner that claimed it BEFORE this reader ran (`Q.CLAIMED_AREA` rows naming `page_strokes`).  A later reader
    may mark claimed ink, never take it ([3.4])."""
    from . import record as R
    from .record import Q, Scope
    out: Dict[int, str] = {}
    for o in log.rows(Q.CLAIMED_AREA, R.page(page), scope=Scope.SELF_AND_DESCENDANTS):
        d = o.detail or {}
        if d.get("source") == SOURCE:
            continue
        for k in d.get("page_strokes") or ():
            try:
                out.setdefault(int(k), str(d.get("owner")))
            except (TypeError, ValueError):
                pass
    return out


def page_strokes_of(stroke: Any, page_strokes: Sequence[Tuple[int, str, Tuple[float, float, float, float]]]) -> List[int]:
    """The page map's strokes that ARE this stem's ink: uprights whose middle stands on the stem's own columns over most of their own
    height.  (The ledger counts ink by page stroke; the stem's own ink rows are in its `Q.NOTE_STEM` row.)"""
    out = []
    for o, kind, (x0, y0, x1, y1) in page_strokes:
        if kind != "vertical" or y1 < stroke.y0 or y0 > stroke.y1:
            continue
        ov = min(y1, stroke.y1) - max(y0, stroke.y0)
        if ov < 0.7 * (y1 - y0):
            continue
        a, b = stroke.cols(int((max(y0, stroke.y0) + min(y1, stroke.y1)) / 2.0))
        if a - 2 <= (x0 + x1) / 2.0 <= b + 2 and (x1 - x0) <= 3.0 * max(1.0, b - a + 1.0):
            out.append(int(o))
    return sorted(out)


# ---------------------------------------------------------------- the cell's `Q.STEM` row that IS a page stem

def is_sign_box(cls: Any) -> bool:
    return str(cls).startswith("accidental") or str(cls) in SIGN_CLASSES


def sign_box_holding(pg: Any, sid: int, signs: Sequence[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """The sign's box this upright stands inside, if any: {key, cls, inside: share of the upright's own ink that lies in the box, share:
    the upright's share of the box's ink}.  A MEASUREMENT (GATHER); `head_stem_ruling` is the rule that reads it."""
    s = pg.strokes[sid]
    own = int((pg.labels[int(s.y0):int(s.y1) + 1] == sid + 1).sum())
    best = None
    for b in signs:
        x0, y0, x1, y1 = (int(round(float(v))) for v in b["box"])
        if x1 < s.xc - 2 or x0 > s.xc + 2 or y1 < s.y0 or y0 > s.y1 or not own:
            continue
        win = (slice(max(0, y0), y1 + 1), slice(max(0, x0), x1 + 1))
        mine, ink = int((pg.labels[win] == sid + 1).sum()), int(pg.ink[win].sum())
        if ink and (best is None or mine / float(own) > best["inside"]):
            best = dict(key=b["key"], cls=b["cls"], inside=round(mine / float(own), 2), share=round(mine / float(ink), 2))
    if best is None or best["inside"] < SIGN_LEG_INSIDE_MIN or best["share"] >= SIGN_LEG_SHARE_MAX:
        return None
    return best


def _to_cell(head: Dict[str, Any]) -> Optional[Tuple[float, float, float]]:
    """(cell px per page px, cell origin x, cell origin y) from one box filed in both frames"""
    X0, Y0, X1, Y1 = head["box"]
    x, y, w, h = head["cell_box"]
    if X1 <= X0 or Y1 <= Y0 or w <= 0 or h <= 0:
        return None
    up = (w / (X1 - X0) + h / (Y1 - Y0)) / 2.0
    return up, X0 - x / up, Y0 - y / up


def cell_stem_rows(log: Any, head: Dict[str, Any], stroke: Any) -> Tuple[Optional[str], List[str], Optional[List[float]]]:
    """(the canonical row id, every row id, the canonical row's box in cell px) of the `Q.STEM` rows of the head's cell that are this
    stroke: a row whose centre line stands on the stroke's and that shares half the shorter one's rows; canonical = the tallest, the
    lowest id on a tie (`adjudicate_head_stem`'s own rule, so two heads of a chord carry the same string)."""
    from . import record as R
    from .record import Q
    t = _to_cell(head)
    if t is None:
        return None, [], None
    up, ox, oy = t
    g = R.Subject.from_key(head["key"])
    csub = R.cell(g.page, g.system, g.staff, g.cell)
    got = []
    xa = np.asarray(stroke.xa, float)
    xb = np.asarray(stroke.xb, float)
    sxc, sw = float(np.median((xa + xb) / 2.0)), float(np.median(xb - xa + 1.0))
    for r in log.rows(Q.STEM, csub):
        v = r.value
        if not isinstance(v, (list, tuple)) or len(v) < 4:
            continue
        ax, ay, aw, ah = (float(x) for x in v[:4])
        px0, py0, px1, py1 = ox + ax / up, oy + ay / up, ox + (ax + aw) / up, oy + (ay + ah) / up
        ov = min(py1, stroke.y1) - max(py0, stroke.y0)
        if abs((px0 + px1) / 2.0 - sxc) <= max(3.0, sw) and ov >= 0.5 * min(py1 - py0, stroke.y1 - stroke.y0):
            got.append((-ah, r.id, [ax, ay, aw, ah]))
    if not got:
        return None, [], None
    got.sort(key=lambda t_: (t_[0], t_[1]))
    return got[0][1], sorted(t_[1] for t_ in got), got[0][2]


def _view_row(log: Any, head: Dict[str, Any], stroke: Any, cells_by_key: Optional[Dict[Tuple[int, int, int, int], Any]]) -> Optional[Tuple[str, List[float]]]:
    """A stem the cell's own reader has no row for is filed as a view of the page stem in the head's cell (reader NOTE_STEM_INK, cell px,
    not clipped to the cell): its name there, so the heads of one chord carry one stem.  Only with move 2 ON."""
    from . import record as R
    from .record import Q, READERS
    from . import gather as G
    t = _to_cell(head)
    if t is None:
        return None
    up, ox, oy = t
    g = R.Subject.from_key(head["key"])
    csub = R.cell(g.page, g.system, g.staff, g.cell)
    xa = np.asarray(stroke.xa, float)
    xb = np.asarray(stroke.xb, float)
    x0, x1 = float(xa[xa >= 0].min()), float(xb.max()) + 1.0
    box = [(x0 - ox) * up, (stroke.y0 - oy) * up, (x1 - x0) * up, (stroke.y1 + 1 - stroke.y0) * up]
    frame = G.frame_cell(g.cell)
    row = log.observe(csub, Q.STEM, box, reader=READERS.NOTE_STEM_INK, frame=frame, image="page_ink")
    _count_the_views_flags(log, csub, frame, cells_by_key.get((g.page, g.system, g.staff, g.cell)) if cells_by_key else None, row.id, box)
    # ROUND 4 (one reader per stem): the view is the page stem's NAME in the cell and nothing more -- no tip rows, no beam rows of its own (round 3
    # filed both, and the cell's box readers read the stem a second time from them: Litolff page 7 Oboe bar 241, page 8 Violin II bar 266).
    # What hangs at the stem's end is the page's reading (`tip_count`).
    return row.id, box


def _count_the_views_flags(log: Any, csub: Any, frame: str, cell: Any, row_id: str, box: Sequence[float]) -> None:
    """ROADMAP 2.687 with 2.714: a stem only the page's reader named still has its flags counted by the one flag counter (`flag_strokes`), at both ends,
    as every other stem row does. Nothing with `OMR_FLAGS_COUNTED_FROM_THEIR_OWN_INK` off, or where the cell's raster is not held (a replay)."""
    from . import flag_strokes as FS
    if not FS.enabled() or cell is None or getattr(cell, "image_no_staff", None) is None:
        return
    from . import gather as G
    grid = G._cell_grid(cell)
    if grid is None:
        return
    space = grid[1] * 2.0
    slashes = G.stem_slashes(cell.image_no_staff == 0, tuple(box), space, 0.0, [], [])
    G._observe_flag_strokes(log, csub, frame, cell, row_id, tuple(box), space, [s for s in slashes if not s.get("reason")])


# ---------------------------------------------------------------- the reading, and the rows

def read_page(ink: np.ndarray, staves: Dict[Tuple[int, int], Sequence[float]], barlines: Sequence[Tuple[float, float, float]],
              heads: Sequence[Dict[str, Any]], boxes: Sequence[Dict[str, Any]]) -> Tuple[Any, Dict[str, Any]]:
    """`note_ink` on one page: (the page's uprights, the assembled notes).  `staves`: (system, staff) -> its five line rows."""
    from . import note_ink as NI
    st = []
    for _k, ys in sorted(staves.items()):
        ys = [float(v) for v in ys]
        if len(ys) >= 2:
            st.append(NI.Staff(lines=tuple(ys), space=(ys[-1] - ys[0]) / float(len(ys) - 1), x0=0.0, x1=1e9))
    pg = NI.prepare(ink, st, barlines)
    return pg, NI.assemble(pg, heads, boxes)


def _tip_short(tip: Dict[str, Any]) -> Dict[str, Any]:
    out = {k: tip[k] for k in ("kind", "why", "levels", "full", "hooks", "line_runs_on", "ragged_px", "curve", "slash", "run_together") if k in tip}
    bands = []
    for side in ("left", "right"):
        for b in tip.get(side, ()):
            bands.append({"side": side, "rows": b["rows"], "kind": b["kind"], "thick_sp": b["thick_sp"], "run_sp": b["run_sp"], "met": b["met"],
                          **({"counted": True} if b.get("counted") else {}), **({"hook_why": b["hook"].get("why")} if b.get("hook") else {})})
    if bands:
        out["bands"] = bands
    return out


def arc_runs_from_log(log: Any, page: int) -> List[Tuple[int, List[Tuple[float, float]]]]:
    """[(ordinal, the traced line's points in page px)] of the curves the page-wide pass read from their OWN ink (`Q.PAGE_ARC` value `run`).  Never
    a curve seeded by a detector's box, nor a box no run witnesses."""
    from . import record as R
    from .record import Q
    out = []
    for o in log.rows(Q.PAGE_ARC, R.page(page)):
        pts = (o.detail or {}).get("points") or ()
        if o.value == "run" and len(pts) >= 2:
            out.append((int((o.detail or {}).get("ordinal", -1)), [(float(x), float(y)) for x, y in pts]))
    return out


def curve_at_the_flag(pg: Any, note: Any, arcs: Sequence[Tuple[int, List[Tuple[float, float]]]]) -> Optional[Dict[str, Any]]:
    """ROUND 6 -- A FLAG STAYS BY ITS STEM; A CURVE THAT STARTS AT THE STEM AND RUNS ON PAST WHERE ANY FLAG REACHES IS A SLUR OR A TIE.

    Brahms page 15, Cello bar 286 (his dotted quarter): the slur starts against the stem just under its tip, a staff line cuts it there, and the bit left
    beside the stem was read as a flag, so the note was written a dotted eighth.  The page-wide pass had read that curve before the stems, from its
    own ink, 29 spaces wide ([3.4]: a later reader may mark claimed ink, never take it).
    The curve: its traced line starts at this stem (within a space and a half to the right of it), there where the "flag" meets the stem (within half a
    space of its root), and runs on farther from the stem than a flag's window; and what stands beside the stem is only a stub of it.  Returns {arc, starts_sp, runs_sp} or None; the caller says "cannot tell", never "no flag".
    NEVER a curve that only passes by (it starts left of the stem); never one that ends within a flag's reach (the flag itself traced as a curve);
    never one that starts at the other end of the stem, over the note's own head (Brahms page 19, four real flags with a slur over the head); never
    where the ink beside the stem stands out from it as a flag does, though a curve starts there too (Brahms page 1, five real flags)."""
    from . import note_ink as NI
    if note.tip.get("kind") != "flag":
        return None
    hooks = [b for b in note.tip.get("right", ()) if b.get("kind") == "hook" and (b.get("hook") or {}).get("ok")]
    s = pg.strokes[note.stroke]
    y_end = s.y0 if note.free == "top" else s.y1
    sp, edge = pg.space_at(s.xc, y_end), float(s.cols(y_end)[1])
    for ordinal, pts in arcs:
        first = min(pts)
        if not (float(s.xc) - 0.5 * sp <= first[0] <= edge + CURVE_START_SP * sp) or max(pts)[0] - edge < NI.HOOK_WINDOW_WIDE_SP * sp:
            continue
        near = [y for x, y in pts if x <= edge + CURVE_START_SP * sp]
        for b in hooks:
            off = float(b["hook"].get("root_from_end_sp") or 0.0) * sp
            root = y_end + off if note.free == "top" else y_end - off
            if float(b["hook"].get("wide_sp") or 0.0) < CURVE_STUB_SP and any(abs(y - root) <= CURVE_ROOT_SP * sp for y in near):
                return dict(arc=ordinal, starts_sp=round((first[0] - edge) / sp, 2), runs_sp=round((max(pts)[0] - edge) / sp, 1))
    return None


def slashes_from_log(log: Any, page: int) -> List[Dict[str, Any]]:
    """The tremolo slashes the page-wide pass claimed before the stems, each by its own centre line and the stem it crosses."""
    from . import record as R
    from .record import Q
    return [dict(id=o.id, line=[float(v) for v in o.detail["centreline"]]) for o in log.rows(Q.CLAIMED_AREA, R.page(page))
            if (o.detail or {}).get("owner") == "tremolo" and len((o.detail or {}).get("centreline") or ()) == 4]


def slash_at_the_flag(pg: Any, note: Any, slashes: Sequence[Dict[str, Any]]) -> Optional[str]:
    """ROUND 6 -- A TREMOLO SLASH CROSSES THE STEM; A FLAG HANGS FROM ONE SIDE OF IT.  THE SLASH'S INK IS THE SLASH'S.

    Brahms page 15, Violin bar 303, a dotted quarter with two slashes: the upper slash stands just under the stem's tip, and its right half was read as a
    flag.  The page-wide pass had claimed that slash before the stems ([3.4]: a later reader may mark claimed ink, never take it).  Where a claimed
    slash's own centre line crosses THIS stem on the rows of the "flag", the id of the claim is returned and the caller says "cannot tell".
    NEVER a slash lower on the stem than the flag's rows (a flagged note with a tremolo keeps its flag); never a slash on another stem."""
    if note.tip.get("kind") != "flag":
        return None
    s = pg.strokes[note.stroke]
    hooks = [b for b in note.tip.get("right", ()) if b.get("kind") == "hook" and (b.get("hook") or {}).get("ok")]
    for c in slashes:
        x0, y0, x1, y1 = c["line"]
        for b in hooks:
            edge = float(s.cols(int(b["rows"][0]))[1])
            if x0 < float(s.xc) and edge < x1 and b["rows"][0] <= y0 + (y1 - y0) * (edge - x0) / (x1 - x0) <= b["rows"][1]:
                return c["id"]
    return None


def file_page(log: Any, page: int, raster: Any, staves: Dict[Tuple[int, int], Sequence[float]], *, cells: Optional[Sequence[Any]] = None,
              local: Optional[Dict[int, Tuple[int, int]]] = None, progress: bool = False, ink: Optional[np.ndarray] = None) -> Dict[str, Any]:
    """Read the page's stems from its ink and file them (module doc, move 1).  Used by the GATHER hook and, on a log rebuilt from a
    saved gather, by a replay; `cells` / `local` (the live gather's) only add the tip readings to a stem view; `ink` is the page's ink
    already thresholded (a test's crop set in an empty page), in place of `raster`."""
    from . import record as R
    from .record import Q, READERS, ABSTAIN
    from .gather import FRAME_PAGE
    from . import note_ink as NI
    if raster is None and ink is None:
        return {}
    heads, boxes = boxes_from_log(log, page)
    pg, res = read_page(binarise(raster) if ink is None else ink, staves, barlines_from_log(log, page), heads, boxes)
    psub = R.page(page)
    head_of = {h["key"]: h for h in heads}
    box_of = {b["key"]: b for b in boxes}
    pstrokes = page_strokes_from_log(log, page)
    earlier = claimed_page_strokes(log, page)
    cells_by_key: Dict[Tuple[int, int, int, int], Any] = {}
    for c in cells or ():
        key = (local or {}).get(c.staff_index)
        if key is not None:
            cells_by_key[(c.page_index, key[0], key[1], c.measure_index)] = c
    notes = {n.stroke: n for n in res["notes"]}
    arcs = arc_runs_from_log(log, page)
    slashes = slashes_from_log(log, page)
    curves = slashed = 0
    for n in notes.values():
        curve = curve_at_the_flag(pg, n, arcs)
        if curve is not None:
            n.tip = dict(n.tip, kind="cannot_tell", why="a_curve_starts_at_the_stem", curve=curve)
            curves += 1
        slash = slash_at_the_flag(pg, n, slashes)
        if slash is not None:
            n.tip = dict(n.tip, kind="cannot_tell", why="a_slash_crosses_the_stem", slash=slash)
            slashed += 1
    signs = [b for b in boxes if is_sign_box(b["cls"])]
    marked: Dict[int, List[Dict[str, Any]]] = {}
    for k, b in res["boxes"].items():
        if b.get("stroke") is not None and (b.get("stem_share") or 0.0) >= MARK_SHARE_MIN and b["stroke"] in notes:
            marked.setdefault(int(b["stroke"]), []).append(dict(key=k, cls=box_of[k]["cls"], share=b["stem_share"], left_over_share=b.get("left_over_share"),
                                                                 stem_rows_share=b.get("stem_rows_share")))
    summary = dict(stems=0, heads_joined=0, heads_no_stem=0, heads_two_stems=0, boxes_marked=0, claims=0, claim_strokes=0, views=0, crowded=len(res["crowded"]),
                   not_stems=len(res["not_stems"]), by={}, **({"flags_on_a_curve": curves} if curves else {}), **({"flags_on_a_slash": slashed} if slashed else {}))
    per_head: Dict[str, List[Dict[str, Any]]] = {}
    views: Dict[Tuple[str, int], Tuple[str, List[float]]] = {}
    for sid, n in sorted(notes.items()):
        s = pg.strokes[sid]
        xa = np.asarray(s.xa)
        box = [int(xa[xa >= 0].min()), int(s.y0), int(np.asarray(s.xb).max()) + 1, int(s.y1) + 1]
        on_ink = page_strokes_of(s, pstrokes)
        named = [o for o in on_ink if earlier.get(o, OWNER) == OWNER]              # claimed: its own page strokes nobody claimed first
        held = {str(o): earlier[o] for o in on_ink if earlier.get(o, OWNER) != OWNER}   # marked, never taken: an earlier claimant's
        # an upright ALL of whose ink an earlier page-wide mark claimed (a clef's, a meter digit's, a bracket's) is that mark's ([3.4])
        wholly = sorted(set(held.values())) if held and not named else []
        in_sign = sign_box_holding(pg, sid, signs)
        hs = []
        for h in n.heads:
            hd = head_of[h["key"]]
            rep, rows, cbox = cell_stem_rows(log, hd, s)
            if rep is None and join_enabled():
                g = R.Subject.from_key(h["key"])
                ck = (R.cell(g.page, g.system, g.staff, g.cell).to_key(), sid)
                if ck not in views:
                    v = _view_row(log, hd, s, cells_by_key)
                    if v is not None:
                        views[ck] = v
                        summary["views"] += 1
                if ck in views:
                    rep, rows, cbox = views[ck][0], [views[ck][0]], views[ck][1]
            up_, down_ = h["past_up"], h["past_down"]
            # how far the stem's OWN LINE runs into the head's rows, in the head's heights: 1.0 = along the whole head, 0 = it ends at the
            # head's edge, -1.0 = it ends one whole head away (the head meets it through another head's ink)
            ha, hb_ = hd["box"][1], hd["box"][3]
            reach = (min(float(hb_), float(s.y1)) - max(float(ha), float(s.y0))) / float(max(1.0, hb_ - ha))
            # ROUND 5: the OTHER heads this stem's ink touches on this staff (the same head boxed twice is one head), each with its rows and how the
            # inks meet -- what `head_stem_ruling` asks to tell two voices in one column from one chord (page fact, Sean 2026-11-14)
            stem_heads = [dict(key=o["key"], rows=[int(o["box"][1]), int(o["box"][3])], by=o["by"]) for o in n.heads
                          if o["key"] != h["key"] and NI._iou(o["box"], h["box"]) < NI.SAME_HEAD_IOU and NI._staff_of(o["key"]) == NI._staff_of(h["key"])]
            j = dict(stem=int(sid), side=h["side"], by=h["by"], rows=int(h["rows"]), cell_stem=rep, cell_stem_rows=rows, cell_stem_box=None if cbox is None else [round(float(v), 2) for v in cbox],
                     past_up=round(float(up_), 1), past_down=round(float(down_), 1), free=n.free, claimed_first_by=wholly, reach=round(reach, 2),
                     head_cls=hd.get("cls"), head_rows=[int(ha), int(hb_)], stem_heads=stem_heads, line_rows=[int(s.y0), int(s.y1)], space_px=round(float(pg.space_at(s.xc, (ha + hb_) / 2.0)), 2),
                     **({"in_sign_box": in_sign} if in_sign else {}))
            per_head.setdefault(h["key"], []).append(j)
            hs.append(dict(key=h["key"], side=h["side"], by=h["by"], rows=int(h["rows"]), rows_px=[int(ha), int(hb_)]))
            summary["by"][h["by"]] = summary["by"].get(h["by"], 0) + 1
        log.observe(psub, Q.NOTE_STEM, int(sid), reader=READERS.NOTE_STEM_INK, frame=FRAME_PAGE, stem_box=box, x=round(float(s.xc), 1), thick=round(float(s.thick), 2),
                    through=list(s.through), free=n.free, convention_ok=n.convention_ok, heads=hs, tip=_tip_short(n.tip), boxes=marked.get(sid, []), page_strokes=on_ink, held_by_earlier=held,
                    **({"in_sign_box": in_sign} if in_sign else {}),
                    line_thick=round(float(pg.line_thick), 2), stem_thick=round(float(pg.stem_thick), 2), beam_thick=pg.beam_thick)
        summary["stems"] += 1
        # ROUND 4 change 4: THE STEM CLAIMS ITS OWN ROWS ONLY -- the page strokes that are its ink, and of them only the pixels inside the stem's
        # own column (`within`, page px [x0, y0, x1, y1], x1/y1 exclusive).  A page stroke that runs on from the stem into a flag or a beam (one
        # piece of ink) keeps the flag's or the beam's ink for that mark: round 3 claimed the whole stroke, and "claimed twice" rose (Brahms page 1,
        # 48,905 px of flag ink).
        log.observe(psub, Q.CLAIMED_AREA, int(sid), reader=READERS.NOTE_STEM_INK, frame=FRAME_PAGE, owner=OWNER, unit=UNIT, standing="READ", source=SOURCE,
                    how="ink_touches_a_head", page_strokes=named, held_by_earlier=held, heads=[h["key"] for h in hs], stem_box=box, within=_own_column(s, n.tip, n.free))
        summary["claims"] += 1
        summary["claim_strokes"] += len(named)
        summary["claim_strokes_held_by_earlier"] = summary.get("claim_strokes_held_by_earlier", 0) + len(held)
        hb = summary.setdefault("held_by", {})
        for w in held.values():
            hb[w] = hb.get(w, 0) + 1
    for h in heads:
        sub = R.Subject.from_key(h["key"])
        js = per_head.get(h["key"])
        crowd = res["crowded"].get(h["key"])
        extra = {"crowded": crowd} if crowd else {}
        if h["key"] in res.get("on_a_beam", {}):
            extra["on_a_beam"] = res["on_a_beam"][h["key"]]          # round 5: the box stands on a beam at a stem's end -- the beam's ink, kept with its name
            summary["boxes_on_a_beam"] = summary.get("boxes_on_a_beam", 0) + 1
        if h["key"] in res.get("on_a_flag", {}):
            extra["on_a_flag"] = res["on_a_flag"][h["key"]]          # round 5: the box stands on the flag at a stem's end
            summary["boxes_on_a_flag"] = summary.get("boxes_on_a_flag", 0) + 1
        if h["key"] in res.get("on_a_blot", {}):
            extra["on_a_blot"] = res["on_a_blot"][h["key"]]          # round 7: the stem runs into a mass deeper than a head there and never comes out
            summary["boxes_on_a_blot"] = summary.get("boxes_on_a_blot", 0) + 1
        if h["key"] in res.get("no_head", {}):
            extra["no_head"] = res["no_head"][h["key"]]              # round 5: beside another head of the stem, less than half a head of ink
            summary["boxes_with_no_head"] = summary.get("boxes_with_no_head", 0) + 1
        if not js:
            log.abstain(sub, Q.NOTE_STEM_AT, reader=READERS.NOTE_STEM_INK, frame=FRAME_PAGE, reason=ABSTAIN.NO_STEM_INK_AT_THE_HEAD, role="head", **extra)
            summary["heads_no_stem"] += 1
            continue
        log.observe(sub, Q.NOTE_STEM_AT, [j["stem"] for j in js], reader=READERS.NOTE_STEM_INK, frame=FRAME_PAGE, role="head", joins=js, **extra)
        summary["heads_joined"] += 1
        summary["heads_two_stems"] += int(len(js) > 1)
    for sid, ms in sorted(marked.items()):
        for m in ms:
            log.observe(R.Subject.from_key(m["key"]), Q.NOTE_STEM_AT, [int(sid)], reader=READERS.NOTE_STEM_INK, frame=FRAME_PAGE, role="ink_of_a_stem", cls=m["cls"], share=m["share"],
                        left_over_share=m["left_over_share"], stem_rows_share=m["stem_rows_share"], heads=[h["key"] for h in notes[sid].heads],
                        stem_box=[int(pg.strokes[sid].y0), int(pg.strokes[sid].y1)])
            summary["boxes_marked"] += 1
    if progress:
        print("  gather note stems (2.687) p%d: %s" % (page, summary), flush=True)
    return summary


def gather_note_stems(log: Any, pws: Any, cells: Sequence[Any], local: Dict[int, Tuple[int, int]], *, progress: bool = False) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.687 move 1 (switch `OMR_NOTE_STEMS_BY_INK`, default ON), STAGED GATHER: AFTER the page-wide pass (the heads are read and
    claimed; [3.4]) -- every stem of the page filed once from its ink (`file_page`).  Decides nothing."""
    if not enabled():
        return None
    page = int(getattr(pws.page, "page_index", 0))
    staves = {local[st.staff_index]: [float(v) for v in st.line_ys] for st in pws.staves if st.staff_index in local}
    return file_page(log, page, getattr(pws.page, "rgb", None), staves, cells=cells, local=local, progress=progress)


# ---------------------------------------------------------------- the rules ADJUDICATE asks (pure)

def head_stem_ruling(row: Optional[Dict[str, Any]], abstained: bool) -> Dict[str, Any]:
    """MOVE 2's rule.  `row`: the head's `Q.NOTE_STEM_AT` detail (None where GATHER filed none); `abstained`: GATHER found no stem's ink
    at the head.  Returns {outcome: decided | narrowed | abstained, reason, stems: [join, ...]} -- a join names the cell's `Q.STEM` row.

    The stem of a head is the stem whose INK touches the head's ink.  Never a stem the head does not touch; never one chosen between two
    by a box's edge, reach or side; never "no stem" turned into a value."""
    if row is None and not abstained:
        return dict(outcome="abstained", reason="no_note_stem_row", stems=[])
    if abstained or not (row or {}).get("joins"):
        return dict(outcome="abstained", reason="no_stem_ink_touches_the_head", stems=[])
    theirs = [j for j in row["joins"] if set(j.get("claimed_first_by") or ()) & set(CLAIMS_FIRST)]
    joins = [j for j in row["joins"] if j not in theirs]
    if not joins:
        return dict(outcome="abstained", reason="no_stem_ink_touches_the_head", stems=[], claimed_first=theirs)
    # OF TWO UPRIGHTS AT ONE HEAD, THE ONE A SIGN OR A REST CLAIMED FIRST IS THAT MARK'S (a natural's leg against the head, the tail of an
    # eighth rest) -- only where another upright at the head is nobody's: a real stem with a sign box or a rest box drawn on it is the
    # head's only upright and stays its stem (move 4 says whose the box is).
    free_ = [j for j in joins if not j.get("claimed_first_by")]
    if free_ and len(free_) < len(joins):
        theirs += [j for j in joins if j.get("claimed_first_by")]
        joins = free_
    aside: List[Dict[str, Any]] = []
    # THE LEG OF A SIGN IS NOT A STEM.  A sharp and a natural stand on two upright legs and a flat on its back; before a note the nearer
    # one meets the head.  An upright that stands inside a sign's box as the lesser part of that box's ink is the sign's -- only where the
    # head touches another upright that stands in no sign's box.  NEVER the head's only upright: a real stem with a sign's box drawn on it
    # stays the head's stem (move 4 says whose that box is).  (Brahms page 1 Clarinet bar 8: a sharp's leg read as a second voice's stem
    # down made one right head "two voices" and the bar was written nine notes too many.)
    legs = [j for j in joins if j.get("in_sign_box")]
    if legs and len(legs) < len(joins):
        aside += [dict(note_stem=j.get("stem"), why="a_leg_of_the_sign_before_the_head", sign=j["in_sign_box"].get("key"), free=j.get("free")) for j in legs]
        joins = [j for j in joins if not j.get("in_sign_box")]
    more = {"set_aside": aside} if aside else {}
    if any(j.get("cell_stem") is None for j in joins):
        return dict(outcome="abstained", reason="note_stem_has_no_cell_row", stems=joins, **more)
    if len(joins) == 1:
        j = joins[0]
        if aside:
            # ROUND 3, THE MANAGER'S RULING ON THE CUT-OFFS ([4.7]): the sign's leg is set aside on two publishers' measurements and one
            # place on Novello; until a third publisher confirms the cut it may only NARROW -- the head keeps its other upright as its one
            # candidate, never decided by the setting-aside.
            return dict(outcome="narrowed", reason="stem_beside_a_sign_leg_set_aside", stems=joins, **more)
        if j["by"] in FOLLOWS or (j["by"] == "end" and _hollow(j)):
            return dict(outcome="decided", reason="stem_ink_touches_the_head", stems=joins, **more)
        return dict(outcome="narrowed", reason="stem_meets_the_head_by_a_weaker_sign", stems=joins, **more)
    if len(joins) == 2:
        ways = []
        for j in joins:
            up, down = j["past_up"] > j["past_down"], j["past_down"] > j["past_up"]
            ways.append("up" if (up and j["side"] == "left") else "down" if (down and j["side"] == "right") else None)
        # ONE HEAD WITH A STEM UP AND A STEM DOWN IS TWO VOICES (page fact, Sean 2026-10-10: "When one note has stems going up and down it is
        # always 2 voices") -- both stems leave THIS head: each stem's own line runs into this head's rows.  Round 3: where one of them ends a
        # head short of it (another head lies between: two voices a third apart whose heads' ink runs together, Brahms page 1 Bassoon bar
        # 12, Clarinet bar 8) the head is NOT read as a unison, never written in both voices; round 5: `_voice_of_a_column` gives it the
        # stem whose own line stops at it, and only where that cannot be told does it stay narrowed over the two stems.
        both_leave = all(j.get("reach") is None or j["reach"] > A_HEAD_SHORT for j in joins)
        if sorted(w or "" for w in ways) == ["down", "up"]:
            mine = _voice_of_a_column(joins, ways)
            if mine is not None:
                return dict(outcome="decided", reason=mine[1], stems=[mine[0]], other_voice=[j for j in joins if j is not mine[0]], **more)
        if sorted(w or "" for w in ways) == ["down", "up"] and all(j["by"] in FOLLOWS for j in joins) and both_leave:
            return dict(outcome="narrowed", reason="unison_two_voices", stems=joins, voices={j["cell_stem"]: w for j, w in zip(joins, ways)}, **more)
    return dict(outcome="narrowed", reason="two_stems_touch_the_head", stems=joins, **more)


#: Round 5: the two reasons a head of two voices in one column is DECIDED on its own voice's stem (`_voice_of_a_column`).
UPPER_VOICE = "the_upper_head_of_two_voices_takes_the_up_stem"
LOWER_VOICE = "the_lower_head_of_two_voices_takes_the_down_stem"


#: two heads a third apart stand one space apart (their middles); nine pages: 1.0-1.2 spaces for two heads, 0.4-0.8 for one head boxed twice
A_THIRD_SP = 0.9


def _voice_of_a_column(joins: Sequence[Dict[str, Any]], ways: Sequence[Optional[str]]) -> Optional[Tuple[Dict[str, Any], str]]:
    """ROUND 5 -- TWO VOICES IN ONE COLUMN: THE UPPER HEAD TAKES THE UP STEM, THE LOWER HEAD THE DOWN STEM (page fact, Sean 2026-11-14:
    *"Always when it is 2 voices"*; scope general).  Brahms page 0 (his stem-finder tile 10, 2026-10-11: *"Tile 10 has 2 notes a 3rd apart - 2
    voices. The top one has a stem going up and the bottom has a stem going down"*): the two heads' ink runs together, so the down stem, whose
    own line leaves the LOWER head, reaches the upper head too -- through the lower head's ink.  Read on the ink: of the two stems at this head,
    one leaves it the way its side gives (up, the head on its left) and touches no other head of the column on the far side of this one; the
    other goes the other way and touches ANOTHER head of this staff beyond this one, and its own line does not run into this head's rows (it
    meets this head only through that other head's ink).  Then this head is the upper (or lower) head of two voices and takes its own way's stem.  Where the two inks run together so far that each stem reaches both heads, the
    stems' own lines tell (below).

    NEVER: one head with both stems' own lines leaving it (a unison, two voices on ONE head -- `unison_two_voices`); one stem at both heads (a chord); a stem taken that meets the head by a weaker sign than a touch; a row
    filed before round 5 (no `stem_heads`: silent).  Returns (the join this head takes, the reason) or None."""
    if any(j.get("stem_heads") is None or j.get("head_rows") is None for j in joins):
        return None
    me = joins[0]["head_rows"]
    mid = (float(me[0]) + float(me[1])) / 2.0

    def beyond(j: Dict[str, Any], below: bool) -> bool:
        return any(((float(o["rows"][0]) + float(o["rows"][1])) / 2.0 > mid) == below for o in j["stem_heads"])

    up = next(j for j, w in zip(joins, ways) if w == "up")
    down = next(j for j, w in zip(joins, ways) if w == "down")
    if up["by"] in FOLLOWS and down["by"] in FOLLOWS and up.get("line_rows") and down.get("line_rows") and up.get("space_px"):
        # THE TWO HEADS' INK RUNS TOGETHER, SO EACH STEM REACHES BOTH -- but there are two uprights, and each one's own line stops at its own head: the
        # up stem's in the upper half of the upper head, the down stem's starts in the lower half of the lower head (Brahms page 1 Horn bar 8, B4 up
        # over G4 down; Bassoon bar 12, his E-flat 3 up over C3 down).  A chord has ONE upright, running past its heads.  NEVER where the two lines
        # pass each other (one head boxed twice, a unison: every Litolff case of the dry run), nor heads less than about a third apart, nor a
        # column of three.
        both = [o for o in up["stem_heads"] if any(o["key"] == q["key"] for q in down["stem_heads"])]
        if len(both) == 1 and len(up["stem_heads"]) == len(down["stem_heads"]) == 1:
            other = (float(both[0]["rows"][0]) + float(both[0]["rows"][1])) / 2.0
            if abs(other - mid) >= A_THIRD_SP * float(up["space_px"]) and up["line_rows"][1] <= min(mid, other) and down["line_rows"][0] >= max(mid, other):
                return (up, UPPER_VOICE) if mid < other else (down, LOWER_VOICE)
    if up["by"] in FOLLOWS and beyond(down, True) and not beyond(up, True) and (down.get("reach") is not None and down["reach"] <= 0):
        return up, UPPER_VOICE
    if down["by"] in FOLLOWS and beyond(up, False) and not beyond(down, False) and (up.get("reach") is not None and up["reach"] <= 0):
        return down, LOWER_VOICE
    return None


def _own_column(s: Any, tip: Optional[Dict[str, Any]] = None, free: Optional[str] = None) -> List[int]:
    """ROUND 4 change 4: the stem's OWN column, page px [x0, y0, x1, y1] (x1/y1 exclusive): its line's usual left and right edges (the median over
    its rows, so the rows where a flag or a beam leaves the stem do not widen it), from the heads to where the first band hangs at its free end.
    The rows where a flag or a beam leaves the stem are that mark's ink as much as the stem's: the stem does not claim them (a later reader marks
    or takes them; never two claims on one stroke of ink)."""
    xa = np.asarray(s.xa, float)
    xb = np.asarray(s.xb, float)
    ok = xa >= 0
    if not ok.any():
        return [0, int(s.y0), 0, int(s.y1) + 1]
    y0, y1 = int(s.y0), int(s.y1) + 1
    bands = [b for side in ("left", "right") for b in ((tip or {}).get(side) or ()) if isinstance(b.get("rows"), (list, tuple))]
    if bands and free == "top":
        y0 = max(y0, min(y1, max(int(b["rows"][1]) + 1 for b in bands)))
    elif bands and free == "bottom":
        y1 = min(y1, max(y0, min(int(b["rows"][0]) for b in bands)))
    return [int(np.floor(np.median(xa[ok]))), y0, int(np.ceil(np.median(xb[ok]))) + 1, y1]


TWO_IN_LINE = "two_stems_in_one_line"


def stem_name_of(stem: Optional[str], direction_reason: Optional[str], way: Optional[str]) -> Optional[str]:
    """The stem a head stands on, as the chord groupings compare it. Two heads on one upright that is TWO stems in a line (the left, higher head's up
    and the right, lower head's down) stand on two stems, so they are two voices and never the second of one chord -- in a chord's second the higher
    head is on the RIGHT (Sean's words in `rhythm._join_ink_seconds`). NEVER any other head: its stem's name is the row's own."""
    if stem and direction_reason == TWO_IN_LINE and way in ("up", "down"):
        return "%s:%s" % (stem, way)
    return stem


def way_beside_a_sign_leg(got: Dict[str, Any]) -> Optional[str]:
    """ROUND 6: the way ("up" / "down") of a head whose stem is only NARROWED because a sign's leg beside it was set aside (`head_stem_ruling`), where
    the way FOLLOWS whichever of the two uprights is the stem: every upright at the head, the leg too, leaves it the same way.  Brahms page 25,
    Clarinet bar 473: the sharp's leg and the stem of the C# octave both run down, and the wedge over it lost its owner for want of a direction.
    NEVER where they leave it different ways, or either has no one free end: then which of them is the stem matters, and the page has not said."""
    if got.get("reason") != "stem_beside_a_sign_leg_set_aside" or len(got.get("stems") or ()) != 1 or not got.get("set_aside"):
        return None
    ways = {got["stems"][0].get("free")} | {a.get("free") for a in got["set_aside"]}
    return {"top": "up", "bottom": "down"}.get(next(iter(ways))) if len(ways) == 1 else None


def way_of_two_stems_in_line(page_heads: Sequence[Dict[str, Any]], key: str) -> Optional[str]:
    """ROUND 5 -- ONE UPRIGHT FREE AT BOTH ENDS, A HEAD ON ITS LEFT AND A HEAD ON ITS RIGHT, IS TWO VOICES' STEMS IN ONE LINE: the left head's stem goes
    up, the right head's goes down (page facts: stem up stands right of its head, stem down left; the upper of two voices takes the up stem).
    Brahms page 1, Flute bar 12: Bb5 and Ab5 of the two flutes, a second apart, each with its own flag, the up stem standing on the down stem.
    `page_heads`: the page stem's heads (`key`, `side`, `rows_px`).  NEVER a stem with heads on one side only; never where the left head does not
    stand above the right one; None then (the stem gives no way, as before)."""
    mine = next((h for h in page_heads if h.get("key") == key), None)
    if mine is None or any(h.get("rows_px") is None for h in page_heads):
        return None
    mid = {s: [sum(h["rows_px"]) / 2.0 for h in page_heads if h.get("side") == s] for s in ("left", "right")}
    if not mid["left"] or not mid["right"] or max(mid["left"]) >= min(mid["right"]):
        return None
    return "up" if mine["side"] == "left" else "down"


def page_stems_of_head(at_rows: Sequence[Any], refused: Sequence[Any], page_rows: Any) -> Tuple[Optional[Dict[str, Any]], List[Tuple[Dict[str, Any], Optional[Any]]]]:
    """ROUND 4 (move 2's readers, ONE reader per stem): the head's move-2 ruling (`head_stem_ruling` on its `Q.NOTE_STEM_AT` row, `at_rows` /
    `refused` as the caller read them) and, for each stem in it, (the join, the page stem's own `Q.NOTE_STEM` row from `page_rows`) -- the stem as
    the page read it once from its ink: its free end and what hangs there.  `(None, [])` where GATHER filed no row for the head (move 1 did not run
    on its page).  The caller enters only the page rows returned here into its verdict's basis (a page holds hundreds of stems)."""
    row = at_rows[-1] if at_rows else None
    if row is None and not refused:
        return None, []
    got = head_stem_ruling(None if row is None else (row.detail or {}), abstained=bool(refused) and row is None)
    joins = list(got.get("stems") or ())
    if not joins:
        return got, []
    want = {int(j["stem"]) for j in joins if j.get("stem") is not None}
    page = {}
    for r in page_rows:
        try:
            v = int(r.value)
        except (TypeError, ValueError):
            continue
        if v in want:
            page[v] = r
    return got, [(j, page.get(int(j["stem"])) if j.get("stem") is not None else None) for j in joins]


def tip_count(got: Optional[Dict[str, Any]], stems: Sequence[Tuple[Dict[str, Any], Optional[Any]]]) -> Optional[Dict[str, Any]]:
    """ROUND 4, CHANGE 1 -- THE BEAMS AND FLAGS OF A NOTE ARE COUNTED ONCE, AT THE FREE END OF ITS OWN STEM, ON THE PAGE.

    Where the head's stem is DECIDED (its ink touches the head's ink), what hangs at that stem's free end is the count: a beam of L levels is L
    beams, a flag of k hooks is k hooks, a bare end is no beam and no flag.  A head of two voices (one head, a stem up and a stem down,
    `unison_two_voices`) is one written value: every end that was read must say the same, and an end that cannot be told stands aside only
    where the other stem's end was read (ROADMAP 2.368 (a), one head one count).  NEVER an end that cannot be told read as "no beam" ([2.8]):
    then the page gives no count (None) and the reader that counts without the page stands as before.  NEVER a count for a head whose stem
    is only narrowed (a weaker sign, a sign's leg set aside, two stems): None.

    Returns {levels (beams), hooks (0 where none), kind, rows (the `Q.NOTE_STEM` row ids read), stems} or None."""
    if not got or not stems:
        return None
    if got.get("outcome") == "decided":
        pick = stems[:1]
    elif got.get("reason") == "unison_two_voices":
        pick = list(stems)
    else:
        return None
    read = []
    for j, r in pick:
        if r is None:
            return None
        tip = (r.detail or {}).get("tip") or {}
        k = tip.get("kind")
        if k == "beam" and isinstance(tip.get("levels"), int):
            read.append((int(tip["levels"]), 0, "beam", r))
        elif k == "flag" and isinstance(tip.get("hooks"), int):
            read.append((0, int(tip["hooks"]), "flag", r))
        elif k == "bare":
            read.append((0, 0, "bare", r))
    if not read or (len(read) < len(pick) and len(pick) == 1):
        return None
    if len({(a, b) for a, b, _k, _r in read}) != 1:
        return None          # two voices on one head whose ends disagree: the page gives no one count
    lv, hk, kind, _r = read[0]
    # each voice's own count, by the way its stem runs from the head (free end at the top: the stem goes up, the upper voice) -- what
    # `unison_two` reads per voice; a voice whose end could not be told is absent, never "no beam"
    voices = {}
    for a, _b, _k, r in read:
        side = {"top": "up", "bottom": "down"}.get((r.detail or {}).get("free"))
        if side:
            voices[side] = [a, a]
    runs_on = max(int(((r.detail or {}).get("tip") or {}).get("line_runs_on") or 0) for _a, _b, _k, r in read)
    return dict(levels=lv, hooks=hk, kind=kind, rows=[x[3].id for x in read], stems=[int(j["stem"]) for j, _r2 in pick],
                cannot_tell=len(pick) - len(read), voices=voices, runs_on=runs_on)


def tip_meets_claimed_ink(cell_count: Optional[Dict[str, Any]], sides: Sequence[str]) -> bool:
    """ROUND 4: did the page's BEAM reader find ink an earlier page-wide mark claimed (a slur, a hairpin, a word) at the tip of THIS stem --
    the page's decided stem, by the way it runs from the head (`sides`: "up" / "down", `tip_count`'s `voices`)?  Read from the cell's count of
    that stem (`beam_ink.join_count` keeps the page beam reading it set aside, `page_beam_cannot_tell`).  Only that reason, and only that stem:
    a reading that is merely open or in doubt is not another mark's ink, and another stem's tip is not this one (Litolff p9 Viola bar 295: the
    claimed ink stands at the down stem's tip; the head's stem goes up and its beam is real)."""
    for st in (cell_count or {}).get("stems") or ():
        if (st or {}).get("side") in set(sides or ()) and ((st or {}).get("page_beam_cannot_tell") or {}).get("why") == "claimed_ink_at_tip":
            return True
    return False


def _hollow(join: Dict[str, Any]) -> bool:
    """Round 3: the head the join is to is a hollow head (its box's class, which only identifies the head's kind).  A hollow head hangs on
    its stem by its tip, so a stem that ENDS in it (`by="end"`) is how a half note meets its stem -- looked at on all three publishers
    (Litolff 6, Breitkopf 4, Novello 4 such joins on hollow heads, every one the head's own stem; the two on black boxes were boxes on a
    flag's ink).  Never a black head: there an "end" still only narrows."""
    c = str(join.get("head_cls") or "")
    return c.startswith("noteheadHalf") or c.startswith("noteheadWhole")


def box_on_stem(row: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """MOVE 4's rule.  `row`: the box's `Q.NOTE_STEM_AT` detail.  The box is a note's stem, not a mark of its own, where most of its own
    ink is one joined stem's and what is left beside the stem is too little to be a sign or a rest.  Returns what to file, or None.
    Never a box with ink of its own beside the stem."""
    if not row or row.get("role") != "ink_of_a_stem":
        return None
    share, left = row.get("share"), row.get("left_over_share")
    if share is None or left is None or share < BOX_SHARE_MIN or left > BOX_LEFT_OVER_MAX:
        return None
    return dict(was=row.get("cls"), share=share, left_over_share=left, heads=list(row.get("heads") or ()))


#: The head-stem reasons that leave a head on ONE stem without deciding it (move 2): it meets the stem by a weaker sign than a full touch, or
#: stands beside a sign's leg that was set aside.  Round 4 change 3 (EXPORT) and the INFER rule `head_takes_its_chord_mates_stem_value` read
#: the one stem by `one_narrowed_stem` alone, so the two can never name different stems.
ONE_STEM_REASONS = ("stem_meets_the_head_by_a_weaker_sign", "stem_beside_a_sign_leg_set_aside")


def one_narrowed_stem(outcome: Any, reason: Any, candidate_values: Sequence[Any], detail: Optional[Dict[str, Any]]) -> Optional[str]:
    """The one stem a head's `Q.HEAD_STEM` ruling names without deciding it, or None.  `outcome` "narrowed" or "abstained" (the record keeps a
    single surviving candidate as an abstention, `adjudicate.run`), `reason` one of `ONE_STEM_REASONS`; the stem is the single candidate, else
    the ruling's own `detail.stem` (the cell row the head's ink join named).  Never a stem the ruling did not name; never one of two."""
    if str(getattr(outcome, "value", outcome)) not in ("narrowed", "abstained") or reason not in ONE_STEM_REASONS:
        return None
    cands = [c for c in candidate_values if c]
    if len(cands) == 1:
        return str(cands[0])
    one = (detail or {}).get("stem")
    if not cands and isinstance(one, str) and one:
        return one
    return None
