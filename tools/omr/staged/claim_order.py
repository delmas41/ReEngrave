"""ROADMAP 2.241 -- THE CLAIM-ORDER CHECK, an addition to the capture readout (`claim_readout.py`, 2.236).

    python3 -m tools.omr.staged.claim_order REC [--pages 0,4] [--tiles DIR] [--out DIR] [--env NAME=V ...]
    python3 -m tools.omr.staged.claim_order replay PLATE PAGE [--env NAME=VALUE ...] [--out DIR]   # 2.378 stage 4b, claim_order_replay.py
    python3 -m tools.omr.staged.claim_order bench PLATE PAGE [--order default|FILE ...] [--move NAME --before|--after OTHER] [--out DIR]   # 2.378 stage 3, claim_order_bench.py
    python3 -m tools.omr.staged.claim_order controls REC --page N [--branch-rows REC2 --branch-page P --tip-key key.json --tip-tile 7]
    python3 -m tools.omr.staged.claim_readout order ...              # the same command

PATH: STAGED GATHER's claim register and ADJUDICATE's `stroke_owner` verdict, READ -- this module files no row, decides nothing, names no
quantity it writes (registered in `reach.NOT_A_STAGE`). TEST TOOLING ONLY: no pipeline behaviour, no flag of its own.

WHY (Sean, 2026-10-30): "Are our tests taking into account the order of when ink is claimed?" Only in pieces: `test_staged_page_claims_2_221`
(words and brackets claim before heads, nothing scanned twice), `test_staged_key_marker_order_2_187b`, `test_staged_evaluate_order`. The 2.236
readout counts ink STATES (one owner / twin / contested / unclaimed) but never asks whether the RIGHT LAYER won. `stroke_owner` only LISTS
candidates by tier; where two families fit and the shape clearly fits the later one, the later one owns the stroke; where both fit, the
stroke stays contested. This module asks the order question of every piece of page ink, end to end.

THE ORDER, ONCE (`LAYERS`; from docs/plan-2026-10-28-page-claim-order.md, not re-invented). Where the plan's sections disagree the later,
Sean-ruled one is followed and said:
  1 staff lines                              §10 pass order, step 1 "structure (staff, barlines, brackets, braces)"; §2 row 1
  2 barlines / brackets / braces             §10 step 1; §2 row 1; §9 (brackets and braces claim page-wide, OMR_CLAIM_BRACKETS_FIRST)
  3 clef / key / meter (the header column)   §10 step 2 "system registers"; §2 row 1
  4 words / dynamics / titles / tempo        §10 step 3-4 "text -> dynamics"; §9 step 1 (claimed page-wide). §2 puts in-staff words (row 4)
                                             AFTER heads: §9/§10 (Sean 2026-10-29, "words ... need to be treated system or page wide") is
                                             later and ranks all words/dynamics first, so that is followed.
  5 arcs / hairpins                          §10 step 5 / §9 (claimed page-wide, before heads). §2 row 5 lists arcs with the per-cell strokes
                                             AFTER heads: superseded by §9 (Sean 2026-10-29 "arcs ... page or system wide").
  6 whole rests                              DECISIONS 2026-10-29 (OMR_WHOLE_REST_HANGS): "a whole rest claims its ink before heads". The
                                             lane's list puts rests after accidentals; the later ruling puts the WHOLE rest here.
  7 heads (and ledger lines)                 §2 row 3; §3 "head -> stem" ; page-facts: the ledger names the owner
  8 stems / beams / flags                    §3 order "head -> stem -> beam/flag"; §2 row 5 (consumers, read what no earlier layer claimed)
  9 accidentals                              §2 row 3 open question 1 (accidentals/rests/dots after heads). NOTE `stroke_owner.TIERS` puts
                                             accidentals BEFORE the stem/beam/flag consumers; this check follows the lane's list and marks
                                             every pair where the code's own tier order differs (`code_agrees` False) so it is not read as a bug.
 10 rests (other than whole)                 §2 row 3 open question 1
 11 dots / articulations                     §2 row 3 open question 1 (`stroke_owner` tier 4 puts them after heads and accidentals)

WHAT IS CHECKED, per piece of de-duplicated page ink (the 2.236 canvas, `claim_readout.PageInk`):
  READ   every layer that read it -- a standing candidate of the stroke owner (a detector box family that covers the stroke, a register area
         or the arc trace that holds it; a candidate whose shape did NOT fit is a refused claim and is not a read), a consumer box (stem / beam /
         flag), a cv_lines stem / beam row, a READ area claim whose rectangle covers the pixel, and the text readers' own accepted rows
         (`direction_word`, `printed_bar_number`: a read that exists whether or not a claim was filed from it).
  OWNER  who has it in the record: the stroke owner's decided family, else a consumer on a stroke no tier claimed, else an area claim for
         ink outside every cell. Several cells see the same ink: the EARLIEST owning layer wins (this hides, never invents, a violation).
  CLASS  ORDER-OK            owner is the earliest READ layer and at least two layers read it (the order held under competition)
         EARLIER-UNREAD      the owner is the only layer that read it (listed by owning layer: an earlier-reader miss, not a violation)
         ORDER-VIOLATION     a LATER layer owns ink an EARLIER layer read, grouped by pair "earlier -> later"
         OPEN                read, owned by nobody (contested, or a read with no claim filed): grouped by the two earliest readers
         SPLIT-ACROSS-CLAIM  a piece of ONE MARK an earlier layer claimed (a clef, a bracket) that the stroke map cut into several strokes: all
                             pieces but the largest, 20 px or more (the clef-tip case, Sean's 2.239 round-2 tile 7)
         NO-READER           no layer read it (the 2.236 "unclaimed")
  Shares are of the page's dark ink with the staff lines left out (the 2.236 columns).

CONTROLS THAT CAN FAIL (`controls`): (a) a head planted over a READ word's ink must show as ORDER-VIOLATION "words -> heads"; (b) with
OMR_CLAIM_WORDS_FIRST=0 on the re-adjudicated rows (the word claim rows are not filed; the word READER's rows stay) the words -> heads
violations must RISE; (c) an identical copy of the rows reads identically; (d) on a gather of land-239-flip-wip (2.239 split ON) the clef tip of
Sean's 2.239 r2 tile 7 must show as SPLIT-ACROSS-CLAIM; (e) this module's canvas equals the 2.236 readout's tally.

ROADMAP 2.378 stage 1 (2026-12-01): THE ORDER AS DATA. `CLAIM_ORDER` (section 1b) is ONE list, one entry per claimant, in the order the code tries them TODAY; `check()` is a
derived check (wired as a question in `wiring --check`) that turns red when the gather call order, `stroke_owner.TIERS` / `CONSUMERS` or `LAYERS` disagree with it, when a
reader asks for a claim filed after it runs, when a reader that can stand on another's ink does not ask it, or when two tier-0 claimants are ordered only by a key string. Today's
real disagreements are `ACCEPTED_GAPS`, each with its reason; since 2.378 stage 2 the stroke owner's settle TAKES ITS RANK from the list (`ranking`, `Ranking`, `claimant_of`; the default rank is today's order exactly; `OMR_CLAIM_ORDER_FILE` hands the bench another). `python3 -m tools.omr.staged.claim_order list` prints it.

CONVENTION ASSUMED: the layer order above and the 20 px piece floor. WHAT WOULD FALSIFY IT: a tile of an ORDER-VIOLATION where the later
layer is right (the ink really is that mark). NOT CONFIRMED by Sean: his tiles under out/print/2.241-tiles are the test.
"""
from __future__ import annotations

import argparse
import collections
import inspect
import json
import os
import pathlib
import shutil
import sys
import tempfile
import time
from dataclasses import dataclass, field, replace
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

import ast
import importlib


class _Lazy:
    """ROADMAP 2.378 stage 1: a module imported on first USE, not at import. `claim_order.CLAIM_ORDER` is data the stroke owner will read in stage 2, and
    `stroke_owner` must be able to import it without pulling numpy or the capture readout (`claim_readout`, which imports numpy and the library). Every
    `np.x` / `CR.x` below works exactly as before; the module is simply loaded the first time one is touched. No behaviour of the 2.241 readout changes."""

    def __init__(self, name: str, package: Optional[str] = None):
        self.__dict__["_name"], self.__dict__["_package"], self.__dict__["_mod"] = name, package, None

    def __getattr__(self, attr: str) -> Any:
        mod = self.__dict__["_mod"]
        if mod is None:
            mod = self.__dict__["_mod"] = importlib.import_module(self.__dict__["_name"], self.__dict__["_package"])
        return getattr(mod, attr)


np = _Lazy("numpy")
CR = _Lazy(".claim_readout", __package__)

# True: this module is a DERIVED CHECK (`wiring._declares_derived_check`): it names detail keys without consuming them. (2.378 stage 1: the readout half
# still reads a record's rows, but through `claim_readout`, which is itself registered; the keys this file names are names in the order data.)
DERIVED_CHECK = True

# ───────────────────────────── 1. the order, once ─────────────────────────────

#: (name, the families / register owners that belong to it, the plan line). Index in this list IS the layer number (0-based).
LAYERS: Tuple[Tuple[str, Tuple[str, ...], str], ...] = (
    ("staff_line", (), "plan §10 pass order step 1; §2 row 1"),
    ("barline_bracket", ("barline", "bracket", "leading_column"), "plan §10 step 1; §9 brackets/braces claim page-wide"),
    ("clef_key_meter", ("clef", "key_signature", "meter"), "plan §10 step 2 system registers; §2 row 1"),
    ("word_dynamic", ("word", "dynamic", "text"), "plan §10 steps 3-4; §9 step 1 (page-wide, before heads)"),
    ("arc_hairpin", ("arc", "arc_trace", "hairpin", "hairpin_trace"), "plan §9 / §10 step 5 (page-wide, before heads)"),
    ("whole_rest", ("whole_rest",), "DECISIONS 2026-10-29: a whole rest claims its ink before heads"),
    ("tremolo", ("tremolo",), "ROADMAP 2.276 (Sean 2026-11-08): a tremolo slash is read once on the page and claims its ink before the heads (read with the head boxes known)"),
    ("accidental_ink", ("accidental_ink",), "ROADMAP 2.285 (Sean 2026-11-09): an accidental the detector drew no box for is read once from its own ink on the page and claims it before the heads"),
    ("head", ("head", "ledger"), "plan §2 row 3; §3 head first among the per-cell marks"),
    ("stem_beam_flag", ("stem", "beam", "flag"), "plan §3 order head -> stem -> beam/flag; §2 row 5"),
    ("accidental", ("accidental",), "plan §2 row 3 open question 1"),
    ("rest", ("rest",), "plan §2 row 3 open question 1"),
    ("dot_mark", ("dot", "mark", "note_mark"), "plan §2 row 3 open question 1"),
)
LAYER_NAMES = tuple(n for n, _f, _c in LAYERS)
FAMILY_LAYER: Dict[str, int] = {f: i for i, (_n, fams, _c) in enumerate(LAYERS) for f in fams}
L_STAFF, L_WORDS, L_HEAD, L_CONSUMER = 0, LAYER_NAMES.index("word_dynamic"), LAYER_NAMES.index("head"), LAYER_NAMES.index("stem_beam_flag")
NO_OWNER = 255
#: a READ area reads a stroke when this share of the stroke's ink lies inside it (`claims.INSIDE_SHARE_MIN`, the register's one cut)
CR_INSIDE_SHARE = 0.5
#: families whose area is ONE mark by convention (a clef, a bracket): a stroke map that cuts it into several strokes has cut a mark
SINGLE_MARK_OWNERS = ("clef", "bracket")
SPLIT_PIECE_MIN_PX = 20
#: classes in print order
CLASSES = ("ORDER-OK", "EARLIER-UNREAD", "ORDER-VIOLATION", "OPEN", "SPLIT-ACROSS-CLAIM", "NO-READER")
C_OK, C_SOLE, C_VIOL, C_OPEN, C_SPLIT, C_NONE = range(6)
#: text readers whose own accepted rows are a READ of layer "word_dynamic" whether or not a claim was filed from them
TEXT_READER_QUANTITIES = ("direction_word", "printed_bar_number")


def layer_of(family: Optional[str]) -> Optional[int]:
    return FAMILY_LAYER.get(str(family)) if family else None


def code_agrees(early: int, late: int) -> bool:
    """Does `stroke_owner`'s own tier order (TIERS + the consumers last) also put layer `early` before `late`? A pair where it does not is a
    place the code and the plan differ by design, not a bug the pipeline hides."""
    from . import stroke_owner as SO
    tier = {}
    for t, fams in enumerate(SO.TIERS):
        for f in fams:
            tier[f] = t
    for f in SO.CONSUMERS:
        tier[f] = len(SO.TIERS)

    def rank(layer: int) -> Optional[float]:
        # the LATEST tier among the layer's families: a violation comes from a shape decision between BOX families (a dynamic box is tier 5,
        # though the page-wide word claim is tier 0), so the weakest standing of the layer is the one the code ranks it by
        r = [tier[f] for f in LAYERS[layer][1] if f in tier]
        return max(r) if r else None

    a, b = rank(early), rank(late)
    return a is None or b is None or a < b


# ───────────────────────────── 1b. THE ORDER AS DATA (ROADMAP 2.378 stage 1) ─────────────────────────────
#
# PATH: STAGED (data + a derived check; since 2.378 stage 2 the stroke owner's settle ranks its claims from this list: `Ranking`, section 2b below).
#
# `LAYERS` above is the plan's order. `CLAIM_ORDER` below is what the code does TODAY, one entry per claimant, in the order a stroke's claimants are
# tried at the settle (`adjudicators/stroke_owner._cell_view` / `stroke_owner._settle`, `page_ledger.pool`: sorted by (tier, key string); inside tier 0 the
# key of a filed row is `obs:%06d`, so tier 0 is GATHER FILING ORDER, and a detector box `glyph/...` sorts before every filed row). It is NOT what anyone
# would wish: the check below lists every place it is wrong as an ACCEPTED GAP, each with a plain reason, and each later fix deletes one line.
#
# DERIVED, never re-listed (`check`): the order the claim-filing readers are CALLED in `gather.gather()` (read from its AST), `stroke_owner.TIERS` /
# `CONSUMERS`, `LAYERS`, the owners `gather_clef_pagewide` collects into its held list (its own AST), whether a reader reads claim rows at all, every
# flag's default (the flag predicates called under a clean environment) and the sort direction of the two key kinds. The things only a human can say
# are the data: the musician's name, the owner strings, what a claimant asks, what it truly needs, and which pairs can stand on one ink (B.4).

#: how a claimant's tier is written. 0..6 = `stroke_owner.TIERS` index; CONSUMER = after every tier (`stroke_owner.CONSUMERS`); None = files rows the settle does not read
CONSUMER = "consumer"
#: where the reader lives: "gather" = `gather.py`, else a module of this package
GATHER = "gather"
SETTLE = "settle"


@dataclass(frozen=True)
class Claimant:
    """One claimant of page ink, in a musician's words and in the code's. See the section comment for what is derived and what is data."""
    name: str                                   # stable id
    word: str                                   # what a musician calls it
    owners: Tuple[str, ...]                     # the `owner` strings it files on `Q.CLAIMED_AREA` (a box family: the family)
    reader: str                                 # the GATHER function that files it, or "settle" (a detector box family, decided at ADJUDICATE)
    where: str                                  # "gather" (gather.py) or the module of `reader`; "settle" for box families
    unit: str                                   # how the settle takes ink from it TODAY: "rect" (strokes whose centre / whole body is in a rectangle or box) | "ink" (named strokes)
    families: Tuple[str, ...]                   # the family the settle sees it as (`stroke_owner.TIERS` / `CONSUMERS`, or a layer-claim owner)
    tier: Any                                   # int, CONSUMER or None (see CONSUMER)
    default_on: bool                            # verified against `flag` by `check` (x:default)
    flag: str = ""                              # "module:predicate" whose clean-environment value is the default ("" = always on)
    filed_as: str = ""                          # when the row is filed differently from how the settle takes it ("ink" for a page-ink row read back as a rectangle)
    reads: str = ""                             # the function that READS the mark off the page, when it is not `reader`
    asks: Tuple[str, ...] = ()                  # owners whose claims it consults before deciding (empty = asks no claim row)
    asks_note: str = ""
    asks_from: Optional[Tuple[str, str]] = None  # (function in gather.py, local tuple) the asked owners are DERIVED from, and cross-checked against `asks`
    needs: Tuple[str, ...] = ()                 # TRUE dependencies only (FINDINGS B.3): an entry name, or a plain fact
    key_kind: str = ""                          # the kind of the settle's sort key inside its tier: "glyph" (a detector box), "obs" (a filed row), "page_head"
    ranked_over: Tuple[Tuple[str, str], ...] = ()   # ((other claimant, "module:predicate"), ...): an ORDER RULE that puts this one above `other` when the predicate is on
    note: str = ""
    row_reader: str = ""                        # 2.378 stage 2: the `reader` string of the rows it files (`record.READERS`), only where two claimants file ONE owner (the clef, the key): how the settle tells them apart
    unit_with: Tuple[str, str] = ()             # 2.378 stage 4c: (unit, "module:predicate") -- what `unit` is when that flag is switched OFF ("rect": the OCR / header rectangle). `unit` states the DEFAULT, and the flag is ON by default since 2026-12-02 ("ink": the mark names its own page strokes); the check asks the flag to be ON by default
    mark: str = ""                              # 2.378 stage 6b: the MARK it reads (a musician's word), filled from `MARKS` below; two claimants of one mark on one ink read it twice
    of_record: bool = True                      # 2.378 stage 6b: False = a second reading of its mark, a witness that agrees or disagrees. DATA only: nothing in the pipeline reads it

    @property
    def read_at(self) -> str:
        return self.reads or self.reader


_HDR = ("clef", "leading_column")
CLAIM_ORDER: Tuple[Claimant, ...] = (
    Claimant("meter_box", "the time-signature box the detector drew", ("meter",), SETTLE, SETTLE, "rect", ("meter",), 0, True,
             key_kind="glyph", needs=("the detector",),
             note="a clef box is dropped at the settle (adjudicators/stroke_owner.py `_claims`: the page-wide clef claim is the one owner); this one is not"),
    Claimant("barline", "barline", ("barline",), "gather_barline_claim", GATHER, "rect", ("barline",), 0, True,
             flag="tools.omr.measure_extractor:_system_columns_enabled", key_kind="obs", needs=("staff lines", "barline x"),
             ranked_over=(("meter_box", "tools.omr.staged.adjudicators.stroke_owner:page_claim_takes_its_strokes"),),
             asks_note="steps aside for a bracket / brace mark by asking the bracket READER (`_left_edge_marks`), not a claim row",
             note="one rectangle +-0.45 sp wide, the staff's height"),
    Claimant("arc", "slur or tie (the ink its curve runs along)", ("arc",), "gather_arc_claim", GATHER, "ink", ("arc_trace",), 0, True,
             flag="tools.omr.staged.arc_claim:claim_enabled", key_kind="obs", reads="gather_system_arcs",
             needs=("the arc trace on the page strokes", "the detector's arc boxes"),
             note="the trace ERASES its stroke from the cell raster (`gather_system_arcs`, before the cell stroke map): a mutation, so it cannot move after the cell readers"),
    Claimant("hairpin", "hairpin (the ink of its two arms)", ("hairpin",), "gather_hairpin_claim", GATHER, "ink", ("hairpin_trace",), 0, True,
             flag="tools.omr.staged.hairpin_reach:enabled", key_kind="obs", reads="gather_wedge_boxes", needs=("the hairpin read (wedge boxes)",)),
    Claimant("meter_object", "time signature (read once per staff)", ("meter",), "gather_meter_object", GATHER, "ink", ("meter",), 0, True,
             unit_with=("rect", "tools.omr.staged.header_ink:enabled"), flag="tools.omr.staged.meter_object:enabled", key_kind="obs", needs=("the meter header readers",), row_reader="cv_claimed_area"),
    # ROADMAP 2.707 rule 1 (switch OMR_TEXT_MARKS_CLAIM_THEIR_OWN_INK, ON since landing run 16): the numerals at a system's head that the staves read alike, where the reader above claimed nothing
    Claimant("text_meter", "time signature at a system's head, where no time-signature box was drawn", ("meter",), "gather_text_meter_claims", GATHER, "ink", ("meter",), 0, True,
             unit_with=("rect", "tools.omr.staged.header_ink:enabled"), flag="tools.omr.staged.text_marks_claim:enabled", key_kind="obs", asks=("meter",),
             asks_note="never a head the meter object already claimed; it sets the clef's area aside where that is filed before it (`HEADER_ORDER_WITH`)",
             needs=("the meter header readers",), row_reader="cv_text_marks_meter"),
    Claimant("clef", "clef (read from the page)", ("clef",), "gather_clef_pagewide", GATHER, "ink", ("clef",), 0, True,
             unit_with=("rect", "tools.omr.staged.header_ink:enabled"), flag="tools.omr.staged.claims:enabled", key_kind="obs", needs=("staff lines",), row_reader="cv_claimed_register",
             asks=("key_signature", "meter", "leading_column", "bracket"), asks_from=("gather_clef_pagewide", "owned"),
             asks_note="reads the RAW page, not the page minus claimed ink; never asks the barline or the slur"),
    Claimant("column", "the header column (the left edge of the system)", ("leading_column",), "gather_claimed_register", GATHER, "ink", ("leading_column",), 0, True,
             unit_with=("rect", "tools.omr.staged.header_ink:enabled"), flag="tools.omr.staged.claims:enabled", key_kind="obs", asks=("clef",), needs=("clef",)),
    Claimant("key_claim", "key signature (per staff)", ("key_signature",), "gather_key_signature_claim", GATHER, "ink", ("key_signature",), 0, True,
             unit_with=("rect", "tools.omr.staged.header_ink:enabled"), flag="tools.omr.staged.claims:key_enabled", key_kind="obs", asks=("clef",), needs=("clef", "column"), row_reader="cv_key_signature_claim"),
    Claimant("key_object", "key signature (read once per system)", ("key_signature",), "gather_key_object", GATHER, "ink", ("key_signature",), 0, True,
             unit_with=("rect", "tools.omr.staged.header_ink:enabled"), flag="tools.omr.staged.key_object:enabled", key_kind="obs", asks=("clef", "meter"), needs=("key_claim",), row_reader="cv_key_object"),
    Claimant("key_change", "a key change printed inside the line (read once per system)", ("key_signature",), "gather_key_change", GATHER, "rect", ("key_signature",), 0,
             True, flag="tools.omr.staged.key_change:enabled", key_kind="obs", needs=("key_claim",), row_reader="cv_key_change",
             note="ROADMAP 2.380 (ON since 2026-12-02): a group read clean at a bar's opening claims the rectangle of its own marks, standing READ"),
    Claimant("clef_slot", "clef, where the page-wide read found none", ("clef",), "gather_clef_slot_claim", GATHER, "ink", ("clef",), 0, True,
             unit_with=("rect", "tools.omr.staged.header_ink:enabled"), flag="tools.omr.staged.claims:clef_slot_enabled", key_kind="obs", asks=("clef", "leading_column", "key_signature"), needs=("key_object",),
             row_reader="cv_clef_slot_claim"),
    Claimant("word", "words, dynamic letters, bar numbers, instrument names", ("word",), "gather_page_claims", GATHER, "rect", ("word",), 0, True,
             flag="tools.omr.staged.claims:words_first_enabled", key_kind="obs", row_reader="cv_page_claims", asks=("barline", "meter", "clef", "leading_column", "key_signature"),
             asks_note="only for a heading above the first staff or below the last, and it reads the arc traces' rows there; an in-staff word asks no claim",
             needs=("the dynamic letters", "the direction words", "the margin labels", "the printed bar numbers"),
             note="the word reader blanks EVERY detector box before it looks (FINDINGS B.4.7); 2.378 stage 5 (OMR_WORD_OWN_INK, ON since 2026-12-03): a direction word and an instrument name also name their LETTERS as page strokes on the same row "
                  "(`detail.own_ink`; the settle and the page arc reader read those instead of the rectangle)"),
    Claimant("bracket", "brackets and braces", ("bracket",), "gather_page_claims", GATHER, "rect", ("bracket",), 0, True,
             flag="tools.omr.staged.claims:brackets_first_enabled", key_kind="obs", needs=("staff lines",)),
    # ROADMAP 2.707 rule 2 (switch OMR_TEXT_MARKS_CLAIM_THEIR_OWN_INK, ON since landing run 16): before every reader of rests, slashes, accidentals, heads, stems, beams and arcs
    Claimant("word_echo", "a word found again by its own ink (its letters)", ("word",), "gather_text_word_echo_claims", GATHER, "rect", ("word",), 0, True,
             flag="tools.omr.staged.text_marks_claim:enabled", key_kind="obs", asks=("word",), asks_note="never where a READ word already claims the place",
             needs=("the direction words",), row_reader="cv_text_marks_word"),
    Claimant("claim_names", "(off) every earlier rectangle turned into the strokes it holds", ("page_names",), "gather_page_claim_names", "page_claim_names", "ink", (), None, False,
             flag="tools.omr.staged.page_claim_names:enabled",
             asks=("barline", "meter", "clef", "leading_column", "key_signature", "word", "bracket", "arc", "hairpin"),
             note="OFF: it re-files the claims above by page stroke; nothing reads it until it is on"),
    Claimant("page_rests", "rests read on the page", ("whole_rest", "rest"), "gather_page_claim_boxes", "page_claim_names", "ink", ("whole_rest", "rest"), None, True,
             flag="tools.omr.staged.page_claim_names:rests_enabled", filed_as="page_ink",
             asks=("barline", "meter", "clef", "leading_column", "key_signature", "word", "bracket", "arc"), needs=("the detector's rest boxes", "the page strokes"),
             note="NO TIER: the page-rest rows are filed and read by the heads' consult (`ink_owner`) and the page beams, but `_layer_claims` finds no rectangle in them and the "
                  "settle never reads them (the owner `rest` is not in `_OWN_PATH_OWNERS`, the row's value is a list of stroke ordinals; exactly FOUR ordinals would be read as a rectangle)"),
    Claimant("tremolo", "tremolo slashes", ("tremolo",), "gather_page_tremolo", "page_tremolo", "rect", ("tremolo",), 0, True,
             flag="tools.omr.staged.page_tremolo:enabled", filed_as="ink", key_kind="obs", needs=("the stems", "the head boxes"),
             asks_note="asks the detector's head boxes, not a claim row",
             note="a layer claim at tier 0 (`_layer_claims`): FILED as page ink, SETTLED as a rectangle unless OMR_PAGE_CLAIM_TAKES_ITS_STROKES (off)"),
    Claimant("accidental_ink", "accidentals the detector drew no box for", ("accidental_ink",), "gather_page_accidental_ink", "page_accidental_ink", "rect", ("accidental_ink",), 0, True,
             flag="tools.omr.staged.page_accidental_ink:enabled", filed_as="ink", key_kind="obs", needs=("page_rests",),
             asks=("barline", "meter", "clef", "leading_column", "key_signature", "word", "bracket", "arc", "whole_rest", "rest", "tremolo"),
             note="a layer claim at tier 0, filed as a rectangle plus page ink, settled as a rectangle (as the tremolo)"),
    Claimant("boxed_accidental_ink", "accidentals the detector boxed: their own ink, before the heads", ("accidental_ink",), "gather_not_a_note_first", "not_a_note_first",
             "ink", ("accidental_ink",), None, True, flag="tools.omr.staged.not_a_note_first:enabled", filed_as="page_ink", key_kind="obs", row_reader="cv_not_a_note_first",
             needs=("accidental_ink", "the detector's accidental boxes", "the accidental position rows", "the page-head read", "the page strokes"),
             asks=("barline", "meter", "clef", "leading_column", "key_signature", "word", "bracket", "arc", "whole_rest", "rest", "tremolo", "accidental_ink"),
             note="ROADMAP 2.404 r2 (OFF): NO TIER -- no rectangle; obeyed BY INK by the page head claim (`page_heads.file_one_claims` marks, never takes) and by the "
                  "one gate (`ink_owner.ask`: a head box mostly on it is `claimed_by:accidental`; the accidental box never yields to its own ink, `OWN_KINDS`)"),
    Claimant("whole_rest", "whole rest (the detector's box, or the empty-bar search's blob)", ("whole_rest",), SETTLE, SETTLE, "rect", ("whole_rest",), 1, True,
             flag="tools.omr.staged.stroke_owner:whole_rest_claims", key_kind="glyph", needs=("the detector",)),
    Claimant("head_ledger", "notehead and ledger line (the detector's box)", ("head", "ledger"), SETTLE, SETTLE, "rect", ("head", "ledger"), 2, True,
             key_kind="glyph", needs=("the detector",)),
    Claimant("page_heads", "notehead (read once on the page)", ("head",), "file_one_claims", "page_heads", "ink", ("head",), 2, True,
             flag="tools.omr.staged.page_heads:ledger_enabled", key_kind="page_head", needs=("the page-head read", "the page strokes"),
             asks=("tremolo", "accidental_ink", "whole_rest", "rest"),
             asks_note="only claims that name page strokes at unit page_ink; an arc / a rectangle claim is not asked"),
    Claimant("page_stems", "(off) stems read on the page", ("stem",), "gather_page_stems", "page_stems", "ink", (), None, False,
             flag="tools.omr.staged.page_stems:enabled", asks=("arc", "tremolo", "accidental_ink", "whole_rest", "rest", "head"), needs=("page_heads",)),
    Claimant("page_beams", "(off) beams read on the page", ("beam",), "gather_page_beams", "page_beams", "ink", (), None, False,
             flag="tools.omr.staged.page_beams:enabled", asks=("arc", "tremolo", "accidental_ink", "whole_rest", "rest", "head", "stem"), needs=("page_stems",)),
    # ROADMAP 2.402 (OFF): the beams read once on the page from their INK (band ink less every earlier page-wide claim's page strokes and the word letters
    # held by area); files no claim row yet (its readings, `Q.PAGE_BEAM_INK` / `Q.BEAM_INK_AT_STEM`, are what the one beam count reads). Head / stem
    # claims are not set aside (a beam is a page-wide mark, before the heads).
    Claimant("beam_ink", "(on) beams read once on the page from their ink (files no claim)", (), "gather_beam_ink", "beam_ink", "ink", (), None, True,
             flag="tools.omr.staged.beam_ink:enabled", filed_as="Q.PAGE_BEAM_INK",
             asks=("arc", "hairpin", "tremolo", "accidental_ink", "whole_rest", "rest", "word", "clef", "key_signature", "meter", "leading_column"),
             needs=("the page strokes", "the cell stroke maps")),
    Claimant("page_arcs", "slurs and ties read again on the page (files no claim)", (), "gather_page_arcs", "page_arcs", "rect", (), None, True,
             flag="tools.omr.staged.page_arcs:enabled", filed_as="Q.PAGE_ARC",
             asks=("meter", "clef", "key_signature", "leading_column", "word", "bracket", "hairpin"), needs=("the page strokes",),
             asks_note="the OTHER arc reader (the system trace is `arc`): it runs after the hairpin read and claim and asks them -- `inputs_from_rows` takes the hairpin's "
                       "detector boxes and any hairpin claim row that carries a page box -- plus the rectangles of the header, word and bracket claims; it never asks the barline "
                       "or the slur claim, and files no `Q.CLAIMED_AREA` row"),
    # ROADMAP 2.719 (default ON): staccatos, wedges, accents and trills, surest first, after everything one of them could be mistaken for
    Claimant("note_marks", "staccatos, accents and trills, read from their own ink", ("note_mark",), "gather_note_marks", "note_mark_ink", "ink", ("note_mark",), None, True,
             flag="tools.omr.staged.note_mark_ink:enabled", filed_as="page_ink", key_kind="obs", row_reader="cv_note_marks",
             asks=("clef", "meter", "word", "arc", "hairpin", "tremolo", "accidental_ink", "whole_rest", "rest", "head"),
             needs=("page_heads", "page_arcs", "the page strokes"),
             note="NO TIER: a mark takes only strokes no earlier claim holds (a dot touching its own note's head names it and takes nothing)"),
    # ROADMAP 2.687 move 1 (switch OMR_NOTE_STEMS_BY_INK, default ON): every stem of the page read ONCE from its ink, after the page-wide pass (the heads
    # read and claimed), and its ink claimed by page stroke (owner `stem`, source `note_stems`). It asks every page-stroke claim filed before it (a stroke
    # another reader named it may mark, never take, [3.4]) and the barline's rectangle (an upright on a barline's own column is the barline's). NO TIER:
    # the settle does not read it (the `stem` consumer below still takes what nobody claimed); the one gate leaves its claim to its own rule
    # (`ink_owner.ASKED_BY_THEIR_OWN_RULE`, `family_precision._box_on_a_note_stem`).
    Claimant("note_stems", "stems read once on the page from their ink, with the heads their ink touches", ("stem",), "gather_note_stems", "note_stems", "ink", (), None,
             True, flag="tools.omr.staged.note_stems:enabled", filed_as="page_ink", key_kind="obs", row_reader="note_stem_ink",
             asks=("barline", "arc", "hairpin", "tremolo", "accidental_ink", "whole_rest", "rest", "word", "head", "note_mark"),
             asks_note="asks every claim row that names page strokes (`note_stems.claimed_page_strokes`) and the barline's rectangle (`barlines_from_log`)",
             needs=("page_heads", "the page strokes", "the detector's head boxes")),
    Claimant("accidental", "accidental (the detector's box)", ("accidental",), SETTLE, SETTLE, "rect", ("accidental",), 3, True, key_kind="glyph", needs=("the detector",)),
    Claimant("arc_hairpin_box", "slur, tie or hairpin (the detector's box)", ("arc", "hairpin"), SETTLE, SETTLE, "rect", ("arc", "hairpin"), 4, True, key_kind="glyph",
             needs=("the detector",)),
    Claimant("dynamic_text_box", "dynamic letter or printed text (the detector's box)", ("dynamic", "text"), SETTLE, SETTLE, "rect", ("dynamic", "text"), 5, True, key_kind="glyph",
             needs=("the detector",)),
    Claimant("mark_dot_box", "articulation, ornament or dot (the detector's box)", ("mark", "dot"), SETTLE, SETTLE, "rect", ("mark", "dot"), 5, True, key_kind="glyph",
             needs=("the detector",)),
    Claimant("rest_box", "rest (the detector's box)", ("rest",), SETTLE, SETTLE, "rect", ("rest",), 6, True, key_kind="glyph", needs=("the detector",)),
    Claimant("stem", "stem (takes the ink nobody claimed)", ("stem",), SETTLE, SETTLE, "ink", ("stem",), CONSUMER, True, needs=("head_ledger", "page_heads")),
    Claimant("beam", "beam (takes the ink nobody claimed)", ("beam",), SETTLE, SETTLE, "ink", ("beam",), CONSUMER, True, needs=("stem",)),
    Claimant("flag", "flag (takes the ink nobody claimed)", ("flag",), SETTLE, SETTLE, "ink", ("flag",), CONSUMER, True, needs=("stem",)),
)

# ROADMAP 2.378 stage 6b (2026-12-02): ONE READER OF RECORD PER MARK. The grouping lives HERE, once (`benchmarks/claim-order-2026-12/stage6_count.py` derives its own
# from it): `name -> (mark, of_record, why)`. Two claimants of one mark meeting on one ink are ONE MARK READ TWICE (a reading and its witness: they agree, so moving
# one past the other changes nothing); two of different marks are a real contention the order decides. NOTHING in the pipeline reads `of_record`: bench and readout only.
# The design's witnesses (FINDINGS "Stage 6 design" section 3): the detector's time-signature, notehead, slur, dynamic and rest boxes, the per-staff key claim.
MARKS: Dict[str, Tuple[str, bool, str]] = {
    "meter_box": ("time signature", False, "the detector's box: where meter_object looks"),
    "meter_object": ("time signature", True, "read once per staff"),
    "barline": ("barline", True, ""),
    "arc": ("slur/tie", True, "the reader whose claim holds the slur's ink today; the page arc reader becomes the one of record in lane 6g"),
    "hairpin": ("hairpin", True, ""),
    "text_meter": ("time signature", False, "the numerals where meter_object claimed nothing (2.707): a second reading of the same mark"),
    "clef": ("clef", True, "read from the page"),
    "clef_slot": ("clef", False, "the fallback second reader where the page-wide read found none"),
    "column": ("header column", True, ""),
    "key_claim": ("key", False, "per-staff key claim: the witness of key_object"),
    "key_object": ("key", True, "read once per system"),
    "key_change": ("key", False, "a key change printed inside the line (2.380): a second reading of the key mark, a witness of key_object"),
    "word": ("letters", True, "words, dynamic letters, bar numbers, instrument names"),
    "word_echo": ("letters", False, "a word found again by its ink (2.707), where word claimed nothing"),
    "bracket": ("bracket", True, ""),
    "claim_names": ("claim names", True, "OFF"),
    "page_rests": ("rest", True, "the rests' reader of record"),
    "tremolo": ("tremolo slash", True, ""),
    "accidental_ink": ("accidental", True, "reads only where the detector drew no accidental box"),
    "boxed_accidental_ink": ("accidental", False, "the claim of the detector's accidental box on its own ink (2.404 r2): the box read again, its ink held before the heads"),
    "whole_rest": ("rest", False, "the detector's box or the empty-bar blob"),
    "head_ledger": ("notehead", False, "the detector's box: where page_heads looks"),
    "page_heads": ("notehead", True, "read once on the page"),
    "page_stems": ("stem", True, "OFF"),
    "note_stems": ("stem", False, "ON (2.687, landed 2026-12-29): a second reading of the stem, from its ink, and the one the head's stem is read from; the consumer still takes what nobody claimed"),
    "page_beams": ("beam", True, "OFF"),
    "beam_ink": ("beam", False, "ON (2.402, landed 2026-12-10): files no claim today, a second reading of the beam (its count is what the one beam count reads with the flag on)"),
    "page_arcs": ("slur/tie", False, "files no claim today: a second reading until lane 6g"),
    "accidental": ("accidental", True, "the detector's box"),
    "arc_hairpin_box": ("slur/tie or hairpin", False, "the detector's box: a witness of the slur readers, or of the hairpin"),
    "dynamic_text_box": ("letters", False, "the detector's box: a witness of word"),
    "mark_dot_box": ("articulation/dot", True, "the detector's box; the only reader of its mark"),
    "note_marks": ("articulation/dot", False, "OFF (2.719): staccatos, accents and trills from their own ink; the reader of record of those marks once it lands"),
    "rest_box": ("rest", False, "the detector's box: a witness of page_rests"),
    "stem": ("stem", True, "consumer"),
    "beam": ("beam", True, "consumer"),
    "flag": ("flag", True, "consumer"),
}
#: Names the settle files a candidate under when it names no claimant (the FAMILY: `claimant or family`): their mark, so a count by claimant stays whole.
FAMILY_MARKS: Dict[str, str] = {"head": "notehead", "dynamic": "letters", "rest": "rest"}
#: Marks that are two names for one piece of ink: the detector's slur-or-hairpin box reads the slur and the hairpin both.
MARK_ALSO_SAME: Tuple[Tuple[str, str], ...] = (("slur/tie or hairpin", "slur/tie"), ("slur/tie or hairpin", "hairpin"))
#: Claimants that read ONE key accidental under two names (the detector's accidental box on a header's key accidental): the same ink.
SAME_INK_NAMES: Tuple[frozenset, ...] = (frozenset({"accidental", "key_claim", "key_object"}),)

CLAIM_ORDER = tuple(replace(c, mark=MARKS[c.name][0], of_record=MARKS[c.name][1]) if c.name in MARKS else c for c in CLAIM_ORDER)
NAMES: Tuple[str, ...] = tuple(c.name for c in CLAIM_ORDER)

#: ROADMAP 2.378 stage 4e: the order of the HEADER claimants under `OMR_HEADER_OWN_INK` ON, as a musician reads the start of a staff: the clef, then the key signature, then the time
#: signature (the numbers after the key). `(flag predicate, claimant names in the order they are read, what each asks first)`. The default list above still describes today
#: (the time signature read BEFORE the clef and the key); the settle's rank is untouched by the flag. `check` derives the flag-ON call sequence from gather.gather()'s AST
#: (the calls under `if _own_order:`) and asks it to be this one.
HEADER_ORDER_WITH: Tuple[str, Tuple[str, ...], Dict[str, Tuple[str, ...]]] = (
    "tools.omr.staged.header_ink:enabled",
    ("clef", "column", "key_claim", "key_object", "key_change", "clef_slot", "meter_object", "text_meter"),
    {"key_object": ("clef",), "meter_object": ("clef", "key_signature"), "text_meter": ("meter", "clef")},
)


#: ROADMAP 2.378 stage 6c: with `OMR_BRACKET_OWN_INK` ON the bracket claimant stands RIGHT AFTER the barline (before the slur trace, the hairpin, the clef, the header column, the key, the
#: time signature, the words): `(the flag predicate, the claimant that moves, the claimant it follows)`. The written list above still describes today (the bracket filed with the words, last
#: of the header and the words); `ranking()` takes this order under the flag, and `gather.gather()` calls `gather_bracket_claim` on its own line after the barline claim and the page map
#: (`test_bracket_ink_2_378_s6c` pins both). The driver (`page_pass`) is untouched: the bracket is not a step of it.
BRACKET_ORDER_WITH: Tuple[str, str, str] = ("tools.omr.staged.bracket_ink:enabled", "bracket", "barline")


def bracket_first_on() -> bool:
    mod, _, fn = BRACKET_ORDER_WITH[0].partition(":")
    return bool(getattr(importlib.import_module(mod), fn)())


#: ROADMAP 2.378 stage 6l (flag `OMR_BARLINE_CLAIM_FIRST`, default ON since 2026-12-06): the barline claim stands FIRST, before the time-signature box the detector drew: `(the flag predicate, the
#: claimant that moves, the claimant it stands before)`. The cause: a reader that claims late leaves its ink "contested" for whoever asks earlier -- on Brahms p8 the detector's
#: `timeSig4` box on a barline's stroke stood above the barline's own claim, the stroke stayed contested, and a quarter rest was written from barline ink (Sean: "Part of a barline - not a
#: rest"). The written list above still describes today; `ranking()` and `page_pass.written_names()` take this order under the flag (the order DATA, no second call path: `gather()`
#: already calls the barline claim first, ahead of the detector). The bench's move 1 (`order_barline_above_meter_box.json`) is this same order.
BARLINE_ORDER_WITH: Tuple[str, str, str] = ("tools.omr.staged.claim_order:barline_first_on", "barline", "meter_box")
ENV_BARLINE_FIRST = "OMR_BARLINE_CLAIM_FIRST"


def barline_first_on() -> bool:
    """`OMR_BARLINE_CLAIM_FIRST` (ROADMAP 2.378 stage 6l), default ON since 2026-12-06 (an explicit 0/false/no/off/empty disables)."""
    return os.environ.get(ENV_BARLINE_FIRST, "1").strip().lower() not in ("", "0", "false", "no", "off")


#: ROADMAP 2.623 round 6 (switch `OMR_SLASH_READ_IN_ORDER_BY_INK`, LANDED ON 2026-12-23, default ON): with it ON the tremolo slash is read and claims in Sean's reading order (2026-10-16:
#: notehead, stem, beam or flag, chords sharing a stem, then a tremolo slash) -- RIGHT AFTER the beam ink, so after the head claim and the accidental ink --
#: by the claimed INK of the earlier READ claims. `(the flag predicate, the claimant that moves, the claimant it follows, {claimant: its asks with the flag ON},
#: {claimant: its needs with the flag ON})`: the slash asks every earlier claim it gives way to and the heads; the readers it now follows no longer ask it (their
#: asks were the old order's). The written list above still describes the default; `page_pass.written_names()` takes this order under the flag, and
#: `gather.gather()`'s OFF-ledger call lines carry it in the branch `_slash_in_order` (`gather_call_sequence(slash_in_order=True)`). The settle's rank is untouched:
#: the slash claim stays a tier-0 layer claim, filed as page ink and settled as a rectangle; a stroke an earlier READ claim names it MARKS, never takes.
TREMOLO_ORDER_WITH: Tuple[str, str, str, Dict[str, Tuple[str, ...]], Dict[str, Tuple[str, ...]]] = (
    "tools.omr.staged.page_tremolo:in_order_enabled", "tremolo", "beam_ink",
    {"tremolo": ("key_signature", "clef", "leading_column", "meter", "word", "bracket", "rest", "whole_rest", "accidental_ink", "arc", "hairpin", "head"),
     "accidental_ink": ("barline", "meter", "clef", "leading_column", "key_signature", "word", "bracket", "arc", "whole_rest", "rest"),
     "boxed_accidental_ink": ("barline", "meter", "clef", "leading_column", "key_signature", "word", "bracket", "arc", "whole_rest", "rest", "accidental_ink"),
     "page_heads": ("accidental_ink", "whole_rest", "rest"),
     "page_stems": ("arc", "accidental_ink", "whole_rest", "rest", "head"),
     "page_beams": ("arc", "accidental_ink", "whole_rest", "rest", "head", "stem"),
     "beam_ink": ("arc", "hairpin", "accidental_ink", "whole_rest", "rest", "word", "clef", "key_signature", "meter", "leading_column")},
    {"tremolo": ("the stems", "page_heads", "beam_ink")},
)
#: the name of `gather.gather()`'s local that holds the switch (its OFF-ledger call lines branch on it)
TREMOLO_ORDER_BRANCH = "_slash_in_order"


def tremolo_in_order_on() -> bool:
    mod, _, fn = TREMOLO_ORDER_WITH[0].partition(":")
    return bool(getattr(importlib.import_module(mod), fn)())


def _move_before(order: Sequence[Claimant], moved: str, before: str) -> Tuple[Claimant, ...]:
    ent = {c.name: c for c in order}
    rest = [c for c in order if c.name != moved]
    at = next(i for i, c in enumerate(rest) if c.name == before)
    return tuple(rest[:at] + [ent[moved]] + rest[at:])


def barline_first_order() -> Tuple[Claimant, ...]:
    """`CLAIM_ORDER` with the barline claimant moved to stand before the time-signature box (`BARLINE_ORDER_WITH`)."""
    return _move_before(CLAIM_ORDER, BARLINE_ORDER_WITH[1], BARLINE_ORDER_WITH[2])


def bracket_first_order() -> Tuple[Claimant, ...]:
    """`CLAIM_ORDER` with the bracket claimant moved to stand right after the barline (`BRACKET_ORDER_WITH`), on top of the barline-first order where that flag is ON."""
    _flag, moved, after = BRACKET_ORDER_WITH
    base = barline_first_order() if barline_first_on() else CLAIM_ORDER
    ent = {c.name: c for c in base}
    rest = [c for c in base if c.name != moved]
    at = next(i for i, c in enumerate(rest) if c.name == after)
    return tuple(rest[:at + 1] + [ent[moved]] + rest[at + 1:])


def flagged_order() -> Tuple[Claimant, ...]:
    """The order the settle reads with the lane flags ON: `CLAIM_ORDER`, the barline first (`OMR_BARLINE_CLAIM_FIRST`), the bracket right after the barline (`OMR_BRACKET_OWN_INK`)."""
    if bracket_first_on():
        return bracket_first_order()
    return barline_first_order() if barline_first_on() else CLAIM_ORDER


def mark_of(name: str, marks: Optional[Dict[str, str]] = None) -> str:
    """The mark a claimant (or a family name the settle files a candidate under) reads; a name the table does not know is its own mark. `marks` = a control's override
    `{name: mark}` (the planted control groups `rest_box` with `mark_dot_box`)."""
    if marks and name in marks:
        return marks[name]
    if name in MARKS:
        return MARKS[name][0]
    return FAMILY_MARKS.get(name, name)


def same_mark(a: str, b: str, marks: Optional[Dict[str, str]] = None) -> bool:
    """True when two claimants read ONE mark: the same mark, or two names for one ink (`MARK_ALSO_SAME`, `SAME_INK_NAMES`). Two different marks are never merged."""
    ma, mb = mark_of(a, marks), mark_of(b, marks)
    if ma == mb or (ma, mb) in MARK_ALSO_SAME or (mb, ma) in MARK_ALSO_SAME:
        return True
    return any({a, b} <= g for g in SAME_INK_NAMES)

#: Pairs that can stand on ONE ink (FINDINGS B.4). `(a, b, where)`. The check asks, of each pair, whether the one that comes LATER asks the earlier one first (d),
#: and whether two tier-0 claimants of different key kinds have an order rule (e). Only what the code and Sean's tiles have shown; not every pair that could.
CONTENTIONS: Tuple[Tuple[str, str, str], ...] = (
    ("arc", "clef", "B.4.1: the slur's trace takes ink a clef, key, meter or word was read from"),
    ("arc", "key_claim", "B.4.1"),
    ("arc", "key_object", "B.4.1"),
    ("arc", "meter_object", "B.4.1"),
    ("arc", "word", "B.4.1"),
    ("meter_box", "barline", "B.4.2: Brahms tile 17, Sean 'part of a barline'; ROADMAP 2.371 r2"),
    ("barline", "clef", "B.4.3: the clef reader reads the raw page, barline ink and all; ROADMAP 2.376 (Sean's nine Brahms p10 bass-clef tiles)"),
    ("arc", "hairpin", "B.4.4 (the SYSTEM arc trace only; the page arc reader runs after the hairpin and asks it): the trace runs before the hairpin is read and neither asks the other; ROADMAP 2.377"),
)


@dataclass(frozen=True)
class Gap:
    """One ACCEPTED disagreement between the order and the code, in plain words. `finds` = the exact finding ids it covers: the check is green only while every
    id is still found (a gap nothing reports any more is STALE, red) and every finding is covered. A fix deletes the gap."""
    reason: str
    belongs_to: str
    finds: Tuple[str, ...]


ACCEPTED_GAPS: Dict[str, Gap] = {
    "clef_asks_what_is_not_filed_yet": Gap(
        "The clef reader collects the key, the header column and the bracket claims into its 'already held' list, but the call runs BEFORE they are filed "
        "(only the meter is); its own docstring says it runs after them. So it never skips ink they hold.",
        "ROADMAP 2.376 (Sean's nine Brahms p10 bass-clef tiles); FINDINGS A.3 item 1",
        ("c:clef>bracket", "c:clef>key_signature", "c:clef>leading_column")),
    "clef_reads_barline_ink": Gap(
        "The clef is read from the raw page, so a barline's ink beside a bass clef can be read into the clef; the clef reader never asks the barline's claim "
        "(the fix, barline ink handed to the clef reader as a mask, `OMR_BARLINE_INK_FIRST`, is ON since 2026-12-02; the order list does not yet carry that ask).",
        "ROADMAP 2.376; FINDINGS B.4.3",
        ("d:clef>barline",)),
    "slur_trace_before_header_marks_and_words": Gap(
        "A slur's ink is claimed first; the clef, key, time signature and words are read after and never ask what the slur already holds, so where a slur "
        "crosses one of them the slur keeps the ink. (Sean has not yet ruled whose ink a crossing is: FINDINGS question E1.)",
        "ROADMAP 2.378 stage 4; FINDINGS B.4.1",
        ("d:clef>arc", "d:key_claim>arc", "d:key_object>arc", "d:meter_object>arc", "d:word>arc")),
    "hairpin_read_after_slur_trace": Gap(
        "The SYSTEM arc trace and claim run before the hairpin is read, and neither asks the other, so a hairpin's arm can be taken as part of a slur. (The page arc "
        "reader runs after the hairpin and asks it: it is not this gap.)",
        "ROADMAP 2.377; FINDINGS B.4.4 as corrected in the Stage 1 section",
        ("d:hairpin>arc",)),
    "meter_box_beats_barline_by_key_string": Gap(
        "A detector time-signature box standing on a barline's column wins it, only because 'glyph/...' sorts before 'obs:...'; no rule says the barline "
        "reads first (the rule exists only under OMR_PAGE_CLAIM_TAKES_ITS_STROKES, which is OFF).",
        "ROADMAP 2.371 r2 (Brahms tile 17, Sean 'part of a barline'); FINDINGS B.4.2",
        ("e:meter_box>barline",)),
    "layers_header_marks_and_brackets": Gap(
        "The plan puts barlines and brackets, then clef/key/meter, then words, then slurs and hairpins; the code tries slurs and hairpins first, then the header, "
        "then words, then the bracket last.",
        "ROADMAP 2.378 stages 2 and 4; FINDINGS B.2",
        ("b:layers:arc_hairpin>barline_bracket", "b:layers:arc_hairpin>clef_key_meter", "b:layers:clef_key_meter>barline_bracket",
         "b:layers:word_dynamic>barline_bracket")),
    "layers_dynamic_box_after_heads": Gap(
        "The plan puts dynamics before the heads; the detector's dynamic box is tried at tier 5, after heads and accidentals (only the page-wide word claim, "
        "which holds a dynamic's spelled letters, is first).",
        "ROADMAP 2.378 stage 2; FINDINGS B.2",
        ("b:layers:accidental>word_dynamic", "b:layers:accidental_ink>word_dynamic", "b:layers:arc_hairpin>word_dynamic", "b:layers:head>word_dynamic",
         "b:layers:tremolo>word_dynamic", "b:layers:whole_rest>word_dynamic")),
    "layers_arc_box_after_heads": Gap(
        "The plan puts slurs and hairpins before the heads; the detector's slur / hairpin box is tried at tier 4, after heads and accidentals "
        "(only the traced ink is first).",
        "ROADMAP 2.378 stage 2; FINDINGS B.2",
        ("b:layers:accidental>arc_hairpin", "b:layers:accidental_ink>arc_hairpin", "b:layers:head>arc_hairpin", "b:layers:tremolo>arc_hairpin",
         "b:layers:whole_rest>arc_hairpin")),
    "layers_slashes_and_accidental_ink_before_whole_rest": Gap(
        "The plan puts a whole rest before a tremolo slash and a page accidental's ink; the code tries the slash and the accidental ink first (tier 0 against tier 1).",
        "ROADMAP 2.378 stage 2; FINDINGS B.2",
        ("b:layers:accidental_ink>whole_rest", "b:layers:tremolo>whole_rest")),
    "layers_consumers_before_accidentals_rests_dots": Gap(
        "The plan lets stems, beams and flags read what the heads left and then the accidentals, rests and dots; the code tries accidentals, rests and dots "
        "first and gives the stem, beam and flag only what nobody claimed.",
        "ROADMAP 2.378 stage 2; FINDINGS B.2",
        ("b:layers:accidental>stem_beam_flag", "b:layers:dot_mark>stem_beam_flag", "b:layers:rest>stem_beam_flag")),
    "layers_dots_before_rests": Gap(
        "The plan puts a rest before a dot or an articulation; the code tries them together at tier 5 and the rest box last, at tier 6.",
        "ROADMAP 2.378 stage 2; FINDINGS B.2",
        ("b:layers:dot_mark>rest",)),
}


# ── 2b. the rank the settle takes from the list (ROADMAP 2.378 stage 2) ─────────────────────────────────────────────

#: the one environment variable of the bench (ROADMAP 2.378 stage 2; no behaviour flag, no default flip): the path of a JSON file holding a list of claimant
#: NAMES (`NAMES`, each exactly once, or `{"order": [...]}`). Unset or empty = `CLAIM_ORDER` as written. Read by `ranking()` only.
ENV_ORDER = "OMR_CLAIM_ORDER_FILE"


def order_from_names(names: Sequence[str]) -> Tuple[Claimant, ...]:
    """`CLAIM_ORDER` re-listed in `names`. Every claimant exactly once: a bench order that drops or invents one is refused, never half-read."""
    names = list(names)
    ent = {c.name: c for c in CLAIM_ORDER}
    bad = [n for n in names if n not in ent]
    dup = sorted({n for n in names if names.count(n) > 1})
    miss = [n for n in NAMES if n not in names]
    if bad or dup or miss:
        raise ValueError("a claim order names every claimant of CLAIM_ORDER exactly once (unknown: %s, twice: %s, missing: %s)" % (bad, dup, miss))
    return tuple(ent[n] for n in names)


def load_order_file(path: Any) -> Tuple[Claimant, ...]:
    """The order a bench file names (`ENV_ORDER`): a JSON list of claimant names, or an object with the list under `order`."""
    data = json.loads(pathlib.Path(path).read_text())
    if isinstance(data, dict):
        data = data.get("order")
    if not isinstance(data, list) or not all(isinstance(n, str) for n in data):
        raise ValueError("%s: expected a JSON list of claimant names (or {\"order\": [...]})" % path)
    return order_from_names(data)


class _Ident:
    """How the settle tells ONE candidate claim to its claimant. Identification does not depend on the order (an order only permutes the same claimants):
    a detector box (key `glyph/...`) is the settle claimant of its family; a page head (`page_head/...`) and a found whole rest (`found_whole_rest/...`) are
    theirs; a filed row (`obs:...`) is the claimant of its owner family, told apart by the row's reader where two claimants file one owner (the clef, the key)."""

    def __init__(self) -> None:
        self.settle: Dict[str, str] = {}
        self.rows: Dict[str, List[Claimant]] = {}
        for c in CLAIM_ORDER:
            if not isinstance(c.tier, int):
                continue
            for f in c.families:
                if c.reader == SETTLE:
                    self.settle.setdefault(f, c.name)
                else:
                    self.rows.setdefault(f, []).append(c)


_IDENT: List[_Ident] = []


def claimant_of(family: str, key: str, reader: str = "") -> Optional[str]:
    """The name in `CLAIM_ORDER` of the claimant that filed a candidate: `(family, key, the row's reader)`. None = no claimant of the list (a consumer's mark,
    a family the list does not know). Pure."""
    if not _IDENT:
        _IDENT.append(_Ident())
    t = _IDENT[0]
    if key.startswith("glyph/"):
        return t.settle.get(family)
    if key.startswith("page_head/"):
        return "page_heads"
    if key.startswith("found_whole_rest/"):
        return "whole_rest"
    rows = t.rows.get(family)
    if rows:
        if len(rows) > 1:
            for c in rows:
                if c.row_reader and c.row_reader == reader:
                    return c.name
        return rows[0].name
    return t.settle.get(family)


def _shares_rank(a: Claimant, b: Claimant) -> bool:
    """Two claimants listed NEXT TO EACH OTHER that the settle has never ordered against each other keep today's order between them (the key string) instead of
    a rank: one reader's two kinds of rows (the words and the brackets `gather_page_claims` files together, interleaved), the detector boxes of one tier
    (a dot and a dynamic letter are tried together), the consumers."""
    if a.tier == CONSUMER and b.tier == CONSUMER:
        return True
    if isinstance(a.tier, int) and a.tier == b.tier:
        if a.tier >= 1:
            return True
        return a.reader != SETTLE and a.reader == b.reader
    return False


class Ranking:
    """The rank the settle takes from an order (a list of `Claimant`): `rank[name]` = the index of its group; claimants that share a rank (`_shares_rank`) are
    ordered by key string as before. `of(...)` = the rank of one candidate claim; the settle sorts by `(rank, key)`. Built once per order, pure.

    A candidate no claimant of the list claims as: a filed area claim of an unknown family stands with the LAST tier-0 claimant (it was a tier-0 claim before; its
    place among the others by filing time is not expressible -- not met on any default path); anything else stands LAST (the consumers' and unknown marks'
    place before: tier 99)."""

    def __init__(self, order: Sequence[Claimant], *, flagged: bool = False) -> None:
        self.flagged = bool(flagged)         # ROADMAP 2.378 stage 6c: the order a switched-ON lane reads (`bracket_first_order`): a listed order that is still "the production order" for the settle's other readers
        self._claimants: Tuple[Claimant, ...] = tuple(order)
        self.names: Tuple[str, ...] = tuple(c.name for c in order)
        self.rank: Dict[str, int] = {}
        g = -1
        prev: Optional[Claimant] = None
        for c in order:
            if prev is None or not _shares_rank(prev, c):
                g += 1
            self.rank[c.name] = g
            prev = c
        self.last: int = g + 1
        t0 = [self.rank[c.name] for c in order if c.tier == 0]
        self.last_area: int = max(t0) if t0 else 0

    @property
    def is_default(self) -> bool:
        """True when this is `CLAIM_ORDER` as written (the production order)."""
        return self.names == NAMES or self.flagged

    def family_rank(self) -> Tuple[Dict[str, int], int]:
        """ROADMAP 2.378 stage 3. `({family: rank}, last)`: where this order puts each FAMILY the settle sees, for the one reader that asks "is this claim EARLIER than
        that box's own" by family (`adjudicators/ink_consult.held_by_earlier`). A family two claimants file (the meter: the detector's box and the header's row) takes
        the EARLIER one's rank; the consumers (stem, beam, flag) and any family the list does not know stand at `last`, after every claimant. Used only under a
        bench order: with the default order that reader keeps `stroke_owner.TIERS`, byte for byte."""
        out: Dict[str, int] = {}
        for c in self._claimants:
            if not isinstance(c.tier, int):
                continue
            r = self.rank[c.name]
            for f in c.families:
                out[f] = min(out.get(f, r), r)
        return out, self.last

    def of(self, family: str, key: str, area: bool = False, claimant: Optional[str] = None, reader: str = "") -> int:
        name = claimant if claimant else claimant_of(family, key, reader)
        if name is not None and name in self.rank:
            return self.rank[name]
        return self.last_area if area else self.last

    def of_candidate(self, c: Dict[str, Any]) -> int:
        """The rank of a candidate dict (`stroke_owner.own_strokes`' entries: key, family, how, and `claimant` when the settle filed it)."""
        return self.of(str(c.get("family") or ""), str(c.get("key") or ""), c.get("how") == "area", c.get("claimant") or None)


_RANKINGS: Dict[Any, Ranking] = {}


def ranking(order: Optional[Sequence[Claimant]] = None) -> Ranking:
    """The `Ranking` the settle uses: `order` when given (the function argument of the bench), else the file `ENV_ORDER` names, else `CLAIM_ORDER`."""
    if order is not None:
        return Ranking(order)
    path = os.environ.get(ENV_ORDER, "").strip()
    if not path:
        if bracket_first_on() or barline_first_on():   # ROADMAP 2.378 stage 6c (flag OMR_BRACKET_OWN_INK, default ON since 2026-12-06): the bracket stands right after the barline; stage 6l (OMR_BARLINE_CLAIM_FIRST): the barline stands first
            fk = ("flagged", barline_first_on(), bracket_first_on())
            if fk not in _RANKINGS:
                # the bracket alone is "the production order" for the ink consult (`flagged`); a barline moved ahead of the time-signature box is read by the consult too, as the bench's move 1 was
                _RANKINGS[fk] = Ranking(flagged_order(), flagged=not barline_first_on())
            return _RANKINGS[fk]
        if None not in _RANKINGS:
            _RANKINGS[None] = Ranking(CLAIM_ORDER)
        return _RANKINGS[None]
    st = os.stat(path)
    k = (path, st.st_mtime_ns, st.st_size)
    if k not in _RANKINGS:
        _RANKINGS[k] = Ranking(load_order_file(path))
    return _RANKINGS[k]


def legacy_sort_key(tiers: Sequence[Sequence[str]], family: str, key: str, area: bool = False) -> Tuple[int, str]:
    """What the settle sorted by BEFORE stage 2: `(the family's tier in stroke_owner.TIERS, the key string)`, a family of no tier = 0 if it is an area claim else
    99. Kept only so the identity control can say, claim by claim, that the list's default rank orders exactly as this did."""
    t = {f: i for i, fs in enumerate(tiers) for f in fs}
    return (t.get(family, 0 if area else 99), key)


# ── the derivations ──────────────────────────────────────────────────────────────────────────────────────────────

_STAGED_DIR = pathlib.Path(__file__).resolve().parent


_TREES: Dict[Tuple[str, int], ast.Module] = {}


def _tree(path: pathlib.Path) -> ast.Module:
    """The parsed source of `path`, parsed once per file version (gather.py is 18,000 lines)."""
    key = (str(path), path.stat().st_mtime_ns)
    if key not in _TREES:
        _TREES[key] = ast.parse(path.read_text())
    return _TREES[key]


def _func(tree: ast.Module, name: str) -> Optional[ast.FunctionDef]:
    return next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name), None)


def _callee(call: ast.Call) -> Optional[str]:
    f = call.func
    return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None


#: ROADMAP 2.378 stage 2: where the settle's rank is handed down (file under `staged/`, function, the call inside it, the keyword the rank travels by). The check reads
#: each from the AST: a call that stops passing the rank means the settle no longer takes its order from the list.
SETTLE_RANK_WIRING: Tuple[Tuple[str, str, str, str], ...] = (
    ("adjudicators/stroke_owner.py", "_settle_view", "own_strokes", "rank"),
    ("adjudicators/stroke_owner.py", "_page_ledger", "pool", "rank"),
    ("stroke_owner.py", "own_strokes", "own_strokes", "rank"),            # the settle's own recursion (the beam-ink head pass)
)


def settle_reads_rank(root: Optional[pathlib.Path] = None) -> Dict[str, bool]:
    """`{"file:function>call": whether that call passes the keyword}` for each entry of `SETTLE_RANK_WIRING`, read from the source under `root` (default: this tree)."""
    root = root or _STAGED_DIR
    out: Dict[str, bool] = {}
    for rel, fname, callee, kw in SETTLE_RANK_WIRING:
        fn = _func(_tree(root / rel), fname)
        calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call) and _callee(n) == callee] if fn is not None else []
        out["%s:%s>%s" % (rel, fname, callee)] = bool(calls) and all(any(k.arg == kw for k in n.keywords) for n in calls)
    return out


def _own_order_branch(test: ast.expr, name: str = "_own_order") -> Optional[bool]:
    """True where an `if` test is the flag name `name` (default `_own_order`: its body runs with `OMR_HEADER_OWN_INK` ON), False where it is `not name`, else None.
    ROADMAP 2.623 round 6: `name` "_slash_in_order" is `OMR_SLASH_READ_IN_ORDER_BY_INK`'s branch (`TREMOLO_ORDER_WITH`)."""
    if isinstance(test, ast.Name) and test.id == name:
        return True
    if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not) and isinstance(test.operand, ast.Name) and test.operand.id == name:
        return False
    return None


def gather_call_sequence(names: Iterable[str], path: Optional[pathlib.Path] = None, own_ink: bool = False, slash_in_order: bool = False) -> List[Tuple[str, int]]:
    """`[(function name, line)]`, in source order, of every call to one of `names` inside `gather.gather()` -- the order the readers RUN in, read from the AST.
    `own_ink` (ROADMAP 2.378 stage 4e): False = the order with `OMR_HEADER_OWN_INK` OFF (calls under `if _own_order:` left out), True = ON (calls under `if not _own_order:` left out).
    `slash_in_order` (ROADMAP 2.623 round 6): the same for `OMR_SLASH_READ_IN_ORDER_BY_INK` and the branch name `_slash_in_order` (this parameter's own default is False; the switch is ON by default since 2026-12-23)."""
    want = set(names)
    fn = _func(_tree(path or _STAGED_DIR / "gather.py"), "gather")
    if fn is None:
        raise RuntimeError("gather.gather() not found: the call order cannot be derived")
    skip: Set[int] = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.If):
            for nm, on in (("_own_order", own_ink), (TREMOLO_ORDER_BRANCH, slash_in_order)):
                branch = _own_order_branch(n.test, nm)
                if branch is not None and branch != on:
                    for b in n.body:
                        skip |= {id(c) for c in ast.walk(b)}
    hits = sorted((n.lineno, n.col_offset, _callee(n)) for n in ast.walk(fn) if isinstance(n, ast.Call) and _callee(n) in want and id(n) not in skip)
    return [(nm, ln) for ln, _c, nm in hits]


def _owner_constants() -> Dict[str, str]:
    """`claims.OWNER_*` read from claims.py's source (no import)."""
    out: Dict[str, str] = {}
    for n in _tree(_STAGED_DIR / "claims.py").body:
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
            for t in n.targets:
                if isinstance(t, ast.Name) and t.id.startswith("OWNER_"):
                    out[t.id] = n.value.value
    return out


def asks_from_source(func: str, var: str, path: Optional[pathlib.Path] = None) -> Optional[Tuple[str, ...]]:
    """The owners the tuple `var` inside `gather.py`'s `func` names (`CL.OWNER_KEY, ...`), read from the AST; None when no such tuple is found."""
    fn = _func(_tree(path or _STAGED_DIR / "gather.py"), func)
    if fn is None:
        return None
    consts = _owner_constants()
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == var for t in n.targets) and isinstance(n.value, (ast.Tuple, ast.List)):
            got = []
            for e in n.value.elts:
                if isinstance(e, ast.Attribute) and e.attr in consts:
                    got.append(consts[e.attr])
                elif isinstance(e, ast.Constant) and isinstance(e.value, str):
                    got.append(e.value)
                else:
                    return None
            return tuple(got)
    return None


def reads_claim_rows(where: str, reader: str) -> bool:
    """Does the reader read `Q.CLAIMED_AREA` rows (`log.rows(Q.CLAIMED_AREA, ...)`)? In gather.py: the function's own body; elsewhere: the reader's module."""
    if where == GATHER:
        node: Any = _func(_tree(_STAGED_DIR / "gather.py"), reader)
        if node is None:
            raise RuntimeError("%s not found in gather.py" % reader)
    else:
        node = _tree(_STAGED_DIR / (where + ".py"))
    return any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "rows" and n.args
               and isinstance(n.args[0], ast.Attribute) and n.args[0].attr == "CLAIMED_AREA" for n in ast.walk(node))


def default_of(spec: str) -> bool:
    """The default of a flag predicate `module:function`, called under a clean OMR_* environment (restored after)."""
    mod, _, fn = spec.partition(":")
    m = importlib.import_module(mod if mod.startswith("tools.") else "%s.%s" % (__package__, mod))
    saved = {k: v for k, v in os.environ.items() if k.startswith("OMR_")}
    for k in saved:
        del os.environ[k]
    try:
        return bool(getattr(m, fn)())
    finally:
        os.environ.update(saved)


def key_kinds_sort_order() -> Dict[str, str]:
    """`{kind: a real key of that kind}` -- a detector box's subject key and a filed row's id, as the record writes them."""
    from . import record as R
    return {"glyph": R.glyph(0, 0, 0, 0, 0).to_key(), "obs": R.Log()._next_id("obs")}


# ── the check ────────────────────────────────────────────────────────────────────────────────────────────────────

def findings(order: Optional[Sequence[Claimant]] = None, *, calls: Optional[Sequence[str]] = None, tiers: Optional[Sequence[Sequence[str]]] = None,
             consumers: Optional[Sequence[str]] = None, layers: Optional[Sequence[Tuple[str, Tuple[str, ...], str]]] = None,
             contentions: Optional[Sequence[Tuple[str, str, str]]] = None, derive_flags: bool = True,
             settle_wiring: Optional[Dict[str, bool]] = None) -> Dict[str, str]:
    """`{finding id: plain sentence}` for every disagreement between `order` (default `CLAIM_ORDER`) and the code. The overrides let a control plant a fault:
    `calls` = the gather call sequence (default: read from gather.py's AST), `tiers` / `consumers` / `layers` = what to compare against."""
    from . import stroke_owner as SO
    order = tuple(CLAIM_ORDER if order is None else order)
    tiers = tuple(SO.TIERS if tiers is None else tiers)
    consumers = tuple(SO.CONSUMERS if consumers is None else consumers)
    layers = tuple(LAYERS if layers is None else layers)
    contentions = tuple(CONTENTIONS if contentions is None else contentions)
    out: Dict[str, str] = {}
    by = {c.name: i for i, c in enumerate(order)}
    ent = {c.name: c for c in order}

    # (a) the order the claim-filing readers are CALLED in gather.gather() is the order of the list
    expected: List[str] = []
    for c in order:
        if c.reader != SETTLE and (not expected or expected[-1] != c.reader):
            expected.append(c.reader)
    wanted = set(expected) | {c.reads for c in order if c.reads}
    seq = [nm for nm, _ln in gather_call_sequence(wanted)] if calls is None else list(calls)
    for nm in sorted(wanted):
        if seq.count(nm) != 1:
            out["x:calls:%s" % nm] = "%s is called %d times in gather.gather(), not once: its place in the order cannot be derived" % (nm, seq.count(nm))
    filers = [nm for nm in seq if nm in set(expected)]
    pos = {nm: i for i, nm in enumerate(filers)}
    for i, x in enumerate(expected):
        for y in expected[i + 1:]:
            if x in pos and y in pos and pos[x] > pos[y]:
                out["a:%s<%s" % (y, x)] = "gather.gather() calls %s BEFORE %s, but CLAIM_ORDER lists %s first" % (y, x, x)
    # (a2) ROADMAP 2.378 stage 4e: with the flag ON the header claimants are READ in HEADER_ORDER_WITH's order (clef, key, then the time signature), and none asks a claim filed after it
    _flag, _names, _asks = HEADER_ORDER_WITH
    if calls is None and all(n in ent for n in _names):
        on_seq = [nm for nm, _ln in gather_call_sequence({ent[n].reader for n in _names}, own_ink=True)]
        want_on = [ent[n].reader for n in _names]
        if on_seq != want_on:
            out["a2:order_with"] = "gather.gather() with %s ON calls %s, but HEADER_ORDER_WITH lists %s" % (_flag, on_seq, want_on)
        for n, owners in _asks.items():
            for o in owners:
                filed = [i for i, m in enumerate(_names) if o in ent[m].owners]
                if not filed or min(filed) > _names.index(n):
                    out["a2:asks_with:%s>%s" % (n, o)] = "%s asks for the %s claim with %s ON, but nothing filed it before %s runs" % (n, o, _flag, n)
    # (a3) ROADMAP 2.623 round 6: with OMR_SLASH_READ_IN_ORDER_BY_INK ON, gather.gather() calls the slash reader once, right after the beam ink (TREMOLO_ORDER_WITH)
    _tflag, _moved, _after, _tasks, _tneeds = TREMOLO_ORDER_WITH
    if calls is None and _moved in ent and _after in ent:
        on_t = [nm for nm, _ln in gather_call_sequence(wanted, slash_in_order=True)]
        mr, ar = ent[_moved].reader, ent[_after].reader
        if on_t.count(mr) != 1 or ar not in on_t or on_t.index(mr) != on_t.index(ar) + 1:
            out["a3:order_with"] = "gather.gather() with %s ON calls %s at %s, but TREMOLO_ORDER_WITH puts it right after %s" % (
                _tflag, mr, [i for i, n in enumerate(on_t) if n == mr], ar)
    # where each claimant READS its mark and where it FILES, in the call sequence
    at = {nm: i for i, nm in enumerate(seq)}

    # (b) TIERS / CONSUMERS / LAYERS against the list
    rank = lambda c: len(tiers) if c.tier == CONSUMER else c.tier
    fam_tier = {f: t for t, fs in enumerate(tiers) for f in fs}
    covered = set()
    for c in order:
        covered |= set(c.families)
        if c.tier is None:
            continue
        for f in c.families:
            if c.tier == CONSUMER:
                if f not in consumers:
                    out["b:tiers:%s:%s" % (c.name, f)] = "%s lists %s as a consumer, but stroke_owner.CONSUMERS does not hold it" % (c.name, f)
            elif f in fam_tier:
                if fam_tier[f] != c.tier:
                    out["b:tiers:%s:%s" % (c.name, f)] = "%s puts %s at tier %s, but stroke_owner.TIERS has it at tier %s" % (c.name, f, c.tier, fam_tier[f])
            elif c.name not in ("tremolo", "accidental_ink"):       # the two layer claims are added to tier 0 at the settle (`_layer_claims`), by owner name
                out["b:tiers:%s:%s" % (c.name, f)] = "%s names family %s, which stroke_owner.TIERS and CONSUMERS do not hold" % (c.name, f)
    for f in [f for fs in tiers for f in fs] + list(consumers):
        if f not in covered:
            out["b:tiers:uncovered:%s" % f] = "stroke_owner holds family %s but no entry of CLAIM_ORDER claims as it" % f
    ranked = [(i, c) for i, c in enumerate(order) if c.tier is not None]
    for (i, x), (j, y) in zip(ranked, ranked[1:]):
        if rank(x) > rank(y):
            out["b:tiers:order:%s>%s" % (x.name, y.name)] = "CLAIM_ORDER lists %s (tier %s) before %s (tier %s), but the settle tries the lower tier first" % (x.name, x.tier, y.name, y.tier)
    lay = {f: i for i, (_n, fs, _c) in enumerate(layers) for f in fs}
    layer_name = lambda c: next((layers[lay[f]][0] for f in c.families if f in lay), None)
    for (_i, x), (_j, y) in ((p, q) for a, p in enumerate(ranked) for q in ranked[a + 1:]):
        lx, ly = next((lay[f] for f in x.families if f in lay), None), next((lay[f] for f in y.families if f in lay), None)
        if lx is not None and ly is not None and lx > ly:
            out["b:layers:%s>%s" % (layers[lx][0], layers[ly][0])] = "LAYERS puts %s before %s; the settle tries them the other way (%s before %s)" % (
                layers[ly][0], layers[lx][0], x.name, y.name)
    # (s) 2.378 stage 2: the settle takes its rank from this list, and the rank it takes orders the families as TIERS does
    wired = settle_reads_rank() if settle_wiring is None else dict(settle_wiring)
    for k_, ok in sorted(wired.items()):
        if not ok:
            out["s:wired:%s" % k_] = "the settle no longer hands the claim-order rank to %s (it would sort by TIERS and the key string again, not by this list)" % k_
    rk = Ranking(order)
    in_tiers = [c for c in order if isinstance(c.tier, int)]
    for i_, x in enumerate(in_tiers):
        for y in in_tiers[i_ + 1:]:
            if x.tier == y.tier and x.tier >= 1 and rk.rank[x.name] != rk.rank[y.name]:
                out["s:rank:tie:%s=%s" % (x.name, y.name)] = "%s and %s stand at the same tier (%s) and the settle has always tried them together (key string); the list ranks them apart" % (
                    x.name, y.name, x.tier)
            elif x.tier < y.tier and rk.rank[x.name] >= rk.rank[y.name]:
                out["s:rank:order:%s<%s" % (x.name, y.name)] = "%s (tier %s) is tried before %s (tier %s) by TIERS; the list ranks them %s" % (
                    x.name, x.tier, y.name, y.tier, "together" if rk.rank[x.name] == rk.rank[y.name] else "the other way")
            elif x.tier > y.tier:
                out["s:rank:order:%s>%s" % (x.name, y.name)] = "%s (tier %s) is listed before %s (tier %s): TIERS tries the lower tier first" % (x.name, x.tier, y.name, y.tier)
    by_owner: Dict[str, List[Claimant]] = {}
    for c in in_tiers:
        if c.reader != SETTLE:
            for f in c.families:
                by_owner.setdefault(f, []).append(c)
    for f, cs_ in sorted(by_owner.items()):
        if len(cs_) > 1 and (len({c.row_reader for c in cs_}) != len(cs_) or any(not c.row_reader for c in cs_)):
            out["x:row_reader:%s" % f] = "%s files owner %s, so the settle tells them apart by the reader of their rows, and CLAIM_ORDER does not give each one its own" % (
                "/".join(c.name for c in cs_), f)
    if derive_flags:
        from . import record as R_
        known = {v for k_, v in vars(R_.READERS).items() if not k_.startswith("_") and isinstance(v, str)}
        for c in order:
            if c.row_reader and c.row_reader not in known:
                out["x:row_reader:%s" % c.name] = "%s says its rows carry reader %r, which record.READERS does not hold" % (c.name, c.row_reader)
    kinds = key_kinds_sort_order()
    t0 = [c for c in order if c.tier == 0]
    for x in t0:
        for y in t0:
            if by[x.name] < by[y.name] and x.key_kind == "obs" and y.key_kind == "glyph" and kinds["obs"] < kinds["glyph"]:
                out["b:keys:%s>%s" % (x.name, y.name)] = "%s is listed before %s, but the sort key %r sorts after %r" % (x.name, y.name, kinds["obs"], kinds["glyph"])
            if by[x.name] < by[y.name] and x.key_kind == "glyph" and y.key_kind == "obs" and not kinds["glyph"] < kinds["obs"]:
                out["b:keys:%s>%s" % (x.name, y.name)] = "%s is listed before %s, but the sort key %r sorts after %r" % (x.name, y.name, kinds["glyph"], kinds["obs"])

    # derived cross-checks of the data itself (never accepted)
    for c in order:
        if c.reader != SETTLE:
            derived = reads_claim_rows(c.where, c.reader)
            declared = any(o.asks for o in order if o.reader == c.reader)          # one function can file two claimants (words and brackets)
            if derived != declared:
                out["x:asks:%s" % c.name] = "%s %s claim rows in its source but CLAIM_ORDER says it asks %s" % (
                    c.name, "reads" if derived else "reads no", list(c.asks) or "nothing")
        if c.asks_from:
            src = asks_from_source(*c.asks_from)
            if src is None or set(src) != set(c.asks):
                out["x:asks:%s" % c.name] = "%s asks %s in its own source (%s), CLAIM_ORDER says %s" % (c.name, None if src is None else list(src), c.asks_from, list(c.asks))
        if derive_flags and c.unit_with:
            if not default_of(c.unit_with[1]):
                out["x:unit_flag:%s" % c.name] = "%s says its claim is %r with %s switched OFF, but that flag is OFF by default: then `unit` is %r only if it is ON" % (c.name, c.unit_with[0], c.unit_with[1], c.unit)
        if derive_flags and c.flag:
            got = default_of(c.flag)
            if got != c.default_on:
                out["x:default:%s" % c.name] = "%s is %s by default (%s), CLAIM_ORDER says %s" % (c.name, "ON" if got else "OFF", c.flag, "ON" if c.default_on else "OFF")
        for n in c.needs:
            if n in by and by[n] > by[c.name]:
                out["x:needs:%s>%s" % (c.name, n)] = "%s truly needs %s, which CLAIM_ORDER lists after it" % (c.name, n)
    filer_of: Dict[str, List[Claimant]] = {}
    for c in order:
        if c.reader != SETTLE:
            for o in c.owners:
                filer_of.setdefault(o, []).append(c)

    # (c) a reader asks for a claim filed after it runs
    for c in order:
        if c.reader == SETTLE or c.reader not in at:
            continue
        for o in c.asks:
            fs = filer_of.get(o)
            if not fs:
                out["x:unfiled:%s>%s" % (c.name, o)] = "%s asks for owner %s, which no GATHER reader of CLAIM_ORDER files" % (c.name, o)
                continue
            before = [f for f in fs if f.reader in at and at[f.reader] < at[c.reader]]         # an owner two readers file (the clef: page-wide, then the slot) counts once filed
            late = [f.name for f in fs if f.reader in at and at[f.reader] > at[c.reader]]
            if late and not before:
                out["c:%s>%s" % (c.name, o)] = "%s (%s) asks for the %s claim, but %s files it AFTER %s runs" % (c.name, c.reader, o, "/".join(late), c.name)

    # (d) the later of two claimants that can stand on one ink must ask the earlier; (e) tier-0 claimants of different key kinds need an order rule
    for a, b, why in contentions:
        x, y = ent[a], ent[b]
        if x.reader != SETTLE and y.reader != SETTLE and x.reader in at and y.reader in at:
            first, later = (x, y) if at[x.reader] <= at[y.reader] else (y, x)
            if later.read_at in at and at[later.read_at] > at[first.reader] and not set(first.owners) & set(later.asks):
                out["d:%s>%s" % (later.name, first.name)] = "%s reads the page after %s has claimed, and does not ask for its claim (%s)" % (later.name, first.name, why)
        if x.tier == 0 and y.tier == 0 and x.key_kind != y.key_kind:
            ruled = any(other == w.name and default_of(pred) for z, w in ((x, y), (y, x)) for other, pred in z.ranked_over)
            if not ruled:
                top = x if by[x.name] < by[y.name] else y
                out["e:%s>%s" % (top.name, (y if top is x else x).name)] = "%s and %s stand at the same tier and only their key strings order them (%s sorts first): %s" % (
                    x.name, y.name, top.key_kind, why)
    return out


def check(order: Optional[Sequence[Claimant]] = None, *, gaps: Optional[Dict[str, Gap]] = None, **kw: Any) -> List[str]:
    """The derived claim-order check: every problem is a string, `[]` = green. A finding on no accepted gap is a problem; an accepted gap whose finding is gone is STALE."""
    gaps = ACCEPTED_GAPS if gaps is None else gaps
    found = findings(order, **kw)
    covered = {i for g in gaps.values() for i in g.finds}
    out = ["CLAIM_ORDER %s -- %s" % (i, msg) for i, msg in sorted(found.items()) if i not in covered]
    for gid, g in sorted(gaps.items()):
        gone = [i for i in g.finds if i not in found]
        if gone:
            out.append("CLAIM_ORDER STALE gap %s -- no longer found: %s (a closed gap must leave ACCEPTED_GAPS)" % (gid, ", ".join(gone)))
    return out


def render_list() -> str:
    """The order in plain words, one line per claimant, then the accepted gaps. No record, no heavy import."""
    L = ["THE CLAIM ORDER, as the code runs it today (ROADMAP 2.378 stage 1; first = tried first at the settle)", ""]
    for i, c in enumerate(CLAIM_ORDER, 1):
        by = "files no claim" if not c.owners else "claims " + {"rect": "by box", "ink": "by ink"}[c.unit] + (" (filed as %s)" % c.filed_as if c.filed_as and c.filed_as not in (c.unit, "page_ink") else "")
        tier = "consumer" if c.tier == CONSUMER else ("not settled" if c.tier is None else "tier %s" % c.tier)
        if c.unit_with:
            by += " (by %s with %s ON)" % ({"rect": "box", "ink": "ink"}[c.unit_with[0]], c.unit_with[1].split(":")[0].rsplit(".", 1)[-1])
        mk = ("; reads the mark %s (%s)" % (c.mark, "reader of record" if c.of_record else "a second reading: a witness")) if c.mark else ""
        L.append("%2d. %s -- %s; asks first: %s; %s; %s%s" % (i, c.word, by, ", ".join(c.asks) if c.asks else "nothing", "ON" if c.default_on else "OFF", tier, mk))
    L.append("")
    L.append("With %s ON the header is read in this order (ROADMAP 2.378 stage 4e; the list above is what runs with it OFF): %s" % (
        HEADER_ORDER_WITH[0].split(":")[0].rsplit(".", 1)[-1], ", then ".join(HEADER_ORDER_WITH[1])))
    L.append("")
    L.append("ACCEPTED GAPS (each is a place the code does not follow the order a musician would want; a fix deletes its line)")
    for gid, g in ACCEPTED_GAPS.items():
        L.append(" - %s: %s [%s]" % (gid, g.reason, g.belongs_to))
    return "\n".join(L)


# ───────────────────────────── 2. one cell's reads and owners (PURE) ─────────────────────────────

@dataclass
class OrderInfo:
    """What read one stroke (layer numbers) and who owns it (`None` = nobody)."""
    read: Set[int] = field(default_factory=set)
    owner: Optional[int] = None
    open: bool = False


def order_for_cell(strokes: Sequence[Any], verdict: Optional[Dict[str, Any]], det: Dict[int, List[str]],
                   cv_reads: Dict[int, List[str]]) -> Dict[int, OrderInfo]:
    """`{label (stroke ordinal + 1): OrderInfo}` for one cell from the stroke owner's verdict detail, the detector consumer boxes and the
    cv_lines reads (the same inputs `claim_readout.claims_for_cell` takes, so the two readings are of one set of claims)."""
    vs = (verdict or {}).get("strokes") or {}
    out: Dict[int, OrderInfo] = {}
    for o in range(len(strokes)):
        info = OrderInfo()
        ent = vs.get(str(o))
        if ent:
            state, fam, cands = ent[0], ent[1], ent[4]
            for cand in cands:
                family, fit = cand[1], cand[3]
                lay = layer_of(family)
                if lay is not None and fit != "no":
                    info.read.add(lay)
            if state in ("decided", "merged"):
                info.owner = layer_of(fam)
            elif state == "contested":
                info.open = True
        cons = [layer_of(f) for f in det.get(o, ())] + [layer_of(f) for f in cv_reads.get(o, ())]
        cons = [c for c in cons if c is not None]
        info.read.update(cons)
        if info.owner is None and not info.open and cons:
            info.owner = min(cons)               # a consumer reads the strokes no tier claimed
        out[o + 1] = info
    return out


def classify(read: int, owner: int, split: bool) -> Tuple[int, Optional[Tuple[int, int]]]:
    """One pixel: (class, pair). `read` a bitmask of layers, `owner` a layer or NO_OWNER, `split` the pixel is a cut piece of a single-mark
    claim. The pair is (earlier, later) for a violation, (first reader, second reader or -1) for OPEN, (owner, -1) for EARLIER-UNREAD / OK."""
    if split:
        return C_SPLIT, (owner if owner != NO_OWNER else -1, -1)
    if read == 0:
        return C_NONE, None
    layers = [i for i in range(len(LAYERS)) if read >> i & 1]
    if owner == NO_OWNER:
        return C_OPEN, (layers[0], layers[1] if len(layers) > 1 else -1)
    e = layers[0]
    if owner > e:
        return C_VIOL, (e, owner)
    if len(layers) >= 2:
        return C_OK, (owner, -1)
    return C_SOLE, (owner, -1)


# ───────────────────────────── 3. the page canvas ─────────────────────────────

class OrderCanvas:
    """The order arrays of ONE page, laid over a `claim_readout.PageInk` (same pixels, same cells). `add_cell` is called with the same cell
    rectangle and label image as the PageInk's; `finish` freezes the class image."""

    def __init__(self, base: "CR.PageInk"):
        self.base = base
        h, w = base.shape
        self.rd = np.zeros((h, w), np.uint16)               # bitmask of layers that read the pixel
        self.own = np.full((h, w), NO_OWNER, np.uint8)      # earliest owning layer over the cells that see it
        self.split = np.zeros((h, w), bool)
        self.areas: List[Dict[str, Any]] = []
        self.reader_boxes: List[Tuple[Sequence[float], int]] = []
        self._split_best: Dict[int, Dict[str, Any]] = {}
        self.split_pieces: List[Dict[str, Any]] = []

    # a READ area claim (page px) and the layer it belongs to
    def set_areas(self, areas: Sequence[Dict[str, Any]]) -> None:
        self.areas = [a for a in areas if not a["weak"] and layer_of(a["owner"]) is not None]
        for i, a in enumerate(self.areas):
            a["id"] = i

    def add_cell(self, rect: Sequence[int], labels: np.ndarray, info: Dict[int, OrderInfo]) -> None:
        b = self.base
        x0, y0, x1, y1 = (int(v) for v in rect)
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(b.shape[1], x1), min(b.shape[0], y1)
        w, h = x1 - x0, y1 - y0
        if w <= 0 or h <= 0:
            return
        n = int(labels.max()) + 1 if labels.size else 1
        rd_t = np.zeros(n, np.uint16)
        own_t = np.full(n, NO_OWNER, np.uint8)
        for i, oi in info.items():
            if i >= n:
                continue
            rd_t[i] = sum(1 << l for l in oi.read)
            if oi.owner is not None:
                own_t[i] = oi.owner
        lab = CR.sample_to_rect(CR.fill_labels(labels), w, h)
        sl = (slice(y0, y1), slice(x0, x1))
        # a READ area (or a text reader's box) reads a STROKE when at least `INSIDE_SHARE_MIN` of the stroke's ink lies inside it (the
        # register's own cut, claims.covering): a word's box is wider than its ink, so a pixel-level test would let it "read" a slur beside it
        total = None
        for rect2, layer in [(a["rect"], layer_of(a["owner"])) for a in self.areas] + self.reader_boxes:
            ax0, ay0, ax1, ay1 = (int(round(v)) for v in rect2)
            ix0, iy0, ix1, iy1 = max(ax0, x0), max(ay0, y0), min(ax1, x1), min(ay1, y1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            if total is None:
                total = np.bincount(lab.ravel(), minlength=n)
            inside = np.bincount(lab[iy0 - y0:iy1 - y0, ix0 - x0:ix1 - x0].ravel(), minlength=n)
            for i in np.nonzero((inside[1:] > 0) & (inside[1:] >= CR_INSIDE_SHARE * np.maximum(total[1:], 1)))[0] + 1:
                if i < n:
                    rd_t[i] |= np.uint16(1 << layer)
        self.rd[sl] |= rd_t[lab]
        self.own[sl] = np.minimum(self.own[sl], own_t[lab])
        for a in self.areas:
            if a["owner"] in SINGLE_MARK_OWNERS:
                self._split_scan(a, (x0, y0, x1, y1), lab)

    def _split_scan(self, a: Dict[str, Any], rect: Tuple[int, int, int, int], lab: np.ndarray) -> None:
        """The strokes of one cell inside one single-mark claim: keep the cell that sees the most of the claim's ink (neighbouring padded cells
        see the same clef; counting both would count it twice)."""
        x0, y0, x1, y1 = rect
        ax0, ay0, ax1, ay1 = (int(round(v)) for v in a["rect"])
        ix0, iy0, ix1, iy1 = max(ax0, x0), max(ay0, y0), min(ax1, x1), min(ay1, y1)
        if ix1 <= ix0 or iy1 <= iy0:
            return
        sub = lab[iy0 - y0:iy1 - y0, ix0 - x0:ix1 - x0]
        ink = self.base.ink[iy0:iy1, ix0:ix1] & (sub > 0)
        if not ink.any():
            return
        ids, cnt = np.unique(sub[ink], return_counts=True)
        tot = int(cnt.sum())
        prev = self._split_best.get(a["id"])
        if prev is None or tot > prev["tot"]:
            self._split_best[a["id"]] = {"tot": tot, "sub": sub.copy(), "box": (ix0, iy0, ix1, iy1), "ids": ids, "cnt": cnt}

    def add_reader_boxes(self, boxes: Iterable[Sequence[float]], layer: int) -> None:
        """Text readers' accepted boxes: a READ of `layer` for the strokes they hold (set BEFORE the cells are added) and, outside every cell, for
        the ink under them (`finish`)."""
        self.reader_boxes += [(list(r), layer) for r in boxes]

    def finish(self) -> None:
        b = self.base
        for a in self.areas:
            x0, y0, x1, y1 = (int(round(v)) for v in a["rect"])
            x0, y0 = max(0, x0), max(0, y0)
            x1, y1 = min(b.shape[1], x1), min(b.shape[0], y1)
            if x1 <= x0 or y1 <= y0:
                continue
            lay = layer_of(a["owner"])
            sl = (slice(y0, y1), slice(x0, x1))
            outside = ~b.incell[sl]                              # inside a cell the strokes were read above (`add_cell`)
            self.rd[sl] |= np.where(outside, np.uint16(1 << lay), np.uint16(0)).astype(np.uint16)
            cur = self.own[sl]
            self.own[sl] = np.where(outside, np.minimum(cur, lay), cur)
        for r, lay in self.reader_boxes:
            x0, y0, x1, y1 = (int(round(v)) for v in r)
            x0, y0 = max(0, x0), max(0, y0)
            x1, y1 = min(b.shape[1], x1), min(b.shape[0], y1)
            if x1 > x0 and y1 > y0:
                sl = (slice(y0, y1), slice(x0, x1))
                self.rd[sl] |= np.where(~b.incell[sl], np.uint16(1 << lay), np.uint16(0)).astype(np.uint16)
        # the cut pieces of each single-mark claim: every piece but the largest, 20 px or more
        for aid, best in self._split_best.items():
            ids, cnt = best["ids"], best["cnt"]
            keep = [(int(i), int(c)) for i, c in zip(ids, cnt) if c >= SPLIT_PIECE_MIN_PX]
            if len(keep) < 2:
                continue
            keep.sort(key=lambda t: -t[1])
            ix0, iy0, ix1, iy1 = best["box"]
            sub = best["sub"]
            for i, c in keep[1:]:
                m = (sub == i) & b.ink[iy0:iy1, ix0:ix1]
                if not m.any():
                    continue
                self.split[iy0:iy1, ix0:ix1] |= m
                ys, xs = np.nonzero(m)
                self.split_pieces.append({"area": self.areas[aid]["rect"], "owner": self.areas[aid]["owner"], "ink_px": int(m.sum()),
                                          "box": [int(ix0 + xs.min()), int(iy0 + ys.min()), int(ix0 + xs.max()) + 1, int(iy0 + ys.max()) + 1],
                                          "largest_px": keep[0][1], "n_pieces": len(keep)})
        # per-pixel class and pair
        ink = b.ink & ~(b.staff & ~b.seen)
        self.mask = ink
        cls = np.full(b.shape, C_NONE, np.uint8)
        pair = np.full(b.shape, -1, np.int16)
        ys, xs = np.nonzero(ink)
        rd = self.rd[ys, xs].astype(np.int64)
        own = self.own[ys, xs].astype(np.int64)
        sp = self.split[ys, xs]
        # vectorised classify(): lowest set bit = earliest reader
        lowbit = np.where(rd > 0, np.log2((rd & -rd).clip(1)).astype(np.int64), -1)
        pc = np.zeros(rd.shape, np.int64)
        t = rd.copy()
        for _ in range(len(LAYERS)):
            pc += t & 1
            t >>= 1
        c = np.full(rd.shape, C_NONE, np.uint8)
        p = np.full(rd.shape, -1, np.int64)
        read = rd > 0
        noown = read & (own == NO_OWNER)
        c[noown] = C_OPEN
        has = read & ~noown
        viol = has & (own > lowbit)
        ok = has & ~viol & (pc >= 2)
        sole = has & ~viol & (pc < 2)
        c[viol], c[ok], c[sole] = C_VIOL, C_OK, C_SOLE
        nl = len(LAYERS) + 1
        # a pair is encoded (a + 1) * nl + (b + 1) with -1 -> 0
        second = np.zeros(rd.shape, np.int64)
        rest = rd & (rd - 1)
        second = np.where(rest > 0, np.log2((rest & -rest).clip(1)).astype(np.int64), -1)
        p[viol] = (lowbit[viol] + 1) * nl + (own[viol] + 1)
        p[noown] = (lowbit[noown] + 1) * nl + (second[noown] + 1)
        p[ok | sole] = (own[ok | sole] + 1) * nl + 0
        c[sp] = C_SPLIT
        p[sp] = (np.where(own[sp] == NO_OWNER, -1, own[sp]) + 1) * nl
        cls[ys, xs] = c
        pair[ys, xs] = p
        self.cls, self.pair, self.nl = cls, pair, nl

    def decode(self, p: int) -> Tuple[int, int]:
        return p // self.nl - 1, p % self.nl - 1

    def tally(self) -> Dict[str, Any]:
        sel = self.mask
        total = int(sel.sum())
        counts = np.bincount(self.cls[sel], minlength=len(CLASSES)) if total else np.zeros(len(CLASSES), int)
        out: Dict[str, Any] = {"ink_px": total, "staff_line_px": int(self.base.ink.sum()) - total,
                               "class_px": {CLASSES[i]: int(counts[i]) for i in range(len(CLASSES))}}
        bucket: Dict[str, collections.Counter] = {k: collections.Counter() for k in CLASSES}
        for ci in (C_OK, C_SOLE, C_VIOL, C_OPEN, C_SPLIT):
            m = sel & (self.cls == ci)
            if not m.any():
                continue
            vals, n = np.unique(self.pair[m], return_counts=True)
            for v, k in zip(vals, n):
                a, b_ = self.decode(int(v))
                if ci == C_VIOL:
                    key = "%s->%s" % (LAYER_NAMES[a], LAYER_NAMES[b_])
                elif ci == C_OPEN:
                    key = "%s|%s" % (LAYER_NAMES[a], LAYER_NAMES[b_] if b_ >= 0 else "-")
                else:
                    key = LAYER_NAMES[a] if a >= 0 else "none"
                bucket[CLASSES[ci]][key] += int(k)
        out["by_pair"] = {k: dict(v) for k, v in bucket.items() if v}
        out["split_pieces"] = len(self.split_pieces)
        return out


# ───────────────────────────── 4. one page, end to end ─────────────────────────────

def reader_boxes(rows: Dict[str, List[dict]]) -> List[List[float]]:
    """The accepted text readers' own page boxes (a READ of the word layer whether or not a claim was filed)."""
    out = []
    for o in rows["observations"]:
        if o.get("quantity") in TEXT_READER_QUANTITIES:
            bb = (o.get("detail") or {}).get("bbox_page_px")
            ib = (o.get("detail") or {}).get("ink_boxes")
            if isinstance(ib, list) and all(isinstance(b, (list, tuple)) and len(b) == 4 for b in ib):
                # ROADMAP 2.254 r3: the reader cut its box to the word's own ink round a hairpin it held; it read those rectangles
                out.extend([float(v) for v in b] for b in ib)
            elif isinstance(bb, (list, tuple)) and len(bb) == 4:
                out.append([float(v) for v in bb])
    return out


def apply_flag_arm(rows: Dict[str, List[dict]], env: Optional[Dict[str, str]]) -> Dict[str, List[dict]]:
    """A GATHER flag decides whether a claim row is FILED, so re-adjudicating with the flag off means those rows are absent: the word reader's
    own rows stay (it still read the word), only the `claimed_area` rows it filed go (what a gather with the flag 0 files)."""
    env = env or {}
    drop = set()
    if env.get("OMR_CLAIM_WORDS_FIRST", "1").strip().lower() in ("0", "false", "no", "off"):
        drop.add("word")
    if env.get("OMR_CLAIM_BRACKETS_FIRST", "1").strip().lower() in ("0", "false", "no", "off"):
        drop.add("bracket")
    if not drop:
        return rows
    return {k: [r for r in v if not (r.get("quantity") == "claimed_area" and (r.get("detail") or {}).get("owner") in drop)]
            for k, v in rows.items()}


def build_order_page(rows: Dict[str, List[dict]], pdf: pathlib.Path, page: int, cm_root: pathlib.Path,
                     env: Optional[Dict[str, str]] = None, plant_head_on_words: bool = False
                     ) -> Tuple["CR.PageInk", OrderCanvas, Dict[str, int], Any, List[Any]]:
    """The claim canvas AND the order canvas of `page`. The cell loop is `claim_readout.build_page`'s, line for line (the canvas it fills
    must equal that one: control (e)), plus the order arrays. `map_strokes` is given the 2.239 `keep_whole` boxes where the tree has them."""
    from . import cell_map as CM
    from . import gather as G
    from . import stroke_map as SM
    rows = apply_flag_arm(rows, env)
    prows = {k: [r for r in v if CR.page_of_subject(r.get("subject", "")) in (None, page)] for k, v in rows.items()}
    verdicts = CR.owner_verdicts(prows, env)
    det, reads = CR.consumer_rows(prows)
    rec_boxes: Dict[Tuple, Dict[int, list]] = collections.defaultdict(dict)
    keep_whole: Dict[Tuple, list] = {}
    touch: Dict[Tuple, list] = {}
    for o in prows["observations"]:
        if o.get("quantity") == "stroke":
            p = o["subject"].split("/")
            g = int(p[5])
            if g >= CR.STROKE_BASE:
                rec_boxes[CR.cell_key(o["subject"])][g - CR.STROKE_BASE] = (o.get("detail") or {}).get("stroke_box")
        if (o.get("detail") or {}).get("cell_keep_whole"):
            keep_whole[CR.cell_key(o["subject"])] = o["detail"]["cell_keep_whole"]
        if (o.get("detail") or {}).get("cell_touch_boxes"):        # 2.242: the re-cut must cut as the gather cut (2.239 r3 touch cut, the accidental merge)
            touch[CR.cell_key(o["subject"])] = o["detail"]["cell_touch_boxes"]
    takes_keep = "keep_whole" in inspect.signature(SM.map_strokes).parameters
    takes_touch = "touch_boxes" in inspect.signature(SM.map_strokes).parameters
    (pws, cells), = CM.load_prepared(pdf, [page], root=cm_root)
    canvas = CR.PageInk(pws.page.binary == 0)
    oc = OrderCanvas(canvas)
    areas = CR.area_claims(prows)
    oc.set_areas(areas)
    oc.add_reader_boxes(reader_boxes(prows), L_WORDS)
    local = G._system_local(pws.staves)
    verify = collections.Counter()
    for c in cells:
        key = local.get(c.staff_index)
        if key is None:
            continue
        ck = (c.page_index, key[0], key[1], c.measure_index)
        grid = G._cell_grid(c)
        img = getattr(c, "image_no_staff", None)
        if grid is None or img is None:
            verify["cell_no_grid"] += 1
            continue
        kw = {"keep_whole": keep_whole.get(ck, ())} if takes_keep else {}
        if takes_touch:
            kw["touch_boxes"] = touch.get(ck, ())
        res = SM.map_strokes(img, grid[1] * 2.0, list(getattr(c, "staff_line_ys_canonical", None) or []), getattr(c, "binary", None), **kw)
        mine = {i: list(s.box) for i, s in enumerate(res.strokes)} if res else {}
        theirs = rec_boxes.get(ck, {})
        if mine != {i: list(b) for i, b in theirs.items()}:
            verify["cells_mismatch"] += 1
            verify["strokes_in_mismatch"] += len(mine)
            continue
        verify["cells_ok"] += 1
        verify["strokes_ok"] += len(mine)
        if not mine:
            canvas.add_cell(c.bbox_page_px, np.zeros((1, 1), np.int16), {}, None)
            continue
        s = res.scale
        hr, wr = int(round(img.shape[0] * s)), int(round(img.shape[1] * s))
        lab = np.zeros((hr, wr), np.int16)
        for i, (m, x0, y0) in enumerate(res.masks):
            mh, mw = m.shape
            y1, x1 = min(hr, y0 + mh), min(wr, x0 + mw)
            if y1 > y0 and x1 > x0:
                sub = lab[y0:y1, x0:x1]
                sub[m[:y1 - y0, :x1 - x0]] = i + 1
        cv_cell = CR.cv_read_strokes(res, reads.get(ck, ()))
        claims = CR.claims_for_cell(res.strokes, verdicts.get(ck), det.get(ck, {}), cv_cell)
        info = order_for_cell(res.strokes, verdicts.get(ck), det.get(ck, {}), cv_cell)
        if plant_head_on_words:
            plant_head_over_words(info)
        raw = getattr(c, "binary", None)
        er = ((raw == 0) & (img != 0)) if raw is not None else None
        ys = list(getattr(c, "staff_line_ys_canonical", None) or [])
        canvas.add_cell(c.bbox_page_px, lab, claims, er, [c.bbox_page_px[1] + y / c.upscale_factor for y in ys])
        oc.add_cell(c.bbox_page_px, lab, info)
    for a in areas:
        canvas.add_area(a["rect"], a["kind"], a["weak"])
    canvas.finish()
    oc.finish()
    return canvas, oc, dict(verify), pws, cells


def plant_head_over_words(info: Dict[int, OrderInfo]) -> int:
    """CONTROL (a): a head box planted over a READ word's ink. Every stroke the word layer owns is given to a head (the head read it and took it,
    as a pipeline that let a head box win over a claimed word would): the words -> heads violations must show. Returns the strokes touched."""
    n = 0
    for oi in info.values():
        if oi.owner == L_WORDS:
            oi.read.add(L_HEAD)
            oi.owner = L_HEAD
            n += 1
    return n


# ───────────────────────────── 5. tiles ─────────────────────────────

def violation_components(oc: OrderCanvas, bands: Sequence[Tuple[float, float]], classes: Sequence[int] = (C_VIOL,), limit: int = 60,
                         max_sp: float = 10.0) -> List[Dict[str, Any]]:
    """Connected pieces of ink in `classes`, ONE STAFF AT A TIME (as `claim_readout.problem_components`), each tagged with its pair."""
    import cv2
    if not bands:
        return []
    b = oc.base
    m_all = np.isin(oc.cls, list(classes)) & oc.mask
    if not m_all.any():
        return []
    mids = np.array([(t + bt) / 2.0 for t, bt in bands])
    rows_ = np.arange(b.shape[0])
    owner = np.abs(rows_[:, None] - mids[None, :]).argmin(axis=1)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (1, 1))
    out = []
    for bi, (top, bot) in enumerate(bands):
        u = (bot - top) / 4.0
        ys = np.nonzero(owner == bi)[0]
        ys = ys[(ys >= top - 5 * u) & (ys <= bot + 5 * u)]
        if ys.size == 0:
            continue
        y0, y1 = int(ys[0]), int(ys[-1]) + 1
        sub = m_all[y0:y1]
        if not sub.any():
            continue
        joined = cv2.dilate(sub.astype(np.uint8), k)
        n, labim, stats, _c = cv2.connectedComponentsWithStats(joined, connectivity=8)
        for i in range(1, n):
            x, y, w, h, _a = stats[i]
            sl = (slice(y, y + h), slice(x, x + w))
            sel = sub[sl] & (labim[sl] == i)
            px = int(sel.sum())
            if px < 40 or w > max_sp * u or h > max_sp * u:
                continue
            pairs = collections.Counter(int(v) for v in oc.pair[y0:y1][sl][sel])
            cl = collections.Counter(int(v) for v in oc.cls[y0:y1][sl][sel])
            pv, _n = pairs.most_common(1)[0]
            ci = cl.most_common(1)[0][0]
            a, b_ = oc.decode(pv)
            name = ("%s->%s" % (LAYER_NAMES[a], LAYER_NAMES[b_]) if ci == C_VIOL else
                    "split:%s" % (LAYER_NAMES[a] if a >= 0 else "none") if ci == C_SPLIT else
                    "%s|%s" % (LAYER_NAMES[a], LAYER_NAMES[b_] if b_ >= 0 else "-"))
            out.append({"box": [int(x), int(y + y0), int(x + w), int(y + y0 + h)], "ink_px": px, "unit": u, "staff_y": (top, bot),
                        "class": CLASSES[ci], "pair": name, "classes": {CLASSES[c_]: n_ for c_, n_ in cl.items()}})
    out.sort(key=lambda d: -d["ink_px"])
    return out[:limit]


def choose_tiles(pool: List[Dict[str, Any]], n: int = 12, gap: int = 100, max_split: int = 2) -> List[Dict[str, Any]]:
    """Up to `n` tiles from the biggest pairs: pairs ranked by total ink, then round-robin biggest piece first, no two within `gap` px."""
    by_pair: Dict[str, List[Dict[str, Any]]] = collections.defaultdict(list)
    for it in pool:
        by_pair[it["pair"]].append(it)
    order = sorted(by_pair, key=lambda k: -sum(i["ink_px"] for i in by_pair[k]))
    for k in order:
        by_pair[k].sort(key=lambda d: -d["ink_px"])
    chosen: List[Dict[str, Any]] = []

    def near(it: Dict[str, Any]) -> bool:
        return any(c["page"] == it["page"] and not (it["box"][2] < c["box"][0] - gap or it["box"][0] > c["box"][2] + gap
                                                    or it["box"][3] < c["box"][1] - gap or it["box"][1] > c["box"][3] + gap) for c in chosen)

    while len(chosen) < n and any(by_pair[k] for k in order):
        for k in order:
            while by_pair[k]:
                it = by_pair[k].pop(0)
                if it.get("class") == "SPLIT-ACROSS-CLAIM" and sum(c.get("class") == "SPLIT-ACROSS-CLAIM" for c in chosen) >= max_split:
                    continue                      # the tiles are for the violation pairs; a clef cut is shown twice, not five times
                if not near(it):
                    chosen.append(it)
                    break
            if len(chosen) >= n:
                break
    return chosen


# ───────────────────────────── 6. the report ─────────────────────────────

def merge(ts: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    out: Dict[str, Any] = {"ink_px": 0, "staff_line_px": 0, "class_px": collections.Counter(), "by_pair": {}, "split_pieces": 0}
    for t in ts:
        out["ink_px"] += t["ink_px"]
        out["staff_line_px"] += t["staff_line_px"]
        out["class_px"].update(t["class_px"])
        out["split_pieces"] += t["split_pieces"]
        for cl, d in t["by_pair"].items():
            out["by_pair"].setdefault(cl, collections.Counter()).update(d)
    return out


def pct2(x: int, tot: int) -> str:
    """Two decimals: the violation pairs are small shares of a page's ink."""
    return "%.2f%%" % (100.0 * x / tot) if tot else "-"


def render(label: str, t: Dict[str, Any], top: int = 8) -> List[str]:
    tot = t["ink_px"]
    cp = t["class_px"]
    lines = ["%s: %d ink px (staff lines %d left out)" % (label, tot, t["staff_line_px"]),
             "  " + "   ".join("%s %s" % (c, pct2(cp.get(c, 0), tot)) for c in CLASSES)]
    for cl in ("ORDER-VIOLATION", "OPEN", "SPLIT-ACROSS-CLAIM", "EARLIER-UNREAD"):
        d = t["by_pair"].get(cl)
        if not d:
            continue
        items = sorted(d.items(), key=lambda kv: -kv[1])[:top]
        lines.append("  %s by %s: " % (cl, "pair" if cl in ("ORDER-VIOLATION", "OPEN") else "owner")
                     + ", ".join("%s %s" % (k, pct2(v, tot)) for k, v in items))
    return lines


def top_violations(t: Dict[str, Any], top: int = 10) -> List[Tuple[str, int, bool]]:
    out = []
    for k, v in sorted((t["by_pair"].get("ORDER-VIOLATION") or {}).items(), key=lambda kv: -kv[1])[:top]:
        a, b = k.split("->")
        out.append((k, v, code_agrees(LAYER_NAMES.index(a), LAYER_NAMES.index(b))))
    return out


def run(rec: str, pages: Optional[Sequence[int]], *, tiles: Optional[pathlib.Path], out: Optional[pathlib.Path],
        env: Optional[Dict[str, str]] = None, cm_root: Optional[pathlib.Path] = None, log=print) -> Dict[str, Any]:
    from . import cell_map as CM
    src = CR.resolve_source(rec)
    pages = list(pages) if pages else CR.slice_pages(src)
    rows_all = CR.read_rows(src, pages)
    ed = CR.edition_info(rows_all)
    pdf = CR.LIB / ed["edition_path"]
    cm_root = cm_root or CM.ROOT_DEFAULT
    man = CM.info(pdf, root=cm_root)
    log("claim_order: %s  pages %s  master %s  env %s" % (src, pages, man["version"], env or {}))
    tallies, per_page, pool, images, verify = [], {}, [], {}, collections.Counter()
    for pg in pages:
        t0 = time.time()
        canvas, oc, v, pws, cells = build_order_page(rows_all, pdf, pg, cm_root, env)
        t = oc.tally()
        tallies.append(t)
        per_page[str(pg)] = t
        verify.update(v)
        if tiles is not None:
            comps = violation_components(oc, CR.staff_bands(cells), (C_VIOL, C_SPLIT))
            if comps:
                from PIL import Image
                images[pg] = Image.fromarray(pws.page.rgb).convert("RGB")
            pool += [{"page": pg, **c_} for c_ in comps]
        log("  page %d: %d ink px, %d cells ok / %d mismatched (%.0fs)" % (pg, t["ink_px"], v.get("cells_ok", 0), v.get("cells_mismatch", 0), time.time() - t0))
        del canvas, oc, pws, cells
    total = merge(tallies)
    lines = ["claim_order %s pages %s master %s" % (os.path.basename(str(src)), pages, man["version"])]
    lines += render("TOTAL", total)
    lines.append("  top ORDER-VIOLATION pairs (share of ink; code_agrees False = the code's own tier order also differs from the plan):")
    for k, v, ag in top_violations(total):
        lines.append("    %-34s %9d px %s  code_agrees=%s" % (k, v, pct2(v, total["ink_px"]), ag))
    for pg in pages:
        lines += render("page %d" % pg, merge([per_page[str(pg)]]))
    lines.append("  cells re-cut and matched stroke-for-stroke to the record: %s" % dict(verify))
    text = "\n".join(lines)
    report = {"record": str(src), "pages": pages, "master": man["version"], "env": env or {}, "total": {
        "ink_px": total["ink_px"], "staff_line_px": total["staff_line_px"], "class_px": dict(total["class_px"]),
        "by_pair": {k: dict(v) for k, v in total["by_pair"].items()}, "split_pieces": total["split_pieces"]},
        "per_page": per_page, "verify": dict(verify), "layers": [[n, list(f), c] for n, f, c in LAYERS]}
    if out is not None:
        out.mkdir(parents=True, exist_ok=True)
        (out / "order.json").write_text(json.dumps(report, indent=1, sort_keys=True, default=str))
        (out / "order.txt").write_text(text + "\n")
    if tiles is not None and pool:
        # the pool and the page rasters are kept beside the report so `merge-tiles` can pick 12 over several plates
        pdir = (tiles.parent if tiles.name == "tiles" else tiles) / "pagecache"
        pdir.mkdir(parents=True, exist_ok=True)
        plate = src.name              # a lane-report slice directory is named for its plate
        for it in pool:
            png = pdir / ("%s-p%d.png" % (plate, it["page"]))
            if not png.exists():
                images[it["page"]].save(png)
            it["png"], it["plate"], it["master"] = str(png), plate, man["version"]
        (pdir.parent / "pool.json").write_text(json.dumps(pool, default=str))
        chosen = choose_tiles(pool, 12)
        CR.cut_tiles(chosen, images, tiles.parent if tiles.name == "tiles" else tiles, 32.0, man["version"])
        text += "\ntiles: %d -> %s (key.json beside the folder)" % (len(chosen), tiles)
    log(text)
    return report


def merge_tiles(pool_files: Sequence[str], out_dir: pathlib.Path, n: int = 12, log=print) -> List[Dict[str, Any]]:
    """12 tiles over several plates' pools (`pool.json` of each `run --tiles`): the biggest pairs first, round-robin, one staff, one thin
    orange box, nothing else drawn; `key.json` goes OUTSIDE the tile folder (`out_dir`)."""
    from PIL import Image, ImageDraw
    pool: List[Dict[str, Any]] = []
    for f in pool_files:
        pool += json.loads(pathlib.Path(f).read_text())
    for it in pool:
        it["page"] = "%s:%s" % (it["plate"], it["page"])       # so two plates' page 0 are not "the same page" to the spacing test
    chosen = choose_tiles(pool, n)
    tdir = out_dir / "tiles"
    tdir.mkdir(parents=True, exist_ok=True)
    for f in tdir.glob("*"):
        f.unlink()
    key, cache = [], {}
    W = 520
    for k, it in enumerate(chosen, 1):
        im = cache.setdefault(it["png"], Image.open(it["png"]).convert("RGB"))
        bb = [it["box"][0] - 4, it["box"][1] - 4, it["box"][2] + 4, it["box"][3] + 4]
        cx, cy = (bb[0] + bb[2]) / 2.0, (bb[1] + bb[3]) / 2.0
        u = it["unit"]
        top, bot = it["staff_y"]
        x0, x1 = max(0, int(cx - 6 * u)), int(cx + 6 * u)
        y0, y1 = max(0, int(min(top - 4 * u, bb[1] - u))), int(max(bot + 4 * u, bb[3] + u))
        crop = im.crop((x0, y0, x1, y1)).copy()
        ImageDraw.Draw(crop).rectangle([round(bb[0] - x0), round(bb[1] - y0), round(bb[2] - x0), round(bb[3] - y0)],
                                       outline=CR.ORANGE, width=max(2, int(u / 10)))
        crop = crop.resize((W, max(1, int(W * crop.height / crop.width))))
        crop.save(tdir / ("tile_%02d.png" % k))
        key.append({"tile": k, "plate": it["plate"], "page": int(str(it["page"]).split(":")[1]), "box": it["box"], "pair": it["pair"],
                    "class": it["class"], "ink_px": it["ink_px"], "unit": u, "crop_origin": [x0, y0], "cell_map": it["master"]})
    (tdir / "README.md").write_text(
        "# Claim-order tiles\n\nEach picture is a piece of a scanned score page with ONE orange box on it and nothing else drawn. "
        "The box only says where to look.\n\n**Question, for every tile:** what is this ink (a note, a stem, a beam, a rest, a flag, "
        "an accidental, a dot, a tie or slur, a hairpin, a word or dynamic, a clef, a bracket, a barline, or something else)?\n\nAnswer by tile number.\n")
    (out_dir / "key.json").write_text(json.dumps(key, indent=1, default=str))
    log("merge-tiles: %d tiles -> %s (key.json beside the folder)" % (len(chosen), tdir))
    return key


# ───────────────────────────── 7. the controls ─────────────────────────────

def _cls(t: Dict[str, Any], cl: str, key: str) -> int:
    return int((t["by_pair"].get(cl) or {}).get(key, 0))


def word_unowned(t: Dict[str, Any]) -> int:
    """Ink the word layer read and does not own: ORDER-VIOLATION pairs `word_dynamic->X` plus OPEN pairs `word_dynamic|X`."""
    v = sum(n for k, n in (t["by_pair"].get("ORDER-VIOLATION") or {}).items() if k.startswith(LAYER_NAMES[L_WORDS] + "->"))
    o = sum(n for k, n in (t["by_pair"].get("OPEN") or {}).items() if k.startswith(LAYER_NAMES[L_WORDS] + "|"))
    return int(v + o)


def controls(rec: str, page: int, cm_root: Optional[pathlib.Path] = None, branch: Optional[Dict[str, Any]] = None, log=print) -> int:
    """Controls (a), (b), (c), (e) on `page` of `rec`; (d) when `branch` names {rec, page, key, tile}. Exit 1 if any does not behave."""
    from . import cell_map as CM
    src = CR.resolve_source(rec)
    rows = CR.read_rows(src, [page])
    ed = CR.edition_info(rows)
    pdf = CR.LIB / ed["edition_path"]
    cm_root = cm_root or CM.ROOT_DEFAULT
    ok = True
    canvas, oc, _v, *_ = build_order_page(rows, pdf, page, cm_root)
    base = oc.tally()
    key = "word_dynamic->head"
    # (a)
    _c2, oc_a, *_ = build_order_page(rows, pdf, page, cm_root, plant_head_on_words=True)
    a = oc_a.tally()
    log("(a) head planted over READ words' ink: %s ink px %d -> %d (must rise from the unplanted page)" % (key, _cls(base, "ORDER-VIOLATION", key), _cls(a, "ORDER-VIOLATION", key)))
    ok &= _cls(a, "ORDER-VIOLATION", key) > _cls(base, "ORDER-VIOLATION", key)
    # (b)
    _c3, oc_b, *_ = build_order_page(rows, pdf, page, cm_root, env={"OMR_CLAIM_WORDS_FIRST": "0"})
    b = oc_b.tally()
    # The word claim rows are not filed, the word reader's rows stay. Whether a HEAD box then takes the ink (words -> heads) needs a head box
    # standing on a letter, and the stroke owner refuses a head on a letter's shape, so the ink is usually left OPEN instead: the control
    # counts every word-read ink the word layer does not own and prints the head pair beside it.
    nb, nbase = word_unowned(b), word_unowned(base)
    log("(b) OMR_CLAIM_WORDS_FIRST=0 (word claim rows not filed, the word reader's rows kept): word-read ink the word layer does not own "
        "(words->later violations + words-first OPEN) %d -> %d px (must rise); of it words->heads %d -> %d"
        % (nbase, nb, _cls(base, "ORDER-VIOLATION", key), _cls(b, "ORDER-VIOLATION", key)))
    ok &= nb > nbase
    # (c)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="claim-order-copy-"))
    try:
        for k in ("observations", "abstentions"):
            shutil.copy(src / ("%s.jsonl" % k), tmp / ("%s.jsonl" % k))
        rows2 = CR.read_rows(tmp, [page])
        _c4, oc_c, *_ = build_order_page(rows2, pdf, page, cm_root)
        same = json.dumps(oc_c.tally(), sort_keys=True) == json.dumps(base, sort_keys=True)
        log("(c) identical copy of the rows: %s" % ("identical" if same else "DIFFERENT"))
        ok &= same
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # (e)
    ref = CR.PageInk.tally(canvas)
    ink = int(canvas.ink.sum())
    ok_e = base["ink_px"] + base["staff_line_px"] == ink and ref["ink_px"] == ink
    log("(e) the order canvas lies on the 2.236 canvas: ink px %d = %d + %d staff-line px: %s" % (ink, base["ink_px"], base["staff_line_px"], "yes" if ok_e else "NO"))
    ok &= ok_e
    # (d)
    if branch:
        ok &= control_tip(branch["rec"], branch["page"], branch["key"], branch["tile"], cm_root, log)
    else:
        log("(d) not run here: it needs the code of land-239-flip-wip and a gather made with it (`claim_order tip`, run from that tree)")
    log("controls: %s" % ("ALL BEHAVE" if ok else "A CONTROL DID NOT DO WHAT IT MUST"))
    return 0 if ok else 1


def control_tip(rec: str, page: int, key_path: str, tile_no: int, cm_root: Optional[pathlib.Path] = None, log=print) -> bool:
    """CONTROL (d): the clef tip of Sean's 2.239 round-2 tile `tile_no` (`key_path`), read from a gather made with the 2.239 split ON, must show
    as SPLIT-ACROSS-CLAIM. Run it from the tree that made the gather: the stroke map must cut the cells the way the record's strokes were cut
    (a cell that does not match stroke for stroke is dropped, and the tip would then 'pass' as nothing)."""
    from . import cell_map as CM
    cm_root = cm_root or CM.ROOT_DEFAULT
    brow = CR.read_rows(CR.resolve_source(rec), [page])
    bpdf = CR.LIB / CR.edition_info(brow)["edition_path"]
    _c, oc, v, *_ = build_order_page(brow, bpdf, page, cm_root)
    tile = next(t for t in json.loads(pathlib.Path(key_path).read_text()) if t["tile"] == tile_no)
    x0, y0, x1, y1 = tile["box"]
    box = (slice(y0, y1), slice(x0, x1))
    ink = int(oc.mask[box].sum())
    sp = int((oc.split[box] & oc.mask[box]).sum())
    cl = collections.Counter(CLASSES[int(c)] for c in oc.cls[box][oc.mask[box]])
    log("(d) 2.239 split ON, tile %d (%s) box %s: %d of %d ink px are SPLIT-ACROSS-CLAIM (must be > 0); classes there %s; cells %s; split pieces on the page %d"
        % (tile_no, tile.get("kind"), tile["box"], sp, ink, dict(cl), v, len(oc.split_pieces)))
    return sp > 0 and not v.get("cells_mismatch")


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="claim_order", description=__doc__.split("\n")[0])
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "list":                   # ROADMAP 2.378 stage 1: the order in plain words (no record, no heavy import)
        print(render_list())
        return 0
    if argv and argv[0] == "bench":                  # ROADMAP 2.378 stage 3: replay one saved page under claim orders (tools/omr/staged/claim_order_bench.py)
        from . import claim_order_bench as _B
        return _B.main(argv[1:])
    if argv and argv[0] == "replay":                 # ROADMAP 2.378 stage 4b: re-read the page-wide header pass of one saved page, then the bench (claim_order_replay.py)
        from . import claim_order_replay as _RP
        return _RP.main(argv[1:])
    if argv and argv[0] == "tip":
        ap.add_argument("cmd")
        ap.add_argument("rec")
        ap.add_argument("--page", type=int, required=True)
        ap.add_argument("--tip-key", required=True)
        ap.add_argument("--tip-tile", type=int, default=7)
        ap.add_argument("--cell-map", default=None)
        a = ap.parse_args(argv)
        return 0 if control_tip(a.rec, a.page, a.tip_key, a.tip_tile, pathlib.Path(a.cell_map) if a.cell_map else None) else 1
    if argv and argv[0] == "merge-tiles":
        ap.add_argument("cmd")
        ap.add_argument("out")
        ap.add_argument("pools", nargs="+")
        a = ap.parse_args(argv)
        merge_tiles(a.pools, pathlib.Path(a.out))
        return 0
    if argv and argv[0] == "controls":
        ap.add_argument("cmd")
        ap.add_argument("rec")
        ap.add_argument("--page", type=int, default=0)
        ap.add_argument("--cell-map", default=None)
        ap.add_argument("--branch-rows", default=None)
        ap.add_argument("--branch-page", type=int, default=None)
        ap.add_argument("--tip-key", default=None)
        ap.add_argument("--tip-tile", type=int, default=7)
        a = ap.parse_args(argv)
        br = ({"rec": a.branch_rows, "page": a.branch_page, "key": a.tip_key, "tile": a.tip_tile}
              if a.branch_rows and a.branch_page is not None and a.tip_key else None)
        return controls(a.rec, a.page, pathlib.Path(a.cell_map) if a.cell_map else None, br)
    ap.add_argument("rec", help="slice directory, PLATE:TAG (lane_report slices) or a .record.json under 5 GB")
    ap.add_argument("--pages", default=None)
    ap.add_argument("--tiles", default=None, help="write 12 tiles of the biggest violation pairs to DIR/tiles (key.json beside the folder)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--env", action="append", default=[])
    ap.add_argument("--cell-map", default=None)
    a = ap.parse_args(argv)
    pages = None
    if a.pages:
        pages = []
        for part in a.pages.split(","):
            lo, _, hi = part.partition("-")
            pages += list(range(int(lo), int(hi or lo) + 1))
    t = pathlib.Path(a.tiles) if a.tiles else None
    run(a.rec, pages, tiles=(t / "tiles" if t else None), out=pathlib.Path(a.out) if a.out else (t if t else None),
        env=CR.parse_env(a.env), cm_root=pathlib.Path(a.cell_map) if a.cell_map else None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
