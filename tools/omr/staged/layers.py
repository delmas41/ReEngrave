"""ROADMAP 2.656 round 1 -- THE ACCOUNT OF EVERY LAYER: everything that happens to every mark at every layer, counted, held and shown.
PATH: STAGED tooling. Reads a finished read; files no row, decides nothing, changes no byte of the written file; imported by nothing in the pipeline.

Sean, 2026-12-25: *"Can you tell me how much each layer of the pipeline gets correct or answers what something is?"* and *"I want to know
everything that happens at every layer - not just what is lost."* North star (2026-10-26): all ink is accounted for one time; 2026-12-24:
nothing boxed or seen is dropped without a red or blue mark or a note at its spot.

THE CAUSE this answers. Until now a saved read kept the written file and six kinds of decision (`lane_report.STORED_QUANTITIES`), then whatever
one more lane needed (`LEAN_GROUPS`, and a new side file per lane: signs, bindcap, guards, positions). Everything else a layer did was gone when
the read ended, so the only whole question a saved read could answer was the loss ledger's: which of HIS marks did we lose (2.601). What each layer
ANSWERED -- and what became of a box nobody lost because nobody had truth for it -- had no home. `trace` walks one mark of a live record; the
export report balances each family as counts; the per-mark end is tracked for noteheads and rests only (`export.marks_census`).

WHAT THIS HOLDS: one small ACCOUNT per read (`<read>.account.json.gz`), written beside the read's other files, and nothing else. The account is
the read's own rows made lean -- every box, every reading, every decision of every layer, every end -- keyed by PLACE. Every count, table and
page is DERIVED from account files on every call and kept nowhere (`counts`, `ends_table`, `compare`), the way `tools.docindex` keeps no copy.

THE UNIT is one MARK AT ONE PLACE (a "thing"): a detector box, or a mark a reader found from ink with no box. Its key within a read is its
record subject; across reads it is matched BY PLACE -- page, kind, and its box on the page -- never by box id alone (CLAUDE.md section 5), so it
survives a re-gather. A thing carries, in order: its box (kind, confidence, who drew it); what GATHER read on it and what it declined; one STEP
per decision of ADJUDICATE / EVALUATE / INFER (the question, the answer, the rule, the reason, how it moved the answer before it); and its END
in the written file. Decisions about a bar, a staff, a system or the page (clef, key, meter, the bar's dynamic, the layout) are `places`.

THE EVENTS, as a musician would say them (the closed list `EVENTS`):
  the boxes   a box is drawn round a mark (kind, confidence) | a second look proposes a box and it is not let in
  GATHER      a reader reads the mark | a reader looks and cannot say (with its reason) | a mark is found from its ink with no box
              | ink is claimed by a kind of mark | ink is left with no owner
  ADJUDICATE  per question (what it is, whose it is, where on the staff, how long, tie or slur, the staff's clef key and meter, what the bar
              says, how the page is laid out): kept | refused as something else | decided | narrowed to candidates | left open | never asked
  EVALUATE    per rule: supplied (no answer stood before) | changed | confirmed | filled a gap | settled a narrowing | withdrew | silent
  INFER       per rule: chose among candidates | filled a gap | supplied | (changed a decided answer: must never happen)
  EXPORT      written plain | written blue (and which layer's rule guessed) | written in a bar that carries a red mark | written as a
              not-printed copy | not written: the same ink is written through another box or belongs to another mark | not written, its bar
              carries a red mark | not written and NOTHING at its place says so  -- the last is a finding every time.

THE END OF A MARK comes from the exporter's own answer, never a second copy of its rules (`trace` says why): the `<note rg=...>` stamp of
`lane_report.traced_export`, the colour on the written element, the red words of its bar (`bar_truth.read_written`), and `_place_notes`' own
`fates` (`counted_marks.tapped_export`) where the read kept them. Where a read kept no fates the reason is the record's own refusal verdict or
"kept, not written: the saved read does not say why" -- cannot tell is never turned into an answer. A reason is bookkeeping (the ink is
written through another box) only where `counter_kinds` labels the exporter's counter ROUTE. For kinds the exporter gives no per-mark fate
(everything but noteheads and rests) the end is "decided onto a written note" / "decided onto a note that is not written" / "given to no
note", each named DERIVED, and the family's own balance from the export report stands beside it.

WITH HIS TRUTH (`truth_table`): the project's one scorer (`bar_truth.score_file`) and the loss ledger's own first-loss stages; this module adds
no second scorer. Per kind of his marks: right at the end, and where the others were first lost, so "right so far" runs across the layers.

    python3 -m tools.omr.staged.layers build  --rows ROWS.json.gz --xml FILE.musicxml [--report R.json] [--fates F.json] --out X.account.json.gz
    python3 -m tools.omr.staged.layers build  --cw PREFIX            # a Probe-CW style bundle: PREFIX.trace.json.gz / .mini-record.json / .musicxml
    python3 -m tools.omr.staged.layers build  --record REC.record.json [--xml FILE.musicxml]
    python3 -m tools.omr.staged.layers show    X.account.json.gz [...] [--pages 1,4] [--json OUT]
    python3 -m tools.omr.staged.layers nothing X.account.json.gz [...]             # every mark that ends as nothing, by kind and reason, with places
    python3 -m tools.omr.staged.layers compare A.account.json.gz B.account.json.gz # what moved at every layer, both arms, by place
    python3 -m tools.omr.staged.layers truth   --plate brahms --xml FILE.musicxml --mini MINI.json --pages 1,4

CONVENTION ASSUMED: two boxes of one kind on one page whose boxes overlap (`judged.boxes_overlap`) are the same printed ink in two reads.
WHAT WOULD FALSIFY IT: a re-gather that moves a box by more than its own size. NOT CONFIRMED beyond the records named in the lane report.
"""
from __future__ import annotations

import argparse
import collections
import gzip
import json
import pathlib
import re
import sys
import time
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

#: An instrument: it names quantities, reason words and detail keys to REPORT them, never to decide (`wiring`: a derived check naming a key
#: does not close its gap).
DERIVED_CHECK = True

FORMAT = 2
#: account formats this module reads (1 = round 1: built after the fact from side dumps; its end words are brought to today's on load)
READS = (1, 2)
BLUE = "#1F6FEB"
RED = "#D00000"

#: The layers, each named once with its plain gloss (the words the page shows).
LAYERS: Tuple[Tuple[str, str], ...] = (
    ("BOXES", "a box is drawn round each mark"),
    ("GATHER", "the page is looked at"),
    ("ADJUDICATE", "each single mark is decided"),
    ("EVALUATE", "what must follow"),
    ("INFER", "the best guess, written blue"),
    ("EXPORT", "the file is written"),
)
DECIDING = ("ADJUDICATE", "EVALUATE", "INFER")

# ───────────────────────────── 1. the vocabulary ─────────────────────────────

#: What a decision asks of a mark, in a musician's words; first match wins. A quantity no pattern names is "another question" and is listed
#: by name (`counts()["unnamed_questions"]`), never folded silently into a neighbour.
QUESTIONS: Tuple[Tuple[str, str], ...] = (
    ("tie or slur", r"^(arc_kind|page_arc_binding|tie_pair|system_arc_binding)$"),
    ("what it is", r"(_is_(not_)?an?_|^unread_mark$|^empty_bar_whole_rest$|^sign_by_its_ink$|^sign_before_note$|^rest$|^tremolo_binding$|^note_mark_binding$)"),
    ("whose it is", r"(_owner$|_anchor$|^head_stem$|^dot_role$|^stem_head_contact$|^glyph_owner$)"),
    ("where on the staff", r"(^notehead_position$|^half_note_head_place$|^pitch$|_staff_position$|^accidental$)"),
    ("how long", r"(^duration$|^stem_value$|^stem_direction$|^event$|^voices$|^unison_voices$|^onset_column$|^tuplet_ratio$)"),
    ("the staff's clef, key and meter", r"^(clef|key_signature|key_change|system_key|part_key|meter)$"),
    ("what the bar says", r"^(dynamic|direction|marking)$"),
    ("how the page is laid out", r"^(instrument|part_name|slot_index|staff_ordinal|staff_group|part_partition|group_symbol|system_membership|"
                                 r"system_staff_count|measure_partition|movement_spans|endings|repeat_barline|printed_bar_number)$"),
)
_Q_RE = tuple((name, re.compile(pat)) for name, pat in QUESTIONS)
OTHER_QUESTION = "another question"


def question_of(quantity: str) -> str:
    for name, rx in _Q_RE:
        if rx.search(quantity or ""):
            return name
    return OTHER_QUESTION


#: The kinds of mark, as the page names them, from the exporter's own families (`export.FAMILIES`, longest prefix wins) -- never a second
#: class table. A detector class no family claims is named by what it is used for.
KIND_WORDS = {"note": "note", "rest": "rest", "accidental": "sign (sharp, flat, natural)", "slur": "slur box", "tie": "tie box",
              "dynamic": "dynamic", "wedge": "hairpin", "articulation": "articulation", "dot": "dot", "fermata": "fermata",
              "ornament": "ornament", "direction": "word", "clef": "clef", "key": "key signature", "time": "meter", "tuplet": "tuplet"}
#: detector classes no family claims: what the box is for (first prefix that matches, lower-cased)
STRUCTURE = (("stem", "stem"), ("beam", "beam"), ("flag", "flag"), ("ledger", "ledger line"), ("barline", "barline"), ("brace", "brace or bracket"),
             ("bracket", "brace or bracket"), ("staff", "staff"), ("arpeggiato", "arpeggio line"), ("repeat", "repeat sign"),
             ("segno", "repeat sign"), ("coda", "repeat sign"), ("ottava", "octave line"), ("keyboardpedal", "pedal"), ("caesura", "break mark"),
             ("breath", "break mark"), ("string", "string mark"), ("fingering", "number"), ("text", "word"), ("rehearsal", "word"))
INK_MARK = "mark found from ink (no box)"
_FAMILY_CACHE: Dict[str, str] = {}


def kind_of_class(cls: Optional[str]) -> str:
    """The kind of mark a detector class is, through the exporter's own class router."""
    if not cls:
        return INK_MARK
    if cls in _FAMILY_CACHE:
        return _FAMILY_CACHE[cls]
    out = None
    try:
        from . import export as X
        for fam in X.FAMILIES:
            if X._claims(fam, cls):
                out = KIND_WORDS.get(fam, fam)
                break
    except Exception:       # the vocabulary still works with no exporter to ask (a test with a bare account)
        out = None
    if out is None:
        low = cls.lower()
        out = next((word for pre, word in STRUCTURE if low.startswith(pre)), "other box (%s)" % cls)
    _FAMILY_CACHE[cls] = out
    return out


#: A non-glyph decision's kind, from its question.
PLACE_KIND = {"the staff's clef, key and meter": "clef, key, meter", "what the bar says": "the bar's dynamic and words",
              "how the page is laid out": "page layout", "how long": "the bar's rhythm", "what it is": "the bar itself",
              "whose it is": "the bar's ink", "tie or slur": "tie or slur (page)", "where on the staff": "pitch (place)"}

_STAGE_CACHE: Dict[str, str] = {}


def stage_of(decider: Optional[str]) -> str:
    """Which layer wrote a decision: `trace.stage_of_decider` (derived from the registries). A decider no registry names is asked of the
    adjudicators' own modules (the reconcile passes run inside ADJUDICATE and stamp their function name); else UNATTRIBUTED, counted by name."""
    d = decider or ""
    if d in _STAGE_CACHE:
        return _STAGE_CACHE[d]
    try:
        from . import trace as T
        st = T.stage_of_decider(d)
        if st == "UNATTRIBUTED":
            import importlib
            import pkgutil
            from . import adjudicators as AJ
            for m in pkgutil.iter_modules(AJ.__path__):
                if hasattr(importlib.import_module(AJ.__name__ + "." + m.name), d):
                    st = "ADJUDICATE"
                    break
    except Exception:
        st = "INFER" if d.startswith("infer:") else "UNATTRIBUTED"
    _STAGE_CACHE[d] = st
    return st


def _direction(prior: Optional[Mapping[str, Any]], now: Mapping[str, Any]) -> str:
    """How a later decision moved the one it replaces -- the classes of `trace._direction`, never netted."""
    if prior is None:
        return "prior_row_absent"
    po, no = prior.get("outcome"), now.get("outcome")
    if po == "abstained" and no != "abstained":
        return "filled_an_abstention"
    if po == "narrowed" and no == "decided":
        return "collapsed_a_narrowing"
    if no == "abstained" and po != "abstained":
        return "withdrew_an_answer"
    if prior.get("value") == now.get("value"):
        return "restated_same_value"
    return "changed_the_value"


_IS_NOT = re.compile(r"_is_not_an?_")
#: the events of the deciding layers, by (layer, how the step moved the answer)
_MOVED = {"changed_the_value": "changed", "restated_same_value": "confirmed", "filled_an_abstention": "filled a gap",
          "collapsed_a_narrowing": "settled a narrowing", "withdrew_an_answer": "withdrew", "prior_row_absent": "supplied"}
EVENTS: Dict[str, Tuple[str, ...]] = {
    "BOXES": ("box drawn", "second look: box drawn", "second look: not let in"),
    "GATHER": ("read", "looked, could not say", "found from ink, no box"),
    "ADJUDICATE": ("kept", "refused as something else", "decided", "narrowed to candidates", "left open", "decided again", "never asked"),
    "EVALUATE": ("supplied", "changed", "confirmed", "filled a gap", "settled a narrowing", "withdrew", "silent"),
    "INFER": ("chose among candidates", "filled a gap", "supplied", "changed a decided answer", "left open"),
    "EXPORT": ("written plain", "written blue", "written, its bar carries a red mark", "written as a not-printed copy",
               "not written: written through another box, or the ink is another mark's", "not written: its bar carries a red mark",
               "given to a note that is written", "not written: NOTHING at its place says so",
               "used by another mark's reading, never a mark of its own", "end not known",
               "not written: the reason is filed", "not written: no reason on record"),
}
#: round 1's words for two ends (an account of format 1 is brought to today's words when it is loaded)
_OLD_END = {"not a note or rest of its own: given to a note that is written (DERIVED)": EVENTS["EXPORT"][6],
            "end not known: the read kept no written file": EVENTS["EXPORT"][9]}
#: the ends that mean "this mark is not in the written file and stands for itself" (what is LEFT on a page)
LEFT_ENDS = (EVENTS["EXPORT"][5], EVENTS["EXPORT"][7], EVENTS["EXPORT"][10], EVENTS["EXPORT"][11])

#: INK OR BOX, for every value an account row records (CLAUDE.md 4.9: a box only says where to look; the answer is read from the ink). The
#: account READS nothing off the page itself: it repeats what each layer filed, and says here what kind of thing each field is.
SAYS = {
    "k": "record -- the mark's key in the record (a box's number, or `arc/<page>/<n>` for a curve the page pass traced); a name, never a reading",
    "arc / witness_of": "record -- a curve the page pass traced from the page's INK (GATHER `cv_page_arcs`); `arc.ends` are the two notes ADJUDICATE bound it to and "
                        "`arc.witnesses` / `witness_of` the detector's arc boxes ADJUDICATE says stand on it, as that decision filed them",
    "box": "box -- where the mark was boxed on the page (the detector's box, or the ink cluster a reader measured for a mark with no box); it only says where to look",
    "cls / conf / by": "box -- the detector's (or the second look's) name for the box and how sure it was; never a reading of the mark",
    "kind": "box for a boxed mark (the kind is the box's class, through the exporter's class table); ink for a mark found from ink with no box (named by the GATHER reading that found it)",
    "pl": "box -- the page, system, staff and bar the mark was boxed in (a note may be WRITTEN in another bar or staff: `end` says where)",
    "g / gd": "record -- which GATHER readers filed a reading of it, and which looked and could not say (counts; the readings themselves stay in the record)",
    "s[].v": "record -- the decision's value as the layer filed it; `s[].src` says ink, box or both-box-decides where the decision's own reason word says which "
             "(`provenance.REGISTRY`); a step with no `src` is UNSAID: the record does not say whether ink or a box answered",
    "cons / ink": "record -- the decisions whose evidence lists name this mark; the ink strokes ADJUDICATE gave it",
    "end / why / eb": "record -- what the exporter (or the layer named in `eb`) filed that it did with the mark; read from no ink and no box. Two ends rest on a BOX test and say so in "
                      "`why`: 'a written note stands on the same place (boxes overlap)' and a second box of one mark",
    "said": "file -- whether the written file itself carries a red mark in the bar the mark was boxed in",
    "compare: pairing": "box -- two reads' marks are paired by their boxes standing on the same place (`judged.boxes_overlap`); it identifies, it reads nothing",
}


def event_of(step: Mapping[str, Any]) -> str:
    """One decision as its event word (see `EVENTS`)."""
    st, o, d = step.get("st"), step.get("o"), step.get("d")
    if st == "ADJUDICATE":
        if d:
            return "decided again"
        if o == "decided" and _IS_NOT.search(step.get("q") or ""):
            return "refused as something else" if step.get("v") in (True, "True", "true") else "kept"
        return {"decided": "decided", "narrowed": "narrowed to candidates", "abstained": "left open"}.get(o, str(o))
    if st == "EVALUATE":
        if d:
            return _MOVED.get(d, d)
        return {"decided": "supplied", "abstained": "silent", "narrowed": "settled a narrowing"}.get(o, str(o))
    if st == "INFER":
        if d == "collapsed_a_narrowing":
            return "chose among candidates"
        if d == "filled_an_abstention":
            return "filled a gap"
        if d in ("changed_the_value", "withdrew_an_answer"):
            return "changed a decided answer"
        if d == "restated_same_value":
            return "chose among candidates"
        return "supplied" if o == "decided" else "left open"
    return "%s: %s" % (st, o)


# ───────────────────────────── 2. reading a finished read ─────────────────────────────

_GLYPH = re.compile(r"^glyph/(-?\d+)/(\d+)/(\d+)/(\d+)/(\d+)$")
_PLACE = re.compile(r"^(cell|staff|system|page)/(-?\d+)(?:/(\d+))?(?:/(\d+))?(?:/(\d+))?$")
#: A glyph ordinal at or above this is not a detector box: ink a reader measured itself (`record.py`: the offset ordinals).
INK_ORDINAL = 90000
#: GATHER rows that describe the box itself, not a reading of the mark
BOX_ROWS = ("glyph_box", "glyph_conf")
#: GATHER rows that are the ink map beneath the marks (counted as ink, never as a mark)
INK_ROWS = ("stroke", "page_stroke", "page_mark", "page_mark_owner", "ink", "cell_ink_pieces", "glyph_strokes", "mark_group")


def place_of(subject: str) -> List[Optional[int]]:
    """[page, system, staff, cell] of a subject; None where the subject has no such part."""
    m = _GLYPH.match(subject or "")
    if m:
        return [int(m.group(i)) for i in (1, 2, 3, 4)]
    m = _PLACE.match(subject or "")
    if not m:
        return [None, None, None, None]
    nums = [int(x) for x in m.groups()[1:] if x is not None]
    return (nums + [None] * 4)[:4]


def _short(v: Any, n: int = 80) -> Any:
    if v is None or isinstance(v, (bool, int, float)):
        return v
    if isinstance(v, dict) and ("beats" in v or "written" in v):      # a length: its numbers, not the first 80 characters of its json
        v = {k: v[k] for k in ("beats", "written", "dots", "is_rest", "measure_rest") if v.get(k) is not None}
    s = v if isinstance(v, str) else json.dumps(v, default=str, sort_keys=True)
    return s if len(s) <= n else s[:n] + "..."


def _open(path: Any):
    p = str(path)
    return gzip.open(p, "rt") if p.endswith(".gz") else open(p)


def load_rows(path: Any) -> Dict[str, Any]:
    """A read's rows: `{observations, abstentions, verdicts, [consulted], [strokes], [provenance]}` from a rows dump, a Probe-CW trace dump or a
    whole `.record.json` (its `record` key)."""
    with _open(path) as fh:
        d = json.load(fh)
    r = d.get("record", d) if isinstance(d, dict) else d
    out = {k: r.get(k) or [] for k in ("observations", "abstentions", "verdicts")}
    for k in ("consulted", "strokes", "arc_runs", "provenance", "tree", "mode", "pages"):
        if d.get(k) is not None:
            out[k] = d[k]
    return out


def boxes_of(observations: Iterable[Mapping[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """`{glyph subject: {box, cls, by, conf}}`: the detector's box where one was drawn, else the first row carrying the ink's own page box."""
    out: Dict[str, Dict[str, Any]] = {}
    spare: Dict[str, Dict[str, Any]] = {}
    for o in observations:
        det = o.get("detail") if isinstance(o.get("detail"), dict) else {}
        bb = det.get("bbox_page_px")
        s = o.get("subject")
        if o.get("quantity") == "glyph_box":
            v = o.get("value")
            out[s] = dict(box=[round(float(x), 1) for x in bb] if bb else None, cls=v[0] if isinstance(v, (list, tuple)) and v else None,
                          by=o.get("reader"), conf=o.get("score"))
        elif bb and s not in spare and isinstance(bb, (list, tuple)) and len(bb) == 4:
            spare[s] = dict(box=[round(float(x), 1) for x in bb], cls=None, by=o.get("reader"), conf=None)
    for s, b in spare.items():
        out.setdefault(s, b)
    return out


def boxes_from_mini(path: Any) -> Dict[str, Dict[str, Any]]:
    """The same, streamed from a `.mini-record.json` (its `observations` are the read's `glyph_box` rows)."""
    from . import judged as J
    return boxes_of(J.iter_array(pathlib.Path(path), "observations"))


# ───────────────────────────── 3. the written file ─────────────────────────────

_NOTE = re.compile(r'<note\b([^>]*)>(.*?)</note>', re.S)
_ATTR = re.compile(r'(\w[\w:-]*)="([^"]*)"')
_MEASURE = re.compile(r"<measure\b.*?</measure>", re.S)
_RG = re.compile(r'rg="(?:glyph|cell)/(-?\d+)/')
_GUESS = re.compile(r'reengrave:guessed (\{.*?\})\s*</other-(?:notation|direction)>', re.S)


def written_of(xml: str) -> Dict[str, Any]:
    """What the written file says of each stamped note or rest: `{glyph key: {blue, copy, rest, rules}}` (`rules` = the (stage, rule) of the
    guesses its blue mark records), every blue mark of the file by the layer and rule that made it, and each bar's red words by place."""
    from . import bar_truth as BT
    from xml.sax.saxutils import unescape
    notes: Dict[str, Dict[str, Any]] = {}
    no_mark: collections.Counter = collections.Counter()     # written with no box or ink mark behind it: what the exporter itself supplies
    page_at: Dict[int, Optional[int]] = {}                   # a note's offset in the file -> the page of its bar (from the bar's own stamps)
    for mm in _MEASURE.finditer(xml):
        stamps = _RG.findall(mm.group(0))
        pg = int(stamps[0]) if stamps else None
        for m in _NOTE.finditer(mm.group(0)):
            page_at[mm.start() + m.start()] = pg
    for m in _NOTE.finditer(xml):
        attrs = dict(_ATTR.findall(m.group(1)))
        rg = attrs.get("rg")
        body = m.group(2)
        if not rg or not rg.startswith("glyph/"):
            if attrs.get("print-object") != "no":
                what = ("a whole-bar rest" if 'measure="yes"' in body else "a rest") if "<rest" in body else "a note"
                no_mark[(what, "blue" if (attrs.get("color") or "").upper() == BLUE else "plain", "stamped with its bar" if rg else "no stamp",
                         page_at.get(m.start()))] += 1
            continue
        rules: List[List[str]] = []
        for g in _GUESS.finditer(body):
            try:
                j = json.loads(unescape(g.group(1), {"&quot;": '"'}))
            except ValueError:
                continue
            for one in [j] + list(j.get("also") or []):
                rules.append([str(one.get("stage")), str(one.get("rule")), str(one.get("quantity"))])
        cur = notes.get(rg)
        new = dict(blue=(attrs.get("color") or "").upper() == BLUE, copy=attrs.get("print-object") == "no", rest="<rest" in body, rules=rules)
        if cur is None or (cur["copy"] and not new["copy"]):
            notes[rg] = new
    blue: collections.Counter = collections.Counter()
    for g in _GUESS.finditer(xml):
        try:
            j = json.loads(unescape(g.group(1), {"&quot;": '"'}))
        except ValueError:
            blue[("?", "unreadable stamp")] += 1
            continue
        blue[(str(j.get("stage")), str(j.get("rule")))] += 1
    w = BT.read_written(xml)
    red = {"%d/%d/%d/%d" % k: list(b.get("red_marks") or []) for k, b in w.bars.items() if b.get("red_marks")}
    return dict(notes=notes, blue_by_stage_rule=[[s, r, n] for (s, r), n in sorted(blue.items(), key=lambda kv: (-kv[1], kv[0]))],
                blue_elements=xml.count('color="%s"' % BLUE), red_words=red, bars=len(w.bars), pages=sorted(w.pages),
                no_mark=[list(k) + [n] for k, n in sorted(no_mark.items(), key=lambda kv: str(kv[0]))],
                red_word_count=sum(len(v) for v in red.values()))


# ───────────────────────────── 4. building the account ─────────────────────────────

#: The exporter's fates that mean "in the file".
WRITTEN_FATES = ("written", "written_relocated")
#: a refusal reason that itself says whose ink it is
_ANOTHERS = re.compile(r"(claimed_by:|duplicate|_twin|is_a_beam_piece|is_the_beam_at_a_stems_end|is_the_flag_at_a_stems_end|less_than_half_a_heads_ink|is_a_dot|on_a_read_meter|on_a_dynamic_letter|belongs_to_a_nearer_staff|"
                       r"stacked_head_duplicate|ink_is_a_staff_line|is_a_key_signature_marker|one_ink_absorbed|on_a_rest|is_a_rest_shape|"
                       r"replaced_by_page_arc|accidentals_ink|flag_of_a_stem|stroke_into_a_head|head_cut_piece|inside_the_staff|on_a_staff_line|"
                       r"is_an_arc_tail|tremolo_slash|ink_is_a_whole_rest|claimed_by_another_class|in_the_header|ink_already_read_as_a_glyph)")
#: kinds whose box is evidence for another mark's reading and never a written element of its own
EVIDENCE_KINDS = frozenset({"stem", "beam", "flag", "ledger line", "barline", "brace or bracket", "staff", "dynamic", "clef", "key signature",
                            "meter", "number", "tuplet"})
#: a mark with no detector box is named by the GATHER reading that found it (first that matches); ink no such reader names is INK, not a mark
INK_FOUND_KIND = (("wedge_box", "hairpin"), ("direction_word", "word"), ("accidental_staff_position", "sign (sharp, flat, natural)"),
                  ("unboxed_rest_shape", "ink looked at for a rest"))
#: the decision that gives each kind of mark to its note (its value names the note's glyph where it names one)
NOTE_OWNER = {"sign (sharp, flat, natural)": "accidental_owner", "articulation": "articulation_owner", "fermata": "fermata_owner",
              "ornament": "ornament_owner", "dot": "dot_role", "hairpin": "wedge_anchor"}
ARC_KINDS = ("tie", "slur")
ARC_BOXES = ("tie box", "slur box")
CURVE = "curve (tie or slur not read)"


def pseudo_fate(t: Mapping[str, Any]) -> Tuple[Optional[str], bool]:
    """(the exporter's own name for why a head or rest box is not written, said by the RECORD?) for a read that kept no `fates`: the refusal
    verdict as `export._drop` prefixes it (`not_a_notehead:<reason>` / `not_a_rest:<reason>`), else the length's own refusal. (None, False)
    where the record does not say: cannot tell stays cannot tell."""
    for x in t["s"]:
        if x["o"] == "decided" and _IS_NOT.search(x["q"] or "") and x["v"] in (True, "True", "true"):
            return "not_a_%s:%s" % (x["q"].split("_is_not_a")[0], x["why"]), True
    last = next((x for x in reversed(t["s"]) if x["q"] == "duration"), None)
    if last is not None and last["o"] != "decided":
        if last["why"] == "owned_by_another_staff":
            return "owned_by_another_staff", True
        return ("rest_" if t["kind"] == "rest" else "") + "duration_" + last["o"], True
    return None, False


def _route(reason: Optional[str]) -> bool:
    """Is a not-written reason BOOKKEEPING -- the ink is another mark's, or a second box of one mark? `counted_marks.fate_group` first (the
    census of ROADMAP 2.316), then the reason word itself. A reason neither names is not bookkeeping."""
    if not reason:
        return False
    try:
        from . import counted_marks as CM
        if CM.fate_group(reason) in ("duplicate", "non_note"):
            return True
    except Exception:
        pass
    return bool(_ANOTHERS.search(reason))


def build(rows: Mapping[str, Any], boxes: Optional[Mapping[str, Mapping[str, Any]]] = None, xml: Optional[str] = None,
          report: Optional[Mapping[str, Any]] = None, fates: Optional[Mapping[str, str]] = None, pages: Optional[Iterable[int]] = None,
          source: Optional[Mapping[str, Any]] = None, arc_runs: Optional[Mapping[str, Sequence[Mapping[str, Any]]]] = None,
          filing: Any = None) -> Dict[str, Any]:
    """The account of one read. `rows` = `load_rows`, or the read's own record (`result["record"]`); `boxes` = `boxes_of` (default: from the
    rows themselves). THE WIRED WAY (every read, ROADMAP 2.656 r2): `filing` = what the exporter filed while it wrote (`mark_ends.Filing`,
    `export.to_musicxml(result, filing=...)`): every end is then the filed one, by the layer that filed it. THE OLD WAY (a saved read with
    no filing, `layers build`): `xml` = the TRACED written file, `fates` = the placer's own (optional); what such a read did not keep is said,
    not guessed. `report` = the exporter's report; `arc_runs` = `{page subject: the runs of its page_arc_binding verdict}` (default: read off
    the rows where the verdict's detail was kept). `pages` keeps those pages only."""
    want = set(int(p) for p in pages) if pages is not None else None
    obs, abst, verd = rows.get("observations") or [], rows.get("abstentions") or [], rows.get("verdicts") or []
    boxes = dict(boxes) if boxes is not None else boxes_of(obs)
    F = filing.to_json() if hasattr(filing, "to_json") else filing
    wr = written_from_filing(F) if F is not None else (written_of(xml) if xml else None)
    by_id = {v["id"]: v for v in verd}
    consulted = rows.get("consulted")
    consulted_whole = consulted is not None
    if consulted is None:           # a dump that kept (some of) the evidence lists: derive what it can
        sub_of = {x["id"]: x["subject"] for key in (obs, abst, verd) for x in key}
        consulted = {}
        for v in verd:
            for i in list(v.get("considered") or ()) + list(v.get("used") or ()):
                s = sub_of.get(i)
                if s is not None and s != v["subject"]:
                    consulted.setdefault(s, [])
                    if v["quantity"] not in consulted[s] and len(consulted[s]) < 8:
                        consulted[s].append(v["quantity"])

    def keep(subject: str) -> bool:
        return want is None or place_of(subject)[0] in want or place_of(subject)[0] is None

    things: Dict[str, Dict[str, Any]] = {}
    places: Dict[str, Dict[str, Any]] = {}
    gather: collections.Counter = collections.Counter()          # (reader, quantity, "read" | reason)
    door: collections.Counter = collections.Counter()            # (reader, reason): a box proposed and not let in
    ink: collections.Counter = collections.Counter()
    found_by: Dict[str, List[str]] = collections.defaultdict(list)

    def thing(s: str) -> Optional[Dict[str, Any]]:
        if not _GLYPH.match(s):
            return None
        t = things.get(s)
        if t is None:
            b = boxes.get(s) or {}
            cls = b.get("cls")
            t = things[s] = dict(k=s, pl=place_of(s), cls=cls, kind=kind_of_class(cls) if cls is not None else INK_MARK, box=b.get("box"),
                                 by=b.get("by") if cls is not None else None,
                                 conf=round(float(b["conf"]), 3) if b.get("conf") is not None else None, g={}, gd={}, s=[])
        return t

    for o in obs:
        s, q = o.get("subject") or "", o.get("quantity")
        if not keep(s):
            continue
        pg = place_of(s)[0]
        gather[(o.get("reader"), q, "read", pg)] += 1
        if q in INK_ROWS:
            ink[(q, pg)] += 1
            continue
        t = thing(s)
        if t is None or q in BOX_ROWS:
            continue
        t["g"][o.get("reader")] = t["g"].get(o.get("reader"), 0) + 1
        if t["cls"] is None:
            found_by[s].append(q)
    for a in abst:
        s, q = a.get("subject") or "", a.get("quantity")
        if not keep(s):
            continue
        if q == "glyph_box":
            door[(a.get("reader"), a.get("reason"), place_of(s)[0])] += 1
            continue
        gather[(a.get("reader"), q, a.get("reason"), place_of(s)[0])] += 1
        t = things.get(s)
        if t is not None:
            key = "%s: %s" % (a.get("reader"), a.get("reason"))
            t["gd"][key] = t["gd"].get(key, 0) + 1

    def step(v: Mapping[str, Any]) -> Dict[str, Any]:
        st = dict(st=stage_of(v.get("decider")), q=v.get("quantity"), o=v.get("outcome"), by=v.get("decider"), why=v.get("reason"),
                  v=_short(v.get("value")))
        src = src_of(v.get("quantity"), v.get("reason")) if v.get("outcome") == "decided" else None
        if src:
            st["src"] = src
        c = v.get("candidates")
        if c:
            st["nc"] = len(c) if isinstance(c, (list, tuple, dict)) else 1
        if v.get("margin") is not None:
            st["m"] = v.get("margin")
        if v.get("supersedes"):
            p = by_id.get(v["supersedes"])
            st["d"] = _direction(p, v)
            if p is not None:
                st["was"] = [stage_of(p.get("decider")), p.get("outcome"), _short(p.get("value"))]
        return st

    runs_of: Dict[str, Sequence[Mapping[str, Any]]] = dict(arc_runs or rows.get("arc_runs") or {})
    for v in sorted(verd, key=lambda r: r["id"]):
        s = v.get("subject") or ""
        if not keep(s):
            continue
        if v.get("quantity") == "page_arc_binding" and s not in runs_of:
            det = v.get("detail") if isinstance(v.get("detail"), dict) else {}
            if isinstance(det.get("runs"), list):
                runs_of[s] = det["runs"]
        t = thing(s)
        if t is not None:
            t["s"].append(step(v))
            continue
        key = "%s#%s" % (s, v.get("quantity"))
        p = places.get(key)
        if p is None:
            p = places[key] = dict(k=s, q=v.get("quantity"), pl=place_of(s),
                                   kind=PLACE_KIND.get(question_of(v.get("quantity")), "another decision"), s=[])
        p["s"].append(step(v))

    # a mark with no box is named by the reading that found it; ink no such reading names is counted as INK, never as a mark
    for s in [s for s, t in things.items() if t["cls"] is None]:
        t = things[s]
        qs = found_by.get(s) or []
        kind = next((word for q, word in INK_FOUND_KIND if q in qs), None)
        if kind is None and not t["s"]:
            for q in set(qs) or {"(only a reader that could not say)"}:
                ink[("ink read by: " + q, t["pl"][0])] += 1
            del things[s]
            continue
        t["kind"] = kind or INK_MARK

    # the page's curves: one thing per run of the page pass (a curve is read once, from its ink; a tie / slur box only witnesses it)
    witness_of: Dict[str, str] = {}
    for psub, runs in runs_of.items():
        if not keep(psub):
            continue
        pg = place_of(psub)[0]
        for r in runs:
            key = "arc/%s/%s" % (pg, r.get("ordinal"))
            ends = [r.get("start") or (r.get("left") or {}).get("head"), r.get("stop") or (r.get("right") or {}).get("head")]
            near = [e for e in ends if isinstance(e, str)] + [w for w in (r.get("witnesses") or ()) if isinstance(w, str)]
            bx = [boxes[e]["box"] for e in near if e in boxes and boxes[e].get("box")]
            box = [min(b[0] for b in bx), min(b[1] for b in bx), max(b[2] for b in bx), max(b[3] for b in bx)] if bx else None
            home = place_of(near[0]) if near else [pg, None, None, None]
            ok = r.get("status") == "written"
            t = things[key] = dict(k=key, pl=home, cls=None, kind=r.get("kind") if r.get("kind") in ARC_KINDS else CURVE, box=box, by=None, conf=None,
                                   g={"cv_page_arcs": 1}, gd={}, arc=dict(ends=ends, witnesses=list(r.get("witnesses") or ())[:6], row=r.get("row")),
                                   s=[dict(st="ADJUDICATE", q="page_arc_binding", o="decided" if ok else "abstained", by="adjudicate_page_arc_binding",
                                           why=(r.get("rule") if ok else r.get("why")) or "?", v=_short("%s %s -> %s" % (r.get("kind"), ends[0], ends[1])))])
            for w in r.get("witnesses") or ():
                witness_of.setdefault(w, key)

    # ink strokes, where the read kept ADJUDICATE's stroke owners
    strokes = [x for x in (rows.get("strokes") or []) if keep(x[0])]
    stroke_census: collections.Counter = collections.Counter()
    owned_by: Dict[str, int] = collections.Counter()
    for _cell, _k, state, fam, owners in strokes:
        stroke_census[(state or "?", fam or "-", place_of(_cell)[0])] += 1
        for osub in owners or ():
            owned_by[osub] += 1

    # the END of every thing
    fates = dict(fates) if fates else None
    red = (wr or {}).get("red_words") or {}
    grid = None
    if wr is not None:
        from . import counted_marks as CM
        grid = CM._Grid()
        for s, t in things.items():
            if s in wr["notes"] and not wr["notes"][s]["copy"] and t["box"] and t["pl"][0] is not None:
                grid.add(t["pl"][0], s, t["box"])
    for s, t in things.items():
        t["cons"] = sorted(consulted.get(s) or [])
        if owned_by.get(s):
            t["ink"] = owned_by[s]
        if s in witness_of:
            t["witness_of"] = witness_of[s]
        if F is not None:
            t["end"], t["why"], t["eb"], t["said"] = _end_wired(t, s, F, wr, grid)
        else:
            t["end"], t["why"] = _end_of(t, s, wr, fates, red, things, grid)
    if wr is not None:      # a second box of one mark: another box of the same kind on the same place is given to a written note (a BOX test)
        from . import counted_marks as CM
        E = EVENTS["EXPORT"]
        given = CM._Grid()
        for s, t in things.items():
            if t["end"] == E[6] and t["box"] and t["pl"][0] is not None and "arc" not in t:
                given.add(t["pl"][0], s, t["box"])
        for s, t in things.items():
            if t["end"] in (E[5], E[7], E[10], E[11]) and t["box"] and "arc" not in t and t["kind"] not in ("note", "rest"):
                if any(things[k2]["kind"] == t["kind"] and _overlap(t["box"], b2) for k2, b2 in given.near(t["pl"][0], t["box"])):
                    t["end"], t["why"] = E[4], "another box of the same kind on the same place (boxes overlap) is given to a written note (%s)" % t["why"]
                    if F is not None:
                        t["eb"] = "the account: a box test"
    if F is not None:       # a decision on a bar that the exporter wrote under the bar's own key (a whole rest the search found)
        for pl_ in places.values():
            n_ = F["notes"].get(pl_["k"])
            rows_ = F["marks"].get(pl_["k"])
            if n_ is not None:
                pl_["end"] = E[3] if n_["copy"] else E[1] if n_["blue"] else E[0]
                pl_["eb"] = "EXPORT: %s" % (rows_[0][2] if rows_ else "_part_xml")
    acct = dict(format=FORMAT, source=dict(source or {}), pages=sorted(want) if want is not None else sorted({t["pl"][0] for t in things.values() if t["pl"][0] is not None}),
                things=list(things.values()), places=list(places.values()),
                gather=[[r, q, w, pg, n] for (r, q, w, pg), n in sorted(gather.items(), key=lambda kv: (str(kv[0]), kv[1]))],
                door=[[r, w, pg, n] for (r, w, pg), n in sorted(door.items(), key=lambda kv: str(kv[0]))],
                ink=dict(rows=[[q, pg, n] for (q, pg), n in sorted(ink.items(), key=lambda kv: str(kv[0]))],
                         strokes=[[st_, fam, pg, n] for (st_, fam, pg), n in sorted(stroke_census.items(), key=lambda kv: str(kv[0]))], kept=bool(strokes)),
                written=None if wr is None else {k: wr[k] for k in ("blue_by_stage_rule", "blue_elements", "red_words", "bars", "pages", "red_word_count", "no_mark")},
                kept=dict(fates=fates is not None, report=report is not None, written_file=wr is not None, consulted_whole=consulted_whole,
                          strokes=bool(strokes), arc_runs=bool(runs_of), filing=F is not None))
    if F is not None:
        acct["says"] = dict(SAYS)
        acct["export"] = dict(decisions=[d for d in F["decisions"] if want is None or place_of(d[1] or "")[0] in want or place_of(d[1] or "")[0] is None],
                              staves=F.get("staves") or {}, problems=F.get("problems") or {}, outside=F.get("outside") or {},
                              bars=len(F["bars"]), bars_red=sum(1 for b in F["bars"].values() if b["red"] and not b["doubled"]),
                              supplied=sum(b["own"] for b in F["bars"].values() if not b["doubled"]))
    if report is not None:
        acct["report"] = report_counters(report)
    return acct


_BY_REASON: Optional[Dict[str, Mapping[str, str]]] = None


def src_of(quantity: Optional[str], reason: Optional[str]) -> Optional[str]:
    """ink | box | both-box-decides for a DECIDED answer whose own reason word says which (`provenance.REGISTRY`, the entries read by
    reason); None where the record does not say (UNSAID -- never counted as ink)."""
    global _BY_REASON
    if _BY_REASON is None:
        try:
            from . import provenance as P
            _BY_REASON = {e.row: e.values for e in P.REGISTRY if e.word == "reason" and e.row and e.values}
        except Exception:
            _BY_REASON = {}
    return (_BY_REASON.get(quantity or "") or {}).get(reason or "")


def written_from_filing(F: Mapping[str, Any]) -> Dict[str, Any]:
    """`written_of`'s answer, from what the exporter filed as it closed each bar (no traced file, no stamp left in any file): each note of
    the file by its mark's key, each bar's red words by its exact place, the blue marks by layer and rule, what the exporter supplied."""
    notes = F["notes"]
    blue: collections.Counter = collections.Counter()
    for n in notes.values():
        if n["rules"]:
            blue[(n["rules"][0][0], n["rules"][0][1])] += 1
    for d in F["decisions"]:
        if d[2] == "written blue (a word or mark of the bar)":
            blue[("EXPORT", d[0])] += 1
    own: collections.Counter = collections.Counter()
    for k, b in F["bars"].items():
        if b["own"] and not b["doubled"]:
            own[("a note or rest", "any colour", "its bar is known", int(k.split("/")[0]))] += b["own"]
    red = {k: list(b["red"]) for k, b in F["bars"].items() if b["red"] and not b["doubled"]}
    return dict(notes=notes, blue_by_stage_rule=[[s_, r_, n] for (s_, r_), n in sorted(blue.items(), key=lambda kv: (-kv[1], kv[0]))],
                blue_elements=sum(b["blue"] for b in F["bars"].values()), red_words=red, bars=len(F["bars"]),
                pages=sorted({int(k.split("/")[0]) for k in F["bars"]}),
                no_mark=[list(k) + [n] for k, n in sorted(own.items(), key=lambda kv: str(kv[0]))],
                red_word_count=sum(len(v) for v in red.values()))


def _word_in_bar(word: str, says: Iterable[str]) -> bool:
    """Is the word a letter was filed to among the words the FILE holds in that bar (`mark_ends` read them off the bar's own written lines)?
    A dynamic is written as its own sign or its letters (`dynamic p`, `dynamic sf`), as the blue word `dyn.`, or inside a longer word the
    text reader read it in (`words p cresc.`)."""
    for x in says:
        if x == "dynamic " + word or (word == "dyn." and x.startswith("words dyn.")):
            return True
        if x.startswith("words ") and word in x[6:].replace(".", " ").split():
            return True
    return False


def _end_wired(t: Dict[str, Any], s: str, F: Mapping[str, Any], wr: Mapping[str, Any], grid: Any = None) -> Tuple[str, str, str, bool]:
    """(end, why, filed by, the file says so at its bar) of one mark, from what each layer FILED (ROADMAP 2.656 r2). Nothing is worked out
    here that a layer did not file: the exporter's own rows first (`mark_ends`), then the record's refusal or owner verdict (ADJUDICATE's
    reason, by its decider), then the evidence lists that name the mark. A mark none of them speaks of ends 'no reason on record'."""
    E = EVENTS["EXPORT"]
    from . import mark_ends as ME
    notes, bars, marks = F["notes"], F["bars"], F["marks"]
    own_bar = _bar_key(t["pl"])
    staff_key = "/".join(str(x) for x in t["pl"][:3])
    red_here = list((bars.get(own_bar) or {}).get("red") or [])
    held_staff = (F.get("staves") or {}).get(staff_key)
    said = bool(red_here) or bool(held_staff)
    key = "page_arc/%s" % t["arc"].get("row") if "arc" in t else s
    rows = marks.get(key) or []

    def not_written(why: str, by: str, bar: Optional[str] = None) -> Tuple[str, str, str, bool]:
        """A mark that stands for itself and is not in the file: red where a bar that says so is known, else its filed reason."""
        r = list((bars.get(bar) or {}).get("red") or []) if bar else red_here
        if r:
            return E[5], "%s | %s" % (why, r[0]), by, True
        if held_staff:
            return E[5], "%s | %s" % (why, held_staff), by, True
        return E[10], why, by, False

    n = notes.get(s)
    if n is not None:
        b_red = list((bars.get(n["bar"]) or {}).get("red") or [])
        if n["copy"]:
            return E[3], "", "EXPORT: _unison_copy_lines", bool(b_red)
        if n["blue"]:
            first = n["rules"][0] if n["rules"] else ["?", "?", "?"]
            return E[1], "%s: %s" % (first[0], first[1]), "EXPORT: _measure_events_xml", bool(b_red)
        return (E[2], b_red[0], "EXPORT: _measure_events_xml", True) if b_red else (E[0], "", "EXPORT: _measure_events_xml", False)

    def given_to(tg: Sequence[str], how: str, by: str) -> Optional[Tuple[str, str, str, bool]]:
        hit = [notes[x] for x in tg if x in notes]
        if hit:
            return E[6], "%s -> %s" % (how, "a blue note" if any(h["blue"] for h in hit) else "a written note"), by, said
        return None

    by_what: Dict[str, List[List[Any]]] = collections.defaultdict(list)
    for r in rows:
        by_what[r[0]].append(r)
    refusal = next((x for x in t["s"] if x["o"] == "decided" and _IS_NOT.search(x["q"] or "") and x["v"] in (True, "True", "true")), None)
    if t.get("witness_of") and t["kind"] in ARC_BOXES and "arc" not in t:
        # the detector's box round a curve the page pass read from its ink: the CURVE is the tie or slur (its own row says what became of it);
        # the box is its witness, whatever the exporter filed under the box's key for the curve it stands on
        how = next((r[1] for r in rows if r[0] in (ME.GIVEN, ME.REFUSED)), "")
        return (E[8], "witnesses a curve the page pass read%s" % (" (the exporter, of this box: %s)" % how if how else ""),
                "ADJUDICATE: adjudicate_page_arc_binding", said)
    g = (by_what.get(ME.GIVEN) or []) + [r for r in by_what.get(ME.USED) or [] if r[3]]
    if g:       # set on a note or rest (an accent, a pause, a hairpin's end, an arc's end), or part of its note's value (a dot that lengthens it)
        got = given_to([r[3] for r in g if r[3]], g[0][1], "EXPORT: %s" % g[0][2])
        if got is not None:
            return got
        tgt = next((r[3] for r in g if r[3]), None)
        tb = F["held"].get(tgt) if tgt else None
        return not_written("%s, given to %s which is not in the file%s" % (g[0][1], tgt, "" if tb else " (its bar was not written)"), "EXPORT: %s" % g[0][2], tb)
    if by_what.get(ME.USED):
        u = by_what[ME.USED][0]
        return E[8], u[1], "EXPORT: %s" % u[2], said
    drawn = next((r for r in by_what.get(ME.SPOT) or [] if r[2] == "_draw_seen_not_joined"), None)
    if drawn is not None:       # a curve seen and not joined IS in the file: a dashed blue curve, its kind left open
        return E[1], "EXPORT: %s" % drawn[1], "EXPORT: _draw_seen_not_joined", said
    if refusal is not None and not rows:      # refused as a mark of its kind and the exporter never touched it (a ledger line that is staff-line ink)
        by = "%s: %s" % (refusal["st"], refusal["by"])
        return (E[4], refusal["why"], by, said) if _route(refusal["why"]) else not_written("refused: %s" % refusal["why"], by)
    letter = (by_what.get(ME.IN_BAR) or [None])[-1]
    if letter is not None:      # a letter of a word the exporter put in a bar (a dynamic): is that word among the bar's own written lines?
        by = "EXPORT: %s" % letter[2]
        bar = letter[3][5:] if (letter[3] or "").startswith("cell/") else None
        b = bars.get(bar) if bar else None
        if b is None:
            return not_written("%s, in a bar that is not in the file" % letter[1], by, bar)
        named = ME._WORD_NAMED.search(letter[1] or "")
        word = named.group(1) if named else None
        if word is not None and _word_in_bar(word, b.get("says") or ()):
            b_red = list(b.get("red") or [])
            if "written blue" in letter[1]:
                return E[1], letter[1], by, bool(b_red)
            return (E[2], "%s | %s" % (letter[1], b_red[0]), by, True) if b_red else (E[0], letter[1], by, False)
        return (E[11], "%s: that word is not among the words the file holds in that bar (%s)" % (letter[1], ", ".join(b.get("says") or ()) or "none"),
                by, bool(b.get("red")))
    if t["kind"] == "dynamic" and not rows and F.get("letters_filed"):
        # a dynamic's letter the exporter filed with no word: the bar's reading looked at it and no written word names it. The decision counts
        # the letters it drops by reason (a duplicate, moved to another staff, inside a read word) and does not say which letter: nothing to repeat
        return (E[11], "no word of a written dynamic names it, and the decision that read the bar's dynamics does not say which letters it left out (it looked: %s)"
                % (", ".join(t["cons"][:3]) or "no decision names it"), "none", said)
    if t["kind"] in EVIDENCE_KINDS and t["cons"]:      # a mark never written as itself (a key's sign, a clef, a stem): the decisions that read it
        return E[8], ", ".join(t["cons"][:3]), "the record: the evidence lists of these decisions name it", said
    if t["kind"] == "ink looked at for a rest" and not rows:
        v = next((x for x in reversed(t["s"]) if x["q"] == "unboxed_ink_is_a_rest"), None)
        if v is None or v["o"] != "decided" or v["v"] not in (True, "True", "true"):
            return (E[4], "looked at for a rest and not read as one (%s)" % (v["why"] if v else "no decision"),
                    "%s: %s" % (v["st"], v["by"]) if v else "none", said)
    if by_what.get(ME.PLACED):       # put in a bar, and no note of the file carries its key
        pr = by_what[ME.PLACED][0]
        tb = F["held"].get(s)
        if tb is None and "arc" not in t and t["kind"] in ARC_BOXES + ("tie", "slur"):
            return not_written(pr[1] + "; no arc of the file is known to stand on it", "EXPORT: %s" % pr[2])
        end = not_written("placed in bar %s and not in the file" % (tb or "?"), "EXPORT: %s" % pr[2], tb)
        return end if end[0] == E[5] else (E[11], "placed by %s, and no note of the file carries it; its bar carries no red mark" % pr[2], "EXPORT: %s" % pr[2], False)
    if by_what.get(ME.SAME):
        r = by_what[ME.SAME][0]
        return E[4], "%s (boxes overlap; refused as: %s)" % (r[1], (by_what.get(ME.REFUSED) or [[None, "?"]])[0][1]), "EXPORT: %s (a box test)" % r[2], said
    if by_what.get(ME.REFUSED):
        r = by_what[ME.REFUSED][0]
        why, by = r[1], "EXPORT: %s" % r[2]
        # the decision of an earlier layer the exporter's refusal rests on, where the record holds one: the layer that KNEW
        oq_ = NOTE_OWNER.get(t["kind"])
        behind = refusal or next((x for x in reversed(t["s"]) if x["q"] in (oq_, "tie_pair", "duration", "page_arc_binding") and x["o"] != "decided"), None)
        if behind is not None:
            by = "%s, on %s: %s" % (by, behind["st"], behind["by"])
        if grid is not None and t["box"] and t["kind"] in ("note", "rest") and any(
                k2 != s and _overlap(t["box"], b2) for k2, b2 in grid.near(t["pl"][0], t["box"])):
            return E[4], "a written note or rest stands on the same place (boxes overlap; refused as: %s)" % why, "the account: a box test", said
        if _route(why) or _TWIN_WIRED.search(why):
            return E[4], why + (" (%s)" % r[3] if r[3] and _TWIN_WIRED.search(why) else ""), by, said
        sp = by_what.get(ME.SPOT)
        if sp:
            tb = sp[0][3][len("cell/"):] if sp[0][3] and str(sp[0][3]).startswith("cell/") else None
            end = not_written("%s; its word is filed at its spot: %s" % (why, sp[0][1]), by, tb)
            if end[0] == E[5]:
                return end
        if r[3]:
            tb = F["held"].get(r[3])
            if tb:
                return not_written("%s (%s)" % (why, r[3]), by, tb)
        return not_written(why, by)
    if by_what.get(ME.SPOT):
        r = by_what[ME.SPOT][0]
        tb = (F["held"].get(r[3]) or (str(r[3])[len("cell/"):] if str(r[3]).startswith("cell/") else None)) if r[3] else None
        return not_written("not written as itself; filed at its spot: %s" % r[1], "EXPORT: %s" % r[2], tb)

    # the exporter filed nothing of it: what the record's own decisions say
    if "arc" in t:
        st = t["s"][0]
        if st["o"] == "decided":        # bound at both ends by ADJUDICATE, and the exporter filed nothing of it: nobody says what became of it
            return ((E[5], "no reason on record: bound (%s) and the exporter filed nothing | %s" % (st["why"], red_here[0] if red_here else held_staff), "none", True)
                    if (red_here or held_staff) else (E[11], "bound (%s); the exporter filed nothing of it" % st["why"], "none", False))
        return not_written("the curve's ends are left open: %s" % st["why"], "ADJUDICATE: %s" % st["by"])
    if t["cons"]:
        return E[8], ", ".join(t["cons"][:3]), "the record: the evidence lists of these decisions name it", said
    oq = NOTE_OWNER.get(t["kind"])
    owner = next((x for x in reversed(t["s"]) if x["q"] == oq), None) if oq else None
    tp = owner or next((x for x in reversed(t["s"]) if x["q"] == "tie_pair"), None)
    if tp is not None and tp["o"] != "decided":
        why = "%s %s: %s" % (tp["q"], "left open" if tp["o"] == "abstained" else "narrowed", tp["why"])
        by = "%s: %s" % (tp["st"], tp["by"])
        return (E[4], why, by, said) if _route(tp["why"]) else not_written(why, by)
    kind_why = not_notation(t.get("cls")) if t["kind"] in EVIDENCE_KINDS else None      # only for a kind no writer ever writes as itself
    if kind_why:
        return E[10], "its kind is never written as a mark of its own: %s" % kind_why, "EXPORT: NOT_NOTATION (a reason for the KIND, not for this mark)", said
    if red_here or held_staff:
        return E[5], "no reason on record | %s" % (red_here[0] if red_here else held_staff), "none", True
    last = t["s"][-1] if t["s"] else None
    return E[11], ("its last decision: %s %s (%s); no layer says what became of it" % (last["q"], last["o"], last["why"])) if last else "no layer asked anything of it", "none", False


#: an exporter's reason that itself says the mark is a second box of one printed mark (decided, not left open)
_TWIN_WIRED = re.compile(r"(written_once|carried_by_its_other_box)")
_NOT_NOTATION: Optional[Dict[str, str]] = None


def not_notation(cls: Optional[str]) -> Optional[str]:
    """The exporter's own reason why a detector class is never written as a mark of its own (`export.NOT_NOTATION`, longest prefix), else None."""
    global _NOT_NOTATION
    if not cls:
        return None
    if _NOT_NOTATION is None:
        try:
            from . import export as X
            _NOT_NOTATION = {k.lower(): v for k, v in X.NOT_NOTATION.items()}
        except Exception:
            _NOT_NOTATION = {}
    low = cls.lower()
    best = max((k for k in _NOT_NOTATION if low.startswith(k)), key=len, default=None)
    return _NOT_NOTATION[best] if best else None


def _is_mark_key(x: str) -> bool:
    """Is this the key of a mark, staff, bar or page in the record (`glyph/4/0/3/0/13`), and not the id of a row (`obs:000127`)?"""
    head = x.split("/", 1)[0]
    return "/" in x and ":" not in head and head in ("glyph", "cell", "staff", "system", "page")


def rows_of_record(rec: Mapping[str, Any]) -> Dict[str, Any]:
    """A read's own record as the rows `build` takes, with the two things a lean dump had to carry beside it, read here from the record
    itself: `consulted` (which marks the evidence lists of which decisions name: `considered`, `used`, and `basis` where it is its own list)
    and `strokes` (every ink stroke's owner as ADJUDICATE's `stroke_owner` verdict filed it). The record is not changed and not copied."""
    obs, abst, verd = rec.get("observations") or [], rec.get("abstentions") or [], rec.get("verdicts") or []
    sub_of = {x["id"]: x["subject"] for rows_ in (obs, abst, verd) for x in rows_}
    consulted: Dict[str, List[str]] = {}
    strokes: List[list] = []
    for v in verd:
        ids = list(v.get("considered") or ()) + list(v.get("used") or ())
        if v.get("basis_from") != "considered":
            ids += list(v.get("basis") or ())
        q = v["quantity"]
        for i in ids:
            s_ = sub_of.get(i)
            if s_ is not None and s_ != v["subject"]:
                q_ = consulted.setdefault(s_, [])
                if q not in q_ and len(q_) < 8:
                    q_.append(q)
        if q == "stroke_owner" and isinstance(v.get("detail"), dict):
            for k_, s_ in (v["detail"].get("strokes") or {}).items():
                # an owner is named by the id of the row that claimed the ink (a page-wide reader's area) or, for a boxed mark, by the mark's own key
                own_ = sorted({sub_of.get(i) or (i if _is_mark_key(i) else None) for i in (s_[2] or []) if isinstance(i, str)} - {None}) \
                    if len(s_) > 2 and isinstance(s_[2], list) else []
                strokes.append([v["subject"], k_, s_[0] if len(s_) > 0 else None, s_[1] if len(s_) > 1 else None, own_[:4]])
    return dict(observations=obs, abstentions=abst, verdicts=verd, consulted=consulted, strokes=strokes, format=rec.get("format"))


def account_of(result: Mapping[str, Any], report: Optional[Mapping[str, Any]] = None, pages: Optional[Iterable[int]] = None) -> Dict[str, Any]:
    """THE WIRED ACCOUNT of a read that has just finished: `result` = the read's own result (its record after the last layer), `report` =
    the very report `export.to_musicxml(result)` returned. The exporter hands over what it filed while writing only to the holder of that
    report object (`export.filing_of`); with any other report (an older export's, one read back from disk) every end is 'end not known',
    never another read's."""
    rows = rows_of_record(result.get("record", result))
    from . import export as X
    return build(rows, report=report, pages=pages, source=dict(result.get("source") or {}) if isinstance(result.get("source"), dict) else {},
                 filing=X.filing_of(report))


def account_path(written_path: Any) -> str:
    """Where the account of a written file is kept: beside it (`<file>.account.json.gz`)."""
    return str(written_path) + ".account.json.gz"


def write_beside(result: Mapping[str, Any], xml: Optional[str], report: Optional[Mapping[str, Any]], written_path: Any) -> Dict[str, Any]:
    """Write the account of a read beside its written file, at the END of the read, from the read's own record and the exporter's filing
    (never from a side dump, never by exporting again). Returns `{path, bytes, seconds, marks}`. `xml` is not read: the exporter filed what
    it wrote as it wrote it."""
    import time
    t0 = time.time()
    acct = account_of(result, report)
    path = account_path(written_path)
    size = save(acct, path)
    return dict(path=path, bytes=size, seconds=round(time.time() - t0, 2), marks=len(acct["things"]), filed=bool(acct["kept"].get("filing")))


def write_at_end_of_read(result: Mapping[str, Any], report: Optional[Mapping[str, Any]], written_path: Any, say: Any = None) -> Dict[str, Any]:
    """What every read calls once its file is written (`__main__`, `movements.export_each`, `lane_report`'s arm, the web app's job): the
    account goes beside the file. A read is never lost to its account: if the account cannot be written the read SAYS so (`say`, and the
    returned `error`) and goes on -- the file it wrote is untouched either way."""
    try:
        out = write_beside(result, None, report, written_path)
        line = "wrote %s (%d marks, %d bytes, %.2f s)%s" % (out["path"], out["marks"], out["bytes"], out["seconds"],
                                                           "" if out["filed"] else " -- NO FILING: every end is 'end not known'")
    except Exception as e:      # noqa: BLE001 -- said, never swallowed: the caller prints it and the return carries it
        out = dict(path=None, error="%s: %s" % (type(e).__name__, e))
        line = "THE ACCOUNT OF EVERY LAYER WAS NOT WRITTEN for %s: %s" % (written_path, out["error"])
    if say is not None:
        say(line)
    return out


def _bar_key(pl: Sequence[Optional[int]]) -> str:
    return "/".join(str(x) for x in pl)


def _end_of(t: Dict[str, Any], s: str, wr: Optional[Mapping[str, Any]], fates: Optional[Mapping[str, str]], red: Mapping[str, List[str]],
            things: Mapping[str, Dict[str, Any]], grid: Any = None) -> Tuple[str, str]:
    """(end, why) of one mark -- the exporter's own answer where the read kept it; see the module docstring."""
    E = EVENTS["EXPORT"]
    if wr is None:
        return E[9], ""
    notes = wr["notes"]
    bar_red = red.get(_bar_key(t["pl"])) or []

    def unsaid(why: str) -> Tuple[str, str]:
        return (E[5], "%s | %s" % (why, bar_red[0])) if bar_red else (E[7], why)

    def on_note(tgt: Any, how: str) -> Tuple[str, str]:
        tg = [x for x in (tgt if isinstance(tgt, (list, tuple)) else [tgt]) if isinstance(x, str) and x.startswith("glyph/")]
        if not tg:
            return E[6], "%s; the decision names no note and the file does not stamp this kind" % how
        hit = [notes[x] for x in tg if x in notes]
        if hit:
            return E[6], "%s -> %s" % (how, "a blue note" if any(h["blue"] for h in hit) else "a written note")
        return unsaid("%s -> a note that is not written" % how)

    n = notes.get(s)
    if n is not None:
        if n["copy"]:
            return E[3], ""
        if n["blue"]:
            first = n["rules"][0] if n["rules"] else ["?", "?", "?"]
            return E[1], "%s: %s" % (first[0], first[1])
        return (E[2], bar_red[0]) if bar_red else (E[0], "")
    kind = t["kind"]
    refusal = next((x for x in t["s"] if x["o"] == "decided" and _IS_NOT.search(x["q"] or "") and x["v"] in (True, "True", "true")), None)
    if kind in ("note", "rest", "ink looked at for a rest"):
        fate = (fates or {}).get(s)
        said = fate is not None
        if fate in WRITTEN_FATES:       # the exporter placed it and no note of the file carries its stamp: its bar was not written
            return unsaid("placed, and no note of the file carries its stamp (its bar was not written)")
        if fate is None:
            fate, said = pseudo_fate(t)
        if kind == "ink looked at for a rest" and fate is None:
            v = next((x for x in reversed(t["s"]) if x["q"] == "unboxed_ink_is_a_rest"), None)
            if v is None or v["o"] != "decided" or v["v"] not in (True, "True", "true"):
                return E[4], "looked at for a rest and not read as one (%s)" % (v["why"] if v else "no decision")
        twin = bool(t["box"]) and grid is not None and any(k2 != s and _overlap(t["box"], b2) for k2, b2 in grid.near(t["pl"][0], t["box"]))
        if twin:
            return E[4], "a written note or rest stands on the same ink (%s)" % (fate or "the saved read does not say why")
        if _route(fate):
            return E[4], fate
        return unsaid(fate if said else "kept, not written: the saved read does not say why")
    if "arc" in t:      # a curve the page pass read from its ink: the tie or slur itself
        st = t["s"][0]
        if st["o"] == "decided":
            return on_note(t["arc"]["ends"], "bound as a %s" % kind)
        return unsaid("the curve's ends are left open: %s" % st["why"])
    if kind in ARC_BOXES:   # the detector's box round a curve: it witnesses the page pass's curve, it is not the tie or slur
        if refusal is not None:
            return (E[4], refusal["why"]) if _route(refusal["why"]) else unsaid("refused: %s" % refusal["why"])
        if t.get("witness_of"):
            return E[8], "witnesses a curve the page pass read"
        tp = next((x for x in reversed(t["s"]) if x["q"] == "tie_pair"), None)
        if tp is not None and tp["o"] == "decided":
            return on_note(_value_notes(tp["v"]), "tie_pair decided (%s)" % tp["why"])
        if tp is not None:
            return unsaid("a %s no curve of the page pass stands on; tie_pair %s: %s" % (kind, "left open" if tp["o"] == "abstained" else "narrowed", tp["why"]))
        return unsaid("a %s no curve of the page pass stands on" % kind)
    if refusal is not None:
        return (E[4], refusal["why"]) if _route(refusal["why"]) else unsaid("refused: %s" % refusal["why"])
    oq = NOTE_OWNER.get(kind)
    owner = next((x for x in reversed(t["s"]) if x["q"] == oq), None) if oq else None
    if owner is not None:
        if owner["o"] == "decided":
            return on_note(_value_notes(owner["v"]), "%s decided (%s)" % (oq, owner["why"]))
        why = "%s %s: %s" % (oq, "left open" if owner["o"] == "abstained" else "narrowed", owner["why"])
        return (E[4], why) if _route(owner["why"]) else unsaid(why)
    if kind in EVIDENCE_KINDS or t["cons"]:
        return E[8], ", ".join(t["cons"][:3]) if t["cons"] else "its kind is read by another reader, never written as a mark of its own"
    if not t["s"]:
        return unsaid("no layer asked anything of it")
    return unsaid("its last decision: %s %s (%s)" % (t["s"][-1]["q"], t["s"][-1]["o"], t["s"][-1]["why"]))


_GLYPH_IN = re.compile(r"glyph/-?\d+/\d+/\d+/\d+/\d+")


def _value_notes(v: Any) -> List[str]:
    """The note glyphs a decision's (shortened) value names."""
    return _GLYPH_IN.findall(v if isinstance(v, str) else json.dumps(v, default=str))


def report_counters(report: Mapping[str, Any]) -> Dict[str, Any]:
    """The export report's own counters, each with `counter_kinds`' label (LOSS / ROUTE / UNSORTED / COUNT) -- the exporter's account, kept as
    the exporter says it. A counter the registry does not know is listed under `unlabelled`, never dropped."""
    out: Dict[str, Any] = {"by_kind": {}, "unlabelled": [], "balances": {}, "keep": {}}
    try:
        from . import counter_kinds as CK
        for kind in CK.KINDS:
            vals = CK.labelled_values(report, kind)
            out["by_kind"][kind] = {("%s.%s" % k if isinstance(k, tuple) else str(k)): v for k, v in vals.items()
                                    if isinstance(v, (int, float)) and v}
        out["unlabelled"] = list(CK.unlabelled(report))
    except Exception as e:      # an older report this registry cannot label: say so
        out["unlabelled"] = ["counter_kinds could not label this report: %s" % e]
    for k, v in report.items():
        if k.endswith("_balance") or k in ("balance", "stroke_ownership", "marks_census", "status_census", "notes_not_written", "guessed"):
            out["balances"][k] = v
    for k in ("notes_not_written_total", "arcs_not_written", "arcs_not_written_total", "articulations_not_written", "dot_role_not_placed",
              "wedges_not_written", "fermatas_not_written", "ornaments_not_written", "direction_words_not_written", "seen_not_written",
              "solid_heads", "silent_exits",      # ROADMAP 2.736 / 2.738 (only with their switches on)
              "unclaimed_classes", "families"):
        if k in report:
            v = report[k]
            if k == "seen_not_written" and isinstance(v, dict):
                v = {a: b for a, b in v.items() if not isinstance(b, list) or len(json.dumps(b, default=str)) < 4000}
            out["keep"][k] = v
    return out


def save(account: Mapping[str, Any], path: Any) -> int:
    """Write the account (gzip JSON, keys sorted so two equal reads give equal bytes); returns its size on disk."""
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as fh:      # no name, no time: equal reads, equal bytes
        fh.write(json.dumps(account, default=str, sort_keys=True, separators=(",", ":")).encode())
    return p.stat().st_size


def load(path: Any) -> Dict[str, Any]:
    with _open(path) as fh:
        a = json.load(fh)
    if a.get("format") not in READS:
        raise ValueError("%s is account format %r; this module reads %s" % (path, a.get("format"), list(READS)))
    if a.get("format") == 1:
        for t in a.get("things") or ():
            t["end"] = _OLD_END.get(t.get("end"), t.get("end"))
    return a


# ───────────────────────────── 5. the counts: derived on every call, kept nowhere ─────────────────────────────

def _pages(account: Mapping[str, Any], pages: Optional[Iterable[int]]) -> Optional[set]:
    return set(int(p) for p in pages) if pages is not None else None


def final_answers(t: Mapping[str, Any]) -> Dict[str, Dict[str, Any]]:
    """The answer standing at the end for each quantity asked of one mark (its last step)."""
    out: Dict[str, Dict[str, Any]] = {}
    for st in t["s"]:
        out[st["q"]] = st
    return out


def counts(accounts: Sequence[Mapping[str, Any]], pages: Optional[Iterable[int]] = None) -> Dict[str, Any]:
    """Everything that happened, counted: per layer, per kind of mark, per question and rule. Every table is a count of account rows; the
    `checks` say which sums must hold (`boxes` = sum of ends; steps of a layer = sum of its events)."""
    want = _pages(accounts[0], pages) if accounts else None
    boxes: collections.Counter = collections.Counter()          # (kind, event)
    conf: Dict[str, List[float]] = collections.defaultdict(list)
    gathered: collections.Counter = collections.Counter()       # (kind, "read by a reader" | "no reader read it")
    readers: collections.Counter = collections.Counter()        # (reader, quantity, read|reason)
    door: collections.Counter = collections.Counter()
    events: collections.Counter = collections.Counter()         # (layer, kind, question, event)
    rules: collections.Counter = collections.Counter()          # (layer, decider, quantity, event)
    reasons: collections.Counter = collections.Counter()        # (layer, quantity, event, reason)
    asked: collections.Counter = collections.Counter()          # (kind, question): marks asked it
    final: collections.Counter = collections.Counter()          # (kind, question, outcome at the end, layer of the last word)
    ends: collections.Counter = collections.Counter()           # (kind, end)
    end_why: collections.Counter = collections.Counter()        # (kind, end, why)
    pop: collections.Counter = collections.Counter()
    unnamed: collections.Counter = collections.Counter()
    unattributed: collections.Counter = collections.Counter()
    blue: collections.Counter = collections.Counter()
    strokes: collections.Counter = collections.Counter()
    red_words: collections.Counter = collections.Counter()
    ink_rows: collections.Counter = collections.Counter()
    no_mark: collections.Counter = collections.Counter()
    stroke_report: collections.Counter = collections.Counter()
    n_steps = 0
    for a in accounts:
        for t in a["things"]:
            if want is not None and t["pl"][0] not in want:
                continue
            k = t["kind"]
            pop[k] += 1
            if t["cls"] is None:
                boxes[(k, "found from ink, no box")] += 1
            elif t["by"] in (None, "detector"):
                boxes[(k, "box drawn")] += 1
            else:
                boxes[(k, "second look: box drawn")] += 1
            if t.get("conf") is not None:
                conf[k].append(t["conf"])
            gathered[(k, "read by a reader" if t["g"] else "no reader read it")] += 1
            seen_q = set()
            for st in t["s"]:
                n_steps += 1
                q = question_of(st["q"])
                if q == OTHER_QUESTION:
                    unnamed[st["q"]] += 1
                if st["st"] not in DECIDING:
                    unattributed[st["by"]] += 1
                ev = event_of(st)
                events[(st["st"], k, q, ev)] += 1
                rules[(st["st"], st["by"], st["q"], ev)] += 1
                if st["o"] != "decided" or ev == "refused as something else":
                    reasons[(st["st"], st["q"], ev, st["why"])] += 1
                seen_q.add(q)
            for q in seen_q:
                asked[(k, q)] += 1
            for qn, st in final_answers(t).items():
                final[(k, question_of(qn), st["o"], st["st"])] += 1
            ends[(k, t["end"])] += 1
            end_why[(k, t["end"], t["why"])] += 1
        for p in a["places"]:
            if want is not None and p["pl"][0] is not None and p["pl"][0] not in want:
                continue
            k = p["kind"]
            for st in p["s"]:
                n_steps += 1
                q = question_of(st["q"])
                if q == OTHER_QUESTION:
                    unnamed[st["q"]] += 1
                if st["st"] not in DECIDING:
                    unattributed[st["by"]] += 1
                ev = event_of(st)
                events[(st["st"], k, q, ev)] += 1
                rules[(st["st"], st["by"], st["q"], ev)] += 1
                if st["o"] != "decided":
                    reasons[(st["st"], st["q"], ev, st["why"])] += 1
            if p["s"]:
                final[(k, question_of(p["q"]), p["s"][-1]["o"], p["s"][-1]["st"])] += 1
        ok = lambda pg: want is None or pg in want
        for r, q, w, pg, n in a.get("gather") or ():
            if ok(pg):
                readers[(r, q, w)] += n
        for r, w, pg, n in a.get("door") or ():
            if ok(pg):
                door[(r, w)] += n
        for s_, r_, n in ((a.get("written") or {}).get("blue_by_stage_rule") or ()):
            blue[(s_, r_)] += n
        for st_, fam, pg, n in ((a.get("ink") or {}).get("strokes") or ()):
            if ok(pg):
                strokes[(st_, fam)] += n
        for q, pg, n in ((a.get("ink") or {}).get("rows") or ()):
            if ok(pg):
                ink_rows[q] += n
        for what, colour, stamp, pg, n in ((a.get("written") or {}).get("no_mark") or ()):
            if ok(pg):
                no_mark[(what, colour, stamp if pg is not None else "its page cannot be told")] += n
        so = ((a.get("report") or {}).get("balances") or {}).get("stroke_ownership") or {}
        for k, v in so.items():
            if isinstance(v, int) and k != "cells":
                stroke_report[k] += v
        for words in ((a.get("written") or {}).get("red_words") or {}).values():
            for w_ in words:
                red_words[re.sub(r"[\d.]+( / [\d.]+)?", "N", w_)] += 1
    total = sum(pop.values())
    checks = [
        ("every mark has exactly one end", sum(ends.values()), total),
        ("every mark is a box, a second-look box or found from ink", sum(boxes.values()), total),
        ("every decision is one event of one layer", sum(events.values()), n_steps),
    ]

    def tab(c: collections.Counter) -> List[list]:
        return [(list(k) if isinstance(k, tuple) else [k]) + [n] for k, n in sorted(c.items(), key=lambda kv: (-kv[1], str(kv[0])))]
    return dict(marks=total, by_kind=dict(pop.most_common()), boxes=tab(boxes),
                confidence={k: [round(sorted(v)[len(v) // 2], 3), round(min(v), 3)] for k, v in conf.items() if v},
                gathered=tab(gathered), readers=tab(readers), door=tab(door), events=tab(events), rules=tab(rules), reasons=tab(reasons),
                asked=tab(asked), final=tab(final), ends=tab(ends), end_why=tab(end_why), blue=tab(blue), strokes=tab(strokes),
                ink_rows=dict(ink_rows), red_words=tab(red_words), steps=n_steps, no_mark=tab(no_mark),
                stroke_ownership=dict(stroke_report), pages_filtered=want is not None,
                unnamed_questions=dict(unnamed), unattributed_deciders=dict(unattributed),
                checks=[dict(says=s, got=g, want=w, ok=g == w) for s, g, w in checks])


NOTHING = EVENTS["EXPORT"][7]
#: each end in a word or two (the text views)
END_SHORT = ("plain", "blue", "red bar", "copy", "elsewhere", "bar red", "on a note", "NOTHING", "evidence", "not known", "reason filed", "NO REASON")


def left_list(accounts: Sequence[Mapping[str, Any]], pages: Optional[Iterable[int]] = None) -> List[Dict[str, Any]]:
    """WHAT IS LEFT ON THE PAGE: every mark that stands for itself and is not in the written file (`LEFT_ENDS`), one row each: its kind,
    place and box, its end, the reason filed and by which layer and function, and whether the written file says anything at its bar."""
    want = _pages(accounts[0], pages) if accounts else None
    out = []
    for a in accounts:
        for t in a["things"]:
            if t["end"] in LEFT_ENDS + (EVENTS["EXPORT"][9],) and (want is None or t["pl"][0] in want):
                out.append(dict(key=t["k"], kind=t["kind"], cls=t["cls"], place=t["pl"], box=t["box"], end=t["end"], why=t["why"],
                                by=t.get("eb") or "", said=bool(t.get("said")), conf=t.get("conf")))
    return out


_NUM = re.compile(r"\d+(\.\d+)?")
_KEY = re.compile(r"\b(glyph|cell|staff|system|page|tie_pair|page_arc)/[^\s,;()|]+")


def reason_group(why: Optional[str]) -> str:
    """A reason with its own numbers and mark keys taken out, so marks left for one cause count together (the reason itself is not changed)."""
    w = (why or "").split(" | ")[0]
    return _NUM.sub("N", _KEY.sub("<mark>", w)).strip()[:110]


def left_table(accounts: Sequence[Mapping[str, Any]], pages: Optional[Iterable[int]] = None) -> List[list]:
    """`left_list` grouped: [end, the reason (numbers and keys out), filed by, kind, marks, of them the file says so at the bar], most first."""
    c: collections.Counter = collections.Counter()
    said: collections.Counter = collections.Counter()
    for r in left_list(accounts, pages):
        k = (r["end"], reason_group(r["why"]), r["by"], r["kind"])
        c[k] += 1
        said[k] += r["said"]
    return [list(k) + [n, said[k]] for k, n in sorted(c.items(), key=lambda kv: (-kv[1], str(kv[0])))]


def written_without_ink(accounts: Sequence[Mapping[str, Any]], pages: Optional[Iterable[int]] = None) -> Dict[str, Any]:
    """THE OTHER SIDE OF 'ALL INK CLAIMED': the notes and rests the file writes to which ADJUDICATE's stroke-owner rows give NO ink stroke
    -- written from a box whose ink is on record as nobody's, or as another mark's. `{written, without, rows: [kind, who boxed it, marks]}`.
    Counted from the record's owner rows (record); it reads no ink and no box. None where a read kept no owner rows."""
    E = EVENTS["EXPORT"]
    want = _pages(accounts[0], pages) if accounts else None
    if not accounts or not all((a.get("kept") or {}).get("strokes") for a in accounts):
        return dict(written=None, without=None, rows=[])
    c: collections.Counter = collections.Counter()
    written = 0
    for a in accounts:
        for t in a["things"]:
            if t["kind"] in ("note", "rest") and t["end"] in (E[0], E[1], E[2]) and (want is None or t["pl"][0] in want):
                written += 1
                if not t.get("ink"):
                    c[(t["kind"], t.get("by") or "?")] += 1
    return dict(written=written, without=sum(c.values()), rows=[list(k) + [n] for k, n in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))])


def render_left(accounts: Sequence[Mapping[str, Any]], pages: Optional[Iterable[int]] = None, title: str = "") -> str:
    """The plain view 'what is left on this page'."""
    E = EVENTS["EXPORT"]
    rows = left_table(accounts, pages)
    tot = collections.Counter()
    for end, _w, _by, _k, n, _s in rows:
        tot[end] += n
    L_ = ["WHAT IS LEFT%s: %d marks that stand for themselves and are not in the written file" % ((" -- " + title) if title else "", sum(tot.values())),
          "  in a bar the file marks red %d | reason filed, the file silent at its bar %d | NO REASON ON RECORD %d | end not known %d%s" % (
              tot[E[5]], tot[E[10]], tot[E[11]], tot[E[9]], (" | (old read) nothing says so %d" % tot[E[7]]) if tot[E[7]] else "")]
    for end in (E[11], E[9], E[7], E[10], E[5]):
        sel = [r for r in rows if r[0] == end]
        if not sel:
            continue
        L_.append("%s (%d)" % (end, tot[end]))
        for _e, why, by, kind, n, _s in sel:
            L_.append("  %5d  %-28s %-44s %s" % (n, kind, by[:44], why))
    wi = written_without_ink(accounts, pages)
    if wi["written"] is not None:
        L_.append("WRITTEN WITH NO INK STROKE OF ITS OWN ON RECORD: %d of %d written notes and rests (%s)" % (
            wi["without"], wi["written"], ", ".join("%s boxed by %s %d" % (k, by, n) for k, by, n in wi["rows"]) or "none"))
    return "\n".join(L_)


def moved_line(d: Mapping[str, Any], name: str = "") -> str:
    """ONE LINE for one plate: what a change moved at every layer, by kind (`compare`'s answer, said short). The landing's line."""
    by_layer: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for layer, kind, _q, _mv, n in d["moved"]:
        by_layer[layer][kind] += n
    parts = []
    oa, ob = d["only_in_first"], d["only_in_second"]
    parts.append("boxes and ink marks: %d paired, %d the same at every layer; %s gone, %s new" % (
        d["paired"], d["unchanged"], ("%d (%s)" % (sum(oa.values()), ", ".join("%s %d" % kv for kv in oa.items()))) if oa else "none",
        ("%d (%s)" % (sum(ob.values()), ", ".join("%s %d" % kv for kv in ob.items()))) if ob else "none"))
    for layer in DECIDING:
        c = by_layer.get(layer)
        parts.append("%s %s" % (layer, ("%d answers (%s)" % (sum(c.values()), ", ".join("%s %d" % kv for kv in c.most_common()))) if c else "0"))
    if d["ends_compared"]:
        short = dict(zip(EVENTS["EXPORT"], END_SHORT))
        ek: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
        for kind, was, now, n in d["ends"]:
            ek[kind]["%s>%s" % (short.get(was, was), short.get(now, now))] += n
        parts.append("EXPORT %s" % (("%d ends (%s)" % (sum(sum(c.values()) for c in ek.values()), "; ".join(
            "%s: %s" % (k, ", ".join("%s %d" % kv for kv in c.most_common())) for k, c in sorted(ek.items(), key=lambda kv: -sum(kv[1].values()))))) if ek else "0 ends"))
    else:
        parts.append("EXPORT ends not compared (a read kept no written file)")
    return "%s%s" % ((name + ": ") if name else "", " | ".join(parts))


def nothing_list(accounts: Sequence[Mapping[str, Any]], pages: Optional[Iterable[int]] = None) -> List[Dict[str, Any]]:
    """Every mark that ends as NOTHING: boxed or found, not written, and nothing at its place says so. One row each, with its place and box."""
    want = _pages(accounts[0], pages) if accounts else None
    out = []
    for a in accounts:
        for t in a["things"]:
            if t["end"] == NOTHING and (want is None or t["pl"][0] in want):
                out.append(dict(key=t["k"], kind=t["kind"], cls=t["cls"], place=t["pl"], box=t["box"], why=t["why"], conf=t.get("conf")))
    return out


# ───────────────────────────── 6. two reads: what moved at every layer ─────────────────────────────

def _overlap(a: Optional[Sequence[float]], b: Optional[Sequence[float]]) -> bool:
    """Two boxes stand on the same ink: the project's one convention (`judged.boxes_overlap`), never a second copy of it."""
    if not a or not b:
        return False
    from .judged import boxes_overlap
    return bool(boxes_overlap(a, b)[0])


def _iou(a: Sequence[float], b: Sequence[float]) -> float:
    iw, ih = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    if iw <= 0 or ih <= 0:
        return 0.0
    inter = iw * ih
    return inter / max(1e-9, (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def pair_by_place(a: Mapping[str, Any], b: Mapping[str, Any]) -> Tuple[List[Tuple[dict, dict]], List[dict], List[dict]]:
    """Pair the marks of two reads BY PLACE: same page, same kind, boxes on the same ink (`judged.boxes_overlap`), the closest pair first over
    the whole page and each mark paired once -- so two boxes round one mark never pair crosswise. A mark with no box pairs only by its exact
    subject. Returns (pairs, only in a, only in b)."""
    grid: Dict[Tuple[Any, str, int, int], List[int]] = collections.defaultdict(list)
    G = 256.0
    B = b["things"]
    for j, t in enumerate(B):
        if t["box"]:
            grid[(t["pl"][0], t["kind"], int((t["box"][0] + t["box"][2]) / 2 // G), int((t["box"][1] + t["box"][3]) / 2 // G))].append(j)
    cands: List[Tuple[float, int, int]] = []
    for i, t in enumerate(a["things"]):
        if not t["box"]:
            continue
        gx, gy = int((t["box"][0] + t["box"][2]) / 2 // G), int((t["box"][1] + t["box"][3]) / 2 // G)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in grid.get((t["pl"][0], t["kind"], gx + dx, gy + dy), ()):
                    if _overlap(t["box"], B[j]["box"]):
                        cands.append((_iou(t["box"], B[j]["box"]) + (0.5 if B[j]["k"] == t["k"] else 0.0), i, j))
    used_a: Dict[int, int] = {}
    used_b: set = set()
    for _score, i, j in sorted(cands, key=lambda c: (-c[0], c[1], c[2])):
        if i not in used_a and j not in used_b:
            used_a[i] = j
            used_b.add(j)
    by_key = {t["k"]: j for j, t in enumerate(B) if not t["box"]}
    pairs, only_a = [], []
    for i, t in enumerate(a["things"]):
        j = used_a.get(i)
        if j is None and not t["box"]:
            j = by_key.get(t["k"])
            if j is not None and (j in used_b or B[j]["kind"] != t["kind"]):
                j = None
            if j is not None:
                used_b.add(j)
        if j is None:
            only_a.append(t)
        else:
            pairs.append((t, B[j]))
    only_b = [t for j, t in enumerate(B) if j not in used_b]
    return pairs, only_a, only_b


def _answer(st: Optional[Mapping[str, Any]]) -> str:
    if st is None:
        return "not asked"
    return "%s %s" % (st["o"], "" if st["v"] is None else st["v"])


def compare(a: Mapping[str, Any], b: Mapping[str, Any], pages: Optional[Iterable[int]] = None) -> Dict[str, Any]:
    """What a change moved at every layer, both arms: marks only one read has (the boxes / GATHER), and for the marks both have, each layer's
    answers that differ (by layer, kind, question: 'was -> is'), and the ends that differ. Matched by place, never by box id."""
    want = _pages(a, pages)
    pairs, only_a, only_b = pair_by_place(a, b)
    both_written = bool((a.get("kept") or {}).get("written_file")) and bool((b.get("kept") or {}).get("written_file"))     # ends are compared only where both reads kept the traced file
    moved: collections.Counter = collections.Counter()
    ends: collections.Counter = collections.Counter()
    rows: List[Dict[str, Any]] = []
    same = 0
    for t, u in pairs:
        if want is not None and t["pl"][0] not in want:
            continue
        changed = False
        for layer in DECIDING:
            fa = {st["q"]: st for st in t["s"] if st["st"] == layer}
            fb = {st["q"]: st for st in u["s"] if st["st"] == layer}
            for q in sorted(set(fa) | set(fb)):
                x, y = fa.get(q), fb.get(q)
                ka = (x["o"], x["v"], x["why"]) if x else None
                kb = (y["o"], y["v"], y["why"]) if y else None
                if ka != kb:
                    changed = True
                    moved[(layer, t["kind"], question_of(q), "%s -> %s" % ((x or {}).get("o", "not asked"), (y or {}).get("o", "not asked")))] += 1
                    rows.append(dict(layer=layer, kind=t["kind"], quantity=q, place=t["pl"], box=t["box"], was=_answer(x), now=_answer(y),
                                     was_why=(x or {}).get("why"), now_why=(y or {}).get("why")))
        if both_written and t["end"] != u["end"]:
            changed = True
            ends[(t["kind"], t["end"], u["end"])] += 1
            rows.append(dict(layer="EXPORT", kind=t["kind"], quantity="end", place=t["pl"], box=t["box"], was=t["end"], now=u["end"],
                             was_why=t["why"], now_why=u["why"]))
        same += not changed
    oa = [t for t in only_a if want is None or t["pl"][0] in want]
    ob = [t for t in only_b if want is None or t["pl"][0] in want]

    def tab(c: collections.Counter) -> List[list]:
        return [(list(k) if isinstance(k, tuple) else [k]) + [n] for k, n in sorted(c.items(), key=lambda kv: (-kv[1], str(kv[0])))]
    return dict(paired=len(pairs), unchanged=same, ends_compared=both_written, only_in_first=dict(collections.Counter(t["kind"] for t in oa).most_common()),
                only_in_second=dict(collections.Counter(t["kind"] for t in ob).most_common()), moved=tab(moved), ends=tab(ends), rows=rows)


# ───────────────────────────── 7. with his truth: the project's scorer and ledger, no second copy ─────────────────────────────

#: the loss ledger's stage words -> the layer the page shows
LEDGER_LAYER = {"GATHER": "GATHER", "ADJUDICATE": "ADJUDICATE", "EVALUATE": "EVALUATE", "INFER": "INFER", "EXPORT": "EXPORT"}


def truth_table(ledger: Mapping[str, Any]) -> Dict[str, Any]:
    """From ONE loss-ledger result (`loss_ledger`'s `ledger.json`: the scorer's items, the ledger's own first-loss stages): per publisher and
    kind of HIS marks, how many there are, how many are right at the end, and the layer where each of the others was first lost -- so "right so
    far" runs across the layers. Extra marks of ours (he has none there) are counted apart. No scoring happens here."""
    from . import loss_ledger as LL
    out: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for key, n in (ledger.get("right_counts") or {}).items():
        plate, kind = key.split(" ", 1)
        out.setdefault(plate, {}).setdefault(kind, dict(right=0, lost={}, hangs=0, extra=0, cannot_tell=0))["right"] = n
    for r in ledger.get("lost") or ():
        row = out.setdefault(r["plate"], {}).setdefault(r["kind"], dict(right=0, lost={}, hangs=0, extra=0, cannot_tell=0))
        if r.get("who") != "his":
            row["extra"] += 1
            continue
        st = LL.STAGE_OF.get(r.get("stage"), None)
        if r.get("stage") == LL.HANGS:
            row["hangs"] += 1
        elif st in LEDGER_LAYER:
            lay = LEDGER_LAYER[st]
            if st == "GATHER":      # never boxed / boxed as another kind is the box-drawer's miss only where the detector draws that kind;
                lay = "BOXES" if r.get("stage") in (LL.NEVER, LL.OTHER_KIND) and "detector" in str(r.get("reader") or "detector") else "GATHER"
            row["lost"][lay] = row["lost"].get(lay, 0) + 1
        else:
            row["cannot_tell"] += 1
    for plate in out.values():
        for row in plate.values():
            row["his"] = row["right"] + sum(row["lost"].values()) + row["hangs"] + row["cannot_tell"]
            so_far, left = [], row["his"]
            for lay, _g in LAYERS:
                left -= row["lost"].get(lay, 0)
                so_far.append([lay, left])
            row["still_standing_after"] = so_far
    return out


_XPITCH = re.compile(r"<step>([A-G])</step>(?:\s*<alter>(-?[\d.]+)</alter>)?\s*<octave>(-?\d+)</octave>")
_ALTER = {-2: "bb", -1: "b", 0: "", 1: "#", 2: "##"}


def written_pitches(xml: str) -> Dict[str, Tuple[str, Optional[float]]]:
    """`{glyph key: (the pitch the file writes on it, its written length in quarters)}` in the scorer's spelling (Bb4, F#5) and the scorer's
    own length arithmetic (`bar_truth._type_q`), from the note's own stamp."""
    from . import bar_truth as BT
    out: Dict[str, Tuple[str, Optional[float]]] = {}
    for m in _NOTE.finditer(xml):
        rg = dict(_ATTR.findall(m.group(1))).get("rg")
        body = m.group(2)
        p = _XPITCH.search(body)
        if rg and p and 'print-object="no"' not in m.group(1):
            ty = re.search(r"<type>([^<]+)</type>", body)
            out.setdefault(rg, ("%s%s%s" % (p.group(1), _ALTER.get(int(float(p.group(2) or 0)), "?"), p.group(3)),
                                BT._type_q(ty.group(1), body.count("<dot")) if ty else None))
    return out


_SIGN = {"b": "b", "#": "#", "natural": "", "bb": "bb", "##": "##", "x": "##", "None": ""}
_PNAME = re.compile(r"^([A-G])([#b]*)(-?\d+)$")


def _spell(pitch: str, sign: Optional[str]) -> str:
    """The written pitch of a note's two decisions: its name and octave (`pitch`) and its sign (`accidental`); a sign word this module does
    not know is shown as it is, so it can never pass for a match."""
    m = _PNAME.match(pitch or "")
    if not m:
        return str(pitch)
    if sign is None:
        return pitch
    return "%s%s%s" % (m.group(1), _SIGN.get(sign, "(%s)" % sign), m.group(3))


def _len_of(v: Any) -> Optional[float]:
    if isinstance(v, dict):
        x = v.get("written", v.get("beats"))
        return float(x) if x is not None else None
    if isinstance(v, str):
        m = re.search(r'"written": ([\d.]+)', v) or re.search(r'"beats": ([\d.]+)', v)
        return float(m.group(1)) if m else None
    return None


def follow_with_truth(account: Mapping[str, Any], items: Sequence[Mapping[str, Any]], xml: str) -> Dict[str, Any]:
    """HIS notes followed through the layers. `items` = `bar_truth.score_file(...)["items"]` (the project's one scorer; nothing is scored here).
    Each of his PITCH and LENGTH items that the file answers (right or wrong) is tied to our written note BY PLACE -- his bar (page, system,
    staff, cell) and the pitch the file writes there, in beat order among equals -- and that note's own decisions are read in order: was the
    answer right when it was first given, and after each later layer? Counted: right from the first answer (by the layer and rule that gave
    it); wrong first and REPAIRED by a later rule; right first and MADE WRONG by a later rule; wrong throughout; and the items whose note
    cannot be tied or whose record answer is not what the file writes (said, never guessed)."""
    things = {t["k"]: t for t in account["things"]}
    wp = written_pitches(xml)
    by_cell: Dict[Tuple, List[str]] = collections.defaultdict(list)
    for rg, (name, _q) in wp.items():
        by_cell[(tuple(place_of(rg)), name)].append(rg)
    used: set = set()
    length_got = {((i["page"], i["system"], i["staff"], i["cell"]), i["sub"]): i["got"] for i in items
                  if i["kind"] == "value" and i["verdict"] in ("right", "wrong")}
    out: collections.Counter = collections.Counter()
    changes: collections.Counter = collections.Counter()     # (what, layer, rule, right|wrong before, right|wrong after): every change of a standing answer
    rows: List[Dict[str, Any]] = []
    pitch_item: Dict[Tuple, str] = {}
    for it in sorted(items, key=lambda i: (i["page"], i["system"], i["staff"], i["cell"], i.get("t") or 0.0)):
        if it["kind"] not in ("pitch", "value") or it["verdict"] not in ("right", "wrong"):
            continue
        cell = (it["page"], it["system"], it["staff"], it["cell"])
        what = "pitch" if it["kind"] == "pitch" else "length"
        if it["kind"] == "pitch":
            cands = [r for r in by_cell.get((cell, it["got"])) or [] if r not in used]
            lg = length_got.get((cell, it["sub"]))
            same = [r for r in cands if lg is not None and wp[r][1] is not None and abs(wp[r][1] - float(lg)) < 1e-6]
            rg = (same or cands or [None])[0]      # the file's own pitch, then its own length, then the order of the file
            used.add(rg)
            pitch_item[(cell, it["sub"])] = rg
        else:
            rg = pitch_item.get((cell, it["sub"]))
            if rg is None:      # his length item names the pitch he printed; ours may be written at another pitch
                m = re.search(r"beat [\d.]+ (\S+)$", it["sub"])
                cands = [r for r in (by_cell.get((cell, m.group(1))) if m else None) or [] if r not in used]
                rg = cands[0] if len(cands) == 1 else None
        t = things.get(rg) if rg else None
        if t is None:
            out[(what, it["verdict"], "cannot tie his item to one written note", "-", "-")] += 1
            continue
        if what == "pitch":      # the written pitch is two decisions: the note's name and octave, and its sign (key, printed, carried)
            ev = [st for st in t["s"] if st["o"] == "decided" and st["q"] in ("pitch", "accidental")]
            has_sign = any(st["q"] == "accidental" for st in ev)
            cur_p = cur_a = None
            chain, vals = [], []
            for st in ev:
                if st["q"] == "pitch":
                    cur_p = str(st["v"])
                else:
                    cur_a = str(st["v"])
                if cur_p is None or (has_sign and cur_a is None):
                    continue
                chain.append(st)
                vals.append(_spell(cur_p, cur_a))
            truth, got = it["truth"], it["got"]
        else:
            chain = [st for st in t["s"] if st["q"] == "duration" and st["o"] == "decided"]
            vals = [_len_of(st["v"]) for st in chain]
            truth, got = float(it["truth"]), float(it["got"])
        if not chain:
            out[(what, it["verdict"], "the file's answer has no decision of this kind in the record", "EXPORT", "-")] += 1
            continue
        if vals[-1] != got:
            out[(what, it["verdict"], "the file writes another answer than the record's last decision", "EXPORT", chain[-1]["by"])] += 1
            rows.append(dict(what=what, key=rg, place=list(cell), his=it["truth"], file=it["got"], record=vals[-1], verdict=it["verdict"],
                             path="file differs from record"))
            continue
        ok = [v == truth for v in vals]
        for i in range(1, len(chain)):
            if vals[i] != vals[i - 1]:
                changes[(what, chain[i]["st"], chain[i]["by"], "right" if ok[i - 1] else "wrong", "right" if ok[i] else "wrong")] += 1
        first = chain[0]
        if ok[0] and ok[-1]:
            path, who = ("right from the first answer" if all(ok) else "right, made wrong, repaired"), first
        elif not ok[0] and ok[-1]:
            path, who = "wrong first, REPAIRED by a later rule", chain[max(i for i in range(len(ok)) if not ok[i]) + 1]
        elif any(ok) and not ok[-1]:
            path, who = "right, then MADE WRONG by a later rule", chain[max(i for i in range(len(ok)) if ok[i]) + 1]
        else:
            path, who = "wrong from the first answer to the end", first
        out[(what, it["verdict"], path, who["st"], who["by"])] += 1
        if path != "right from the first answer":
            rows.append(dict(what=what, key=rg, place=list(cell), his=it["truth"], file=it["got"], verdict=it["verdict"], path=path,
                             steps=[[st["st"], st["by"], v] for st, v in zip(chain, vals)]))
    return dict(table=[list(k) + [n] for k, n in sorted(out.items(), key=lambda kv: (kv[0][0], -kv[1]))], rows=rows,
                changes=[list(k) + [n] for k, n in sorted(changes.items(), key=lambda kv: (kv[0][:3], -kv[1]))])



# ───────────────────────────── 8. text ─────────────────────────────

def _pct(n: int, d: int) -> str:
    return "%.1f%%" % (100.0 * n / d) if d else "-"


def render(c: Mapping[str, Any], title: str = "") -> str:
    """The counts as plain text: the layers once each with their gloss, then one short table a layer."""
    L: List[str] = []
    if title:
        L.append(title)
    L.append("marks followed: %d (boxes drawn, second-look boxes, and marks found from ink)" % c["marks"])
    L.append("")
    gloss = dict(LAYERS)
    L.append("THE BOXES -- %s" % gloss["BOXES"])
    by = collections.defaultdict(dict)
    for k, ev, n in c["boxes"]:
        by[k][ev] = n
    for k, n in c["by_kind"].items():
        conf = c["confidence"].get(k)
        L.append("  %-30s %5d  %s%s" % (k, n, ", ".join("%s %d" % (e, m) for e, m in sorted(by[k].items())),
                                        "   (middle confidence %.2f, lowest %.2f)" % tuple(conf) if conf else ""))
    if c["door"]:
        L.append("  a second look proposed a box and it was not let in: %d (%s)" % (
            sum(r[-1] for r in c["door"]), "; ".join("%s %s %d" % tuple(r) for r in c["door"][:6])))
    L.append("")
    L.append("GATHER -- %s" % gloss["GATHER"])
    g = collections.defaultdict(dict)
    for k, ev, n in c["gathered"]:
        g[k][ev] = n
    L.append("  marks a reader read beyond the box itself: %d of %d" % (sum(v.get("read by a reader", 0) for v in g.values()), c["marks"]))
    rd = collections.Counter()
    dec = collections.Counter()
    for r, q, w, n in c["readers"]:
        (rd if w == "read" else dec)[r] += n
    L.append("  readings filed: %d by %d readers; looked and could not say: %d" % (sum(rd.values()), len(rd), sum(dec.values())))
    top = collections.Counter()
    for r, q, w, n in c["readers"]:
        if w != "read":
            top[(r, q, w)] += n
    for (r, q, w), n in top.most_common(8):
        L.append("    could not say: %-28s %-26s %-32s %5d" % (r, q, w, n))
    so = c.get("stroke_ownership") or {}
    if so.get("strokes") and not c.get("pages_filtered"):      # the exporter's own census of the ink strokes (whole read only)
        L.append("  ink strokes (the exporter's census): %d -- %s" % (so["strokes"], ", ".join(
            "%s %d (%s)" % (k.replace("_", " "), v, _pct(v, so["strokes"])) for k, v in sorted(so.items(), key=lambda kv: -kv[1]) if k != "strokes")))
    elif c["strokes"]:
        tot = sum(r[-1] for r in c["strokes"])
        st = collections.Counter()
        for s_, fam, n in c["strokes"]:
            st[s_] += n
        L.append("  ink strokes: %d -- %s" % (tot, ", ".join("%s %d (%s)" % (k, n, _pct(n, tot)) for k, n in st.most_common())))
    L.append("")
    for layer in DECIDING:
        L.append("%s -- %s" % (layer, gloss[layer]))
        ev = collections.Counter()
        byq = collections.defaultdict(collections.Counter)
        for lay, k, q, e, n in c["events"]:
            if lay == layer:
                ev[e] += n
                byq[q][e] += n
        if not ev:
            L.append("  nothing filed")
        L.append("  " + ", ".join("%s %d" % (e, n) for e, n in ev.most_common()))
        for q, ce in sorted(byq.items(), key=lambda kv: -sum(kv[1].values())):
            L.append("    %-34s %s" % (q, ", ".join("%s %d" % (e, n) for e, n in ce.most_common())))
        if layer != "ADJUDICATE":
            rr = collections.defaultdict(collections.Counter)
            for lay, by_, q, e, n in c["rules"]:
                if lay == layer:
                    rr[by_][e] += n
            for by_, ce in sorted(rr.items(), key=lambda kv: -sum(kv[1].values())):
                L.append("    rule %-32s %s" % (by_, ", ".join("%s %d" % (e, n) for e, n in ce.most_common())))
        L.append("")
    L.append("EXPORT -- %s" % gloss["EXPORT"])
    e_all = collections.Counter()
    for k, e, n in c["ends"]:
        e_all[e] += n
    for e in EVENTS["EXPORT"]:
        if e_all.get(e):
            L.append("  %-78s %6d  %s" % (e, e_all[e], _pct(e_all[e], c["marks"])))
    if c["blue"]:
        L.append("  blue marks in the file by the layer that guessed: %s" % ", ".join(
            "%s %d" % (k, n) for k, n in collections.Counter({s: sum(r[-1] for r in c["blue"] if r[0] == s) for s in {r[0] for r in c["blue"]}}).most_common()))
    if c.get("no_mark"):
        L.append("  written with no box or ink mark behind it (the exporter's own): %s" % "; ".join("%s, %s, %s: %d" % tuple(r) for r in c["no_mark"]))
    if c["red_words"]:
        L.append("  red words in the file: %d (%s)" % (sum(r[-1] for r in c["red_words"]), "; ".join("%s %d" % (r[0], r[1]) for r in c["red_words"][:8])))
    L.append("")
    L.append("ENDS BY KIND (every mark ends once)")
    ek = collections.defaultdict(collections.Counter)
    for k, e, n in c["ends"]:
        ek[k][e] += n
    short = {e: s_ for e, s_ in zip(EVENTS["EXPORT"], END_SHORT)}
    for k, n in c["by_kind"].items():
        L.append("  %-30s %5d  %s" % (k, n, ", ".join("%s %d" % (short[e], m) for e, m in ek[k].most_common())))
    L.append("")
    for ch in c["checks"]:
        L.append("CHECK %s: %d against %d -- %s" % (ch["says"], ch["got"], ch["want"], "holds" if ch["ok"] else "DOES NOT HOLD"))
    if c["unnamed_questions"]:
        L.append("decisions whose question this module does not name (listed, never folded): %s" % json.dumps(c["unnamed_questions"], sort_keys=True))
    if c["unattributed_deciders"]:
        L.append("decisions no layer's registry claims: %s" % json.dumps(c["unattributed_deciders"], sort_keys=True))
    return "\n".join(L)


# ───────────────────────────── 9. the command ─────────────────────────────

def _ints(s: Optional[str]) -> Optional[List[int]]:
    return [int(x) for x in s.split(",") if x != ""] if s else None


def build_from_paths(rows: Optional[str] = None, xml: Optional[str] = None, report: Optional[str] = None, fates: Optional[str] = None,
                     cw: Optional[str] = None, record: Optional[str] = None, pages: Optional[Sequence[int]] = None) -> Dict[str, Any]:
    t0 = time.time()
    src: Dict[str, Any] = {}
    boxes = None
    arc_runs = None
    if cw:
        r = load_rows(cw + ".trace.json.gz")
        boxes = boxes_from_mini(cw + ".mini-record.json")
        xml = xml or cw + ".musicxml"
        src = dict(kind="probe-cw bundle", path=cw)
        ex = pathlib.Path(cw + ".extra.json")
        if ex.exists():
            arc_runs = {v["subject"]: (v.get("detail") or {}).get("runs") or [] for v in json.loads(ex.read_text())
                        if v.get("quantity") == "page_arc_binding"}
        if pages is None and r.get("pages"):
            pages = [p for p in r["pages"]]
    else:
        r = load_rows(rows or record)
        src = dict(kind="rows dump" if rows else "record", path=rows or record, tree=r.get("tree"), mode=r.get("mode"))
    x = pathlib.Path(xml).read_text() if xml else None
    rep = json.loads(pathlib.Path(report).read_text()) if report else None
    fa = json.loads(pathlib.Path(fates).read_text()) if fates else None
    a = build(r, boxes=boxes, xml=x, report=rep, fates=fa, pages=pages, source=src, arc_runs=arc_runs)
    a["source"]["build_seconds"] = round(time.time() - t0, 2)
    return a


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.omr.staged.layers", description="The account of every layer (ROADMAP 2.656).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="derive one read's account file")
    b.add_argument("--rows"); b.add_argument("--record"); b.add_argument("--cw"); b.add_argument("--xml"); b.add_argument("--report")
    b.add_argument("--fates"); b.add_argument("--pages"); b.add_argument("--out", required=True)
    for name in ("show", "nothing"):
        s = sub.add_parser(name)
        s.add_argument("accounts", nargs="+"); s.add_argument("--pages"); s.add_argument("--json"); s.add_argument("--title", default="")
    lf = sub.add_parser("left", help="what is left on the page: marks not in the written file, grouped by end and reason")
    lf.add_argument("accounts", nargs="+"); lf.add_argument("--pages"); lf.add_argument("--json"); lf.add_argument("--title", default="")
    mv = sub.add_parser("moved", help="THE landing command: what a change moved at every layer, one line per plate, by kind")
    mv.add_argument("plates", nargs="+", help="NAME=FIRST.account.json.gz:SECOND.account.json.gz, one per plate"); mv.add_argument("--json")
    cp = sub.add_parser("compare", help="what moved at every layer between two reads, by place")
    cp.add_argument("a"); cp.add_argument("b"); cp.add_argument("--pages"); cp.add_argument("--json"); cp.add_argument("--list", type=int, default=20)
    tr = sub.add_parser("truth", help="his marks by kind: right at the end, and the layer where each other was first lost (from a loss-ledger result)")
    tr.add_argument("ledger", help="ledger.json written by tools.omr.staged.loss_ledger"); tr.add_argument("--json")
    fo = sub.add_parser("follow", help="his notes followed through the layers: right from the first answer, repaired, made wrong (needs the scorer's items)")
    fo.add_argument("account"); fo.add_argument("--xml", required=True); fo.add_argument("--score", nargs="+", required=True,
                                                                                          help="json written by bar_truth score --json"); fo.add_argument("--json")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        acct = build_from_paths(rows=a.rows, xml=a.xml, report=a.report, fates=a.fates, cw=a.cw, record=a.record, pages=_ints(a.pages))
        size = save(acct, a.out)
        print("wrote %s: %d marks, %d places, %d bytes, built in %.1f s" % (a.out, len(acct["things"]), len(acct["places"]), size,
                                                                           acct["source"]["build_seconds"]))
        return 0
    if a.cmd in ("show", "nothing"):
        accts = [load(p) for p in a.accounts]
        if a.cmd == "show":
            c = counts(accts, _ints(a.pages))
            print(render(c, a.title))
            if a.json:
                pathlib.Path(a.json).write_text(json.dumps(c, default=str, indent=0))
            return 0 if all(ch["ok"] for ch in c["checks"]) else 1
        rows = nothing_list(accts, _ints(a.pages))
        by = collections.Counter((r["kind"], r["why"]) for r in rows)
        print("marks that end as NOTHING: %d" % len(rows))
        for (k, w), n in by.most_common():
            print("  %5d  %-30s %s" % (n, k, w))
        if a.json:
            pathlib.Path(a.json).write_text(json.dumps(rows, default=str))
        return 0
    if a.cmd == "left":
        accts = [load(p) for p in a.accounts]
        print(render_left(accts, _ints(a.pages), a.title))
        if a.json:
            pathlib.Path(a.json).write_text(json.dumps(left_list(accts, _ints(a.pages)), default=str))
        return 0
    if a.cmd == "moved":
        out = {}
        for spec in a.plates:
            name, _, pair = spec.partition("=")
            first, _, second = pair.partition(":")
            if not (name and first and second):
                print("a plate is NAME=FIRST:SECOND, got %r" % spec, file=sys.stderr)
                return 2
            d = compare(load(first), load(second))
            out[name] = {k: v for k, v in d.items() if k != "rows"}
            print(moved_line(d, name))
        if a.json:
            pathlib.Path(a.json).write_text(json.dumps(out, default=str))
        return 0
    if a.cmd == "compare":
        d = compare(load(a.a), load(a.b), _ints(a.pages))
        print("paired by place %d (unchanged %d); only in the first %s; only in the second %s" % (
            d["paired"], d["unchanged"], d["only_in_first"] or "none", d["only_in_second"] or "none"))
        for layer, kind, q, mv, n in d["moved"]:
            print("  %-10s %-28s %-30s %-28s %5d" % (layer, kind, q, mv, n))
        for kind, was, now, n in d["ends"]:
            print("  EXPORT     %-28s %s  ->  %s   %d" % (kind, was, now, n))
        for r in d["rows"][:a.list]:
            print("    p%s sys %s staff %s bar %s  %s %s: %s -> %s" % (*r["place"], r["layer"], r["quantity"], r["was"], r["now"]))
        if a.json:
            pathlib.Path(a.json).write_text(json.dumps(d, default=str))
        return 0
    if a.cmd == "follow":
        items: List[dict] = []
        for sp in a.score:
            items += json.loads(pathlib.Path(sp).read_text())["items"]
        f = follow_with_truth(load(a.account), items, pathlib.Path(a.xml).read_text())
        for what, verdict, path, layer, rule, n in f["table"]:
            print("  %-7s %-6s %-62s %-10s %-30s %5d" % (what, verdict, path, layer, rule, n))
        print("every change of a standing answer on one of his notes (before -> after, by his truth):")
        for what, layer, rule, before, after, n in f["changes"]:
            print("  %-7s %-10s %-30s %s -> %s  %5d" % (what, layer, rule, before, after, n))
        if a.json:
            pathlib.Path(a.json).write_text(json.dumps(f, default=str))
        return 0
    if a.cmd == "truth":
        t = truth_table(json.loads(pathlib.Path(a.ledger).read_text()))
        for plate, kinds in t.items():
            print(plate)
            for kind, row in sorted(kinds.items(), key=lambda kv: -kv[1]["his"]):
                print("  %-10s his %5d  right %5d  first lost at %s  hangs %d  cannot tell %d  ours extra %d" % (
                    kind, row["his"], row["right"], json.dumps(row["lost"], sort_keys=True), row["hangs"], row["cannot_tell"], row["extra"]))
        if a.json:
            pathlib.Path(a.json).write_text(json.dumps(t, default=str))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
