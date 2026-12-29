"""ROADMAP 2.378 stage 6a -- ONE DRIVER FOR THE PAGE-WIDE CLAIMS, AND THE LEDGER IT FILLS (STAGED GATHER; flag `OMR_GATHER_LEDGER`, default ON since 2026-12-02; OFF = the call lines in `gather()`).

    benchmarks/claim-order-2026-12/FINDINGS.md "Stage 6 design" lane 6a, and "Stage 6a".

Sean (2026-12-01): "what we need is the ability to have everything access the information and read it and then be able to move them around to see which
order they should be in"; "all readers get the info they need in the correct order"; and the page is not re-read for each symbol.

THE CAUSE. The order the page-wide readers run in was the order of call lines inside `gather.gather()`; the written list `claim_order.CLAIM_ORDER` only DESCRIBED it
and a check compared the two. A reader could not be moved without editing `gather()`, and the one-page replay had to be taught every lane by hand (stages 4c, 4e and 5
each edited `claim_order_replay.run_pass`). Here the order is the list, once: `run_page_pass` makes the calls in the order the list gives, and BOTH `gather.gather()`
(under the flag) and the replay call it.

THE RULE, as a musician says it. Every reader on the page-wide pass is handed the same page and the same running list of ink already held (`page_ledger.GatherLedger`);
a reader that claims ink adds it to the list at once, so the next reader sees it. NEVER: a reader edits another's entry; a staff line or a barline's label becomes an owner;
the order lives in two places.

WHAT IS HERE.
  `Step`        one reader function the pass calls: a CLAIM step (a `CLAIM_ORDER` claimant's reader, several claimants to one function where the code is one function:
                `gather_page_claims` files the word AND the bracket) or a FIND step (reads, claims nothing: the meter's three header readers, the margin labels, the direction
                words). What a step is called with is `CALLS`: data about HOW, never about WHEN.
  `plan(order)` the steps in the order the list gives: the claim steps follow `order` (default: `claim_order.CLAIM_ORDER`'s, or `HEADER_ORDER_WITH`'s under
                `OMR_HEADER_OWN_INK`; with `OMR_CLAIM_ORDER_FILE` set, that file), the finds stand where `FIND_PLACE` says. It REFUSES (`OrderRefused`, both names in the
                message) an order that runs a step before something it needs: a hard need (`Claimant.needs` naming another claimant; a find the step reads) always; an
                ask (`Claimant.asks`: a claim row it consults) only where the order ADDS a gap the written list does not already have (the accepted gaps stay accepted).
  `run_page_pass(ctx, ...)` calls the plan, hooks `header_ink.after` after each step (a no-op with its flag OFF), and with `OMR_GATHER_LEDGER` ON fills the ledger after each
                step. NOTHING READS THE LEDGER (stage 6a): the record is the same with the flag ON or OFF.

WHICH STEPS ARE ON THE DRIVER (and which are left on a plain call line, and why: FINDINGS "Stage 6a"). On: the five prelude finds, the header block (time signature, clef,
register, key claim, key object, clef slot), the margin labels and direction words, the word / bracket claim, the claim names, the page rests, the tremolo slashes, the missed
accidentals, the page head claims, the stems, the beams and the page arcs. `gather_barline_claim` is a step the REPLAY runs; `gather()` leaves it on its own call line (it runs
before the detector, the columns and the page map exist: `early`). Left off: the slur trace and its claim (the trace ERASES its stroke from the cell raster that every cell reader
after it reads), the hairpin read and claim (between cell readers), and every detector-box family (decided at the settle, not at GATHER).

2.380 (a key change printed mid-staff) adds one entry here: a CLAIM step `gather_key_change` after `gather_key_object` (see `CALLS`; its claimant goes in `claim_order.CLAIM_ORDER`).
2.373 plugs its box-family claims into `GatherLedger.box_family_hook`, not here.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

DERIVED_CHECK = False
ENV = "OMR_GATHER_LEDGER"
#: ROADMAP 2.378 stage 6g (default ON since 2026-12-04, Sean: "Land both on"; an explicit 0/false/no/off/empty disables): `gather.gather()` calls the `EARLY` steps through this driver (`run_early`) on their existing call lines; OFF = those call lines, byte-identical
ENV_EARLY = "OMR_GATHER_LEDGER_EARLY"
#: where the ledger rides to the readers that will ask it (set by `run_page_pass` with the flag ON; never saved)
LEDGER_ATTR = "gather_ledger"


def ledger_enabled() -> bool:
    """`OMR_GATHER_LEDGER` (ROADMAP 2.378 stage 6a), default ON since 2026-12-02 (an explicit 0/false/no/off/empty disables)."""
    return os.environ.get(ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


def early_enabled() -> bool:
    """`OMR_GATHER_LEDGER_EARLY` (ROADMAP 2.378 stage 6g), default ON since 2026-12-04 (an explicit 0/false/no/off/empty disables; ON routes the slur trace, its claim, the hairpin read and its claim through the driver)."""
    return os.environ.get(ENV_EARLY, "1").strip().lower() not in ("", "0", "false", "no", "off")


class OrderRefused(ValueError):
    """An order that runs a step before something it needs. The message names both."""


@dataclass
class Ctx:
    """What every step is handed: the page and the readers' common inputs. `page_map` is the page stroke map (None where it was not built); `one_heads` the page head read."""
    log: Any
    pws: Any
    cells: Sequence[Any]
    local: Dict[int, Tuple[int, int]]
    detections: Dict[str, List[Any]]
    stroke_cells: Any = None
    dossier: Any = None
    sources: Optional[Dict[str, str]] = None
    roster: Any = None
    work_id: Optional[str] = None
    pdf_path: Any = None
    surya_fallback: bool = False
    ocr_fallback: bool = False
    page_map: Any = None
    one_heads: Any = None
    progress: bool = False
    arcs_summary: Any = None             # what `gather_system_arcs` returned (the arc claim reads it); set by `run_early`


def _g(name: str) -> Callable[..., Any]:
    from . import gather as G
    return getattr(G, name)


def _m(mod: str, fn: str) -> Callable[..., Any]:
    import importlib
    return getattr(importlib.import_module("%s.%s" % (__package__, mod)), fn)


def _page_no(pws: Any) -> int:
    return int(getattr(getattr(pws, "page", None), "page_index", 0))


def _page_ink(pws: Any) -> Any:
    return getattr(getattr(pws, "page", None), "binary", None)


# How each step is CALLED: the arguments `gather.gather()` passes today (one line each; the order is NOT here). A new reader on the pass is one entry here and one claimant in CLAIM_ORDER.
CALLS: Dict[str, Callable[[Ctx], Any]] = {
    # ROADMAP 2.378 stage 6g: the four page-wide readers that stand EARLY in `gather()` (see `EARLY`); each is called on its own call line through `run_early`
    "gather_system_arcs": lambda c: _m("arcs_system", "gather_system_arcs")(c.log, c.pws, c.cells, c.local, c.detections, progress=c.progress, page_map=c.page_map),
    "gather_arc_claim": lambda c: _g("gather_arc_claim")(c.log, c.cells, c.local, c.stroke_cells, c.arcs_summary, progress=c.progress, detections=c.detections),
    "gather_wedge_boxes": lambda c: _g("gather_wedge_boxes")(c.log, c.pws, c.cells, c.local, c.detections),
    "gather_hairpin_claim": lambda c: _g("gather_hairpin_claim")(c.log, c.cells, c.local, c.stroke_cells, detections=c.detections),
    "gather_barline_claim": lambda c: _g("gather_barline_claim")(c.log, c.pws, c.cells, c.local),
    # ROADMAP 2.378 stage 6c (flag OMR_BRACKET_OWN_INK, default ON since 2026-12-06): the bracket, read right after the barline claim; `gather()` calls it on its own line (an `EARLY` step), the replay in its place
    "gather_bracket_claim": lambda c: _m("bracket_ink", "gather_bracket_claim")(c.log, c.pws, c.cells, c.local, c.detections, progress=c.progress, page_map=c.page_map),
    "gather_clef_seed": lambda c: _g("gather_clef_seed")(c.log, c.cells, c.local, dossier=c.dossier, sources=c.sources or {}),
    "gather_key_signature": lambda c: _g("gather_key_signature")(c.log, c.pws, c.cells, c.local, c.detections),
    "gather_meter": lambda c: _g("gather_meter")(c.log, c.pws, c.cells, c.local, c.detections),
    "gather_meter_at_bars": lambda c: _g("gather_meter_at_bars")(c.log, c.cells, c.local, c.detections),
    "gather_meter_ocr_at_bars": lambda c: _g("gather_meter_ocr_at_bars")(c.log, c.cells, c.local, c.detections),
    "gather_meter_object": lambda c: _g("gather_meter_object")(c.log, c.pws, c.cells, c.local, c.detections),
    # ROADMAP 2.707 (switch OMR_TEXT_MARKS_CLAIM_THEIR_OWN_INK, ON since landing run 16): the numerals at a system's head, right after the meter object; an echoed word's letters, right after the words
    "gather_text_meter_claims": lambda c: _g("gather_text_meter_claims")(c.log, _page_no(c.pws), _page_ink(c.pws), progress=c.progress),
    "gather_text_word_echo_claims": lambda c: _g("gather_text_word_echo_claims")(c.log, _page_no(c.pws), _page_ink(c.pws), progress=c.progress),
    "gather_clef_pagewide": lambda c: _g("gather_clef_pagewide")(c.log, c.pws, c.cells, c.local, c.detections, stroke_cells=c.stroke_cells),
    "gather_claimed_register": lambda c: _g("gather_claimed_register")(c.log, c.pws, c.cells, c.local, c.detections, stroke_cells=c.stroke_cells),
    "gather_key_signature_claim": lambda c: _g("gather_key_signature_claim")(c.log, c.pws, c.cells, c.local, c.detections),
    "gather_key_object": lambda c: _g("gather_key_object")(c.log, c.pws, c.cells, c.local, c.detections),
    "gather_key_change": lambda c: _g("gather_key_change")(c.log, c.pws, c.cells, c.local, c.detections),             # ROADMAP 2.380 (landed ON 2026-12-02): after the header key object
    "gather_clef_slot_claim": lambda c: _g("gather_clef_slot_claim")(c.log, c.pws, c.cells, c.local, c.detections, stroke_cells=c.stroke_cells),
    "gather_margin_labels": lambda c: _g("gather_margin_labels")(c.log, c.pws, c.cells, c.local, pdf_path=c.pdf_path, surya_fallback=c.surya_fallback, ocr_fallback=c.ocr_fallback),
    "gather_direction_words": lambda c: _g("gather_direction_words")(c.log, c.pws, c.cells, c.local, c.detections, roster=c.roster, work_id=c.work_id),
    "gather_page_claims": lambda c: _g("gather_page_claims")(c.log, c.pws, c.cells, c.local, c.detections, progress=c.progress, page_map=c.page_map),
    "gather_page_claim_names": lambda c: _m("page_claim_names", "gather_page_claim_names")(c.log, c.pws, c.cells, c.local, c.page_map, progress=c.progress),
    "gather_page_claim_boxes": lambda c: _m("page_claim_names", "gather_page_claim_boxes")(c.log, c.pws, c.cells, c.local, c.detections, c.page_map, progress=c.progress),
    "gather_page_tremolo": lambda c: _m("page_tremolo", "gather_page_tremolo")(c.log, c.pws, c.cells, c.local, c.detections, c.page_map, progress=c.progress),
    "gather_page_accidental_ink": lambda c: _m("page_accidental_ink", "gather_page_accidental_ink")(c.log, c.pws, c.cells, c.local, c.detections, c.page_map, progress=c.progress),
    # ROADMAP 2.404 r2 (flag OMR_NOT_A_NOTE_CLAIMS_FIRST, default ON): a BOXED accidental's own ink, claimed after the unboxed ones and before the page head claim
    "gather_not_a_note_first": lambda c: _m("not_a_note_first", "gather_not_a_note_first")(c.log, c.pws, c.cells, c.local, c.detections, c.page_map, c.one_heads,
                                                                                          progress=c.progress),
    "file_one_claims": lambda c: _m("page_heads", "file_one_claims")(c.log, c.pws, c.one_heads, progress=c.progress, page_map=c.page_map),
    "gather_page_stems": lambda c: _m("page_stems", "gather_page_stems")(c.log, c.pws, c.cells, c.local, c.page_map, c.one_heads, c.detections, progress=c.progress),
    "gather_page_beams": lambda c: _m("page_beams", "gather_page_beams")(c.log, c.pws, c.cells, c.local, c.page_map, c.detections, progress=c.progress),
    "gather_beam_ink": lambda c: _m("beam_ink", "gather_beam_ink")(c.log, c.pws, c.cells, c.local, c.page_map, progress=c.progress),    # ROADMAP 2.402 (OFF)
    "gather_page_arcs": lambda c: _m("page_arcs", "gather_page_arcs")(c.log, c.pws, c.cells, c.local, c.page_map, progress=c.progress),
    # ROADMAP 2.719 (switch OMR_NOTE_MARKS_BY_INK, default ON): the staccatos, accents and trills from the page's grey raster, after every mark they must not be taken for
    "gather_note_marks": lambda c: _m("note_mark_ink", "gather_note_marks")(c.log, _page_no(c.pws), getattr(getattr(c.pws, "page", None), "rgb", None), progress=c.progress),
}

#: ROADMAP 2.687 round 5: CLAIM readers `gather()` calls AFTER the page-wide pass, on either driver -- not steps of the pass: they claim after every
#: one of its steps (the note stems after the heads are read and claimed, [3.4]). The claim-order replay re-runs them in that place
#: (`claim_order_replay.POST_PASS`, which `gather()`'s call lines pin); `test_page_pass_2_378_s6a` asks every claim reader to be a pass step or one of these.
AFTER_THE_PASS: Tuple[str, ...] = ("gather_note_stems",)

#: FIND steps (read, claim nothing) and where each stands. "first" = the prelude, in this table's order (they read the raster and the detector's boxes, no claim row);
#: ("before", step) = immediately before that step. A find is not in `CLAIM_ORDER`; its place is data HERE and `test_page_pass_2_378_s6a` pins it to `gather.gather()`'s call lines.
FIND_PLACE: Dict[str, Any] = {
    "gather_clef_seed": "first",
    "gather_key_signature": "first",
    "gather_meter": "first",
    "gather_meter_at_bars": "first",
    "gather_meter_ocr_at_bars": "first",
    "gather_margin_labels": ("before", "gather_page_claims"),
    "gather_direction_words": ("before", "gather_page_claims"),
    "gather_system_arcs": ("before", "gather_arc_claim"),            # ROADMAP 2.378 stage 6g: the trace (and its erase) is read, then the arc claims its ink
    "gather_wedge_boxes": ("before", "gather_hairpin_claim"),        # the hairpin read, then the hairpin claims its ink
}
#: the finds a claim step READS the rows of (a true dependency, checked against the readers' `log.rows(Q.X)` calls: `gather_meter_object` reads the meter template / OCR rows;
#: `gather_page_claims` reads the direction words and the margin labels; the text marks' two claims read the header meter reads and the direction words). The per-cell key reader and the clef seed are read by nothing on the pass (ADJUDICATE reads them).
NEEDS_FIND: Dict[str, Tuple[str, ...]] = {
    "gather_meter_object": ("gather_meter", "gather_meter_at_bars", "gather_meter_ocr_at_bars"),
    "gather_page_claims": ("gather_margin_labels", "gather_direction_words"),
    "gather_text_meter_claims": ("gather_meter",),                  # ROADMAP 2.707: the header's template / OCR reads are its witness
    "gather_text_word_echo_claims": ("gather_direction_words",),    # ROADMAP 2.707: the echoes ride on the direction words' rows
    "gather_arc_claim": ("gather_system_arcs",),                    # ROADMAP 2.378 stage 6g: the arc claim reads the curves the trace returned
    "gather_hairpin_claim": ("gather_wedge_boxes",),                # the hairpin claim reads the wedge read's rows
    "gather_direction_words": ("gather_wedge_boxes",),              # the direction words subtract every detection, the wedge boxes among them: the wedge read stays before them
}
#: what a step RETURNS that a later step is handed: the `Ctx` attribute it is stored in (`run_early` and `run_page_pass` set it)
RESULT_ATTR: Dict[str, str] = {"gather_system_arcs": "arcs_summary"}
#: the steps `run_page_pass` leaves to their own call line in `gather()` (the replay runs them, in their place in the order). The barline claim is called directly there; ROADMAP 2.378
#: stage 6g: the other four are called THROUGH the driver (`run_early`, flag `OMR_GATHER_LEDGER_EARLY`, default ON) on their existing lines -- the trace before the cell ink readers (its erase), the
#: arc claim after the stroke map, the wedge read after the dynamic letters and before the direction words, the hairpin claim after it.
EARLY: Tuple[str, ...] = ("gather_barline_claim", "gather_bracket_claim", "gather_system_arcs", "gather_arc_claim", "gather_wedge_boxes", "gather_hairpin_claim")
#: the steps the replay can re-run from a saved slice and the page (FINDINGS "Stage 6a"): the barline claim and the header block, and the clef seed where the slice holds its rows.
#: Everything else needs the OCR, the detector or the arc trace's erase (finds), or the page head read (memory only), and keeps its saved rows.
REPLAYABLE: Tuple[str, ...] = ("gather_barline_claim", "gather_meter_object", "gather_clef_pagewide", "gather_claimed_register", "gather_key_signature_claim",
                               "gather_key_object", "gather_clef_slot_claim")


@dataclass(frozen=True)
class Step:
    name: str
    kind: str                                   # "claim" | "find"
    claimants: Tuple[str, ...] = ()


def _co() -> Any:
    from . import claim_order as CO
    return CO


def claim_steps() -> Dict[str, Step]:
    """The claim steps, derived from `CLAIM_ORDER`: one per reader function on the driver, with the claimants that file through it."""
    CO = _co()
    out: Dict[str, List[str]] = {}
    for c in CO.CLAIM_ORDER:
        rd = step_reader(c)
        if rd in CALLS and rd not in FIND_PLACE:
            out.setdefault(rd, []).append(c.name)
    return {k: Step(k, "claim", tuple(v)) for k, v in out.items()}


def step_reader(c: Any) -> str:
    """The step a claimant is filed through: its `reader`, except the bracket under `OMR_BRACKET_OWN_INK` (ROADMAP 2.378 stage 6c), which is `gather_bracket_claim` -- the words'
    function (`gather_page_claims`) then files the words alone, so the bracket can stand where the order puts it (`claim_order.BRACKET_ORDER_WITH`)."""
    CO = _co()
    if c.name == CO.BRACKET_ORDER_WITH[1] and CO.bracket_first_on():
        return "gather_bracket_claim"
    return c.reader


def default_names() -> List[str]:
    """The claimant names in the order a default run reads them: `CLAIM_ORDER`'s, with the header claimants in `HEADER_ORDER_WITH`'s order (in the slots they hold) where
    `OMR_HEADER_OWN_INK` is ON; `OMR_CLAIM_ORDER_FILE`, when set, replaces all of it (an explicit order is taken literally)."""
    CO = _co()
    path = os.environ.get(CO.ENV_ORDER, "").strip()
    if path:
        return [c.name for c in CO.load_order_file(path)]
    return written_names()


def written_names() -> List[str]:
    """`default_names()` without any order file: the written list as a default run reads it (the baseline an order's gaps are measured against)."""
    CO = _co()
    names = list(CO.NAMES)
    flag, seq, _asks = CO.HEADER_ORDER_WITH
    if _flag_on(flag):
        slots = sorted(names.index(n) for n in seq)
        for slot, n in zip(slots, seq):
            names[slot] = n
    if CO.barline_first_on():                          # ROADMAP 2.378 stage 6l (flag OMR_BARLINE_CLAIM_FIRST): the barline claim stands before the time-signature box (`BARLINE_ORDER_WITH`)
        _flag_l, moved_l, before_l = CO.BARLINE_ORDER_WITH
        names.remove(moved_l)
        names.insert(names.index(before_l), moved_l)
    if CO.bracket_first_on():                          # ROADMAP 2.378 stage 6c (flag OMR_BRACKET_OWN_INK): the bracket stands right after the barline (`BRACKET_ORDER_WITH`)
        _flag_b, moved, after = CO.BRACKET_ORDER_WITH
        names.remove(moved)
        names.insert(names.index(after) + 1, moved)
    if CO.tremolo_in_order_on():                       # ROADMAP 2.623 round 6 (switch OMR_SLASH_READ_IN_ORDER_BY_INK, LANDED ON 2026-12-23, default ON): the slash right after the beam ink (`TREMOLO_ORDER_WITH`)
        _flag_t, moved_t, after_t = CO.TREMOLO_ORDER_WITH[:3]
        names.remove(moved_t)
        names.insert(names.index(after_t) + 1, moved_t)
    return names


def _flag_on(spec: str) -> bool:
    import importlib
    mod, _, fn = spec.partition(":")
    m = importlib.import_module(mod if mod.startswith("tools.") else "%s.%s" % (__package__, mod))
    return bool(getattr(m, fn)())


def _asked_owners(c: Any) -> Tuple[str, ...]:
    CO = _co()
    flag, _seq, asks = CO.HEADER_ORDER_WITH
    if c.name in asks and _flag_on(flag):
        return tuple(asks[c.name])
    t_asks = CO.TREMOLO_ORDER_WITH[3]
    if c.name in t_asks and CO.tremolo_in_order_on():        # ROADMAP 2.623 round 6: who asks whom with the slash read in his order
        return tuple(t_asks[c.name])
    return tuple(c.asks)


def _needs_of(c: Any) -> Tuple[str, ...]:
    """A claimant's true needs: `Claimant.needs`, or `TREMOLO_ORDER_WITH`'s with its switch ON (ROADMAP 2.623 round 6)."""
    CO = _co()
    t_needs = CO.TREMOLO_ORDER_WITH[4]
    if c.name in t_needs and CO.tremolo_in_order_on():
        return tuple(t_needs[c.name])
    return tuple(c.needs)


def plan(order: Optional[Sequence[str]] = None, *, check: bool = True) -> List[str]:
    """The step names in the order a run makes its calls. `order` = claimant names (default: `default_names()`). Raises `OrderRefused` where a step would run before something it needs."""
    names = list(default_names() if order is None else order)
    out = _plan_of(names)
    if check:
        _check(out, names)
    return out


def _plan_of(names: Sequence[str]) -> List[str]:
    """The steps for the claimant order `names`, finds placed; no need check."""
    CO = _co()
    unknown = [n for n in names if n not in CO.NAMES]
    if unknown:
        raise OrderRefused("the order names %s, which CLAIM_ORDER does not list" % unknown)
    steps = claim_steps()
    by_claimant = {n: s for s, st in steps.items() for n in st.claimants}
    proj = [by_claimant[n] for n in names if n in by_claimant]           # the driven claimants, in the order given
    seq: List[str] = []
    for s in proj:
        if s in seq:
            if seq[-1] != s:
                raise OrderRefused("%s files %s in ONE call; the order puts another reader between them, which this driver cannot do (name them together)"
                                   % (s, " and ".join(steps[s].claimants)))
            continue
        seq.append(s)
    out: List[str] = [f for f, where in FIND_PLACE.items() if where == "first"]
    for s in seq:
        out += [f for f, where in FIND_PLACE.items() if isinstance(where, tuple) and where[1] == s]
        out.append(s)
    return out


def _needs(step: str, steps: Dict[str, Step]) -> List[Tuple[str, str, str]]:
    """`[(needed step, kind "hard"|"ask", why)]` of one claim step."""
    CO = _co()
    out: List[Tuple[str, str, str]] = []
    for f in NEEDS_FIND.get(step, ()):
        out.append((f, "hard", "it reads the rows of %s" % f))
    by_claimant = {n: s for s, st in steps.items() for n in st.claimants}
    ent = {c.name: c for c in CO.CLAIM_ORDER}
    owner_claimants: Dict[str, List[str]] = {}
    for c in CO.CLAIM_ORDER:
        if c.reader in CALLS and c.reader not in FIND_PLACE:
            for o in c.owners:
                owner_claimants.setdefault(o, []).append(c.name)
    if step in steps:
        for n in steps[step].claimants:
            c = ent[n]
            for need in _needs_of(c):
                if need in by_claimant and by_claimant[need] != step:
                    out.append((by_claimant[need], "hard", "%s needs %s" % (n, need)))
            for o in _asked_owners(c):
                for cn in owner_claimants.get(o, ()):
                    if by_claimant[cn] != step:
                        out.append((by_claimant[cn], "ask", "%s asks the %s claim (%s)" % (n, o, cn)))
    return out


def violations(seq: Sequence[str]) -> List[Tuple[str, str, str, str]]:
    """`[(step, needed step, kind, why)]` where `step` stands in `seq` BEFORE a step it needs. A needed step that is not in `seq` is satisfied (it ran earlier, or is not on the pass)."""
    steps = claim_steps()
    pos = {s: i for i, s in enumerate(seq)}
    out: List[Tuple[str, str, str, str]] = []
    for s in seq:
        for need, kind, why in _needs(s, steps):
            if need in pos and pos[need] > pos[s]:
                out.append((s, need, kind, why))
    return out


def _check(seq: Sequence[str], names: Sequence[str]) -> None:
    base = {(s, n) for s, n, k, _w in violations(_plan_of(written_names())) if k == "ask"}
    steps = claim_steps()
    for s, need, kind, why in violations(seq):
        if kind == "ask" and (s, need) in base:
            continue                                       # a gap the written list already has (an accepted gap): stays accepted, never added to
        word = "needs" if kind == "hard" else "asks the claim of"
        raise OrderRefused("this order runs %s (%s) BEFORE %s, which it %s: %s%s" % (
            s, "+".join(steps[s].claimants) if s in steps else "a find", need, word, why,
            "" if kind == "hard" else " (the written list's own order does not have this gap)"))


@dataclass
class PassResult:
    called: List[str] = field(default_factory=list)
    ledger: Any = None
    seconds: Dict[str, float] = field(default_factory=dict)
    note: str = ""


def _ledger_of(ctx: Ctx) -> Any:
    """The ledger of this page: the one already on `pws` for this page map (the early steps made it), else a new one when `OMR_GATHER_LEDGER` is ON and there is a page map, else None."""
    if not ledger_enabled() or ctx.page_map is None:
        return None
    have = getattr(ctx.pws, LEDGER_ATTR, None)
    if have is not None and getattr(have, "pm", None) is ctx.page_map and getattr(have, "_log_of_pass", None) is ctx.log:
        return have                                        # the same page map AND the same log: the early steps filed it (a replay's second arm never inherits a first arm's)
    from . import page_ledger as PL
    led = PL.GatherLedger(ctx.page_map, int(getattr(getattr(ctx.pws, "page", None), "page_index", 0)))
    led._log_of_pass = ctx.log
    led.absorb(ctx.log, "before the pass")
    try:
        setattr(ctx.pws, LEDGER_ATTR, led)                 # memory only, like the page map `header_ink.attach` hands on: the readers to come ask it (`pws.<LEDGER_ATTR>.left(rect)`)
    except Exception:
        pass
    return led


def run_early(ctx: Ctx, step: str) -> None:
    """ROADMAP 2.378 stage 6g: make ONE `EARLY` step's call (`gather()` calls this on the step's own line with `OMR_GATHER_LEDGER_EARLY` ON), keep what it returns for the step after it
    (`RESULT_ATTR`) and, with `OMR_GATHER_LEDGER` ON and a page map, file the claim rows it made on the running ledger. The step's place in the order is its call line's; this only makes
    the call and the ledger entry. `header_ink.after` follows as for every step (a no-op for these)."""
    if step not in EARLY:
        raise OrderRefused("%s is not an early step of the page pass" % step)
    from . import header_ink as HI
    led = _ledger_of(ctx)
    out = CALLS[step](ctx)
    if step in RESULT_ATTR:
        setattr(ctx, RESULT_ATTR[step], out)
    HI.after(ctx.log, ctx.pws, step)
    if led is not None:
        led.absorb(ctx.log, step)


def run_page_pass(ctx: Ctx, order: Optional[Sequence[str]] = None, *, only: Optional[Set[str]] = None, early: bool = False) -> PassResult:
    """Make the page-wide calls in the order the list gives (`plan`). `only` = run just these steps (the replay: the others keep their saved rows); `early` False = leave
    the `EARLY` steps to their own call line (`gather()`), True = run them in their place (the replay). After each step: `header_ink.after` (a no-op with its flag OFF) and,
    with `OMR_GATHER_LEDGER` ON and a page map, `GatherLedger.absorb`. Returns what was called, the ledger and the seconds each step took."""
    from . import header_ink as HI
    seq = plan(order)
    res = PassResult()
    if ledger_enabled():
        if ctx.page_map is None:
            res.note = "no page map: no ledger"
        else:
            had = getattr(ctx.pws, LEDGER_ATTR, None)
            res.ledger = _ledger_of(ctx)                           # a ledger the early steps began (same page map, same log) is carried on; else a new one, as before
            if res.ledger is had and had is not None:
                res.ledger.absorb(ctx.log, "before the pass")
    for s in seq:
        if (not early and s in EARLY) or (only is not None and s not in only):
            continue
        t0 = time.time()
        out = CALLS[s](ctx)
        if s in RESULT_ATTR:
            setattr(ctx, RESULT_ATTR[s], out)
        HI.after(ctx.log, ctx.pws, s)                       # ROADMAP 2.378 stage 4c (flag OMR_HEADER_OWN_INK; nothing with it OFF): the reader's READ areas name their own page strokes
        if res.ledger is not None:
            res.ledger.absorb(ctx.log, s)
        res.called.append(s)
        res.seconds[s] = round(time.time() - t0, 2)
    return res
