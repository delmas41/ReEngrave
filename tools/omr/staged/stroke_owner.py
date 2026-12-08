"""ROADMAP 2.205 -- the shared ink map, STEP 5 (moved forward): ONE OWNER PER STROKE (flag `OMR_STROKE_OWNER`, default ON since 2026-10-26, needs
`OMR_STROKE_MAP` in the gather). STAGED ADJUDICATE, PURE: this module imports nothing from the pipeline. `adjudicators/stroke_owner.py`
(`adjudicate_stroke_owner`) is its stage: it hands in the cell's strokes (`Q.STROKE`), the detector boxes with the strokes each stands on
(`Q.GLYPH_STROKES`) and the register's area claims (`Q.CLAIMED_AREA`), and records what `own_strokes` returns, one verdict per stroke.

THE CAUSE (benchmarks/shared-ink-map-2026-10/FINDINGS.md, 2.205 section): the stroke map measures every piece of ink, but nothing said whose
it was, so the first two consumers (2.202 beams, 2.204 stems) read a sharp's crossbar, a notehead fused to its ledger and a slur's thin start
as beams and flags. A stroke's ROLE (beam, hook, stem) describes ANY dark stroke of that shape; who OWNS it has to be settled first.

THE ORDER OF CLAIMANTS (Sean 2026-10-25, "ownership before consumers"; the reading order of 2026-10-16, notehead first) --

  tier 0  the register's AREA claims (clef, key signature, meter, the header column; `Q.CLAIMED_AREA`, unit `area`): a convention says
          nothing else is printed there, so a stroke whose centre stands in one is that claim's (no shape test: the area IS the evidence)
  tier 1  noteheads, and ledger lines (the ledger names the owner, page-facts section 3): their blob strokes
  tier 2  accidentals (one family, `accidental*` and `key*`, Sean 2026-10-22)
  tier 3  arcs (slur, tie) and hairpins
  tier 4  dynamics, text, articulations, ornaments, dots
  tier 5  rests
  then    stems, beams, flags (2.202, 2.204) read only the strokes NO tier claimed: they are consumers, never claimants

A stroke's claimants are the boxes of those families that hold at least `COVER_SHARE_MIN` of its ink (`Q.GLYPH_STROKES`, the register's one
cut), the area claims its centre stands in, and ATTACHED strokes (below). Then, once per stroke:

  no claimant                 -> UNCLAIMED: the consumers read it
  an area claim               -> DECIDED, the area's owner (tier 0)
  one family whose shape fits -> DECIDED, that family (several boxes of it: MERGED, 2.186's rule -- the family is decided; WHICH box is
                                 2.186's question and is never answered here)
  claimants, none fits        -> REFUSED CLAIMS, the stroke left to the consumers: a box standing on ink that is not its shape (a block rest's
                                 box on a stem, a dynamic's box over a beam) owns nothing; the box-side rules read the refusal (this is where
                                 the old pair rules land, `box_verdict`)
  two families fit            -> the stroke's own shape decides when it CLEARLY fits exactly one (`clear` vs `could`; the measured fields
                                 are named in `why`); else CONTESTED: abstained, both candidates kept in claim order, counted, and no
                                 consumer may use it as a witness (rule 8: a contested stroke never becomes "no beam" or "no stem")

So the claim order decides two things only: the area claims stand first, and the consumers stand last. Between the box tiers it is the order
the candidates are LISTED in (an INFER collapse, later, may choose only among them); it never picks a winner (no confidence branch across
families -- plan section 4). One more place it acts: a stroke a head owns is never an accidental's ATTACHED stroke (2.201's `blocked`).

ATTACHED STROKES. A stroke only partly inside a mark's box (at least `ATTACH_SHARE_MIN`) that touches at least `ATTACH_MIN_TOUCHES` strokes
the mark already owns joins the mark: a sharp's crossbar that runs on into the note's stem ties the sharp's two stems together, so it is the
sharp's. Structural (what the stroke connects), not a number on the stroke -- and only a stroke the mark's shape admits (`shape_fit` not
`no`): a stem touching both halves of a head the staff-line erase split is still the note's stem.

THE SHAPES (`shape_fit`). A convention prior per family on the stroke's own fields, in staff spaces; none tuned to a count. `clear` = the
family's printed shape; `could` = a piece the family can leave on these plates (Litolff merges, Breitkopf shatters); `no` = never that
family's. The sizes are engraving sizes (a notehead ~1.3 x 1.0; a ledger ~2 long and as thin as a staff line; an accidental's stem at most
3.7 -- 2.201's measured STEM_MAX_SP; a beam at least 0.5 thick -- 2.202's measured BEAM_MIN_THICKNESS_SP; a quarter rest ~3 tall -- 2.71).
CONVENTION ASSUMED; WHAT WOULD FALSIFY IT: a plate whose heads, accidentals or rests are printed outside these sizes (then the family's
strokes fall to `no` and the consumers read them: the counts in the lane report show it). NOT CONFIRMED by Sean: nothing here READs.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

ENV = "OMR_STROKE_OWNER"

#: A box COVERS a stroke when at least this share of the stroke's ink lies inside it (`stroke_map.COVER_SHARE_MIN`, the register's cut).
COVER_SHARE_MIN = 0.5
#: A stroke partly inside a mark's box (at least this share) that touches >= `ATTACH_MIN_TOUCHES` strokes the mark owns joins the mark.
ATTACH_SHARE_MIN = 0.15
ATTACH_MIN_TOUCHES = 2

#: the claimant tiers, in convention order (module doc). Consumers are not here.
TIERS: Tuple[Tuple[str, ...], ...] = (
    ("clef", "meter", "key_signature", "leading_column", "arc_trace", "barline", "word", "bracket", "hairpin_trace"),   # 2.221: page-wide READ words / brackets (flags OFF: no row)
    # ROADMAP 2.254 r2 (flag `OMR_HAIRPIN_REACH`, default OFF; no claim with the flag OFF): a CV hairpin read claims its arms page-wide, beside the arcs.
    # ROADMAP 2.230 m1 (flag `OMR_WHOLE_REST_HANGS`, default ON; no box has this family with the flag OFF): a whole rest is READ by its block shape and
    # CLAIMS its ink BEFORE the heads (Sean 2026-10-29: "We just need to be able to read it and claim the ink"), so a head box standing on
    # it owns nothing and no later reader (beam, stem, flag) may take it. Not an area: the claimed stroke must fit the block shape.
    ("whole_rest",),
    ("head", "ledger"),
    ("accidental",),
    ("arc", "hairpin"),
    ("dynamic", "mark", "dot", "text"),
    ("rest",),
)
CONSUMERS = ("stem", "beam", "flag")
AREA_OWNERS = TIERS[0]
STATES = ("unclaimed", "decided", "merged", "refused_claims", "contested")


ENV_WHOLE_REST = "OMR_WHOLE_REST_HANGS"


def whole_rest_claims() -> bool:
    """`OMR_WHOLE_REST_HANGS` (ROADMAP 2.230 m1), default ON (Sean 2026-10-29); `0/false/no/off` or empty disables."""
    import os
    return os.environ.get(ENV_WHOLE_REST, "1").strip().lower() not in ("0", "false", "no", "off", "")


def family_of(cls: str, category: Optional[str] = None) -> Optional[str]:
    """The ownership family of a detector class (SMuFL names). None = not a mark (the staff, a brace): never a claimant."""
    lc = str(cls or "").lower()
    if lc.startswith("notehead"):
        return "head"
    if lc.startswith("ledger"):
        return "ledger"
    if lc.startswith("accidental") or lc in ("keyflat", "keynatural", "keysharp"):
        return "accidental"
    if lc in ("slur", "tie"):
        return "arc"
    if "hairpin" in lc:
        return "hairpin"
    if lc.startswith("dynamic"):
        return "dynamic"
    if lc == "restwhole" and whole_rest_claims():
        return "whole_rest"
    if lc.startswith("rest"):
        return "rest"
    if lc.startswith("clef"):
        return "clef"
    if lc.startswith("timesig"):
        return "meter"
    if lc.startswith("flag"):
        return "flag"
    if lc == "beam":
        return "beam"
    if lc == "stem":
        return "stem"
    if lc in ("augmentationdot", "repeatdot"):
        return "dot"
    if lc.startswith(("tuplet", "segno", "coda", "fingering")):
        return "text"
    if lc in ("staff", "brace", "bracket") or lc.startswith("barline"):
        return None
    if (category or "") == "ornament" or lc.startswith(("artic", "fermata", "ornament", "keyboard", "strings", "caesura", "arpeggiato")):
        return "mark"
    return None


@dataclass(frozen=True)
class Ink:
    """One stroke as ownership reads it: the `Q.STROKE` row's fields (lengths in staff spaces, box in canonical cell px)."""
    ordinal: int
    kind: str                                     # vertical / horizontal / curve / blob
    box: Tuple[float, float, float, float]        # x, y, w, h
    length: float
    thickness: float
    area: float
    space_px: float
    touches: Tuple[Tuple[int, float], ...] = ()
    row_id: str = ""
    angle: float = 0.0                            # principal axis, degrees (0 horizontal, 90 vertical)
    cut: str = ""                                 # ROADMAP 2.260a M0 (OMR_STROKE_CUT_FACT): cell-crop edges the ink reaches, letters "tblr"; "" = none / not filed

    @property
    def w_sp(self) -> float:
        return self.box[2] / self.space_px if self.space_px > 0 else 0.0

    @property
    def h_sp(self) -> float:
        return self.box[3] / self.space_px if self.space_px > 0 else 0.0


@dataclass(frozen=True)
class Claim:
    """A claimant: a detector box (`key` = its glyph subject key, `cls` its class) with the strokes it covers / partly covers, or a register
    area claim (`area` True; `covers` = the strokes whose centre stands in it)."""
    key: str
    family: str
    cls: str = ""
    covers: Tuple[int, ...] = ()
    partial: Tuple[Tuple[int, float], ...] = ()
    row_id: str = ""
    area: bool = False
    #: ROADMAP 2.290 step 4 (flag `OMR_PAGE_HEAD_LEDGER`): a PAGE HEAD's claim -- an area-like claim (`how` "area": it is on the page ledger) at the HEAD tier
    #: whose strokes are its oval's (`page_heads.file_one_claims`); `members` = the glyph keys of the boxes that are this one head. Its strokes still take the
    #: head's shape test, and its member boxes own with it as ONE owner (`_settle`). () on every other claim.
    members: Tuple[str, ...] = ()
    #: ROADMAP 2.378 stage 2: the `reader` string of the claim row this claim was made from ("" = a detector box, or a fixture): with the key and the family, how the
    #: settle names the claimant in `claim_order.CLAIM_ORDER` (the clef page-wide read or the clef slot; the key claim or the key object). Read only by `claim_order.claimant_of`.
    reader: str = ""


# ── the shapes ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
HEAD_MAX_W_SP = 3.0          # a head 1.3 wide; fused to its ledger (~2.2) it is still the head's blob
HEAD_MAX_H_SP = 1.6
HEAD_MIN_AREA_SP2 = 0.25     # a filled head ~1.0 sp^2; a hollow head's ring ~0.5
HEAD_CLUSTER_MAX_H_SP = 3.4  # up to three heads of a chord stacked a step apart (~1 sp each, overlapping)
LEDGER_MAX_THICK_SP = 0.35   # a ledger is as thin as a staff line (~0.12-0.2); a beam is >= 0.5 (2.202)
LEDGER_MAX_LEN_SP = 3.5
ACC_STEM_MAX_SP = 3.7        # 2.201 STEM_MAX_SP
ACC_BAR_MAX_LEN_SP = 1.8     # a sharp's crossbar / a natural's square side ~1.0-1.3
ACC_BLOB_MAX_W_SP = 1.4
ACC_BLOB_MAX_H_SP = 2.2
ARC_MAX_THICK_SP = 0.5       # 2.202: an arc / hairpin remnant is 0.06-0.44, a beam >= 0.55
LETTER_MAX_LEN_SP = 3.0      # a dynamic letter's longest stroke
MARK_MAX_AREA_SP2 = 0.8      # a dot, a staccato, a fermata's dot
MARK_MAX_LEN_SP = 2.5        # a fermata's arc, a tenuto
#: a rest's longest stroke. 2.71's measured cut between a plain rest (2.8-3.1 sp) and a slashed stem boxed as a rest (4.5):
#: `family_precision.REST_SLASHED_MIN_HEIGHT_SPACES`. Measured 2.205 (owner_shape_sizes.py): the verticals under KEPT quarter / eighth rests
#: reach 3.44 (Litolff p95) / 3.0 (Brahms p95) -- an earlier 3.4 here refused 31 of them.
REST_MAX_LEN_SP = 3.8
REST_BLOCK_MAX_W_SP = 1.6    # a whole / half rest block ~1.1 x 0.5
#: ... a block is half a space thick nominally; MEASURED 2.205 (owner_shape_sizes.py, the blobs under KEPT whole / half rest boxes): median
#: 0.76, p95 0.88 sp on both plates (the convention's 0.75 refused 455 / 170 of them); a filled head's blob is 1.24-1.32 at the median.
#: 1.0 sits in that gap. A cut measured on our two plates: it only refuses a CLAIM (the box verdict is recorded, nothing acts on it).
BLOCK_MAX_H_SP = 1.0
#: a tremolo slash: a thick diagonal (Sean 2026-10-15) crossing a stem -- thickness at least a beam's minus its spread, 15-60 degrees
SLASH_MIN_THICK_SP = 0.35
#: ... and a LINE, not an oval: length / thickness at least this (a tilted head oval is ~1.5; a slash 1.5 x 0.45 is 3.3). Measured 2.205:
#: without it, real chord heads beside their stem were read as slashes (56 / 204 head-box strokes on the two plates)
SLASH_MIN_ASPECT = 2.5
SLASH_MIN_ANGLE = 15.0
SLASH_MAX_ANGLE = 60.0
#: the block rests (2.33b): their printed shape has NO vertical stroke, so a vertical under a whole / half rest box is never the rest's
BLOCK_RESTS = ("restwhole", "resthalf", "resthbar")


def shape_fit(family: str, s: Ink, cls: str = "", *, crosses_a_stem: bool = False, touches_a_head: bool = False,
              touches_a_note: bool = False, acc_bar_clear_of_note: bool = False) -> Tuple[str, str]:
    """`("clear" | "could" | "no", why)`: does stroke `s` fit the printed shape of `family` (`cls` refines rests)? The `why` names the fields.

    `crosses_a_stem`: the stroke touches a vertical stroke that runs on past both its sides (a slash across a stem, not a head beside it);
    `touches_a_head`: the stroke touches a stroke an EARLIER tier gave to a head (the claim order: a rest never touches a note -- 2.150b,
    `rest_stroke_into_a_head`; 2.33c, `rest_has_a_stem`); `touches_a_note`: it touches a head's stroke or a vertical stroke that touches one
    (the note's stem) -- a dynamic letter / text is printed clear of the notes (CONVENTION ASSUMED, 2.205 milestone: a Litolff flag boxed
    `dynamicF` took the flag from its eighth; WHAT WOULD FALSIFY IT: a letter printed touching a stem -- then the stroke is the consumers'
    as it is today, never invented into a flag by this rule)."""
    k, L, t, a, w, h = s.kind, s.length, s.thickness, s.area, s.w_sp, s.h_sp
    dims = "kind=%s len=%.2f thick=%.2f area=%.2f w=%.2f h=%.2f" % (k, L, t, a, w, h)
    if family in AREA_OWNERS:
        return "clear", "area:" + dims
    if family == "head":
        if (crosses_a_stem and k != "vertical" and t >= SLASH_MIN_THICK_SP and SLASH_MIN_ANGLE <= abs(s.angle) <= SLASH_MAX_ANGLE
                and t > 0 and L / t >= SLASH_MIN_ASPECT):
            # Sean 2026-10-15: "never oval - always thick diagonal lines" crossing one stem (page-facts section 1): never a head
            return "no", "tremolo_slash_across_a_stem:" + dims
        if k == "blob" and w <= HEAD_MAX_W_SP and h <= HEAD_MAX_H_SP:
            return ("clear" if a >= HEAD_MIN_AREA_SP2 else "could"), "head_blob:" + dims
        if k == "horizontal" and w <= HEAD_MAX_W_SP and h <= HEAD_MAX_H_SP:
            # a filled head's lens the horizontal opening kept (thick), or a ledger rung through the head (thin)
            return ("clear" if t > LEDGER_MAX_THICK_SP else "could"), ("head_lens:" if t > LEDGER_MAX_THICK_SP else "rung_in_head:") + dims
        if k in ("blob", "horizontal") and w <= HEAD_MAX_W_SP and h <= HEAD_CLUSTER_MAX_H_SP:
            # two or three heads of a chord fused into one piece (a second, a cluster -- 2.202 tile 5, 1.16 sp thick): head ink, but
            # which head is not this question
            return "could", "head_cluster:" + dims
        if k == "curve" and L <= 2.0:
            return "could", "head_outline_piece:" + dims
        return "no", "not_a_head_piece:" + dims
    if family == "ledger":
        if k == "horizontal" and t <= LEDGER_MAX_THICK_SP and L <= LEDGER_MAX_LEN_SP:
            return "clear", "ledger_rung:" + dims
        if k == "blob" and w <= HEAD_MAX_W_SP and h <= HEAD_MAX_H_SP:
            return "could", "rung_fused_to_head:" + dims
        return "no", "not_a_rung:" + dims
    if family == "accidental":
        if k == "vertical":
            return ("clear", "acc_stem:" + dims) if L <= ACC_STEM_MAX_SP else ("no", "longer_than_an_acc_stem:" + dims)
        if k == "horizontal":
            # 2.202f (Sean's round-3 tile 5, Litolff p6 1/8/10/5: a blotted beam boxed `accidentalSharp` at 0.48 took the 3.6-sp beam as its
            # "bar" and the eighth lost its beam): an accidental is printed CLEAR of its note, to the left of the head. A bar longer than an
            # accidental's that also runs into a note (its head or its stem) is the note's ink, never the accidental's.
            # Acts only with `acc_bar_clear_of_note` (the 2.202 path, `OMR_BEAMS_FROM_STROKES`: it lands with the beam reader it serves).
            if acc_bar_clear_of_note and L > ACC_BAR_MAX_LEN_SP and touches_a_note:
                return "no", "acc_bar_runs_into_a_note:" + dims
            return ("clear" if L <= ACC_BAR_MAX_LEN_SP else "could"), "acc_bar:" + dims
        if k == "blob":
            return ("clear" if w <= ACC_BLOB_MAX_W_SP and h <= ACC_BLOB_MAX_H_SP else "could"), "acc_body:" + dims
        return ("could" if L <= 2.0 else "no"), "acc_curve:" + dims
    if family in ("arc", "hairpin"):
        if k == "curve":
            return "clear", "arc_curve:" + dims
        if k == "horizontal" and t < ARC_MAX_THICK_SP:
            return "clear", "thin_line:" + dims
        # an arc's box is mostly paper over other marks (plan section 2.3): it claims only its own line, never a blob it passes over
        return "no", "not_an_arc_piece:" + dims
    if family in ("dynamic", "text"):
        if touches_a_note:
            return "no", "letter_ink_runs_into_a_note:" + dims
        if L > LETTER_MAX_LEN_SP and k != "blob":
            return "no", "longer_than_a_letter:" + dims
        return ("clear" if k in ("blob", "curve") else "could"), "letter_piece:" + dims
    if family in ("mark", "dot"):
        if k == "blob" and a <= MARK_MAX_AREA_SP2:
            return "clear", "small_mark:" + dims
        if k in ("curve", "horizontal") and L <= MARK_MAX_LEN_SP and t < ARC_MAX_THICK_SP:
            return "could", "mark_line:" + dims
        return "no", "not_a_small_mark:" + dims
    if family == "whole_rest":
        # ROADMAP 2.230 m1: ONE block, no vertical stroke, thinner than a head's blob. The staff lines are already erased from the strokes, so
        # "never touches two lines" is measured here as the stroke's own height against `BLOCK_MAX_H_SP` (measured 2.205 on the blobs under
        # kept whole/half rest boxes: median 0.76, p95 0.88; a filled head's blob 1.24-1.32). A cut measured on two plates: it may only
        # CLAIM, never decide a value (the stroke goes to the head tier when it does not fit).
        if k in ("blob", "horizontal") and h <= BLOCK_MAX_H_SP and w <= REST_BLOCK_MAX_W_SP:
            return "clear", "whole_rest_block:" + dims
        return "no", "not_a_whole_rest_block:" + dims
    if family == "rest":
        block = str(cls or "").lower() in BLOCK_RESTS
        if touches_a_head:
            return "no", "rest_ink_runs_into_a_head:" + dims
        if block:
            # a whole / half rest is one block, half a space thick, hanging from / sitting on ONE line (2.33a: a box spanning a whole space
            # is a notehead's shape); it has no vertical stroke (2.33b/c)
            if k == "vertical":
                return "no", "block_rest_has_no_vertical:" + dims
            if k in ("blob", "horizontal") and h <= BLOCK_MAX_H_SP and w <= REST_BLOCK_MAX_W_SP:
                return "clear", "rest_block:" + dims
            return "no", "not_a_rest_block:" + dims
        if k == "vertical":
            if block:
                return "no", "block_rest_has_no_vertical:" + dims
            # a quarter / eighth rest's own slanted stroke reads as a short vertical (2.33b: 6 of 8 "rest has a stem" were real rests)
            return ("could", "rest_stroke:" + dims) if L <= REST_MAX_LEN_SP else ("no", "longer_than_a_rest:" + dims)
        if k == "blob":
            return ("clear", "rest_body:" + dims) if h <= REST_MAX_LEN_SP else ("no", "taller_than_a_rest:" + dims)
        if k == "horizontal":
            if t >= ARC_MAX_THICK_SP and L > REST_BLOCK_MAX_W_SP:
                return "no", "a_beam_not_a_rest_block:" + dims
            return "could", "rest_block:" + dims
        return ("could" if L <= REST_MAX_LEN_SP else "no"), "rest_curve:" + dims
    return "no", "not_a_claimant:" + family


# ── the decision, pure ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Ownership:
    """One stroke's owner, as `own_strokes` decides it."""
    ordinal: int
    state: str                                    # one of STATES
    family: Optional[str] = None                  # the owner family (decided / merged)
    owners: Tuple[str, ...] = ()                  # the claim keys of that family
    candidates: Tuple[Dict[str, object], ...] = ()   # every claimant, in claim order: key, family, cls, fit, why, how, row
    by: str = ""                                  # single / area / shape / attach / ""
    row_ids: Tuple[str, ...] = ()                 # the claim rows the verdict used

    @property
    def claimed(self) -> bool:
        """A consumer must NOT read this stroke: a mark owns it, or it is contested. A refused claim leaves it to the consumers."""
        return self.state in ("decided", "merged", "contested")


def _crosses_a_stem(s: Ink, by_ord: Dict[int, Ink]) -> bool:
    """`s` touches a vertical stroke that runs on at least a quarter space past BOTH its top and its bottom, and stands in its MIDDLE (at
    least a quarter space in from both its ends): a slash ACROSS a stem, never a head standing BESIDE one."""
    if s.kind == "vertical" or s.space_px <= 0:
        return False
    q = 0.25 * s.space_px
    x0, x1 = s.box[0], s.box[0] + s.box[2]
    y0, y1 = s.box[1], s.box[1] + s.box[3]
    for j, _c in s.touches:
        v = by_ord.get(j)
        if v is None or v.kind != "vertical":
            continue
        vx = v.box[0] + v.box[2] / 2.0
        if v.box[1] <= y0 - q and v.box[1] + v.box[3] >= y1 + q and x0 + q <= vx <= x1 - q:
            return True
    return False


def _settle(o: int, cand: Dict[int, List[Dict[str, object]]], tier_index: Dict[str, int]) -> Ownership:
    """One stroke's ownership from its candidates (already in claim order). See the module doc for the table."""
    cs = cand[o]
    if not cs:
        return Ownership(o, "unclaimed")
    rows = tuple(dict.fromkeys(str(c["row"]) for c in cs if c["row"]))
    # ROADMAP 2.365 (`OMR_BEAM_INK_NOT_HELD`): a claim refused because the stroke is a beam's ink (`BEAM_WHY`) does not stand first, even an area's;
    # with the flag OFF no candidate carries that word and this is `cs[0]`
    standing = [c for c in cs if not str(c.get("why", "")).startswith(BEAM_WHY)]
    if not standing:
        return Ownership(o, "refused_claims", candidates=tuple(cs), by="beam", row_ids=rows)
    first = standing[0]
    if first["how"] == "area" and tier_index[str(first["family"])] == 0:
        return Ownership(o, "decided", str(first["family"]), (str(first["key"]),), tuple(cs), "area", rows)
    fits = [c for c in cs if c["fit"] != "no"]
    if not fits:
        return Ownership(o, "refused_claims", candidates=tuple(cs), by="shape", row_ids=rows)
    fams = list(dict.fromkeys(str(c["family"]) for c in fits))
    pick = fams[0] if len(fams) == 1 else None
    if pick is None:
        clear = list(dict.fromkeys(str(c["family"]) for c in fits if c["fit"] == "clear"))
        pick = clear[0] if len(clear) == 1 else None
    if pick is None:
        return Ownership(o, "contested", candidates=tuple(cs), row_ids=rows)
    keys = tuple(dict.fromkeys(str(c["key"]) for c in fits if c["family"] == pick))
    how = "single" if len(cs) == 1 else "shape"
    if len(keys) > 1:
        # ROADMAP 2.290 step 4: a page head and the boxes that are its members are ONE head -- decided, owner the page head first, its members after it
        # (each member box still owns: `box_verdict`), never a twin. Any key outside the head (another head's box) keeps the stroke MERGED, counted.
        ph = [c for c in fits if c["family"] == pick and c.get("members")]
        if len(ph) == 1 and set(keys) <= set(ph[0]["members"]) | {str(ph[0]["key"])}:
            keys = (str(ph[0]["key"]),) + tuple(k for k in keys if k != str(ph[0]["key"]))
            return Ownership(o, "decided", pick, keys, tuple(cs), "page_head", rows)
    return Ownership(o, "merged" if len(keys) > 1 else "decided", pick, keys, tuple(cs), how, rows)


# ── ROADMAP 2.238: the BOX's shape, from the old rules' GATHER evidence (flag `OMR_OWNER_SHAPE`, default ON) ─────────────────────────────
ENV_SHAPE = "OMR_OWNER_SHAPE"


def owner_shape_enabled() -> bool:
    """`OMR_OWNER_SHAPE` (ROADMAP 2.238), default ON (Sean 2026-10-30 "Land"); an explicit 0/false/no/off disables."""
    import os
    return os.environ.get(ENV_SHAPE, "").strip().lower() not in ("0", "false", "no", "off")


@dataclass(frozen=True)
class Veto:
    """A claim whose BOX fails its class's shape on an old rule's GATHER evidence (2.238; benchmarks/rule-page/FINDINGS.md): it loses its
    claim on every stroke it covers (fit `no`, why `veto:<rule>`). `rival_key` / `rival_family` (optional) is the mark the same evidence
    names for that ink (the letter, the rest-shaped cluster, the rest box): it stands as a candidate with fit `clear` (how `named`).
    `rival_must_be_clear`: the veto holds only if the rival claim (a box of this cell) covers at least one CLEAR piece of its own family."""
    rule: str
    rival_key: str = ""
    rival_family: str = ""
    rival_cls: str = ""
    row_id: str = ""
    rival_must_be_clear: bool = False


def clear_keys(strokes: Sequence[Ink], claims: Sequence[Claim]) -> set:
    """The keys of the box claims that cover at least one stroke whose shape is CLEARLY their family's printed piece (`shape_fit`, with
    the stem-crossing test and no claim-order flags): the box has its class's shape somewhere in its ink."""
    by_ord = {s.ordinal: s for s in strokes}
    crossing = {o for o in by_ord if _crosses_a_stem(by_ord[o], by_ord)}
    out = set()
    for c in claims:
        if c.area:
            continue
        for o in c.covers:
            s = by_ord.get(o)
            if s is not None and shape_fit(c.family, s, c.cls, crosses_a_stem=o in crossing)[0] == "clear":
                out.add(c.key)
                break
    return out


#: the shape answers a rest box can never print (`shape_fit`): a straight stroke longer than any rest, a vertical under a block rest, a beam
REST_NEVER = ("longer_than_a_rest", "block_rest_has_no_vertical", "a_beam_not_a_rest_block")


def structural_vetoes(strokes: Sequence[Ink], claims: Sequence[Claim], already: Optional[Dict[str, Veto]] = None) -> Dict[str, Veto]:
    """2.238, structure only (no number beyond `shape_fit`'s convention sizes):

    * `rest_holds_a_stem` -- a rest box whose covered ink holds a stroke a rest can never print (`REST_NEVER`: a 4.5-sp straight stroke)
      JOINED to a piece it claims is on a note's stem, not a rest (Sean's 2.238 tile 4: a quarter-rest box on a half note and its stem,
      the old 2.150b margin 0.02 a near-tie). No rival: the stem is the consumers'.
    * `head_piece_on_a_rest` -- a head box with NO clear head piece that shares a covered stroke with a rest box that HAS a clear rest
      piece and is not itself vetoed is that rest's ink (a rest never touches a note; the claim order may give the head the shared ink only
      when the head has a head's shape). A vetoed rest is never a rival (Sean's 2.238 tile 11: a false quarter-rest box on a unison head,
      itself refused `rest_stroke_into_a_head`, took the head's ink and the eighth lost its beam).

    `already`: the vetoes the GATHER-row readers filed first (their boxes are not rivals here)."""
    by_ord = {s.ordinal: s for s in strokes}
    already = dict(already or {})
    out: Dict[str, Veto] = {}
    for r in claims:
        if r.family != "rest" or r.area or r.key in already:
            continue
        cov = set(r.covers)
        fits = {o: shape_fit("rest", by_ord[o], r.cls)[1].split(":")[0] for o in cov if o in by_ord}
        for o, why in fits.items():
            if why in REST_NEVER and any(j in cov and fits.get(j) not in REST_NEVER for j, _c in by_ord[o].touches):
                out[r.key] = Veto("rest_holds_a_stem")
                break
    vetoed = set(already) | set(out)
    clear = clear_keys(strokes, claims)
    rests = sorted((c for c in claims if c.family == "rest" and not c.area and c.key in clear and c.key not in vetoed), key=lambda c: c.key)
    for h in claims:
        if h.family != "head" or h.area or h.key in clear or not h.covers or h.key in already:
            continue
        mine = set(h.covers)
        for r in rests:
            if mine & set(r.covers):
                out[h.key] = Veto("head_piece_on_a_rest", r.key, "rest", r.cls, r.row_id)
                break
    return out


# ── ROADMAP 2.242 (flag `OMR_ACCIDENTAL_WHOLE`): an accidental yields ink a head or a flag box holds when the ink has THAT mark's shape ─────────
#: CAUSE (Sean's 2.241 order tiles 3 and 10): the accidental's shape test is SIZE ONLY (`shape_fit`: a blob up to 1.4 x 2.2 sp is `clear`; any
#: vertical up to 3.7 sp, any scrap), so it `clear`s on ink that is not accidental-shaped while the head box beside it is only `could` (a head
#: with a little ink under it: 1.86 sp tall against the 1.6 cap) -- and the flag, a consumer, never claims at all. It is not the ORDER (heads
#: already stand before accidentals, flags after by design) and, on tile 10, not the detector box being wrong in KIND only: that
#: `accidentalDoubleSharp` box is 2.2 x 2.6 sp, over twice its glyph. The class CANNOT be used to bound the ink (the detector's double-sharp
#: boxes hold naturals and sharps: 2.201, "the type is read from the strokes"; measured here: the Brahms boxes classed double sharp hold ink
#: 1.8x the glyph's height), so the two refusals below read the ink's own shape and its connections:
#:  * a BLOB whose median run is a head's body (`HEAD_BODY_THICK_SP`, the stroke map's `HEAD_BODY_SPACES`: a disk a head holds and a tie or an
#:    accidental's line does not) that a head box also covers and the head's shape does not refuse, is the head's;
#:  * ink that HANGS FROM A NOTE'S STEM -- a chain of strokes a flag box covers, touching a vertical longer than any accidental's own stem
#:    (`ACC_STEM_MAX_SP`, 2.201's measured 3.7) -- is the flag's.
HEAD_BODY_THICK_SP = 0.55


def accidental_yields(strokes: Sequence[Ink], claims: Sequence[Claim]) -> Dict[int, str]:
    """`{stroke ordinal: why}` for the strokes an accidental claim must not take (module note above). Pure; flag-gated by the caller."""
    by_ord = {s.ordinal: s for s in strokes}
    out: Dict[int, str] = {}
    head_cov = {o for c in claims if c.family == "head" and not c.area for o in c.covers}
    for o in head_cov:
        s = by_ord.get(o)
        if s is not None and s.kind == "blob" and s.thickness >= HEAD_BODY_THICK_SP and shape_fit("head", s)[0] != "no":
            out[o] = "yields_to_a_head_body"
    long_vert = {o for o, s in by_ord.items() if s.kind == "vertical" and s.length > ACC_STEM_MAX_SP}
    for c in claims:
        if c.family != "flag" or c.area:
            continue
        cov = {o for o in c.covers if o in by_ord}
        reach = {o for o in cov if any(j in long_vert for j, _ct in by_ord[o].touches)}
        todo = list(reach)
        while todo:
            o = todo.pop()
            for j, _ct in by_ord[o].touches:
                if j in cov and j not in reach:
                    reach.add(j)
                    todo.append(j)
        for o in reach:
            out.setdefault(o, "yields_to_a_flag_on_a_stem")
    return out


def accidental_not_whole(strokes: Sequence[Ink], claims: Sequence[Claim]) -> Dict[Tuple[str, int], str]:
    """2.242 r2 (Sean's tiles 2, 7, 11, 12: "Add shape and size"): `{(accidental box key, stroke ordinal): why}` for the ONE piece an accidental box
    stands on when that piece is not the SIZE of the box class's glyph (`stroke_map.accidental_ink_fits`, measured in the stroke's own local staff
    spaces). "One connected piece in the box" is the whole-mark claim; it must also look like the mark. Only a box whose covered non-vertical
    ink is exactly ONE blob is judged (a box over several pieces is the old fragment case, unchanged); a lone piece that fails is refused to
    that box (fit `no`), never relabelled. Pure; flag-gated by the caller."""
    from .stroke_map import accidental_ink_fits
    by_ord = {s.ordinal: s for s in strokes}
    out: Dict[Tuple[str, int], str] = {}
    for c in claims:
        if c.family != "accidental" or c.area or not c.cls:
            continue
        pieces = [by_ord[o] for o in dict.fromkeys(c.covers) if o in by_ord and by_ord[o].kind != "vertical"]
        if len(pieces) != 1 or pieces[0].kind != "blob":
            continue
        fits, why = accidental_ink_fits(c.cls, pieces[0].w_sp, pieces[0].h_sp)
        if not fits:
            out[(c.key, pieces[0].ordinal)] = why
    return out


# ── ROADMAP 2.382 (flag `OMR_FLAT_ON_A_HEAD_IS_ITS_STEM`, default ON since 2026-12-02): a flat never carries a notehead ────────────────────────────────────
#: CAUSE (lane 2.382 step 0, size-rules tile 9, Brahms p10 `glyph/10/0/6/2/4`): the detector drew an `accidentalFlat` box over an eighth note's
#: head, stem and flag (a down stem with its flag is a flat's shape: a vertical with a small bowl at its foot). The accidental's shape test is SIZE
#: only (a vertical up to 3.7 sp, a small blob), so it took the stem (3.56 sp) and the flag; 2.242's `accidental_yields` gave the head its own blob
#: but not what hangs from it (the stem is under the 3.7 cut, so it was no "long vertical" for the flag rule). The accidental box never asked
#: whether its ink is JOINED to a notehead.
#: THE RULE, as a musician says it (Sean 2026-12-02: *"A flat never carries a notehead."*; page-facts): a flat-shaped mark whose ink is joined to a
#: notehead's ink is that note's stem and flag, never an accidental; the flat claim lets go of every stroke that chain of ink reaches, and the
#: note's stem and flag are read as they would be had no flat been drawn there.
#: NEVER: a real flat standing as its own ink to the left of a head (its strokes touch no head's ink); a stroke the flat does not cover; a box of any
#: other accidental class (the ruling is about the flat, and the detector's classes are not trusted to tell a natural from a sharp -- 2.201).
#: "A notehead" here is a blob a head box holds that has a head's body (`HEAD_BODY_THICK_SP`, a disk a flat's bowl never is) -- the same ink
#: `accidental_yields` already gives the head; the joining is `Ink.touches`, never a box edge (Sean 2026-11-18).
ENV_FLAT_ON_HEAD = "OMR_FLAT_ON_A_HEAD_IS_ITS_STEM"
FLAT_ON_HEAD_WHY = "flat_on_a_head"
#: a horizontal this thick (staff spaces) among the strokes is a bar: a natural's or a sharp's (a staff line's piece is 0.06-0.12; our look at the
#: 18 flat boxes of the 20261127-night gather: the one natural touching its head had bars of 0.25-0.38, the 17 eighths none). Sean has not judged it.
FLAT_BAR_MIN_THICK_SP = 0.15


def flat_on_a_head_enabled() -> bool:
    """`OMR_FLAT_ON_A_HEAD_IS_ITS_STEM` (ROADMAP 2.382), default ON since 2026-12-02 (`0`/false/no/off switches it off)."""
    import os
    return os.environ.get(ENV_FLAT_ON_HEAD, "").strip().lower() not in ("0", "false", "no", "off")


def flat_on_a_head(strokes: Sequence[Ink], claims: Sequence[Claim]) -> Dict[Tuple[str, int], str]:
    """`{(accidental-flat box key, stroke ordinal): why}`: the strokes a flat box covers that are joined by ink (through strokes of its own cover,
    never through a head's body) to a head's body the same box also covers (module note above). Pure; flag-gated by the caller."""
    by_ord = {s.ordinal: s for s in strokes}
    body = {o for c in claims if c.family == "head" and not c.area for o in c.covers
            if o in by_ord and by_ord[o].kind == "blob" and by_ord[o].thickness >= HEAD_BODY_THICK_SP and shape_fit("head", by_ord[o])[0] != "no"}
    out: Dict[Tuple[str, int], str] = {}
    if not body:
        return out
    for c in claims:
        if c.family != "accidental" or c.area or str(c.cls) != "accidentalFlat":
            continue
        cov = {o for o in c.covers if o in by_ord}
        if not (cov & body):
            continue                       # the flat's box holds no head's body: nothing it carries
        reach = {o for o in cov if o not in body and any(j in body for j, _ct in by_ord[o].touches)}
        todo = list(reach)
        while todo:
            o = todo.pop()
            for j, _ct in by_ord[o].touches:
                if j in cov and j not in reach and j not in body:
                    reach.add(j)
                    todo.append(j)
        if any(by_ord[o].kind == "horizontal" and by_ord[o].thickness >= FLAT_BAR_MIN_THICK_SP for o in reach):
            continue                       # a bar across the strokes is a natural's or a sharp's, never a flat's (nor a stem's and flag's): not asked
        for o in reach:
            out[(c.key, o)] = FLAT_ON_HEAD_WHY
    return out


# ── ROADMAP 2.386 (flag `OMR_STEM_ON_ITS_HEAD_IS_NOT_AN_ACCIDENTAL`, default OFF): an accidental's box does not take a note's stem ─────────────────────
#: CAUSE (lane 2.386 step 0, out/print/stem-2386/notes.txt): the largest reason a printed stem is "not found" on the probe pages is that the stem's ink
#: is OWNED by an accidental claim, so the one beam count (which reads only free verticals) never sees it -- Sean's judged quarter Litolff p15
#: 1/2/1/5 (2.384 tile 21): a natural set tight against a chord, its detector box 3.5 sp wide over the next head's down stem. The accidental's shape
#: test takes ANY vertical up to 3.7 sp (`ACC_STEM_MAX_SP`); it never asks whether that upright is a note's stem. 2.382 answered it for a flat
#: ("A flat never carries a notehead"); the general case is the stem itself.
#: THE RULE, as a musician says it: a stem stands ON its notehead's edge -- rising from the head's right side or hanging from its left -- and runs on
#: away from it. An upright whose ink touches a notehead's body and that stands within the head's own width, running on past the head, is that note's
#: stem; an accidental's box over it does not take it. NEVER: an accidental's own upright standing to the LEFT of the head (beside it, not on it:
#: its centre lies outside the head body's ink), an upright that stops at the head (no free end past it: a natural's or a sharp's stroke that only
#: meets the head), a stroke not touching a head's body itself (the reach of 2.382 through the accidental's own ink is not taken here), or any other
#: family's claim. "A head's body" is 2.382's: a blob a head box holds with a head's thickness (`HEAD_BODY_THICK_SP`). Joining is by `Ink.touches`.
#: "Runs on past the head": the stem's far end at least `STEM_PAST_BODY_SP` beyond the body's own edge -- one staff space, the shortest stub the
#: count reads (a note's stem is about 3.5); a where-to-look number, never a value.
ENV_STEM_ON_HEAD = "OMR_STEM_ON_ITS_HEAD_IS_NOT_AN_ACCIDENTAL"
STEM_ON_HEAD_WHY = "stem_on_its_head"
STEM_PAST_BODY_SP = 1.0
#: the detector's accidental BOXES only: the page accidental-ink reader's area claim (2.285, `accidental_ink`) stands at tier 0 before the heads and
#: is settled by the claim order, not by a box's shape test -- not this rule's (owed).
STEM_ON_HEAD_FAMILIES = ("accidental",)


def stem_on_its_head_enabled() -> bool:
    """`OMR_STEM_ON_ITS_HEAD_IS_NOT_AN_ACCIDENTAL` (ROADMAP 2.386), default OFF (1/true/yes/on switches it on). ADJUDICATE (the stroke owner)."""
    import os
    return os.environ.get(ENV_STEM_ON_HEAD, "").strip().lower() in ("1", "true", "yes", "on")


def stem_on_its_head(strokes: Sequence[Ink], claims: Sequence[Claim]) -> Dict[Tuple[str, int], str]:
    """`{(accidental claim key, stroke ordinal): why}`: the uprights an accidental claim covers that stand on a head's body as its stem (module note
    above). Pure; flag-gated by the caller."""
    by_ord = {s.ordinal: s for s in strokes}
    body = {o for c in claims if c.family == "head" and not c.area for o in c.covers
            if o in by_ord and by_ord[o].kind == "blob" and by_ord[o].thickness >= HEAD_BODY_THICK_SP and shape_fit("head", by_ord[o])[0] != "no"}
    out: Dict[Tuple[str, int], str] = {}
    if not body:
        return out
    for c in claims:
        if c.family not in STEM_ON_HEAD_FAMILIES or c.area:
            continue
        for o in dict.fromkeys(c.covers):
            v = by_ord.get(o)
            if v is None or v.kind != "vertical":
                continue
            sp = v.space_px if v.space_px > 0 else 1.0
            vx = v.box[0] + v.box[2] / 2.0
            vt, vb = v.box[1], v.box[1] + v.box[3]
            for j, _ct in v.touches:
                if j not in body:
                    continue
                bx, by_, bw, bh = by_ord[j].box
                if not (bx <= vx <= bx + bw):
                    continue                    # beside the head, not on it: an accidental's own upright
                up = vt <= by_ - STEM_PAST_BODY_SP * sp and vx >= bx + bw / 2.0          # rises from the head's right half
                down = vb >= by_ + bh + STEM_PAST_BODY_SP * sp and vx <= bx + bw / 2.0   # hangs from its left half
                if up or down:
                    out[(c.key, o)] = STEM_ON_HEAD_WHY
                    break
    return out


# ── ROADMAP 2.365 (flag `OMR_BEAM_INK_NOT_HELD`, default ON since 2026-11-28): a beam's ink is not held by another mark's claim ──────────────────────────────
#: CAUSE (lane 2.365 step 0, the 20261127-night records): 30 real notes (Sean's tiles 3-8, 11, 14, 17, 19-22, 24 and 9 judged eighths) went unwritten
#: because the beam over their stems was held by a claim that never asked what a beam is -- an accidental box's ATTACHED stroke (the attached pass
#: skipped 2.202f), a head box over a short beam piece, a word's or a dynamic's AREA (tier 0, no shape test; the word "Lh" was OCR reading the beam),
#: or a page-wide arc trace that ran along the beam. The beam count then rightly refused "no beam" over claimed ink (rule 8) and the notes stayed
#: quarter-or-eighth.
#: THE RULE, as a musician says it: a beam is one thick straight stroke that joins the ends of two or more stems from one side. No box, area or
#: trace of another mark holds that ink; it goes to the beam count. Sean 2026-11-18 (claiming): "We use the boxes to identify something, but then
#: claim only the ink. And when joining things or separating things, we use the ink to distinguish or connect, not the boxes." Sean 2026-11-27,
#: answering whether two stem ends joined is enough to call ink a beam where a hairpin arm also has a stem at each end (tile 15): "Beams are
#: thicker and are a single stroke a second beam on the staff runs mostly parallel. A hair pin is a specific. Symbol with thinner ink that forms a
#: v shape on its side.... I wouldn't use that language specifically but that helps me visually". OUR READING (not his words): a beam is one thick
#: stroke joining stem ends; a hairpin is thinner ink in two arms that meet at a point.
#: NEVER: a staff line or any line that runs on to a barline at both ends, a letter (not straight, or one stem only), a stroke one stem merely
#: ends on (stays as today: the note stays narrowed), a stem that CROSSES the stroke (a hairpin or a slur a stem runs through), and never a
#: hairpin trace's stroke: the stroke map sums a column's ink, so the two thin arms of a hairpin near its point read as one beam-thick stroke
#: (tile 15: two 0.2-0.3 sp arms recorded 0.50; measured on the 600 dpi page, lane 2.365) -- the record cannot tell those apart, so a hairpin
#: trace keeps its claim until the stroke map records a column's single run (a GATHER fact, not built here).
#: "Thick" and "a stem" are the landed beam reader's own sizes (`beam_strokes.BEAM_MIN_THICKNESS_SP`, 2.202's measured gap between beams and thin
#: spans; `STEM_MAX_SPACES`, a vertical longer than that is a barline or a system edge; `BEAM_SHAPE_MAX_ANGLE`); nothing here is tuned to the tiles.
ENV_BEAM_INK = "OMR_BEAM_INK_NOT_HELD"
#: the reason word a released claim carries (`_settle` skips it, even an area's)
BEAM_WHY = "beam_joins_stem_ends"
#: the claimants a beam's ink is released from: every mark's box, area or trace except the header column and the barline (a convention says
#: nothing else is printed there) and the hairpin trace (above)
BEAM_RELEASED_FROM = ("word", "arc_trace", "accidental", "arc", "hairpin", "dynamic", "mark", "dot", "text", "rest")
#: NOT released: a stroke a HEAD's box or claim also stands on. A head stands before every other mark in the claim order and hangs at the end of its
#: own stem, so "stems end on it" cannot tell a head from a beam (lane 2.365, measured: 11 real heads on the touched pages -- a half note's lens,
#: a head on a ledger, a chord's heads -- met the test). Sean's two beam pieces under a false head box (Litolff p2 13/1, Brahms p25 0/9/0) wait
#: for the head's own refusal, which ADJUDICATE files AFTER this verdict (`notehead_is_not_a_notehead`): a different stage, not built here.
#: the candidate a beam stroke carries (never a claimant: `_settle` skips it; it says THIS view saw a beam here)
BEAM_MARK = {"key": "beam_ink", "family": "beam", "cls": "", "fit": "no", "why": BEAM_WHY, "how": "beam_ink", "row": ""}


def release_beam_claims(cs: List[Dict[str, object]], false_heads: frozenset = frozenset()) -> List[Dict[str, object]]:
    """2.365: a page stroke's pooled candidates with every released claim refused when ANY view marked the stroke a beam (`BEAM_MARK`) and no
    view holds a head's claim on it. 2.366 (b): a head in `false_heads` (its own ink read not one head at GATHER) holds nothing here and is
    released with the rest; empty = 2.365 exactly. Pure."""
    if not any(c.get("how") == BEAM_MARK["how"] for c in cs) or any(c.get("family") == "head" and c.get("key") not in false_heads for c in cs):
        return cs
    out = []
    for c in cs:
        if (c.get("family") in BEAM_RELEASED_FROM or c.get("key") in false_heads) and not str(c.get("why", "")).startswith(BEAM_WHY):
            c = dict(c, fit="no", why="%s:%s" % (BEAM_WHY, c.get("why", "")))
        out.append(c)
    return out


# ── ROADMAP 2.366 (b) (flag `OMR_BEAM_INK_FALSE_HEAD`, default OFF; acts only with `OMR_BEAM_INK_NOT_HELD`): a false head box holds no beam ──────
#: CAUSE (Litolff p2 sys1 staff5 bar 13, Brahms p25 sys0 staff9 bar 0; five notes Sean judged real eighths on `out/print/step0-notes/`): a
#: detector notehead box (0.29 / 0.27) sits on a short beam piece; the box claims the piece at the HEAD tier, 2.365 never releases a head's claim
#: (11 real heads met its stem-end test), and the box's own refusal -- `relocation_not_a_head_by_ink` -- comes at EXPORT. But the fact that
#: refusal reads is GATHER's: `Q.HEAD_INK` (2.220) found no head under the box (Litolff: `no_head_ink`, no run of head-tall ink at all; Brahms:
#: `not_one_head`, the ink 2.24 sp wide; the lane's look at both crops: a beam piece, no notehead). It exists before ownership, so no edge runs uphill (ROADMAP 2.356) and no cycle is cut: the "cycle"
#: 2.365 saw was with `notehead_is_not_a_notehead`, which reads the owner -- not with the ink fact itself.
#: THE RULE, as a musician says it: a box with no notehead-tall ink under it at all does not keep a beam from being a beam. Both must hold: no
#: head-tall ink under the box (GATHER) AND the stroke is a beam by 2.365's own test (one thick straight stroke joining two or more stems at the
#: ends away from their heads).
#: ONLY `no_head_ink`, NOT `not_one_head` (lane 2.366, measured on the touched pages of 20261127-night, 2.365 ON): with `not_one_head` too, 12
#: strokes change -- the two false boxes above and NINE REAL HALF-NOTE HEADS (the lane's look at the print: hollow lenses with their slit;
#: Litolff p2 0/3/0, p5 0/4/0 and 1/0/3, p6 0/5/9 and 1/5/11, p13 0/7/12 and 1/1/0, p14 1/2/10 and 1/2/16) whose ink read 1.78-2.0 sp wide or
#: 1.68-2.29 sp tall, over the head reader's size cut, while the Brahms false box reads 2.24 sp wide: the sizes overlap, so the ink reader's
#: size cannot tell a false box from a real half here and Brahms p25 0/9/0 stays held (NOT BUILT: no GATHER fact separates it). With
#: `no_head_ink` only, the Litolff box alone changes.
#: NEVER: a real head's own ink given to the beam (the nine halves are the must-stay controls); a head whose ink read is hollow / filled, could
#: not be made (`no_mask`), split (`readers_split`) or is merely not ONE head (`not_one_head`) stays a head here.
ENV_FALSE_HEAD = "OMR_BEAM_INK_FALSE_HEAD"
#: the `Q.HEAD_INK` refusal that says there is no head-tall ink under the box at all (`ABSTAIN.NO_HEAD_INK`)
FALSE_HEAD_REASONS = ("no_head_ink",)


def false_head_enabled() -> bool:
    """`OMR_BEAM_INK_FALSE_HEAD` (ROADMAP 2.366 (b)), default ON (landed 2026-11-29; an explicit 0/false/no/off/empty disables); it acts only where `OMR_BEAM_INK_NOT_HELD` is on."""
    import os
    return os.environ.get(ENV_FALSE_HEAD, "1").strip().lower() not in ("", "0", "false", "no", "off")


def beam_ink_enabled() -> bool:
    """`OMR_BEAM_INK_NOT_HELD` (ROADMAP 2.365), default ON (landed 2026-11-28); an explicit 0/false/no/off/empty disables."""
    import os
    return os.environ.get(ENV_BEAM_INK, "1").strip().lower() not in ("", "0", "false", "no", "off")


def stem_ends_on(s: Ink, by_ord: Dict[int, Ink]) -> Dict[str, List[int]]:
    """`{"above": [...], "below": [...]}`: the stems whose ink touches `s` and END on it -- a vertical no longer than a stem (`STEM_MAX_SPACES`) whose
    top end has the stroke in its tip window (the stem hangs BELOW it) or whose bottom end does (the stem stands ABOVE it). The tip window is the beam
    count's own (`beam_strokes`: from `TIP_OUTWARD_SPACES` beyond the stem's end to `STACK_FIRST_SPACES` inward, the first level's reach), so "ends
    on" means what the beam count will read. A vertical that runs on past the stroke's outer edge by more than `TIP_OUTWARD_SPACES` crosses it and
    ends on nothing (a stem through a hairpin or a slur). Pure."""
    from .beam_strokes import STACK_FIRST_SPACES, STEM_MAX_SPACES, TIP_OUTWARD_SPACES
    out: Dict[str, List[int]] = {"above": [], "below": []}
    sp = s.space_px if s.space_px > 0 else 1.0
    out_px, in_px = TIP_OUTWARD_SPACES * sp, STACK_FIRST_SPACES * sp
    y0, y1 = s.box[1], s.box[1] + s.box[3]
    for j, _c in s.touches:
        v = by_ord.get(j)
        if v is None or v.kind != "vertical" or v.length > STEM_MAX_SPACES:
            continue
        vt, vb = v.box[1], v.box[1] + v.box[3]
        if vb > y1 and vt >= y0 - out_px and y0 <= vt + in_px:
            out["below"].append(j)                     # its top end is at the stroke; it runs on downward
        elif vt < y0 and vb <= y1 + out_px and y1 >= vb - in_px:
            out["above"].append(j)                     # its bottom end is at the stroke; it runs on upward
    return out


def _distinct_stems(js: Sequence[int], by_ord: Dict[int, Ink]) -> int:
    """How many of the verticals `js` are different stems: their columns do not overlap (one stem cut in two pieces is one stem)."""
    spans = sorted((by_ord[j].box[0], by_ord[j].box[0] + by_ord[j].box[2]) for j in js)
    n, right = 0, None
    for a, b in spans:
        if right is None or a > right:
            n += 1
            right = b
        else:
            right = max(right, b)
    return n


def _head_at_far_end(v: Ink, side: str, s: Ink, by_ord: Dict[int, Ink], head_ink: set) -> bool:
    """Stem `v` ends on stroke `s` (`side`: "below" = it hangs below `s`); does a head's ink (`head_ink`, not `s` itself) touch it at its OTHER end
    (within the same tip window, `beam_strokes.STACK_FIRST_SPACES` along the stem from that end)?"""
    from .beam_strokes import STACK_FIRST_SPACES, TIP_OUTWARD_SPACES
    sp = v.space_px if v.space_px > 0 else 1.0
    far = v.box[1] + v.box[3] if side == "below" else v.box[1]
    lo, hi = (far - STACK_FIRST_SPACES * sp, far + TIP_OUTWARD_SPACES * sp) if side == "below" else (far - TIP_OUTWARD_SPACES * sp, far + STACK_FIRST_SPACES * sp)
    for j, _c in v.touches:
        h = by_ord.get(j)
        if j == s.ordinal or j not in head_ink or h is None:
            continue
        if h.box[1] <= hi and h.box[1] + h.box[3] >= lo:
            return True
    return False


def beam_joins_stem_ends(s: Ink, by_ord: Dict[int, Ink], head_ink: Optional[set] = None) -> bool:
    """ROADMAP 2.365: is stroke `s` a beam by what a beam IS -- one thick straight stroke joining two or more stems at the end AWAY from their
    heads (a head at the other end of at least one of them: `head_ink`, the strokes a head owns), from one side, never running on to a barline
    at both ends (module note above). `head_ink` None: the head test is not asked (a pure shape test). Pure.

    The head test is the boundary with a chord: noteheads fused into one thick straight piece at the stems' ends (Litolff p13 1/8/8, two heads
    side by side on their stems' tops) also join stem ends from one side; a beam is at the other end of those stems from their heads, a head
    is not. Likewise the crossbars of an `ff` join the letters' own verticals, which carry no head."""
    from .beam_strokes import BEAM_MIN_THICKNESS_SP, BEAM_SHAPE_MAX_ANGLE, STEM_MAX_SPACES
    if s.kind != "horizontal" or s.thickness < BEAM_MIN_THICKNESS_SP or abs(s.angle) > BEAM_SHAPE_MAX_ANGLE:
        return False
    rules = [j for j, _c in s.touches if by_ord.get(j) is not None and by_ord[j].kind == "vertical" and by_ord[j].length > STEM_MAX_SPACES]
    if len(rules) >= 2:
        return False                                   # a line running bar to bar (a staff line the erase left): never a beam
    for side, js in stem_ends_on(s, by_ord).items():
        if _distinct_stems(js, by_ord) < 2:
            continue
        # the notes hang from it: a head at the OTHER end of its stems (one is enough -- a chord's heads fused into one piece at a stem's end
        # may have no head claim of their own: Litolff p5 0/4/2, two of the three stems end in such a piece)
        if head_ink is None:
            return True
        if any(_head_at_far_end(by_ord[j], side, s, by_ord, head_ink) for j in js):
            return True
    return False


# ── ROADMAP 2.396 (flag `OMR_HEAD_CLAIMS_ITS_OWN_INK`, default OFF): a head's ink is the whole oval, wherever its box was drawn ─────────────────
#: CAUSE (Brahms p16 cell 0/11/2, glyph 11, the lower head of a second voice, Sean's "dotted quarter"; 2.386 r5): the detector box is narrower than the
#: head's ink (its right edge stops 15 px short of the oval). Under a stem the head's ink is cut in pieces; the box held 0.93 of the left piece and
#: 0.485 of the flat middle piece, and a box COVERS a stroke only at `COVER_SHARE_MIN` (0.5): the middle piece fell 0.015 short and was claimed by no
#: one. The ATTACH pass could not take it (it asks two owned strokes touched; this piece touches the head's own blob and two stems). Unowned, the beam
#: reader counted it as a beam: a head's ink read as the note's first beam level.
#: THE RULE, as a musician says it: a notehead's ink is the whole oval, wherever the box was drawn. A flat piece the box only partly holds, that
#: touches the head's own ink, stands within the head's size when joined to it, and is nobody's, is the head's.
#: NEVER: a beam (it runs on to another stem a head's width or more away, or ends the stems it joins), a stem (a vertical), a ledger line (thin), an
#: accidental or another head's ink (a piece another claim covers, another head's ink it touches, or one that makes the oval wider than a head).
#: The numbers stand beside the rule: a piece at least `OWN_INK_SHARE_MIN` of it inside the box (the ATTACH cut), at most `OWN_INK_MAX_W_SP` x
#: `OWN_INK_MAX_H_SP` joined to the head's own ink, two stems closer than `OWN_INK_STEM_APART_SP` count as one voice's pair, not a beam's two.
#: CONVENTION ASSUMED; WHAT WOULD FALSIFY IT: a head printed wider than 1.7 sp, or two notes' beam pieces that touch a head and each other closer than
#: a head's width. NOT CONFIRMED by Sean beyond the one cell.
ENV_HEAD_OWN_INK = "OMR_HEAD_CLAIMS_ITS_OWN_INK"
OWN_INK_SHARE_MIN = ATTACH_SHARE_MIN
OWN_INK_MAX_W_SP = 1.7
OWN_INK_MAX_H_SP = 1.3
OWN_INK_STEM_APART_SP = 1.0
OWN_INK_MIN_STEM_SP = 1.0


def head_own_ink_enabled() -> bool:
    """`OMR_HEAD_CLAIMS_ITS_OWN_INK` (ROADMAP 2.396), default OFF (`1`/true/yes/on switches it on)."""
    import os
    return os.environ.get(ENV_HEAD_OWN_INK, "").strip().lower() in ("1", "true", "yes", "on")


def head_own_ink(strokes: Sequence[Ink], claims: Sequence[Claim]) -> Dict[str, Tuple[int, ...]]:
    """`{head box key: the strokes its own oval adds beyond its cover}` (module note above). Pure; flag-gated by the caller.

    A stroke joins a head box's cover when: no claim covers it; the box holds at least `OWN_INK_SHARE_MIN` of it and no other head box holds more; it
    is a head's piece by shape (`shape_fit` "clear": a flat or blob piece, never a vertical, never a thin ledger line); it touches ink the box already
    covers; joined to the non-vertical ink the box covers it stays within one head's size; it touches no other head's ink; and it is no beam: the stems
    it touches are not two a head's width or more apart (two stems closer than that are two voices' stems at one foot, not a beam's two;
    2.365's "stems end on it" test cannot tell them and calls this a beam, so it is not asked here)."""
    by_ord = {s.ordinal: s for s in strokes}
    # a stroke is "nobody's" when no claim that fits it holds it: a box that covers it and is REFUSED by the shape (a tie box over a flat piece) holds nothing
    covered = {o for c in claims for o in c.covers if o in by_ord and (c.area or shape_fit(c.family, by_ord[o], c.cls)[0] != "no")}
    heads = [c for c in claims if c.family == "head" and not c.area and not c.members]
    best: Dict[int, Tuple[float, str]] = {}
    for c in heads:
        for o, share in c.partial:
            if o in by_ord and o not in covered and share >= OWN_INK_SHARE_MIN and (o not in best or share > best[o][0]):
                best[o] = (share, c.key)
    out: Dict[str, List[int]] = {}
    for o, (_share, key) in sorted(best.items()):
        s = by_ord[o]
        c = next(h for h in heads if h.key == key)
        if shape_fit("head", s)[0] != "clear" or s.kind == "vertical" or s.thickness <= LEDGER_MAX_THICK_SP:
            continue
        mine = {j for j in c.covers if j in by_ord}
        if not any(j in mine for j, _t in s.touches):
            continue
        if any(j in other.covers for other in heads if other.key != key for j, _t in s.touches):
            continue                                                  # another head's ink touches it: not this head's alone
        body = [by_ord[j] for j in mine if by_ord[j].kind != "vertical" and by_ord[j].thickness > LEDGER_MAX_THICK_SP] + [s]
        sp = s.space_px if s.space_px > 0 else 1.0
        x0, x1 = min(b.box[0] for b in body), max(b.box[0] + b.box[2] for b in body)
        y0, y1 = min(b.box[1] for b in body), max(b.box[1] + b.box[3] for b in body)
        if (x1 - x0) / sp > OWN_INK_MAX_W_SP or (y1 - y0) / sp > OWN_INK_MAX_H_SP:
            continue
        stems = sorted(by_ord[j].box[0] + by_ord[j].box[2] / 2.0 for j, _t in s.touches
                       if j in by_ord and by_ord[j].kind == "vertical" and by_ord[j].length >= OWN_INK_MIN_STEM_SP)
        if len(stems) >= 2 and stems[-1] - stems[0] >= OWN_INK_STEM_APART_SP * sp:
            continue                                                  # it joins two stems a head's width or more apart: a beam
        out.setdefault(key, []).append(o)
    return {k: tuple(v) for k, v in out.items()}


def with_head_own_ink(strokes: Sequence[Ink], claims: Sequence[Claim]) -> List[Claim]:
    """`claims` with each head box's cover widened by `head_own_ink` (a new Claim; the rest unchanged). Called from `own_strokes` behind the flag."""
    add = head_own_ink(strokes, claims)
    if not add:
        return list(claims)
    from dataclasses import replace
    return [replace(c, covers=tuple(c.covers) + add[c.key]) if (c.key in add and c.family == "head" and not c.area) else c for c in claims]


def own_strokes(strokes: Sequence[Ink], claims: Sequence[Claim], tiers: Sequence[Sequence[str]] = TIERS, *,
                acc_bar_clear_of_note: bool = False, vetoes: Optional[Dict[str, Veto]] = None,
                beam_ink_free: bool = False, false_heads: frozenset = frozenset(), rank: Optional[object] = None) -> Dict[int, Ownership]:
    """`{ordinal: Ownership}` for every stroke of one cell. `claims` = the cell's detector boxes (any family: consumers and non-marks are
    dropped here) and its area claims. `tiers` is the claim order -- a parameter only so a control can break it. Deterministic.

    `vetoes` (2.238, `OMR_OWNER_SHAPE`; None = the 2.205 behaviour exactly): `{box key: Veto}` -- those claims lose every stroke they cover
    to the named rival (or to the consumers), BEFORE the claim order is read (a vetoed head is no head a later tier "runs into").

    `beam_ink_free` (2.365, `OMR_BEAM_INK_NOT_HELD`; False = the behaviour before it exactly): a stroke that is a beam by `beam_joins_stem_ends` is
    refused to every claimant of `BEAM_RELEASED_FROM` (fit `no`, why `BEAM_WHY`) and is never ATTACHED; and the attached pass applies 2.202f.

    `false_heads` (2.366 (b), `OMR_BEAM_INK_FALSE_HEAD`, only with `beam_ink_free`; empty = 2.365 exactly): the keys of head boxes whose own ink
    GATHER found no head-tall ink under (`adjudicators.stroke_owner._false_heads`). Their claim neither shields a stroke from the beam test nor holds a beam's ink.

    `rank` (ROADMAP 2.378 stage 2; a `claim_order.Ranking`): the claim order the settle TAKES FROM THE LIST. Claims are tried by `(rank, key)` instead of
    `(tier, key)`, each candidate carries the name of its claimant (`claimant`), and the "a later claim sees what the earlier ones own" step reads the rank of the
    heads. None = the order `tiers` gives, exactly as before (a control that breaks `tiers`, a fixture). The families' tier still says which claims are area
    claims that decide first (tier 0): that is a fact of the family, not of the order."""
    if head_own_ink_enabled():
        claims = with_head_own_ink(strokes, claims)                  # 2.396: a head's ink is its whole oval (flag OMR_HEAD_CLAIMS_ITS_OWN_INK, OFF)
    by_ord = {s.ordinal: s for s in strokes}
    beams: set = set()
    if beam_ink_free:
        # the heads first, by the claim order as it stands (the settle without this rule): a beam is at the other end of its stems from them
        base = own_strokes(strokes, claims, tiers, acc_bar_clear_of_note=acc_bar_clear_of_note, vetoes=vetoes, rank=rank)
        head_ink = {o for o, w in base.items() if w.family == "head"}     # 2.366 (b): a false head stays a far-end witness here (unchanged)
        head_claimed = {o for c in claims if c.family == "head" and c.key not in false_heads for o in c.covers}
        beams = {o for o, s in by_ord.items() if o not in head_claimed and beam_joins_stem_ends(s, by_ord, head_ink)}
    tier_index = {f: i for i, t in enumerate(tiers) for f in t}
    if rank is None:
        live = sorted((c for c in claims if c.family in tier_index), key=lambda c: (tier_index[c.family], c.key))
        place = lambda c: tier_index[c.family]                                  # where a claim stands in the order: its tier ...
        head_place = tier_index.get("head")
        claimant_of = lambda c: None
    else:
        from .claim_order import claimant_of as _claimant_of
        claimant_of = lambda c: _claimant_of(c.family, c.key, c.reader)
        place = lambda c: rank.of(c.family, c.key, c.area, claimant_of(c))      # ... or its rank in the list
        live = sorted((c for c in claims if c.family in tier_index), key=lambda c: (place(c), c.key))
        head_place = rank.rank.get("head_ledger")
    crossing = {o for o in by_ord if _crosses_a_stem(by_ord[o], by_ord)}
    from .stroke_map import accidental_whole_enabled            # 2.242: read at call time, as the 2.238 flag is
    acc_yield = accidental_yields(strokes, claims) if accidental_whole_enabled() else {}
    acc_small = accidental_not_whole(strokes, claims) if accidental_whole_enabled() else {}
    acc_flat = flat_on_a_head(strokes, claims) if flat_on_a_head_enabled() else {}        # 2.382 (ON by default since 2026-12-02)
    acc_stem = stem_on_its_head(strokes, claims) if stem_on_its_head_enabled() else {}     # 2.386 (OFF by default)
    if vetoes:
        clear = clear_keys(strokes, claims)
        vetoes = {k: v for k, v in vetoes.items() if not v.rival_must_be_clear or v.rival_key in clear}
    # the claim order acts here: a later tier sees what the EARLIER tiers' boxes own (a head's strokes, for the rest rule)
    head_tier = head_place
    cand: Dict[int, List[Dict[str, object]]] = {o: [] for o in by_ord}
    head_owned: set = set()
    note_ink: set = set()
    done_tier = -1
    for c in live:
        ti = place(c)
        if ti > done_tier:
            if head_tier is not None and head_tier < ti and not head_owned:
                head_owned = {o for o in by_ord if _settle(o, cand, tier_index).family == "head"}
                note_ink = head_owned | {o for o, v in by_ord.items() if v.kind == "vertical" and any(j in head_owned for j, _c in v.touches)}
            done_tier = ti
        veto = vetoes.get(c.key) if (vetoes and not c.area) else None
        for o in c.covers:
            if o in by_ord:
                s_ = by_ord[o]
                touches_head = any(j in head_owned for j, _ct in s_.touches)
                touches_note = o in note_ink or any(j in note_ink for j, _ct in s_.touches)
                # ROADMAP 2.290: a page head's claim (`members`) is on the ledger (`how` area) but its strokes still take the head's shape test
                fit, why = ("clear", "area") if (c.area and not c.members) else shape_fit(c.family, s_, c.cls, crosses_a_stem=o in crossing,
                                                                                         touches_a_head=touches_head, touches_a_note=touches_note,
                                                                                         acc_bar_clear_of_note=acc_bar_clear_of_note)
                if acc_yield and c.family == "accidental" and o in acc_yield:
                    fit, why = "no", "%s:%s" % (acc_yield[o], why)
                if acc_small and c.family == "accidental" and (c.key, o) in acc_small:
                    fit, why = "no", "not_glyph_sized:%s:%s" % (acc_small[(c.key, o)], why)
                if acc_flat and c.family == "accidental" and (c.key, o) in acc_flat:
                    fit, why = "no", "%s:%s" % (acc_flat[(c.key, o)], why)
                if acc_stem and (c.key, o) in acc_stem:
                    fit, why = "no", "%s:%s" % (acc_stem[(c.key, o)], why)
                if veto is not None:
                    fit, why = "no", "veto:%s:%s" % (veto.rule, why)
                if o in beams and (c.family in BEAM_RELEASED_FROM or c.key in false_heads):
                    fit, why = "no", "%s:%s" % (BEAM_WHY, why)        # 2.365: a beam's ink is the beam count's, never this claim's (2.366 (b): nor a false head's)
                cand[o].append({"key": c.key, "family": c.family, "cls": c.cls, "fit": fit, "why": why,
                                "how": "area" if c.area else "cover", "row": c.row_id})
                if rank is not None and claimant_of(c):
                    cand[o][-1]["claimant"] = claimant_of(c)               # 2.378 stage 2: the page's one settle (`page_ledger.pool`) ranks the pooled candidates by it
                if c.members:
                    cand[o][-1]["members"] = list(c.members)          # ROADMAP 2.290 (flag OFF: never present)
                if veto is not None and veto.rival_key and veto.rival_family in tier_index and veto.rival_key not in vetoes \
                        and not any(e["key"] == veto.rival_key and e["how"] == "named" for e in cand[o]):
                    cand[o].append({"key": veto.rival_key, "family": veto.rival_family, "cls": veto.rival_cls, "fit": "clear",
                                    "why": "named:%s" % veto.rule, "how": "named", "row": veto.row_id})

    for o in sorted(beams):
        # 2.365: the beam fact itself, for the page's one settle: a neighbour's padded crop may hold a claim on this stroke without seeing the
        # stems' far ends; this view saw them (`page_ledger.pool` refuses every released claim on a page stroke one view marked)
        cand[o].append(dict(BEAM_MARK))
    out: Dict[int, Ownership] = {o: _settle(o, cand, tier_index) for o in by_ord}

    if beam_ink_free:
        # 2.365: the attached pass tests 2.202f as the cover path does (a bar longer than an accidental's that runs into a note is the note's ink)
        heads_now = {o for o, w in out.items() if w.family == "head"}
        note_ink = heads_now | {o for o, v in by_ord.items() if v.kind == "vertical" and any(j in heads_now for j, _c in v.touches)}
    # ATTACHED (module doc): one pass, in claim order, so it is deterministic. A stroke a HEAD owns is never attached to another mark.
    for c in live:
        if c.area:
            continue
        owned = {o for o, w in out.items() if c.key in w.owners}
        if len(owned) < ATTACH_MIN_TOUCHES:
            continue
        for o, share in c.partial:
            w = out.get(o)
            if w is None or w.claimed or share < ATTACH_SHARE_MIN:
                continue
            s = by_ord[o]
            n = sum(1 for j, _ct in s.touches if j in owned)
            if n < ATTACH_MIN_TOUCHES:
                continue
            if beam_ink_free:
                if o in beams and (c.family in BEAM_RELEASED_FROM or c.key in false_heads):
                    continue                                  # 2.365: a beam's ink is never attached to another mark
                # 2.202f only (an accidental's bar): the other families' attached pieces are tested as before
                fit, why = shape_fit(c.family, s, c.cls, touches_a_note=c.family == "accidental" and (o in note_ink or any(j in note_ink for j, _ct in s.touches)),
                                     acc_bar_clear_of_note=acc_bar_clear_of_note)
            else:
                fit, why = shape_fit(c.family, s, c.cls)
            if fit == "no":
                # a stroke the family can never be does not join it by touching it: a STEM touching the two halves of a head the staff-line
                # erase split is the note's stem, not the head's ink (measured 2.205: without this, 647 / 143 finder stems went to heads)
                continue
            entry = {"key": c.key, "family": c.family, "cls": c.cls, "fit": fit, "why": "attached:%d_owned:%s" % (n, why),
                     "how": "attach", "row": c.row_id, "share": share}
            out[o] = Ownership(o, "decided", c.family, (c.key,), tuple(list(w.candidates) + [entry]), "attach",
                               tuple(dict.fromkeys(list(w.row_ids) + [c.row_id])))
    return out


#: a box-level verdict (`box_verdict`): the stroke kinds a family's mark always stands BESIDE and never owns -- a head's / an accidental's /
#: a ledger's neighbouring stem. Such a stroke, left unclaimed, is no evidence against the box (it is the note's stem, read by 2.204).
NEUTRAL_KINDS = {"head": ("vertical",), "ledger": ("vertical",), "accidental": ("vertical",), "dynamic": ("vertical",)}


def box_verdict(claim: Claim, owned: Dict[int, Ownership], by_ord: Dict[int, Ink]) -> Dict[str, object]:
    """What ownership says about ONE claimant box as a mark (the box-side of the old pair rules):

      `owns`       it owns at least one stroke (decided or merged): the mark stands on its own ink
      `contested`  it owns nothing and at least one of its strokes is contested: NARROWED (cannot tell which mark the ink is)
      `refused`    it owns nothing: every stroke it COVERS is another family's, or a shape it can
                   never be -- a box on another mark's ink, or on ink that is not its shape
      `no_ink`     it stands on no stroke at all, or only on strokes its family stands BESIDE (`NEUTRAL_KINDS`): ownership cannot tell
    with `lost`: [(ordinal, state, owner family, why)] for the strokes it does not own."""
    # only the strokes the box COVERS speak: a stroke partly inside it (a neighbour's ledger rung, a beam it overlaps) is its margin
    # (measured 2.205: counting partial strokes refused 127 / 343 heads main kept, on a neighbouring rung or letter)
    touched = list(dict.fromkeys(claim.covers))
    lost: List[Tuple[int, str, Optional[str], str]] = []
    contested = False
    for o in touched:
        w = owned.get(o)
        if w is None:
            continue
        if claim.key in w.owners:
            return {"verdict": "owns", "lost": []}
        s = by_ord.get(o)
        if w.state in ("unclaimed", "refused_claims") and s is not None and s.kind in NEUTRAL_KINDS.get(claim.family, ()):
            continue
        contested = contested or w.state == "contested"
        why = next((str(c["why"]).split(":")[0] for c in w.candidates if c["key"] == claim.key), "")
        lost.append((o, w.state, w.family, why))
    if not lost:
        return {"verdict": "no_ink", "lost": []}
    return {"verdict": "contested" if contested else "refused", "lost": lost}


def census(owned: Dict[int, Ownership]) -> Dict[str, int]:
    """Counts by state, and owned strokes by family."""
    out: Dict[str, int] = {}
    for w in owned.values():
        out[w.state] = out.get(w.state, 0) + 1
        if w.family:
            out["family:" + w.family] = out.get("family:" + w.family, 0) + 1
    return out


def unclaimed(owned: Dict[int, Ownership]) -> set:
    """The ordinals a consumer (stems, beams, flags) may read."""
    return {o for o, w in owned.items() if not w.claimed}
