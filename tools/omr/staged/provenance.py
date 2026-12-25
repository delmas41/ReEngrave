"""ROADMAP 2.650 round 1 -- EVERY WRITTEN VALUE SAYS WHERE IT WAS READ: INK OR BOX (STAGED; a tool that READS).

Sean, 2026-12-16: *"We should have a strong rule that every fix we try should make sure that boxes are only for identifying and the read
must come from the ink itself."* CLAUDE.md section 4 asks every brief and report to say "ink" or "box" for each value; until this module
nothing in the tree could answer it, and every box answer found in the ten days before it was found by a person (Probe CR).

WHAT IT IS. Three things, none of them in the pipeline:

1. THE REGISTRY (`REGISTRY`), a closed table: every kind of WRITTEN value (a head's line or space inside the staff and beyond it, its kind,
   its length, beam count, flag, stem, a dot's place and its note, a sign's kind, height and note, a rest's kind and place, an arc's kind
   and its ends, a dynamic's spelling and bar, an articulation's note, the owner staff, chord grouping, clef, key, meter) mapped to the
   reader that answers it today, the record row and the WORD on that row that says whether ink or a box answered, and the closed set of
   that word's values, each classed `ink`, `box` or `both-box-decides` (a box and the ink both took part and the box decided). Where no row
   carries such a word the entry says `unsaid` and names the reader. Each entry was decided by READING THE READER, not from `flow_map`'s
   hand-typed tags; `FLOW_MAP_DISAGREES` lists where the two differ.
2. THE TABLE (`table`, `python3 -m tools.omr.staged.provenance table RECORD --symbols SYMBOLS.json [--truth SCORED.json ...]`): per kind
   of value and in total, how many written values were answered by ink / by a box / both (the box deciding) / unsaid, how many of each are
   written plain, blue or red, and -- given his bar truth through the project's own scorer output (`bar_truth compare --json`, the
   full-size `score.py compare --json`) -- right / wrong for each cell. It reads only the record's rows and words and the written file's
   own symbols: it never builds a picture of the page. An unknown word counts as `unsaid`, never as ink.
3. THE CHECK (`check`): one finding per registry entry that is `unsaid`. Registered in `staged.check` as `staged.provenance`; the number
   RISES with round 1 and falls as round 2 files the words.

THE RULE, as a musician says it: a box only says where to look; the answer is read from the mark's own ink. NEVER: a row that read the box
and the ink and lets the box decide is called ink; never a count from the tool's own map of the page.

It changes no reader, files no record word, and is imported by nothing in the pipeline: the written file cannot change.
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

DERIVED_CHECK = True

INK = "ink"
BOX = "box"
BOTH = "both-box-decides"
UNSAID = "unsaid"
CLASSES = (INK, BOX, BOTH, UNSAID)

#: entry status: `said` (a word on the row says it), `buried` (said only inside a reason string), `partly` (said for some answers, not
#: others), `unsaid` (no row carries a word: a finding)
STATUSES = ("said", "buried", "partly", "unsaid")


@dataclass(frozen=True)
class Entry:
    key: str
    plain: str                      # the value as a musician names it
    reader: str                     # the function that answers it today
    row: Optional[str]              # the record quantity the written value is read from
    word: Optional[str]             # the word on that row that says ink or box (None: unsaid)
    values: Mapping[str, str]       # the word's closed set of values -> class
    status: str
    flow_tag: Optional[str] = None  # flow_map's tag for the reader (`FOUND_FROM`), where it has one
    note: str = ""
    round2: str = ""                # the word round 2 would file (text only; nothing is built here)
    applies: str = "note"           # which written thing it is counted on: note | rest | dynamic | header


# ─────────────────────────────────────────────────────────────────────────────
# THE REGISTRY
# ─────────────────────────────────────────────────────────────────────────────

#: the far head's "how": the parenthesis inside `ledger_reason` (`ledger_grid.derive_note_first_step`, `find_note_line`,
#: `find_note_line_on_ink`). ink: = the line found on the head's own ink; `through_the_middle` = a jut read from the head's own ink
#: (`_jut_from_head_ink`: the box says only which row band to look in); the rest are found against the box's middle or edge.
FAR_HOW = {
    "ink:through_the_middle": INK,
    "ink:rung_through_the_middle": INK,
    "ink:rung_at_the_staff_side_edge": INK,
    "ink:line_at_the_staff_side_edge": INK,
    "ink:staff_side_edge_over_hidden_middle": INK,
    "through_the_middle": INK,
    "through_the_box_middle": BOX,
    "staff_side_edge": BOX,
    "staff_side_edge_ink": BOTH,
    "through_the_head": BOTH,
    "far_side": BOTH,
    "staff_side_edge_over_hidden_middle": BOTH,
    "hidden_ledger_jut_looked_for": BOTH,
    # ROADMAP 2.635: the verdict `off_staff_by_the_notes_own_ink` (first ledger or first space read from the note's own ink)
    "off_staff_by_the_notes_own_ink": INK,
}

#: Probe CR's split of the same word (every `ink:` how is ink, every other how is a box edge) -- kept to reproduce its table (control a)
FAR_HOW_PROBE_CR = {k: (INK if k.startswith("ink:") or k == "off_staff_by_the_notes_own_ink" else BOX) for k in FAR_HOW}

IN_STAFF = {
    "head_place_from_ink": INK,           # 2.593: the head's own ink chose the step
    "head_place_candidates": INK,         # 2.593 r2: two readings of the ink fit; filed at the ink's best step, written blue
    "refused:from_head_cut": INK,         # ink refused; 2.73 the line cut through a hollow head (its ink) answers
    "refused:from_head_hole": INK,        # ink refused; 2.252 the hollow head's hole answers
    "refused:from_head_ink": INK,         # ink refused; 2.248 the head's ink extent answers
    "refused:from_stacked_pair": INK,     # ink refused; 2.516 the stacked upper head / pair read on shared ink answers
    "refused:stacked_refused_box_centre": BOX,   # ink refused; 2.516's move refused too (`stacked_upper_refused`): the box centre stands
    "refused:box_centre": BOX,            # ink refused (`head_place_refused`) and the BOX CENTRE answers
}

REGISTRY: Tuple[Entry, ...] = (
    Entry("head_place_in_staff", "a head's line or space, inside the staff",
          "gather.gather_notehead_positions (_head_places_from_ink, _ink_place_as_today -> _place_as_today)",
          "notehead_staff_position_ink", "detail: head_place_from_ink | head_place_candidates | head_place_refused (+ from_head_*)",
          IN_STAFF, "said", "box+ink",
          note="where the ink refuses, `_place_as_today` copies the box-centre row and says so (`head_place_refused`)"),
    Entry("head_place_beyond", "a head's line or space beyond the staff (counted off its ledger lines)",
          "gather._file_far_head_reading -> ledger_grid.derive_note_first_step (find_note_line_on_ink, find_note_line); "
          "position.adjudicate_notehead_position (2.635 own-ink first ledger)",
          "far_head_ledger_position", "detail.ledger_reason, the 'how' inside its parenthesis (verdict reason off_staff_by_the_notes_own_ink)",
          FAR_HOW, "buried", "box+ink",
          note="the word is inside a reason string; `box_source` says which box (detector, standard, chord split), not how the line was found",
          round2="`line_how` (the how, alone) and `line_how_class` on Q.FAR_HEAD_LEDGER_POSITION, in gather._file_far_head_reading"),
    Entry("far_head_lines", "the staff lines a far head's ledgers are counted from",
          "far_head_reader.frame_lines_for_head (re-found at the head, or the bar's grid)", "far_head_ledger_position", None, {}, "unsaid",
          "box+ink", note="the fall-back to the grid line is counted only in a process-wide tally, never on the row (Probe CL)",
          round2="`frame_lines` in {re_found_at_the_head, bar_grid} on Q.FAR_HEAD_LEDGER_POSITION, from frame_lines_for_head's own branch"),
    Entry("cell_lines", "the staff lines a bar's heads are measured against",
          "measure_extractor (line_grid_localized, a flag on the cell object read by nothing)", "cell_staff_space", None, {}, "unsaid",
          "ink", note="the cell's localised-or-staff-wide grid is never filed",
          round2="`line_grid_localized` (the extractor's own value: localized | staff_wide) on Q.CELL_STAFF_SPACE, in gather where the row is filed"),
    Entry("head_kind", "a head's kind: black, hollow or whole",
          "rhythm.adjudicate_duration (the detector class; a black-classed head is asked about its ink: _head_reads_hollow_first, _head_ink)",
          "duration", "detail.head_fill_first.fill / detail.head_ink.value", {"fill:hollow": INK, "fill:black": INK, "head_ink:hollow": INK,
                                                                                "head_ink:black": INK, "head_ink:filled": INK},
          "partly", "box+ink",
          note="a head the detector classed hollow or whole is never asked about its ink: the class answers and no word says so",
          round2="`kind_from` in {class, fill_read, head_ink} on Q.DURATION's detail, in adjudicate_duration where `base` is taken"),
    Entry("beam_count", "how many beams a note's stem carries",
          "rhythm.adjudicate_duration (_one_beam_count on the stroke map)", "duration", "detail.beam_evidence",
          {"read": INK, "none_over_this_note": INK, "flag": None, "reader_declined": UNSAID}, "said", "ink",
          note="`flag`: the count came from a flag (the flag entry answers); `reader_declined`: no beam reader answered"),
    Entry("flag", "a note's flag",
          "rhythm.adjudicate_duration (_attached_flags by box tolerance, _flags_on_ink_stem, _flag_from_its_ink_at_joined_stem)",
          "duration", "detail.flags_attached / flag_on_ink_stem / flag_read_from_its_ink",
          {"flags_attached": BOX, "flag_on_ink_stem": BOTH, "flag_read_from_its_ink": INK}, "said", "box",
          note="a flag box joined to the stem within a pixel tolerance is a box answer; on an ink stem the box's class still sets the level"),
    Entry("stem", "which stem a head hangs on", "stem_value.adjudicate_head_stem", "head_stem", "reason",
          {}, "partly", "ink", note="filled from the record's own reasons (`HEAD_STEM_REASONS`)",
          round2="where the reason does not say ink or box: `join_by` in {head_ink, box_contact} on Q.HEAD_STEM"),
    Entry("dot_place", "an augmentation dot's place on the staff", "gather.gather_dot_positions", "dot_staff_position", "detail.basis",
          {"local_ink": BOX, "cell_grid": BOX}, "said", "box+ink",
          note="`basis` says how the LINES were found; the dot's own height is always its box centre", applies="dot",
          round2="`dot_height_from` in {box_centre, ink} beside `basis` on Q.DOT_STAFF_POSITION, in gather_dot_positions"),
    Entry("dot_note", "which note a dot lengthens", "rhythm._attached_dots (box window beside the head) / aug_dot_join", "duration", None, {},
          "unsaid", "box+ink", note="the dot joins by its box against the head's box; no word", applies="dot",
          round2="`dot_join_by` in {box_window, staff_position} per dot inside Q.DURATION's `dots`, in rhythm._attached_dots"),
    Entry("sign_kind", "a sign's kind: sharp, flat or natural", "gather.file_accidental_position (accidental family from strokes, else the class)",
          "accidental_staff_position", "detail.family.type (absent: the detector's class)", {"family": INK}, "partly", "box+ink",
          applies="sign", round2="`kind_from` in {strokes, class} on Q.ACCIDENTAL_STAFF_POSITION"),
    Entry("sign_height", "a sign's height on the staff", "gather.file_accidental_position (box top + fixed fraction of its height)",
          "accidental_staff_position", "detail.anchor_fraction (with detail.family.grown: the box grown on its ink)",
          {"anchor_fraction": BOX, "anchor_fraction:grown": BOTH}, "said", "box",
          note="the height is a fixed fraction of a box (the detector's, or one grown on the ink): never the sign's own ink centre",
          applies="sign"),
    Entry("sign_note", "which note a sign belongs to", "ownership.adjudicate_accidental_owner", "accidental_owner", None, {}, "unsaid",
          None, note="joined by box edges; no word", applies="sign",
          round2="`join_by` in {box_edge, ink_gap} on Q.ACCIDENTAL_OWNER, in adjudicate_accidental_owner"),
    Entry("rest_kind", "a rest's kind", "gather (Q.REST from the detector class); rhythm (rest durations)", "rest", None, {}, "unsaid",
          "box", applies="rest", round2="`kind_from` in {class, ink_shape} on Q.REST"),
    Entry("rest_place", "a rest's place (its bar and beat)", "rhythm / export (box x against the bar's notes)", "rest", None, {}, "unsaid",
          "box", applies="rest", round2="`place_from` in {box_x, ink} on the rest's duration verdict"),
    Entry("arc_kind", "an arc's kind: tie or slur", "ownership.adjudicate_arc_kind (page binding, the heads under the box's span, the class)",
          "arc_kind", "detail.page_binding / detail.grammar.tie_slur_rule.rule (absent: the detector's class)",
          {"page_binding": INK, "rule": BOTH, "class": BOX}, "said", None,
          note="`class` is the detector's class alone: no word says it, the absence of the other two does", applies="arc",
          round2="`kind_from` in {page_ink, heads_under_span, class} on Q.ARC_KIND"),
    Entry("arc_ends", "the two notes an arc joins", "ownership (tie pairing; page arc binding)", "tie_pair", None, {}, "unsaid", None,
          note="the older tie pairing compares box centres; the page binder reads ink; the pair row does not say which", applies="arc",
          round2="`ends_from` in {page_binding, box_pairing} on Q.TIE_PAIR"),
    Entry("dynamic_spelling", "a dynamic's spelling", "text.adjudicate_dynamic (letter boxes joined by box gaps)", "dynamic", None, {},
          "unsaid", "box", applies="dynamic", round2="`letters_joined_by` in {box_gap, ink_gap} on Q.DYNAMIC"),
    Entry("dynamic_bar", "the bar and staff a dynamic belongs to", "ownership / text (dynamic anchor by box position)", "dynamic_anchor",
          None, {}, "unsaid", None, applies="dynamic", round2="`anchor_from` in {box_x, ink} on Q.DYNAMIC_ANCHOR"),
    Entry("articulation_note", "which note an articulation belongs to", "ownership.adjudicate_articulation_owner (box-centre distance)",
          "articulation_owner", None, {}, "unsaid", "box+ink", applies="articulation",
          round2="`join_by` in {box_centre, ink} on Q.ARTICULATION_OWNER"),
    Entry("owner_staff", "which staff a note belongs to", "ownership.adjudicate_glyph_owner (ledger lines, stem, the box's staff)",
          "glyph_owner", "reason", {}, "partly", "box+ink", note="filled from the record's own reasons (`OWNER_REASONS`)"),
    Entry("chord", "which heads are one chord", "rhythm (event grouping: box centres, then seconds by ink)", "event", None, {}, "unsaid",
          None, round2="`grouped_by` in {box_centre, shared_stem_ink} on Q.EVENT"),
    Entry("clef", "a staff's clef", "clef.adjudicate_clef (the detector box first, then the locator's ink)", "clef", "reason", {}, "partly",
          "ink", applies="header", note="filled from the record's own reasons (`CLEF_REASONS`)"),
    Entry("key", "a staff's key", "header.adjudicate_key_signature (marker boxes, then raised or replaced by ink)", "key_signature", "reason",
          {}, "partly", "box+ink", applies="header"),
    Entry("meter", "the meter", "rhythm.adjudicate_meter (template on the ink)", "meter", "reason", {}, "partly", "ink", applies="header"),
)

BY_KEY: Dict[str, Entry] = {e.key: e for e in REGISTRY}

#: where our reading of the reader differs from `flow_map`'s hand-typed tag (`FOUND_FROM`)
FLOW_MAP_DISAGREES: Tuple[Tuple[str, str, str], ...] = (
    ("dot_place", "box+ink", "the dot's height is its box centre; only the lines are read from ink (`basis`)"),
    ("clef", "ink", "the detector's clef box answers first; the locator's ink only where no box (Probe CR)"),
    ("sign_height", "box+ink", "a fixed fraction of a box's height; the ink only grows the box (`family.grown`)"),
    ("flag", "ink", "the flag box joined by tolerance answers first; ink last (flow_map tags the stroke readers ink)"),
    ("head_kind", "box+ink", "a hollow- or whole-classed head is never asked about its ink"),
)


# ─────────────────────────────────────────────────────────────────────────────
# Reading one row's word
# ─────────────────────────────────────────────────────────────────────────────

_HOW = re.compile(r"\(([^;()]+)[;)]")


def far_how(ledger_reason: Optional[str]) -> Optional[str]:
    """The how inside `ledger_reason` ("on ledger 2 (ink:through_the_middle; 1 between ...)") or None."""
    if not ledger_reason:
        return None
    m = _HOW.search(str(ledger_reason))
    return m.group(1).strip() if m else None


def in_staff_word(detail: Optional[Mapping[str, Any]]) -> Optional[str]:
    """The word on a head's in-staff place row, or None where the row carries none of the known words."""
    d = detail or {}
    if "head_place_from_ink" in d:
        return "head_place_from_ink"
    if "head_place_candidates" in d:
        return "head_place_candidates"
    if "head_place_refused" in d:
        for k in ("from_head_cut", "from_head_hole", "from_head_ink"):
            if k in d:
                return "refused:" + k
        if "from_stacked_pair" in d or "from_stacked_upper" in d:
            return "refused:from_stacked_pair"
        if "stacked_upper_refused" in d:
            # 2.516: the stack's reading was refused and the place stands as it was before it -- the box centre
            return "refused:stacked_refused_box_centre"
        return "refused:box_centre"
    return None


def classify(values: Mapping[str, Optional[str]], word: Optional[str]) -> str:
    """The class of one word value; a value the registry does not know -- or no word -- is `unsaid`, never ink."""
    if word is None:
        return UNSAID
    c = values.get(word)
    return c if c in (INK, BOX, BOTH) else UNSAID


def head_kind_word(detail: Mapping[str, Any]) -> Optional[str]:
    hf = detail.get("head_fill_first")
    if isinstance(hf, dict) and hf.get("fill") in ("hollow", "black"):
        return "fill:" + str(hf["fill"])
    hi = detail.get("head_ink")
    if isinstance(hi, dict) and hi.get("value") in ("hollow", "black", "filled"):
        return "head_ink:" + str(hi["value"])
    return None


def flag_word(detail: Mapping[str, Any]) -> Optional[str]:
    if detail.get("flag_read_from_its_ink"):
        return "flag_read_from_its_ink"
    if detail.get("flag_on_ink_stem"):
        return "flag_on_ink_stem"
    if int(detail.get("flags_attached") or 0) > 0:
        return "flags_attached"
    return None


def arc_kind_word(detail: Mapping[str, Any]) -> str:
    if detail.get("page_binding"):
        return "page_binding"
    tsr = (detail.get("grammar") or {}).get("tie_slur_rule") if isinstance(detail.get("grammar"), dict) else None
    if isinstance(tsr, dict) and tsr.get("rule"):
        return "rule"
    return "class"


def sign_height_word(detail: Mapping[str, Any]) -> Optional[str]:
    if "anchor_fraction" not in detail:
        return None
    fam = detail.get("family")
    return "anchor_fraction:grown" if isinstance(fam, dict) and fam.get("grown") else "anchor_fraction"


# ─────────────────────────────────────────────────────────────────────────────
# The record, indexed
# ─────────────────────────────────────────────────────────────────────────────

def load_json(path: str) -> Any:
    op = gzip.open if str(path).endswith(".gz") else open
    with op(path, "rt") as f:
        return json.load(f)


WANT_OBS = ("notehead_staff_position", "notehead_staff_position_ink", "far_head_ledger_position", "accidental_staff_position",
            "dot_staff_position")
WANT_VERD = ("notehead_position", "duration", "head_stem", "arc_kind", "glyph_owner", "accidental_owner", "dot_role", "clef",
             "key_signature", "meter", "dynamic", "articulation_owner", "tie_pair")


class Index:
    """The record's rows this tool reads, by subject: the last observation per (quantity, subject), the last non-superseded verdict."""

    def __init__(self, rec: Mapping[str, Any]):
        rec = rec.get("record", rec)
        self.obs: Dict[str, Dict[str, Dict[str, Any]]] = defaultdict(dict)
        for o in rec.get("observations") or ():
            q = o.get("quantity")
            if q in WANT_OBS:
                self.obs[q][o["subject"]] = o
        self.verd: Dict[str, Dict[str, Dict[str, Any]]] = defaultdict(dict)
        self.by_value: Dict[str, Dict[str, List[Dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
        for v in rec.get("verdicts") or ():
            q = v.get("quantity")
            if q in WANT_VERD:
                self.verd[q][v["subject"]] = v           # the last verdict on a subject stands
        for q in ("accidental_owner", "dot_role", "articulation_owner"):
            for s, v in self.verd.get(q, {}).items():
                tgt = _target(v.get("value"))
                if tgt:
                    self.by_value[q][tgt].append(v)
        self.has_verdicts = bool(rec.get("verdicts"))

    def o(self, q: str, s: str) -> Optional[Dict[str, Any]]:
        return self.obs.get(q, {}).get(s)

    def v(self, q: str, s: str) -> Optional[Dict[str, Any]]:
        v = self.verd.get(q, {}).get(s)
        return v if v is not None and v.get("outcome") != "abstained" else None


def _target(value: Any) -> Optional[str]:
    if isinstance(value, str) and value.startswith("glyph/"):
        return value
    if isinstance(value, dict):
        for k in ("head", "note", "owner", "glyph", "subject"):
            t = value.get(k)
            if isinstance(t, str) and t.startswith("glyph/"):
                return t
    return None


# ─────────────────────────────────────────────────────────────────────────────
# Per written note: the class of each value
# ─────────────────────────────────────────────────────────────────────────────

def _is_far(pos: Any) -> bool:
    try:
        r = int(round(float(pos)))
    except (TypeError, ValueError):
        return False
    return r < -1 or r > 9


def head_place(ix: Index, s: str, far_values: Mapping[str, str] = FAR_HOW) -> Tuple[str, str, Optional[str]]:
    """(entry key, class, word) for one written head's line or space, read from the record's rows only."""
    ver = ix.v("notehead_position", s)
    far_row = ix.o("far_head_ledger_position", s)
    plain = ix.o("notehead_staff_position", s)
    if ver is not None:
        if ver.get("reason") == "off_staff_by_the_notes_own_ink":
            w = "off_staff_by_the_notes_own_ink"
        else:
            w = far_how((ver.get("detail") or {}).get("ledger_reason"))
        return "head_place_beyond", classify(far_values, w), w
    if far_row is not None and plain is not None and _is_far(plain.get("value")):
        w = far_how((far_row.get("detail") or {}).get("ledger_reason"))
        return "head_place_beyond", classify(far_values, w), w
    row = ix.o("notehead_staff_position_ink", s) or None
    if row is None:
        return "head_place_in_staff", UNSAID, None
    w = in_staff_word(row.get("detail"))
    return "head_place_in_staff", classify(IN_STAFF, w), w


def note_values(ix: Index, s: str, far_values: Mapping[str, str] = FAR_HOW) -> List[Tuple[str, str, Optional[str]]]:
    """Every registry value counted on one written note: [(entry key, class, word)]."""
    out = [head_place(ix, s, far_values)]
    dur = ix.v("duration", s)
    d = (dur or {}).get("detail") or {}
    if dur is None:
        for k in ("head_kind", "beam_count", "stem", "owner_staff", "chord"):
            out.append((k, UNSAID, None))
    else:
        w = head_kind_word(d)
        out.append(("head_kind", classify(BY_KEY["head_kind"].values, w), w))
        be = d.get("beam_evidence")
        if be != "flag":
            out.append(("beam_count", classify(BY_KEY["beam_count"].values, be), be))
        fw = flag_word(d)
        if fw is not None or be == "flag":
            out.append(("flag", classify(BY_KEY["flag"].values, fw), fw))
        hs = ix.v("head_stem", s)
        hsr = (hs or {}).get("reason")
        out.append(("stem", classify(HEAD_STEM_REASONS, hsr), hsr))
        go = ix.v("glyph_owner", s)
        gor = (go or {}).get("reason")
        out.append(("owner_staff", classify(OWNER_REASONS, gor), gor))
        out.append(("chord", UNSAID, None))
    return out


#: the head-stem verdict's reasons, classed by reading `stem_value.adjudicate_head_stem` (a reason not here is unsaid)
HEAD_STEM_REASONS: Dict[str, str] = {
    "stem_by_head_ink": INK,
}
#: the glyph-owner verdict's reasons, classed by reading `ownership.adjudicate_glyph_owner` (a reason not here is unsaid)
OWNER_REASONS: Dict[str, str] = {}
#: the clef verdict's reasons (`clef.adjudicate_clef`)
CLEF_REASONS: Dict[str, str] = {}


# ─────────────────────────────────────────────────────────────────────────────
# Truth: the project's scorer output (wrong rows only; a written value not paired to a wrong row is not wrong)
# ─────────────────────────────────────────────────────────────────────────────

def norm_pitch(p: Optional[str]) -> Optional[str]:
    """A written pitch as the scorer spells it ("B-14" -> "Bb4" style alters)."""
    if not p or len(p) < 3:
        return p
    a = {"-1": "b", "1": "#", "-2": "bb", "2": "##", "0": ""}.get(p[1:-1], p[1:-1])
    return p[0] + a + p[-1]


def _cell_of(rg: str) -> Optional[Tuple[int, int, int, int]]:
    g = str(rg).split("/")
    try:
        return int(g[1]), int(g[2]), int(g[3]), int(g[4])
    except (IndexError, ValueError):
        return None


def pair_wrong(hosts: Sequence[Mapping[str, Any]], truth_rows: Iterable[Mapping[str, Any]]) -> Dict[str, Any]:
    """Pair the scorer's WRONG rows to written notes by place, as Probe CR's `place.py` does: same (page, system, staff, cell), the
    written pitch equal to the row's own; the first unpaired such note. Returns {"place": {rg: step_wrong}, "value": {rg}, "unpaired":
    Counter(kind), "ambiguous": n}."""
    bycell: Dict[Tuple[int, int, int, int], List[Mapping[str, Any]]] = defaultdict(list)
    for h in hosts:
        if h.get("kind") == "note":
            c = _cell_of(h.get("rg"))
            if c is not None:
                bycell[c].append(h)
    place: Dict[str, bool] = {}
    value: set = set()
    unpaired: Counter = Counter()
    amb = 0
    for row in truth_rows:
        kind = row.get("kind")
        if kind not in ("pitch", "value") or not str(row.get("move")).startswith("wrong"):
            continue
        k = (row.get("page"), row.get("system"), row.get("staff"), row.get("cell"))
        if kind == "pitch":
            c = [h for h in bycell.get(k, []) if norm_pitch(h.get("pitch")) == row.get("off") and h["rg"] not in place]
            if not c:
                unpaired[kind] += 1
                continue
            amb += len(c) > 1
            off, tru = str(row.get("off")), str(row.get("truth") or "")
            place[c[0]["rg"]] = bool(tru) and (off[0], off[-1]) != (tru[0], tru[-1])
        else:
            sub = str(row.get("sub") or "").split()
            p = sub[-1] if sub else None
            c = [h for h in bycell.get(k, []) if norm_pitch(h.get("pitch")) == p and h["rg"] not in value]
            if not c:
                unpaired[kind] += 1
                continue
            amb += len(c) > 1
            value.add(c[0]["rg"])
    return {"place": place, "value": value, "unpaired": unpaired, "ambiguous": amb}


# ─────────────────────────────────────────────────────────────────────────────
# The table
# ─────────────────────────────────────────────────────────────────────────────

def _colour(h: Mapping[str, Any], red_cells: set) -> str:
    if _cell_of(h.get("rg")) in red_cells:
        return "red"
    return "blue" if h.get("blue") else "plain"


def red_cells_of(symbols: Mapping[str, Any]) -> set:
    out = set()
    rbr = symbols.get("red_bar_reasons") or {}
    for part in ("red", "unread"):
        for b in ((rbr.get(part) or {}).get("list") or ()):
            out.add((b.get("page"), b.get("system"), b.get("staff"), b.get("cell")))
    return out


def table(rec: Mapping[str, Any], symbols: Mapping[str, Any], truth: Sequence[Mapping[str, Any]] = (), pages: Optional[Sequence[int]] = None,
          far_values: Mapping[str, str] = FAR_HOW) -> Dict[str, Any]:
    """{ "cells": {(entry, class, colour): {"n", "wrong"}}, "words": {(entry, word): n}, "pairing": {...} } over the written file."""
    ix = Index(rec)
    hosts = [h for h in symbols.get("hosts") or () if pages is None or h.get("page") in pages]
    red = red_cells_of(symbols)
    rows: List[Mapping[str, Any]] = []
    for t in truth:
        rows.extend(t.get("rows") or ())
    pr = pair_wrong(hosts, rows) if rows else None
    cells: Dict[Tuple[str, str, str], Counter] = defaultdict(Counter)
    words: Counter = Counter()
    for h in hosts:
        rg = h.get("rg")
        if h.get("kind") != "note" or not rg:
            continue
        col = _colour(h, red)
        for key, cls, w in note_values(ix, rg, far_values):
            c = cells[(key, cls, col)]
            c["n"] += 1
            words[(key, w)] += 1
            if pr is not None:
                if key.startswith("head_place") and pr["place"].get(rg):
                    c["wrong"] += 1
                if key in ("beam_count", "flag", "head_kind") and rg in pr["value"]:
                    c["wrong"] += 1
        # signs and dots on the note: their rows are paired through the owner verdicts' values
        for q, ek in (("accidental_owner", "sign"), ("dot_role", "dot")):
            for v in ix.by_value.get(q, {}).get(rg, ()):
                _sign_or_dot(ix, ek, v["subject"], col, cells, words)
    return {"cells": cells, "words": words, "pairing": pr, "has_verdicts": ix.has_verdicts, "notes": sum(1 for h in hosts if h.get("kind") == "note")}


def _sign_or_dot(ix: Index, ek: str, s: str, col: str, cells: Dict, words: Counter) -> None:
    if ek == "sign":
        o = ix.o("accidental_staff_position", s)
        d = (o or {}).get("detail") or {}
        w = sign_height_word(d) if o else None
        cells[("sign_height", classify(BY_KEY["sign_height"].values, w), col)]["n"] += 1
        words[("sign_height", w)] += 1
        wk = "family" if isinstance(d.get("family"), dict) and d["family"].get("type") else None
        cells[("sign_kind", classify(BY_KEY["sign_kind"].values, wk), col)]["n"] += 1
        words[("sign_kind", wk)] += 1
        cells[("sign_note", UNSAID, col)]["n"] += 1
    else:
        o = ix.o("dot_staff_position", s)
        w = ((o or {}).get("detail") or {}).get("basis")
        cells[("dot_place", classify(BY_KEY["dot_place"].values, w), col)]["n"] += 1
        words[("dot_place", w)] += 1
        cells[("dot_note", UNSAID, col)]["n"] += 1


def render(res: Mapping[str, Any], title: str = "") -> str:
    """Plain words: per kind of value, ink / box / both / unsaid, each split plain / blue / red, wrong beside it where truth was given."""
    cells = res["cells"]
    lines = [f"== {title}  (written notes {res['notes']}; record verdicts {'yes' if res['has_verdicts'] else 'NO -- verdict values unsaid'})"]
    keys = [e.key for e in REGISTRY if any(k[0] == e.key for k in cells)]
    tot: Dict[Tuple[str, str], Counter] = defaultdict(Counter)
    for key in keys:
        parts = []
        for cls in CLASSES:
            segs = []
            for col in ("plain", "blue", "red"):
                c = cells.get((key, cls, col))
                if not c:
                    continue
                tot[(cls, col)].update(c)
                segs.append(f"{col} {c['n']}" + (f" ({c['wrong']} wrong)" if res.get("pairing") is not None and key in _SCORED else ""))
            if segs:
                parts.append(f"{cls}: " + ", ".join(segs))
        lines.append(f"  {BY_KEY[key].plain}: " + " | ".join(parts))
    if res.get("pairing") is not None:
        p = res["pairing"]
        lines.append(f"  truth pairing: unpaired wrong rows {dict(p['unpaired'])}, ambiguous pairings {p['ambiguous']}")
    return "\n".join(lines)


_SCORED = ("head_place_in_staff", "head_place_beyond", "beam_count", "flag", "head_kind")


# ─────────────────────────────────────────────────────────────────────────────
# The check
# ─────────────────────────────────────────────────────────────────────────────

def check(registry: Sequence[Entry] = REGISTRY) -> List[str]:
    """One finding per registry entry whose value no row says was read from ink or a box."""
    out = []
    for e in registry:
        if e.status not in STATUSES:
            out.append(f"{e.key}: status {e.status!r} is not one of {STATUSES}")
        elif e.status == "unsaid" or not e.word:
            out.append(f"{e.key}: {e.plain} -- no row says ink or box (reader {e.reader})")
        for w, c in e.values.items():
            if c not in (INK, BOX, BOTH, UNSAID, None):
                out.append(f"{e.key}: word value {w!r} classed {c!r}")
    return out


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────

def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.omr.staged.provenance", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("table", help="ink / box / unsaid per kind of written value, over a record and its written file")
    t.add_argument("record")
    t.add_argument("--symbols", required=True, help="the written file's symbols (lane_report.parse_symbols output)")
    t.add_argument("--truth", nargs="*", default=(), help="scorer --json outputs (bar_truth compare / score.py compare)")
    t.add_argument("--pages", default=None, help="comma list of page indices to count (default all in the symbols)")
    t.add_argument("--probe-cr-split", action="store_true", help="class every non-'ink:' far-head how as box (Probe CR's split)")
    t.add_argument("--json", default=None)
    r = sub.add_parser("registry", help="print the registry")
    sub.add_parser("check", help="the unsaid entries (the staged.check finding)")
    a = ap.parse_args(argv)
    if a.cmd == "registry":
        for e in REGISTRY:
            print(f"{e.key:22s} {e.status:7s} {e.plain}\n    reader: {e.reader}\n    row: {e.row}  word: {e.word}\n    values: {dict(e.values)}"
                  + (f"\n    note: {e.note}" if e.note else "") + (f"\n    round 2: {e.round2}" if e.round2 else ""))
        return 0
    if a.cmd == "check":
        f = check()
        print("\n".join(f) or "clean")
        print(f"open {len(f)}")
        return 1 if f else 0
    rec = load_json(a.record)
    sym = load_json(a.symbols)
    truth = [load_json(p) for p in a.truth]
    pages = [int(x) for x in a.pages.split(",")] if a.pages else None
    res = table(rec, sym, truth, pages, FAR_HOW_PROBE_CR if a.probe_cr_split else FAR_HOW)
    print(render(res, a.record))
    if a.json:
        with open(a.json, "w") as f:
            json.dump({"cells": [dict(entry=k[0], cls=k[1], colour=k[2], **v) for k, v in res["cells"].items()],
                       "words": [dict(entry=k[0], word=k[1], n=n) for k, n in res["words"].items()],
                       "pairing": ({**res["pairing"], "place": len(res["pairing"]["place"]), "value": len(res["pairing"]["value"]),
                                    "unpaired": dict(res["pairing"]["unpaired"])} if res["pairing"] else None)}, f, indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main())
