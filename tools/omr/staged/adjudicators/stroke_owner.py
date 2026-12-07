"""ROADMAP 2.205 -- `adjudicate_stroke_owner`: ONE OWNER PER STROKE, decided once per cell (flag `OMR_STROKE_OWNER`, default ON since 2026-10-26; needs the
`Q.STROKE` / `Q.GLYPH_STROKES` rows `OMR_STROKE_MAP` files in GATHER). STAGED ADJUDICATE.

The rule is `stroke_owner.py` (pure; read its module doc for the claim order, the shapes and the table). This file only gathers the cell's
evidence into `Ink` / `Claim` values, calls `own_strokes`, and records the result as one verdict on the CELL (a stroke is a measurement, not
a subject: 2.198 keeps strokes out of every decision's domain, so a verdict per stroke would put ~50k subjects into the walk):

  value   {"owned": [ordinals a mark owns], "contested": [ordinals two families claim and the shape cannot settle]}
  detail  "strokes": {ordinal: [state, family, owners, by, [[key, family, cls, fit, why, how], ...]]} for every stroke that is not plainly
          unclaimed; "boxes": {glyph key: [verdict, [[ordinal, state, family, why], ...]]} for each head / rest / accidental box that owns
          none of its ink (`stroke_owner.box_verdict`: refused / contested); "census": counts by state and owner family

CONSUMERS. 2.202 (`rhythm._stroke_views`) and 2.204 (`rhythm._stem_views`) MASK the owned and contested strokes when the flag is on: the
stroke stays in their views as ink (a slur at a stem tip is still ink there -- never a "clean tip"), but its kind becomes `owned` /
`contested`, so it is never a beam, a hook, a stub or a stem (rule 8: a contested stroke is no witness either way).

THE OLD PAIR RULES (plan section 3, for rests and heads) are NOT replaced here: this is the parity step (plan section 5: file, consult, prove
parity on the record, then delete). The box verdicts are on the record so the parity is a query (`benchmarks/shared-ink-map-2026-10/
multi_claim_census.py`, FINDINGS 2.205); no precision decision reads them yet, so with the consumers' flags off the exported file does not
change.

CROSS-STAFF. `glyph_owner` runs AFTER the precision rules this decision must stand before, so it cannot be read here. A neighbour staff's
box seen in this cell's padded crop still owns its ink in this cell (it is that mark's ink, never this staff's beam or stem), which is all
the consumers need; which staff the MARK belongs to stays `glyph_owner`'s question (page-facts section 3).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Tuple

from ..adjudicate import Evidence, Mode, Ruling, decision
from ..record import Kind, Q, Scope, STROKE_GLYPH_BASE, Subject
from .. import stroke_owner as SO


def enabled() -> bool:
    """`OMR_STROKE_OWNER`, default ON since 2026-10-26 (Sean "1. Yes"); an explicit 0/false/no/off disables."""
    return os.environ.get(SO.ENV, "1").strip().lower() not in ("0", "false", "no", "off")


def _inks(rows) -> Tuple[List[SO.Ink], Dict[int, Tuple[float, ...]]]:
    """The cell's `Q.STROKE` rows as `Ink`, and each stroke's page-px box (for the area claims)."""
    inks, page = [], {}
    for r in rows:
        g = getattr(r.subject, "glyph", None)
        d = r.detail or {}
        box = d.get("stroke_box")
        if g is None or not (STROKE_GLYPH_BASE <= g < 400_000) or not box or len(box) < 4:
            continue
        o = g - STROKE_GLYPH_BASE
        sp = float(d.get("staff_space_local_px") or 0.0)
        w, h = float(box[2]), float(box[3])
        area = float(d.get("fill") or 0.0) * w * h / (sp * sp) if sp > 0 else 0.0
        inks.append(SO.Ink(o, str(r.value), tuple(float(v) for v in box[:4]), float(d.get("length_spaces") or 0.0),
                           float(d.get("thickness_spaces") or 0.0), area, sp,
                           tuple((int(a), float(b)) for a, b in (d.get("touches") or ())), r.id, float(d.get("angle_deg") or 0.0),
                           str(d.get("cut") or "")))
        pb = d.get("bbox_page_px")
        if isinstance(pb, (list, tuple)) and len(pb) == 4:
            page[o] = tuple(float(v) for v in pb)
    return inks, page


def _claims(ev: Evidence, cell) -> List[SO.Claim]:
    """Every detector box of the cell with its strokes (`Q.GLYPH_STROKES`), and the register's READ area claims for this cell."""
    gs_by = {}
    for r in ev.rows(Q.GLYPH_STROKES, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        if isinstance(r.value, (list, tuple)):
            gs_by[r.subject.to_key()] = r
    out: List[SO.Claim] = []
    for b in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        v = b.value
        if not (isinstance(v, (list, tuple)) and v):
            continue
        if str(b.reader or "").startswith("yolo_rescue"):
            continue                       # a rescue-only box is never written while RESCUE_SHIPS is off: it owns no ink
        fam = SO.family_of(str(v[0]), (b.detail or {}).get("category"))
        if fam == "clef":
            # ROADMAP 2.324 (landed ON 2026-11-21): a clef's ink has ONE claimant -- the page-wide pass's claim on its own staff (its area,
            # read by `_areas`), or the clef slot where that pass could not read it. The detector's clef box is where the pass looked;
            # it is never a second owner (FINDINGS 2.324: one read counted twice), nor an owner on a neighbour staff's cell.
            continue
        key = b.subject.to_key()
        g = gs_by.get(key)
        if fam is None or g is None:
            continue
        part = tuple((int(a), float(sh)) for a, sh in ((g.detail or {}).get("partial") or ()))
        out.append(SO.Claim(key, fam, str(v[0]), tuple(int(o) for o in g.value), part, g.id))
    return out


def _header_ink_claims(ev: Evidence, cell, rows: Any) -> Tuple[set, List[SO.Claim]]:
    """ROADMAP 2.378 stage 4c (flag `OMR_HEADER_OWN_INK`, `header_ink.after`): a header mark's companion row NAMES the page strokes that are its own ink. THE RULE: the
    mark owns the cell strokes linked to the page strokes it names (the ledger's own link rule), INSTEAD of the cell strokes whose centre lies in its rectangle -- the cell
    map fuses what the page map keeps apart (a rest touching a clef's tail). Returns (the ids of the rectangle rows the companions supersede, the claims). Where the companion
    names no stroke the rectangle stands (`replaces` is None). With the flag OFF no companion row exists: `(set(), [])`, nothing changes. The claim keeps the RECTANGLE row's id as its
    key and its reader, so it stands exactly where the rectangle's claim stood among the tier-0 claimants."""
    idx = getattr(cell, "cell", None)
    # 2.378 stage 6c (flag OMR_BRACKET_OWN_INK): a bracket's companion is filed ONCE on its system (`scope` "system", `cell` None, like the rectangle it replaces) and holds in every cell its ink meets
    comp = [r for r in rows if (r.detail or {}).get("source") == "header_ink" and (r.detail or {}).get("unit") == "page_ink"
            and ((r.detail or {}).get("cell") == idx or ((r.detail or {}).get("cell") is None and (r.detail or {}).get("scope") == "system"))
            and (r.detail or {}).get("replaces")]
    if not comp:
        return set(), []
    from .. import page_ledger as _PL
    linked: Dict[int, List[int]] = {}
    for o, ln in _links(ev, cell).items():
        if ln[1] >= _PL.LINK_SHARE_MIN and _PL.is_view(ln):
            linked.setdefault(int(ln[0]), []).append(int(o))
    superseded, out = set(), []
    for r in comp:
        d = r.detail or {}
        owner = str(d.get("owner") or "")
        src = d.get("replaces")
        superseded.add(src)
        inside = tuple(sorted({o for pid in (d.get("page_strokes") or ()) for o in linked.get(int(pid), ())}))
        if inside and owner in SO.AREA_OWNERS:
            out.append(SO.Claim(src, owner, owner, inside, (), src, area=True, reader=str(getattr(r, "reader", "") or "")))
    return superseded, out


def _word_ink_cell_strokes(ev: Evidence, cell, d: Dict[str, Any]) -> Optional[Tuple[int, ...]]:
    """ROADMAP 2.378 stage 5 (flag `OMR_WORD_OWN_INK`, `word_ink.name_letters`): a word row that NAMES its letters (`detail.own_ink.page_strokes`) owns the cell strokes
    LINKED to those page strokes (the ledger's own link rule) INSTEAD of the cell strokes wholly inside its rectangle -- the OCR rectangle is where the reader looked, the
    letters are the word's ink. Returns those cell strokes (empty where none of this cell's strokes is a letter), or None where the row names no letters (the flag OFF: no
    row carries `own_ink`): the rectangle stands as before."""
    oi = d.get("own_ink")
    if not (isinstance(oi, dict) and oi.get("how") == "letters_by_ink"):
        return None
    from .. import word_ink as _WI
    return tuple(_WI.cell_pieces_of_letters(_links(ev, cell), oi.get("page_strokes") or ()))


def _areas(ev: Evidence, cell, page: Dict[int, Tuple[float, ...]]) -> List[SO.Claim]:
    out: List[SO.Claim] = []
    idx = getattr(cell, "cell", None)
    area_rows = ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS, subject=cell)
    superseded, own_ink = _header_ink_claims(ev, cell, area_rows)
    out += own_ink
    for r in area_rows:
        if r.id in superseded:
            continue
        d = r.detail or {}
        # ROADMAP 2.221: a page-wide claim (a word / dynamic / bracket, filed ONCE on its system, `scope` "system", `cell` None) holds in
        # every cell its area meets
        page_wide = d.get("scope") == "system" and d.get("cell") is None
        if (d.get("cell") != idx and not page_wide) or d.get("unit") != "area" or d.get("standing", "READ") != "READ":
            continue
        owner = str(d.get("owner") or "")
        v = r.value
        if owner not in SO.AREA_OWNERS or not (isinstance(v, (list, tuple)) and len(v) == 4):
            continue
        x0, y0, x1, y1 = (float(t) for t in v)
        own_letters = _word_ink_cell_strokes(ev, cell, d) if owner == "word" else None       # 2.378 stage 5: the word's letters, not its rectangle (None with the flag OFF)
        if own_letters is not None:
            inside = own_letters
        elif page_wide:
            # a page-wide claim owns a stroke only WHOLLY inside it (+1 px): a stem crossing a word's box keeps its ink
            inside = tuple(o for o, pb in sorted(page.items())
                           if x0 - 1 <= pb[0] and pb[2] <= x1 + 1 and y0 - 1 <= pb[1] and pb[3] <= y1 + 1)
        else:
            inside = tuple(o for o, pb in sorted(page.items()) if x0 <= (pb[0] + pb[2]) / 2.0 <= x1 and y0 <= (pb[1] + pb[3]) / 2.0 <= y1)
        if inside:
            out.append(SO.Claim(r.id, owner, owner, inside, (), r.id, area=True, reader=str(getattr(r, "reader", "") or "")))
    if page_claim_takes_its_strokes():
        out += _neighbour_staff_areas(ev, cell, page, {c.key for c in out})
    return out


#: ROADMAP 2.371 r2: the header marks of a staff whose ink a NEIGHBOURING staff's padded cell also sees (Litolff tile 5: the next staff's C clef)
NEIGHBOUR_AREA_OWNERS = ("clef",)


def _neighbour_staff_areas(ev: Evidence, cell, page: Dict[int, Tuple[float, ...]], have: set) -> List[SO.Claim]:
    """ROADMAP 2.371 r2 (flag `OMR_PAGE_CLAIM_TAKES_ITS_STROKES`). THE RULE: a clef is read once on the page and its ink is its own in every cell that
    sees it -- the padded cell of the staff above or below sees the same ink and must not call it stray (Litolff tile 5, Sean "part of a C clef": the
    next staff's clef, claimed on its own staff only). The clef claim of the staff above / below, same column, owns a stroke of THIS cell only where the
    stroke lies WHOLLY inside it (+1 px, the page-wide predicate) and OUTSIDE this staff's own lines and the space beyond them. NEVER a key or a meter
    (measured: a neighbour's meter rectangle took a head of this staff), never any other owner, never a claim of a staff two away, never ink on this
    staff's own lines."""
    from .. import record as R
    out: List[SO.Claim] = []
    p, sy, st, idx = (getattr(cell, a, None) for a in ("page", "system", "staff", "cell"))
    if None in (p, sy, st, idx):
        return out
    # this staff's own lines, from its `staff` box in this cell: ink between them (and a space beyond) is this staff's -- the neighbour's clef never
    # reaches in there (measured r2: with key and meter claims too, a neighbour's meter rectangle took a head of this staff, Brahms p1 4/1)
    band = None
    for b in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        bb = (b.detail or {}).get("bbox_page_px")
        if isinstance(b.value, (list, tuple)) and b.value and str(b.value[0]) == "staff" and bb and len(bb) == 4:
            sp = (float(bb[3]) - float(bb[1])) / 4.0
            band = (float(bb[1]) - sp, float(bb[3]) + sp)
            break
    if band is None:
        return out
    for nst in (st - 1, st + 1):
        if nst < 0:
            continue
        for r in ev.rows(Q.CLAIMED_AREA, scope=Scope.EXACT, subject=R.staff(p, sy, nst)):
            d = r.detail or {}
            owner = str(d.get("owner") or "")
            v = r.value
            if r.id in have or owner not in NEIGHBOUR_AREA_OWNERS or d.get("cell") != idx or d.get("unit") != "area" or d.get("standing", "READ") != "READ" \
                    or not (isinstance(v, (list, tuple)) and len(v) == 4):
                continue
            x0, y0, x1, y1 = (float(t) for t in v)
            inside = tuple(o for o, pb in sorted(page.items()) if x0 - 1 <= pb[0] and pb[2] <= x1 + 1 and y0 - 1 <= pb[1] and pb[3] <= y1 + 1
                           and (pb[3] <= band[0] or pb[1] >= band[1]))
            if inside:
                out.append(SO.Claim(r.id, owner, owner, inside, (), r.id, area=True, reader=str(getattr(r, "reader", "") or "")))
    return out


#: owners the stroke owner already reads by their own path (the register's tier-0 areas, the arcs' and hairpins' traced ink, the page heads and their ledgers)
_OWN_PATH_OWNERS = frozenset(SO.AREA_OWNERS) | {"arc", "hairpin", "head", "ledger"}


ENV_PAGE_CLAIM_TAKES = "OMR_PAGE_CLAIM_TAKES_ITS_STROKES"
#: ROADMAP 2.371 r2: the page claims whose named page strokes part 3 hands to the cell settle
TAKES_ITS_STROKES = ("tremolo", "accidental_ink")


def page_claim_takes_its_strokes() -> bool:
    """`OMR_PAGE_CLAIM_TAKES_ITS_STROKES` (ROADMAP 2.371 part 3), default OFF: only an explicit 1/true/yes/on enables."""
    return os.environ.get(ENV_PAGE_CLAIM_TAKES, "").strip().lower() in ("1", "true", "yes", "on")


def _rects(r) -> List[Tuple[float, float, float, float]]:
    """The page-px rectangles a claim row names, WHATEVER its unit: its value when it is a rectangle (`area`), else `detail.area`, else `detail.stroke_boxes`."""
    d = r.detail or {}
    v = r.value
    if isinstance(v, (list, tuple)) and len(v) == 4 and all(isinstance(t, (int, float)) for t in v):
        return [tuple(float(t) for t in v)]
    if isinstance(d.get("area"), (list, tuple)) and len(d["area"]) == 4:
        return [tuple(float(t) for t in d["area"])]
    return [tuple(float(t) for t in b) for b in (d.get("stroke_boxes") or ()) if isinstance(b, (list, tuple)) and len(b) == 4]


def _layer_claims(ev: Evidence, cell, page: Dict[int, Tuple[float, ...]]) -> List[SO.Claim]:
    """ROADMAP 2.277 (flag `OMR_CLAIM_FINAL`): ANY claim layer's `Q.CLAIMED_AREA` rows -- whatever the owner and whatever the unit (`area`, `page_ink`, a
    layer a later lane files, e.g. 2.276's `tremolo`) -- own the strokes of THIS cell that lie wholly inside their rectangle (+1 px: a stem crossing a slash keeps its
    ink), at tier 0, exactly as a word's page-wide claim does. No hand list of owners: an owner this module has no path for is a layer by being in the register.
    Nothing here is filed with the flag OFF."""
    from .. import claim_final as CF
    out: List[SO.Claim] = []
    if not CF.enabled():
        return out
    takes = page_claim_takes_its_strokes()
    linked: Dict[int, List[int]] = {}
    if takes:
        from .. import page_ledger as _PL
        for o, ln in _links(ev, cell).items():
            if ln[1] >= _PL.LINK_SHARE_MIN and _PL.is_view(ln):
                linked.setdefault(int(ln[0]), []).append(int(o))
    for r in ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS, subject=cell):
        d = r.detail or {}
        owner = str(d.get("owner") or "")
        if not owner or owner in _OWN_PATH_OWNERS or d.get("standing", "READ") != "READ" or d.get("unit") == "ink":
            continue
        inside = set()
        # 2.371 r2: only the two page claims this rule was built and measured for (a tremolo slash, a page accidental's ink). A page REST claim (2.288)
        # claims its strokes by its own path; taken here too it refused a real flag a detector rest box sat on (Brahms p1 3/5: two eighths lost)
        named = d.get("page_strokes") if (takes and owner in TAKES_ITS_STROKES) else None
        # ROADMAP 2.371 part 3 (`OMR_PAGE_CLAIM_TAKES_ITS_STROKES`): a claim that NAMES the page strokes it was read from (a tremolo slash: value = those
        # ordinals) owns the cell strokes LINKED to them, by the ledger's own link rule; its value is never read as a rectangle (four ordinals are not
        # x0, y0, x1, y1 -- with the flag OFF they were, and a slash of four strokes claimed a nonsense rectangle)
        rects = [tuple(float(t) for t in d["area"])] if (named is not None and isinstance(d.get("area"), (list, tuple)) and len(d["area"]) == 4) \
            else ([] if named is not None else _rects(r))
        if named:
            inside |= {o for p in named for o in linked.get(int(p), ())}
        for x0, y0, x1, y1 in rects:
            inside |= {o for o, pb in page.items() if x0 - 1 <= pb[0] and pb[2] <= x1 + 1 and y0 - 1 <= pb[1] and pb[3] <= y1 + 1}
        if inside:
            out.append(SO.Claim(r.id, owner, owner, tuple(sorted(inside)), (), r.id, area=True, reader=str(getattr(r, "reader", "") or "")))
    return out


def _arc_claims(ev: Evidence, cell) -> List[SO.Claim]:
    """lane-arcs-claim-1029 (`OMR_ARC_CLAIM`): the strokes of THIS cell that a system arc's claim (ONE row per arc, value `[[cell, ordinal], ...]`,
    filed on the arc's staff) names. Tier 0: the traced curve runs along them, whatever box also stands on them. Reads the flag so the OFF arm of an A/B replay ignores the rows."""
    out: List[SO.Claim] = []
    from .. import arc_claim as _AC
    if not _AC.claim_enabled():          # the OFF arm of an A/B replays the same gathered rows and must not read the claim
        return out
    idx = getattr(cell, "cell", None)
    for r in ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS, subject=cell):
        d = r.detail or {}
        if d.get("owner") != "arc" or d.get("unit") != "ink" or not isinstance(r.value, (list, tuple)):
            continue
        mine = tuple(int(p[1]) for p in r.value if isinstance(p, (list, tuple)) and len(p) == 2 and p[0] == idx)
        if mine:
            out.append(SO.Claim(r.id, "arc_trace", "arc", mine, (), r.id, area=True))
    return out


def _page_head_claims(ev: Evidence, cell) -> List[SO.Claim]:
    """ROADMAP 2.290 step 4 (flag `OMR_PAGE_HEAD_LEDGER`): each page head's ONE claim (`page_heads.file_one_claims`: a `Q.CLAIMED_AREA` row on the page,
    `page_strokes` = the page strokes of the head's oval, `members` = its boxes) as a claim on THIS cell's strokes LINKED to those page strokes by the
    ledger's own rule (`page_ledger.LINK_SHARE_MIN`, `is_view`: a piece the cell split differently is not the head's here). HEAD tier, `how` area (on the
    page ledger), the head's shape test kept. Reads the flag so the OFF arm of an A/B replay ignores the rows."""
    from .. import page_heads as _PH
    from .. import page_ledger as _PL
    out: List[SO.Claim] = []
    if not _PH.ledger_enabled() or not _PL.enabled():
        return out
    rows = [r for r in ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS, subject=cell)
            if (r.detail or {}).get("source") == _PH.ONE_SOURCE and (r.detail or {}).get("owner") == _PH.ONE_OWNER and (r.detail or {}).get("page_strokes")]
    if not rows:
        return out
    by_page: Dict[int, List[int]] = {}
    for o, ln in _links(ev, cell).items():
        if ln[1] >= _PL.LINK_SHARE_MIN and _PL.is_view(ln):
            by_page.setdefault(int(ln[0]), []).append(int(o))
    for r in rows:
        d = r.detail or {}
        mine = sorted({o for p in d["page_strokes"] for o in by_page.get(int(p), ())})
        if mine:
            out.append(SO.Claim("page_head/%s" % r.id, "head", "page_head", tuple(mine), (), r.id, area=True,
                                members=tuple(str(k) for k in (d.get("members") or ()))))
    return out


def _hairpin_claims(ev: Evidence, cell) -> List[SO.Claim]:
    """ROADMAP 2.254 r2 (`OMR_HAIRPIN_REACH`): the strokes of THIS cell a CV hairpin read's ink claim names (`gather.gather_hairpin_claim`: one row
    per (hairpin, staff), value `[[cell, ordinal], ...]`, filed on the staff). Tier 0 beside the arcs: a stroke along the hairpin's arms is the
    hairpin's, whatever beam box also stands on it. Reads the flag so the OFF arm of an A/B replay ignores the rows."""
    out: List[SO.Claim] = []
    from .. import hairpin_reach as _HR
    if not _HR.enabled():
        return out
    idx = getattr(cell, "cell", None)
    for r in ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS, subject=cell):
        d = r.detail or {}
        if d.get("owner") != _HR.OWNER or d.get("unit") != "ink" or not isinstance(r.value, (list, tuple)):
            continue
        mine = tuple(int(q[1]) for q in r.value if isinstance(q, (list, tuple)) and len(q) == 2 and q[0] == idx)
        if mine:
            out.append(SO.Claim(r.id, _HR.FAMILY, _HR.OWNER, mine, (), r.id, area=True))
    if _HR.staff_above_enabled():
        out += _hairpin_claims_folded(ev, cell, idx)
    return out


def _hairpin_claims_folded(ev: Evidence, cell, idx) -> List[SO.Claim]:
    """ROADMAP 2.378 stage 6n (`OMR_HAIRPIN_STAFF_ABOVE`, default OFF): a hairpin met by two staves' crops is ONE row, filed on the staff above it; the strokes the crop of THIS
    staff (below it) cut from the wedge ride on that row's `also` under this staff's `page/system/staff`. They are claimed here exactly as the staff-below's own row claimed them
    (tier 0, the hairpin's): the staff below must never read a wedge's arm as a beam, stem or rest. The row is found by its `also`, never by distance; a row of a cell not in
    its `also` is no claim of this one."""
    out: List[SO.Claim] = []
    log = getattr(ev, "log", None)
    if log is None:
        return out
    me = "%s/%s/%s" % (getattr(cell, "page", None), getattr(cell, "system", None), getattr(cell, "staff", None))
    from .. import hairpin_reach as _HR
    from .. import record as _R
    seen_staves = set()
    for r0 in log.rows(Q.CLAIMED_AREA, _R.page(cell.page), scope=Scope.SELF_AND_DESCENDANTS):
        d0 = r0.detail or {}
        if d0.get("owner") != _HR.OWNER or d0.get("unit") != "ink" or me not in (d0.get("also") or {}):
            continue
        if r0.subject.to_key() not in seen_staves:
            seen_staves.add(r0.subject.to_key())
            ev.rows(Q.CLAIMED_AREA, subject=r0.subject)               # the row's own staff is read through the Evidence, so it is on record as seen
        v = (d0["also"][me] or {}).get("strokes") or ()
        mine = tuple(int(q[1]) for q in v if isinstance(q, (list, tuple)) and len(q) == 2 and q[0] == idx)
        if mine:
            out.append(SO.Claim(r0.id + "/" + me, _HR.FAMILY, _HR.OWNER, mine, (), r0.id, area=True))
    return out


def _found_whole_rests(ev: Evidence, cell, page: Dict[int, Tuple[float, ...]], claims: List[SO.Claim]) -> List[SO.Claim]:
    """ROADMAP 2.230 m1 (flag `OMR_WHOLE_REST_HANGS`): the bar the 2.52 search FOUND a whole rest in (`Q.EMPTY_BAR_REST_SEARCH` found=True --
    the unboxed blob) claims the strokes inside its ink box as a `whole_rest`, exactly as a detector `restWhole` box does, so the stroke
    must fit the block shape and no later reader takes it. Only where no detector box of the cell already stands on the same strokes."""
    if not SO.whole_rest_claims():
        return []
    taken = {o for c in claims if c.family == "whole_rest" for o in c.covers}
    out: List[SO.Claim] = []
    for r in ev.rows(Q.EMPTY_BAR_REST_SEARCH, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        d = r.detail or {}
        pb = d.get("bbox_page_px")
        if not r.value or not (isinstance(pb, (list, tuple)) and len(pb) == 4):
            continue
        x0, y0, x1, y1 = (float(t) for t in pb)
        inside = tuple(o for o, b in sorted(page.items())
                       if x0 <= (b[0] + b[2]) / 2.0 <= x1 and y0 <= (b[1] + b[3]) / 2.0 <= y1 and o not in taken)
        if inside:
            out.append(SO.Claim("found_whole_rest/" + r.id, "whole_rest", "restWhole", inside, (), r.id))
    return out


# ── ROADMAP 2.238 (`OMR_OWNER_SHAPE`, default OFF): the old pair rules' SHAPE evidence, read off their own GATHER rows ───────────────────
#: The measured re-read noise on a verdict's own margin (2.232: ink re-read moves a median 0.0, p95 0.064, 6% over 0.05): a 2.150b
#: "stroke into a head" whose margin is under it is a near-tie, left to the stroke map's own touches.
REREAD_NOISE = 0.05


def _letter_vetoes(ev: Evidence, cell, heads: Dict[str, SO.Claim], rests: Dict[str, SO.Claim]) -> Dict[str, SO.Veto]:
    """Old `on_a_dynamic_letter` (detector letter, `Q.NOTEHEAD_LETTER_INK`, the old test verbatim) and the 2.107 second look
    (`Q.LETTER_LOOK_COVER`, heads and rests): the box's ink is the letter's."""
    from . import notehead_precision as NP
    from . import letter_cover as LC
    out: Dict[str, SO.Veto] = {}
    for r in ev.rows(Q.NOTEHEAD_LETTER_INK, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        k = r.subject.to_key()
        if k not in heads:
            continue
        d = r.detail or {}
        try:
            disc, share, on = float(r.value), float(d["letter_ink_share"]), float(d["head_in_letter"])
        except (TypeError, ValueError, KeyError):
            continue
        if on < NP.DYNAMIC_LETTER_HEAD_ON_MIN:
            continue
        w_sp = d.get("letter_w_spaces")
        if d.get("letter_class") == "dynamicF" and w_sp is not None and float(w_sp) < NP.DYNAMIC_F_MIN_W_SPACES:
            continue
        if disc < NP.stroke_disc_cut(on) or share >= NP.DYNAMIC_LETTER_BODY_SHARE:
            out[k] = SO.Veto("on_a_dynamic_letter", str(d.get("letter") or r.id), "dynamic", str(d.get("letter_class") or ""), r.id)
    for r in ev.rows(Q.LETTER_LOOK_COVER, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        k = r.subject.to_key()
        if (k not in heads and k not in rests) or k in out:
            continue
        try:
            share = float(r.value)
        except (TypeError, ValueError):
            continue
        if LC.refuses(share):
            letters = (r.detail or {}).get("letters") or ()
            out[k] = SO.Veto("letter_look_cover", str(letters[0]) if letters else r.id, "dynamic", "letter_look", r.id)
    return out


def _rest_shape_vetoes(ev: Evidence, cell, heads: Dict[str, SO.Claim]) -> Dict[str, SO.Veto]:
    """Old `is_a_rest_shape` (2.145): `head_rest_shape.read_head_ink` on the cell's `Q.UNBOXED_REST_SHAPE` clusters (GATHER) reads the
    head box's ink as an eighth / quarter rest; the cluster is the rival."""
    from . import head_rest_shape as HRS
    if not HRS.enabled():
        return {}
    clusters = ev.rows(Q.UNBOXED_REST_SHAPE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell)
    if not clusters:
        return {}
    # `read_head_ink` reads the cell's stems (a rest owns none) and rest boxes (2.142's): declared here, read here
    _ = (ev.rows(Q.STEM, scope=Scope.SELF_AND_ANCESTORS, subject=cell), ev.rows(Q.REST, scope=Scope.SELF_AND_DESCENDANTS, subject=cell))
    out: Dict[str, SO.Veto] = {}
    for b in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        k = b.subject.to_key()
        if k not in heads:
            continue
        got = HRS.read_head_ink(ev, cell, b, clusters)
        if got is not None:
            out[k] = SO.Veto("is_a_rest_shape", got.cluster.subject.to_key(), "rest", "rest_shape:" + str(got.value), got.cluster.id)
    return out


def _rest_into_head_vetoes(ev: Evidence, cell, rests: Dict[str, SO.Claim]) -> Dict[str, SO.Veto]:
    """Old `rest_stroke_into_a_head` (2.150b): `Q.REST_INK_CONTACT` (GATHER) past the old cuts by at least the re-read noise. No rival: the
    stroke is a note's stem, the consumers' to read."""
    from . import family_precision as FP
    from .. import rest_ink as _rest_ink
    if not _rest_ink.enabled():
        return {}
    out: Dict[str, SO.Veto] = {}
    for r in ev.rows(Q.REST_INK_CONTACT, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        k = r.subject.to_key()
        d = r.detail if isinstance(r.detail, dict) else {}
        if k not in rests or "thin_run_sp" not in d:
            continue
        m_stroke = float(d["thin_run_sp"]) / FP.REST_STROKE_MIN_SP - 1.0
        m_blob = float(d.get("blob_sp") or 0.0) / FP.REST_HEAD_BLOB_MIN_SP - 1.0
        m_ink = float(d.get("head_ink_sp2") or 0.0) / FP.REST_HEAD_INK_MIN_SP2 - 1.0
        if min(m_stroke, max(m_blob, m_ink)) >= REREAD_NOISE:
            out[k] = SO.Veto("rest_stroke_into_a_head", row_id=r.id)
    return out


def _acc_on_rest_vetoes(ev: Evidence, cell, accs: Dict[str, SO.Claim], rests: Dict[str, SO.Claim],
                        boxes: Dict[str, Tuple[str, Tuple[float, float, float, float]]]) -> Dict[str, SO.Veto]:
    """Old accidental `on_a_rest` (2.192): a double-sharp / double-flat box at IoU >= `ON_REST_IOU` with a rest box whose 2.190 corner shape
    (`Q.ACCIDENTAL_STAFF_POSITION` detail `shape`, GATHER) is not its class's family. The rest must have a clear rest piece (own_strokes)."""
    from .. import accidental_shape as AS
    from .. import one_ink as OI
    if not AS.on_rest_enabled():
        return {}
    out: Dict[str, SO.Veto] = {}
    for r in ev.rows(Q.ACCIDENTAL_STAFF_POSITION, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        k = r.subject.to_key()
        if k not in accs or k not in boxes:
            continue
        cls, mine = boxes[k]
        if cls.lower() not in AS.ON_REST_CLASSES:
            continue
        best = None
        for rk in sorted(rests):
            if rk in boxes:
                ov = OI.iou(mine, boxes[rk][1])
                if ov >= AS.ON_REST_IOU and (best is None or ov > best[0]):
                    best = (ov, rk)
        if best is None:
            continue
        srow = (r.detail or {}).get("shape")
        srow = srow if isinstance(srow, dict) else {}
        sh = AS.classify(srow if srow.get("bl") is not None else None)
        if not AS.on_rest_verdict(cls, sh)["keep"]:
            out[k] = SO.Veto("acc_on_a_rest", best[1], "rest", boxes[best[1]][0], r.id, rival_must_be_clear=True)
    return out


def shape_vetoes(ev: Evidence, cell, inks: List[SO.Ink], claims: List[SO.Claim]) -> Dict[str, SO.Veto]:
    """Every 2.238 veto of this cell, first rule first (one per box)."""
    heads = {c.key: c for c in claims if c.family == "head" and not c.area}
    rests = {c.key: c for c in claims if c.family == "rest" and not c.area}
    accs = {c.key: c for c in claims if c.family == "accidental" and not c.area}
    boxes: Dict[str, Tuple[str, Tuple[float, float, float, float]]] = {}
    for b in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        v = b.value
        if isinstance(v, (list, tuple)) and len(v) == 5:
            boxes[b.subject.to_key()] = (str(v[0]), tuple(float(t) for t in v[1:5]))
    out: Dict[str, SO.Veto] = {}
    for part in (_letter_vetoes(ev, cell, heads, rests), _rest_shape_vetoes(ev, cell, heads), _rest_into_head_vetoes(ev, cell, rests),
                 _acc_on_rest_vetoes(ev, cell, accs, rests, boxes)):
        for k, v in part.items():
            out.setdefault(k, v)
    for k, v in SO.structural_vetoes(inks, claims, already=out).items():
        out.setdefault(k, v)
    return out


def _box_shares(ev: Evidence, cell) -> Dict[str, Dict[int, float]]:
    """`{box key: {stroke ordinal: share of the stroke inside the box}}` from the cell's `Q.GLYPH_STROKES` rows (covered and partial strokes)."""
    shares: Dict[str, Dict[int, float]] = {}
    for r in ev.rows(Q.GLYPH_STROKES, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        if isinstance(r.value, (list, tuple)):
            d = r.detail or {}
            sh = list(d.get("shares") or ())
            m = {int(o): float(sh[i]) if i < len(sh) else 1.0 for i, o in enumerate(r.value)}
            for o, s_ in d.get("partial") or ():
                m.setdefault(int(o), float(s_))
            shares[r.subject.to_key()] = m
    return shares


def _ink_consult(ev: Evidence, cell, claims: List[SO.Claim], owned: Dict[int, Any], by_ord: Dict[int, SO.Ink],
                 tiers: Any) -> Dict[str, Any]:
    """ROADMAP 2.284 r5 (`OMR_PAGE_LEDGER_OWNS`): what the ONE consult (`adjudicators/ink_consult.py`) reads for every box of the cell, of EVERY family --
    how much of its own ink the page ledger's one owner per stroke gave to a claim of an EARLIER tier (`ink_consult.held_by_earlier`, pure). Bookkeeping on the
    verdict just computed: it decides nothing about any box."""
    from . import ink_consult as IC
    shares = _box_shares(ev, cell)
    areas = {c.family for c in claims if c.area and not c.members}
    # a stroke the page's one settle gave to a register / layer claim another cell filed is held by that claim here too (as `_claim_final`); a page head
    # (2.290, `members`) is the head tier's own claim, never a tier-0 area
    areas |= {str(c["family"]) for w in owned.values() for c in w.candidates
              if c.get("how") == "area" and w.family == c["family"] and not c.get("members")}
    # ROADMAP 2.290 step 4 (flag `OMR_PAGE_HEAD_LEDGER`): a stroke the ledger gave to a PAGE HEAD is held by the owner `page_head` (the head tier): a box of a
    # LATER tier (a rest, an accidental, a dot, a letter, a flag) standing on a head's claimed ink is told so by the one consult (`ink_consult.FINAL_BOX_CLAIMS`)
    # -- claimed ink is final (2.277). A box of the head family itself is never held by it (same tier). Absent with the flag OFF (no `page_head/` owner).
    def fam_of(w: Any) -> Optional[str]:
        return IC.PAGE_HEAD_OWNER if (w.family == "head" and w.owners and str(w.owners[0]).startswith("page_head/")) else w.family
    if any(fam_of(w) == IC.PAGE_HEAD_OWNER for w in owned.values()):
        tiers = tuple(tuple(t) + ((IC.PAGE_HEAD_OWNER,) if "head" in t else ()) for t in tiers)
    boxes = []
    for c in claims:
        if c.area or c.key not in shares:
            continue
        boxes.append((c.key, c.family, [(o, sh, by_ord[o].area, owned[o].state, owned[o].family if c.family == "head" else fam_of(owned[o]),
                                          tuple(owned[o].owners))
                                         for o, sh in sorted(shares[c.key].items()) if o in by_ord and o in owned]))
    # ROADMAP 2.378 stage 3: "earlier" follows the claim order the settle was run under. The default order keeps `TIERS` (None: byte for byte as before); a bench order
    # (`OMR_CLAIM_ORDER_FILE`) hands this consult the family ranks of that order, the page head standing where the head does
    rk = _rank(None)
    order_rank = None
    if not rk.is_default:
        fr, last = rk.family_rank()
        order_rank = (dict(fr, **{IC.PAGE_HEAD_OWNER: fr.get("head", last)}), last)
    out = {"held": IC.held_by_earlier(boxes, tiers, sorted(areas), order_rank=order_rank), "areas": sorted(areas)}
    if page_claim_takes_its_strokes():
        # ROADMAP 2.371 part 3 (flag OFF: absent): the same measure for the HEAD boxes with the note's own stem left out of the box's ink -- a stem beside a
        # head, left unclaimed, is not the box's ink (`stroke_owner.NEUTRAL_KINDS`, as `box_verdict` reads it). Litolff tile 24: the slash's claimed stroke
        # held under a quarter of a box that also stood on the stem. Filed apart ("held_no_stem"): it is read only for a box the gate refuses as too narrow /
        # clipped (applied to every head it cost a written note its accidental's neighbour, Litolff p6 6/0/2/10)
        heads_ns = [(k, fam, [x for x in st if not (by_ord[x[0]].kind in SO.NEUTRAL_KINDS["head"] and x[3] in ("unclaimed", "refused_claims"))])
                    for k, fam, st in boxes if fam == "head"]
        # 2.371 r2: a RESCUE head box (`yolo_rescue*`) is no claimant (it never owns ink) but the gate judges it all the same, and a page claim may hold
        # its ink (Litolff tile 24, Sean "half of a tremolo slash": a `yolo_rescue_stem_head` box on the slash's claimed blob was never measured here)
        have = {k for k, _f, _s in heads_ns}
        for b in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
            k = b.subject.to_key()
            if k in have or k not in shares or not str(b.reader or "").startswith("yolo_rescue") or not (isinstance(b.value, (list, tuple)) and b.value) \
                    or SO.family_of(str(b.value[0])) != "head":
                continue
            heads_ns.append((k, "head", [(o, sh, by_ord[o].area, owned[o].state, owned[o].family, tuple(owned[o].owners))
                                         for o, sh in sorted(shares[k].items()) if o in by_ord and o in owned
                                         and not (by_ord[o].kind in SO.NEUTRAL_KINDS["head"] and owned[o].state in ("unclaimed", "refused_claims"))]))
            have.add(k)
        out["held_no_stem"] = IC.held_by_earlier(heads_ns, tiers, sorted(areas), order_rank=order_rank)
    if IC.head_on_mark_enabled():
        # ROADMAP 2.371 part 1 (flag OFF: absent): every head box that owns none of its ink, with how much of it the owner DECIDED for a later mark
        on_mark = {}
        heads = [c.key for c in claims if not c.area and c.family == "head"]
        # a RESCUE head box (`yolo_rescue*`: 2.268's dyad second head, a sub-cut detector candidate) is no claimant here (`_claims`) -- it never owns ink --
        # but it is a head box the notehead gate judges, and its ink may be settled for another mark (Litolff tile 8: a beam piece) all the same
        heads += [b.subject.to_key() for b in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell)
                  if str(b.reader or "").startswith("yolo_rescue") and isinstance(b.value, (list, tuple)) and b.value
                  and SO.family_of(str(b.value[0])) == "head"]
        for key in dict.fromkeys(heads):
            if key not in shares:
                continue
            c = SO.Claim(key, "head", "", (), (), "")
            # a stroke every claim on which was released because it is a BEAM joining stem ends (2.365: `by` "beam") is the beam's ink: the beam
            # count reads it, nobody else may (2.371 part 2: the beam reading's fact, filed here before the heads are judged)
            # 2.371 r2 (part C): a stroke CONTESTED only between THIS head box and a dot box, standing apart from every head's ink, is the dot's
            # (`_dot_alone_with_this_box`)
            e = IC.held_by_a_later_mark([(o, sh, by_ord[o].area,
                                          "decided" if ((owned[o].state == "refused_claims" and owned[o].by == "beam")
                                                        or _dot_alone_with_this_box(owned[o], c.key, by_ord[o], owned)) else owned[o].state,
                                          "beam" if (owned[o].state == "refused_claims" and owned[o].by == "beam")
                                          else "dot" if _dot_alone_with_this_box(owned[o], c.key, by_ord[o], owned) else owned[o].family,
                                          tuple(owned[o].owners), by_ord[o].kind)
                                         for o, sh in sorted(shares[c.key].items()) if o in by_ord and o in owned], c.key)
            if e is not None:
                on_mark[c.key] = e
        out["on_a_mark"] = on_mark
    return out


def _dot_alone_with_this_box(w: Any, key: str, ink: SO.Ink, owned: Dict[int, Any]) -> bool:
    """ROADMAP 2.371 r2 (part C, under `OMR_HEAD_ON_ANOTHER_MARKS_INK`). THE RULE, as a musician says it: a dot is a piece of ink standing apart from its
    note (Sean 2026-11-26, page-facts "A dot does not touch its note"); ink a dot box reads that touches no notehead's ink is that dot, whatever head box was
    drawn over it too. So a stroke the owner left CONTESTED between exactly this one head box and dot box(es), and touching no stroke a head owns, is the
    dot's. NEVER a stroke another head box also claims, never one touching a head's ink (ink one piece with a head is the note's: abstain, as before), never
    a stroke any other family contests. Measured on the lane pages (Brahms 1, 3, 8, 11, 16; Litolff 4, 6, 10, 12, 13, 14): every such stroke (18, all Brahms)
    lies under a box the gate already refuses as too narrow, is dot-sized (0.56-0.69 sp wide) and touches no written head's ink; no judged real head's ink is
    in this state (ROADMAP 2.371 r2). It renames a refusal (`claimed_by:dot` for `too_narrow`); it never refuses a box the gate would write."""
    if w.state != "contested":
        return False
    cands = list(w.candidates or ())
    fams = {str(c.get("family") or "") for c in cands}
    # the page head that names this box among its members (2.290: one head identity, `members`) is this box's own reading, not another head
    heads = {str(c.get("key") or "") for c in cands if c.get("family") == "head" and key not in (c.get("members") or ())}
    if "dot" not in fams or not fams <= {"head", "dot"} or heads != {key}:
        return False
    for j, _ct in ink.touches or ():
        oj = owned.get(int(j))
        if oj is not None and oj.state in ("decided", "merged", "contested") and (oj.family == "head" or
                                                                                  any(c.get("family") == "head" for c in (oj.candidates or ()))):
            return False
    return True


def _claim_final(ev: Evidence, cell, claims: List[SO.Claim], owned: Dict[int, Any], by_ord: Dict[int, SO.Ink]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.277 (flag `OMR_CLAIM_FINAL`, default ON): what the owner's own ownership says about every box -- how much of its ink an EARLIER claim of
    another kind holds (`claim_final.held_boxes`), and which head boxes are copies of one head's ink (`claim_final.marks`). Pure bookkeeping on
    the verdict just computed; it decides nothing about any box (the precision rules read it through `adjudicators/claim_final.py`)."""
    from .. import claim_final as CF
    if not CF.enabled():
        return None
    shares = _box_shares(ev, cell)
    claim_families = sorted({c.family for c in claims if c.area and not c.members})
    from .. import page_ledger as _PL
    if _PL.enabled():
        # ROADMAP 2.284: a stroke the page's one settle gave to a register claim another cell filed is held by that claim here too (2.290: a page head is not one)
        claim_families = sorted(set(claim_families) | {str(c["family"]) for w in owned.values() for c in w.candidates
                                                       if c.get("how") == "area" and w.family == c["family"] and not c.get("members")})
    boxes = []
    for c in claims:
        if c.area or c.key not in shares:
            continue
        boxes.append((c.key, c.family, [(o, sh, by_ord[o].area, owned[o].state, owned[o].family)
                                         for o, sh in sorted(shares[c.key].items()) if o in by_ord and o in owned]))
    held = CF.held_boxes(boxes, claim_families)
    keys = {c.key for c in claims if not c.area and c.family == "head"}
    frames: Dict[str, Any] = {}
    for b in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        v = b.value
        if isinstance(v, (list, tuple)) and len(v) == 5 and b.subject.to_key() in keys:
            frames[b.subject.to_key()] = tuple(float(t) for t in v[1:5])
    mk = CF.marks([[k for k in w.owners if k in keys] for w in owned.values() if w.family == "head" and w.state in ("decided", "merged")], frames)
    return {"cut": CF.CUT, "near_min": CF.NEAR_MIN, "claims": claim_families, "held": held, "marks": mk}


def _cell_view(ev: Evidence, cell) -> Optional[Dict[str, Any]]:
    """The cell's OWN settle (everything `adjudicate_stroke_owner` reads, and `own_strokes` over it): None with no strokes. ROADMAP 2.284 calls it for
    every cell of a page once (`_page_ledger`), so the pooled candidates are exactly the ones each cell's decision would settle alone."""
    inks, page = _inks(ev.rows(Q.STROKE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell))
    if not inks:
        return None
    claims = _claims(ev, cell)
    claims += _areas(ev, cell, page)
    arc_claims = _arc_claims(ev, cell)
    claims += arc_claims
    hairpin_claims = _hairpin_claims(ev, cell)        # 2.254 r2 (flag OMR_HAIRPIN_REACH; [] with it OFF)
    claims += hairpin_claims
    layer_claims = _layer_claims(ev, cell, page)       # 2.277 (flag OMR_CLAIM_FINAL): any other claim layer, whatever its unit
    claims += layer_claims
    claims += _found_whole_rests(ev, cell, page, claims)
    claims += _page_head_claims(ev, cell)              # 2.290 step 4 (flag OMR_PAGE_HEAD_LEDGER; [] with it OFF): one claim per head, by page stroke
    tiers = ((tuple(SO.TIERS[0]) + tuple(sorted({c.family for c in layer_claims})),) + tuple(SO.TIERS[1:])) if layer_claims else SO.TIERS
    return dict(inks=inks, page=page, claims=claims, arc_claims=arc_claims, hairpin_claims=hairpin_claims, layer_claims=layer_claims,
                tiers=tiers, false_heads=_false_heads(ev, claims))


def _false_heads(ev: Evidence, claims: List[SO.Claim]) -> frozenset:
    """ROADMAP 2.366 (b) (`OMR_BEAM_INK_FALSE_HEAD`, with `OMR_BEAM_INK_NOT_HELD`): the head boxes among `claims` whose own ink GATHER read as no
    head (`Q.HEAD_INK` refused `SO.FALSE_HEAD_REASONS`, and no hollow / filled reading). Empty with either flag off (2.365 exactly)."""
    if not (SO.false_head_enabled() and SO.beam_ink_enabled()):
        return frozenset()
    out = set()
    for c in claims:
        if c.family != "head" or c.area:
            continue
        sub = Subject.from_key(c.key)
        if any(str(r.value) in ("hollow", "filled") for r in ev.rows(Q.HEAD_INK, subject=sub)):
            continue
        if any(str(getattr(a, "reason", "")) in SO.FALSE_HEAD_REASONS for a in ev.refusals(Q.HEAD_INK, subject=sub)):
            out.add(c.key)
    return frozenset(out)


def _rank(order: Optional[Any] = None) -> Any:
    """ROADMAP 2.378 stage 2: the claim order the settle takes its rank from -- `claim_order.CLAIM_ORDER` as written, unless the bench hands another (`order`, a
    list of `claim_order.Claimant`, the function argument all the way down) or names a file (`OMR_CLAIM_ORDER_FILE`). Never a flag: the default is today's order."""
    from .. import claim_order as CO
    return CO.ranking(order)


def _settle_view(view: Dict[str, Any], vetoes: Optional[Dict[str, SO.Veto]], order: Optional[Any] = None) -> Dict[str, Any]:
    """`own_strokes` over a `_cell_view` with the box vetoes the caller read (`shape_vetoes`, in the decision's own body), claims tried in the rank of `_rank(order)`."""
    from .rhythm import beams_from_strokes_enabled
    view = dict(view, shaped=vetoes is not None, vetoes=vetoes)
    view["owned"] = SO.own_strokes(view["inks"], view["claims"], tiers=view["tiers"], acc_bar_clear_of_note=beams_from_strokes_enabled(),   # 2.202f
                                   vetoes=vetoes, beam_ink_free=SO.beam_ink_enabled(),       # 2.365 (flag OFF: as before)
                                   false_heads=view.get("false_heads") or frozenset(),        # 2.366 (b) (flag OFF: empty)
                                   rank=_rank(order))                                         # 2.378 stage 2
    return view


def _links(ev: Evidence, cell) -> Dict[int, Tuple[float, ...]]:
    """ROADMAP 2.284: `{cell stroke ordinal: (page stroke ordinal, share, cover, cut by the cell edge 1/0)}` from the cell's `Q.STROKE` rows (`page_stroke`, filed by GATHER with the flag on)."""
    out: Dict[int, Tuple[int, float]] = {}
    for r in ev.rows(Q.STROKE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        g = getattr(r.subject, "glyph", None)
        ln = (r.detail or {}).get("page_stroke")
        if g is None or not (STROKE_GLYPH_BASE <= g < 400_000) or not (isinstance(ln, (list, tuple)) and len(ln) >= 2):
            continue
        t = [int(ln[0])] + [float(x) for x in ln[1:]]
        if len(t) >= 3:
            # r5: did the CELL EDGE cut this piece (`page_ledger.is_view`)? the stroke map's own fact, as the cell row carries it
            t = t[:3] + [1.0 if str((r.detail or {}).get("cut") or "") else 0.0]
        out[g - STROKE_GLYPH_BASE] = tuple(t)
    return out


#: ROADMAP 2.284: the one settle of each page, made once per log (the log is frozen in ADJUDICATE; a new log replaces the memo)
_PAGE_MEMO: Dict[str, Any] = {"log": None, "pages": {}}


def clear_page_memo() -> None:
    _PAGE_MEMO["log"] = None
    _PAGE_MEMO["pages"] = {}


def _page_ledger(ev: Evidence, cell, order: Optional[Any] = None) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.284 (`OMR_PAGE_LEDGER_OWNS`): the page's one settle -- every cell of the page's own view pooled per linked page stroke
    (`page_ledger.pool`) -- computed once for the page and memoised on this log (and this claim order: 2.378 stage 2, `_rank(order)`). None where the page carries
    no link (a gather without the flag)."""
    from .. import page_ledger as PL
    from ..adjudicate import Evidence as _Ev, REGISTRY
    log = ev.log
    rk = _rank(order)
    if _PAGE_MEMO["log"] is not log:
        _PAGE_MEMO["log"] = log
        _PAGE_MEMO["pages"] = {}
    pg = cell.page
    memo_key = (pg, rk.names)                      # a page settled under another order is another settle
    if memo_key in _PAGE_MEMO["pages"]:
        return _PAGE_MEMO["pages"][memo_key]
    spec = REGISTRY[Q.STROKE_OWNER]
    views: Dict[Any, Dict[int, Any]] = {}
    links: Dict[Any, Dict[int, Tuple[int, float]]] = {}
    false_heads: set = set()        # 2.366 (b): every view's false heads (a neighbour's crop may hold the box's claim); empty with the flag off
    tiers_all: List[Tuple[str, ...]] = [tuple(t) for t in SO.TIERS]
    cells = sorted({s.at(Kind.CELL) for s in log.subjects(Kind.GLYPH) if s.page == pg and s.at(Kind.CELL) is not None}, key=lambda s: s.to_key())
    for c in cells:
        e2 = _Ev(log, c, spec)
        lk = _links(e2, c)
        if not lk:
            continue
        v = _cell_view(e2, c)
        if v is None:
            continue
        v = _settle_view(v, shape_vetoes(e2, c, v["inks"], v["claims"]) if SO.owner_shape_enabled() else None, order)
        views[c.to_key()] = v["owned"]
        links[c.to_key()] = lk
        false_heads |= v.get("false_heads") or frozenset()
        tiers_all[0] = tuple(dict.fromkeys(tiers_all[0] + tuple(v["tiers"][0])))
    if not views:
        _PAGE_MEMO["pages"][memo_key] = None
        return None
    owned, census = PL.pool(views, links, tiers_all, false_heads=frozenset(false_heads), barline_first=page_claim_takes_its_strokes(), rank=rk)
    res = dict(owned=owned, census=census)
    _PAGE_MEMO["pages"][memo_key] = res
    return res


@decision(
    quantity=Q.STROKE_OWNER,
    scope=Kind.CELL,
    # GATHER rows only (the strokes, the boxes and what each stands on, the register's areas): it needs no verdict, so it stands ahead of
    # every precision rule and every consumer (adjudicate.ORDER). 2.238 (`OMR_OWNER_SHAPE`): the old pair rules' own GATHER rows -- the
    # letter ink, the second look's cover, the rest-shaped clusters (+ the stems and rest boxes `read_head_ink` reads), the rest's ink
    # contact, the accidental's corner shape.
    wants=(Q.STROKE, Q.GLYPH_STROKES, Q.GLYPH_BOX, Q.CLAIMED_AREA, Q.EMPTY_BAR_REST_SEARCH,
           Q.NOTEHEAD_LETTER_INK, Q.LETTER_LOOK_COVER, Q.UNBOXED_REST_SHAPE, Q.STEM, Q.REST, Q.REST_INK_CONTACT,
           Q.ACCIDENTAL_STAFF_POSITION, Q.HEAD_INK),
    subjects_from=Q.STROKE,
    reasons=("strokes_owned", "some_strokes_contested", "no_claimant", "no_strokes"),
    mode=Mode.ADDITIVE,
    composed_from=(Q.STROKE, Q.GLYPH_STROKES, Q.GLYPH_BOX, Q.CLAIMED_AREA, Q.EMPTY_BAR_REST_SEARCH,
                   Q.NOTEHEAD_LETTER_INK, Q.LETTER_LOOK_COVER, Q.UNBOXED_REST_SHAPE, Q.STEM, Q.REST, Q.REST_INK_CONTACT,
                   Q.ACCIDENTAL_STAFF_POSITION, Q.HEAD_INK),
)
def adjudicate_stroke_owner(ev: Evidence) -> Ruling:
    """Which mark owns each stroke of this cell (module doc; the rule is `stroke_owner.own_strokes`). ROADMAP 2.284 (`OMR_PAGE_LEDGER_OWNS`): a stroke
    linked to a page stroke takes the page's ONE settle (`_page_ledger`), never this cell's alone."""
    cell = ev.subject
    view = _cell_view(ev, cell)
    if view is None:
        return Ruling.abstain("no_strokes")
    view = _settle_view(view, shape_vetoes(ev, cell, view["inks"], view["claims"]) if SO.owner_shape_enabled() else None)
    inks, claims, owned = view["inks"], view["claims"], view["owned"]
    arc_claims, hairpin_claims = view["arc_claims"], view["hairpin_claims"]
    shaped, vetoes = view["shaped"], view["vetoes"]
    ledger_census = None
    from .. import page_ledger as _PL
    if _PL.enabled():
        led = _page_ledger(ev, cell)
        if led is not None:
            owned, changed = _PL.apply(owned, _links(ev, cell), led["owned"])
            ledger_census = dict(changed=changed, page=led["census"])
    by_ord = {i.ordinal: i for i in inks}
    strokes: Dict[str, Any] = {}
    used: List[str] = []
    for o in sorted(owned):
        w = owned[o]
        if w.state == "unclaimed":
            continue
        strokes[str(o)] = [w.state, w.family, list(w.owners), w.by,
                           [[c["key"], c["family"], c["cls"], c["fit"], c["why"], c["how"]] for c in w.candidates]]
        used.extend(w.row_ids)
    boxes: Dict[str, Any] = {}
    box_owns: List[str] = []
    for c in claims:
        if c.area or c.family not in ("head", "rest", "accidental", "whole_rest"):
            continue
        bv = SO.box_verdict(c, owned, by_ord)
        if bv["verdict"] in ("refused", "contested"):
            boxes[c.key] = [bv["verdict"], [list(x) for x in bv["lost"]]]
        elif bv["verdict"] == "owns":
            box_owns.append(c.key)
    value = {"owned": sorted(o for o, w in owned.items() if w.state in ("decided", "merged")),
             "contested": sorted(o for o, w in owned.items() if w.state == "contested")}
    detail = {"strokes": strokes, "boxes": boxes, "census": SO.census(owned)}
    if ledger_census is not None:
        detail["page_ledger"] = ledger_census          # ROADMAP 2.284: what the page's one settle changed in this cell (flag OFF: absent)
    cf = _claim_final(ev, cell, claims, owned, by_ord)          # ROADMAP 2.277 (flag OMR_CLAIM_FINAL, default ON): None with it OFF
    if cf is not None:
        detail["claim_final"] = cf
    if _PL.enabled():
        detail["ink_consult"] = _ink_consult(ev, cell, claims, owned, by_ord, view["tiers"])     # ROADMAP 2.284 r5: the one consult's measure
    if shaped:
        # 2.238: which boxes own their ink (the precision rules' `owns`; flag OFF keeps the 2.205 detail byte-identical) and every veto
        detail["box_owns"] = sorted(box_owns)
        detail["vetoes"] = {k: [v.rule, v.rival_key, v.rival_family, v.row_id] for k, v in sorted((vetoes or {}).items())}
        used.extend(v.row_id for v in (vetoes or {}).values() if v.row_id)
    if arc_claims:
        # what the arc claim REFUSED, by kind: for each stroke the arc owns, the other families that also stood on it (a detector box of that
        # family claimed it) and the stroke's own kind (a horizontal / curve one is what a beam or hook reader would have taken)
        cen = detail["census"]
        for o, w in owned.items():
            if w.family != "arc_trace":
                continue
            cen["arc_claim:strokes"] = cen.get("arc_claim:strokes", 0) + 1
            cen["arc_claim:kind:" + by_ord[o].kind] = cen.get("arc_claim:kind:" + by_ord[o].kind, 0) + 1
            rivals = {c["family"] for c in w.candidates if c["family"] != "arc_trace"}
            if not rivals:
                cen["arc_claim:no_other_claimant"] = cen.get("arc_claim:no_other_claimant", 0) + 1
            for f in rivals:
                cen["arc_claim:from:" + str(f)] = cen.get("arc_claim:from:" + str(f), 0) + 1
    if hairpin_claims:
        # 2.254 r2: what the hairpin claim took from whom (a beam box on an arm is the cause it answers)
        cen = detail["census"]
        for o, w in owned.items():
            if w.family != "hairpin_trace":
                continue
            cen["hairpin_claim:strokes"] = cen.get("hairpin_claim:strokes", 0) + 1
            for f in {c["family"] for c in w.candidates if c["family"] != "hairpin_trace"}:
                cen["hairpin_claim:from:" + str(f)] = cen.get("hairpin_claim:from:" + str(f), 0) + 1
    used_t = tuple(dict.fromkeys(u for u in used if u))
    if ledger_census is not None:
        # ROADMAP 2.284 r5 (provenance): the rows another cell's view filed (a neighbour's box, its register area) that the page's one settle used here
        # were read through THAT cell's Evidence; they enter this verdict's `considered`, not only its `used`
        ev.considered_from_another_frame(used_t)
    if not strokes:
        return Ruling(value=value, reason="no_claimant", used=used_t, detail=detail)
    if value["contested"]:
        return Ruling(value=value, reason="some_strokes_contested", used=used_t, detail=detail)
    return Ruling(value=value, reason="strokes_owned", used=used_t, detail=detail)


#: the owner families whose claim is the REGISTER's (an area / page-wide claim): a box refused only by them is the register's to refuse
#: (`claimed_by.consult`), not the 2.238 consult's
REGISTER_FAMILIES = frozenset(SO.AREA_OWNERS) | {"whole_rest"}


def box_says(ev: Evidence, box_key: str, verdict: Any = None) -> Tuple[str, Any, str]:
    """ROADMAP 2.238 (`OMR_OWNER_SHAPE`): what the reworked owner says of ONE head / rest / accidental box, for the precision rules:
    `("owns", None)`, `("refused", lost)` (its ink is another mark's, or not its class's shape, and not ONLY the register's), `("contested",
    lost)`, or `("silent", None)` (flag off, no verdict, no ink the owner can speak for, or refused by the register alone); third, the
    cell's `Q.STROKE_OWNER` verdict id (the decision's `used`)."""
    if not SO.owner_shape_enabled():
        return "silent", None, ""
    v = verdict
    if v is None:
        cell = ev.subject.at(Kind.CELL)
        v = ev.verdict(Q.STROKE_OWNER, subject=cell) if cell is not None else None
    d = getattr(v, "detail", None) or {}
    if "box_owns" not in d:
        return "silent", None, ""
    vid = str(getattr(v, "id", "") or "")
    if box_key in set(d.get("box_owns") or ()):
        return "owns", None, vid
    b = (d.get("boxes") or {}).get(box_key)
    if not b:
        return "silent", None, vid
    verdict, lost = b[0], b[1]
    if verdict == "refused":
        # Only a refusal the MOVED evidence made decides (the box carries a 2.238 veto). The 2.205 per-stroke fit alone refused 31 / 39
        # heads main keeps on the frozen sample, one of them a quarter Sean judged (Brahms glyph/5/0/2/3/2, "4"): it is no box-level shape
        # test, so it stays silent and the old rules decide (FINDINGS 2.238).
        if box_key not in (d.get("vetoes") or {}):
            return "silent", None, vid
        fams = {str(x[2]) for x in lost if x[1] in ("decided", "merged")}
        if fams and fams <= REGISTER_FAMILIES and not any(x[1] == "refused_claims" for x in lost):
            return "silent", None, vid
        return "refused", lost, vid
    return "contested", lost, vid


def veto_rule(ev: Evidence, box_key: str) -> str:
    """The 2.238 veto rule the owner applied to this box ("" none / flag off): a refusal the old rule's own consumer reads by its reason
    (2.145's rest written at the cluster reads `is_a_rest_shape`) is given that reason by the old rule, not `owner_refused`."""
    if not SO.owner_shape_enabled():
        return ""
    cell = ev.subject.at(Kind.CELL)
    v = ev.verdict(Q.STROKE_OWNER, subject=cell) if cell is not None else None
    e = ((getattr(v, "detail", None) or {}).get("vetoes") or {}).get(box_key)
    return str(e[0]) if e else ""


def masked(verdict) -> Dict[int, str]:
    """`{ordinal: "owned" | "contested"}` from a cell's `Q.STROKE_OWNER` verdict (None, abstained or flag off: `{}`). For the consumers."""
    if not enabled() or verdict is None or not isinstance(getattr(verdict, "value", None), dict):
        return {}
    v = verdict.value
    out = {int(o): "owned" for o in v.get("owned") or ()}
    out.update({int(o): "contested" for o in v.get("contested") or ()})
    return out
