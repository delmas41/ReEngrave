"""ROADMAP 2.679 -- THE NOTE JOURNEY: every note of Sean's answered bars, right and wrong alike, followed through every stage; one row per
note saying what each stage HELD for its pitch, its length and whether it exists, against his answer; the first stage that had his answer;
every stage where the answer changed. PATH: STAGED tooling. A checking tool: it reads a saved read, files no row, decides nothing, changes
no byte of any written file, and nothing in the pipeline imports it.

Sean, 2026-12-26: *"Do we have somewhere that has tracked what has happened to every note at every stage and what that stage has done to
that note? Have we done that before?"* and *"Send out a fable agent to build it and then analyze the data to recommend where we might be
losing notes. It would need to know when in any of the stages it gets the answer correct and if it changes."*

WHAT EXISTED, AND WHAT THIS ADDS (built ON each, none rebuilt):
  * `trace` (2026-09-18) walks ONE subject of a live record through the stages; it knows nothing of his truth. Its stage map
    (`trace.stage_of_decider`) is the one this module uses: a verdict whose decider no stage claims RAISES here (`Unplaced`).
  * `loss_ledger` (2.601) names the FIRST loss of every WRONG mark. Its matching of his note to our mark by place and beat is reused whole
    (`hosts_at`, `note_missing`, `Geo`, `Symbols`, `Record`, the cut-bar map): no second matcher.
  * `bar_truth.score_file` is the one scorer: every row here carries the scorer's own item, and the table's totals are reconciled with it.
  * `layers.follow_with_truth` (2.656) followed his WRITTEN notes through the DECIDED pitch and duration verdicts only. This table adds the
    notes that were never written, the GATHER readers, the candidates of an open answer, the inputs (clef, key) and the written file's colour.

THE ROW (one per note of his truth on the asked pages; `journey.<plate>.p<page>.jsonl`): who and where (instrument, bar, beat), his pitch and
length, how it was tied to a mark of ours, the inputs in force (clef, key, the part's transposition), then for each of three answers --
EXISTS, PITCH, LENGTH -- one cell per stage (GATHER, ADJUDICATE, EVALUATE, INFER, EXPORT) with what the stage held and a judgement against
his answer: RIGHT / OPEN-WITH-HIS (not settled, his among the candidates) / OPEN-WITHOUT-HIS / WRONG / SILENT (nothing held); and the derived
facts: `first` (the first stage, and the reader or rule, that had his answer), `changes` (every change of the standing answer with the row
that made it) and `story` (one phrase per answer).

HOW A CELL IS FILLED -- from the record's own rows, never a second copy of a rule:
  GATHER      the rows filed AT the note's own mark (and at the sign boxes standing before it, found as the ledger finds them) whose quantity
              is an input of the answer. The inputs are DERIVED per page: the declared `wants` of the ADJUDICATE decisions of the answer's
              quantities (`adjudicate.REGISTRY`) plus the quantities of the rows the page's own verdicts cite (`used`, `basis`). A reader's
              row is JUDGED only where `INTERPRET` says what its value states (a place on the staff, a sign, a head's fill, a flag); every
              other input row is SHOWN and counted `shown, not judged`; a row at the mark that is no input is counted under `other_rows`.
  ADJUDICATE  the verdicts of the answer's quantities at the mark, by the deciders `trace` attributes to ADJUDICATE.
  EVALUATE, INFER  the same, by stage: the standing answer after each verdict, and each change with its rule.
  EXPORT      what the written file holds at the mark: the scorer's own item, the `<note rg=...>` it stamps, its colour and candidates.
PITCH is two things, shown apart: the PLACE (letter and octave: the head's place on the staff under the clef in force) and the SIGN (the
key, a sign printed before the note, a sign carried along the bar). His truth carries no clef and no key: where the head's place gives his
note under ANOTHER clef for a whole bar, or his signs fit another key for a whole line, the row says so (`input_cause`) and the loss is
counted on that input, not on the head. Both are OUR derivations from his pitches and are labelled so.

    python3 -m tools.omr.staged.note_journey read  --plate brahms --pages 1,4 --gathered G.gathered.json --out DIR      # re-decide a saved gather, export, table
    python3 -m tools.omr.staged.note_journey read  --plate litolff-fullsize --pages 1,2,3 --record R.record.json --written DIR/whole --out DIR
                                                   # page by page: rows streamed from the record; the written side as already exported
    python3 -m tools.omr.staged.note_journey note  DIR --page 3 --who Clarinet --bar 101 [--beat 0]
    python3 -m tools.omr.staged.note_journey compare DIR_A DIR_B
    python3 -m tools.omr.staged.note_journey analyse DIR [DIR ...]

BOX OR INK. This module reads no ink and no box as a value. A box is used only to say WHICH mark of ours stands at his note's place (the
ledger's own matching) and which sign boxes stand before it; every value shown is a row of the record or an element of the written file.
"""
from __future__ import annotations

import argparse
import collections
import gzip
import itertools
import json
import os
import pathlib
import re
import sys
import time
from typing import Any, Dict, Iterable, Iterator, List, Optional, Sequence, Tuple

from . import bar_truth as BT
from . import loss_ledger as LL

#: An instrument: it names quantities, reason words and detail keys to REPORT them, never to decide (`wiring`).
DERIVED_CHECK = True

STAGES = ("GATHER", "ADJUDICATE", "EVALUATE", "INFER", "EXPORT")
RIGHT, OPEN_WITH, OPEN_WITHOUT, WRONG, SILENT = "RIGHT", "OPEN-WITH-HIS", "OPEN-WITHOUT-HIS", "WRONG", "SILENT"
JUDGEMENTS = (RIGHT, OPEN_WITH, OPEN_WITHOUT, WRONG, SILENT)
ANSWERS = ("exists", "pitch", "length")
#: the verdict quantities that ARE each answer (the definition of the answer; the readers are derived from these, never listed)
ROOTS = {"place": ("pitch",), "sign": ("accidental",), "length": ("duration",)}
#: the ADJUDICATE decisions that speak about each answer before its root exists (a head's place decided from its ledger lines; a sign tied
#: to its note; is the box a note, and whose). Their declared `wants` give the GATHER readers.
ADJ = {"place": ("notehead_position", "half_note_head_place"), "sign": ("accidental_owner", "sign_before_note", "sign_by_its_ink"),
       "length": ("duration", "head_stem", "stem_value", "dot_role"),
       "exists": ("notehead_is_not_a_notehead", "glyph_owner", "notehead_is_a_whole_rest", "notehead_is_an_eighth_rest")}
COMMON_CLEFS = ("treble", "bass", "alto", "tenor")
SIGN_ALTER = {"b": -1, "flat": -1, "#": 1, "sharp": 1, "natural": 0, "bb": -2, "##": 2, "x": 2}
ALTER_SIGN = {-2: "bb", -1: "b", 0: "natural", 1: "#", 2: "##"}
_FLATS, _SHARPS = "BEADGCF", "FCGDAEB"
TYPE_LEVELS = {"eighth": 1, "16th": 2, "32nd": 3, "64th": 4}
_GLYPH = re.compile(r"glyph/-?\d+/\d+/\d+/\d+/\d+")
_NOTE = re.compile(r"<note\b([^>]*)>(.*?)</note>", re.S)
_ATTR = re.compile(r'([\w:-]+)="([^"]*)"')
_GUESS = re.compile(r"reengrave:guessed (\{.*?\})\s*</other-(?:notation|direction)>", re.S)
_XPITCH = re.compile(r"<step>([A-G])</step>(?:\s*<alter>(-?[\d.]+)</alter>)?\s*<octave>(-?\d+)</octave>")
ROW_DROP = ("considered", "correlated")


class Unplaced(RuntimeError):
    """A row of the record this tool cannot place in a stage, or an item of the scorer it cannot put in a row. Never skipped."""


# ───────────────────────────── 1. the rows of one page of a read ─────────────────────────────

def page_of(subject: Optional[str]) -> Optional[int]:
    p = (subject or "").split("/")
    return int(p[1]) if len(p) >= 2 and p[1].lstrip("-").isdigit() else None


def _vnum(rid: Any) -> int:
    try:
        return int(str(rid).split(":")[1])
    except (IndexError, ValueError):
        return 0


def lean(row: Dict[str, Any]) -> Dict[str, Any]:
    """A row without the evidence lists the table never follows; `used` and a short `basis` (the rows a verdict cites) are kept."""
    out = {k: v for k, v in row.items() if k not in ROW_DROP}
    b = out.get("basis")
    if not (isinstance(b, list) and 0 < len(b) <= 40):
        out.pop("basis", None)
    return out


class Rows:
    """Every row of ONE page of a read (and the rows filed on the document), by subject. `obs` holds observations and abstentions (an
    abstention has a `reason` and no `value`); `ver` the verdicts in the order they were filed."""

    def __init__(self) -> None:
        self.obs: Dict[str, List[dict]] = collections.defaultdict(list)
        self.ver: Dict[str, List[dict]] = collections.defaultdict(list)
        self.by_id: Dict[str, dict] = {}
        self._names: Optional[Dict[str, List[dict]]] = None
        self._inputs: Optional[Dict[str, set]] = None
        self._infer_first: Optional[int] = None

    def add(self, kind: str, row: Dict[str, Any]) -> None:
        row = dict(row, _k=kind)
        (self.ver if kind == "v" else self.obs)[row.get("subject") or ""].append(row)
        if row.get("id"):
            self.by_id[row["id"]] = row

    def close(self) -> "Rows":
        for vs in self.ver.values():
            vs.sort(key=lambda v: _vnum(v.get("id")))
        return self

    def phase(self, v: dict) -> str:
        """The COLUMN a verdict is shown under. ADJUDICATE and INFER are their own; an EVALUATE verdict filed after the page's first INFER
        verdict belongs to the bounded second EVALUATE pass that follows INFER (`pipeline.decide`) and is shown under INFER, said as such."""
        st = stage_of(v.get("decider"))
        if st != "EVALUATE":
            return st
        return "EVALUATE" if _vnum(v.get("id")) < self.infer_first() else "INFER"

    def infer_first(self) -> int:
        """The number of the page's first INFER verdict (a cut read carries the number of the page it was cut from)."""
        if self._infer_first is None:
            ids = [_vnum(x.get("id")) for vs in self.ver.values() for x in vs if stage_of(x.get("decider")) == "INFER"]
            self._infer_first = min(ids) if ids else 1 << 60
        return self._infer_first

    def said(self, v: dict) -> str:
        st = stage_of(v.get("decider"))
        return "EVALUATE, second pass" if st == "EVALUATE" and self.phase(v) == "INFER" else st

    def filed(self, subject: str, *quantities: str) -> List[dict]:
        return [v for v in self.ver.get(subject, ()) if v.get("quantity") in quantities]

    def at(self, subject: str, quantity: Optional[str] = None) -> List[dict]:
        return [o for o in self.obs.get(subject, ()) if quantity is None or o.get("quantity") == quantity]

    def naming(self, subject: str) -> List[dict]:
        """The verdicts filed on ANOTHER glyph that name this one in their value, candidates or detail (a sign tied to its note, a dot given
        to its head): found by the key itself, so a new kind of tie appears without an edit here."""
        if self._names is None:
            self._names = collections.defaultdict(list)
            for s, vs in self.ver.items():
                if not s.startswith("glyph/"):
                    continue
                for v in vs:
                    blob = json.dumps([v.get("value"), v.get("candidates"), v.get("detail")], default=str)
                    for g in set(_GLYPH.findall(blob)):
                        if g != s:
                            self._names[g].append(v)
        return self._names.get(subject, [])

    def inputs(self) -> Dict[str, set]:
        """Per answer part, the quantities that are its inputs on THIS page -- derived: the declared wants of its ADJUDICATE decisions, and the
        quantities of the rows this page's own verdicts of the part cite."""
        if self._inputs is None:
            out: Dict[str, set] = {}
            for part, qs in ADJ.items():
                want = set()
                for q in qs:
                    want |= declared_wants(q)
                cite = set(qs) | set(ROOTS.get(part, ()))
                for vs in self.ver.values():
                    for v in vs:
                        if v.get("quantity") in cite:
                            for rid in itertools.chain(v.get("used") or (), v.get("basis") or ()):
                                r = self.by_id.get(rid) if isinstance(rid, str) else None
                                if r is not None:
                                    want.add(r.get("quantity"))
                out[part] = want - set(itertools.chain.from_iterable(ADJ.values())) - {"pitch", "accidental", "duration"}
            self._inputs = out
        return self._inputs


_WANTS: Dict[str, set] = {}


def declared_wants(quantity: str) -> set:
    """What the ADJUDICATE decision of `quantity` declares it reads (`adjudicate.REGISTRY`; `inventory --check` holds each declaration to the
    decision's body). A quantity no decision owns has none."""
    if quantity not in _WANTS:
        from . import adjudicate as A
        A._ensure_decisions()
        spec = A.REGISTRY.get(quantity)
        _WANTS[quantity] = {str(getattr(w, "value", w)) for w in (spec.wants if spec is not None else ())}
    return _WANTS[quantity]


_STAGE: Dict[str, str] = {}


def stage_of(decider: Optional[str]) -> str:
    """The stage that wrote a verdict: `trace.stage_of_decider`, the pipeline's own map. A decider no stage claims RAISES."""
    d = decider or ""
    if d not in _STAGE:
        from . import trace as T
        s = T.stage_of_decider(d)
        if s not in STAGES:
            raise Unplaced("a verdict by %r belongs to no stage (trace.stage_of_decider says %s): the table cannot place it" % (d, s))
        _STAGE[d] = s
    return _STAGE[d]


def rows_path(written: pathlib.Path, page: int) -> pathlib.Path:
    return written.with_name(written.name + ".rows.p%d.jsonl.gz" % page)


def write_rows(path: pathlib.Path, triples: Iterable[Tuple[str, dict]]) -> int:
    n = 0
    with gzip.open(path, "wt", compresslevel=3) as fh:
        for kind, row in triples:
            fh.write(json.dumps(dict(lean(row), _k=kind), default=str) + "\n")
            n += 1
    return n


def load_rows(path: pathlib.Path) -> Rows:
    r = Rows()
    with gzip.open(path, "rt") as fh:
        for line in fh:
            row = json.loads(line)
            k = row.pop("_k")
            if k == "meta":
                r._infer_first = row.get("infer_first")
                continue
            r.add(k, row)
    return r.close()


def stream_record_rows(record: pathlib.Path, pages: Sequence[int], written: pathlib.Path, log=print) -> None:
    """Cut the rows of `pages` (and the rows on no page) out of a saved record into one small file per page, in ONE streamed pass per array
    (`judged.iter_array`): the record is never loaded whole. A page file that exists is kept."""
    from .judged import iter_array
    todo = [p for p in pages if not rows_path(written, p).exists()]
    if not todo:
        return
    t0 = time.time()
    fhs = {p: gzip.open(str(rows_path(written, p)) + ".tmp", "wt", compresslevel=3) for p in todo}
    try:
        for kind, key in (("o", "observations"), ("a", "abstentions"), ("v", "verdicts")):
            n = 0
            for row in iter_array(record, key):
                pg = page_of(row.get("subject"))
                for p in ([pg] if pg in fhs else (todo if pg is None else ())):
                    fhs[p].write(json.dumps(dict(lean(row), _k=kind), default=str) + "\n")
                    n += 1
            log("  rows of p%s: %s kept %d (%.0fs)" % (",".join(map(str, todo)), key, n, time.time() - t0))
    finally:
        for fh in fhs.values():
            fh.close()
    for p in todo:
        os.replace(str(rows_path(written, p)) + ".tmp", rows_path(written, p))


# ───────────────────────────── 2. the written side of a read ─────────────────────────────

def written_notes(xml: str) -> Dict[str, Dict[str, Any]]:
    """`{mark key: what the file writes on it}` read off the file itself: a note's spelled pitch, its length in quarters, its colour, the
    candidates of a guess; a rest; a copy not printed. The first printed element of a key stands."""
    out: Dict[str, Dict[str, Any]] = {}
    for m in _NOTE.finditer(xml):
        attrs = dict(_ATTR.findall(m.group(1)))
        rg, body = attrs.get("rg"), m.group(2)
        if not rg or attrs.get("print-object") == "no":
            continue
        p = _XPITCH.search(body)
        ty = re.search(r"<type>([^<]+)</type>", body)
        dots = body.count("<dot")
        colour = attrs.get("color")
        rec = dict(kind="rest" if "<rest" in body else "note", pitch=BT.pname(p.group(1), int(p.group(3)), int(float(p.group(2) or 0))) if p else None,
                   type=ty.group(1) if ty else None, dots=dots, q=BT._type_q(ty.group(1), dots) if ty else None,
                   colour="blue" if colour == BT.BLUE else "red" if colour == BT.RED else "plain", guessed=[], chord="<chord" in body)
        for g in _GUESS.findall(body):
            try:
                rec["guessed"].append(json.loads(g))
            except ValueError:
                rec["guessed"].append({"unparsed": g[:200]})
        out.setdefault(rg, rec)
    return out


def export_result(result: Dict[str, Any], pages: Sequence[int], written: pathlib.Path, plate: str, log=print) -> None:
    """Write the written side of a read from a finished result with the same calls a lane report's arm makes (`lane_report.run_arm`): the
    traced file, its symbols, its small record with the lean reads -- and beside them what only this process can keep: the exporter's own
    filing (`mark_ends.Filing`) and each asked page's rows."""
    from . import export as E
    from . import lane_report as L
    from .judged import _QUANTITIES as JQ
    from . import red_bar_reasons as RBR
    rec = result["record"]
    obs = rec["observations"]
    boxes = L.glyph_boxes(obs)
    with L.traced_export():
        xml, report = E.to_musicxml(result)
    cp = set(pages)
    sym = L.parse_symbols(xml, boxes)
    written.parent.mkdir(parents=True, exist_ok=True)
    written.with_name(written.name + ".musicxml").write_text(xml)
    mini = {"observations": [o for o in obs if o.get("quantity") == "glyph_box"], "abstentions": [],
            "verdicts": [v for v in rec["verdicts"] if v["quantity"] in JQ], "lean_reads": L.lean_reads(rec, cp)}
    written.with_name(written.name + ".mini-record.json").write_text(json.dumps(mini, default=str))
    written.with_name(written.name + ".extra.json").write_text(json.dumps([v for v in rec["verdicts"] if v["quantity"] in L.EXTRA_QUANTITIES], default=str))
    out = dict(plate=plate, arm="journey", hosts=[h for h in sym["hosts"] if h["page"] is None or h["page"] in cp],
               loose=[d for d in sym["loose"] if d.get("page") is None or d["page"] in cp], unprinted=sym.get("unprinted"),
               red_bar_reasons=RBR.restrict(report["red_bar_reasons"], cp) if report.get("red_bar_reasons") else None)
    written.with_name(written.name + ".symbols.json").write_text(json.dumps(out, default=str))
    filing = E.filing_of(report)
    if filing is not None:
        with gzip.open(written.with_name(written.name + ".filing.json.gz"), "wt") as fh:
            json.dump(filing.to_json(), fh, default=str)
    for p in pages:
        n = write_rows(rows_path(written, p), itertools.chain(
            (("o", o) for o in obs if page_of(o.get("subject")) in (p, None)),
            (("a", a) for a in rec.get("abstentions") or () if page_of(a.get("subject")) in (p, None)),
            (("v", v) for v in rec["verdicts"] if page_of(v.get("subject")) in (p, None))))
        log("  p%d: %d rows kept beside the written file" % (p, n))


def result_from_gathered(path: pathlib.Path, plant: Sequence[str] = ()) -> Dict[str, Any]:
    """Re-decide a saved GATHER on this tree (`review.rerun`: the pipeline's own `decide`), as a lane report's ADJUDICATE replay does.
    `plant` is the control's own fault: SUBJECT:QUANTITY:DELTA adds DELTA to that gathered reading (and to its rounded place) first."""
    from .record_io import load_record
    from .review import rerun as RR
    r = load_record(str(path))
    rec = r.get("record", r)
    rec["verdicts"] = []
    for spec in plant:
        subject, quantity, delta = spec.rsplit(":", 2)
        hit = [o for o in rec["observations"] if o.get("subject") == subject and o.get("quantity") == quantity and isinstance(o.get("value"), (int, float))]
        if not hit:
            raise SystemExit("--plant %s: no numeric %s reading at %s in %s" % (spec, quantity, subject, path))
        for o in hit:
            o["value"] = o["value"] + float(delta)
            if isinstance(o.get("detail"), dict) and isinstance(o["detail"].get("rounded"), (int, float)):
                o["detail"]["rounded"] = o["detail"]["rounded"] + int(float(delta))
        print("  PLANTED (the control's own fault): %s %s moved by %s on %d row(s)" % (subject, quantity, delta, len(hit)))
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    return {"record": log.to_json(), "summary": log.summary()}


class Written:
    """The written side of one read on its asked pages: the file, the scorer's items, and the ledger's own context for placing them."""

    def __init__(self, written: pathlib.Path, plate: str, pages: Sequence[int], truth=None):
        self.base, self.plate, self.pages = written, plate, list(pages)
        f = lambda suf: written.with_name(written.name + suf)       # noqa: E731
        self.xml = f(".musicxml").read_text()
        mini = f(".mini-record.json")
        self.truth = BT.load_truth(plate) if truth is None else truth
        self.res = BT.score_file(self.xml, plate, pages, truth=self.truth, record=mini if mini.exists() else None)
        self.notes = written_notes(self.xml)
        self.his_cell = LL.his_cell_map(self.res.get("our_to_his"))
        LL._HIS_CELL = self.his_cell
        try:
            covered = self.res["covered"]
            self.rec = LL.Record(mini if mini.exists() else None, covered)
            self.sym = LL.Symbols(f(".symbols.json") if f(".symbols.json").exists() else None, covered)
            self.ctx = LL.Ctx(plate, self.rec, self.sym, LL.Arcs(f(".extra.json") if f(".extra.json").exists() else None, covered),
                              LL.Geo(self.sym, self.rec))
        finally:
            LL._HIS_CELL = {}
        self.items = self.res["items"]
        for i in self.items:
            k = (i["page"], i["system"], i["staff"], i["cell"])
            self.ctx.items_by_cell.setdefault(k, []).append(i)
            if i["verdict"] == "right":
                self.ctx.right_by_cell.setdefault(k, []).append(i)
        self.filing = None
        if f(".filing.json.gz").exists():
            with gzip.open(f(".filing.json.gz"), "rt") as fh:
                self.filing = json.load(fh)


# ───────────────────────────── 3. what a reading says (the only interpretation in this module) ─────────────────────────────

def _pos(v: Any) -> Optional[int]:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return int(round(x)) if -40 < x < 60 else None


def _sign_word(x: Any) -> Optional[str]:
    s = str(x or "")
    for w, k in (("DoubleSharp", "##"), ("DoubleFlat", "bb"), ("Natural", "natural"), ("natural", "natural"), ("Flat", "b"), ("flat", "b"),
                 ("Sharp", "#"), ("sharp", "#")):
        if w in s:
            return k
    return s if s in ("b", "#", "bb", "##") else None


def _place_of_row(r: dict) -> List[int]:
    q, v, d = r.get("quantity"), r.get("value"), r.get("detail") or {}
    if "value" not in r:
        return []
    if q == "off_staff_by_own_ink":
        return [x for x in [_pos(d.get("position"))] if x is not None]
    if q == "half_note_heads_along_stem":
        return [x for x in [_pos(v)] if x is not None]
    if isinstance(v, list):
        return [x for x in (_pos(i) for i in v) if x is not None] if q == "head_place_second_look" else []
    x = _pos(d.get("rounded")) if d.get("rounded") is not None else _pos(v)
    return [x] if x is not None else []


#: quantity -> (the answer part it speaks about, what its value states). A row of an input quantity not named here is shown, not judged.
INTERPRET: Dict[str, Tuple[str, Any]] = {
    "notehead_staff_position": ("place", _place_of_row), "notehead_staff_position_ink": ("place", _place_of_row),
    "far_head_ledger_position": ("place", _place_of_row), "far_head_owner_ledger": ("place", _place_of_row),
    "off_staff_by_own_ink": ("place", _place_of_row), "head_place_second_look": ("place", _place_of_row),
    "half_note_heads_along_stem": ("place", _place_of_row),
    "glyph_box": ("sign", lambda r: [k for k in [_sign_word((r.get("value") or [""])[0])] if k]),
    "accidental_staff_position": ("sign", lambda r: [k for k in [_sign_word((r.get("detail") or {}).get("alteration"))] if k]),
    "sign_own_ink": ("sign", lambda r: [k for k in (_sign_word(x[0] if isinstance(x, list) and x else x) for x in (r.get("value") or [])) if k]),
    "sign_before_note_ink": ("sign", lambda r: [k for k in [_sign_word((r.get("detail") or {}).get("kind"))] if k]
                             or [k for k in (_sign_word(c) for c in ((r.get("detail") or {}).get("candidates") or [])) if k]),
    "notehead_class": ("length", lambda r: ["hollow" if ("Half" in str(r.get("value")) or "Whole" in str(r.get("value"))) else "filled"]),
    "head_ink": ("length", lambda r: [str(r.get("value"))] if r.get("value") in ("hollow", "filled") else []),
    "flag": ("length", lambda r: ["flag:%d" % (2 if "16th" in str(r.get("value")) else 3 if "32nd" in str(r.get("value")) else 1)]),
}


def short(x: Any, n: int = 90) -> str:
    s = x if isinstance(x, str) else json.dumps(x, default=str)
    return s if len(s) <= n else s[:n] + "..."


def key_alter(fifths: Optional[int], step: str) -> int:
    if fifths is None:
        return 0
    if fifths < 0:
        return -1 if step in _FLATS[:-fifths] else 0
    return 1 if step in _SHARPS[:fifths] else 0


def pitch_at(pos: int, clef: Optional[str]) -> Optional[str]:
    """The pipeline's own conversion of a place on the staff to a letter and octave (`pitch_resolver._pitch_from_position`)."""
    if clef is None:
        return None
    from ..pitch_resolver import _pitch_from_position
    return _pitch_from_position(int(pos), clef)


def spelled(letter_octave: Optional[str], sign: Optional[str]) -> Optional[str]:
    """A note's two decisions as one spelled pitch in the scorer's spelling: its letter and octave, and its sign (none and natural alike)."""
    m = re.fullmatch(r"([A-G])(-?\d+)", str(letter_octave or ""))
    if not m:
        return None
    a = SIGN_ALTER.get(str(sign), 0) if sign not in (None, "None", "") else 0
    return BT.pname(m.group(1), int(m.group(2)), a)


def worst(*js: str) -> str:
    order = (WRONG, OPEN_WITHOUT, SILENT, OPEN_WITH, RIGHT)
    return min(js, key=order.index)


def judge_set(held: Sequence[Any], his: Any, decided: bool) -> str:
    held = [h for h in held if h is not None]
    if not held:
        return SILENT
    if decided and len(set(held)) == 1:
        return RIGHT if held[0] == his else WRONG
    return OPEN_WITH if his in held else OPEN_WITHOUT


# ───────────────────────────── 4. his notes, and the mark of ours that stands at each ─────────────────────────────

def his_notes(bar: dict) -> List[dict]:
    """The notes of one answered bar in the scorer's own order and naming (`bar_truth.parse_bar`, `_items_of`), with what he gave of each."""
    out, seen = [], set()
    for v in BT.parse_bar(bar["events"]):
        for t, e in zip(BT.onsets(v), v):
            t = round(t, 4)
            if e["rest"]:
                continue
            for p in e["pitches"]:
                nm = BT.pname(p["step"], p["octave"], p["alter"])
                k = (t, nm, e["dur_q"])
                if k in seen:           # two voices on one head are one note on the page (the scorer's rule)
                    continue
                seen.add(k)
                out.append(dict(t=t, pitch=nm, step=p["step"], octave=p["octave"], alter=p["alter"], printed_sign=bool(p.get("natural")),
                                q=e["dur_q"], type=e["type"], dots=e["dots"], tie=BT.ptied(p, e), sub="beat %g %s" % (t, nm)))
    return out


def tie_to_mark(W: Written, n: dict, place: Tuple[int, int, int, int], pit: Optional[dict], vit: Optional[dict], used: set) -> Dict[str, Any]:
    """Which mark of ours stands at his note: the ledger's matching, nothing else. Returns {subject, how, fate}."""
    if pit is None:
        raise Unplaced("his note %s at %s has no pitch item from the scorer" % (n["sub"], place))
    if pit.get("cut"):
        f = LL.cut_fate(pit)
        return dict(subject=None, how="%s: %s" % (f["stage"], f["reason"]), fate=f)
    ctx = W.ctx
    if pit["verdict"] in ("right", "wrong"):
        rest = pit.get("got") == "a rest"
        hs = [h for h in (LL.hosts_at(ctx, place, n["t"], "rest") if rest else LL.hosts_at(ctx, place, n["t"], "note", pit.get("got")))
              if h["rg"] not in used]
        want_q = float(vit["got"]) if vit is not None and vit.get("got") not in (None, "") else None
        same = [h for h in hs if want_q is not None and LL.host_beats(h) is not None and abs(LL.host_beats(h) - want_q) < 1e-6]
        h = (same or hs or [None])[0]
        if h is None:
            return dict(subject=None, how="the scorer answers it %s (%s); no written mark of that pitch at his beat is in the symbols file"
                        % (pit["verdict"], pit.get("got")), fate=None)
        used.add(h["rg"])
        return dict(subject=h["rg"], how="the written %s at his beat" % ("rest" if rest else "note %s" % pit.get("got")), fate=None)
    f = LL.note_missing(ctx, pit)
    box = (f.get("evidence") or {}).get("box")
    shared = f["stage"] in (LL.UNDER, LL.OTHER_KIND) or box in used          # the box is another note's, or another kind of mark
    if box and not shared:
        used.add(box)
    return dict(subject=None if shared else box, near=box if shared else None, how="%s -- %s" % (f["stage"], f.get("how") or f.get("reason")), fate=f,
                slid=LL.bar_slid(ctx, place))


# ───────────────────────────── 5. the cells ─────────────────────────────

def _reader_line(r: dict, says: Any = None, j: Optional[str] = None, note: str = "") -> Dict[str, Any]:
    out = dict(quantity=r.get("quantity"), reader=r.get("reader") or r.get("decider"), id=r.get("id"), at=r.get("subject"))
    if "outcome" in r:
        out.update(outcome=r.get("outcome"), reason=r.get("reason"), value=short(r.get("value"), 70))
        if r.get("candidates"):
            out["candidates"] = short([c.get("value") if isinstance(c, dict) else c for c in r["candidates"]], 120)
    elif "value" in r:
        out["value"] = short(r.get("value"), 70)
    else:
        out.update(declined=True, reason=r.get("reason"))
    if says is not None:
        out["says"] = says
    if j:
        out["j"] = j
    if note:
        out["note"] = note
    return out


def sign_boxes_before(W: Written, subject: str) -> List[str]:
    """The sign boxes standing before a head, as the ledger looks for them (`loss_ledger.note_wrong`): within three spaces to its left and
    three steps of its height; a box says where to look and nothing more."""
    b = W.rec.by_subject.get(subject)
    st = W.ctx.geo.step(b.page) if b is not None else None
    if b is None or not st:
        return []
    sp, bx = 2 * st, b.box
    return [a.subject for a in W.rec.boxes.get(b.page, []) if a.cat == "accidental" and not a.cls.startswith("key")
            and bx[0] - 3.0 * sp <= a.cx <= bx[0] + 0.3 * sp and abs(a.cy - (bx[1] + bx[3]) / 2) <= 3 * st]


class Note:
    """One note of his, its mark of ours and the page's rows: builds the row."""

    def __init__(self, W: Written, R: Rows, n: dict, bar: dict, page: int, tie: Dict[str, Any], pit: dict, vit: Optional[dict], tied_in: Sequence[str] = ()):
        self.W, self.R, self.n, self.bar, self.page, self.tie, self.pit, self.vit, self.tied_in = W, R, n, bar, page, tie, pit, vit, tied_in
        self.s = tie.get("subject")
        pl = bar["place"]
        self.his_staff = "staff/%d/%d/%d" % (page, pl["system"], pl["staff"])
        self.w = W.notes.get(self.s) if self.s else None
        self.changes: Dict[str, List[dict]] = {"pitch": [], "length": [], "exists": []}
        self.shown_not_judged = collections.Counter()

    # ---- inputs ----
    def cell_staff(self) -> str:
        return "/".join(["staff"] + self.s.split("/")[1:4])

    def owner_staff(self) -> str:
        own = [v for v in self.R.filed(self.s, "glyph_owner") if v.get("outcome") == "decided" and v.get("value")] if self.s else []
        if own:
            return str(own[-1]["value"])
        return self.cell_staff() if self.s else self.his_staff

    def inputs(self) -> Dict[str, Any]:
        st = self.owner_staff()
        out: Dict[str, Any] = dict(staff=st, same_staff_as_his=st == self.his_staff, read_against=self.cell_staff() if self.s else None)
        for q in ("clef", "key_signature", "instrument", "part_transposition", "transposition_named"):
            vs = self.R.filed(st, q)
            if vs:
                v = vs[-1]
                val = v.get("value")
                out[q] = dict(outcome=v.get("outcome"), value=(val.get("name") if isinstance(val, dict) and "name" in val else short(val, 60)),
                              by=v.get("decider"), reason=v.get("reason"), stage=self.R.said(v),
                              earlier=[dict(outcome=x.get("outcome"), value=short(x.get("value"), 40), by=x.get("decider"), reason=x.get("reason"))
                                       for x in vs[:-1]] or None)
        return out

    def header_clef(self) -> Optional[str]:
        c = self.inp.get("clef")
        return str(c["value"]) if c and c["outcome"] == "decided" and c.get("value") not in (None, "null") else None

    def key(self) -> Optional[int]:
        k = self.inp.get("key_signature")
        try:
            return int(k["value"]) if k and k["outcome"] == "decided" else None
        except (TypeError, ValueError):
            return None

    # ---- a place read against one staff, said on the staff the note was given to ----
    def on_owner(self, value: Any, frame: Optional[str]) -> Tuple[Optional[int], str]:
        """A place is a count of steps from the top line of the staff it was read against. A head given to ANOTHER staff is re-expressed
        on that staff by the page's own distances between the two (the `glyph_band_distance` rows at the mark, one per candidate staff);
        with no such rows it cannot be, and is said as unplaced."""
        frame = frame or self.cell_staff()
        if frame == self.target:
            return _pos(value), ""
        if self._bands is None:
            self._bands = {}
            for r in self.R.at(self.s, "glyph_band_distance"):
                d = r.get("detail") or {}
                if d.get("candidate") and d.get("position_in_candidate") is not None:
                    self._bands[d["candidate"]] = float(d["position_in_candidate"])
        if frame in self._bands and self.target in self._bands:
            try:
                return _pos(float(value) + self._bands[self.target] - self._bands[frame]), "read against %s, said on the staff the note was given to" % frame
            except (TypeError, ValueError):
                return None, ""
        return None, "read against %s; no distance between the two staves is on the record" % frame

    def place_rows(self) -> List[Tuple[dict, List[int], str]]:
        out = []
        for r in self.R.at(self.s):
            q = r.get("quantity")
            if not (q in INTERPRET and INTERPRET[q][0] == "place" and q in self.place_inputs):
                continue
            if "value" not in r:
                out.append((r, [], ""))
                continue
            d = r.get("detail") or {}
            frame = d.get("candidate") if isinstance(d.get("candidate"), str) and d.get("candidate", "").startswith("staff/") else None
            if (frame or self.cell_staff()) == self.target:
                out.append((r, INTERPRET[q][1](r), ""))
            else:
                raw = r.get("value") if not isinstance(r.get("value"), list) else None
                vals = [raw] if raw is not None else INTERPRET[q][1](r)
                ps, note = [], ""
                for x in vals:
                    p, note = self.on_owner(x, frame)
                    if p is not None:
                        ps.append(p)
                out.append((r, ps, note))
        return out

    def clef_in_force(self, positions: Sequence[int]) -> Tuple[Optional[str], str]:
        """The clef EVALUATE named this head under: the staff's own clef where the pitch it wrote is that clef's reading of one of the
        head's places; else the clef that is (a clef printed inside the line); else the staff's clef, said as such."""
        head = self.header_clef()
        pv = [v for v in self.R.filed(self.s, "pitch") if v.get("outcome") == "decided" and v.get("value")]
        if pv:
            target = str(pv[-1]["value"])
            for c in ([head] if head else []) + [c for c in COMMON_CLEFS if c != head]:
                if any(pitch_at(p, c) == target for p in positions):
                    return c, "the staff's clef" if c == head else "a clef other than the staff's opening clef (%s): the one the written pitch %s fits" % (head, target)
        return head, "the staff's clef" if head else "no clef decided for the staff"

    # ---- EXISTS ----
    def exists(self) -> Dict[str, dict]:
        R, s, cells = self.R, self.s, {}
        fate = self.tie.get("fate")
        if s is None:
            why = self.tie["how"]
            g = dict(j=SILENT, text="no mark of ours of its own stands at his note: " + why)
            if fate is not None and fate["stage"] == LL.OTHER_KIND:
                g = dict(j=WRONG, text="boxed as another kind: " + why)
            cells["GATHER"] = g
            for st in STAGES[1:4]:
                cells[st] = dict(j=g["j"], text="(nothing to decide)", carried=True)
            cells["EXPORT"] = self.export_exists()
            return cells
        box = [r for r in R.at(s, "glyph_box") if "value" in r]
        if box:
            b = box[0]
            cls = str((b.get("value") or ["?"])[0])
            head = (b.get("detail") or {}).get("category") == "notehead" or cls.startswith("notehead")
            cells["GATHER"] = dict(j=RIGHT if head else WRONG, text="boxed %s by %s (confidence %s)" % (cls, b.get("reader"), short(b.get("score"), 5)),
                                   rows=[_reader_line(b)])
        else:
            first = (R.at(s) or [None])[0]
            cells["GATHER"] = dict(j=RIGHT if first is not None else SILENT, text=("found from ink with no box: %s by %s" % (first.get("quantity"), first.get("reader")))
                                   if first is not None else "no gathered row at this mark on the page's rows")
        state: Dict[str, Any] = {"kept": None, "owner": None}

        def after(v: dict) -> Tuple[str, str]:
            q, o, val = v.get("quantity"), v.get("outcome"), v.get("value")
            if q == "notehead_is_not_a_notehead":
                state["kept"] = (False if (o == "decided" and val in (True, "True")) else True if o == "decided" else None, v)
            elif q in ("notehead_is_a_whole_rest", "notehead_is_an_eighth_rest"):
                if o == "decided" and val not in (False, "False", None):
                    state["kept"] = (False, v)
            elif q == "glyph_owner":
                state["owner"] = (str(val) if o == "decided" else None, v)
            kept, own = state["kept"], state["owner"]
            if kept is not None and kept[0] is False:
                return WRONG, "refused as a note (%s: %s)" % (kept[1].get("quantity"), kept[1].get("reason"))
            if own is not None and own[0] is not None and own[0] != self.his_staff:
                return WRONG, "given to another staff (%s: %s)" % (own[0], own[1].get("reason"))
            if kept is not None and kept[0] is None:
                return (OPEN_WITH, "is it a note left open (%s)" % kept[1].get("reason"))
            if own is not None and own[0] is None and own[1].get("outcome") != "decided":
                return (OPEN_WITH, "its staff left open (%s)" % own[1].get("reason"))
            return (RIGHT, "kept as a note on his staff") if kept is not None or own is not None else (cells["GATHER"]["j"], "no decision yet")

        by: Dict[str, List[dict]] = collections.defaultdict(list)
        for v in R.filed(s, *ADJ["exists"]):
            nj, nt = after(v)
            by[R.phase(v)].append(dict(_reader_line(v), stage=R.said(v), then=nt, j=nj))
        prev = cells["GATHER"]
        for st in STAGES[1:4]:
            if by.get(st):
                cells[st] = dict(j=by[st][-1]["j"], text=by[st][-1]["then"], rows=by[st])
                self.note_change("exists", st, prev, cells[st], by[st], same_kind=False)
            else:
                cells[st] = dict(j=prev["j"], text=prev["text"], carried=True)
            prev = cells[st]
        cells["EXPORT"] = self.export_exists()
        if cells["EXPORT"]["j"] != prev["j"]:
            self.changes["exists"].append(dict(stage="EXPORT", by="export", reason=cells["EXPORT"].get("why") or cells["EXPORT"].get("filed") or "", row=None,
                                               was=prev["text"], now=cells["EXPORT"]["text"], j_from=prev["j"], j_to=cells["EXPORT"]["j"]))
        return cells

    def note_change(self, answer: str, stage: str, before: dict, after: dict, steps: Sequence[dict], same_kind: bool = True) -> None:
        """One change per stage: the standing answer on entry against the standing answer on leaving; the row named is the LAST row of the
        stage after which the answer stood as it left (the steps in between are kept in the cell)."""
        if before["j"] == after["j"] and (not same_kind or before.get("text") == after.get("text")):
            return
        final = (steps[-1].get("standing") or steps[-1].get("then")) if steps else None
        row = steps[-1] if steps else {}
        for i in range(len(steps) - 1, -1, -1):
            if (steps[i].get("standing") or steps[i].get("then")) != final or steps[i].get("j") != after["j"]:
                break
            row = steps[i]
        self.changes[answer].append(dict(stage=row.get("stage") or stage, by=row.get("reader") or stage.lower(), reason=row.get("reason"), row=row.get("id"),
                                         was=before.get("text"), now=after.get("text"), j_from=before["j"], j_to=after["j"]))

    def export_filed(self) -> Optional[str]:
        F = self.W.filing
        if not F or not self.s:
            return None
        rows = (F.get("marks") or {}).get(self.s) or []
        return "; ".join("%s%s%s" % (r[0], (": " + str(r[1])) if r[1] else "", (" (by %s)" % r[2]) if r[2] else "") for r in rows) or None

    def elsewhere(self) -> bool:
        return ((self.tie.get("fate") or {}).get("stage") == LL.ELSEWHERE) and self.w is not None

    def export_exists(self) -> Dict[str, Any]:
        v = self.pit["verdict"]
        filed = self.export_filed()
        if v in ("right", "wrong") and self.pit.get("got") != "a rest":
            return dict(j=RIGHT, text="written as a note (%s)" % ((self.w or {}).get("colour") or self.pit.get("flag") or "plain"), filed=filed)
        if v == "wrong":
            return dict(j=WRONG, text="written as a rest at his beat", filed=filed)
        if self.elsewhere():
            return dict(j=WRONG, text="written, but at another beat of the bar: %s" % (self.tie.get("slid") or self.tie["how"]), why="the bar's count slid", filed=filed,
                        seen=self.pit.get("seen"))
        fate = self.tie.get("fate") or {}
        why = filed or ("%s / %s" % (fate.get("reader"), fate.get("reason")) if fate else None)
        return dict(j=WRONG, text="not written%s" % ("; its bar carries a red mark" if self.pit.get("seen") in ("marked", "red") else "; NOTHING marks the place"),
                    why=why or "no reason kept beside this written file", filed=filed, seen=self.pit.get("seen"))

    # ---- PITCH ----
    def pitch(self) -> Dict[str, dict]:
        R, s, n = self.R, self.s, self.n
        his_lo, his_kind, his = "%s%d" % (n["step"], n["octave"]), ALTER_SIGN[n["alter"]], n["pitch"]
        cells: Dict[str, dict] = {}
        if s is None:
            for st in STAGES[:4]:
                cells[st] = dict(j=SILENT, text="no mark of ours to read")
            cells["EXPORT"] = self.export_pitch(None)
            return cells
        prs = self.place_rows()
        adj_place = []
        for v in R.filed(s, *ADJ["place"]):
            if v.get("outcome") == "decided" and _pos(v.get("value")) is not None:
                adj_place.append((v, [self.on_owner(v["value"], None)[0]]))
            elif v.get("outcome") == "narrowed":
                adj_place.append((v, [self.on_owner(c.get("value") if isinstance(c, dict) else c, None)[0] for c in v.get("candidates") or []]))
            else:
                adj_place.append((v, []))
        self.place_positions = sorted({p for _r, ps, _n in prs for p in ps} | {p for _v, ps in adj_place for p in ps if p is not None})
        clef, clef_how = self.clef_in_force(self.place_positions)
        self.clef, self.clef_how = clef, clef_how
        key = self.key()
        need_sign = n["alter"] != key_alter(key, n["step"])
        carried = any(o["step"] == n["step"] and o["octave"] == n["octave"] and o["alter"] == n["alter"] and o["t"] < n["t"]
                      for o in self.bar_notes) if need_sign else False
        first_of_bar = not any(o["step"] == n["step"] and o["octave"] == n["octave"] and o["t"] < n["t"] for o in self.bar_notes)
        self.sign_kind = "none" if not need_sign else "carried" if carried else "tied" if (n["pitch"] in self.tied_in and first_of_bar and not n["printed_sign"]) else "printed"
        self.sign_need = {"none": "none: the key in force gives it", "carried": "carried: an earlier note of his bar on this line has it",
                          "tied": "held over the barline: the note is tied from the bar before, where its sign stands",
                          "printed": "printed before this note" + (" (he marks it printed)" if n["printed_sign"] else "")}[self.sign_kind]
        # GATHER: place
        lines, held = [], []
        for r, ps, note in prs:
            if "value" not in r:
                lines.append(_reader_line(r))
                continue
            names = [pitch_at(p, clef) for p in ps]
            jr = judge_set(names, his_lo, decided=len(ps) == 1) if names else SILENT
            held.extend(names)
            lines.append(_reader_line(r, says=", ".join("%s (step %d)" % (nm, p) for nm, p in zip(names, ps)) or "no place", j=jr, note=note))
        for r in R.at(s):
            q = r.get("quantity")
            if q in self.place_inputs and not (q in INTERPRET and INTERPRET[q][0] == "place"):
                self.shown_not_judged[q] += 1
        jp = SILENT if not [h for h in held if h] else (RIGHT if all(h == his_lo for h in held if h) else OPEN_WITH if his_lo in held else WRONG)
        gplace = dict(j=jp, readers=lines, clef=clef, clef_how=clef_how)
        # GATHER: sign
        slines, kinds = [], []
        self.sign_boxes = sign_boxes_before(self.W, s)
        tied = {v.get("subject") for v in R.naming(s) if v.get("quantity") in ADJ["sign"]}
        for a in sorted(set(self.sign_boxes) | tied):
            for r in R.at(a):
                q = r.get("quantity")
                if q in INTERPRET and INTERPRET[q][0] == "sign" and "value" in r:
                    ks = INTERPRET[q][1](r)
                    kinds.append(ks)
                    slines.append(_reader_line(r, says="/".join(ks) or "no kind", j=judge_set(ks, his_kind, decided=len(set(ks)) == 1) if ks else SILENT,
                                               note="" if a in tied else "a sign box before the head; no decision names this note"))
        for r in R.at(s, "sign_before_note_ink"):
            ks = INTERPRET["sign_before_note_ink"][1](r) if "value" in r else []
            if ks or (r.get("detail") or {}).get("words"):
                kinds.append(ks)
                slines.append(_reader_line(r, says="/".join(ks) or "no kind", j=judge_set(ks, his_kind, decided=len(set(ks)) == 1) if ks else SILENT,
                                           note=short((r.get("detail") or {}).get("words") or "", 80)))
        flat = [k for ks in kinds for k in ks]
        if flat:
            js = RIGHT if all(set(ks) == {his_kind} for ks in kinds if ks) else OPEN_WITH if his_kind in flat else WRONG
            if self.sign_kind == "none" and his_kind not in flat:
                js = WRONG              # a sign read here that his note does not have
            elif self.sign_kind in ("carried", "tied") and js != WRONG:
                js = RIGHT
        else:
            js = RIGHT if self.sign_kind != "printed" else SILENT
        gsign = dict(j=js, readers=slines, need=self.sign_need, key=key)
        cells["GATHER"] = dict(j=self.combine(jp, js), place=gplace, sign=gsign,
                               text="place %s; sign %s" % (self._say(held, clef), "/".join(sorted(set(flat))) or "none read"))
        # ADJUDICATE: place verdicts, sign ties
        alines, aheld, adec = [], [], False
        for v, ps in adj_place:
            if R.phase(v) != "ADJUDICATE":
                continue
            nms = [pitch_at(p, clef) for p in ps if p is not None]
            if v.get("outcome") == "decided" and nms:
                aheld, adec = nms[:1], True
                alines.append(_reader_line(v, says="%s (step %d)" % (nms[0], ps[0]), j=RIGHT if nms[0] == his_lo else WRONG))
            elif v.get("outcome") == "narrowed":
                if not adec:
                    aheld = nms
                alines.append(_reader_line(v, says=", ".join(str(x) for x in nms), j=judge_set(nms, his_lo, False)))
            else:
                alines.append(_reader_line(v))
        ajp = (RIGHT if aheld[0] == his_lo else WRONG) if adec else judge_set(aheld, his_lo, False) if aheld else jp
        aplace = dict(j=ajp, verdicts=alines, carried=not (adec or aheld) or None)
        sl, sdec, snar = [], [], []
        for v in list(R.naming(s)) + R.filed(s, "sign_before_note"):
            if v.get("quantity") not in ADJ["sign"] or R.phase(v) != "ADJUDICATE":
                continue
            det = v.get("detail") or {}
            if v.get("quantity") == "accidental_owner":
                k = _sign_word(det.get("alteration")) or _sign_word(det.get("detector_class"))
                if v.get("outcome") == "decided" and v.get("value") == s:
                    sdec.append(k)
                    sl.append(_reader_line(v, says="%s tied to this note" % k, j=RIGHT if k == his_kind else WRONG))
                else:
                    sl.append(_reader_line(v, says="%s names this note, not tied to it" % k))
            elif v.get("outcome") == "decided":
                k = _sign_word(v.get("value")) or _sign_word(det.get("kind"))
                if k:
                    sdec.append(k)
                sl.append(_reader_line(v, says=("%s read before this note" % k) if k else "no sign", j=(RIGHT if k == his_kind else WRONG) if k else None))
            elif v.get("outcome") == "narrowed":
                ks = [k for k in (_sign_word(c.get("value") if isinstance(c, dict) else c) for c in v.get("candidates") or []) if k] \
                    or [k for k in (_sign_word(c) for c in det.get("candidates") or []) if k]
                snar.extend(ks)
                sl.append(_reader_line(v, says=("one of %s" % "/".join(ks)) if ks else "left open", j=judge_set(ks, his_kind, False) if ks else None))
            else:
                sl.append(_reader_line(v))
        if sdec:
            ajs = RIGHT if all(k == his_kind for k in sdec) else OPEN_WITH if his_kind in sdec else WRONG
        elif snar:
            ajs = OPEN_WITH if his_kind in snar else OPEN_WITHOUT
        else:
            ajs = RIGHT if self.sign_kind != "printed" else SILENT
        asign = dict(j=ajs, verdicts=sl, tied=sdec or None, open=snar or None)
        cells["ADJUDICATE"] = dict(j=self.combine(ajp, ajs), place=aplace, sign=asign,
                                   text="place %s; sign %s" % (self._say(aheld, clef) if (adec or aheld) else "no decision of its own (the gathered place stands)",
                                                               "/".join(str(k) for k in sdec) or ("one of " + "/".join(snar) if snar else "none tied")))
        part = alines if jp != ajp else sl          # the part of the pitch that moved names the row
        pick = [x for x in part if x.get("j") in (ajp if jp != ajp else ajs,)][-1:] or [x for x in part if x.get("outcome") == "decided"][-1:] or part[-1:]
        self.note_change("pitch", "ADJUDICATE", cells["GATHER"], cells["ADJUDICATE"], [dict(x, standing=cells["ADJUDICATE"]["text"], j=cells["ADJUDICATE"]["j"]) for x in pick],
                         same_kind=False)
        # EVALUATE, INFER: the standing pitch after each verdict, in the order the verdicts were filed
        cur: Dict[str, Optional[dict]] = {"pitch": None, "accidental": None}
        steps_by: Dict[str, List[dict]] = collections.defaultdict(list)
        for v in R.filed(s, "pitch", "accidental"):
            ph = R.phase(v)
            if ph == "ADJUDICATE":
                raise Unplaced("a %s verdict by %s at %s is attributed to ADJUDICATE: the table reads a note's pitch from EVALUATE on" % (v["quantity"], v.get("decider"), s))
            cur[v["quantity"]] = v
            cand, decided = self._standing_pitch(cur)
            place_only = cur["accidental"] is None and not decided        # an open place with no sign decided yet: only the place can be judged
            j = judge_set(cand, his_lo if place_only else his, decided) if cand else SILENT
            val = cand[0] if decided and cand else ("one of " + ", ".join(str(c) for c in cand) if cand else None)
            lo = cur["pitch"].get("value") if cur["pitch"] and cur["pitch"].get("outcome") == "decided" else None
            sg = cur["accidental"].get("value") if cur["accidental"] and cur["accidental"].get("outcome") == "decided" else None
            if lo is None and cur["pitch"] and cur["pitch"].get("outcome") == "narrowed":
                los = [str(c.get("value") if isinstance(c, dict) else c) for c in cur["pitch"].get("candidates") or []]
                pjx: Optional[str] = OPEN_WITH if his_lo in los else OPEN_WITHOUT
            else:
                pjx = (RIGHT if lo == his_lo else WRONG) if lo else None
            steps_by[ph].append(dict(_reader_line(v), stage=R.said(v), standing=val, j=j, place_j=pjx,
                                     sign_j=(RIGHT if SIGN_ALTER.get(str(sg), 0) == n["alter"] else WRONG) if lo else None))
        last_step = (steps_by.get("INFER") or steps_by.get("EVALUATE") or [{}])[-1]
        self.final = dict(place=last_step.get("place_j"), sign=last_step.get("sign_j"), by=last_step.get("reader"), reason=last_step.get("reason"),
                          reasons=[x.get("reason") for st in ("EVALUATE", "INFER") for x in steps_by.get(st, [])])
        prev = cells["ADJUDICATE"]
        for st in ("EVALUATE", "INFER"):
            if steps_by.get(st):
                x = steps_by[st][-1]
                cells[st] = dict(j=x["j"], text="%s" % x["standing"], steps=steps_by[st], place=dict(j=x["place_j"]), sign=dict(j=x["sign_j"]))
                self.note_change("pitch", st, prev, cells[st], steps_by[st], same_kind=st == "INFER")
            elif st == "EVALUATE":
                cells[st] = dict(j=SILENT, text="no pitch written by EVALUATE", place=dict(j=SILENT), sign=dict(j=SILENT))
                self.note_change("pitch", st, prev, cells[st], [], same_kind=False)
            else:
                cells[st] = dict(prev, carried=True, steps=None)
            prev = cells[st]
        cells["EXPORT"] = self.export_pitch(prev)
        return cells

    def _standing_pitch(self, cur: Dict[str, Optional[dict]]) -> Tuple[List[Optional[str]], bool]:
        p, a = cur["pitch"], cur["accidental"]
        if p is None or p.get("outcome") == "abstained":
            return [], False
        los = [str(p["value"])] if p.get("outcome") == "decided" else [str(c.get("value") if isinstance(c, dict) else c) for c in p.get("candidates") or []]
        if a is None or a.get("outcome") == "abstained":
            sgs: List[Any] = [None]
        elif a.get("outcome") == "decided":
            sgs = [a.get("value")]
        else:
            sgs = [c.get("value") if isinstance(c, dict) else c for c in a.get("candidates") or []] or [None]
        cand = [spelled(lo, sg) for lo in los for sg in sgs]
        return cand, len(cand) == 1 and p.get("outcome") == "decided" and (a is None or a.get("outcome") != "narrowed")

    @staticmethod
    def _say(held: Sequence[Optional[str]], clef: Optional[str]) -> str:
        hs = sorted({h for h in held if h})
        return ("%s (under the %s clef)" % (" or ".join(hs), clef)) if hs else "none read" if clef else "no clef to name it under"

    @staticmethod
    def combine(jp: str, js: str) -> str:
        """A pitch is its place AND its sign: right when both are; wrong or open when either is; nothing held when the place is unread."""
        if jp == RIGHT and js == RIGHT:
            return RIGHT
        if jp == SILENT:
            return SILENT
        if js == SILENT:
            return WRONG if jp in (WRONG, OPEN_WITHOUT) else OPEN_WITHOUT if jp == OPEN_WITH else WRONG
        return worst(jp, js)

    def export_pitch(self, prev: Optional[dict]) -> Dict[str, Any]:
        """What the written file holds of his pitch: read off the `<note>` standing on the mark (its own pitch, colour and candidates), not
        off the scorer's item; the scorer's verdict is kept beside it and the two are reconciled."""
        it, n, w = self.pit, self.n, self.w
        v = it["verdict"]
        if v == "unread":
            if self.elsewhere():
                x = dict(j=SILENT, cls="written at another beat", text="%s is written, at another beat of the bar" % w.get("pitch"), seen=it.get("seen"))
            else:
                x = dict(j=SILENT, cls="not written", text="not written", seen=it.get("seen"))
            x["as"] = "unread"
        elif it.get("got") == "a rest" or (w is not None and w["kind"] == "rest"):
            x = dict(j=WRONG, cls="written as a rest", text="a rest is written at his beat", seen=it.get("seen"))
            x["as"] = "wrong"
        else:
            colour = (w or {}).get("colour") or ("blue" if it.get("flag") == "blue" else "plain")
            got = (w or {}).get("pitch") or it.get("got")
            cands, rules = [], []
            for g in (w or {}).get("guessed") or []:
                for gg in [g] + list(g.get("also") or []):
                    if gg.get("quantity") == "duration":
                        continue
                    rules.append("%s (%s)" % (gg.get("rule"), gg.get("quantity")))
                    for c in gg.get("candidates") or []:
                        cv = str((c or {}).get("value"))
                        if re.fullmatch(r"[A-G](?:bb|##|b|#|x)?-?\d+", cv):
                            cands.append(cv)
                        elif _sign_word(cv) and got:
                            m = re.fullmatch(r"([A-G])(?:bb|##|b|#|x)?(-?\d+)", str(got))
                            if m:
                                cands.append(spelled(m.group(1) + m.group(2), _sign_word(cv)))
            cands = list(dict.fromkeys(c for c in cands if c))
            his_lo = "%s%d" % (n["step"], n["octave"])
            if got == n["pitch"]:
                cls, j = ("plain, right" if colour == "plain" else "%s, his first" % colour), RIGHT
            elif colour != "plain":
                among = n["pitch"] in cands or (his_lo in cands and self.sign_kind == "none")       # a bare place among the candidates; the key gives his sign
                cls = ("%s, his among the candidates, another first" % colour) if among else "%s, wrong (his not among the candidates)" % colour
                j = OPEN_WITH if among else WRONG
            else:
                cls, j = "plain, wrong", WRONG
            x = dict(j=j, cls=cls, text="written %s (%s)" % (got, colour), written=got, colour=colour, candidates=cands or None, guess_rules=rules or None,
                     seen=it.get("seen"), filed=self.export_filed())
            x["as"] = "right" if got == n["pitch"] else "wrong"
            if w is None:
                x["no_note_on_the_mark"] = "the written note was not found by its mark; the scorer's reading of the file is shown"
        x["scorer"] = v
        if prev is not None and (prev.get("j") != x["j"] or (x.get("written") and prev.get("j") in (RIGHT, WRONG) and prev.get("text") != x.get("written"))):
            self.changes["pitch"].append(dict(stage="EXPORT", by="export" + ((": " + "; ".join(x.get("guess_rules") or [])) if x.get("guess_rules") else ""),
                                              reason=x.get("cls"), row=None, was=prev.get("text"), now=x["text"], j_from=prev.get("j"), j_to=x["j"]))
        return x

    # ---- LENGTH ----
    def length(self) -> Dict[str, dict]:
        R, s, n = self.R, self.s, self.n
        cells: Dict[str, dict] = {}
        if s is None:
            for st in STAGES[:4]:
                cells[st] = dict(j=SILENT, text="no mark of ours to read")
            cells["EXPORT"] = self.export_length(None)
            return cells
        want_fill = "hollow" if n["type"] in ("whole", "half") else "filled"
        want_flag = "flag:%d" % TYPE_LEVELS[n["type"]] if n["type"] in TYPE_LEVELS else None
        used_ids = [rid for v in R.filed(s, *ADJ["length"]) for rid in (v.get("used") or ()) if isinstance(rid, str)]
        rows = list(R.at(s)) + [R.by_id[i] for i in dict.fromkeys(used_ids) if i in R.by_id and R.by_id[i].get("subject") != s and R.by_id[i].get("_k") != "v"]
        lines, fills, flags = [], [], []
        for r in rows:
            q = r.get("quantity")
            if q in INTERPRET and INTERPRET[q][0] == "length" and "value" in r:
                says = INTERPRET[q][1](r)
                if says and says[0].startswith("flag"):
                    flags.extend(says)
                    lines.append(_reader_line(r, says=says[0], j=RIGHT if says[0] == want_flag else WRONG))
                elif says:
                    fills.extend(says)
                    lines.append(_reader_line(r, says=says[0], j=RIGHT if says[0] == want_fill else WRONG))
            elif q in self.length_inputs and r.get("subject") != s:
                self.shown_not_judged[q] += 1
                lines.append(_reader_line(r, note="cited by the length decision; shown, not judged"))
            elif q in self.length_inputs and q != "glyph_box":
                self.shown_not_judged[q] += 1
        if not (fills + flags):
            jg = SILENT
        else:
            ok_fill, ok_flag = [f == want_fill for f in fills], [f == want_flag for f in flags]
            jg = RIGHT if all(ok_fill + ok_flag) else OPEN_WITH if (any(ok_fill) or not fills) and (any(ok_flag) or not flags) else WRONG
        cells["GATHER"] = dict(j=jg, readers=lines, judged="the head's fill, and a flag where one was read (beams and dots are filed at the stem and "
                               "the bar: judged from ADJUDICATE on)", text="head %s%s" % ("/".join(sorted(set(fills))) or "not read", (", " + "/".join(sorted(set(flags)))) if flags else ""))
        by: Dict[str, List[dict]] = collections.defaultdict(list)
        for v in R.filed(s, "duration"):
            if v.get("outcome") == "decided":
                q = LAYERS_len(v.get("value"))
                j = RIGHT if q is not None and abs(q - n["q"]) < 1e-6 else WRONG
                val = ("%g quarters" % q) if q is not None else "?"
            elif v.get("outcome") == "narrowed":
                cand = [LAYERS_len(c.get("value") if isinstance(c, dict) else c) for c in v.get("candidates") or []]
                j = OPEN_WITH if any(c is not None and abs(c - n["q"]) < 1e-6 for c in cand) else OPEN_WITHOUT
                val = "one of " + ", ".join("%g" % c for c in cand if c is not None) + " quarters"
            else:
                j, val = SILENT, "left open (%s)" % v.get("reason")
            by[R.phase(v)].append(dict(_reader_line(v), stage=R.said(v), standing=val, j=j))
        prev = cells["GATHER"]
        for st in STAGES[1:4]:
            if by.get(st):
                cells[st] = dict(j=by[st][-1]["j"], text=by[st][-1]["standing"], steps=by[st])
                self.note_change("length", st, prev, cells[st], by[st], same_kind=st != "ADJUDICATE")
            elif st == "ADJUDICATE":
                cells[st] = dict(j=SILENT, text="no length decided")
                self.note_change("length", st, prev, cells[st], [], same_kind=False)
            else:
                cells[st] = dict(prev, carried=True, steps=None)
            prev = cells[st]
        cells["EXPORT"] = self.export_length(prev)
        return cells

    def export_length(self, prev: Optional[dict]) -> Dict[str, Any]:
        """What the written file holds of his length: the written note's own type and dots (a tuplet's, or a bar rest's, the scorer's)."""
        it, n, w = self.vit, self.n, self.w
        if it is None or it["verdict"] == "unread":
            x = dict(j=SILENT, cls="written at another beat" if (it is not None and self.elsewhere()) else "not written", text="not written at his beat",
                     scorer=it["verdict"] if it else None)
            x["as"] = "unread" if it is not None else None
        else:
            colour = (w or {}).get("colour") or ("blue" if it.get("flag") == "blue" else "plain")
            got = float(it["got"])
            mine, explained = (w or {}).get("q"), None
            if mine is not None and abs(mine - got) > 1e-6 and abs(got * 8 - round(got * 8)) < 1e-6:
                if (w or {}).get("chord"):          # `bar_truth.written_events` gives every note of a chord the FIRST note's type and dots
                    explained = "the scorer reads a chord's length off its first note (%g); this note of the chord is written %g" % (got, mine)
                got = mine          # the note on the mark says another length than the scorer read: shown, and reconciled as a difference
            cands = [LAYERS_len((c or {}).get("value")) for g in (w or {}).get("guessed") or [] for gg in [g] + list(g.get("also") or [])
                     if gg.get("quantity") == "duration" for c in gg.get("candidates") or []]
            chord = [o for o in self.bar_notes if abs(o["t"] - n["t"]) < 1e-6 and abs(o["q"] - got) < 1e-6 and o is not n]
            if abs(got - n["q"]) < 1e-6:
                cls, j, as_ = ("plain, right" if colour == "plain" else "%s, his first" % colour), RIGHT, "right"
            elif chord and it["verdict"] == "right":
                cls, j, as_ = "right by the scorer's string-chord rule (one stem, his other note's length is written)", RIGHT, "right"
            elif colour != "plain" and any(c is not None and abs(c - n["q"]) < 1e-6 for c in cands):
                cls, j, as_ = "%s, his among the candidates, another first" % colour, OPEN_WITH, "wrong"
            else:
                cls, j, as_ = ("plain, wrong" if colour == "plain" else "%s, wrong" % colour), WRONG, "wrong"
            x = dict(j=j, cls=cls, text="%g quarters" % got, written=got, colour=colour, scorer=it["verdict"], seen=it.get("seen"),
                     candidates=[c for c in cands if c is not None] or None)
            x["as"] = as_
            if explained and as_ != it["verdict"]:
                x["explained"] = explained
        if prev is not None and (prev.get("j") != x["j"] or (x.get("written") is not None and prev.get("j") in (RIGHT, WRONG) and prev.get("text") != x["text"])):
            self.changes["length"].append(dict(stage="EXPORT", by="export", reason=x["cls"], row=None, was=prev.get("text"), now=x["text"],
                                               j_from=prev.get("j"), j_to=x["j"]))
        return x

    # ---- the row ----
    def row(self, bar_notes: List[dict]) -> Dict[str, Any]:
        self.bar_notes = bar_notes
        ins = self.R.inputs()
        self.place_inputs, self.length_inputs = ins["place"], ins["length"]
        self.inp = self.inputs() if self.s else {}
        self.target = self.owner_staff()
        self._bands: Optional[Dict[str, float]] = None
        self.clef = self.clef_how = self.sign_need = self.sign_kind = None
        self.final: Dict[str, Any] = {}
        self.place_positions: List[int] = []
        self.sign_boxes: List[str] = []
        pl = self.bar["place"]
        ex, pi, le = self.exists(), self.pitch(), self.length()
        known = ins["place"] | ins["sign"] | ins["length"] | ins["exists"]
        other = collections.Counter(r.get("quantity") for r in (self.R.at(self.s) if self.s else ()) if r.get("quantity") not in known)
        row = dict(plate=self.W.plate, page=self.page, system=pl["system"], staff=pl["staff"], cell=pl["cell"], instrument=pl.get("staff_name"), bar=pl.get("bar"),
                   beat=self.n["t"], his=dict(pitch=self.n["pitch"], q=self.n["q"], type=self.n["type"], dots=self.n["dots"], tie=self.n["tie"],
                                              printed_sign=self.n["printed_sign"]),
                   mark=self.s, tied_by=self.tie["how"], near=self.tie.get("near"), fate=(self.tie.get("fate") or {}).get("stage"), slid=self.tie.get("slid"),
                   inputs=dict(self.inp, clef_in_force=self.clef, clef_how=self.clef_how, sign_need=self.sign_need, sign_kind=self.sign_kind,
                               sign_boxes=self.sign_boxes or None),
                   places=self.place_positions, final=self.final,
                   exists=ex, pitch=pi, length=le, changes=self.changes,
                   scorer=dict(pitch=self.pit["verdict"], value=self.vit["verdict"] if self.vit else None, seen=self.pit.get("seen"),
                               root=self.pit.get("root"), loss=self.pit.get("loss"), got=self.pit.get("got")),
                   shown_not_judged=dict(self.shown_not_judged) or None, other_rows=dict(other) or None)
        for a, cells in (("exists", ex), ("pitch", pi), ("length", le)):
            row.setdefault("first", {})[a] = first_held(cells)
            row.setdefault("story", {})[a] = story(a, cells, self.changes[a])
        return row


def LAYERS_len(v: Any) -> Optional[float]:
    """A duration value's written length in quarters (`layers._len_of`: the written value, else the beats)."""
    from . import layers as LY
    return LY._len_of(v)


def first_held(cells: Dict[str, dict]) -> Dict[str, Any]:
    out: Dict[str, Any] = dict(right=None, among=None)
    for st in STAGES:
        c = cells[st]
        if c.get("carried"):
            continue
        if out["among"] is None and c["j"] in (RIGHT, OPEN_WITH):
            out["among"] = st
        if out["right"] is None and c["j"] == RIGHT:
            out["right"] = st
            who = [x.get("reader") for part in ("place", "sign") for x in ((c.get(part) or {}).get("readers") or (c.get(part) or {}).get("verdicts") or [])
                   if x.get("j") == RIGHT] + [x.get("reader") for x in (c.get("readers") or c.get("steps") or c.get("rows") or []) if x.get("j") == RIGHT]
            out["by"] = sorted({w for w in who if w}) or None
    return out


def story(answer: str, cells: Dict[str, dict], changes: Sequence[dict]) -> str:
    """One phrase for one answer of one note, from its five judgements."""
    js = [cells[st]["j"] for st in STAGES]
    final = js[4]
    if answer != "exists" and all(j == SILENT for j in js):
        return "never seen"
    if final == RIGHT:
        if all(j == RIGHT for j in js):
            return "right all the way"
        since = max(i for i in range(5) if js[i] != RIGHT) + 1
        if any(j in (WRONG, OPEN_WITHOUT) for j in js[:4]):
            return "wrong at %s, put right at %s" % (STAGES[next(i for i in range(4) if js[i] in (WRONG, OPEN_WITHOUT))], STAGES[since])
        return "open or unread at %s, settled right at %s" % (STAGES[next(i for i in range(4) if js[i] != RIGHT)], STAGES[since])
    held = [i for i in range(4) if js[i] == RIGHT]
    if held:
        i = max(held)
        return "right at %s, lost at %s" % (STAGES[i], STAGES[next(k for k in range(i + 1, 5) if js[k] != RIGHT)])
    among = [i for i in range(4) if js[i] == OPEN_WITH]
    if among or final == OPEN_WITH:
        return "his answer among the candidates%s, another written" % ((" at %s" % STAGES[among[-1]]) if among else " in the written file")
    if answer == "exists":
        return "never boxed" if js[0] == SILENT else "boxed as another kind" if js[0] == WRONG else "lost"
    return "never held: wrong from the first reading" if js[0] in (WRONG, OPEN_WITHOUT) else "never held: nothing read of it"


# ───────────────────────────── 6. a page, the inputs check, the totals ─────────────────────────────

def page_rows(W: Written, R: Rows, page: int) -> Tuple[List[dict], List[dict]]:
    """(one row per note of his on the page, one row per extra note of ours). Every scorer item of kind pitch / value / extra on the page must
    land in exactly one row, or this raises."""
    bars = W.truth.get((W.plate, page)) or []
    items = [i for i in W.items if i["page"] == page]
    by_key = {BT._ikey(i): i for i in items}
    taken: set = set()
    rows: List[dict] = []
    tied: Dict[int, List[str]] = {}         # a bar -> his pitches tied INTO it from the bar before on the same staff (this page only)
    by_staff: Dict[int, List[dict]] = collections.defaultdict(list)
    for bar in bars:
        by_staff[bar["place"]["staff"]].append(bar)
    for bs in by_staff.values():
        bs.sort(key=lambda b: (b["place"]["system"], b["place"]["cell"]))
        for prev, nxt in zip(bs, bs[1:]):
            if (prev["place"]["system"], prev["place"]["cell"] + 1) == (nxt["place"]["system"], nxt["place"]["cell"]) or prev["place"]["system"] + 1 == nxt["place"]["system"]:
                tied[id(nxt)] = [x["pitch"] for x in his_notes(prev) if x["tie"]]
    LL._HIS_CELL = W.his_cell
    try:
        for bar in bars:
            pl = bar["place"]
            place = (page, pl["system"], pl["staff"], pl["cell"])
            ns = his_notes(bar)
            used: set = set()
            tied_in = tied.get(id(bar), ())
            its: Dict[str, Tuple[dict, Optional[dict]]] = {}
            for n in ns:
                pk, vk = ("pitch",) + place + (n["sub"],), ("value",) + place + (n["sub"],)
                pit, vit = by_key.get(pk), by_key.get(vk)
                if pit is None:
                    raise Unplaced("his note %s in %s bar %s (page %d) has no scorer item" % (n["sub"], pl.get("staff_name"), pl.get("bar"), page))
                taken.update(k for k in (pk, vk) if k in by_key)
                its[n["sub"]] = (pit, vit)
            ties: Dict[str, dict] = {}
            for answered in (True, False):          # the notes the file answers take their marks first; a lost note may not take one of those
                for n in ns:
                    pit, vit = its[n["sub"]]
                    if (pit["verdict"] in ("right", "wrong")) == answered:
                        ties[n["sub"]] = tie_to_mark(W, n, place, pit, vit, used)
            for n in ns:
                pit, vit = its[n["sub"]]
                rows.append(Note(W, R, n, bar, page, ties[n["sub"]], pit, vit, tied_in).row(ns))
        extras = []
        for i in items:
            if i["kind"] in ("pitch", "value") and BT._ikey(i) not in taken:
                raise Unplaced("the scorer's item %s has no note of his in the table" % (BT._ikey(i),))
            if i["kind"] == "extra":
                f = LL.extra_note(W.ctx, i)
                s = (f.get("evidence") or {}).get("box")
                w = W.notes.get(s) or {}
                extras.append(dict(plate=W.plate, page=page, system=i["system"], staff=i["staff"], cell=i["cell"], where=i["where"], beat=i.get("t"), ours=i.get("got"),
                                   mark=s, colour=w.get("colour"), seen=i.get("seen"), story="%s -- %s" % (f["stage"], f.get("how") or f.get("reason")),
                                   kept_by=f.get("reader"), reason=f.get("reason")))
    finally:
        LL._HIS_CELL = {}
    mark_inputs(rows)
    return rows, extras


def _his_alter(r: dict) -> int:
    return BT._ALT.get(re.sub(r"[A-G]|-?\d", "", r["his"]["pitch"]), 0)


def key_misfits(notes: Sequence[dict], k: int) -> Tuple[List[dict], List[dict]]:
    """Where a key does not fit one staff line of HIS notes: (hard, soft). HARD: a note with no sign of its own -- natural, no natural printed
    before it (his truth marks a printed natural), none carried along its bar, not held over the barline by a tie, and not in the line's
    first bar (a tie from the line before is not on this line) -- on a letter the key alters: no printed sign can explain it. SOFT: a flat or
    sharp the key does not give and nothing carries (it may simply be printed before the note: his truth does not mark those)."""
    hard: List[dict] = []
    soft: List[dict] = []
    cells = sorted({r["cell"] for r in notes})
    tie_out: Dict[tuple, int] = {}
    for ci, cell in enumerate(cells):
        carried: Dict[tuple, int] = dict(tie_out) if ci and cells[ci - 1] == cell - 1 else {}
        tie_out = {}
        for r in sorted((r for r in notes if r["cell"] == cell), key=lambda r: r["beat"]):
            st, al = r["his"]["pitch"][0], _his_alter(r)
            spot = (st, re.sub(r"[^-\d]", "", r["his"]["pitch"]))
            if al != key_alter(k, st) and carried.get(spot) != al:
                if al == 0:
                    if not (r["his"]["printed_sign"] or ci == 0):
                        hard.append(r)
                else:
                    soft.append(r)
            if r["his"]["printed_sign"] or al != key_alter(k, st):
                carried[spot] = al
            if r["his"]["tie"] and spot in carried:
                tie_out[spot] = carried[spot]
    return hard, soft


def key_fit(notes: Sequence[dict], k: int) -> Tuple[int, int]:
    """How badly a key fits one staff line of his notes: the counts of `key_misfits`."""
    hard, soft = key_misfits(notes, k)
    return len(hard), len(soft)


def mark_inputs(rows: List[dict]) -> None:
    """OUR derivations, labelled as ours (his truth carries no clef and no key), each setting `input_cause` on the notes it explains.
    CLEF: a bar whose heads give his notes under ANOTHER clef -- every note of the bar whose place was read, at least two, none right under
    the clef in force. KEY: a staff line his notes cannot be in under the key in force -- two or more naturals no printed sign can explain --
    and not right in our file (one our file writes right under our key had its sign read) -- and can be under another that leaves none. (A flat or sharp the key lacks proves nothing: it may be printed before the note, and his
    truth does not mark those. ONE unexplained natural is not a key either: it is flagged `unexplained_natural` -- a natural our derivation
    cannot account for, or a slip in his truth -- listed, never corrected for.) AN EARLIER SIGN: a note whose sign is carried along the bar from an
    earlier note that is itself not right hangs on that note (`hangs_on`)."""
    bars: Dict[tuple, List[dict]] = collections.defaultdict(list)
    lines: Dict[tuple, List[dict]] = collections.defaultdict(list)
    for r in rows:
        bars[(r["page"], r["system"], r["staff"], r["cell"])].append(r)
        lines[(r["page"], r["system"], r["staff"])].append(r)
    by_place = bars
    prev_place: Dict[tuple, tuple] = {}
    for staff in {(k[0], k[2]) for k in bars}:
        ks = sorted(k for k in bars if (k[0], k[2]) == staff)
        prev_place.update(zip(ks[1:], ks))
    for _k, rs in sorted(bars.items()):
        seen = [r for r in rs if r["mark"] and r["places"] and r["inputs"].get("clef_in_force")]
        if len(seen) >= 2 and not any((r.get("final") or {}).get("place") == RIGHT for r in seen):
            for c in COMMON_CLEFS:
                if all(c != r["inputs"]["clef_in_force"] and any(pitch_at(p, c) == re.sub(r"[#bx]+", "", r["his"]["pitch"]) for p in r["places"]) for r in seen):
                    for r in seen:
                        r["input_cause"] = "clef: read %s (%s); the heads give his notes under the %s clef (derived from his pitches: his truth carries no clef)" % (
                            r["inputs"]["clef_in_force"], (r["inputs"].get("clef") or {}).get("reason"), c)
                        r["story"]["pitch"] = "the head's place right, the clef wrong"
                    break
        for r in rs:
            if r["inputs"].get("sign_kind") == "tied" and r["pitch"]["EXPORT"]["j"] != RIGHT:
                src = next((o for o in by_place.get(prev_place.get((r["page"], r["system"], r["staff"], r["cell"])), []) if o["his"]["pitch"] == r["his"]["pitch"] and o["his"]["tie"]), None)
                if src is not None and src["pitch"]["EXPORT"]["j"] != RIGHT:
                    r["hangs_on"] = src.get("hangs_on") or list(key_of(src))
                    r["input_cause"] = "a tie over the barline: the note it is held from (bar %s) is itself not right" % src["bar"]
                else:
                    r["input_cause"] = "a tie over the barline: his note is held from the bar before and takes its sign from there; the sign did not cross the barline"
            if r["inputs"].get("sign_kind") == "carried" and r["pitch"]["EXPORT"]["j"] != RIGHT:
                lo = re.sub(r"[#bx]+", "", r["his"]["pitch"])
                first = min((o for o in rs if re.sub(r"[#bx]+", "", o["his"]["pitch"]) == lo and o["beat"] < r["beat"] and _his_alter(o) == _his_alter(r)),
                            key=lambda o: o["beat"], default=None)
                if first is not None and first["pitch"]["EXPORT"]["j"] != RIGHT:
                    r["hangs_on"] = list(key_of(first))
                    r["input_cause"] = "an earlier sign in the bar: the sign his note carries stands before beat %g, where our note is not right either" % first["beat"]
    for rs in lines.values():
        ks = [(r["inputs"].get("key_signature") or {}) for r in rs]
        ours = next((int(k["value"]) for k in ks if k.get("outcome") == "decided" and re.fullmatch(r"-?\d+", str(k.get("value")))), None)
        if ours is None:
            continue
        hard, _soft = key_misfits(rs, ours)
        for r in hard:
            r["unexplained_natural"] = True
        h0, s0 = key_fit(rs, ours)
        if sum(1 for r in hard if r["pitch"]["EXPORT"]["j"] != RIGHT) < 2:      # a natural our file writes RIGHT under our key had its sign read: no evidence
            continue
        best = min(range(-7, 8), key=lambda k: key_fit(rs, k) + (abs(k - ours),))
        h1, s1 = key_fit(rs, best)
        if best == ours or h1 > 0:
            continue
        for r in rs:
            st, al = r["his"]["pitch"][0], _his_alter(r)
            if key_alter(best, st) == al != key_alter(ours, st) and r["pitch"]["EXPORT"]["j"] != RIGHT and not r.get("input_cause", "").startswith("clef") \
                    and (r.get("final") or {}).get("place") == RIGHT:
                r.pop("hangs_on", None)
                r["input_cause"] = ("key: read %d (%s); his notes on this line cannot be in it (%d with no sign that could explain them, %d flats or sharps it lacks) "
                                    "and fit %d (derived from his pitches: his truth carries no key)" % (ours, (r["inputs"].get("key_signature") or {}).get("reason"), h0, s0, best))
                r["story"]["pitch"] = "the head's place right, the key wrong"


def totals(rows: Sequence[dict], extras: Sequence[dict], explained_as_the_scorer: bool = False) -> Dict[str, int]:
    """The table's own count of the written file: each note's pitch and length as its EXPORT cell reads them off the written note.
    `explained_as_the_scorer` counts a note whose difference from the scorer is EXPLAINED on its row the scorer's way."""
    c: Dict[str, int] = collections.Counter()
    for r in rows:
        c["pitch " + r["pitch"]["EXPORT"]["as"]] += 1
        y = r["length"]["EXPORT"]
        if y["as"] is not None:         # a note written as a rest has no length item in the scorer
            c["value " + (r["scorer"]["value"] if (explained_as_the_scorer and y.get("explained")) else y["as"])] += 1
    c["extra"] = len(extras)
    return dict(c)


def scorer_totals(items: Sequence[dict], page: int) -> Dict[str, int]:
    c: Dict[str, int] = collections.Counter()
    for i in items:
        if i["page"] == page and i["kind"] in ("pitch", "value"):
            c["%s %s" % (i["kind"], i["verdict"])] += 1
        elif i["page"] == page and i["kind"] == "extra":
            c["extra"] += 1
    return dict(c)


def reconcile(rows: Sequence[dict], extras: Sequence[dict], items: Sequence[dict], page: int) -> List[str]:
    """Control 1: the table's own reading of the written file against the one scorer's, by count and note by note. [] = they agree
    (a difference EXPLAINED on its row is listed by `explained`, not here)."""
    bad = []
    t, sc = totals(rows, extras, explained_as_the_scorer=True), scorer_totals(items, page)
    for k in sorted(set(t) | set(sc)):
        if t.get(k, 0) != sc.get(k, 0):
            bad.append("p%d %s: table %d, scorer %d" % (page, k, t.get(k, 0), sc.get(k, 0)))
    for r in rows:
        who = "p%d %s bar %s beat %g %s" % (page, r["instrument"], r["bar"], r["beat"], r["his"]["pitch"])
        if r["pitch"]["EXPORT"]["as"] != r["scorer"]["pitch"]:
            bad.append("%s: pitch -- table %s (%s), scorer %s (%s)" % (who, r["pitch"]["EXPORT"]["as"], r["pitch"]["EXPORT"].get("text"), r["scorer"]["pitch"], r["scorer"].get("got")))
        y = r["length"]["EXPORT"]
        if r["scorer"]["value"] is not None and y["as"] != r["scorer"]["value"] and not y.get("explained"):
            bad.append("%s: length -- table %s (%s), scorer %s" % (who, y["as"], y.get("text"), r["scorer"]["value"]))
    return bad


def explained(rows: Sequence[dict]) -> List[str]:
    """The notes the table and the scorer read differently off the same file, with the reason on the row."""
    return ["p%d %s bar %s beat %g %s: length -- table %s, scorer %s: %s" % (r["page"], r["instrument"], r["bar"], r["beat"], r["his"]["pitch"], r["length"]["EXPORT"]["as"],
                                                                         r["scorer"]["value"], r["length"]["EXPORT"]["explained"])
            for r in rows if r["length"]["EXPORT"].get("explained")]


# ───────────────────────────── 7. text ─────────────────────────────

def key_of(r: dict) -> tuple:
    return (r["plate"], r["page"], r["system"], r["staff"], r["cell"], r["beat"], r["his"]["pitch"])


def line_of(r: dict) -> str:
    def js(a):
        return " ".join("%s:%s" % (st[0], {RIGHT: "R", OPEN_WITH: "o+", OPEN_WITHOUT: "o-", WRONG: "W", SILENT: "."}[r[a][st]["j"]]) for st in STAGES)
    return "p%d %-14s bar %-4s beat %-5g %-5s %-5g | exists %s | pitch %s | length %s | %s / %s" % (
        r["page"], (r["instrument"] or "?")[:14], r["bar"], r["beat"], r["his"]["pitch"], r["his"]["q"], js("exists"), js("pitch"), js("length"),
        r["story"]["pitch"], r["story"]["length"])


def render_note(r: dict) -> str:
    """One note's row in full, for a person: plain words first, the stage names, the rows' own names after."""
    h = r["his"]
    out = ["%s, bar %s, beat %g (page %d, line %d, staff %d): his note is %s, %s%s%s" % (
        r["instrument"], r["bar"], r["beat"], r["page"], r["system"] + 1, r["staff"] + 1, h["pitch"], ("an " if str(h["type"])[:1] in "aeiou" else "a ") + str(h["type"]), " with %d dot%s" % (h["dots"], "" if h["dots"] == 1 else "s") if h["dots"] else "",
        ", tied on" if h["tie"] else ""),
        "  Its story -- is it there: %s. Pitch: %s. Length: %s." % (r["story"]["exists"], r["story"]["pitch"], r["story"]["length"])]
    if r.get("input_cause"):
        out.append("  THE WRONG INPUT: " + r["input_cause"])
    f = r["first"]
    out.append("  His pitch first held: %s%s. His length first held: %s." % (
        f["pitch"]["right"] or ("only among candidates, at %s" % f["pitch"]["among"] if f["pitch"]["among"] else "never"),
        (" (by %s)" % ", ".join(f["pitch"]["by"])) if f["pitch"].get("by") else "", f["length"]["right"] or "never"))
    out.append("  Our mark at his note: %s -- %s" % (r["mark"] or "none", r["tied_by"]))
    i = r["inputs"]
    out.append("  In force: clef %s (%s); key %s (%s); the sign his note needs: %s" % (
        i.get("clef_in_force"), i.get("clef_how"), (i.get("key_signature") or {}).get("value"), (i.get("key_signature") or {}).get("reason"), i.get("sign_need")))
    for a, title in (("exists", "IS IT THERE"), ("pitch", "PITCH"), ("length", "LENGTH")):
        out.append("  %s" % title)
        for st in STAGES:
            c = r[a][st]
            out.append("    %-10s %-16s %s%s" % (st, c["j"], c.get("text") or "", "  (nothing new at this stage)" if c.get("carried") else ""))
            for part in ("place", "sign"):
                p = c.get(part) or {}
                for x in (p.get("readers") or []) + (p.get("verdicts") or []):
                    out.append("        %-5s %-30s %-34s %s%s%s" % (part, x.get("reader"), x.get("quantity"), x.get("says") or x.get("value") or ("declined: %s" % x.get("reason")),
                                                                 ("  [%s]" % x["j"]) if x.get("j") else "", ("  -- " + (x.get("note") or x.get("reason") or "")) if (x.get("note") or x.get("reason")) else ""))
            for x in (c.get("readers") or []) + (c.get("steps") or []) + (c.get("rows") or []):
                out.append("        %-36s %-28s %s%s%s" % (x.get("reader"), x.get("quantity"), x.get("says") or x.get("standing") or x.get("then") or x.get("value") or "",
                                                         ("  [%s]" % x["j"]) if x.get("j") else "", ("  -- " + str(x.get("reason") or x.get("note"))) if (x.get("reason") or x.get("note")) else ""))
            for k in ("cls", "why", "filed", "candidates", "guess_rules"):
                if c.get(k) and st == "EXPORT":
                    out.append("        %s: %s" % (k, short(c[k], 200)))
        for ch in r["changes"][a]:
            out.append("    CHANGED at %s by %s (%s): %s -> %s   [%s -> %s]" % (ch["stage"], ch["by"], ch.get("reason"), ch.get("was"), ch.get("now"), ch["j_from"], ch["j_to"]))
    out.append("  The scorer: pitch %s, length %s%s" % (r["scorer"]["pitch"], r["scorer"]["value"], (", seen as %s" % r["scorer"]["seen"]) if r["scorer"].get("seen") else ""))
    return "\n".join(out)


def summary(rows: Sequence[dict], extras: Sequence[dict], bad: Sequence[str], title: str) -> str:
    out = [title, "  notes of his: %d; extra notes of ours (not his): %d" % (len(rows), len(extras))]
    for a in ANSWERS:
        out.append("  %s -- judged at each stage:" % a.upper())
        for st in STAGES:
            c = collections.Counter(r[a][st]["j"] for r in rows)
            out.append("    %-10s %s" % (st, "  ".join("%s %d" % (j, c[j]) for j in JUDGEMENTS if c[j])))
        c = collections.Counter(r["story"][a] for r in rows)
        out.append("    stories: " + "; ".join("%s %d" % kv for kv in c.most_common()))
    out.append("  RECONCILED with bar_truth: %s" % ("yes, note by note" if not bad else "NO -- %d differences" % len(bad)))
    out.extend("    " + b for b in bad[:40])
    ex = explained(rows)
    if ex:
        out.append("  and %d difference(s) EXPLAINED (the table's row keeps what the written note says):" % len(ex))
        out.extend("    " + b for b in ex)
    return "\n".join(out)


def load_table(d: pathlib.Path) -> Tuple[List[dict], List[dict]]:
    rows, extras = [], []
    for f in sorted(d.glob("journey.*.jsonl")):
        rows.extend(json.loads(l) for l in f.read_text().splitlines() if l.strip())
    for f in sorted(d.glob("extras.*.jsonl")):
        extras.extend(json.loads(l) for l in f.read_text().splitlines() if l.strip())
    return rows, extras


def _said(cell: dict) -> str:
    """A cell's text without the detector's confidence figure (a figure that moves between two gathers of one page is not a change of story)."""
    return re.sub(r"\s*\((?:confidence|score) [^)]*\)", "", str(cell.get("text")))


def compare(a: Sequence[dict], b: Sequence[dict]) -> Dict[str, Any]:
    """Two reads' tables side by side, note by note (the same note of his: plate, page, bar place, beat, pitch): the notes whose story or
    whose judgement or answer at any stage differs, each with the FIRST stage that differs per answer."""
    A, B = {key_of(r): r for r in a}, {key_of(r): r for r in b}
    moved = []
    for k in sorted(set(A) & set(B), key=str):
        ra, rb = A[k], B[k]
        diff = {}
        for ans in ANSWERS:
            sts = [st for st in STAGES if ra[ans][st]["j"] != rb[ans][st]["j"] or _said(ra[ans][st]) != _said(rb[ans][st])]
            if sts or ra["story"][ans] != rb["story"][ans]:
                diff[ans] = dict(first_stage=sts[0] if sts else None, stages=sts, a=[ra[ans][st]["j"] for st in STAGES], b=[rb[ans][st]["j"] for st in STAGES],
                                 story_a=ra["story"][ans], story_b=rb["story"][ans],
                                 text_a=ra[ans][sts[0]].get("text") if sts else None, text_b=rb[ans][sts[0]].get("text") if sts else None)
        if diff:
            moved.append(dict(key=list(k), who="%s bar %s beat %g %s" % (ra["instrument"], ra["bar"], ra["beat"], ra["his"]["pitch"]), diff=diff))
    return dict(both=len(set(A) & set(B)), only_a=sorted(map(list, set(A) - set(B)), key=str), only_b=sorted(map(list, set(B) - set(A)), key=str), moved=moved)


def render_compare(c: Dict[str, Any]) -> str:
    out = ["notes of his in both reads: %d; only in A: %d; only in B: %d; notes whose story or a stage's answer differs: %d" % (
        c["both"], len(c["only_a"]), len(c["only_b"]), len(c["moved"]))]
    tally: Dict[tuple, int] = collections.Counter()
    for m in c["moved"]:
        for ans, d in m["diff"].items():
            fa, fb = d["a"][-1] == RIGHT, d["b"][-1] == RIGHT
            tally[(ans, "not right in A's file, right in B's" if (fb and not fa) else "right in A's file, not right in B's" if (fa and not fb) else
                   "right in both files, another journey" if fa else "not right in either file, another journey", d["first_stage"])] += 1
    for (ans, what, st), n in sorted(tally.items(), key=lambda kv: (kv[0][0], kv[0][1], STAGES.index(kv[0][2]) if kv[0][2] in STAGES else 9)):
        out.append("  %-6s %-42s first differs at %-10s %4d" % (ans, what, st, n))
    for m in c["moved"]:
        for ans, d in m["diff"].items():
            out.append("  p%d %s -- %s: first differs at %s (%s -> %s); A %s | B %s; story: %s -> %s" % (
                m["key"][1], m["who"], ans, d["first_stage"], d["text_a"], d["text_b"], "/".join(x[0] if x != SILENT else "." for x in d["a"]),
                "/".join(x[0] if x != SILENT else "." for x in d["b"]), d["story_a"], d["story_b"]))
    return "\n".join(out)


# ───────────────────────────── 8. the analysis (counts and groupings; the words of a finding are the reader's) ─────────────────────────────

def _sign_readers(cell: dict, want: str) -> List[str]:
    return sorted({"%s (%s)" % (x.get("reader"), x.get("quantity")) for x in ((cell.get("sign") or {}).get("readers") or []) if x.get("j") == want})


def cause_pitch(r: dict) -> Tuple[str, str]:
    """(the first thing that went wrong on this note's own row, the detail) for a note whose PITCH is not right in the written file. Read off
    the row's cells in stage order; a note that hangs on another (a sign carried along the bar or over a tie) is grouped by `hangs_on`
    in `analyse`, not here."""
    x, g, fin = r["pitch"]["EXPORT"], r["pitch"]["GATHER"], r["pitch"]["INFER"]
    if r["mark"] is None:
        return "no mark of its own -- " + str(r.get("fate") or "").split(": ", 1)[-1], r["tied_by"]
    if x["as"] == "unread":
        return cause_unwritten(r)
    ic = r.get("input_cause") or ""
    if ic.startswith("clef") or ic.startswith("key"):
        return "a wrong input: the %s" % ic.split(":")[0], ic
    final = r.get("final") or {}
    last = dict(reader=final.get("by"), reason=final.get("reason"))
    why = [str(z) for z in final.get("reasons") or []]
    if any("clef_mark_unread" in z or "clef_carried_past_unread_mark" in z for z in why):
        return "a wrong input: a clef change inside the line was not read", "; ".join(why)
    if any("ledger_unread" in z for z in why) and final.get("place") != RIGHT:
        return "the head's place: a far note whose ledger lines were not counted, the place left open", "; ".join(why)
    if fin["j"] == SILENT or final.get("place") is None:
        return "no pitch decided: " + str(final.get("reason")), str(final.get("reason"))
    pj = final.get("place")
    if pj != RIGHT:
        far = any(p < -2 or p > 10 for p in r["places"])
        where = "a far note, on ledger lines" if far else "a note on or beside the staff"
        gp = (g.get("place") or {})
        if gp.get("j") in (RIGHT, OPEN_WITH):
            had = sorted({"%s (%s)" % (z.get("reader"), z.get("quantity")) for z in gp.get("readers") or [] if z.get("j") == RIGHT})
            took = next((c for c in r["changes"]["pitch"] if c["j_from"] in (RIGHT, OPEN_WITH) and c["j_to"] not in (RIGHT, OPEN_WITH)), {})
            return "the head's place: a reader had it, another reader's place was taken (%s)" % where, "had by %s; taken at %s by %s (%s)" % (
                ", ".join(had), took.get("stage"), took.get("by"), took.get("reason"))
        return "the head's place: no reader had it (%s)" % where, "; ".join("%s says %s" % (z.get("reader"), z.get("says")) for z in gp.get("readers") or [] if z.get("says"))
    kind = r["inputs"].get("sign_kind")
    if final.get("sign") != RIGHT or fin["j"] != RIGHT:
        gs = (g.get("sign") or {}).get("j")
        if kind == "printed":
            if gs == SILENT:
                return "the sign before the note: no reader read one", r["inputs"].get("sign_need") or ""
            if gs == WRONG:
                return "the sign before the note: every reader read another kind", "; ".join("%s says %s" % (z.get("reader"), z.get("says")) for z in (g["sign"].get("readers") or []))
            took = next((c for c in r["changes"]["pitch"] if c["j_to"] not in (RIGHT,) and c["stage"] != "GATHER"), {})
            return ("the sign before the note: a reader had it, it was not the one written" + (" (his spelling is the blue note's second choice)" if x["j"] == OPEN_WITH else "")), \
                "had by %s; against it %s; lost at %s by %s (%s)" % (", ".join(_sign_readers(g, RIGHT) + _sign_readers(g, OPEN_WITH)) or "?", ", ".join(_sign_readers(g, WRONG)) or "nobody",
                                                                     took.get("stage"), took.get("by"), took.get("reason"))
        if kind in ("carried", "tied"):
            return ("the sign his note carries %s: not carried to this note" % ("along the bar" if kind == "carried" else "over the barline by a tie")), ic or ""
        return "a sign written that his note does not have", "%s (%s)%s" % (last.get("reader"), last.get("reason"), "; readers at the note: " + ", ".join(
            _sign_readers(g, WRONG)) if _sign_readers(g, WRONG) else "")
    return "right through the deciding stages, another written at EXPORT", "%s; %s" % (x.get("cls"), "; ".join(x.get("guess_rules") or []))


def slid_kind(said: Optional[str]) -> str:
    """What made a bar's count slide, from `loss_ledger.bar_slid`'s own sentence about the FIRST written mark of the bar that is not his (the
    note that slid is right in every column of its own row: its first cause is that other mark, and a rest has no row in this table)."""
    said = str(said or "")
    if re.match(r"a note written at beat [\d.]+ with length ", said):
        return "an earlier note of the bar is written with another length, and the count slid"
    if re.match(r"a rest written at beat [\d.]+ with length ", said):
        return "a rest of the bar is written with another length, and the count slid"
    if re.match(r"a note written at beat [\d.]+, where he has a rest", said):
        return "a rest of his earlier in the bar is not written, and the count slid"
    if re.match(r"a rest written at beat ", said):
        return "a rest is written that he does not have, and the count slid"
    return "the bar's count slid"


def cause_unwritten(r: dict) -> Tuple[str, str]:
    """A note that has a mark of ours and is not written at his beat: why, off the row."""
    x = r["exists"]["EXPORT"]
    if r["pitch"]["EXPORT"]["cls"] == "written at another beat":
        return "written at another beat: " + slid_kind(r.get("slid")), str(r.get("slid") or r["tied_by"])
    lost = [c for c in r["changes"]["exists"] if c["j_to"] == WRONG]
    if lost and lost[0]["stage"] != "EXPORT":
        return "boxed, then refused as a note at %s" % lost[0]["stage"], "%s (%s)" % (lost[0]["by"], lost[0]["reason"])
    if r["exists"]["GATHER"]["j"] == WRONG:
        return "boxed as another kind of mark", r["exists"]["GATHER"]["text"]
    why = str(x.get("why") or "")
    ln = r["length"]["INFER"]
    if ln["j"] != RIGHT:
        st = ((ln.get("steps") or r["length"]["ADJUDICATE"].get("steps") or [{}])[-1])
        return "kept as a note, its length left open or refused, so not written", "%s (%s)" % (st.get("reader"), st.get("reason") or ln.get("text"))
    return "kept as a note with pitch and length, not written at EXPORT", why or str(r["tied_by"])


def cause_length(r: dict) -> Tuple[str, str]:
    x = r["length"]["EXPORT"]
    if r["mark"] is None:
        return "no mark of its own -- " + str(r.get("fate") or "").split(": ", 1)[-1], r["tied_by"]
    if x["as"] == "unread":
        return cause_unwritten(r)
    took = next((c for c in r["changes"]["length"] if c["j_from"] in (RIGHT, OPEN_WITH) and c["j_to"] not in (RIGHT, OPEN_WITH)), None)
    if took is None:
        took = next((c for c in r["changes"]["length"] if c["j_to"] not in (RIGHT,)), None)
    if took is None:
        return "never held: the head's own fill or flag was read wrong", r["length"]["GATHER"]["text"]
    return "held, then changed at %s by %s" % (took["stage"], str(took["by"]).split(":")[0]), "%s: %s -> %s" % (took.get("reason"), took.get("was"), took.get("now"))


def _eg(rs: Sequence[dict], k: int = 5) -> str:
    return "; ".join("p%d %s bar %s %s" % (x["page"], x["instrument"], x["bar"], x["his"]["pitch"]) for x in rs[:k])


def analyse(rows: Sequence[dict], extras: Sequence[dict], examples: int = 5) -> str:
    out: List[str] = []
    by_plate: Dict[str, List[dict]] = collections.defaultdict(list)
    for r in rows:
        by_plate[r["plate"]].append(r)
    for plate, rs in by_plate.items():
        out.append("== %s: %d notes of his on pages %s; %d extra notes of ours" % (plate, len(rs), ",".join(str(p) for p in sorted({r["page"] for r in rs})),
                                                                                    sum(1 for e in extras if e["plate"] == plate)))
        for a in ANSWERS:
            out.append("  THE FUNNEL, %s            RIGHT  his among  open, not his  WRONG  nothing held" % a)
            for st in STAGES:
                c = collections.Counter(r[a][st]["j"] for r in rs)
                out.append("    %-10s              %5d  %9d  %13d  %5d  %12d" % (st, c[RIGHT], c[OPEN_WITH], c[OPEN_WITHOUT], c[WRONG], c[SILENT]))
            if a != "exists":
                c = collections.Counter(r[a]["EXPORT"]["cls"] for r in rs)
                out.append("    in the written file: " + "; ".join("%s %d" % kv for kv in c.most_common()))
        late = [r for r in rs if r["mark"] and r["pitch"]["INFER"]["j"] != RIGHT and r["pitch"]["EXPORT"]["j"] == RIGHT]
        c = collections.Counter({"tied": "held over the barline by a tie (the exporter carries the sign over the tie; the record holds no row for it)",
                                 "carried": "its sign carried along the bar"}.get(r["inputs"].get("sign_kind"), "another note") for r in late)
        out.append("  PITCH NOT RIGHT IN THE RECORD AFTER INFER, RIGHT IN THE FILE: %d -- %s" % (len(late), "; ".join("%s %d" % kv for kv in c.most_common()) or "none"))
        early = [r for r in rs if r["pitch"]["ADJUDICATE"]["j"] == RIGHT and r["pitch"]["EVALUATE"]["j"] != RIGHT and r["pitch"]["INFER"]["j"] == RIGHT]
        out.append("  PITCH RIGHT AT ADJUDICATE, NOT AT EVALUATE'S FIRST PASS, RIGHT AGAIN AFTER ITS SECOND: %d (the order inside the stage, not a loss)" % len(early))
        c = collections.Counter(((r["pitch"]["GATHER"].get("place") or {}).get("j"), (r["pitch"]["GATHER"].get("sign") or {}).get("j")) for r in rs)
        out.append("  PITCH AT GATHER by part (the head's place / its sign): " + "; ".join("%s / %s %d" % (k[0], k[1], v) for k, v in c.most_common()))
        for a in ("pitch", "length", "exists"):
            tr: Dict[tuple, List[dict]] = collections.defaultdict(list)
            for r in rs:
                if r[a]["EXPORT"]["j"] == RIGHT:
                    continue
                for ch in r["changes"][a]:
                    if ch["j_from"] in (RIGHT, OPEN_WITH) and ch["j_to"] not in (RIGHT, ch["j_from"]):
                        tr[(ch["j_from"], ch["j_to"], ch["stage"], str(ch["by"]).split(":")[0], str(ch.get("reason")))].append(r)
                        break
            out.append("  HELD AND THEN LOST, %s (notes not right in the file; the change that first took his answer away): %d" % (a, sum(len(v) for v in tr.values())))
            for k, v in sorted(tr.items(), key=lambda kv: -len(kv[1])):
                out.append("    %4d  %s -> %s at %s by %s (%s)   e.g. %s" % (len(v), k[0], k[1], k[2], k[3], k[4], _eg(v, examples)))
        pairs: Dict[tuple, List[dict]] = collections.defaultdict(list)
        for r in rs:
            for part in ("place", "sign"):
                said: Dict[str, set] = collections.defaultdict(set)
                for x in ((r["pitch"]["GATHER"].get(part) or {}).get("readers") or []):
                    if x.get("j") in (RIGHT, WRONG):
                        said["%s (%s)" % (x.get("reader"), x.get("quantity"))].add(x["j"])
                good = sorted(q for q, js in said.items() if js == {RIGHT})
                for q in sorted(q for q, js in said.items() if js == {WRONG}):
                    for g in good:
                        pairs[(part, g, q)].append(r)
        out.append("  WHERE TWO READERS OF ONE THING DISAGREE AT GATHER (the one that had his answer / the one that did not: notes; of them right in the file):")
        for k, v in sorted(pairs.items(), key=lambda kv: -len(kv[1]))[:24]:
            out.append("    %4d  %-5s  %s  had it;  %s  did not   -> right in the file %d" % (len(v), k[0], k[1], k[2], sum(1 for x in v if x["pitch"]["EXPORT"]["j"] == RIGHT)))
        index = {tuple(key_of(r)): r for r in rs}
        for a, fn in (("pitch", cause_pitch), ("length", cause_length)):
            bad = [r for r in rs if r[a]["EXPORT"]["j"] != RIGHT]
            groups: Dict[str, Dict[str, List[dict]]] = collections.defaultdict(lambda: collections.defaultdict(list))
            hang: Dict[str, List[dict]] = collections.defaultdict(list)
            for r in bad:
                root = index.get(tuple(r["hangs_on"])) if (a == "pitch" and r.get("hangs_on")) else None
                if root is not None:
                    hang[fn(root)[0]].append(r)
                else:
                    g, d = fn(r)
                    groups[g][re.sub(r"\d+(\.\d+)?", "N", d)[:150]].append(r)
            out.append("  NOT RIGHT IN THE FILE, %s, BY FIRST CAUSE: %d notes (%d first losses, %d that hang on an earlier note of theirs)" % (
                a, len(bad), len(bad) - sum(len(v) for v in hang.values()), sum(len(v) for v in hang.values())))
            for g, ds in sorted(groups.items(), key=lambda kv: -(sum(len(v) for v in kv[1].values()) + len(hang.get(kv[0], ())))):
                n = sum(len(v) for v in ds.values())
                blue = sum(1 for v in ds.values() for x in v if x[a]["EXPORT"].get("colour") == "blue")
                second = sum(1 for v in ds.values() for x in v if x[a]["EXPORT"]["j"] == OPEN_WITH)
                out.append("    %4d (+%d hanging)  %s   [blue %d, of them his spelling second %d; plain or unwritten %d]" % (n, len(hang.get(g, ())), g, blue, second, n - blue))
                for d, v in sorted(ds.items(), key=lambda kv: -len(kv[1]))[:6]:
                    out.append("            %3d  %s   e.g. %s" % (len(v), d, _eg(v, examples)))
        ex = [e for e in extras if e["plate"] == plate]
        c = collections.Counter(re.sub(r"\d+(\.\d+)?", "N", str(e["story"]))[:120] for e in ex)
        out.append("  OURS, NOT HIS: %d extra notes -- " % len(ex) + "; ".join("%s %d" % kv for kv in c.most_common(8)))
        un = [r for r in rs if r.get("unexplained_natural")]
        out.append("  NATURALS OF HIS NO SIGN OF HIS EXPLAINS (none printed, none carried, no tie; under the key we read -- a slip in his truth, a key we "
                   "read wrong, or a courtesy our derivation cannot see; listed, never corrected for): %d%s" % (
                       len(un), "".join("\n      p%d %s bar %s beat %g %s (file: %s)" % (r["page"], r["instrument"], r["bar"], r["beat"], r["his"]["pitch"],
                                                                                       r["pitch"]["EXPORT"]["cls"]) for r in un[:40])))
    return "\n".join(out)


# ───────────────────────────── 9. the controls a person runs ─────────────────────────────

def record_of_rows(path: pathlib.Path):
    """The page's kept rows as the record object `trace` reads (`export.Record`)."""
    from . import export as X
    rec: Dict[str, List[dict]] = {"observations": [], "abstentions": [], "verdicts": []}
    with gzip.open(path, "rt") as fh:
        for line in fh:
            row = json.loads(line)
            k = row.pop("_k")
            if k in ("o", "a", "v"):
                rec[{"o": "observations", "a": "abstentions", "v": "verdicts"}[k]].append(row)
    return X.Record({"record": rec})


def row_lines(r: dict) -> List[dict]:
    """Every record row a table row shows, with the stage column it shows it under."""
    out = []
    for a in ANSWERS:
        for st in STAGES[:4]:
            c = r[a][st]
            if c.get("carried"):
                continue
            groups = [c.get("rows"), c.get("readers"), c.get("steps")] + [(c.get(p) or {}).get(k) for p in ("place", "sign") for k in ("readers", "verdicts")]
            for x in itertools.chain.from_iterable(g or () for g in groups):
                if x.get("id"):
                    out.append(dict(x, column=st, answer=a, shown_as=str(x.get("stage") or st).split(",")[0]))
    return out


def agree_with_trace(r: dict, rec) -> List[str]:
    """Control 2: one note's row against `trace.trace` of its mark, row by row. Every record row the table shows AT the mark must be in
    the trace, under the same stage, with the same quantity, author and outcome; and every verdict of the answers' quantities that the
    trace holds at the mark must be in the table. [] = they agree."""
    from . import trace as T
    t = T.trace(rec, r["mark"])
    steps = {s["id"]: s for s in t["steps"]}
    bad, mine = [], set()
    for x in row_lines(r):
        if x.get("at") != r["mark"]:
            continue
        mine.add(x["id"])
        s = steps.get(x["id"])
        if s is None:
            bad.append("%s %s: the table shows it, the trace of %s does not hold it" % (x["id"], x.get("quantity"), r["mark"]))
            continue
        if s["stage"] != x["shown_as"]:
            bad.append("%s %s: the table shows it under %s, the trace under %s" % (x["id"], x.get("quantity"), x["shown_as"], s["stage"]))
        if s["quantity"] != x.get("quantity") or (s.get("decider") or s.get("reader")) != x.get("reader"):
            bad.append("%s: the table says %s by %s, the trace %s by %s" % (x["id"], x.get("quantity"), x.get("reader"), s["quantity"], s.get("decider") or s.get("reader")))
        if s["row"] == "verdict" and (s["outcome"] != x.get("outcome") or s.get("reason") != x.get("reason")):
            bad.append("%s %s: the table says %s (%s), the trace %s (%s)" % (x["id"], x.get("quantity"), x.get("outcome"), x.get("reason"), s["outcome"], s.get("reason")))
    wanted = set(itertools.chain.from_iterable(ROOTS.values())) | set(itertools.chain.from_iterable(ADJ[k] for k in ("place", "length", "exists"))) | {"sign_before_note"}
    for s in t["steps"]:
        if s["row"] == "verdict" and s["quantity"] in wanted and s["id"] not in mine and not (s["quantity"] in ADJ["length"] and s["quantity"] != "duration"):
            bad.append("%s %s by %s (%s): the trace holds it at the mark, the table does not show it" % (s["id"], s["quantity"], s.get("decider"), s["stage"]))
    return bad


def check_trace(tables: Sequence[pathlib.Path], n: int, log=print) -> int:
    """`n` notes per table, spread over its pages and over right and not-right notes, each held against `trace`."""
    total = bad_n = 0
    for d in tables:
        rows, _ = load_table(d)
        info = json.loads(next(d.glob("info.*.json")).read_text())
        written = pathlib.Path(info["written"])
        rows = [r for r in rows if r["mark"]]
        lost = [r for r in rows if r["pitch"]["EXPORT"]["j"] != RIGHT or r["length"]["EXPORT"]["j"] != RIGHT]
        fine = [r for r in rows if r not in lost]
        pick = [lost[i * len(lost) // max(1, n // 2)] for i in range(min(n // 2, len(lost)))]
        pick += [fine[i * len(fine) // max(1, n - len(pick))] for i in range(min(n - len(pick), len(fine)))]
        recs: Dict[int, Any] = {}
        for r in pick:
            if r["page"] not in recs:
                recs.clear()
                recs[r["page"]] = record_of_rows(rows_path(written, r["page"]))
            bad = agree_with_trace(r, recs[r["page"]])
            total += 1
            bad_n += bool(bad)
            log("%s p%d %s bar %s beat %g %s (%s): %s" % (info["plate"], r["page"], r["instrument"], r["bar"], r["beat"], r["his"]["pitch"], r["mark"],
                                                          "agrees with trace, %d rows" % len([x for x in row_lines(r) if x.get("at") == r["mark"]]) if not bad else "DIFFERS"))
            for b in bad:
                log("    " + b)
    log("trace agreement: %d notes checked, %d differ" % (total, bad_n))
    return bad_n


def cut(table: pathlib.Path, page: int, bars: Sequence[Tuple[str, str]], out: pathlib.Path) -> Dict[str, Any]:
    """Cut a few of his bars out of a BUILT read into a small read that stands alone (the written file's measures, the boxes, the symbols,
    the page's rows at those bars, his truth of them): the fixtures of the tests, cut from real pages, never drawn."""
    import xml.etree.ElementTree as ET
    info = json.loads(next(table.glob("info.*.json")).read_text())
    plate, written = info["plate"], pathlib.Path(info["written"])
    f = lambda suf, base=written: base.with_name(base.name + suf)     # noqa: E731
    truth = [b for b in BT.load_truth(plate).get((plate, page), []) if (b["place"].get("staff_name"), str(b["place"].get("bar"))) in set(bars)]
    lacking = set(bars) - {(b["place"].get("staff_name"), str(b["place"].get("bar"))) for b in truth}
    if lacking:         # (two staves of one name -- the two violins -- both come)
        raise SystemExit("his truth of page %d holds no bar %s" % (page, sorted(lacking)))
    places = {(b["place"]["system"], b["place"]["staff"], b["place"]["cell"]) for b in truth}

    def keep(subject: Optional[str]) -> bool:
        pl = LL.place_of(subject)
        return pl is not None and pl[0] == page and tuple(pl[1:]) in places

    sym = json.loads(f(".symbols.json").read_text())
    hosts = [h for h in sym["hosts"] if keep(h.get("rg"))]
    parts, measures = {h["part"] for h in hosts}, {str(h["measure"]) for h in hosts} | {"1"}
    tree = ET.parse(f(".musicxml"))
    root = tree.getroot()
    pl = root.find("part-list")
    for sp in list(pl):
        if sp.tag != "score-part" or sp.get("id") not in parts:
            pl.remove(sp)
    for part in list(root.findall("part")):
        if part.get("id") not in parts:
            root.remove(part)
            continue
        for m in list(part.findall("measure")):
            if m.get("number") not in measures:
                part.remove(m)
    out.mkdir(parents=True, exist_ok=True)
    dst = out / "read"
    tree.write(f(".musicxml", dst), encoding="unicode")
    from .judged import iter_array
    mr = f(".mini-record.json")
    drop = ("considered", "used", "correlated", "basis")
    mini = {"observations": [o for o in iter_array(mr, "observations") if keep(o.get("subject"))], "abstentions": [],
            "verdicts": [{k: v[k] for k in v if k not in drop} for v in iter_array(mr, "verdicts") if keep(v.get("subject"))],
            "lean_reads": [x for x in iter_array(mr, "lean_reads") if keep(x.get("subject"))]}
    f(".mini-record.json", dst).write_text(json.dumps(mini, default=str))
    f(".symbols.json", dst).write_text(json.dumps(dict(sym, hosts=hosts, loose=[x for x in sym.get("loose") or [] if keep(x.get("rg") or x.get("host"))],
                                                         unprinted=[u for u in sym.get("unprinted") or [] if keep(u.get("rg"))], red_bar_reasons=None), default=str))
    f(".extra.json", dst).write_text(json.dumps([v for v in json.loads(f(".extra.json").read_text()) if keep(v.get("subject"))] if f(".extra.json").exists() else [], default=str))
    R = load_rows(rows_path(written, page))
    staves = {"staff/%d/%d/%d" % (page, s, st) for s, st, _c in places} | {"system/%d/%d" % (page, s) for s, _st, _c in places} | {"page/%d" % page}
    owners = {str(v["value"]) for sub, vs in R.ver.items() if keep(sub) for v in vs if v.get("quantity") == "glyph_owner" and v.get("outcome") == "decided"}
    kept = 0
    with gzip.open(rows_path(dst, page), "wt", compresslevel=9) as fh:
        fh.write(json.dumps({"_k": "meta", "infer_first": R.infer_first(), "cut_from": written.name, "page": page, "bars": sorted(bars)}) + "\n")
        for sub in sorted(set(R.obs) | set(R.ver)):
            anc = sub in staves or sub in owners
            if not (keep(sub) or anc):
                continue
            for row in ([] if anc else R.obs.get(sub, [])) + R.ver.get(sub, []):
                row = {k: v for k, v in row.items() if k not in ("missing", "declined", "excluded", "margin")}
                if anc and row.get("quantity") not in ("clef", "key_signature", "instrument", "part_transposition", "transposition_named"):
                    continue
                if isinstance(row.get("detail"), dict):
                    row["detail"] = {k: v for k, v in row["detail"].items() if len(json.dumps(v, default=str)) <= 400}
                fh.write(json.dumps(row, default=str) + "\n")
                kept += 1
    (out / "truth.json").write_text(json.dumps(truth))
    (out / "info.json").write_text(json.dumps(dict(plate=plate, page=page, bars=sorted(bars), cut_from=str(written), rows=kept)))
    return dict(rows=kept, bars=len(truth), out=str(out))


# ───────────────────────────── 10. the command ─────────────────────────────

def build(written: pathlib.Path, plate: str, pages: Sequence[int], out: pathlib.Path, record: Optional[pathlib.Path] = None, log=print, truth=None) -> Dict[str, Any]:
    """Page by page: the written side once, then each asked page's rows (cut from `record` in a stream if not yet beside the written file)."""
    W = Written(written, plate, pages, truth=truth)
    covered = [p for p in pages if p in W.res["covered"]]
    missing = [p for p in covered if not rows_path(written, p).exists()]
    if missing and record is None:
        raise SystemExit("no rows for page(s) %s beside %s and no --record to cut them from" % (missing, written))
    if missing:
        stream_record_rows(record, covered, written, log)
    out.mkdir(parents=True, exist_ok=True)
    info: Dict[str, Any] = dict(plate=plate, written=str(written), record=str(record) if record else None, pages={}, not_covered=[p for p in pages if p not in covered],
                                filing=W.filing is not None, paired_by=W.res.get("paired_by"))
    for p in covered:
        R = load_rows(rows_path(written, p))
        rows, extras = page_rows(W, R, p)
        bad = reconcile(rows, extras, W.items, p)
        (out / ("journey.%s.p%d.jsonl" % (plate, p))).write_text("".join(json.dumps(r, default=str) + "\n" for r in rows))
        (out / ("extras.%s.p%d.jsonl" % (plate, p))).write_text("".join(json.dumps(r, default=str) + "\n" for r in extras))
        t = summary(rows, extras, bad, "%s page %d (%s)" % (plate, p, written.name))
        (out / ("summary.%s.p%d.txt" % (plate, p))).write_text(t + "\n\n" + "\n".join(line_of(r) for r in rows) + "\n")
        info["pages"][p] = dict(notes=len(rows), extras=len(extras), totals=totals(rows, extras), scorer=scorer_totals(W.items, p), differences=bad,
                                explained=explained(rows))
        log(t)
        del R
    (out / ("info.%s.json" % plate)).write_text(json.dumps(info, indent=1, default=str))
    return info


def _ints(s: str) -> List[int]:
    return [int(x) for x in s.split(",") if x.strip() != ""]


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="note_journey", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read", help="build the table of one read")
    r.add_argument("--plate", required=True)
    r.add_argument("--pages", required=True, type=_ints)
    r.add_argument("--record", type=pathlib.Path, help="a saved record through INFER: its rows are cut page by page in a stream")
    r.add_argument("--gathered", type=pathlib.Path, help="a saved GATHER: re-decided on this tree and exported (a few pages; never a movement)")
    r.add_argument("--written", type=pathlib.Path, help="the written side as PREFIX (PREFIX.musicxml, .mini-record.json, .symbols.json): used as it stands")
    r.add_argument("--export", action="store_true", help="with --record and no --written: load the record whole and export it (about 8 GB for a movement)")
    r.add_argument("--plant", action="append", default=[], metavar="SUBJECT:QUANTITY:DELTA",
                   help="with --gathered, THE CONTROL'S OWN FAULT: add DELTA to that gathered reading before the stages run")
    r.add_argument("--out", type=pathlib.Path, required=True)
    n = sub.add_parser("note", help="one note's row in full")
    n.add_argument("table", type=pathlib.Path)
    n.add_argument("--page", type=int)
    n.add_argument("--who", help="the instrument, as his truth names the staff")
    n.add_argument("--bar")
    n.add_argument("--beat", type=float)
    n.add_argument("--pitch")
    c = sub.add_parser("compare", help="two reads' tables, note by note")
    c.add_argument("a", type=pathlib.Path)
    c.add_argument("b", type=pathlib.Path)
    c.add_argument("--json", type=pathlib.Path)
    a = sub.add_parser("analyse", help="the funnel, the changes and the first causes of one or more tables")
    a.add_argument("tables", type=pathlib.Path, nargs="+")
    a.add_argument("--examples", type=int, default=5)
    t = sub.add_parser("check-trace", help="control: N notes of each table held against trace.trace of their marks")
    t.add_argument("tables", type=pathlib.Path, nargs="+")
    t.add_argument("--n", type=int, default=20)
    k = sub.add_parser("cut", help="cut a few bars of a built read into a small read that stands alone (test fixtures)")
    k.add_argument("table", type=pathlib.Path)
    k.add_argument("--page", type=int, required=True)
    k.add_argument("--bars", required=True, help="INSTRUMENT:BAR,INSTRUMENT:BAR,... as his truth names them")
    k.add_argument("--out", type=pathlib.Path, required=True)
    args = ap.parse_args(argv)
    if args.cmd == "read":
        written = args.written
        if written is None:
            written = args.out / "read"
            if not written.with_name(written.name + ".musicxml").exists():
                if args.gathered is not None:
                    result = result_from_gathered(args.gathered, args.plant)
                elif args.record is not None and args.export:
                    from .record_io import load_record
                    result = load_record(str(args.record))
                    if "record" not in result:
                        result = {"record": result, "summary": {}}
                else:
                    raise SystemExit("give --written PREFIX (an exported read), or --gathered FILE, or --record FILE --export")
                export_result(result, args.pages, written, args.plate)
                del result
        info = build(written, args.plate, args.pages, args.out, record=args.record)
        return 1 if any(p["differences"] for p in info["pages"].values()) else 0
    if args.cmd == "note":
        rows, _ = load_table(args.table)
        hit = [x for x in rows if (args.page is None or x["page"] == args.page) and (args.who is None or (x["instrument"] or "").lower() == args.who.lower())
               and (args.bar is None or str(x["bar"]) == str(args.bar)) and (args.beat is None or abs(x["beat"] - args.beat) < 1e-6)
               and (args.pitch is None or x["his"]["pitch"] == args.pitch)]
        if not hit:
            print("no note of his in %s matches" % args.table)
            return 1
        print("\n\n".join(render_note(x) for x in hit))
        return 0
    if args.cmd == "compare":
        res = compare(load_table(args.a)[0], load_table(args.b)[0])
        if args.json:
            args.json.write_text(json.dumps(res, indent=1, default=str))
        print(render_compare(res))
        return 0
    if args.cmd == "check-trace":
        return 1 if check_trace(args.tables, args.n) else 0
    if args.cmd == "cut":
        print(cut(args.table, args.page, [tuple(x.split(":", 1)) for x in args.bars.split(",")], args.out))
        return 0
    rows, extras = [], []
    for t_ in args.tables:
        x, y = load_table(t_)
        rows.extend(x)
        extras.extend(y)
    print(analyse(rows, extras, args.examples))
    return 0


if __name__ == "__main__":
    sys.exit(main())
