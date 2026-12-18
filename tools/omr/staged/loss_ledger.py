"""ROADMAP 2.601 -- THE LOSS LEDGER: every mark of Sean's bar truth that a SAVED read loses or writes wrong, one row each, with the
stage where WE first lost it and the reason our reader gave; then grouped that way, both publishers side by side.

WHY (Sean, 2026-12-17 night): *"Can you find a way to improve our process so that when we go looking for the next lane it doesn't send
us on a dead end?"* -- and, shown the gate (CLAUDE.md section 6 "No lane without proof of reach"), *"Adopt it"*. Lanes chosen by the size of
a truth-side label ("wrong accidentals: 123") built nothing a third of the time; the next lane is chosen from a cause in OUR reader. Lane
2.592 made this ledger once by hand (`origin/lane-2.592`, `benchmarks/loss-ledger-2592-2026-12/ledger.py`); this is that census as one
read-only command over the saved read every lane already has.

WHAT IT READS (nothing else; read-only; no reader, flag or written file changes; no gather; no whole record load):
  * the written file (`.musicxml`), scored by `bar_truth.score_file` -- the ONE scorer: every item, its verdict and its first-loss
    fields (`root`, `loss`, `hangs_on`) are the scorer's own;
  * the mini-record (`.mini-record.json`, `lane_report.run_arm`): every `glyph_box` observation and the verdicts of
    `judged._QUANTITIES` (duration, notehead_is_not_a_notehead, unboxed_ink_is_a_rest, notehead_is_an_eighth_rest, arc_kind), STREAMED
    (`judged.iter_array`) and kept for the asked pages only;
  * the symbols file (`.symbols.json`): written hosts with their boxes and onsets, `unprinted` (print-object="no" copies), `loose`
    marks, `red_bar_reasons` (the exporter's own first-loss reason per red / unread / partial bar);
  * the arc extra (`.extra.json`): the `page_arc_binding` verdicts, one run per page arc with its status, ends and reason.

HOW A TRUTH MARK MEETS THE RECORD: by PLACE -- (page, system, staff, cell) from the glyph subject, then the position in the bar: the
beat's x from the written notes of the same system and bar (every staff of a system stands in one column), the height from the written
notes of the same staff (their box centres against their written pitch). Never by box id alone. A box only says where to look; where
the place cannot be found the row says so ("cell only").

THE STAGE OF A FIRST LOSS (the vocabulary of `STAGES`): never boxed at GATHER / boxed as another kind / a candidate refused or left open
at ADJUDICATE (reader, reason word, signed margin where the record keeps one) / decided and changed by a rule at EVALUATE or INFER /
decided and not written at EXPORT (the `unprinted` copy, the red-bar reason) / written at another beat or place. Every stage claim
comes from the record's own fields; where the saved read cannot say, the stage is "cannot tell from the saved record" and the row names
the missing field (`missing`) -- a fallback never converts "cannot tell" into an answer (CLAUDE.md rule 8). A page with a written file
and no record is "not traceable: no record", never a guess.

    python3 -m tools.omr.staged.loss_ledger                                   # the newest saved baseline, every truth page it holds
    python3 -m tools.omr.staged.loss_ledger --baseline e05e3d7a6 --out DIR
    python3 -m tools.omr.staged.loss_ledger --read litolff:3:FILE.musicxml[:MINI-RECORD.json] --read brahms:1:FILE.musicxml
    (a --read page replaces the baseline's reading of that page; `--baseline none` reads only the --read pages)

OUTPUT (`--out`, default out/loss-ledger/<baseline>): `ledger.json` (every item that is not right: first losses with their stage, and
the items hanging on them), `ledger.csv` (the same, one row each), `summary.txt` (the totals proof, the stages, the groups by (kind,
stage, reader, reason) largest first with lost per publisher, hidden and what hangs on them, the both-publishers table by kind, and the
fields the saved read lacks with the rows each would settle).
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import pathlib
import re
import statistics
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import bar_truth as BT

ROOT = pathlib.Path(__file__).resolve().parents[3]
BASELINES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/sample-baselines")
PUBLISHER = {"litolff": "Litolff", "brahms": "Breitkopf"}
VERDICT_QUANTITIES = ("duration", "notehead_is_not_a_notehead", "unboxed_ink_is_a_rest", "notehead_is_an_eighth_rest", "arc_kind")

# ───────────────────────────── the stage vocabulary ─────────────────────────────

NEVER = "GATHER: never boxed"
OTHER_KIND = "GATHER: boxed as another kind"
UNDER = "GATHER: its place inside another written note's box"
REFUSED = "ADJUDICATE: refused"
OPEN = "ADJUDICATE: left open"
OTHER_STAFF = "ADJUDICATE: given to another staff"
WRONG = "ADJUDICATE: decided to another value"
KEPT = "ADJUDICATE: kept where nothing is printed"
ARC_OPEN = "ADJUDICATE: arc binding left open"
ARC_OTHER = "ADJUDICATE: arc bound otherwise"
EVAL = "EVALUATE: changed by a rule"
INFER = "INFER: chosen"
NOT_WRITTEN = "EXPORT: decided, not written"
COPY = "EXPORT: written as a not-printed copy"
ELSEWHERE = "EXPORT: written at another beat or place"
BOXED_LATER = "after GATHER: boxed, then lost (cannot tell where)"
CANNOT = "cannot tell from the saved record"
NO_RECORD = "not traceable: no record"
HANGS = "hangs on another loss"
STAGES = (NEVER, OTHER_KIND, UNDER, REFUSED, OPEN, OTHER_STAFF, WRONG, KEPT, ARC_OPEN, ARC_OTHER, EVAL, INFER, NOT_WRITTEN, COPY,
          ELSEWHERE, BOXED_LATER, CANNOT, NO_RECORD)
#: stage -> the pipeline stage it names (for the one-line split)
STAGE_OF = {NEVER: "GATHER", OTHER_KIND: "GATHER", UNDER: "GATHER", REFUSED: "ADJUDICATE", OPEN: "ADJUDICATE", OTHER_STAFF: "ADJUDICATE",
            WRONG: "ADJUDICATE", KEPT: "ADJUDICATE", ARC_OPEN: "ADJUDICATE", ARC_OTHER: "ADJUDICATE", EVAL: "EVALUATE", INFER: "INFER",
            NOT_WRITTEN: "EXPORT", COPY: "EXPORT", ELSEWHERE: "EXPORT", BOXED_LATER: "after GATHER", CANNOT: "cannot tell",
            NO_RECORD: "no record"}

#: The fields a saved read lacks, by the name a row gives, and what keeping each would cost (filled in from a full record's sizes
#: when `--cost RECORD` is given; otherwise the quantity names only).
MISSING = {
    "pitch": "the pitch / notehead_staff_position verdicts (where a head was placed on its staff)",
    "accidental": "the accidental reads (page_accidental_ink) and accidental_owner verdicts (which note a sign was given to)",
    "rest_refusal": "the rest_is_not_a_rest verdicts (why a rest box was refused)",
    "mark_reading": "the dynamic / direction cell verdicts and dynamic_is_not_a_dynamic (how a dynamic or word was read, kept or dropped)",
    "words": "the direction_word observations (the text reader's reads; no detector class carries a word)",
    "arc_trace": "the page_arc / page_span observations (an arc's ink seen and not traced)",
    "slash": "the stem_slash / tremolo observations",
    "ink_reads": "the reads with no box (page_heads, unboxed ink, Q.INK) at GATHER",
    "owner": "the glyph_owner / arc_owner verdicts (which staff a mark was given to)",
    "grace": "a grace-note reader's output (no saved field names grace notes)",
    "articulation": "the articulation / dot-role verdicts (a staccato dot read, given to its note or not)",
    "clef": "the clef reads (page-wide clef pass)",
}

# ───────────────────────────── small helpers ─────────────────────────────

_SUBJ = re.compile(r"^glyph/(-?\d+)/(\d+)/(\d+)/(\d+)/(\d+)$")
_CELLSUBJ = re.compile(r"^cell/(-?\d+)/(\d+)/(\d+)/(\d+)$")
_TPITCH = re.compile(r"([A-G])(bb|b|#|x|n)?(-?\d+)!?")
STEP_I = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
ARC_CLASSES = ("tie", "slur")
STRUCTURAL = {"staff", "ledgerLine", "beam", "stem", "brace", "bracket", "tie", "slur", "augmentationDot", "arpeggiato"}


def place_of(subject: Optional[str]) -> Optional[Tuple[int, int, int, int]]:
    m = _SUBJ.match(subject or "") or _CELLSUBJ.match(subject or "")
    return tuple(int(x) for x in m.groups()[:4]) if m else None


def diatonic(p: Optional[str]) -> Optional[int]:
    m = _TPITCH.fullmatch(p or "")
    return int(m.group(3)) * 7 + STEP_I[m.group(1)] if m else None


def host_pitch(p: Optional[str]) -> Optional[str]:
    """symbols.json writes step + alter + octave ('B-14' = Bb4, 'F16' = F#6): the scorer's spelling."""
    if not p or len(p) < 2 or p[0] not in STEP_I:
        return None
    alt = p[1:-1]
    try:
        a = int(float(alt)) if alt else 0
    except ValueError:
        return None
    return BT.pname(p[0], int(p[-1]), a) if a in (-2, -1, 0, 1, 2) else None


def frac(s: Any) -> Optional[float]:
    try:
        return float(Fraction(str(s)))
    except (ValueError, ZeroDivisionError):
        return None


def vnum(vid: str) -> int:
    try:
        return int(str(vid).split(":")[1])
    except (IndexError, ValueError):
        return 0


def short(x: Any, n: int = 60) -> str:
    s = x if isinstance(x, str) else json.dumps(x, default=str)
    return s if len(s) <= n else s[:n] + "..."


# ───────────────────────────── the saved read ─────────────────────────────

@dataclass
class Read:
    plate: str
    pages: Optional[List[int]]           # None = every truth page the file holds
    xml: pathlib.Path
    record: Optional[pathlib.Path] = None
    symbols: Optional[pathlib.Path] = None
    extra: Optional[pathlib.Path] = None
    source: str = ""


def _sibling(path: pathlib.Path, stem_suffix: str, want: str) -> Optional[pathlib.Path]:
    name = path.name
    if name.endswith(stem_suffix):
        p = path.with_name(name[: -len(stem_suffix)] + want)
        return p if p.exists() else None
    return None


def complete(r: Read) -> Read:
    """Fill the symbols / extra / record paths that stand beside the given ones (same stem)."""
    base = r.record if r.record else r.xml
    suf = ".mini-record.json" if r.record else ".musicxml"
    if r.record is None:
        r.record = _sibling(r.xml, ".musicxml", ".mini-record.json")
    if r.symbols is None:
        r.symbols = _sibling(base, suf, ".symbols.json")
    if r.extra is None:
        r.extra = _sibling(base, suf, ".extra.json")
    return r


def resolve_baseline(spec: str, root: pathlib.Path = BASELINES) -> Optional[pathlib.Path]:
    if spec in ("none", ""):
        return None
    dirs = [d for d in root.iterdir() if d.is_dir()] if root.exists() else []
    if spec == "latest":
        dated = []
        for d in dirs:
            ms = list(d.glob("*/manifest.json"))
            if ms:
                dated.append((max(m.stat().st_mtime for m in ms), d))
        if not dated:
            raise SystemExit("no saved baseline under %s" % root)
        return max(dated)[1]
    hit = [d for d in dirs if d.name.startswith(spec)]
    if len(hit) != 1:
        raise SystemExit("baseline %r: %d matches under %s" % (spec, len(hit), root))
    return hit[0]


def baseline_reads(d: pathlib.Path) -> List[Read]:
    out = []
    for pd in sorted(p for p in d.iterdir() if p.is_dir()):
        xs = sorted(pd.glob("*.off.musicxml")) or sorted(pd.glob("*.musicxml"))
        if not xs:
            continue
        out.append(complete(Read(plate=pd.name, pages=None, xml=xs[0], source="baseline %s/%s" % (d.name[:9], xs[0].name))))
    return out


def parse_read(spec: str) -> Read:
    """PLATE:PAGE[,PAGE]:FILE[:RECORD]"""
    parts = spec.split(":")
    if len(parts) < 3:
        raise SystemExit("--read wants PLATE:PAGE:FILE[:RECORD], got %r" % spec)
    plate, pages, f = parts[0], [int(x) for x in parts[1].split(",")], pathlib.Path(parts[2])
    rec = pathlib.Path(parts[3]) if len(parts) > 3 and parts[3] else None
    return complete(Read(plate=plate, pages=pages, xml=f, record=rec, source="read %s" % f.name))


# ───────────────────────────── the record of the asked pages ─────────────────────────────

@dataclass
class Box:
    subject: str
    page: int
    system: int
    staff: int
    cell: int
    cls: str
    cat: Optional[str]
    box: Tuple[float, float, float, float]
    reader: Optional[str]
    score: Optional[float]

    @property
    def cx(self) -> float:
        return (self.box[0] + self.box[2]) / 2

    @property
    def cy(self) -> float:
        return (self.box[1] + self.box[3]) / 2


class Record:
    """The glyph boxes and standing verdicts of the mini-record, kept for `pages` only (streamed, never loaded whole)."""

    def __init__(self, path: Optional[pathlib.Path], pages: Iterable[int]):
        self.path = path
        self.boxes: Dict[int, List[Box]] = collections.defaultdict(list)
        self.by_subject: Dict[str, Box] = {}
        self.V: Dict[Tuple[str, str], List[dict]] = collections.defaultdict(list)
        self.by_cell: Dict[Tuple[int, int, int, int], List[str]] = collections.defaultdict(list)
        if path is None:
            return
        from .judged import iter_array
        keep = set(pages)
        for o in iter_array(path, "observations"):
            if o.get("quantity") != "glyph_box":
                continue
            pl = place_of(o.get("subject"))
            if not pl or pl[0] not in keep:
                continue
            det = o.get("detail") or {}
            bb = det.get("bbox_page_px")
            if not (isinstance(bb, list) and len(bb) == 4):
                continue
            b = Box(o["subject"], pl[0], pl[1], pl[2], pl[3], str((o.get("value") or ["?"])[0]), det.get("category"),
                    tuple(float(v) for v in bb), o.get("reader"), o.get("score"))
            self.boxes[pl[0]].append(b)
            self.by_subject[b.subject] = b
        for v in iter_array(path, "verdicts"):
            s = v.get("subject")
            pl = place_of(s)
            if not pl or pl[0] not in keep:
                continue
            det = v.get("detail") if isinstance(v.get("detail"), dict) else {}
            val = v.get("value")
            self.V[(s, v["quantity"])].append(dict(
                id=v.get("id"), outcome=v.get("outcome"), value=val if not isinstance(val, (dict, list)) else short(val, 80),
                beats=(val or {}).get("beats") if isinstance(val, dict) else None, decider=v.get("decider"), reason=v.get("reason"),
                margin=v.get("margin"), supersedes=v.get("supersedes"), owner=det.get("owner"), twin=det.get("twin")))
            self.by_cell[pl].append(s)

    def standing(self, subject: str, quantity: str) -> Optional[dict]:
        rows = self.V.get((subject, quantity))
        if not rows:
            return None
        sup = {r.get("supersedes") for r in rows}
        live = [r for r in rows if r["id"] not in sup] or rows
        return max(live, key=lambda r: vnum(r["id"]))


class Symbols:
    def __init__(self, path: Optional[pathlib.Path], pages: Iterable[int]):
        keep = set(pages)
        self.ok = path is not None
        self.hosts: List[dict] = []
        self.by_rg: Dict[str, dict] = {}
        self.by_cell: Dict[Tuple[int, int, int, int], List[dict]] = collections.defaultdict(list)
        self.unprinted: Dict[str, dict] = {}
        self.loose_by_cell: Dict[Tuple[int, int, int, int], List[dict]] = collections.defaultdict(list)
        self.red: Dict[Tuple[int, int, int, int], List[str]] = collections.defaultdict(list)
        if path is None:
            return
        d = json.loads(path.read_text())
        for h in d.get("hosts") or []:
            pl = place_of(h.get("rg"))
            if not pl or pl[0] not in keep:
                continue
            h = dict(h, place=pl, on=frac(h.get("onset")), spelled=host_pitch(h.get("pitch")))
            self.hosts.append(h)
            self.by_rg[h["rg"]] = h
            self.by_cell[pl].append(h)
        for u in d.get("unprinted") or []:
            if u.get("rg"):
                self.unprinted[u["rg"]] = u
        for l_ in d.get("loose") or []:
            pl = place_of(l_.get("rg"))
            if pl and pl[0] in keep:
                self.loose_by_cell[pl].append(l_)
        for sect, block in (d.get("red_bar_reasons") or {}).items():
            for b in (block or {}).get("list") or []:
                k = (b.get("page"), b.get("system"), b.get("staff"), b.get("cell"))
                if k[0] in keep:
                    self.red[k].append("%s:%s" % (sect, b.get("reason")))


class Arcs:
    """The page-arc runs of the `page_arc_binding` verdicts, by the heads at their ends."""

    def __init__(self, path: Optional[pathlib.Path], pages: Iterable[int]):
        keep = set(pages)
        self.ok = path is not None
        self.runs: List[dict] = []
        self.by_head: Dict[str, List[dict]] = collections.defaultdict(list)
        if path is None:
            return
        for v in json.loads(path.read_text()):
            pl = re.match(r"page/(-?\d+)", v.get("subject") or "")
            if not pl or int(pl.group(1)) not in keep:
                continue
            for r in (v.get("detail") or {}).get("runs") or []:
                self.runs.append(r)
                for side in ("left", "right"):
                    h = (r.get(side) or {}).get("head")
                    if h:
                        self.by_head[h].append(dict(r, _side=side))
                for k in ("start", "stop"):
                    if r.get(k) and r.get(k) not in {(r.get("left") or {}).get("head"), (r.get("right") or {}).get("head")}:
                        self.by_head[r[k]].append(dict(r, _side="left" if k == "start" else "right"))


# ───────────────────────────── geometry from the written notes ─────────────────────────────

class Geo:
    """x of a beat (the written notes of the same system and bar, all staves) and y of a pitch (the written notes of the same staff,
    box centre against written pitch: one slope per page, one offset per staff). Boxes identify where to look; nothing here is a read."""

    def __init__(self, sym: Symbols, rec: Record):
        self.col: Dict[Tuple[int, int, int], Dict[float, List[float]]] = collections.defaultdict(lambda: collections.defaultdict(list))
        pairs: Dict[Tuple[int, int, int], List[Tuple[int, float]]] = collections.defaultdict(list)
        for h in sym.hosts:
            pg, sy, st, ce = h["place"]
            if h.get("cx") is None:
                continue
            if h["on"] is not None:
                self.col[(pg, sy, ce)][round(h["on"], 4)].append(float(h["cx"]))
            d = diatonic(h.get("spelled"))
            if h.get("kind") == "note" and d is not None and h.get("cy") is not None:
                pairs[(pg, sy, st)].append((d, float(h["cy"])))
        self.slope: Dict[int, float] = {}
        by_page: Dict[int, List[float]] = collections.defaultdict(list)
        for k, ps in pairs.items():
            for i in range(len(ps)):
                for j in range(i + 1, min(len(ps), i + 25)):
                    dd = ps[j][0] - ps[i][0]
                    if dd:
                        by_page[k[0]].append((ps[i][1] - ps[j][1]) / dd)
        for pg, ss in by_page.items():
            pos = [s for s in ss if s > 0]
            if pos:
                self.slope[pg] = statistics.median(pos)
        self.offset: Dict[Tuple[int, int, int], float] = {}
        for k, ps in pairs.items():
            b = self.slope.get(k[0])
            if b:
                self.offset[k] = statistics.median(cy + b * d for d, cy in ps)
        self.cellx: Dict[Tuple[int, int, int], Tuple[float, float]] = {}
        for pg, bs in rec.boxes.items():
            acc: Dict[Tuple[int, int, int], List[float]] = collections.defaultdict(list)
            for b in bs:
                if b.cls not in ("staff",):
                    acc[(pg, b.system, b.cell)].extend((b.box[0], b.box[2]))
            for k, xs in acc.items():
                self.cellx[k] = (min(xs), max(xs))

    def step(self, page: int) -> Optional[float]:
        return self.slope.get(page)

    def x(self, page: int, system: int, cell: int, t: Optional[float]) -> Tuple[Optional[float], str]:
        col = sorted((on, statistics.median(xs)) for on, xs in self.col.get((page, system, cell), {}).items())
        if t is None:
            return None, "cell only"
        for on, x in col:
            if abs(on - t) < 1e-3:
                return x, "column"
        left = [(on, x) for on, x in col if on < t]
        right = [(on, x) for on, x in col if on > t]
        if left and right:
            a, b = left[-1], right[0]
            return a[1] + (t - a[0]) / (b[0] - a[0]) * (b[1] - a[1]), "between"
        return None, "cell only"

    def y(self, page: int, system: int, staff: int, pitch: Optional[str]) -> Optional[float]:
        d = diatonic(pitch)
        b, a = self.slope.get(page), self.offset.get((page, system, staff))
        if d is None or b is None or a is None:
            return None
        return a - b * d


# ───────────────────────────── one first loss ─────────────────────────────

@dataclass
class Ctx:
    plate: str
    rec: Record
    sym: Symbols
    arcs: Arcs
    geo: Geo
    right_by_cell: Dict[Tuple[int, int, int, int], List[dict]] = field(default_factory=dict)
    items_by_cell: Dict[Tuple[int, int, int, int], List[dict]] = field(default_factory=dict)


def fate(stage: str, reader: Optional[str] = None, reason: Optional[str] = None, margin: Any = None, how: str = "",
         missing: Sequence[str] = (), **evidence: Any) -> dict:
    return dict(stage=stage, reader=reader or "-", reason=reason or "-", margin=margin, how=how, missing=list(missing),
                evidence={k: v for k, v in evidence.items() if v not in (None, [], {}, "")})


def red_of(ctx: Ctx, place: Tuple[int, int, int, int]) -> Optional[str]:
    r = ctx.sym.red.get(place)
    return ",".join(sorted(set(r))) if r else None


def stage_of_decider(decider: Optional[str]) -> str:
    d = decider or ""
    if d.startswith("infer"):
        return INFER
    if d.startswith(("reconcile", "share_", "size_")):
        return EVAL
    return WRONG


def head_fate(ctx: Ctx, b: Box, place: Tuple[int, int, int, int], what: str = "head") -> dict:
    """What the record did with one unwritten head box, first stage that let it go."""
    s = b.subject
    ev = dict(box=s, cls=b.cls, box_reader=b.reader, score=round(b.score or 0, 3))
    if s in ctx.sym.unprinted:
        return fate(COPY, "export", "print-object=no copy", how="its box is written as a not-printed copy (voice %s)"
                    % ctx.sym.unprinted[s].get("voice"), **ev)
    nn = ctx.rec.standing(s, "notehead_is_not_a_notehead")
    if nn and nn["outcome"] == "decided" and nn["value"] in (True, "True"):
        return fate(REFUSED, nn["decider"], nn["reason"], nn["margin"], how="boxed %s, refused as a %s: %s" % (b.cls, what, nn["reason"]), **ev)
    if nn and nn["outcome"] in ("narrowed", "abstained"):
        return fate(OPEN, nn["decider"], nn["reason"], nn["margin"], how="boxed %s, 'is it a head' left open: %s" % (b.cls, nn["reason"]), **ev)
    er = ctx.rec.standing(s, "notehead_is_an_eighth_rest")
    if er and er["outcome"] == "decided" and er["value"] not in (False, "False", None):
        return fate(REFUSED, er["decider"], "read as an eighth rest", er["margin"], how="boxed %s, read as an eighth rest" % b.cls, **ev)
    du = ctx.rec.standing(s, "duration")
    if du and du["outcome"] == "abstained" and du["reason"] == "owned_by_another_staff":
        return fate(OTHER_STAFF, du["decider"], "owned_by_another_staff", du["margin"],
                    how="boxed %s, given to %s" % (b.cls, du.get("owner")), owner=du.get("owner"), twin=du.get("twin"), **ev)
    if du and du["outcome"] in ("narrowed", "abstained"):
        return fate(OPEN, du["decider"], du["reason"], du["margin"], how="kept as a head, its length left open (%s); bar: %s"
                    % (du["reason"], red_of(ctx, place) or "no red reason filed"), red=red_of(ctx, place), **ev)
    if du and du["outcome"] == "decided":
        r = red_of(ctx, place)
        return fate(NOT_WRITTEN, "export", ("the bar's red reason: %s" % r) if r else "no reason filed", how="decided (%s, %s beats) and not written; bar: %s"
                    % (du["reason"], du.get("beats"), r or "no red reason filed"), **ev)
    if nn is None and du is None:
        return fate(CANNOT, None, "no verdict saved for its box", how="boxed %s; no notehead or duration verdict saved" % b.cls,
                    missing=["pitch"], **ev)
    return fate(CANNOT, None, "kept as a head, no length verdict", how="boxed %s, kept as a head; no duration verdict saved" % b.cls, **ev)


def boxes_near(ctx: Ctx, page: int, x: Optional[float], y: Optional[float], dx: float, dy: float, cell: Optional[Tuple[int, int, int]] = None,
               pred=None) -> List[Box]:
    out = []
    for b in ctx.rec.boxes.get(page, []):
        if pred is not None and not pred(b):
            continue
        if cell is not None and (b.system, b.cell) != (cell[0], cell[2]):
            continue
        if cell is not None and b.staff != cell[1] and (x is None or y is None):
            continue
        if x is not None and abs(b.cx - x) > dx:
            continue
        if y is not None and abs(b.cy - y) > dy:
            continue
        out.append(b)
    return out


def is_head(b: Box) -> bool:
    return b.cat == "notehead" or b.cls.startswith("notehead")


def hosts_at(ctx: Ctx, place, t: Optional[float], kind: Optional[str] = None, pitch: Optional[str] = None) -> List[dict]:
    out = []
    for h in ctx.sym.by_cell.get(tuple(place), []):
        if t is not None and (h["on"] is None or abs(h["on"] - t) > 1e-3):
            continue
        if kind and h.get("kind") != kind:
            continue
        if pitch and h.get("spelled") != pitch:
            continue
        out.append(h)
    return out


def note_missing(ctx: Ctx, it: dict) -> dict:
    place = (it["page"], it["system"], it["staff"], it["cell"])
    t, pitch = it.get("t"), it.get("truth")
    # written at another beat of its own bar (its pitch, not taken by one of his right notes)
    used = {(round(r.get("t") or -1, 3), r.get("truth")) for r in ctx.right_by_cell.get(place, []) if r["kind"] == "pitch"}
    other = [h for h in hosts_at(ctx, place, None, "note", pitch) if (round(h["on"] or -1, 3), pitch) not in used and h["on"] is not None
             and t is not None and abs(h["on"] - t) > 1e-3]
    if other:
        h = other[0]
        return fate(ELSEWHERE, "export", "its pitch written at another beat", how="its pitch is written at beat %g of the bar" % h["on"],
                    box=h["rg"], match="written note of its pitch")
    st = ctx.geo.step(it["page"])
    x, xhow = ctx.geo.x(it["page"], it["system"], it["cell"], t)
    y = ctx.geo.y(it["page"], it["system"], it["staff"], pitch)
    if st is None:
        return fate(CANNOT, None, "no written note gives the page's step size", missing=["pitch"], match="none")
    sp = 2 * st
    cellkey = (it["system"], it["staff"], it["cell"])
    heads = boxes_near(ctx, it["page"], x, y, 1.3 * sp, 1.0 * st, None if (x is not None and y is not None) else cellkey, is_head)
    heads.sort(key=lambda b: (abs(b.cy - y) if y is not None else 0) + (abs(b.cx - x) if x is not None else 0))
    if x is not None and y is not None:       # a box whose centre is elsewhere but whose rectangle covers its place (a tall or merged box)
        heads += [b for b in ctx.rec.boxes.get(it["page"], []) if is_head(b) and b not in heads
                  and b.box[0] - 0.3 * sp <= x <= b.box[2] + 0.3 * sp and b.box[1] - 0.5 * st <= y <= b.box[3] + 0.5 * st]
    match = "%s; height %s" % (xhow, "from the staff's written notes" if y is not None else "unknown")
    unwritten = [b for b in heads if b.subject not in ctx.sym.by_rg]
    written = [b for b in heads if b.subject in ctx.sym.by_rg]
    if unwritten and (x is not None or y is not None):
        f = head_fate(ctx, unwritten[0], place)
        f["evidence"]["match"] = match
        f["evidence"]["candidates"] = len(heads)
        return f
    if written and x is not None and y is not None:
        h = ctx.sym.by_rg[written[0].subject]
        if h["on"] is not None and t is not None and abs(h["on"] - t) > 1e-3:
            return fate(ELSEWHERE, "export", "its box written at another beat",
                        how="the head box at its place is written at beat %g as %s" % (h["on"], h.get("spelled")), box=h["rg"], match=match)
        return fate(UNDER, "detector", "one box, written as another note",
                    how="the only head box at its place is written as %s (one box, two notes)" % h.get("spelled"), box=h["rg"], match=match)
    if x is None and y is None:
        return fate(CANNOT, None, "place in the bar not found", how="no written note gives its beat's x or its staff's height",
                    missing=["pitch"], match=match)
    # a written note's box covering its place
    if x is not None and y is not None:
        for h in ctx.sym.by_cell.get(place, []):
            bx = h.get("box")
            if h.get("kind") == "note" and bx and bx[0] - 0.2 * sp <= x <= bx[2] + 0.2 * sp and bx[1] - 0.6 * st <= y <= bx[3] + 0.6 * st:
                return fate(UNDER, "detector", "inside another written note's box",
                            how="no box of its own; its place lies inside the written %s's box" % h.get("spelled"), box=h["rg"], match=match)
    others = [b for b in boxes_near(ctx, it["page"], x, y, 1.0 * sp, 1.2 * st, None if (x is not None and y is not None) else cellkey,
                                    lambda b: not is_head(b) and b.cls not in STRUCTURAL)]
    if others:
        b = others[0]
        return fate(OTHER_KIND, b.reader, "boxed as %s" % b.cls, how="the box at its place is a %s" % b.cls, box=b.subject, match=match)
    return fate(NEVER, "detector", "no box at its place", how="no box of any kind at its place", missing=["ink_reads"], match=match)


def note_wrong(ctx: Ctx, it: dict) -> dict:
    place = (it["page"], it["system"], it["staff"], it["cell"])
    t = it.get("t")
    hs = hosts_at(ctx, place, t, None, it.get("got")) if it.get("got") != "a rest" else hosts_at(ctx, place, t, "rest")
    if not hs:
        return fate(CANNOT, None, "the written note is not in the symbols file", missing=["pitch"])
    h = hs[0]
    b = ctx.rec.by_subject.get(h["rg"])
    ev = dict(box=h["rg"], cls=b.cls if b else None, box_reader=b.reader if b else None, blue=h.get("blue"))
    if it.get("got") == "a rest":
        if b is not None and is_head(b):
            er = ctx.rec.standing(b.subject, "notehead_is_an_eighth_rest")
            return fate(WRONG, er["decider"] if er else None, "a head box read as a rest" + (" (%s)" % er["reason"] if er else ""),
                        er["margin"] if er else None, how="its head box %s was written as a rest" % b.cls, **ev)
        if b is not None:
            return fate(OTHER_KIND, b.reader, "boxed as %s" % b.cls, how="the detector boxed a rest (%s) where the note is" % b.cls, **ev)
        ur = ctx.rec.standing(h["rg"], "unboxed_ink_is_a_rest")
        if ur:
            return fate(WRONG, ur["decider"], "unboxed ink read as a rest: %s" % ur["reason"], ur["margin"], **ev)
        return fate(CANNOT, None, "written as a rest, no box saved", missing=["ink_reads"], **ev)
    ds, dm = BT.pitch_distance(it.get("truth") or "", it.get("got") or "")
    if ds == 0:
        st = ctx.geo.step(it["page"]) or 8.0
        sp = 2 * st
        bx = h.get("box") or (b.box if b else None)
        sign = None
        if bx:
            near = [a for a in ctx.rec.boxes.get(it["page"], []) if a.cat == "accidental" and not a.cls.startswith("key")
                    and bx[0] - 3.0 * sp <= a.cx <= bx[0] + 0.3 * sp and abs(a.cy - (bx[1] + bx[3]) / 2) <= 3 * st]
            at = [a for a in near if abs(a.cy - (bx[1] + bx[3]) / 2) <= 1.0 * st]
            if at or near:
                ev["sign_box"] = (at or near)[0].subject
            # box centres within a step: they cannot tell this note's sign from a stacked neighbour's a step away (2.599 r2 names
            # the sign by its own filed height; 5 of its 10 "bound elsewhere" signs are such a neighbour here)
            sign = ("a sign box beside the head, within a step of its height (%s)" % at[0].cls if at else
                    "a sign box beside the head, further from its height" if near else "no detector box for a sign beside the head")
        # the sign's own read (page_accidental_ink) and its binding (accidental_owner) are not saved: a detector sign box beside the head
        # says a sign was boxed at GATHER and lost after; no box says nothing about the ink reader -> cannot tell
        stage = BOXED_LATER if sign and sign.startswith("a sign box beside the head, within a step") else CANNOT
        return fate(stage, "accidental to note", sign or "head box not found",
                    how="written %s for his %s (the accidental only)" % (it.get("got"), it.get("truth")), missing=["accidental"], **ev)
    # the note written at this beat is HIS note of another beat of the bar, itself not written right there: the bar's time slid
    slid = [j for j in ctx.items_by_cell.get(place, []) if j["kind"] == "pitch" and j is not it and j.get("truth") == it.get("got")
            and j["verdict"] != "right" and j.get("t") is not None and t is not None and abs(j["t"] - t) > 1e-3]
    if slid:
        j = slid[0]
        return fate(ELSEWHERE, "export", "his note of another beat written here (the bar's time slid)",
                    how="the %s written at beat %g is his %s of beat %g" % (it.get("got"), t, j["truth"], j["t"]), **ev)
    # a step or more off: is a head box at HIS height (unwritten), whose fate says why the written one stood in?
    y = ctx.geo.y(it["page"], it["system"], it["staff"], it.get("truth"))
    st = ctx.geo.step(it["page"])
    at_his = []
    if y is not None and st is not None and h.get("cx") is not None:
        at_his = [a for a in boxes_near(ctx, it["page"], float(h["cx"]), y, 1.3 * 2 * st, 0.7 * st, None, is_head)
                  if a.subject not in ctx.sym.by_rg and a.subject != h["rg"]]
    words = "a step off" if ds == 1 else "two or more steps off"
    # where does the written head's own box stand: at HIS height (the box is right, the placement from it went wrong) or at OURS
    y_ours = ctx.geo.y(it["page"], it["system"], it["staff"], it.get("got"))
    bcy = (b.cy if b is not None else (float(h["cy"]) if h.get("cy") is not None else None))
    if y is not None and y_ours is not None and st and bcy is not None:
        d_his, d_ours = abs(bcy - y) / st, abs(bcy - y_ours) / st
        ev["box_off_his_steps"], ev["box_off_ours_steps"] = round(d_his, 2), round(d_ours, 2)
        words += ("; its box stands at his height" if d_his < 0.5 <= d_ours else "; its box stands at our height" if d_ours < 0.5 <= d_his
                  else "; its box between")
    if at_his:
        hf = head_fate(ctx, at_his[0], place)
        return fate(WRONG, "head placement", "%s; the box at his height: %s" % (words, hf["stage"].split(": ")[-1]),
                    how="written %s for his %s; a head box at his height was %s (%s)" % (it.get("got"), it.get("truth"), hf["stage"], hf["reason"]),
                    missing=["pitch"], his_box=at_his[0].subject, his_box_fate="%s / %s" % (hf["stage"], hf["reason"]), **ev)
    return fate(WRONG, "head placement", "%s; no other box at his height" % words,
                how="written %s for his %s" % (it.get("got"), it.get("truth")), missing=["pitch"], **ev)


def value_loss(ctx: Ctx, it: dict) -> dict:
    place = (it["page"], it["system"], it["staff"], it["cell"])
    m = _TPITCH.search(it.get("sub") or "")
    hs = hosts_at(ctx, place, it.get("t"), "note", m.group(0) if m else None) or hosts_at(ctx, place, it.get("t"), "note")
    if not hs:
        return fate(CANNOT, None, "the written note is not in the symbols file")
    h = hs[0]
    du = ctx.rec.standing(h["rg"], "duration")
    ev = dict(box=h["rg"], written=h.get("type"), blue=h.get("blue"))
    if du is None:
        return fate(CANNOT, None, "no duration verdict saved for its box", **ev)
    if du["outcome"] in ("narrowed", "abstained"):
        return fate(OPEN, du["decider"], du["reason"], du["margin"], how="length left open: %s" % du["reason"], **ev)
    return fate(stage_of_decider(du["decider"]), du["decider"], du["reason"], du["margin"],
                how="his %s written %s: decided %s beats (%s)" % (it.get("truth"), it.get("got"), du.get("beats"), du["reason"]), **ev)


def extra_note(ctx: Ctx, it: dict) -> dict:
    place = (it["page"], it["system"], it["staff"], it["cell"])
    got = it.get("got")
    hs = hosts_at(ctx, place, it.get("t"), None, got if got and got != "rest" else None) or hosts_at(ctx, place, it.get("t"))
    if not hs:
        return fate(CANNOT, None, "the written note is not in the symbols file")
    h = hs[0]
    b = ctx.rec.by_subject.get(h["rg"])
    if b is None:
        ur = ctx.rec.standing(h["rg"], "unboxed_ink_is_a_rest")
        if ur:
            return fate(KEPT, ur["decider"], "unboxed ink read as a rest: %s" % ur["reason"], ur["margin"], box=h["rg"])
        return fate(CANNOT, None, "written from no saved box", missing=["ink_reads"], box=h["rg"])
    nn = ctx.rec.standing(b.subject, "notehead_is_not_a_notehead")
    q = "notehead_is_not_a_notehead" if is_head(b) else "duration"
    v = nn if is_head(b) else ctx.rec.standing(b.subject, "duration")
    return fate(KEPT, (v or {}).get("decider") or q, "%s box (%s) kept: %s" % (b.cls if not is_head(b) else "head", b.reader, (v or {}).get("reason")),
                (v or {}).get("margin"), how="boxed %s by %s (score %.2f), kept: %s" % (b.cls, b.reader, b.score or 0, (v or {}).get("reason")),
                box=b.subject, blue=h.get("blue"))


def rest_loss(ctx: Ctx, it: dict) -> dict:
    place = (it["page"], it["system"], it["staff"], it["cell"])
    t = it.get("t")
    got = it.get("got") or ""
    if it["verdict"] == "wrong" and frac(got) is not None:
        hs = hosts_at(ctx, place, t, "rest")
        if hs:
            du = ctx.rec.standing(hs[0]["rg"], "duration")
            if du:
                return fate(stage_of_decider(du["decider"]) if du["outcome"] == "decided" else OPEN, du["decider"], du["reason"], du["margin"],
                            how="his %s-beat rest written %s: %s" % (it.get("q"), got, du["reason"]), box=hs[0]["rg"])
            return fate(CANNOT, None, "no duration verdict saved for the rest", box=hs[0]["rg"])
    notes_here = "notes written at its beat: %s" % got if got and frac(got) is None else None
    st = ctx.geo.step(it["page"]) or 8.0
    sp = 2 * st
    x, xhow = ctx.geo.x(it["page"], it["system"], it["cell"], t)
    if it.get("q") is None:          # a whole-bar rest stands in the middle of its bar, not at its beat: the whole bar is its place
        x, xhow = None, "whole bar (a bar rest)"
    in_cell = [ctx.rec.by_subject[s] for s in sorted(set(ctx.rec.by_cell.get(place, []))) if s in ctx.rec.by_subject]
    in_cell += [b for b in ctx.rec.boxes.get(it["page"], []) if (b.system, b.staff, b.cell) == place[1:] and b not in in_cell]
    rests = [b for b in in_cell if (b.cat == "rest" or b.cls.startswith("rest")) and (x is None or abs(b.cx - x) <= 2.0 * sp)]
    # a bar rest is printed as a whole rest: a whole-rest box first, then any other rest box of the bar (named in the row)
    rests.sort(key=lambda b: ((abs(b.cx - x) if x is not None else (0 if b.cls == "restWhole" else 1)), b.box[0], b.subject))
    red = red_of(ctx, place)
    ev = dict(match=xhow, red=red, notes_here=notes_here)
    for b in rests:
        if x is None and b.cls != "restWhole":
            ev["kind_differs"] = "a bar rest; the box is %s" % b.cls
        s = b.subject
        hh = ctx.sym.by_rg.get(s)
        if hh is not None:
            if hh["on"] is not None and t is not None and abs(hh["on"] - t) > 1e-3:
                return fate(ELSEWHERE, "export", "its rest box written at another beat", how="its rest box is written at beat %g" % hh["on"], box=s, **ev)
            continue
        if s in ctx.sym.unprinted:
            return fate(COPY, "export", "print-object=no copy", how="its rest box is written as a not-printed copy (voice %s)"
                        % ctx.sym.unprinted[s].get("voice"), box=s, **ev)
        du = ctx.rec.standing(s, "duration")
        if du and du["outcome"] in ("narrowed", "abstained"):
            return fate(OPEN, du["decider"], du["reason"], du["margin"], how="rest box %s, length left open: %s" % (b.cls, du["reason"]), box=s, **ev)
        if du and du["outcome"] == "decided":
            return fate(NOT_WRITTEN, "export", ("the bar's red reason: %s" % red) if red else "no reason filed",
                        how="rest box %s decided (%s) and not written" % (b.cls, du["reason"]), box=s, **ev)
        refusals = [r.split(":", 1)[1] for r in ctx.sym.red.get(place, []) if "rest_box_refused" in r]
        if refusals:
            return fate(REFUSED, "rest_is_not_a_rest (named by the exporter's red-bar reason)", refusals[0].split(":", 1)[-1],
                        how="rest box %s refused; the bar's red reason names it" % b.cls, box=s, **ev)
        return fate(CANNOT, None, "rest box with no verdict saved", how="rest box %s, no duration verdict; its refusal is not saved" % b.cls,
                    missing=["rest_refusal"], box=s, **ev)
    # no rest box: a head box read (or refused) as an eighth rest, or unboxed ink judged in this bar
    if x is not None:
        for b in in_cell:
            er = ctx.rec.standing(b.subject, "notehead_is_an_eighth_rest")
            if er and abs(b.cx - x) <= 1.5 * sp:
                return fate(OPEN if er["outcome"] != "decided" else REFUSED, er["decider"], er["reason"], er["margin"],
                            how="a head box %s at its place, 'is it an eighth rest': %s" % (b.cls, er["reason"]), box=b.subject, **ev)
    ur = [ctx.rec.standing(s, "unboxed_ink_is_a_rest") for s in sorted(set(ctx.rec.by_cell.get(place, [])))]
    ur = [v for v in ur if v and not (v["outcome"] == "decided" and v["value"] in (False, "False"))]
    if ur:
        v = ur[0]
        if v["outcome"] == "decided":
            return fate(CANNOT, v["decider"], "unboxed ink read as a rest in this bar, not written",
                        how="unboxed ink decided %s (%s) in this bar; no position saved to tie it to this beat" % (v["value"], v["reason"]),
                        missing=["ink_reads"], match_by="bar only", **ev)
        return fate(OPEN, v["decider"], v["reason"], v["margin"], how="unboxed ink in this bar left open: %s (bar only; no position saved)" % v["reason"],
                    match_by="bar only", **ev)
    return fate(NEVER, "detector", "no rest box at its place", how="no rest box in its bar near its beat; no unboxed ink judged", missing=["ink_reads"], **ev)


def _runs_from(ctx: Ctx, rgs: Sequence[str], side: str = "left") -> List[dict]:
    out, seen = [], set()
    for rg in rgs:
        for r in ctx.arcs.by_head.get(rg, []):
            if r["_side"] == side and r.get("row") not in seen:
                seen.add(r.get("row"))
                out.append(r)
    return out


def _arc_boxes_from(ctx: Ctx, h: dict) -> List[Box]:
    st = ctx.geo.step(h["place"][0]) or 8.0
    sp = 2 * st
    out = [b for b in ctx.rec.boxes.get(h["place"][0], []) if b.cls in ARC_CLASSES and h.get("cx") is not None
           and float(h["cx"]) - 1.0 * sp <= b.box[0] <= float(h["cx"]) + 2.5 * sp and abs(b.cy - float(h["cy"])) <= 3.5 * sp]
    return sorted(out, key=lambda b: abs(b.box[0] - float(h["cx"])))


def arc_loss(ctx: Ctx, it: dict, want: str) -> dict:
    """A tie (from his note) or a slur (from its start end), by the runs whose end head is the written note there."""
    if it["kind"] == "tie":
        place = (it["page"], it["system"], it["staff"], it["cell"])
        m = _TPITCH.search((it.get("sub") or "").split()[-1])
        hs = hosts_at(ctx, place, it.get("t"), "note", m.group(0) if m else None)
        extra = it.get("truth") != "tied"
    else:
        ends = it.get("ends") or []
        wends = it.get("wends") or []
        extra = not ends
        e = next((x for x in ends if x.get("end") == "start"), ends[0] if ends else (wends[0] if wends else None))
        if e is None:
            return fate(CANNOT, None, "the slur's ends are not named")
        hs = hosts_at(ctx, tuple(e["cell"]), e.get("t"), "note", e.get("pitch"))
    if not ctx.arcs.ok:
        return fate(CANNOT, None, "no arc extra saved", missing=["arc_trace"])
    if not hs:
        return fate(CANNOT, None, "no written note at its start", how="his arc's start note is not written where the scorer looks")
    rgs = [h["rg"] for h in hs]
    runs = _runs_from(ctx, rgs, "left") or _runs_from(ctx, rgs, "right")
    ev = dict(start=rgs[0])
    if runs:
        r = next((x for x in runs if x.get("status") == "written"), runs[0])
        if r.get("status") == "written":
            if extra:
                return fate(KEPT, "adjudicate_page_arc_binding", r.get("rule") or "bound", how="a page arc bound and written as a %s where he has none"
                            % r.get("kind"), run=r.get("row"), **ev)
            if r.get("kind") and r["kind"] != want:
                return fate(WRONG, "adjudicate_page_arc_binding", "bound as a %s" % r["kind"], how="the arc from this note was bound as a %s (%s)"
                            % (r["kind"], r.get("rule")), run=r.get("row"), **ev)
            return fate(ARC_OTHER, "adjudicate_page_arc_binding", r.get("rule") or "bound elsewhere",
                        how="the arc from this note was bound %s -> %s" % (r.get("start"), r.get("stop")), run=r.get("row"), **ev)
        return fate(ARC_OPEN, "adjudicate_page_arc_binding", r.get("why") or r.get("status"), (r.get("left") or {}).get("margin_spaces"),
                    how="a page arc traced from this note, binding %s (%s)" % (r.get("status"), r.get("why")), run=r.get("row"), **ev)
    boxes = _arc_boxes_from(ctx, hs[0])
    if boxes:
        b = boxes[0]
        ak = ctx.rec.standing(b.subject, "arc_kind")
        if ak and ak["outcome"] == "decided" and ak["value"] != want and not extra:
            return fate(WRONG, ak["decider"], "decided %s" % ak["value"], ak["margin"], how="detector arc box %s, kind decided %s" % (b.cls, ak["value"]),
                        box=b.subject, **ev)
        if ak and ak["outcome"] != "decided":
            return fate(OPEN, ak["decider"], ak["reason"], ak["margin"], how="detector arc box %s, kind left open: %s" % (b.cls, ak["reason"]),
                        box=b.subject, **ev)
        return fate(CANNOT, ak["decider"] if ak else None, "arc box with no page run", how="detector arc box %s (%s), no page-arc run from this note"
                    % (b.cls, (ak or {}).get("value")), missing=["arc_trace"], box=b.subject, **ev)
    return fate(NEVER, "page arc reader", "no arc run or box from this note", how="no page-arc run and no detector arc box from this note",
                missing=["arc_trace"], **ev)


MARK_FAMILY = {
    "dynamic": lambda b: b.cls.startswith("dynamic") and "Hairpin" not in b.cls,
    "hairpin": lambda b: "Hairpin" in b.cls,
    "fermata": lambda b: b.cls.startswith("fermata"),
    "staccato": lambda b: b.cls.startswith("articStacc"),
    "trill": lambda b: b.cls.startswith("ornamentTrill"),
    "clef": lambda b: b.cls.startswith("clef"),
}
#: marks whose reading starts from a detector box (a page-wide ink reader reads hairpins and clefs: no box says nothing of it)
DETECTOR_READ = ("dynamic", "fermata", "trill", "staccato")
MARK_MISSING = {"dynamic": "mark_reading", "hairpin": "mark_reading", "word": "words", "rehearsal": "words", "fermata": "articulation",
                "staccato": "articulation", "trill": "articulation", "clef": "clef", "grace": "grace"}


def mark_loss(ctx: Ctx, it: dict) -> dict:
    k = it["kind"][5:]
    place = (it["page"], it["system"], it["staff"], it["cell"])
    miss = MARK_MISSING.get(k, "mark_reading")
    fam = MARK_FAMILY.get(k)
    st = ctx.geo.step(it["page"]) or 8.0
    sp = 2 * st
    x, xhow = ctx.geo.x(it["page"], it["system"], it["cell"], it.get("t"))
    near = []
    if fam is not None:
        near = [b for b in ctx.rec.boxes.get(it["page"], []) if fam(b) and b.system == it["system"] and b.cell == it["cell"]
                and abs(b.staff - it["staff"]) <= 1 and (x is None or abs(b.cx - x) <= 4.0 * sp)]
        near.sort(key=lambda b: (b.staff != it["staff"], abs(b.cx - x) if x is not None else 0))
    letters = "".join(sorted(b.cls.replace("dynamic", "").lower() for b in near if b.staff == it["staff"])) if k == "dynamic" else None
    ev = dict(match=xhow, boxes=[b.cls for b in near][:6], letters_boxed=letters)
    extra = it["verdict"] == "wrong" and (it.get("truth") in ("none", None, "") or (it.get("sub") or "").startswith("extra"))
    if extra:
        if fam is None:
            return fate(CANNOT, None, "written where he has none; no detector class for a %s" % k, how="written %r" % it.get("got"), missing=[miss], **ev)
        if near:
            b = near[0]
            return fate(KEPT, b.reader, "boxed %s" % b.cls, how="a %s box (%s) written as %r where he has none" % (b.cls, b.reader, it.get("got")),
                        missing=[miss], box=b.subject, **ev)
        return fate(CANNOT, None, "written from no box of its kind", how="written %r; no detector box of its kind there" % it.get("got"),
                    missing=[miss], **ev)
    if it["verdict"] == "wrong":
        reason = "cannot tell why"
        if k == "dynamic" and letters is not None:
            got = re.sub(r"[^a-z]", "", (it.get("got") or "").lower())
            reason = "letters boxed as written" if letters == "".join(sorted(got)) else "letters boxed differ from written" if letters else "no letter box"
        return fate(WRONG, "%s reading" % k, reason, how="his %r written %r" % (it.get("truth"), it.get("got")), missing=[miss], **ev)
    if fam is None:
        return fate(CANNOT, None, "no detector class for a %s" % k, how="unread; its reader's reads are not saved", missing=[miss], **ev)
    if near:
        b = near[0]
        return fate(BOXED_LATER, b.reader, "boxed %s" % b.cls, how="a %s box at its place (%s staff); not written" %
                    (b.cls, "its" if b.staff == it["staff"] else "the neighbouring"), missing=[miss], box=b.subject, **ev)
    if k not in DETECTOR_READ:
        return fate(CANNOT, None, "no detector box of its kind; its own reader's reads are not saved",
                    how="no detector box of its kind in its bar; the %s reader that is not the detector filed nothing saved" % k, missing=[miss], **ev)
    return fate(NEVER, "detector", "no box of its kind", how="no detector box of its kind in its bar", missing=[miss], **ev)


def classify(ctx: Ctx, it: dict) -> dict:
    k, v = it["kind"], it["verdict"]
    if k == "pitch":
        return note_missing(ctx, it) if v == "unread" else note_wrong(ctx, it)
    if k == "value":
        return value_loss(ctx, it)
    if k == "extra":
        return extra_note(ctx, it)
    if k == "rest":
        return rest_loss(ctx, it)
    if k == "tie":
        return arc_loss(ctx, it, "tie")
    if k == "slur":
        return arc_loss(ctx, it, "slur")
    if k == "slash":
        return fate(CANNOT, None, "no tremolo read saved", missing=["slash"])
    if k.startswith("mark:"):
        return mark_loss(ctx, it)
    return fate(CANNOT, None, "kind %s not traced" % k)


# ───────────────────────────── the ledger ─────────────────────────────

def kind_of(it: dict) -> str:
    k = it["kind"]
    if k in ("pitch", "value", "extra"):
        return "note"
    return k[5:] if k.startswith("mark:") else k


def ikey(it: dict) -> list:
    return list(BT._ikey(it))


def ledger_for_read(r: Read, truth=None, pages_taken: Optional[set] = None, log=print) -> Tuple[List[dict], List[dict], dict]:
    """(rows: every item not right, right items, info). Items of pages in `pages_taken` are skipped (another read holds them)."""
    xml = r.xml.read_text()
    res = BT.score_file(xml, r.plate, r.pages, truth=truth)
    pages = [p for p in res["covered"] if not pages_taken or p not in pages_taken]
    info = dict(plate=r.plate, source=r.source, xml=str(r.xml), record=str(r.record) if r.record else None,
                symbols=str(r.symbols) if r.symbols else None, extra=str(r.extra) if r.extra else None, pages=pages,
                not_covered=res["not_covered"])
    items = [i for i in res["items"] if i["page"] in pages]
    if not pages:
        return [], [], info
    traceable = r.record is not None and r.symbols is not None
    rec = Record(r.record if traceable else None, pages)
    sym = Symbols(r.symbols, pages)
    ctx = Ctx(r.plate, rec, sym, Arcs(r.extra, pages), Geo(sym, rec))
    for i in items:
        ctx.items_by_cell.setdefault((i["page"], i["system"], i["staff"], i["cell"]), []).append(i)
        if i["verdict"] == "right":
            ctx.right_by_cell.setdefault((i["page"], i["system"], i["staff"], i["cell"]), []).append(i)
    roots_hang = collections.Counter(tuple(i["root"]) for i in items if i["verdict"] != "right" and i.get("root") and tuple(i["root"]) != BT._ikey(i))
    rows, right = [], []
    for i in items:
        base = dict(plate=r.plate, publisher=PUBLISHER.get(r.plate, r.plate), page=i["page"], system=i["system"], staff=i["staff"],
                    cell=i["cell"], where=i["where"], kind=kind_of(i), bt_kind=i["kind"], sub=i["sub"], t=i.get("t"),
                    his=i.get("truth"), ours=i.get("got"), verdict=i["verdict"], seen=i.get("seen"), flag=i.get("flag"),
                    loss=i.get("loss"), key=ikey(i), source=r.source)
        if i["verdict"] == "right":
            right.append(base)
            continue
        first = not i.get("root") or tuple(i["root"]) == BT._ikey(i)
        base.update(first_loss=first, root=i.get("root"), hangs_on=i.get("hangs_on"))
        if not first:
            base.update(fate(HANGS, None, "hangs on %s %s" % (i["root"][0], i["root"][-1])))
        elif not traceable:
            base.update(fate(NO_RECORD, None, "no record beside the written file", how="the read has a written file and no %s"
                             % ("record" if r.record is None else "symbols file")))
        else:
            base.update(classify(ctx, i))
            base["hanging"] = roots_hang.get(BT._ikey(i), 0)
        rows.append(base)
    log("  %s p%s: %d items, %d not right, %d first losses (%s)" % (r.plate, ",".join(map(str, pages)), len(items), len(rows),
                                                                   sum(1 for x in rows if x["first_loss"]), r.source))
    info["items"] = len(items)
    return rows, right, info


def build(reads: Sequence[Read], truth=None, log=print) -> Dict[str, Any]:
    """Explicit reads first: a page an explicit read holds is never taken from the baseline."""
    rows, right, infos = [], [], []
    taken: Dict[str, set] = collections.defaultdict(set)
    for r in sorted(reads, key=lambda r: r.pages is None):
        rw, rt, info = ledger_for_read(r, truth, taken[r.plate], log)
        taken[r.plate].update(info["pages"])
        rows += rw
        right += rt
        infos.append(info)
    return dict(rows=rows, right=right, reads=infos)


def score_counts(reads_info: Sequence[dict], truth=None) -> Dict[Tuple[str, int, str], Dict[str, int]]:
    """The scorer's own counts per (plate, page, kind), re-scored from each written file: right and not right."""
    out: Dict[Tuple[str, int, str], Dict[str, int]] = collections.defaultdict(lambda: collections.Counter())
    for info in reads_info:
        if not info["pages"]:
            continue
        res = BT.score_file(pathlib.Path(info["xml"]).read_text(), info["plate"], info["pages"], truth=truth)
        for i in res["items"]:
            out[(info["plate"], i["page"], i["kind"])]["right" if i["verdict"] == "right" else "lost"] += 1
    return out


def check_totals(led: Dict[str, Any], counts: Dict[Tuple[str, int, str], Dict[str, int]]) -> List[str]:
    """Proof 1: per (plate, page, kind) the ledger's lost and right equal the scorer's. Returns the mismatches (empty = agree)."""
    mine: Dict[Tuple[str, int, str], collections.Counter] = collections.defaultdict(collections.Counter)
    for x in led["rows"]:
        mine[(x["plate"], x["page"], x["bt_kind"])]["lost"] += 1
    for x in led["right"]:
        mine[(x["plate"], x["page"], x["bt_kind"])]["right"] += 1
    bad = []
    for k in sorted(set(mine) | set(counts), key=str):
        a, b = mine.get(k, {}), counts.get(k, {})
        for f in ("lost", "right"):
            if a.get(f, 0) != b.get(f, 0):
                bad.append("%s p%d %s %s: ledger %d, scorer %d" % (k[0], k[1], k[2], f, a.get(f, 0), b.get(f, 0)))
    return bad


# ───────────────────────────── the summary ─────────────────────────────

def groups(rows: Sequence[dict]) -> List[dict]:
    g: Dict[tuple, dict] = {}
    for x in rows:
        if not x.get("first_loss"):
            continue
        k = (x["kind"], x["stage"], x["reader"], x["reason"])
        e = g.setdefault(k, dict(kind=k[0], stage=k[1], reader=k[2], reason=k[3], lost=collections.Counter(), hidden=0, hangs=0, missing=set()))
        e["lost"][x["publisher"]] += 1
        e["hidden"] += x.get("seen") == "hidden"
        e["hangs"] += x.get("hanging", 0)
        e["missing"].update(x.get("missing") or [])
    out = sorted(g.values(), key=lambda e: (-sum(e["lost"].values()), -e["hangs"], e["kind"]))
    for e in out:
        e["lost"] = dict(e["lost"])
        e["missing"] = sorted(e["missing"])
    return out


def summary(led: Dict[str, Any], totals_bad: Optional[List[str]], top: int = 40) -> str:
    rows = led["rows"]
    firsts = [x for x in rows if x.get("first_loss")]
    pubs = sorted({x["publisher"] for x in led["rows"] + led["right"]})
    L = ["LOSS LEDGER (ROADMAP 2.601): every mark of Sean's bar truth the saved read loses or writes wrong, by the stage WE first lost it",
         ""]
    for info in led["reads"]:
        if info["pages"]:
            L.append("  %s pp %s <- %s%s" % (info["plate"], ",".join(map(str, info["pages"])), info["source"],
                                              "" if info["record"] and info["symbols"] else "  (NO RECORD: stage not traceable)"))
    if totals_bad is not None:
        L.append("")
        L.append("TOTALS against `bar_truth score` (lost + right per kind and page): %s" % (
            "AGREE on every kind and page" if not totals_bad else "DISAGREE: " + "; ".join(totals_bad[:10])))
    L.append("")
    L.append("FIRST LOSSES %d (hidden %d), and %d more items hanging on them; right %d" % (
        len(firsts), sum(1 for x in firsts if x.get("seen") == "hidden"), len(rows) - len(firsts), len(led["right"])))
    L.append("")
    L.append("BY STAGE (first losses; hidden in brackets)")
    st = collections.defaultdict(collections.Counter)
    for x in firsts:
        st[x["stage"]][x["publisher"]] += 1
        st[x["stage"]][x["publisher"] + "_h"] += x.get("seen") == "hidden"
        st[x["stage"]]["hangs"] += x.get("hanging", 0)
    L.append("  %-52s %s  hangs" % ("stage", "  ".join("%-14s" % p for p in pubs)))
    for s in sorted(st, key=lambda s: -sum(st[s][p] for p in pubs)):
        L.append("  %-52s %s  %d" % (s, "  ".join("%-14s" % ("%d (%d)" % (st[s][p], st[s][p + "_h"])) for p in pubs), st[s]["hangs"]))
    by_pipe = collections.Counter()
    for x in firsts:
        by_pipe[STAGE_OF.get(x["stage"], x["stage"])] += 1
    L.append("  pipeline stage: " + ", ".join("%s %d" % kv for kv in by_pipe.most_common()))
    L.append("")
    L.append("GROUPS by (kind, stage, reader, reason), largest first -- lost per publisher, hidden, items hanging on them")
    for i, e in enumerate(groups(rows)[:top], 1):
        L.append("  %2d. %-8s %-44s %-40s %s" % (i, e["kind"], e["stage"], short(e["reader"], 40), short(e["reason"], 70)))
        L.append("      lost %s | hidden %d | hangs %d%s" % (" / ".join("%s %d" % (p, e["lost"].get(p, 0)) for p in pubs), e["hidden"], e["hangs"],
                                                         " | missing: " + ", ".join(e["missing"]) if e["missing"] else ""))
    L.append("")
    L.append("BY KIND, both publishers: right of all (first losses / hanging)")
    kinds = collections.defaultdict(collections.Counter)
    for x in led["right"]:
        kinds[x["kind"]][x["publisher"] + "_r"] += 1
    for x in rows:
        kinds[x["kind"]][x["publisher"] + ("_f" if x.get("first_loss") else "_h")] += 1
    L.append("  %-10s %s" % ("kind", "  ".join("%-28s" % p for p in pubs)))
    for k in sorted(kinds, key=lambda k: -sum(v for kk, v in kinds[k].items() if not kk.endswith("_r"))):
        c = kinds[k]
        L.append("  %-10s %s" % (k, "  ".join("%-28s" % ("%d of %d (%d / %d)" % (c[p + "_r"], c[p + "_r"] + c[p + "_f"] + c[p + "_h"], c[p + "_f"], c[p + "_h"]))
                                              for p in pubs)))
    L.append("")
    L.append("WHAT THE SAVED READ LACKS: rows whose stage or reason the record cannot settle, by the field that would settle them")
    miss = collections.Counter()
    miss_cannot = collections.Counter()
    for x in firsts:
        for m in x.get("missing") or []:
            miss[m] += 1
            miss_cannot[m] += x["stage"] in (CANNOT, BOXED_LATER) or x["reason"].startswith("cannot")
    for m, n in miss.most_common():
        L.append("  %-13s %4d rows (%d of them 'cannot tell' / stage unknown) -- %s" % (m, n, miss_cannot[m], MISSING.get(m, m)))
    nr = sum(1 for x in firsts if x["stage"] == NO_RECORD)
    if nr:
        L.append("  NO RECORD: %d first losses on pages whose read has no record (stage not traceable)" % nr)
    L.append("")
    L.append("Matching is by place: (page, system, staff, cell), then the beat's x from the written notes of the system's bar and the height")
    L.append("from the staff's written notes; a row whose place could not be found says 'cell only' or 'cannot tell'. Labels are the record's")
    L.append("own reader and reason words; nothing here is checked on the print.")
    return "\n".join(L) + "\n"


CSV_COLS = ("plate", "page", "where", "kind", "bt_kind", "sub", "his", "ours", "verdict", "seen", "first_loss", "hanging", "stage", "reader",
            "reason", "margin", "how", "missing", "loss", "root", "evidence", "source")


def write(led: Dict[str, Any], out: pathlib.Path, totals_bad: Optional[List[str]]) -> str:
    out.mkdir(parents=True, exist_ok=True)
    text = summary(led, totals_bad)
    (out / "summary.txt").write_text(text)
    (out / "ledger.json").write_text(json.dumps(dict(reads=led["reads"], totals=totals_bad, lost=led["rows"], groups=groups(led["rows"]),
                                                    right_counts=collections.Counter("%s %s" % (x["plate"], x["kind"]) for x in led["right"])),
                                               default=str))
    with open(out / "ledger.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(CSV_COLS)
        for x in led["rows"]:
            w.writerow([short(x.get(c), 300) if isinstance(x.get(c), (list, dict)) else x.get(c) for c in CSV_COLS])
    return text


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--baseline", default="latest", help="a saved baseline commit (prefix), 'latest', or 'none'")
    ap.add_argument("--read", action="append", default=[], help="PLATE:PAGE[,PAGE]:FILE.musicxml[:MINI-RECORD.json]")
    ap.add_argument("--plate", action="append", help="only these plates")
    ap.add_argument("--out", help="output directory (default out/loss-ledger/<baseline>)")
    ap.add_argument("--top", type=int, default=40)
    a = ap.parse_args(argv)
    reads = [parse_read(s) for s in a.read]
    bd = resolve_baseline(a.baseline)
    if bd is not None:
        reads += baseline_reads(bd)
    if a.plate:
        reads = [r for r in reads if r.plate in a.plate]
    if not reads:
        print("nothing to read")
        return 2
    for r in reads:
        print("read %s: file %s | record %s | symbols %s | arcs %s" % (r.plate, r.xml, r.record or "NONE", r.symbols or "NONE", r.extra or "NONE"))
    led = build(reads)
    bad = check_totals(led, score_counts(led["reads"]))
    out = pathlib.Path(a.out) if a.out else ROOT / "out" / "loss-ledger" / (bd.name[:9] if bd else "reads")
    print(write(led, out, bad))
    print("wrote %s/{ledger.json,ledger.csv,summary.txt}" % out)
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
