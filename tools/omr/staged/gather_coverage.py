"""What the GATHER stage collects, what it could collect, and what has no
vocabulary at all.

⚠️ THIS FILE EXISTS BECAUSE THE TWO LISTS IT PRINTS CANNOT BE WRITTEN BY HAND.
Every hand-written inventory in this repo has gone stale -- the handoff that
asked for this one opens by correcting two false claims in its own
predecessor, and CLAUDE.md records a fixed defect that stayed open in prose
for two days. So the lists are DERIVED: from the AST of `gather.py`, from
`record.Q`, from the adjudicator registry's own `wants=`, and from the legacy
event dicts `voicing.py` builds and `export.py` reads.

⚠️ THE QUESTION THAT WORKS IS NOT "IS THERE A Q FOR THIS."

`export_coverage.py` records why: auditing the DETECTOR'S CLASS SPACE for
classes nothing mentions calls accidentals *consumed*, because they are --
into `pitch`. The same trap is here. `Q.GLYPH_BOX` carries every detection
including its x, so "is x gathered" is YES and the answer is useless. What
the chord finding actually showed is that a SIGNAL CAN BE PRESENT IN A ROW
AND ABSENT FROM THE VOCABULARY -- no consumer can ask for it, no decision can
declare it in `wants=`, and no abstention can be recorded when it is missing.

So the comparison is against the LEGACY EVENT VOCABULARY: the keys the
existing pipeline puts on an event and carries to the exporter. Those are the
quantities the project has already proved a reader needs, measured at the one
place that has to have them all. A key with no Q is a quantity the staged
record cannot express.

Four populations, and they are different faults with different fixes:

  1. GATHERED          -- a gatherer emits it. The stage works.
  2. VERDICT_ELSEWHERE -- declared, not gathered, and OWNED by `adjudicate`.
                          Correct: a verdict is not a measurement.
  3. DECLARED_UNGATHERED -- declared as a MEASUREMENT and no gatherer emits
                          it. The vocabulary exists and nothing fills it.
  4. NO_VOCABULARY     -- the legacy pipeline carries it and `record.Q` has
                          no name for it. This is the chord class.

`LEGACY_TO_Q` is a MAPPING, not a suppression list, and `unaccounted()` fails
on any legacy key in neither it nor `NO_VOCABULARY` -- so a new event key is a
loud failure rather than a silent omission, the same contract
`class_aliases.unaccounted()` holds.
"""

from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from ..class_aliases import canonical, vocabulary
from . import check_helpers as _check_helpers

_HERE = Path(__file__).resolve().parent
_OMR = _HERE.parent

# ─────────────────────────────────────────────────────────────────────────────
# 1. What gather.py emits -- from its AST, never from a list
# ─────────────────────────────────────────────────────────────────────────────


_q_name = _check_helpers.q_name
_attr_tail = _check_helpers.attr_tail


def _kwarg(call: ast.Call, name: str) -> Optional[ast.AST]:
    for kw in call.keywords:
        if kw.arg == name:
            return kw.value
    return None


def gathered(source: Optional[str] = None) -> Dict[str, Dict[str, Any]]:
    """Every quantity `gather.py` observes or abstains on.

    ⚠️ OBSERVE AND ABSTAIN ARE RECORDED APART. A quantity a gatherer can only
    ever abstain on is DECLARED, not collected -- `_stub_cv_lines` emits
    `NOT_IMPLEMENTED` for `Q.STEM` and `Q.BEAM_STROKE` on a machine with no
    `line_detection`, and counting that as coverage would report a stub as a
    reader. The distinction is exactly `record`'s READ vs DECLINED.
    """
    if source is not None:
        trees = [ast.parse(source)]
    else:
        # `gather.py` AND the page-wide readers it calls (`from . import page_arcs`, `page_strokes`, `page_heads`, ...): each files its own
        # rows from its own module, and an AST of `gather.py` alone reported every one of them "declared, never gathered" (2026-11-10: 12 of
        # the 25 open findings, the newest `Q.PAGE_ARC`). Derived from gather.py's own imports -- no list.
        gsrc = (_HERE / "gather.py").read_text()
        trees = [ast.parse(gsrc)]
        seen: Set[str] = set()
        # ROADMAP 2.751: and the readers THOSE import (`sign_before_note_ink` calls `sign_at_notes_height`, which files its own rows).
        for tree in trees:                                  # grows as it goes: every module reached is read once
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.level == 1 and not node.module:
                    for a in node.names:
                        f = _HERE / (a.name + ".py")
                        if a.name not in seen and a.name != "gather" and f.exists():
                            seen.add(a.name)
                            trees.append(ast.parse(f.read_text()))

    out: Dict[str, Dict[str, Any]] = {}

    class Walker(ast.NodeVisitor):
        """⚠️ RESOLVES LOOP-BOUND QUANTITIES, because two of them are real.

        `gather_cv_lines` writes `for quantity, kind in ((Q.STEM, "stems"),
        (Q.BEAM_STROKE, "beams")): log.observe(sub, quantity, ...)`. A visitor
        that only reads `Q.X` literals at the call site reports `Q.STEM` as
        never observed -- and `adjudicate_duration` declares it in `wants=`,
        so the tool would invent a missing-evidence finding against a reader
        that works. The first run of this module did exactly that.
        """

        def __init__(self) -> None:
            self.func: List[str] = []
            self.bound: List[Dict[str, List[str]]] = [{}]

        def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
            self.func.append(node.name)
            self.bound.append(dict(self.bound[-1]))
            self.generic_visit(node)
            self.bound.pop()
            self.func.pop()

        def visit_For(self, node: ast.For) -> None:
            # Bind each loop target that receives a Q literal from the
            # iterable, positionally where the iterable is a tuple of tuples.
            frame = dict(self.bound[-1])
            targets = (node.target.elts
                       if isinstance(node.target, ast.Tuple) else [node.target])
            rows = (node.iter.elts
                    if isinstance(node.iter, (ast.Tuple, ast.List)) else [])
            for pos, tgt in enumerate(targets):
                if not isinstance(tgt, ast.Name):
                    continue
                found: List[str] = []
                for row in rows:
                    cells = (row.elts if isinstance(row, (ast.Tuple, ast.List))
                             else [row])
                    if pos < len(cells):
                        q = _q_name(cells[pos])
                        if q and q not in found:
                            found.append(q)
                if found:
                    frame[tgt.id] = found
            self.bound.append(frame)
            self.generic_visit(node)
            self.bound.pop()

        def _quantities(self, node: ast.Call) -> List[str]:
            """Every quantity this call could be emitting."""
            candidates = list(node.args[:3])
            kw = _kwarg(node, "quantity")
            if kw is not None:
                candidates.append(kw)
            out: List[str] = []
            for arg in candidates:
                q = _q_name(arg)
                if q:
                    out.append(q)
                elif isinstance(arg, ast.Name):
                    out.extend(self.bound[-1].get(arg.id, []))
            return out

        def visit_Call(self, node: ast.Call) -> None:
            fn = node.func
            verb = fn.attr if isinstance(fn, ast.Attribute) else None
            if verb in ("observe", "abstain"):
                where = self.func[-1] if self.func else "<module>"
                bucket = ("observed_by" if verb == "observe"
                          else "abstained_by")
                reader = _attr_tail(_kwarg(node, "reader") or ast.Pass())
                reason = _attr_tail(_kwarg(node, "reason") or ast.Pass())
                for quantity in self._quantities(node):
                    rec = out.setdefault(quantity, {
                        "observed_by": [], "abstained_by": [],
                        "readers": [], "reasons": [],
                    })
                    if where not in rec[bucket]:
                        rec[bucket].append(where)
                    if reader and reader not in rec["readers"]:
                        rec["readers"].append(reader)
                    if reason and reason not in rec["reasons"]:
                        rec["reasons"].append(reason)
            self.generic_visit(node)

    for tree in trees:
        Walker().visit(tree)

    return out


# ─────────────────────────────────────────────────────────────────────────────
# 2. What is declared, and who owns it
# ─────────────────────────────────────────────────────────────────────────────


def declared() -> Tuple[str, ...]:
    from .record import Q
    return tuple(sorted(n for n in vars(Q)
                        if n.isupper() and not n.startswith("_")))


def verdict_quantities() -> Set[str]:
    """Quantities `adjudicate` owns. Read from the REGISTRY, not a list."""
    from . import adjudicate as A
    from . import adjudicators  # noqa: F401 -- THIS is what fills REGISTRY
    from .record import Q
    by_value = {getattr(Q, n): n for n in declared()}
    return {by_value[q] for q in A.REGISTRY if q in by_value}


def consequence_quantities() -> Set[str]:
    """Quantities the EVALUATE stage produces. Also read, not typed."""
    from . import consequences as C
    from .record import Q
    by_value = {getattr(Q, n): n for n in declared()}
    found: Set[str] = set()
    for name in ("REGISTRY", "CONSEQUENCES", "ORDER"):
        reg = getattr(C, name, None)
        if isinstance(reg, dict):
            found |= {by_value[q] for q in reg if q in by_value}
    src = (_HERE / "consequences.py").read_text()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.keyword) and node.arg in ("quantity",
                                                          "produces"):
            q = _q_name(node.value)
            if q:
                found.add(q)
    return found


def wanted() -> Dict[str, List[str]]:
    """quantity -> the decisions that declare it in `wants=`.

    ⚠️ A `wants` entry naming a quantity nothing gathers is the sharpest
    signal this module produces: a decision has DECLARED the evidence it
    needs and no reader supplies it, so the decision can only ever abstain
    for lack of input while looking wired.
    """
    from . import adjudicate as A
    from . import adjudicators  # noqa: F401 -- REGISTRY is empty without it
    from .record import Q
    by_value = {getattr(Q, n): n for n in declared()}
    out: Dict[str, List[str]] = {}
    for quantity, spec in A.REGISTRY.items():
        owner = by_value.get(quantity, quantity)
        for w in spec.wants:
            out.setdefault(by_value.get(w, w), []).append(owner)
    return {k: sorted(v) for k, v in sorted(out.items())}


# ─────────────────────────────────────────────────────────────────────────────
# 3. The legacy event vocabulary -- what a reader has already been proved
#    to need, taken from the code that needs it
# ─────────────────────────────────────────────────────────────────────────────


def legacy_event_keys() -> Dict[str, List[str]]:
    """Keys the legacy pipeline puts on an event or reads back off one.

    Two sources, both AST:

      * `voicing.py` -- the dict literals that BUILD an event, plus every
        `.get("...")` it makes against a notehead. This is the producer.
      * `export.py` -- every `.get("...")`/`["..."]` against an event or a
        notehead. This is the consumer at the far end, and the one place
        every quantity has to be present at once.
    """
    out: Dict[str, List[str]] = {}

    def note(key: str, where: str) -> None:
        if key.startswith("_"):
            return
        rec = out.setdefault(key, [])
        if where not in rec:
            rec.append(where)

    voicing = ast.parse((_OMR / "voicing.py").read_text())
    for node in ast.walk(voicing):
        if isinstance(node, ast.Dict):
            for k in node.keys:
                if isinstance(k, ast.Constant) and isinstance(k.value, str):
                    note(k.value, "voicing:event")
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "get" and node.args
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)):
            note(node.args[0].value, "voicing:read")
        if (isinstance(node, ast.Subscript)
                and isinstance(node.slice, ast.Constant)
                and isinstance(node.slice.value, str)):
            note(node.slice.value, "voicing:read")

    # The exporter reads far more than events (page dicts, staff dicts), so
    # only keys the producer also knows are taken from it -- otherwise this
    # becomes an inventory of export.py rather than of the event.
    known = set(out)
    export = ast.parse((_OMR / "export.py").read_text())
    for node in ast.walk(export):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "get" and node.args
                and isinstance(node.args[0], ast.Constant)
                and node.args[0].value in known):
            note(node.args[0].value, "export:read")
    return {k: sorted(v) for k, v in sorted(out.items())}


#: A legacy event key -> the `record.Q` name that already expresses it.
#:
#: ⚠️ A MAPPING, NOT A SUPPRESSION LIST. Being mapped means the staged record
#: CAN carry the quantity, never that a gatherer does -- `gathered()` is what
#: answers that. Several entries map to a VERDICT on purpose: `duration_type`
#: is `Q.DURATION`'s output and belongs to `adjudicate`, not to a reader.
LEGACY_TO_Q: Dict[str, str] = {
    "duration_beats": "DURATION",
    "duration_type": "DURATION",
    "dots": "AUG_DOT",
    "rest": "GLYPH_BOX",
    "noteheads": "NOTEHEAD_CLASS",
    "pitch": "PITCH",
    "clef": "CLEF",
    "key_signature": "KEY_SIGNATURE",
    "time_signature": "METER",
    "time": "METER",
    "beam_states": "BEAM_STROKE",
    "slur_states": "ARC_OWNER",
    "wedge_states": "WEDGE_ANCHOR",
    "articulations": "ARTICULATION_OWNER",
    # ⚠️ THE VERDICT, NOT THE MARK, exactly as `articulations` maps to the
    # OWNER above: the legacy event key means "this event carries a pause",
    # which is a decision about what the ink hangs over and not the ink
    # itself. `Q.FERMATA_MARK` is the reading. CLOSED 2026-09-10; it was in
    # `NO_VOCABULARY`.
    "fermata": "FERMATA_OWNER",
    # ⚠️ CLOSED 2026-09-10. `Q.STEM_DIRECTION` decides which way a notehead's
    # stem points -- `Q.STEM` carries the BOX and says nothing about the
    # direction, which is why `q_covering` is deliberately not a substring
    # test. It is the discriminator the divisi guard runs on, and that guard
    # reported `not_implemented` until this landed.
    "stem_direction": "STEM_DIRECTION",
    # ROADMAP 2.300: the canonical `Q.HEAD_STEM` id (`export._stem_facts_of`), read by `voicing._second_group` (flag `OMR_ONE_CHORD_ONE_EVENT`,
    # default ON since 2026-11-11) to join the two heads of a second that stand on ONE stem; the exporter already carried it for the divisi settle.
    "stem_id": "HEAD_STEM",
    # ⚠️ THE VERDICT, and `voice_index` is a position inside its value. The
    # split CALLS `voicing.split_events_into_voices` rather than restating it,
    # so the two paths cannot disagree about a file's `<backup>` arithmetic.
    "voices": "VOICES",
    "voice_index": "VOICES",
    # ⚠️ THE VERDICT, and ⚠️ CLOSING IT CLOSES NO DETECTION GAP.
    # `export_coverage.KNOWN_GAPS` records the eleven-work truth's only
    # ornaments as twelve `<tremolo>` against a detector producing ZERO
    # tremolo detections over 34,115 -- so the record can now NAME this family
    # and the page still supplies none of it.
    "ornaments": "ORNAMENT_OWNER",
    # ⚠️ CLOSED 2026-09-29 (ROADMAP 3.2b), AND WHAT CLOSED IS THE LINK, NOT
    # THE CHAIN. `Q.TIE_PAIR` names the two heads one tie arc joins -- the
    # `tied_to_next` head and the `tied_from_prev` head -- and EXPORT writes
    # both flags from it and from nothing else. A chain is the union of its
    # links and is still counted by the exporter over a part
    # (`tie_chains_marked`). ⚠️ NOT reached: a link across a SYSTEM BREAK
    # (the chain FINDINGS measured 2 of 632 on Breitkopf) -- the decision
    # abstains `runs_off_the_system` / `enters_from_previous_system` there and
    # the file writes no tie. Was in `NO_VOCABULARY` with an argued negative
    # (`benchmarks/omr-staged-tie-chain-2026-09/FINDINGS.md` §3); its
    # objection -- a second pairing that can disagree with the exporter's --
    # is met by the exporter READING this one instead of pairing its own.
    "tied_to_next": "TIE_PAIR",
    "tied_from_prev": "TIE_PAIR",
    "direction_texts": "DIRECTION",
    "detections": "GLYPH_BOX",
    "bbox_page_px": "GLYPH_BOX",
    "systems": "SYSTEM_MEMBERSHIP",
    "confidence": "GLYPH_CONF",
    "class": "GLYPH_BOX",
    "category": "GLYPH_BOX",
    "smufl_name": "GLYPH_BOX",
    "staff_index": "STAFF_ORDINAL",
    "measure_index": "MEASURE_PARTITION",
    "measures": "MEASURE_PARTITION",
    "staves": "SYSTEM_STAFF_COUNT",
    "x_canonical": "GLYPH_BOX",
    "y_canonical": "GLYPH_BOX",
    "width_canonical": "GLYPH_BOX",
    "height_canonical": "GLYPH_BOX",
    "bbox": "GLYPH_BOX",
    "pages": "STAFF_LINES",
    # ⚠️ CLOSED 2026-09-09 BY PARALLEL WORK, and this tool's first version
    # reported them open for a day. `Q.EVENT` ("which glyphs of a bar sound
    # TOGETHER -- one event, N noteheads") is the chord quantity; its own
    # docstring settles `x_position` too, declaring the x POSITION a
    # measurement that `GLYPH_BOX` already carries and the SIMULTANEITY the
    # interpretation. Kept here rather than deleted so the closure is legible.
    "events": "EVENT",
    "n_events": "EVENT",
    "kind": "EVENT",
    "x_position": "GLYPH_BOX",
}

#: Legacy event keys with NO `record.Q` name, each with what it is and why its
#: absence is a hole rather than a naming preference.
#:
#: ⚠️ EVERY ENTRY HERE IS A FINDING, NOT A SUPPRESSION. An entry leaves this
#: table the day a `Q` is declared for it -- `unaccounted()` fails on a key in
#: neither table, and `test_gather_coverage.py` fails on an entry that has
#: since grown a `Q`, the same contract `export_coverage.KNOWN_GAPS` holds.
NO_VOCABULARY: Dict[str, str] = {
}


def q_covering(key: str) -> Optional[str]:
    """The declared `Q` that would name this legacy key, or None.

    ⚠️ THIS EXISTS BECAUSE THE OBVIOUS VERSION HAS A BUG AND THE BUG BIT.
    The first cut compared lowercased names for exact equality, so the legacy
    key `events` never matched `Q.EVENT` -- a singular/plural mismatch -- and
    `test_no_vocabulary_entries_still_have_no_vocabulary` waved through a
    finding that had been CLOSED on main. The stale claim reached a PR body,
    CLAUDE.md and a findings file before a different test caught it.

    ⚠️ It is deliberately NOT a substring test. `stem_direction` would match
    `Q.STEM` under one, and they are different quantities: `Q.STEM` carries a
    stem's BOX and says nothing about which way it points.
    """
    from .record import Q
    names = {n for n in vars(Q) if n.isupper() and not n.startswith("_")}
    probe = key.lower().strip("_")
    for variant in (probe, probe.rstrip("s"), probe + "s"):
        for n in names:
            if n.lower() == variant:
                return n
    return None


def unaccounted() -> Dict[str, List[str]]:
    """Legacy event keys in NEITHER table.

    ⚠️ THIS IS THE ANTI-DRIFT CONTRACT. A key added to an event and to
    neither table fails the suite, so widening the legacy vocabulary cannot
    silently widen the staged record's blind spot.
    """
    keys = legacy_event_keys()
    return {k: v for k, v in keys.items()
            if k not in LEGACY_TO_Q and k not in NO_VOCABULARY}


# ─────────────────────────────────────────────────────────────────────────────
# 3b. Is the ink there under a DIFFERENT name?
# ─────────────────────────────────────────────────────────────────────────────

#: An ungathered measurement -> the detector class names whose ink it is.
#:
#: ⚠️ THIS IS THE "WRONG PLACE" AXIS AND IT IS THE SUBTLER OF THE TWO.
#: `gather_detections` emits EVERY detection as `Q.GLYPH_BOX`, so this ink is
#: already in the log -- it is not missing, it is unnameable. A decision
#: declaring `wants=(Q.ARC_BOX,)` resolves to nothing while the arcs sit in
#: the same log under a generic name, and `Evidence` refuses a quantity the
#: decision did not declare, so the stub CANNOT reach them. That is a
#: different repair from `fermata`, which no row carries at all.
#: ⚠️ `WEDGE_BOX` and `DYNAMIC_LETTER` share the `dynamic` prefix and are NOT
#: the same family -- a hairpin is drawn BETWEEN its notes and a letter stands
#: under one, which is why `_wedge_anchors` exists apart from
#: `measure_dynamics`. The exclusion keeps them separable in this report.
INK_CLASS_PREFIXES: Dict[str, Tuple[str, ...]] = {
    "ARC_BOX": ("tie", "slur"),
    "ARTICULATION_MARK": ("artic",),
    "WEDGE_BOX": ("dynamiccrescendohairpin", "dynamicdiminuendohairpin"),
    "DYNAMIC_LETTER": ("dynamic",),
}

#: Classes a prefix would sweep up that belong to another quantity.
INK_CLASS_EXCLUDE: Dict[str, Tuple[str, ...]] = {
    "DYNAMIC_LETTER": ("dynamiccrescendohairpin", "dynamicdiminuendohairpin"),
}


def _detector_classes() -> Tuple[str, ...]:
    """The class space the DETECTOR EMITS: the shipped 208, canonicalized.

    ⚠️ THE SHIPPED VOCABULARY, NOT `deepscores_classes.py`. Until 2026-09-21
    this read `DEEPSCORES_V2_CLASSES` under a docstring calling it "the
    208-class space". That constant is a **146-name snapshot of an older
    DeepScoresV2 release**, and it is the TRAINING dataset's list, which is a
    different thing from what the shipped checkpoint emits. The two disagree on
    LENGTH (146 vs 208) and on SPELLING (`cClefAlto` against `clefCAlto`), so
    the audit ran against 15 names that cannot fire while never checking 26
    that can -- among them EVERY CLEF THE PIPELINE READS. The snapshot spells
    those `gClef`/`fClef`/`cClefAlto`, which `_family` splits at the first
    camel hump into invented families `g`, `f`, `c` and `unpitched`, leaving
    the real `clef` family holding only the octave markers `clef8`/`clef15`.

    ⚠️ CANONICALIZED, BECAUSE A COVERAGE TOOL MUST AUDIT WHAT A CONSUMER CAN
    SEE. `yolo_detector` applies `class_aliases.canonicalize_names` at the one
    place the model's own `names` are read, so the coarse block's
    `dynamicLetterF` never reaches GATHER under that name -- it arrives as
    `dynamicF`. Auditing the RAW 208 would report six `dynamicLetter*` classes
    as live detector classes for `Q.DYNAMIC_LETTER` when by construction not
    one of them can ever arrive: a NEW false report in place of the old one.
    That is why the delta here is 157 names and not 168.

    ⚠️ IMPORTED, NOT RE-READ. `class_aliases` is the one place the vocabulary
    and the alias table live, and it is stdlib-only (`json`, `pathlib`): it
    pulls no cv2, no torch, no ultralytics, so this module still runs wherever
    `record.py` runs and needs no weights file. The AST dance this function
    used to perform existed to dodge the VISION STACK, and importing
    `class_aliases` does not reach it -- `deepscoresv2_208_classes.json` is
    committed precisely so tests need no checkpoint.

    Id order is preserved and exact duplicates collapse, so the report is
    stable and a family's classes read in the order the head declares them.
    """
    return tuple(dict.fromkeys(canonical(n) for n in vocabulary()))


def ink_present_elsewhere() -> Dict[str, Dict[str, Any]]:
    """For each ungathered measurement, whether its ink reaches the log anyway.

    A hit means the detector has classes for it, so `gather_detections` files
    the ink under `Q.GLYPH_BOX` and the quantity is a NAMING gap. A miss means
    nothing reads it and the quantity is a READING gap. The two need different
    work and the report keeps them apart.
    """
    known = {c.lower() for c in _detector_classes()}
    out: Dict[str, Dict[str, Any]] = {}
    for quantity, prefixes in sorted(INK_CLASS_PREFIXES.items()):
        skip = tuple(x.lower() for x in INK_CLASS_EXCLUDE.get(quantity, ()))
        hits = sorted({c for c in known
                       if any(c.startswith(p.lower()) for p in prefixes)
                       and not c.startswith(skip or ("\0",))})
        out[quantity] = {
            "detector_classes": hits,
            "verdict": ("filed under Q.GLYPH_BOX -- a NAMING gap"
                        if hits else "no detector class -- a READING gap"),
        }
    return out


def stub_starvation() -> Dict[str, Dict[str, Any]]:
    """Declared stubs, and which of their declared inputs nobody gathers.

    ⚠️ THE POINT: a stub whose input is also ungathered is not one repair, it
    is two, and the record says so only if you ask. Writing the adjudicator
    would leave it abstaining for lack of evidence -- which is honest, and
    still not a working stage.
    """
    from . import adjudicate as A
    from . import adjudicators  # noqa: F401
    from .record import Q
    by_value = {getattr(Q, n): n for n in declared()}
    got = gathered()
    observed = {q for q, r in got.items() if r["observed_by"]}
    owned = {by_value.get(q, q) for q in A.REGISTRY}

    out: Dict[str, Dict[str, Any]] = {}
    for quantity, spec in A.REGISTRY.items():
        if not spec.stub:
            continue
        wants = [by_value.get(w, w) for w in spec.wants]
        out[by_value.get(quantity, quantity)] = {
            "wants": wants,
            "ungathered_inputs": [w for w in wants
                                  if w not in observed and w not in owned],
        }
    return dict(sorted(out.items()))


# ─────────────────────────────────────────────────────────────────────────────
# 3c. What the PAGE offers -- the class space, against the vocabulary
# ─────────────────────────────────────────────────────────────────────────────

#: Detector class family -> the `record.Q` that names its ink, or None.
#:
#: ⚠️ THE THIRD SOURCE FOR "COULD BE GATHERED", AND THE ONLY ONE THAT DOES NOT
#: DEPEND ON THE LEGACY PIPELINE. `legacy_event_keys()` finds what the current
#: reader carries; this finds what the DETECTOR ALREADY FIRES ON that no
#: quantity names -- including families the legacy pipeline drops too, so they
#: appear in neither the event dict nor the export.
#:
#: ⚠️ `export_coverage.py` warns that auditing the class space for "classes
#: nothing consumes" calls accidentals CONSUMED, because they are -- into
#: pitch. That warning is about a different question and is respected here:
#: this asks whether a family has its OWN NAME in the record, not whether
#: anything eventually uses it. `Q.GLYPH_BOX` carries every one of them, so a
#: `None` is never "the ink is lost" -- it is "no consumer can ask for it and
#: no abstention can be recorded about it", which is the chord fault exactly.
#:
#: ⚠️ FOUR ENTRIES LEFT THIS TABLE ON 2026-09-21 AND MUST NOT COME BACK:
#: `c`, `f`, `g` and `unpitched`. They were families only the 146-name
#: snapshot could produce -- it spells the clefs `cClefAlto`, `fClef`,
#: `gClef`, `unpitchedPercussionClef1`, and `_family` splits at the first
#: camel hump. Three of them mapped to `CLEF_GLYPH`, so the table LOOKED
#: like it named the clefs while the real `clef` family held only the
#: octave markers `clef8`/`clef15`. The shipped detector spells them
#: `clefC*`/`clefF`/`clefG`/`clefUnpitchedPercussion`, all family `clef`.
FAMILY_TO_Q: Dict[str, Optional[str]] = {
    # ⚠️ NO LONGER `None` — ROADMAP 2.7, 2026-09-23. This was the LARGEST
    # entry in `FAMILY_Q_IS_ELSEWHERE`: 1,531 in-bar accidental glyphs on the
    # Litolff whole movement filed as anonymous `Q.GLYPH_BOX` rows, reaching
    # no quantity, so no adjudicator could be written about them and no
    # abstention could be recorded. `gather_accidental_positions` now files
    # the glyph's own staff position on the notehead's grid.
    "accidental": "ACCIDENTAL_STAFF_POSITION",
    "arpeggiato": None,
    "artic": "ARTICULATION_MARK",
    # ⚠️ THE COARSE SPELLING OF `artic`, AND IT IS GATHERED -- BUT NOT ALL OF
    # IT LANDS HERE ANY MORE. `_family` splits at the first camel hump, so
    # `articulationStaccato` lands in THIS family while `articStaccatoAbove`
    # lands in `artic`; before ROADMAP 2.12c both shared the `_ARTIC_PREFIX`
    # route to `Q.ARTICULATION_MARK` with `side=_artic_side(name)`. Now
    # `gather_glyph_families` EXCLUDES every staccato spelling from that
    # route -- `gather_rhythm_marks` files them into `Q.AUG_DOT` instead,
    # tagged `detail.detector_role`, because a staccato and an augmentation
    # dot are one shape and the role is a geometry question, not a class
    # one. The non-staccato coarse names (`articulationAccent`,
    # `articulationTenuto`) are unaffected and still state no side, which
    # that reader returns None for rather than guessing. Checked at the
    # emit site, not inferred from the prefix table.
    "articulation": "ARTICULATION_MARK",
    # ⚠️ ROADMAP 2.12c WIDENED THIS FAMILY'S GATHER SITE, NOT JUST ITS
    # DETECTOR CLASS: `gather_rhythm_marks` now files every `articStaccato*`
    # box here too (`detail.detector_role` says which class it came from),
    # so `augmentation`'s population is no longer `augmentationDot` alone.
    "augmentation": "AUG_DOT",
    "beam": "BEAM_STROKE",
    "brace": None,               # the GLYPH; `Q.GROUP_SYMBOL` is the verdict
    "caesura": None,
    "clef": "CLEF_GLYPH",
    "coda": None,
    "dynamic": "DYNAMIC_LETTER",
    "fermata": "FERMATA_MARK",   # ⚠️ CLOSED 2026-09-10; was None
    "fingering": "TUPLET_MARKER",  # ⚠️ `fingering3` IS a triplet digit here
    "flag": "FLAG",
    "grace": None,
    "key": "KEYSIG_MARKER",
    "keyboard": None,            # keyboardPedal*
    "ledger": "GLYPH_LADDER",
    "notehead": "NOTEHEAD_CLASS",
    # ⚠️ COARSE, AND DELIBERATELY UNROUTED: states no ROLE. The coarse
    # vocabulary has ONE numeral class for time signatures, tuplet digits,
    # fingerings and measure numbers alike (`class_aliases.
    # COARSER_THAN_CANONICAL["numeral"]`), and CLAUDE.md records what a
    # spurious `timeSig4` costs: five fired on barline fragments and
    # shipped a 2/4 page as common time. Naming it would have to invent
    # the role. `gather.py` routes none of these.
    "numeral": None,
    "ornament": "ORNAMENT_MARK",  # ⚠️ CLOSED 2026-09-10; was None
    "ottava": None,
    "repeat": None,
    "rest": "REST",              # ⚠️ CLOSED on main 2026-09-09; was None
    "segno": None,
    "slur": "ARC_BOX",
    "staff": "STAFF_LINES",
    "stem": "STEM",
    "strings": None,             # stringsDownBow / stringsUpBow
    "tie": "ARC_BOX",
    "time": "METER_GLYPH",
    # ⚠️ THE SAME QUANTITY AS `ornament`, because `_ORNAMENT_KINDS` is one
    # table: `tremolo1`-`5` are ornaments whose class names do not begin
    # `ornament`, which is exactly why the gather asks that table rather than
    # matching a prefix.
    "tremolo": "ORNAMENT_MARK",
    # ⚠️ COARSE, AND DELIBERATELY UNROUTED: states no NUMBER.
    # `_TUPLET_CLASSES` is an explicit list (`gather.py:690`) and bare
    # `tuple` is not in it, because renaming it to `tuplet3` would assert
    # a triplet the page never claimed -- `class_aliases.
    # COARSER_THAN_CANONICAL["tuple"]` states exactly that. Its sibling
    # `tupleBracket` is not here because `class_aliases` renames it to
    # `tupletBracket` at the detector, so it lands in `tuplet`.
    "tuple": None,
    "tuplet": "TUPLET_MARKER",
}


#: A family whose `None` is DELIBERATE even though a `Q` of that name exists,
#: with the reason. ⚠️ An inventory, not a suppression: the guard in
#: `test_staged_gather_coverage.py` fails on any other None-with-a-Q, so a
#: family that quietly grows a gather quantity is a loud failure.
#:
#: ⚠️⚠️ THIS TABLE IS EMPTY AS OF 2026-09-23 (ROADMAP 2.7) AND THAT IS A
#: RESULT, NOT A CLEANUP. Its one entry was `accidental`, and it stood for a
#: year of the tree's own most-repeated fault: the printed in-bar accidental
#: was detected 1,531 times on one movement, filed only as an anonymous
#: `Q.GLYPH_BOX`, and read by nothing. `gather_accidental_positions` closed
#: it. An EMPTY dict here means every detector family with a `Q` of its own
#: name now files under it — the state this table exists to make visible, and
#: the guard in `test_staged_gather_coverage.py` still fails on any new
#: None-with-a-Q, so the next such family is loud rather than silent.
FAMILY_Q_IS_ELSEWHERE: Dict[str, str] = {}


def _family(class_name: str) -> str:
    import re
    m = re.match(r"[a-z]+", class_name)
    return m.group(0) if m else class_name


def class_space_coverage() -> Dict[str, Any]:
    """Every detector family, and whether a quantity names it.

    ⚠️ Fails loudly on a family in neither the map nor the class space, so a
    wider class space is a broken build rather than a silent blind spot --
    the contract `class_aliases.unaccounted()` holds for the same reason.
    """
    classes = _detector_classes()
    fams: Dict[str, List[str]] = {}
    for c in classes:
        fams.setdefault(_family(c), []).append(c)

    got = gathered()
    observed = {q for q, r in got.items() if r["observed_by"]}

    named, unnamed, declared_only = {}, {}, {}
    for fam in sorted(fams):
        quantity = FAMILY_TO_Q.get(fam, "__UNMAPPED__")
        row = {"classes": len(fams[fam]), "quantity": quantity}
        if quantity == "__UNMAPPED__":
            unnamed[fam] = {**row, "state": "UNMAPPED -- add it to FAMILY_TO_Q"}
        elif quantity is None:
            unnamed[fam] = {**row, "state": "no quantity names this family"}
        elif quantity in observed:
            named[fam] = {**row, "state": "gathered"}
        else:
            declared_only[fam] = {**row, "state": "quantity declared, ungathered"}

    return {
        "families": len(fams),
        "classes": len(classes),
        "gathered": named,
        "declared_ungathered": declared_only,
        "no_quantity": unnamed,
        "unmapped": sorted(f for f in fams if f not in FAMILY_TO_Q),
    }


# ─────────────────────────────────────────────────────────────────────────────
# 4. The report
# ─────────────────────────────────────────────────────────────────────────────


def out_of_pipeline_quantities() -> Set[str]:
    """Quantities a DECLARED out-of-pipeline producer files, in THIS module's
    own vocabulary -- the attribute NAME (`"HUMAN_BOX_VERDICT"`), not the `Q`
    string VALUE `producers.all_filed()` returns.

    ⚠️ ROADMAP 0.5 / 3.4b-check. Before this, a quantity only `review/human_
    evidence.py` files (`Q.HUMAN_BOX_VERDICT`, `Q.HUMAN_VERDICT_STANCE`)
    landed in `declared_ungathered` with no explanation at all -- unlike
    `verdict_elsewhere`/`consequence_elsewhere`, this file has no `KNOWN_GAPS`
    apparatus, so the two just silently inflated the open count forever. A
    human producer is a real answer to "who files this", the same as a
    verdict or a consequence rule is, and belongs beside them rather than in
    the pile of things nothing produces.
    """
    from . import producers as OOP
    from .record import Q
    by_value = {getattr(Q, n): n for n in declared()}
    return {by_value[q] for q in OOP.all_filed() if q in by_value}


def report() -> Dict[str, Any]:
    got = gathered()
    decl = set(declared())
    verdicts = verdict_quantities()
    consequences = consequence_quantities()
    out_of_pipeline = out_of_pipeline_quantities()
    wants = wanted()

    observed = {q for q, r in got.items() if r["observed_by"]}
    abstain_only = {q for q, r in got.items()
                    if not r["observed_by"] and r["abstained_by"]}
    declared_only = {q for q in got if not got[q]["observed_by"]
                     and not got[q]["abstained_by"]}

    ungathered = decl - set(got)
    measurement_gap = sorted(ungathered - verdicts - consequences
                             - out_of_pipeline)
    verdict_elsewhere = sorted(ungathered & verdicts)
    consequence_elsewhere = sorted((ungathered & consequences) - verdicts)
    # ⚠️ NEVER A GATHER SITE, so kept in its own bucket rather than folded
    # into `observed`/`mentioned_only` above -- a reader must be able to tell
    # a human witness from a stage's own measurement.
    produced_out_of_pipeline = sorted(ungathered & out_of_pipeline
                                      - verdicts - consequences)

    wanted_ungathered = {q: d for q, d in wants.items()
                         if q in decl and q not in observed
                         and q not in verdicts and q not in consequences
                         and q not in out_of_pipeline}
    wanted_out_of_pipeline = {q: d for q, d in wants.items()
                              if q in out_of_pipeline and q not in observed
                              and q not in verdicts and q not in consequences}

    return {
        "gathered": {
            "observed": sorted(observed),
            "abstain_only": sorted(abstain_only),
            "mentioned_only": sorted(declared_only),
            "detail": {q: got[q] for q in sorted(got)},
        },
        "not_gathered": {
            "verdict_elsewhere": verdict_elsewhere,
            "consequence_elsewhere": consequence_elsewhere,
            "declared_ungathered": measurement_gap,
            # ⚠️ OUT-OF-PIPELINE / HUMAN. Filed by `producers.py`'s declared
            # registry, never by a gather site -- CLAUDE.md §5b's `--dossier`
            # refusal applies here exactly as it does in `inventory.py`.
            "out_of_pipeline": produced_out_of_pipeline,
        },
        "wanted_but_ungathered": wanted_ungathered,
        "wanted_but_out_of_pipeline": wanted_out_of_pipeline,
        "no_vocabulary": {k: {"why": v,
                              "seen_in": legacy_event_keys().get(k, [])}
                          for k, v in sorted(NO_VOCABULARY.items())},
        "class_space": class_space_coverage(),
        "stub_starvation": stub_starvation(),
        "ink_present_elsewhere": ink_present_elsewhere(),
        "unaccounted": unaccounted(),
        "counts": {
            "declared": len(decl),
            "observed": len(observed),
            "abstain_only": len(abstain_only),
            "declared_ungathered": len(measurement_gap),
            "out_of_pipeline": len(produced_out_of_pipeline),
            "no_vocabulary": len(NO_VOCABULARY),
            "unaccounted": len(unaccounted()),
        },
    }


def _print(rep: Dict[str, Any]) -> None:
    c = rep["counts"]
    print("═══ GATHER COVERAGE ═══")
    print(f"  declared quantities        {c['declared']:>4}")
    print(f"  OBSERVED by a gatherer     {c['observed']:>4}")
    print(f"  abstain-only (declared)    {c['abstain_only']:>4}")
    print(f"  declared, never gathered   {c['declared_ungathered']:>4}")
    print(f"  OUT-OF-PIPELINE (human)    {c['out_of_pipeline']:>4}")
    print(f"  NO VOCABULARY AT ALL       {c['no_vocabulary']:>4}")
    print(f"  unaccounted (must be 0)    {c['unaccounted']:>4}")

    print("\n─── 1. GATHERED (observed) ───")
    for q in rep["gathered"]["observed"]:
        d = rep["gathered"]["detail"][q]
        readers = ",".join(d["readers"]) or "-"
        print(f"  {q:<28} {readers:<32} {','.join(d['observed_by'])}")

    if rep["gathered"]["abstain_only"]:
        print("\n─── 1b. ABSTAIN-ONLY (a reader declared it and never read) ───")
        for q in rep["gathered"]["abstain_only"]:
            d = rep["gathered"]["detail"][q]
            print(f"  {q:<28} {','.join(d['reasons']) or '-'}")

    print("\n─── 2. NOT GATHERED ───")
    ng = rep["not_gathered"]
    print(f"  owned by adjudicate  : {', '.join(ng['verdict_elsewhere']) or '-'}")
    print(f"  owned by evaluate    : {', '.join(ng['consequence_elsewhere']) or '-'}")
    print(f"  DECLARED, UNGATHERED : {', '.join(ng['declared_ungathered']) or '-'}")
    print(f"  OUT-OF-PIPELINE (human), never a gather site : "
          f"{', '.join(ng['out_of_pipeline']) or '-'}")

    if rep["wanted_but_ungathered"]:
        print("\n─── 3. WANTED BY A DECISION AND NEVER GATHERED ───")
        for q, who in sorted(rep["wanted_but_ungathered"].items()):
            print(f"  {q:<28} wanted by {', '.join(who)}")

    if rep["wanted_but_out_of_pipeline"]:
        print("\n─── 3a. WANTED BY A DECISION, FILED BY AN OUT-OF-PIPELINE "
              "PRODUCER (human) ───")
        for q, who in sorted(rep["wanted_but_out_of_pipeline"].items()):
            print(f"  {q:<28} wanted by {', '.join(who)}")

    print("\n─── 4. NO VOCABULARY (legacy carries it, record cannot name it) ───")
    for k, v in rep["no_vocabulary"].items():
        print(f"  {k:<18} {v['why'][:100]}")

    starved = {k: v for k, v in rep["stub_starvation"].items()
               if v["ungathered_inputs"]}
    if starved:
        print("\n─── 3b. DECLARED STUBS WHOSE INPUT IS ALSO UNGATHERED ───")
        for name, v in starved.items():
            ink = rep["ink_present_elsewhere"]
            notes = [f"{q}: {ink[q]['verdict']}" for q in v["ungathered_inputs"]
                     if q in ink]
            print(f"  {name:<22} ungathered: {', '.join(v['ungathered_inputs'])}")
            for n in notes:
                print(f"  {'':<22}   {n}")

    cs = rep["class_space"]
    print(f"\n─── 5. DETECTOR CLASS SPACE ({cs['classes']} classes, "
          f"{cs['families']} families) ───")
    print(f"  named and gathered   : {', '.join(sorted(cs['gathered'])) or '-'}")
    print(f"  named, not gathered  : {', '.join(sorted(cs['declared_ungathered'])) or '-'}")
    print("  NO QUANTITY NAMES IT :")
    for fam, v in sorted(cs["no_quantity"].items()):
        print(f"      {fam:<14} {v['classes']:>3} classes   {v['state']}")

    if rep["unaccounted"]:
        print("\n⚠️  UNACCOUNTED legacy keys (add to LEGACY_TO_Q or NO_VOCABULARY):")
        for k, where in sorted(rep["unaccounted"].items()):
            print(f"  {k:<28} {','.join(where)}")


def main(argv: Optional[List[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true", help="machine-readable")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)

    rep = report()
    if args.json or args.out:
        text = json.dumps(rep, indent=2, sort_keys=True)
        if args.out:
            args.out.write_text(text + "\n")
        else:
            print(text)
    else:
        _print(rep)
    return 1 if (rep["unaccounted"] or rep["class_space"]["unmapped"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
