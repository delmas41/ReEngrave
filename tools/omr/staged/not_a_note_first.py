"""ROADMAP 2.404 r2 -- A BOXED MARK THAT IS NOT A NOTE CLAIMS ITS INK BEFORE THE HEADS (STAGED GATHER; flag `OMR_NOT_A_NOTE_CLAIMS_FIRST`, built OFF).

    Sean 2026-12-08 (week plan): "we can move faster". Census 2.403: a mark that is not a note, written as one, is the largest single link of the red bars on
    both plates. CLAUDE section 3 (claim order): GATHER claims a mark's ink at the coarsest kind it is sure of; a later reader may MARK claimed ink, never TAKE it.
    benchmarks/not-a-note-first-2026-12/FINDINGS.md (rounds 1 and 2).

CAUSE (round 1, the print of 12 census bars). In most of them the mark's OWN detector box is there -- an accidental box on the sharp the head reader took --
but a detector box is a READ, not a CLAIM: nothing on the page-wide pass claims a BOXED accidental's ink (`page_accidental_ink` reads only ink no accidental box
holds), so the page head claim (`page_heads.file_one_claims`) meets the ink first and takes it, the stroke owner hands it to "head", and the head box is written
as a note. LESSON: a box says where to look; until a reader CLAIMS the ink there, the next reader in the order takes it.

THE RULE, as a musician says it. A sharp, flat or natural the detector boxed, whose ink read on its own (the family reader, `accidental_family`) is that very
accidental, stands left of a note of its bar, and is the size of one accidental, is the accidental's ink before any notehead is read: the head reader may mark it,
never take it. NEVER: a real notehead's own oval -- a head the page head reader read whose oval holds ink besides the accidental's keeps every stroke it shares
with it (page-facts, 2026-12-02: touching ink is the note's); a solid head-sized blob; ink an earlier page-wide claim already holds; a cluster whose strokes read
as another kind than the box's class, or as no kind (rule 8: counted, never claimed); a mark with no note beside it in its bar.

WHAT IT FILES. One `Q.CLAIMED_AREA` row per claimed accidental on the page subject: value = the accidental box's glyph key; `owner` "accidental_ink" (the
accidental's own page ink, `page_accidental_ink.OWNER`: the head decider's one gate names it `claimed_by:accidental`, an accidental box never yields to it,
`ink_owner.OWN_KINDS`), `unit` "page_ink", `standing` "READ", `source` "not_a_note_first", `page_strokes` (the members), `owner_glyph` (the box it was read from),
`kind`, `extent` (the ink's page box). Which reader read it, the twin heads and the strokes a touching note kept are returned (and printed), not filed: no
consumer reads them. It carries no `area` rectangle: the cell settle has the accidental BOX itself (tier "accidental"), and a rectangle there
would hold the box against its own claim; the claim is obeyed BY INK at GATHER (the page head claim marks, never takes, `page_heads.file_one_claims`) and at
ADJUDICATE (the one gate, `ink_owner.ask`). It decides no meaning: the accidental's kind, owner and position stay the boxed accidental's own rows.

CLAIM ORDER: `claim_order.CLAIM_ORDER` entry `boxed_accidental_ink`, after `accidental_ink` (the unboxed accidentals) and before `page_heads`.

CONVENTION ASSUMED (page-facts "accidental"; `page_accidental_ink`): an accidental is drawn in its font's shape and stands at the left of the note it alters.
WHAT WOULD FALSIFY IT: a claimed cluster Sean calls a note (the control: Brahms p10 `glyph/10/0/6/2/6`, a real eighth under a flat box, is never claimed).
NOT CONFIRMED beyond the two plates.
"""
from __future__ import annotations

import os
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

DERIVED_CHECK = False
ENV = "OMR_NOT_A_NOTE_CLAIMS_FIRST"
OWNER = "accidental_ink"
UNIT = "page_ink"
SOURCE = "not_a_note_first"
#: a stroke is under the box (a seed of the family reader) by this share of its own box inside the detector box (`accidental_family.GROW_SHARE_MIN`)
SEED_SHARE_MIN = 0.15
#: the widest ink that is ONE accidental (spaces). OURS, NOT CONFIRMED beyond the two plates: a printed sharp is ~1.0 sp wide in the font and ~1.4 on Breitkopf's
#: heavy plate (Brahms p6 `glyph/6/1/10/1/7`), and an accidental fused with the head beside it is at least a head (1.3) plus a flat (0.6) wide. It only NARROWS.
ONE_WIDTH_MAX_SP = 1.8


def enabled() -> bool:
    """`OMR_NOT_A_NOTE_CLAIMS_FIRST` (ROADMAP 2.404 r2), built OFF: only an explicit 1/true/yes/on enables it (an OFF flag is an allow-list, so a typo never
    turns it on; at a landing it becomes the deny-list form, unset = ON)."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def _box(s: Any) -> Tuple[float, float, float, float]:
    x, y, w, h = s.box
    return float(x), float(y), float(x + w), float(y + h)


def boxed_accidentals(cells: Sequence[Any], local: Dict[int, Tuple[int, int]], detections: Dict[str, List[Any]]) -> List[Dict[str, Any]]:
    """Every detector `accidental*` box of the page (`key*` boxes are the key reader's), page px, twins from two padded cells folded by their rounded box:
    `{key, cls, type, box, conf}`. The box is where to look; the ink decides."""
    from . import accidental_family as AF
    from .record import Subject, glyph
    from .gather import _page_box
    cell_by_key = {}
    for c in cells:
        k = local.get(c.staff_index)
        if k is not None:
            cell_by_key[(c.page_index, k[0], k[1], c.measure_index)] = c
    out: List[Dict[str, Any]] = []
    seen = set()
    for ck, dets in detections.items():
        sub = Subject.from_key(ck)
        c = cell_by_key.get((sub.page, sub.system, sub.staff, sub.cell))
        if c is None:
            continue
        for gi, d in enumerate(dets):
            name = str(d.smufl_name)
            if not name.lower().startswith("accidental"):
                continue
            ty = AF.type_of_class(name)
            if ty not in AF.TYPES:
                continue
            pb = _page_box(c, d)
            if pb is None:
                continue
            fold = (ty,) + tuple(int(round(float(v) / 4.0)) for v in pb)
            if fold in seen:
                continue
            seen.add(fold)
            out.append({"key": glyph(sub.page, sub.system, sub.staff, sub.cell, gi).to_key(), "cls": name, "type": ty,
                        "box": tuple(float(v) for v in pb), "conf": float(getattr(d, "confidence", 0.0) or 0.0)})
    return sorted(out, key=lambda a: (a["box"][0], a["box"][1], a["key"]))


def solid_heads(strokes: Sequence[Any], sp: float) -> List[int]:
    """The strokes that are a solid head-sized blob whatever box stands on them (`page_accidental_ink.SOLID_HEAD_*`: an accidental's bowl is a ring). Pure."""
    from . import page_accidental_ink as PAI
    out = []
    for i, s in enumerate(strokes):
        if s.kind == "blob" and float(getattr(s, "area_sp2", 0.0) or 0.0) >= PAI.SOLID_HEAD_AREA_SP2 and float(getattr(s, "fill", 0.0) or 0.0) >= PAI.SOLID_HEAD_FILL:
            out.append(i)
    return out


def note_keeps(members: Sequence[int], heads: Sequence[Dict[str, Any]]) -> Tuple[List[int], List[str]]:
    """THE NEVER, by ink: a page head (`page_heads.read_one`) whose oval holds ink BESIDES this cluster is a real note the accidental touches; the strokes it
    shares with the cluster are the note's (page-facts 2026-12-02). A head whose oval lies wholly in the cluster is the accidental read a second time (the
    census bars) and keeps nothing. Returns `(strokes the notes keep, the twin heads' member boxes)`. Pure."""
    mem = set(int(m) for m in members)
    keep: List[int] = []
    twins: List[str] = []
    for h in heads:
        st = set(int(x) for x in (h.get("strokes") or ()))
        shared = st & mem
        if not shared:
            continue
        if st <= mem:
            twins.extend(str(k) for k in (h.get("members") or ()))
        else:
            keep.extend(sorted(shared))
    return sorted(set(keep)), sorted(set(twins))


def earlier_held(log: Any, pm: Any, page_sub: Any) -> List[int]:
    """The page strokes an EARLIER page-wide claim holds when this reader runs: a claim that names its page strokes (a slash, a rest, the unboxed accidentals, a word's
    letters ...) holds those; a READ `unit: area` claim (clef, key, meter, word, barline, bracket, the header column) holds the strokes whose centre stands in its
    rectangle (`page_accidental_ink.held_strokes`, the same rule the unboxed reader obeys). This reader's own rows are not read back. Reads rows, decides nothing."""
    from . import page_accidental_ink as PAI
    from .record import Q, Scope
    rects: List[Tuple[float, float, float, float]] = []
    ids: set = set()
    for r in log.rows(Q.CLAIMED_AREA, page_sub, scope=Scope.SELF_AND_DESCENDANTS):
        d = r.detail or {}
        if d.get("source") == SOURCE or d.get("standing", "READ") != "READ":
            continue
        v = r.value
        if d.get("unit") == "area" and isinstance(v, (list, tuple)) and len(v) == 4 and all(isinstance(x, (int, float)) for x in v):
            rects.append(tuple(float(x) for x in v))
        for o in d.get("page_strokes") or ():
            if isinstance(o, int):
                ids.add(int(o))
    return sorted(ids | PAI.held_strokes(pm.strokes, rects, (), ()))


def box_shapes(log: Any, page_sub: Any) -> Dict[str, str]:
    """`{box key: flat|natural|sharp}`: the corner-shape read of each accidental box's own ink (ROADMAP 2.190, `accidental_shape.classify`, filed at GATHER on the
    box's `Q.ACCIDENTAL_STAFF_POSITION` row as `detail.shape`, BEFORE the page-wide pass), only where both corners stand in a clear zone. Reads rows, decides nothing."""
    from .record import Q, Scope
    out: Dict[str, str] = {}
    for r in log.rows(Q.ACCIDENTAL_STAFF_POSITION, page_sub, scope=Scope.SELF_AND_DESCENDANTS):
        sh = ((r.detail or {}).get("shape") or {})
        if isinstance(sh, dict) and sh.get("shape") in ("flat", "natural", "sharp"):
            out[r.subject.to_key()] = str(sh["shape"])
    return out


def read_boxed(strokes: Sequence[Any], sp: float, accs: Sequence[Dict[str, Any]], heads: Sequence[Any], page_heads: Sequence[Dict[str, Any]],
               held: Sequence[int], barlines: Sequence[Dict[str, Any]] = (), shapes: Optional[Dict[str, str]] = None,
               trace: Optional[Dict[str, Any]] = None) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """The claim of every boxed accidental whose own ink reads as its class (module doc). `heads`: the detector's notehead boxes as `page_accidental_ink.Head`
    (the note beside); `page_heads`: the page head read's heads (`OneHeads.heads`: `strokes`, `members`); `held`: page strokes an earlier page claim holds;
    `shapes`: `{box key: flat|natural|sharp}` the box's own corner-shape read where it is in a clear zone (`box_shapes`).
    Returns the claims and the refusal-reason counts; `trace` (a dict), where given, is filled `{box key: why}` for every box. Pure: strokes and boxes in, dicts out."""
    from . import accidental_family as AF
    from . import page_accidental_ink as PAI
    reasons: Dict[str, int] = {}

    cur = {"key": None}

    def count(why: str) -> None:
        reasons[why] = reasons.get(why, 0) + 1
        if trace is not None and cur["key"] is not None:
            trace[cur["key"]] = why

    held_set = set(int(i) for i in held)
    blocked = set(solid_heads(strokes, sp)) | held_set
    out: List[Dict[str, Any]] = []
    taken: set = set()
    for a in accs:
        cur["key"] = a["key"]
        box = a["box"]
        shares = []
        for i, s in enumerate(strokes):
            sh = PAI.share_inside(_box(s), box)
            if sh >= SEED_SHARE_MIN:
                shares.append((i, sh))
        if not shares:
            count("no_ink_in_box")
            continue
        spl = sp
        locs = [float(getattr(strokes[i], "staff_space_local", None) or 0.0) for i, sh in shares if sh >= 0.5]
        if locs and max(locs) > 0:
            spl = sorted(l for l in locs if l > 0)[len([l for l in locs if l > 0]) // 2]      # the mark's own staff space (page-facts: measure locally)
        ext = AF.ink_members_and_extent(box, strokes, shares, spl, sorted(blocked | taken))
        mem = sorted(int(m) for m in ext["members"])
        if not mem:
            count("no_free_ink")
            continue
        all_st, idx = AF._expanded(strokes, mem)
        t = AF.read_type(all_st, idx, spl, ext["refused_vertical"])
        ty, shape = t["type"], (shapes or {}).get(a["key"])
        # THE KIND IS THE COARSEST ONE THE INK IS SURE OF: an accidental. Which accidental stays the box family's question (ADJUDICATE). The ink must read as AN
        # accidental to at least one reader of its own ink -- the family reader on the page strokes, or the box's own corner-shape read (`accidental_shape`,
        # filed at GATHER on its position row: it reads a sharp the scan fused into blobs that the stroke reader sees no upright in). Neither: counted, not claimed.
        if ty not in AF.TYPES and shape not in AF.TYPES:
            count("kind_unclear")
            continue
        ty = a["type"]
        ink_box = [float(v) for v in ext["box"]]
        w_sp, h_sp = (ink_box[2] - ink_box[0]) / spl, (ink_box[3] - ink_box[1]) / spl
        size_why = PAI.glyph_size_refusal(ty, w_sp, h_sp)
        if size_why:
            count("size:" + size_why)
            continue
        if w_sp > ONE_WIDTH_MAX_SP:
            # a SEED is not size-limited by the family reader (its growth is), so a sharp fused with the note beside it would otherwise read as one wide "sharp"
            count("size:too_wide")
            continue
        uprights = [m for m in mem if strokes[m].kind == "vertical" and AF.STEM_MIN_SP <= float(strokes[m].length_sp) <= AF.STEM_MAX_SP]
        if ty in ("sharp", "natural") and len(uprights) >= 2 and not PAI.bar_joins_stems([strokes[m] for m in mem], mem):
            count("two_stems_no_bar")            # two bare uprights the stroke map cut clean are a chord's stems, not a sharp's (`page_accidental_ink`)
            continue
        frac = AF.anchor_fraction(ty) or 0.5
        anchor_y = ink_box[1] + (ink_box[3] - ink_box[1]) * frac
        if PAI.note_of(ink_box, anchor_y, heads, spl, barlines, count) is None:
            continue
        keep, twins = note_keeps(mem, page_heads)
        mine = [m for m in mem if m not in set(keep)]
        if not mine:
            count("all_ink_a_notes")
            continue
        taken |= set(mine)
        if trace is not None:
            trace[a["key"]] = "claimed"
        out.append({"key": a["key"], "cls": a["cls"], "type": ty, "members": mine, "kept_by_note": keep, "twin_heads": twins,
                    "box": [round(v, 1) for v in ink_box], "ink_reads": {"strokes": t["type"], "shape": shape}, "w_sp": round(w_sp, 2), "h_sp": round(h_sp, 2)})
    reasons["claimed"] = len(out)
    return out, reasons


def gather_not_a_note_first(log: Any, pws: Any, cells: Sequence[Any], local: Dict[int, Tuple[int, int]], detections: Dict[str, List[Any]], pm: Any,
                            one_heads: Any = None, *, file: bool = True, progress: bool = False) -> Optional[Tuple[List[Dict[str, Any]], Dict[str, int]]]:
    """ROADMAP 2.404 r2 (flag `OMR_NOT_A_NOTE_CLAIMS_FIRST`, built OFF), STAGED GATHER, on the page-wide pass after the unboxed accidentals and BEFORE the page
    head claim. Files one claim per boxed accidental (module doc). `file=False` reads only. Returns `(claims, reasons)`, or None with the flag off / no page map."""
    if not enabled() or pm is None or not getattr(pm, "strokes", None):
        return None
    from . import record as R
    from . import page_accidental_ink as PAI
    from .record import Q, READERS
    from .gather import FRAME_PAGE
    t0 = time.time()
    p = int(getattr(pws.page, "page_index", 0))
    sub = R.page(p)
    heads, _boxed, _reads = PAI._detector_reads(cells, local, detections)
    held = earlier_held(log, pm, sub)
    accs = boxed_accidentals(cells, local, detections)
    found, reasons = read_boxed(pm.strokes, float(pm.sp), accs, heads, list(getattr(one_heads, "heads", None) or ()), sorted(held),
                                getattr(pm, "barlines", None) or (), shapes=box_shapes(log, sub))
    if file:
        for c in found:
            log.observe(sub, Q.CLAIMED_AREA, c["key"], reader=READERS.CV_NOT_A_NOTE_FIRST, frame=FRAME_PAGE, owner=OWNER, unit=UNIT, standing="READ",
                        source=SOURCE, how="boxed_accidental_own_ink", kind=c["type"], cls=c["cls"], page_strokes=list(c["members"]), owner_glyph=c["key"],
                        extent=list(c["box"]), w_sp=c["w_sp"], h_sp=c["h_sp"])
    if progress:
        print("  gather not-a-note-first p%s: %d boxed accidentals, %d claimed (%d over a head read twice), refusals %s, %s s"
              % (p, len(accs), len(found), sum(1 for c in found if c["twin_heads"]), {k: v for k, v in reasons.items() if k != "claimed"},
                 round(time.time() - t0, 2)))
    return found, reasons
