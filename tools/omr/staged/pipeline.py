"""The staged pipeline's entry point — GATHER, then ADJUDICATE, then EVALUATE.

⚠️ ALONGSIDE. Nothing in this module is reachable from `transcribe.py`; the
legacy path never imports it. `run_staged` (and `run_staged_on`) is the
entry point, called directly by the staged CLI (`staged/__main__.py`) and by
the web app's staged job (`backend/modules/staged_omr.py`, roadmap 3.3) —
unconditionally, with no mode switch. `OMR_ADJUDICATE`, an early mode flag
for a shadow-run design (one gather, one process, a divergence table against
the legacy path) that was never wired to anything and never run, was removed
at roadmap 0.2b; `divergence()` below is that design's surviving, genuinely
used half, reached through `--against` rather than through a flag.

⚠️ NOTHING IN HERE HAS BEEN MEASURED AGAINST THE LEGACY PATH THE WAY A SHADOW
RUN WOULD HAVE. Accuracy arms are run through the staged CLI's own `--against`
comparison and the acceptance harness, not through an in-process shadow mode.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import consequences  # noqa: F401  -- registers the EVALUATE rules
from . import adjudicators  # noqa: F401  -- registers the decisions
from . import adjudicate, evaluate, gather, groups
# `infer` imports ONLY `record` and loads its own rules lazily inside
# `_ensure_rules`, so importing it here is cheap regardless of which of its
# rules (each gated by its own flag) end up firing.
from . import infer
from . import run_meter
from .run_meter import fewer_collections
from .record import Kind, Log, Outcome, Q, Subject, Verdict


# ─────────────────────────────────────────────────────────────────────────────
# Preparing pages -- the existing phase 1, called and not rewritten
# ─────────────────────────────────────────────────────────────────────────────


def prepare_pages(pdf_path: str, pages: Sequence[int], *,
                  dpi: int = 600) -> List[Tuple[Any, List[Any]]]:
    """Render, detect staves, group systems, cut cells — all existing code.

    ⚠️ This is the FIRST of the hard gathering edges (the full list, derived
    rather than counted, is in `gather.gather`'s docstring): a measure cell
    is DEFINED by `staff.line_ys`, so nothing has coordinates until this has
    run. `extract_measures` enforces it itself (`measure_extractor.py:
    1441-1442`: `if not pws.barlines: detect_barlines(pws)`).
    """
    from ..preprocessing import render_page
    from ..staff_detector import detect_staves
    from ..measure_extractor import extract_measures
    from ..staff_line_removal import remove_staff_lines

    out: List[Tuple[Any, List[Any]]] = []
    for p in pages:
        pws = detect_staves(render_page(pdf_path, p, dpi=dpi))
        pws.staged_page_wide = True      # the page-wide pass's switch: LEGACY callers of `detect_barlines` never set it (2.221 m2)
        cells = extract_measures(pws)
        # ⚠️ THE SECOND IMAGE, AND IT IS NOT OPTIONAL. `extract_measures`
        # leaves `image_no_staff=None`; `line_detection` PREFERS that variant
        # and SILENTLY FALLS BACK to `cell.image` when it is missing
        # (`:265-267`, `:599-601`). So omitting this does not fail -- it
        # degrades the CV rung quietly, which is the exact shape this whole
        # architecture exists to make impossible.
        #
        # ⚠️ AND THE TWO IMAGES GO TO DIFFERENT CONSUMERS ON PURPOSE. Erasing
        # staff lines before YOLO costs 7-13 pooled reading points, takes
        # noteheads to 0.774 on Mozart 41, and MANUFACTURES beam confusion
        # (YOLO beams 46 -> 105, precision 0.783 -> 0.343, firing on staff-line
        # residue). The rule is: ERASE FOR THE CV CONSUMER, BOUND THE SEARCH
        # FOR EVERYONE ELSE, NEVER ERASE FOR THE DETECTOR.
        remove_staff_lines(cells)
        out.append((pws, cells))
    return out


class PreparedPages:
    """⚠️ ROADMAP 2.249: the pages of a run, PREPARED ONE AT A TIME as GATHER reaches them and let go when it moves on.

    `prepare_pages` renders and cuts EVERY page before the first is gathered and the list lives until the run ends;
    measured on Brahms (benchmarks/memory-2026-11/FINDINGS.md) that held ~4 GB per page -- the whole movement could not
    fit in 64 GB before a single verdict was made. A page's preparation reads nothing but the PDF and that page
    (`render_page` -> `detect_staves` -> `extract_measures` -> `remove_staff_lines`), so preparing it just before its
    GATHER instead of all at the start gives GATHER the same pages in the same order; the record is the same.

    `make(p)` returns `prepare_pages`' list for page `p` alone (or `[]`); `page_indices()` answers
    `gather._run_page_indices` without preparing anything. Each page's prepare/gather seconds go to `run_meter`.
    """

    def __init__(self, pages: Sequence[int], make) -> None:
        self._pages = list(pages)
        self._make = make

    def __len__(self) -> int:
        return len(self._pages)

    def page_indices(self):
        return sorted(set(self._pages)) or None

    def __iter__(self):
        import time
        total = len(self._pages)
        for n, p in enumerate(self._pages, 1):
            t = time.time()
            items = self._make(p)
            prep = time.time() - t
            while items:
                item = items.pop(0)     # the list keeps no reference once GATHER holds the page
                t = time.time()
                yield item
                item = None
                m = run_meter.current()
                if m is not None:
                    m.page_done(p, n, total, prep, time.time() - t)
                prep = 0.0


# ─────────────────────────────────────────────────────────────────────────────
# The three stages
# ─────────────────────────────────────────────────────────────────────────────


def _rung_header(surya_fallback: bool, ocr_fallback: bool) -> str:
    """One line naming every OCR rung, requested or not, present or not.

    ⚠️ IT IS A CONTROL, NOT A COURTESY. A run whose `.venv-surya` is missing
    reads no margin labels and no direction words and says nothing about it --
    which is the failure that makes a timing arm or a reach figure void
    without looking void, and the reason a benchmark arm has to be able to
    assert "both rungs were up" before it believes its own numbers
    (`docs/scope-surya-staged-optin-2026-09-16.md` §9, control 3).

    ⚠️ BOTH CONSUMERS ARE NAMED, because they are gated differently and a
    header that showed only one would licence exactly the wrong conclusion:
    the LABEL rungs are opt-in per run (`--surya` / `--ocr`), while the
    DIRECTION reader is on by default under `OMR_DIRECTION_TEXT` and spawns
    Surya on every page regardless. A run with neither flag is not a run
    without Surya.
    """
    def _installed(mod_name: str) -> bool:
        try:
            import importlib
            mod = importlib.import_module("." + mod_name, "tools.omr")
            return bool(mod.available())
        except Exception:                                     # noqa: BLE001
            return False

    def _state(mod_name: str, requested: bool) -> str:
        ok = _installed(mod_name)
        if not requested:
            return "off" + ("" if ok else " (not installed)")
        return "on" if ok else "on BUT NOT INSTALLED"

    directions_on = gather.direction_text_enabled()
    return ("  rungs: labels text_layer=on"
            f" surya={_state('staff_labels_surya', surya_fallback)}"
            f" tesseract={_state('staff_labels_tesseract', ocr_fallback)}"
            f" | directions OMR_DIRECTION_TEXT={'1' if directions_on else '0'}"
            f" surya={_state('staff_labels_surya', directions_on)}"
            f" tesseract={_state('staff_labels_tesseract', directions_on)}")


#: The stages `decide()` can be asked to stop AFTER, in order. `"gather"` is
#: listed for `run_staged`/`run_staged_on`'s benefit (it never reaches
#: `decide()`, which always starts by running ADJUDICATE) — see
#: `--through` on the CLI and ROADMAP 2.34.
STAGES: tuple = ("gather", "adjudicate", "evaluate", "infer")


def _stage_allowed(through: str, stage: str) -> bool:
    """True if `stage` is at or before the `through` ceiling."""
    return STAGES.index(stage) <= STAGES.index(through)


@fewer_collections()
def decide(log, *, progress: bool = False, after_adjudicate=None,
           through: str = "infer") -> dict:
    """THE ONE DECIDING SEQUENCE: ADJUDICATE → GROUPS → EVALUATE → INFER →
    the bounded second EVALUATE over what INFER wrote.

    ⚠️⚠️ EXTRACTED 2026-09-23 BECAUSE A SECOND COPY HAD ALREADY DRIFTED.
    `review/rerun.py` restated this sequence when roadmap 3.4 landed, and
    roadmap 2.10 then added the second EVALUATE pass HERE and not there --
    so a re-run over a human's corrections filled the clef and restated
    no pitch beneath it (`benchmarks/omr-stage-review-2026-09/FINDINGS.md`
    §C: *"infer:fill_clef_gap decides alto and not one head gets a
    pitch"*). One function, two callers, no order to keep in step.

    `after_adjudicate(log)` runs on the log between ADJUDICATE and GROUPS
    (the A/B divergence needs exactly that point) and its result is
    returned as `divergence`.

    ⚠️ ROADMAP 2.34, Sean: *"if we try grafting weights can we do that in
    the first 2 stages of production … where it just handles gathering ink
    and boxing and identifying before it goes to all of the other
    stages?"* -- `through` is the ceiling ADJUDICATE, EVALUATE or INFER may
    not run past. The default, `"infer"`, is every stage exactly as before
    this parameter existed -- `rerun.py`'s call site passes none of this and
    is unaffected. `through="adjudicate"` returns right after ADJUDICATE
    (and the A/B divergence table, which is computed at that same point
    regardless): no GROUPS, no EVALUATE, no INFER, and the returned dict's
    `"agreement"`/`"evaluation"`/`"inference"`/`"reevaluation"` are all
    `None` -- the same "absent means the stage did not run" convention
    `inference` already used, extended upward. `stopped_after` names the
    ceiling actually hit, or `None` on a full run, so a consumer never has
    to infer it from which keys are missing.
    """
    if through not in STAGES or through == "gather":
        raise ValueError(
            f"decide() always runs ADJUDICATE; through={through!r} must be "
            f"one of {STAGES[1:]!r}. A 'gather'-only stop is handled by the "
            f"caller, before decide() is ever invoked.")
    if progress:
        print("ADJUDICATE")
    with run_meter.stage("adjudicate"):
        verdicts = adjudicate.run(log, progress=progress)

    # On THIS log, before any consequence can restate a value. See the
    # docstring -- the position is load-bearing, not incidental. The caller
    # supplies the comparison so this function stays the ONE deciding
    # sequence and knows nothing about a legacy file.
    divergence_report = None if after_adjudicate is None \
        else after_adjudicate(log)

    if not _stage_allowed(through, "evaluate"):
        return {"verdicts": verdicts, "agreement": None, "evaluation": None,
                "inference": None, "reevaluation": None,
                "divergence": divergence_report, "stopped_after": "adjudicate"}

    # ⚠️ BETWEEN ADJUDICATE AND EVALUATE, and the position is the claim: the
    # verdict-sourced groups need the decisions to have run, and running
    # before EVALUATE means the report describes what was ADJUDICATED rather
    # than what a consequence later restated.
    if progress:
        print("GROUPS")
    with run_meter.stage("groups"):
        agreement = groups.run(log, progress=progress)

    if progress:
        print("EVALUATE")
    with run_meter.stage("evaluate"):
        report = evaluate.run(log, progress=progress)

    if not _stage_allowed(through, "infer"):
        return {"verdicts": verdicts, "agreement": agreement,
                "evaluation": report, "inference": None,
                "reevaluation": None, "divergence": divergence_report,
                "stopped_after": "evaluate"}

    # ⚠️⚠️ INFER — AFTER EVALUATE, BEFORE EXPORT, AND OFF BY DEFAULT.
    #
    # The position is the claim: this stage weighs what is most LIKELY, and it
    # cannot do that before the consequences of the settled decisions are in
    # the log. `infer.run` takes `report` as an argument rather than trusting
    # this call site, so the ordering is structural rather than a convention
    # somebody has to preserve when editing this function.
    #
    # ⚠️ OFF MEANS ABSENT, NOT QUIET. The key is omitted entirely when the
    # stage did not run -- the same `**({} if ... else {...})` shape the
    # divergence table uses below -- so a record from a tree carrying INFER is
    # byte-identical to one from a tree without it, and an arm isolating an
    # EARLIER stage (`readjudicate`, `reexport_arm`) never has to know this
    # stage exists. Writing `"inference": None` instead would break exactly
    # that, and is the kind of harmless-looking addition that reaches an arm
    # which was supposed to be blind to it.
    inference_report = None
    reevaluation_report = None
    if infer.stage_should_run():
        if progress:
            print("INFER")
        with run_meter.stage("infer"):
            inference_report = infer.run(log, report, progress=progress)

        # ⚠️⚠️ THE SECOND EVALUATE PASS, BOUNDED TO WHAT INFER JUST WROTE
        # (roadmap 2.10). INFER runs AFTER EVALUATE, and a notehead's PITCH is
        # an EVALUATE consequence of the clef -- so an inference that fills a
        # clef the reader abstained on changes NOTHING unless something
        # restates the pitches beneath it. `evaluate.run_over` fires a rule
        # only where its own cause, or a verdict it DECLARES it also reads, is
        # one of the verdicts INFER wrote this run; since INFER writes only
        # where the record had no answer, every rule that fires here is one
        # the first pass skipped. The rejected alternatives -- the guess in
        # ADJUDICATE, the pitch in EXPORT, a second FULL `run` -- are recorded
        # on `run_over` itself.
        #
        # ⚠️ ITS KEY IS ABSENT UNLESS INFER RAN, exactly like `inference`'s,
        # so `OMR_INFER=0 OMR_SLOT_FAMILY_BLOCK=0 OMR_CLEF_GAP=0` still yields
        # a record byte-identical to one from a tree without this stage.
        # ⚠️ DERIVED FROM THE LOG, not walked out of the report's tuples:
        # `infer.inferred_verdicts` is the query the stage already provides
        # for exactly *"which verdicts did INFER write"*, and a second way of
        # answering it is a second thing to keep in step.
        if progress:
            print("EVALUATE (bounded, over the inferred values)")
        n_before = len(log.all_verdicts())
        with run_meter.stage("evaluate_bounded"):
            reevaluation_report = evaluate.run_over(
                log, infer.inferred_verdicts(log), progress=progress)

        # ⚠️ ROADMAP 2.711: A NARROWING THE BOUNDED PASS FILED IS STILL CHOSEN
        # BY ITS OWN INFER RULE. A rule that declares `after_bounded_evaluate`
        # (2.669's `choose_signed_spelling`: `respell_accidental` reaches a
        # staff whose key INFER filled only here) is asked once more, over the
        # narrowings `run_over` just filed and nothing else; EXPORT never
        # argmaxes one and raised on Litolff p10 before this. One pass, no
        # EVALUATE after it. Where nothing is to choose, nothing runs and the
        # report is untouched (`log.all_verdicts()` keeps filing order).
        inference_report = infer.choose_after_bounded_evaluate(
            log, log.all_verdicts()[n_before:], inference_report,
            progress=progress)

    return {"verdicts": verdicts, "agreement": agreement,
            "evaluation": report, "inference": inference_report,
            "reevaluation": reevaluation_report,
            "divergence": divergence_report, "stopped_after": None}


def run_staged(pdf_path: str, pages: Sequence[int], *,
               detector: Any = None, dpi: int = 600,
               conf_threshold: float = 0.25, imgsz: Optional[int] = None,
               dossier: Any = None, roster: Any = None,
               work_id: Optional[str] = None,
               surya_fallback: bool = True, ocr_fallback: bool = True,
               ink_component_rows: bool = False,
               input_domain_classification: Any = None,
               movements: Any = None,
               legacy: Optional[Dict[str, Dict[str, Any]]] = None,
               progress: bool = False, through: str = "infer",
               cell_map: Any = None, lazy_basis: bool = False) -> Dict[str, Any]:
    """GATHER -> ADJUDICATE -> EVALUATE, once, in that order.

    `cell_map` (ROADMAP 2.231): a master cell map directory; the pages are LOADED from it (`cell_map.load_prepared`,
    which raises on any mismatch) instead of cut by `prepare_pages`. None = cut fresh, exactly as before.

    `through` (ROADMAP 2.34) stops the run after `"gather"`, `"adjudicate"`
    or `"evaluate"` — see `decide()`'s docstring. The default, `"infer"`,
    is unchanged from before this parameter existed.

    `legacy` is `{quantity: {subject_key: value}}` from `legacy.load`. Pass it
    here rather than gathering a second time to build the divergence table --
    see `run_staged_on`.

    ⚠️⚠️ `pdf_path` IS FORWARDED TO `gather`, AND UNTIL 2026-09-11 IT WAS NOT.
    This function took the path, used it to RASTERISE, and dropped it --
    so `gather_margin_labels` saw `pdf_path=None` and filed
    `not_implemented: "no pdf_path supplied to gather()"` on every staff of
    every staged run this repo has ever made. `Q.MARGIN_LABEL` therefore had
    NO PRODUCER, which is why `Q.INSTRUMENT` abstains `no_evidence` and the
    part join falls back to position. The parameter existed on `gather` and
    the only call site that ever supplied it was `gather`'s own forward to
    the reader -- *the value existed and nothing read it*, in its sharpest
    form: a reader reporting "not implemented" on a page that prints labels.

    Measured on Litolff Beethoven 5 p.1-4 (`probe/margin_label_reach.py` in
    `benchmarks/omr-part-join-phase2-2026-09/`): the cascade reads **50 labels
    over 75 staves**, twelve of twelve on the movement's opening system.
    """
    if cell_map:
        from . import cell_map as _cell_map
        prepared = _cell_map.load_prepared(pdf_path, pages, dpi=dpi, root=cell_map)
        _loaded = iter(prepared)       # eager (the master is loaded and checked whole); metered page by page
        prepared = PreparedPages(pages, lambda _p: [next(_loaded)])
    else:
        # ROADMAP 2.249: one page at a time (`PreparedPages`), never all of them at once.
        prepared = PreparedPages(pages, lambda p: list(prepare_pages(pdf_path, [p], dpi=dpi)))
    return run_staged_on(prepared, detector=detector,
                         conf_threshold=conf_threshold, imgsz=imgsz,
                         dossier=dossier, roster=roster, pdf_path=pdf_path,
                         work_id=work_id,
                         surya_fallback=surya_fallback,
                         ocr_fallback=ocr_fallback,
                         ink_component_rows=ink_component_rows,
                         input_domain_classification=input_domain_classification,
                         movements=movements,
                         legacy=legacy, progress=progress, through=through,
                         lazy_basis=lazy_basis)


def run_staged_on(prepared: Sequence[Tuple[Any, Sequence[Any]]], *,
                  detector: Any = None, conf_threshold: float = 0.25,
                  imgsz: Optional[int] = None, dossier: Any = None,
                  roster: Any = None, pdf_path: Any = None,
                  work_id: Optional[str] = None,
                  surya_fallback: bool = True, ocr_fallback: bool = True,
                  ink_component_rows: bool = False,
                  input_domain_classification: Any = None,
                  movements: Any = None,
                  through: str = "infer",
                  legacy: Optional[Dict[str, Dict[str, Any]]] = None,
                  progress: bool = False, lazy_basis: bool = False) -> Dict[str, Any]:
    """The stages, over pages someone else prepared.

    `lazy_basis` (ROADMAP 2.249): `result["record"]`'s ADJUDICATE verdicts carry their `record.LazyBasis` rather than
    the spelled-out list (`Log.to_json`) -- for the CLI, whose writer and exporter read it as the list.

    Split out so a test can drive the whole pipeline on a synthesized page
    with no PDF, no weights and no venv -- which is what makes the coherence
    tests cheap enough to run every time.

    ⚠️ `legacy` BUILDS THE DIVERGENCE TABLE FROM *THIS* LOG, and that is the
    whole point of the parameter. Until 2026-09-08 the CLI called this
    function and then, under `--against`, ran `prepare_pages` -> `gather` ->
    `adjudicate` A SECOND TIME and compared against that second log. So
    `result["adjudication"]` and `result["divergence"]` described two
    different passes -- which contradicts this module's own docstring, where
    "both paths consume the same detections and jitter cancels exactly" is
    given as a reason shadow mode is one process on one gather. Detector
    jitter is documented and real here: a from-scratch rebuild of the hairpin
    fix reproduced the categorical result and not the edit count, the same
    four boxes' confidences moving between runs on byte-identical code. It
    also doubled the runtime of every `--against` run.

    ⚠️ COMPUTED IMMEDIATELY AFTER ADJUDICATE, BEFORE GROUPS AND EVALUATE, and
    the position is the claim -- the same reasoning `groups` states for its
    own position. A consequence may RESTATE a value in the log, so a table
    built after EVALUATE would compare the legacy path against post-
    consequence values while calling them decisions. That is a different
    measurement, and a defensible one, but it is not the one the old code
    took and it must not change silently.
    """
    run_meter.start()        # ROADMAP 2.249: per-page / per-stage seconds + RSS, flushed to stderr; never read by a stage
    if progress:
        print("GATHER")
        print(_rung_header(surya_fallback, ocr_fallback))
    # ⚠️⚠️ ONE SURYA WORKER FOR THE WHOLE GATHER, so the model load is paid
    # ONCE instead of twice per page. `gather()` calls Surya twice on every
    # page -- `gather_margin_labels` then `gather_direction_words`, adjacent
    # in its own body -- and until 2026-09-16 each spawned a fresh worker
    # which spawned a fresh `llama-server`. Measured over 24 paired calls,
    # the second spawn in one process costs +0.12 s MORE than the first:
    # there was no sharing to lose.
    #
    # ⚠️ Opened HERE and not inside `gather` because the saving is a property
    # of the RUN, and because this is the level that already owns the other
    # run-scoped decisions. It is a no-op when Surya is absent, when neither
    # consumer asks for it, or when the worker will not start -- in which
    # case every call spawns one-shot exactly as before.
    from ..staff_labels_surya import worker_session
    with worker_session(), run_meter.stage("gather"):
        log = gather.gather(prepared, detector=detector,
                            conf_threshold=conf_threshold, imgsz=imgsz,
                            dossier=dossier, roster=roster, pdf_path=pdf_path,
                            work_id=work_id,
                            surya_fallback=surya_fallback,
                            ocr_fallback=ocr_fallback,
                            ink_component_rows=ink_component_rows,
                            input_domain_classification=
                                input_domain_classification,
                            movements=movements,
                            progress=progress)

    # ⚠️ ROADMAP 2.34. `through="gather"` never calls `decide()` at all --
    # ADJUDICATE, GROUPS, EVALUATE and INFER all sit inside it, and
    # `decide()` itself refuses to be asked to stop before ADJUDICATE (see
    # its docstring). `log` is already frozen by `gather.gather()` above,
    # exactly as it is on every other path.
    if through == "gather":
        run_meter.finish()
        return {
            "record": log.to_json(lazy_basis=lazy_basis),
            "summary": log.summary(),
            "adjudication": _adjudication_report(log, ()),
            "stubs": {"decisions": [], "consequences": []},
            "stopped_after": "gather",
        }

    decided = decide(
        log, progress=progress, through=through,
        after_adjudicate=None if legacy is None
        else (lambda lg: divergence(lg, legacy)))
    verdicts = decided["verdicts"]
    agreement = decided["agreement"]
    report = decided["evaluation"]
    inference_report = decided["inference"]
    reevaluation_report = decided["reevaluation"]
    divergence_report = decided["divergence"]
    stopped_after = decided["stopped_after"]
    run_meter.finish()
    # ROADMAP 2.249: every stage has run; the closure memos are pure and nothing below asks for them, so they are let go
    # before `to_json` builds the record beside the log (the run's high-water mark).
    log.release_closure_memo(quantities=True)

    return {
        "record": log.to_json(lazy_basis=lazy_basis),
        "summary": log.summary(),
        "adjudication": _adjudication_report(log, verdicts),
        # ⚠️ Redundant groups: several witnesses to ONE fact, and whether they
        # agree. It has NO CONSUMER today, deliberately -- seeing that
        # witnesses disagree is one job and acting on it is another. Surfaced
        # here rather than kept internal so it cannot become the ninth
        # complete recorder that recorded nothing.
        #
        # ⚠️ ABSENT, NOT NULL, WHEN `through="adjudicate"` STOPPED BEFORE
        # GROUPS EVER RAN (ROADMAP 2.34) -- the same "off means absent"
        # convention `inference` below already used, extended upward so a
        # record from a `through="infer"` (the default, unchanged) run is
        # byte-identical to one from a tree without this parameter at all.
        **({} if agreement is None else {"agreement": agreement.to_json()}),
        **({} if report is None else {"evaluation": report.to_json()}),
        "stubs": {
            "decisions": list(adjudicate.stubs()),
            "consequences": [] if report is None else sorted(set(report.stubs)),
        },
        **({} if divergence_report is None
           else {"divergence": divergence_report}),
        **({} if stopped_after is None else {"stopped_after": stopped_after}),
        # ⚠️ The bounded second EVALUATE pass rides INSIDE `inference` and is
        # NOT a second top-level key. Two reasons, and the first is a property
        # a test already pins: `test_infer_bypass` asserts that turning the
        # stage on adds exactly ONE top-level key, which is how *off means
        # ABSENT* stays checkable rather than becoming a growing list of
        # exceptions. The second is that this pass EXISTS only because INFER
        # ran -- it is the price of the guess, not a stage of its own -- and
        # it is kept out of `evaluation` for the mirror reason: that key is
        # *what FOLLOWED from what was read*, and a reader who cannot tell the
        # two apart cannot price the guess.
        **({} if inference_report is None
           else {"inference": {
               **inference_report.to_json(),
               **({} if reevaluation_report is None
                  else {"reevaluation": reevaluation_report.to_json()})}}),
    }


def _adjudication_report(log: Log, verdicts: Sequence[Any]) -> Dict[str, Any]:
    """What ADJUDICATE did, split the way the design says to read it.

    ⚠️ DECIDED and ABSTAINED are reported APART, and abstentions are reported
    beside the REASON they carry rather than as a shortfall. A quantity with
    0 decided and 400 abstained is a decision working correctly on evidence
    it does not have; a quantity with 0 of both never ran. A single
    "coverage" number hides which one you are looking at -- and this project
    has already read one completeness figure as an accuracy figure
    (`slot_index` "193 of 193", cited as evidence the fact was RIGHT, from a
    probe that counts `len(slots)` and never which staff landed in which
    slot).
    """
    decided: Dict[str, int] = {}
    abstained: Dict[str, Dict[str, int]] = {}
    excluded: List[List[str]] = []
    missing: Dict[str, int] = {}

    for v in verdicts:
        if v.outcome is Outcome.DECIDED:
            decided[v.quantity] = decided.get(v.quantity, 0) + 1
        else:
            bucket = abstained.setdefault(v.quantity, {})
            bucket[v.reason] = bucket.get(v.reason, 0) + 1
        for q in v.missing:
            missing[q] = missing.get(q, 0) + 1
        for row_id, why in v.excluded:
            excluded.append([v.quantity, row_id, why])

    return {
        "decided": {k: decided[k] for k in sorted(decided)},
        "abstained": {k: abstained[k] for k in sorted(abstained)},
        "missing_evidence": {k: missing[k] for k in sorted(missing)},
        "excluded_as_circular": excluded,
        "n_verdicts": len(verdicts),
    }


# ─────────────────────────────────────────────────────────────────────────────
# The A/B
# ─────────────────────────────────────────────────────────────────────────────

#: How a (subject, quantity) pair compares between the two paths.
AGREE = "agree"
DIFFER = "differ"
NEW_ABSTENTION = "new_abstention"
NEW_DECISION = "new_decision"
LEGACY_ONLY = "legacy_only"
#: ⚠️ The two sides state the same fact in shapes that cannot be compared.
#: NOT folded into DIFFER -- see `_canonical`.
NOT_COMPARABLE = "not_comparable"

#: A staged verdict that NARROWED -- "it is one of these, and I cannot choose".
#:
#: ⚠️ NOT A DISAGREEMENT, and reporting it as one was a live defect until
#: 2026-09-08. `divergence` special-cased ABSTAINED only, so a NARROWED verdict
#: (whose `value` is None by construction) fell through to the comparison and
#: read DIFFER against whatever legacy decided. On Brahms 1 p2 that was 4 of
#: 16 "disagreements", every one of them a clef narrowed to {treble, bass}
#: with support 3.0 each -- and legacy's answer INSIDE the candidate set.
#:
#: The collapse `Outcome.NARROWED` exists to prevent, arriving one stage later:
#: ASSUMPTIONS D15 warns against resolving a narrowing by taking candidates[0];
#: this resolved it by calling it wrong.
NEW_NARROWING = "new_narrowing"

#: The mirror of `LEGACY_ONLY`: a staged verdict the legacy extractor carries
#: no counterpart for, so the comparison loop never reached it.
#:
#: ⚠️ THIS IS NOT A RESULT, IT IS A MEASURE OF THE TABLE'S OWN BLINDNESS.
#: A large number here means the divergence table is describing a fraction of
#: what the staged path decided, and the fraction is now stated instead of
#: being left for a reader to discover by counting quantities by hand.
STAGED_ONLY = "staged_only"


def _fifths_from_legacy_key(v: Any) -> Any:
    """`{'sharps': 0, 'flats': 2, ...}` -> `-2`, the staged path's own unit.

    ⚠️ THE TWO PATHS STATE THE KEY IN DIFFERENT UNITS AND `==` NEVER NOTICED.
    `transcribe` writes a dict; `adjudicators.header` returns `int(fifths)`.
    A dict never equals an int, so before 2026-09-08 EVERY key-signature row
    where both sides decided was reported DIFFER **by construction** --
    including perfect agreement. Measured on Beethoven 5 / Litolff p1: 4 of 4
    decided rows reported `differ`, and adjudicated against the dossier's
    written keys the staged path was RIGHT on 3 of them, so the table was
    accidentally telling the truth for the wrong reason.
    """
    if isinstance(v, dict) and ("sharps" in v or "flats" in v):
        return int(v.get("sharps") or 0) - int(v.get("flats") or 0)
    return v


def _instrument_name(v: Any) -> Any:
    """Compare instruments on the field BOTH sides carry, and only that.

    Legacy emits `{"name": ...}`; the staged path emits name plus family and
    more. Two dicts with different key sets are never equal, so this would
    have reported DIFFER on every decided row the day `instrument` stopped
    abstaining -- latent rather than observed, and found by asking what each
    adjudicator returns rather than by reading a table.

    ⚠️ Comparing on the shared field NARROWS the claim: agreement here means
    the two paths named the same instrument, NOT that they agree about family
    or transposition. The row keeps both raw values so that is checkable.
    """
    return v.get("name") if isinstance(v, dict) else v


#: Per-quantity adapters onto a shared representation. A quantity absent here
#: is compared as-is.
#:
#: ⚠️ THIS IS AN ADAPTER, NOT A COERCION. It may only re-express a value in
#: the other side's unit. It must never make two genuinely different readings
#: look equal -- that would manufacture agreement, which is worse than the
#: false disagreement it replaces, because a false DIFFER gets investigated
#: and a false AGREE does not.
_CANONICAL = {
    Q.KEY_SIGNATURE: _fifths_from_legacy_key,
    Q.INSTRUMENT: _instrument_name,
}


def _canonical(quantity: str, legacy_value: Any, staged_value: Any):
    """`(legacy, staged, comparable)` in a shared representation."""
    fn = _CANONICAL.get(quantity)
    if fn is not None:
        legacy_value, staged_value = fn(legacy_value), fn(staged_value)
    # ⚠️ A shape mismatch no adapter handles is its OWN outcome, counted, not
    # absorbed into DIFFER. The symbol ledger settled this principle already:
    # `uncorresponded` and `not_assessable` are first-class and are COUNTED.
    # Reporting "these disagree" about two things that were never comparable
    # is a claim the data does not support.
    scalar = (str, int, float, bool, type(None))
    if isinstance(legacy_value, dict) != isinstance(staged_value, dict):
        return legacy_value, staged_value, False
    if isinstance(legacy_value, scalar) and isinstance(staged_value, scalar):
        if isinstance(legacy_value, bool) != isinstance(staged_value, bool):
            return legacy_value, staged_value, False
    return legacy_value, staged_value, True



def _staves_touched(sub: Subject, legacy: Dict[str, Any]) -> int:
    """How many staves a disagreement at this subject reaches.

    The ranking key Step 2 asks for. A wrong clef on one staff is one staff
    wrong; a wrong staff COUNT on a system is wrong about every staff in it,
    and ranking them equally would put the cheap fix above the expensive one.

    ⚠️ The system's width is taken from the LEGACY extractor's own
    `system_staff_count`, not from the staged log -- because on exactly the
    rows where that quantity DIFFERS the two disagree about the answer, and
    ranking a disagreement by the staged side's number would let a decision
    inflate its own importance. Where legacy has no count the row falls back
    to 1, which under-ranks rather than over-ranks it.
    """
    if sub.kind in (Kind.STAFF, Kind.CELL, Kind.GLYPH):
        return 1
    if sub.kind is Kind.SYSTEM:
        n = legacy.get(Q.SYSTEM_STAFF_COUNT, {}).get(sub.to_key())
        return int(n) if isinstance(n, int) and n > 0 else 1
    # PAGE / DOCUMENT: every staff underneath it.
    total = 0
    for key, n in legacy.get(Q.SYSTEM_STAFF_COUNT, {}).items():
        other = Subject.from_key(key)
        if sub.contains(other) and isinstance(n, int):
            total += n
    return total or 1


def _basis_summary(log: Log, v: "Verdict | None") -> Dict[str, Any] | None:
    """What this verdict RESTED ON, as quantities rather than row ids.

    `Verdict.basis` is the ancestor closure -- the whole point of the record,
    and the thing that makes a divergence traceable to the decision that caused
    it ("this note is B" back through the clef, the key and the notehead
    position). Raw it is a list of opaque ids; translated into the quantities
    they carry it is readable, and the ids stay for anyone who wants to walk it.
    """
    if v is None or not v.basis:
        return None
    quantities: Dict[str, int] = {}
    for rid in v.basis:
        row = log.row(rid)
        if row is not None:
            quantities[row.quantity] = quantities.get(row.quantity, 0) + 1
    return {"rests_on": quantities, "n_rows": len(v.basis),
            "used": list(v.used), "ids": list(v.basis)}


def _coverage(log: Log, legacy: Dict[str, Any]) -> Dict[str, Any]:
    """Which quantities each side speaks about -- the table's own blind spots.

    ⚠️ Written because the shape of this failure is not a wrong number but a
    MISSING ONE, and a missing number looks like agreement. Stating both
    vocabularies makes "the extractor does not carry this" a fact on the
    record rather than something a reader has to notice.
    """
    from .legacy import EXTRACTED_QUANTITIES

    staged = sorted({v.quantity for v in log.all_verdicts()})
    old = sorted(legacy)
    missing = set(staged) - set(old)
    # ⚠️ TWO DIFFERENT FACTS, and they look identical in the output -- both are
    # just an absent key. `meter` is EXTRACTABLE and was reported "not
    # extracted" on Brahms 1 p2 because that page's systems carried
    # `time_signature: None`, which would have sent a reader looking for
    # missing code. Split them.
    return {"legacy_quantities": old, "staged_quantities": staged,
            "compared": sorted(set(old) & set(staged)),
            "staged_not_extracted": sorted(missing - EXTRACTED_QUANTITIES),
            "extractable_but_legacy_silent": sorted(
                missing & EXTRACTED_QUANTITIES),
            "legacy_not_decided": sorted(set(old) - set(staged))}


def divergence(log: Log, legacy: Dict[str, Any]) -> Dict[str, Any]:
    """Compare the staged verdicts against the legacy path's values.

    `legacy` is `{quantity: {subject_key: value}}` -- whatever the old
    pipeline concluded, extracted by the caller.

    ⚠️ `new_abstention` IS COUNTED SEPARATELY BECAUSE IT IS A FEATURE THAT
    SCORES AS A LOSS. musicdiff charges an absent element, so a decision that
    correctly declines to guess makes the pooled number WORSE. The precedent
    is already in the tree: `OMR_SLOT_STITCH` is structurally right, doubles
    its named bucket 715 -> 1,632, and ships default-off with the reason
    recorded. Read this column before reading any score.
    """
    rows: List[Dict[str, Any]] = []
    counts: Dict[str, int] = {AGREE: 0, DIFFER: 0, NEW_ABSTENTION: 0,
                              NEW_NARROWING: 0, NEW_DECISION: 0,
                              LEGACY_ONLY: 0, NOT_COMPARABLE: 0}

    for quantity, by_subject in sorted(legacy.items()):
        for subject_key, old in sorted(by_subject.items()):
            sub = Subject.from_key(subject_key)
            v = log.verdict(quantity, sub)
            if v is None:
                outcome = LEGACY_ONLY
                new = None
            elif v.outcome is Outcome.ABSTAINED:
                outcome = NEW_ABSTENTION
                new = None
            elif v.outcome is Outcome.NARROWED:
                # ⚠️ A narrowing is only a DISAGREEMENT if legacy's answer is
                # not among the candidates. "It is treble or bass" against a
                # legacy 'treble' is the staged path declining to choose, and
                # one of its choices being right; against a legacy 'alto' it
                # is the two paths genuinely differing. Recording both as one
                # outcome would hide the distinction the state exists for.
                # ⚠️ `Verdict.candidates` holds `Candidate` DATACLASSES at
                # runtime and dicts only once serialised. The first cut wrote
                # `c.get("value")`, whose unit test passed because the FIXTURE
                # used dicts -- green on a shape the pipeline never produces,
                # and it died on the first real page. Accept both.
                cands = [getattr(c, "value", None) if not isinstance(c, dict)
                         else c.get("value") for c in (v.candidates or [])]
                inside = False
                for c in cands:
                    lc, sc, ok = _canonical(quantity, old, c)
                    if ok and lc == sc:
                        inside = True
                        break
                outcome = NEW_NARROWING
                new = {"candidates": cands, "legacy_in_candidates": inside}
            elif old is None:
                outcome = NEW_DECISION
                new = v.value
            else:
                new = v.value
                lc, sc, comparable = _canonical(quantity, old, new)
                if not comparable:
                    outcome = NOT_COMPARABLE
                else:
                    outcome = AGREE if lc == sc else DIFFER
            counts[outcome] += 1
            rows.append({"quantity": quantity, "subject": subject_key,
                         "legacy": old, "staged": new, "outcome": outcome,
                         "reason": v.reason if v is not None else None,
                         "staves_touched": _staves_touched(sub, legacy),
                         "basis": _basis_summary(log, v)})

    # ── the other direction ─────────────────────────────────────────────────
    # ⚠️ A STAGED VERDICT WITH NO LEGACY COUNTERPART WAS INVISIBLE, AND THIS
    # COMMENT USED TO BE THE WHOLE OF IT -- an unfinished sentence directly
    # above `return`. The loop above iterates `legacy.items()`, so a quantity
    # the extractor does not carry produced NO ROW AT ALL: not an agreement,
    # not a divergence, not a `legacy_only`, nothing. `LEGACY_ONLY` covers only
    # the opposite direction. Six of the fifteen wired decisions were in that
    # state -- `staff_group`, `group_symbol`, `part_partition`, `glyph_owner`,
    # `tuplet_ratio`, `duration` -- so a reader could total the table, find it
    # coherent, and never learn that 40% of the decisions were not in it.
    #
    # ⚠️ SUMMARISED PER QUANTITY RATHER THAN EMITTED AS ROWS, deliberately.
    # `duration` alone decides 113 subjects on ONE page and `glyph_owner` 60;
    # as rows they would swamp a table whose purpose is to be READ, and rank
    # above every real disagreement while comparing against nothing. A count
    # that says "113 duration verdicts have no legacy counterpart" is the
    # honest form of the same fact.
    staged_only: Dict[str, Dict[str, Any]] = {}
    for v in log.all_verdicts():
        if v.subject.to_key() in legacy.get(v.quantity, {}):
            continue
        e = staged_only.setdefault(v.quantity, {"decided": 0, "abstained": 0,
                                                "narrowed": 0, "kinds": {}})
        if v.outcome is Outcome.ABSTAINED:
            e["abstained"] += 1
        elif v.outcome is Outcome.NARROWED:
            e["narrowed"] += 1
        else:
            e["decided"] += 1
        k = v.subject.kind.value
        e["kinds"][k] = e["kinds"].get(k, 0) + 1
    counts[STAGED_ONLY] = sum(
        e["decided"] + e["abstained"] + e["narrowed"]
        for e in staged_only.values())

    # ── the ranking Step 2 actually asks for ────────────────────────────────
    # "a divergence list ranked by how many staves each disagreement touches,
    # each traceable to the decision that caused it". Rank the rows where the
    # two paths genuinely say different things -- an abstention is a separate
    # column on purpose (see the docstring) and does not belong in a list of
    # disagreements.
    def _is_disagreement(r: Dict[str, Any]) -> bool:
        if r["outcome"] in (DIFFER, NOT_COMPARABLE):
            return True
        if r["outcome"] == NEW_NARROWING:
            st = r.get("staged") or {}
            return not st.get("legacy_in_candidates", False)
        return False

    ranked = sorted((r for r in rows if _is_disagreement(r)),
                    key=lambda r: (-r["staves_touched"], r["quantity"],
                                   r["subject"]))

    return {"counts": counts, "rows": rows, "ranked": ranked,
            "staged_only": staged_only,
            "coverage": _coverage(log, legacy)}
