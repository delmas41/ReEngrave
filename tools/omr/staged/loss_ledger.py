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
notes of the same staff (their box centres against their written pitch). Never by box id alone. ROADMAP 2.618: his bar is the bar of
ours standing in his bar's box (`bar_truth.build_pairing`); on a system our read cut otherwise, the record and symbols are read in his
bars (`_HIS_CELL`), and a bar of ours holding two of his, or his bar written as two of ours, is ONE first loss: the barline. A box only says where to look; where
the place cannot be found the row says so ("cell only").

THE STAGE OF A FIRST LOSS (the vocabulary of `STAGES`): never boxed at GATHER / boxed as another kind / a candidate refused or left open
at ADJUDICATE (reader, reason word, signed margin where the record keeps one) / decided and changed by a rule at EVALUATE or INFER /
decided and not written at EXPORT (the `unprinted` copy, the red-bar reason) / written at another beat or place. Every stage claim
comes from the record's own fields; where the saved read cannot say, the stage is "cannot tell from the saved record" and the row names
the missing field (`missing`) -- a fallback never converts "cannot tell" into an answer (CLAUDE.md rule 8). A page with a written file
and no record is "not traceable: no record", never a guess.

    python3 -m tools.omr.staged.loss_ledger                                   # the newest saved baseline, every truth page it holds
    python3 -m tools.omr.staged.loss_ledger --baseline e05e3d7a6 --out DIR
    python3 -m tools.omr.staged.loss_ledger --read litolff-fullsize:2:FILE.musicxml[:MINI-RECORD.json] --read brahms:1:FILE.musicxml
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
import os
import pathlib
import re
import statistics
import sys
import time
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import bar_truth as BT

#: An instrument, not a consumer: it names detail keys of the saved read to REPORT them, never to decide (wiring.py: a derived check
#: naming a key does not close its gap).
DERIVED_CHECK = True

ROOT = pathlib.Path(__file__).resolve().parents[3]
BASELINES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/sample-baselines")
PUBLISHER = {"litolff": "Litolff", "brahms": "Breitkopf", "litolff-fullsize": "Litolff (full size)"}
#: ROADMAP 2.689: a saved baseline's plate folder -> the bar-truth plate of the scan it was read on (its manifest's `edition`; a manifest
#: from before 2.689 has none, and its `litolff` folder holds a POCKET reading, which is not scored)
TRUTH_PLATE_OF_EDITION = {"imslp575951": "litolff-fullsize", "imslp317803": "brahms"}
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
#: ROADMAP 2.618: a bar of ours that holds two of his (a barline missed), his bar written as two of ours (a barline invented), or his bar with
#: no bar of ours standing in its box -- found by place (`bar_truth.build_pairing`); every lost item of such a bar hangs on ONE first loss.
BAR_MISSED = "GATHER: barline missed"
BAR_INVENTED = "GATHER: barline invented"
BAR_UNPLACED = "cannot tell: no bar of ours stands in his bar"
STAGES = (NEVER, OTHER_KIND, UNDER, REFUSED, OPEN, OTHER_STAFF, WRONG, KEPT, ARC_OPEN, ARC_OTHER, EVAL, INFER, NOT_WRITTEN, COPY,
          ELSEWHERE, BOXED_LATER, CANNOT, NO_RECORD, BAR_MISSED, BAR_INVENTED, BAR_UNPLACED)
#: stage -> the pipeline stage it names (for the one-line split)
STAGE_OF = {NEVER: "GATHER", OTHER_KIND: "GATHER", UNDER: "GATHER", REFUSED: "ADJUDICATE", OPEN: "ADJUDICATE", OTHER_STAFF: "ADJUDICATE",
            WRONG: "ADJUDICATE", KEPT: "ADJUDICATE", ARC_OPEN: "ADJUDICATE", ARC_OTHER: "ADJUDICATE", EVAL: "EVALUATE", INFER: "INFER",
            NOT_WRITTEN: "EXPORT", COPY: "EXPORT", ELSEWHERE: "EXPORT", BOXED_LATER: "after GATHER", CANNOT: "cannot tell",
            NO_RECORD: "no record", BAR_MISSED: "GATHER", BAR_INVENTED: "GATHER", BAR_UNPLACED: "cannot tell"}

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
    "tremolo_binding": "the binder's tremolo_binding verdict (which stem a slash was bound to, or why not) with its per-stem list",
    "tremolo_claim": "the page tremolo claims (claimed_area, owner tremolo) with their place, for a slash stem that binds no head",
    "wedge_anchor": "the wedge_anchor verdicts / abstentions (where a read hairpin was bound, or why not)",
    "refused_reading": "the string a text reader read and the lexicon gate refused (2.588 keeps it; OFF)",
    "direction_word": "the text reader's observation or abstention at the place (none filed there)",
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


#: ROADMAP 2.618: on a system our read cut otherwise than the print, (page, system, our cell) -> his cell, so the record and the symbols
#: are read in HIS bars (the bar of ours that stands in his box), as the scorer pairs them. Set for one read by `ledger_for_read` only.
_HIS_CELL: Dict[Tuple[int, int, int], int] = {}


def his_cell_map(our_to_his: Dict[str, List[int]]) -> Dict[Tuple[int, int, int], int]:
    """`bar_truth.score_file`'s `our_to_his` ("page/system/our cell" -> his cells) -> (page, system, our cell) -> his cell: a bar of ours
    that holds two of his reads in the first; a bar of ours that stands in none of his is kept apart (1000 + its cell), never on his."""
    out: Dict[Tuple[int, int, int], int] = {}
    for k, hs in (our_to_his or {}).items():
        pg, sy, ce = (int(x) for x in k.split("/"))
        out[(pg, sy, ce)] = hs[0] if hs else 1000 + ce
    return out


def _his(pl: Optional[Tuple[int, int, int, int]]) -> Optional[Tuple[int, int, int, int]]:
    if pl is None or not _HIS_CELL:
        return pl
    pg, sy, st, ce = pl
    return (pg, sy, st, _HIS_CELL.get((pg, sy, ce), ce))


def place_of(subject: Optional[str]) -> Optional[Tuple[int, int, int, int]]:
    m = _SUBJ.match(subject or "") or _CELLSUBJ.match(subject or "")
    return _his(tuple(int(x) for x in m.groups()[:4])) if m else None


def subject_page(subject: Optional[str]) -> Optional[int]:
    p = (subject or "").split("/")
    return int(p[1]) if len(p) >= 2 and p[1].lstrip("-").isdigit() else None


def has_key(path: Optional[pathlib.Path], key: str) -> bool:
    """Whether the JSON file holds a `"key":` anywhere (a saved read made before ROADMAP 2.601 r2 has no `lean_reads`)."""
    if path is None or not path.exists() or path.stat().st_size == 0:
        return False
    import mmap
    with open(path, "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        return re.compile(b'"' + key.encode() + b'"\\s*:').search(m) is not None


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


COMPANION = "companion"


def baseline_reads(d: pathlib.Path) -> List[Read]:
    """The baseline's reading of each plate, and (first, so its pages are its own) the companion read of the truth pages outside the
    frozen sample saved beside it (`<plate>/companion/`, made by `loss_ledger companion`), when present."""
    from . import lane_report as L
    out = []
    for pd in sorted(p for p in d.iterdir() if p.is_dir()):
        man_p = pd / "manifest.json"
        man = json.loads(man_p.read_text()) if man_p.exists() else {"plate": pd.name}
        ed = L.baseline_edition(dict(man, plate=man.get("plate") or pd.name))
        if ed == L.POCKET_LITOLFF:
            print("NOT READ: baseline %s/%s was %s" % (d.name[:9], pd.name, L.POCKET_REFUSAL))
            continue
        plate = TRUTH_PLATE_OF_EDITION.get(ed or "", pd.name)
        cd = pd / COMPANION
        cx = sorted(cd.glob("*.off.musicxml")) if cd.is_dir() else []
        if cx and (cd / "manifest.json").exists():
            pages = [int(x) for x in json.loads((cd / "manifest.json").read_text()).get("pages") or ()]
            out.append(complete(Read(plate=plate, pages=pages, xml=cx[0], source="companion %s/%s pp %s"
                                     % (d.name[:9], cx[0].name, ",".join(map(str, pages))))))
        xs = sorted(pd.glob("*.off.musicxml")) or sorted(pd.glob("*.musicxml"))
        if not xs:
            continue
        out.append(complete(Read(plate=plate, pages=None, xml=xs[0], source="baseline %s/%s" % (d.name[:9], xs[0].name))))
    return out


def make_companion(spec: str, root: Optional[pathlib.Path] = None, like: Optional[str] = None, workers: int = 1) -> List[pathlib.Path]:
    """`loss_ledger companion --pages litolff:2,brahms:1` (lane_report plate names; `litolff` is the full-size scan since ROADMAP 2.689): read those pages (each plate's context page loaded, never counted) the way
    `lane_report --make-baseline` reads the frozen sample -- one page gather, the arm worker with every flag at its default, the same
    night tag and cell map as the saved baseline of this commit -- and save the arm's files under
    `<baseline root>/<HEAD>/<plate>/companion/` with a manifest. Like `--make-baseline` it refuses a dirty `tools/omr` or a HEAD not on
    main, and it refuses where no baseline of HEAD is saved. `root` (a scratch directory) lifts the main rule and the sample-page rule, and
    `like` names the saved baseline whose tag and cell map it copies: a proof, not a companion."""
    from . import lane_report as L
    want: Dict[str, List[int]] = collections.defaultdict(list)
    for part in spec.split(","):
        pl, pg = part.split(":")
        want[pl.strip()].append(int(pg))
    head = L.git_out(["rev-parse", "HEAD"])
    if root is None:
        if L._git(["status", "--porcelain", "--", "tools/omr"]).stdout.strip():
            raise SystemExit("companion: tools/omr has uncommitted changes; read it on the clean main commit its baseline was made on")
        if not head or L._git(["merge-base", "--is-ancestor", head, L.BASELINE_MAIN_REF]).returncode != 0:
            raise SystemExit("companion: HEAD %s is not on %s" % ((head or "?")[:9], L.BASELINE_MAIN_REF))
    base_root = L.BASELINE_ROOT
    if like and root is None:
        raise SystemExit("companion: --like is for a proof under --root only; a companion is read on its baseline's own commit")
    like_dir = resolve_baseline(like, base_root) if like else base_root / head
    sample = L.load_sample()
    saved = []
    for plate, pages in sorted(want.items()):
        bman = like_dir / plate / "manifest.json"
        if not bman.exists():
            raise SystemExit("companion: no baseline of %s saved at %s (make it first: lane_report --make-baseline)" % (plate, bman.parent))
        man = json.loads(bman.read_text())
        if root is None and set(pages) & set(man.get("pages") or ()):
            raise SystemExit("companion: pages %s of %s are in the baseline already" % (sorted(set(pages) & set(man["pages"])), plate))
        L.CELL_MAP = L.CELL_MAP_ROOT if man.get("cell_map") == "master" else (pathlib.Path(man["cell_map"]) if man.get("cell_map") else None)
        ctx = list(sample["plates"][plate].get("context_pages") or ())
        one = {"plates": {plate: {"pages": sorted(pages), "context_pages": ctx}}}
        dest = (root or base_root) / head / plate / COMPANION
        work = dest.parent / (COMPANION + "-work")
        L.read_arms([], [plate], "gather", work, man["tag"], workers, one, arms=("off",))
        if L.cell_map_version(plate) != man.get("cell_map_version"):
            raise SystemExit("companion: cell map %s differs from the baseline's %s" % (L.cell_map_version(plate), man.get("cell_map_version")))
        dest.mkdir(parents=True, exist_ok=True)
        import shutil
        files = {}
        for ext in L.BASELINE_FILES + L.BASELINE_OPTIONAL:
            src = work / ("%s.off.%s" % (plate, ext))
            if src.exists():
                shutil.copyfile(src, dest / src.name)
                files[src.name] = L._sha(dest / src.name)
        cman = dict(main_commit=head, plate=plate, pages=sorted(pages), loaded_pages=sorted(set(pages) | set(ctx)), tag=man["tag"],
                    cell_map=man.get("cell_map"), cell_map_version=man.get("cell_map_version"), env=L.omr_env(dict(os.environ)),
                    companion_of=str(bman.parent), on_main=root is None, files=files, date=time.strftime("%Y-%m-%d %H:%M:%S"))
        (dest / "manifest.json").write_text(json.dumps(cman, indent=1) + "\n")
        shutil.rmtree(work, ignore_errors=True)
        print("companion saved: %s" % dest)
        saved.append(dest)
    return saved


def parse_read(spec: str) -> Read:
    """PLATE:PAGE[,PAGE]:FILE[:RECORD]"""
    parts = spec.split(":")
    if len(parts) < 3:
        raise SystemExit("--read wants PLATE:PAGE:FILE[:RECORD], got %r" % spec)
    plate, pages, f = parts[0], [int(x) for x in parts[1].split(",")], pathlib.Path(parts[2])
    if BT.refuse_dropped(plate):        # ROADMAP 2.689
        raise SystemExit("REFUSED: %s" % BT.refuse_dropped(plate))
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
        self.lean = False
        self.LO: Dict[Tuple[str, str], List[dict]] = collections.defaultdict(list)       # observations / abstentions by (subject, quantity)
        self.lean_rows: Dict[Tuple[int, str], List[dict]] = collections.defaultdict(list)  # every lean row by (page, quantity)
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
        # ROADMAP 2.601 r2: the lean reads a newer saved read keeps (lane_report.lean_reads); an older read has none -> `self.lean` False
        self.lean = has_key(path, "lean_reads")
        if not self.lean:
            return
        for v in iter_array(path, "lean_reads"):
            s = v.get("subject") or ""
            pg = subject_page(s)
            if pg is None or pg not in keep:
                continue
            self.lean_rows[(pg, v.get("quantity"))].append(v)
            if v.get("row") == "verdict":
                det = v.get("detail") if isinstance(v.get("detail"), dict) else {}
                val = v.get("value")
                self.V[(s, v["quantity"])].append(dict(
                    id=v.get("id"), outcome=v.get("outcome"), value=val if not isinstance(val, (dict, list)) else short(val, 80),
                    raw=val, beats=None, decider=v.get("decider"), reason=v.get("reason"), margin=v.get("margin"),
                    supersedes=v.get("supersedes"), owner=det.get("owner"), twin=det.get("twin"), detail=det))
            else:
                self.LO[(s, v["quantity"])].append(v)

    def lean_in(self, place: Tuple[int, int, int, int], quantity: str, staff_any: bool = False) -> List[dict]:
        """The lean rows of `quantity` whose subject lies in the bar `place` (page, system, staff, cell)."""
        out = []
        for v in self.lean_rows.get((place[0], quantity), ()):
            pl = place_of(v.get("subject"))
            if pl and pl[1] == place[1] and pl[3] == place[3] and (staff_any or pl[2] == place[2]):
                out.append(v)
        return out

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
        self.export_fates: Dict[str, dict] = {}         # ROADMAP 2.738 (d): EXPORT's own word for each box it held
        self.export_words_saved = False
        if path is None:
            return
        d = json.loads(path.read_text())
        self.export_words_saved = isinstance(d.get("export_fates"), dict)
        self.export_fates = d.get("export_fates") or {}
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
                if None not in k:
                    k = _his(k)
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
    slid_cache: Dict[Tuple[int, int, int, int], Optional[str]] = field(default_factory=dict)
    stacc_cache: Dict[Tuple[int, int, int, int], Dict[str, Optional[float]]] = field(default_factory=dict)
    carry: Dict[Tuple[str, str], int] = field(default_factory=dict)
    unslid: set = field(default_factory=set)            # staff-bars where a "written at another beat" label was refused: the bar did not slide
    slid_hung: Dict[Tuple[int, int, int, int], bool] = field(default_factory=dict)   # staff-bars whose later rows hang on the first wrong thing -> is it our extra


def fate(stage: str, reader: Optional[str] = None, reason: Optional[str] = None, margin: Any = None, how: str = "",
         missing: Sequence[str] = (), **evidence: Any) -> dict:
    return dict(stage=stage, reader=reader or "-", reason=reason or "-", margin=margin, how=how, missing=list(missing),
                evidence={k: v for k, v in evidence.items() if v not in (None, [], {}, "")})


def need(ctx: Ctx, *fields: str) -> List[str]:
    """The missing-field names to report: none when the read keeps its lean reads (ROADMAP 2.601 r2), else `fields`."""
    return [] if ctx.rec.lean else list(fields)


def lean_det(v: Optional[dict]) -> dict:
    return (v or {}).get("detail") if isinstance((v or {}).get("detail"), dict) else {}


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


#: ROADMAP 2.738 (d): what the ledger says where the read was saved without EXPORT's own words (before 2026-12-29), or with none for this box
NO_EXPORT_WORDS = "EXPORT's own reason was not saved with this read"
NO_REASON = "no reason filed"


def export_reason(ctx: Ctx, sub: str, red: Optional[str]) -> str:
    """ROADMAP 2.738 (d). Why EXPORT did not write a box whose value was decided, in EXPORT's own word for THAT box (`_place_notes`' hold counter, one
    word per box, saved by `lane_report.run_arm` as `export_fates`), else its bar's red reason. `no reason filed` is said only where the words
    were saved and hold none for it: a read without them says so. The slip this ends came twice (2.580, Probe EC): the ledger read the bar's
    reason and never the note's, so 84 held notes showed as unexplained."""
    row = ctx.sym.export_fates.get(sub)
    if row:
        return "EXPORT held it: %s" % row["why"]
    if red:
        return "the bar's red reason: %s" % red
    return NO_REASON if ctx.sym.export_words_saved else NO_EXPORT_WORDS


def export_shown(ctx: Ctx, sub: str) -> dict:
    """What the file shows for a box EXPORT held (`shown`: the bar its red word stands in, or `nothing`); empty where no words were saved."""
    row = ctx.sym.export_fates.get(sub)
    return {"shown": row.get("shown") or "nothing"} if row else {}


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
        return fate(NOT_WRITTEN, "export", export_reason(ctx, s, r), how="decided (%s, %s beats) and not written; bar: %s"
                    % (du["reason"], du.get("beats"), r or "no red reason filed"), **ev, **export_shown(ctx, s))
    if nn is None and du is None:
        if ctx.rec.lean:
            npos = ctx.rec.standing(s, "notehead_position")
            if npos and npos["outcome"] != "decided":
                return fate(OPEN, npos["decider"], npos["reason"], npos["margin"], how="boxed %s, its place on the staff left open: %s"
                            % (b.cls, npos["reason"]), **ev)
            pv = ctx.rec.standing(s, "pitch")
            if pv and pv["outcome"] == "decided":
                return fate(BOXED_LATER, pv["decider"], "placed (%s), then lost" % pv["reason"], how="boxed %s, placed %s (%s); no notehead or "
                            "duration verdict for it" % (b.cls, pv["value"], pv["reason"]), **ev)
        return fate(CANNOT, None, "no verdict saved for its box", how="boxed %s; no notehead or duration verdict saved" % b.cls,
                    missing=need(ctx, "pitch"), **ev)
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


TYPE_BEATS = {"whole": 4.0, "half": 2.0, "quarter": 1.0, "eighth": 0.5, "16th": 0.25, "32nd": 0.125, "64th": 0.0625}


def host_beats(h: dict) -> Optional[float]:
    """A written note's or rest's length in quarter beats from its type and dots (None where the type says nothing, e.g. a bar rest)."""
    q = TYPE_BEATS.get(h.get("type") or "")
    if q is None:
        return None
    n = len((h.get("sub") or {}).get("dot") or [])
    return q * (2 - 0.5 ** n)


def bar_slid(ctx: Ctx, place: Tuple[int, int, int, int]) -> Optional[str]:
    """ROADMAP 2.601 r3 (Probe D). Did the written bar's time slide against his? None = it did not: every note and rest we wrote stands at a
    beat where he has the same kind of mark, with his length (a beat of his with nothing written is a lost mark, a hole, not a slide). Else
    the words for the first (in time) written mark that is not his: at a beat where he has none, a note where he has a rest (or the other
    way), or another length. Lengths come from the written type and dots; a tuplet (his length not a multiple of a thirty-second) or a bar
    rest is compared by its beat alone."""
    if place in ctx.slid_cache:
        return ctx.slid_cache[place]
    his: Dict[float, set] = collections.defaultdict(set)
    kinds: Dict[float, set] = collections.defaultdict(set)
    for j in ctx.items_by_cell.get(place, []):
        if j["kind"] in ("pitch", "rest") and j.get("t") is not None:
            t = round(j["t"], 3)
            his[t].add(None if j.get("q") is None else round(j["q"], 3))
            kinds[t].add("note" if j["kind"] == "pitch" else "rest")
    problems = []
    for h in ctx.sym.by_cell.get(place, []):
        if h.get("kind") not in ("note", "rest") or h["on"] is None:
            continue
        t = round(h["on"], 3)
        if t not in his:
            problems.append((t, "a %s written at beat %g, where he has none" % (h["kind"], t)))
            continue
        if h["kind"] not in kinds[t]:
            problems.append((t, "a %s written at beat %g, where he has a %s" % (h["kind"], t, "/".join(sorted(kinds[t])))))
            continue
        qs, q = his[t], host_beats(h)
        if q is not None and None not in qs and all(abs(v * 8 - round(v * 8)) < 1e-6 for v in qs) and round(q, 3) not in qs:
            problems.append((t, "a %s written at beat %g with length %g, his is %s" % (h["kind"], t, q, "/".join("%g" % v for v in sorted(qs)))))
    out = min(problems)[1] if problems else None
    ctx.slid_cache[place] = out
    return out


def note_missing(ctx: Ctx, it: dict) -> dict:
    place = (it["page"], it["system"], it["staff"], it["cell"])
    t, pitch = it.get("t"), it.get("truth")
    # written at another beat of its own bar (its pitch, not taken by one of his right notes)
    used = {(round(r.get("t") or -1, 3), r.get("truth")) for r in ctx.right_by_cell.get(place, []) if r["kind"] == "pitch"}
    other = [h for h in hosts_at(ctx, place, None, "note", pitch) if (round(h["on"] or -1, 3), pitch) not in used and h["on"] is not None
             and t is not None and abs(h["on"] - t) > 1e-3]
    slid = bar_slid(ctx, place)
    if other and slid is None:      # the bar's written beats and lengths are his: the note is not at another beat; the other rules read it
        other = []
        ctx.unslid.add(place)
    if other:
        h = other[0]
        return fate(ELSEWHERE, "export", "its pitch written at another beat", how="its pitch is written at beat %g of the bar" % h["on"],
                    box=h["rg"], match="written note of its pitch")
    st = ctx.geo.step(it["page"])
    x, xhow = ctx.geo.x(it["page"], it["system"], it["cell"], t)
    y = ctx.geo.y(it["page"], it["system"], it["staff"], pitch)
    if st is None:
        return fate(CANNOT, None, "no written note gives the page's step size", missing=need(ctx, "pitch"), match="none")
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
    if slid is None:                # a head written at another beat of a bar that did not slide is another note's head
        kept_ = [b for b in written if t is None or ctx.sym.by_rg[b.subject]["on"] is None or abs(ctx.sym.by_rg[b.subject]["on"] - t) <= 1e-3]
        if len(kept_) != len(written):
            ctx.unslid.add(place)
        written = kept_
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
                    missing=need(ctx, "pitch"), match=match)
    # a written note's box covering its place
    if x is not None and y is not None:
        for h in ctx.sym.by_cell.get(place, []):
            bx = h.get("box")
            if slid is None and h["on"] is not None and t is not None and abs(h["on"] - t) > 1e-3:
                continue            # a bar that did not slide: a note of another beat does not stand at his beat's place
            if h.get("kind") == "note" and bx and bx[0] - 0.2 * sp <= x <= bx[2] + 0.2 * sp and bx[1] - 0.6 * st <= y <= bx[3] + 0.6 * st:
                return fate(UNDER, "detector", "inside another written note's box",
                            how="no box of its own; its place lies inside the written %s's box" % h.get("spelled"), box=h["rg"], match=match)
    others = [b for b in boxes_near(ctx, it["page"], x, y, 1.0 * sp, 1.2 * st, None if (x is not None and y is not None) else cellkey,
                                    lambda b: not is_head(b) and b.cls not in STRUCTURAL)]
    if others:
        b = others[0]
        return fate(OTHER_KIND, b.reader, "boxed as %s" % b.cls, how="the box at its place is a %s" % b.cls, box=b.subject, match=match)
    ink = [o for o in ctx.rec.LO.get(("cell/%d/%d/%d/%d" % place, "ink"), ())]
    return fate(NEVER, "detector", "no box at its place", how="no box of any kind at its place", missing=need(ctx, "ink_reads"), match=match,
                cell_ink=lean_det(ink[0]).get("ink_explained_by_union") if ink else None)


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
        return fate(CANNOT, None, "written as a rest, no box saved", missing=need(ctx, "ink_reads"), **ev)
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
        if ctx.rec.lean:
            return accidental_fate(ctx, it, h, b, place, ev)
        # the sign's own read (page_accidental_ink) and its binding (accidental_owner) are not saved: a detector sign box beside the head
        # says a sign was boxed at GATHER and lost after; no box says nothing about the ink reader -> cannot tell
        stage = BOXED_LATER if sign and sign.startswith("a sign box beside the head, within a step") else CANNOT
        return fate(stage, "accidental to note", sign or "head box not found",
                    how="written %s for his %s (the accidental only)" % (it.get("got"), it.get("truth")), missing=["accidental"], **ev)
    # the note written at this beat is HIS note of another beat of the bar, itself not written right there: the bar's time slid
    slid = [j for j in ctx.items_by_cell.get(place, []) if j["kind"] == "pitch" and j is not it and j.get("truth") == it.get("got")
            and j["verdict"] != "right" and j.get("t") is not None and t is not None and abs(j["t"] - t) > 1e-3]
    if slid and bar_slid(ctx, place) is None:       # ROADMAP 2.601 r3: the bar's written beats and lengths are his: its time did not slide
        slid = []
        ctx.unslid.add(place)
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
    if ctx.rec.lean:
        pv, npos = ctx.rec.standing(h["rg"], "pitch"), ctx.rec.standing(h["rg"], "notehead_position")
        nsp = ctx.rec.LO.get((h["rg"], "notehead_staff_position"))
        ev["placed_by"] = "%s / %s" % (pv["decider"], pv["reason"]) if pv else None
        ev["ledger_read"] = "%s / %s" % (npos["outcome"], npos["reason"]) if npos else None
        ev["staff_position"] = nsp[0].get("value") if nsp else None
    placer = ("%s (%s)" % (ev["placed_by"], "ledger " + ev["ledger_read"] if ev.get("ledger_read") else "no ledger read")
              if ev.get("placed_by") else "head placement")
    if at_his:
        hf = head_fate(ctx, at_his[0], place)
        return fate(WRONG, placer, "%s; the box at his height: %s" % (words, hf["stage"].split(": ")[-1]),
                    how="written %s for his %s; a head box at his height was %s (%s)" % (it.get("got"), it.get("truth"), hf["stage"], hf["reason"]),
                    missing=need(ctx, "pitch"), his_box=at_his[0].subject, his_box_fate="%s / %s" % (hf["stage"], hf["reason"]), **ev)
    return fate(WRONG, placer, "%s; no other box at his height" % words,
                how="written %s for his %s" % (it.get("got"), it.get("truth")), missing=need(ctx, "pitch"), **ev)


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
        return fate(CANNOT, None, "written from no saved box", missing=need(ctx, "ink_reads"), box=h["rg"])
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
            if hh["on"] is not None and t is not None and abs(hh["on"] - t) > 1e-3 and bar_slid(ctx, place) is None:
                ctx.unslid.add(place)
            if hh["on"] is not None and t is not None and abs(hh["on"] - t) > 1e-3 and bar_slid(ctx, place) is not None:
                return fate(ELSEWHERE, "export", "its rest box written at another beat", how="its rest box is written at beat %g" % hh["on"], box=s, **ev)
            continue
        if s in ctx.sym.unprinted:
            return fate(COPY, "export", "print-object=no copy", how="its rest box is written as a not-printed copy (voice %s)"
                        % ctx.sym.unprinted[s].get("voice"), box=s, **ev)
        du = ctx.rec.standing(s, "duration")
        if du and du["outcome"] in ("narrowed", "abstained"):
            return fate(OPEN, du["decider"], du["reason"], du["margin"], how="rest box %s, length left open: %s" % (b.cls, du["reason"]), box=s, **ev)
        if du and du["outcome"] == "decided":
            return fate(NOT_WRITTEN, "export", export_reason(ctx, s, red),
                        how="rest box %s decided (%s) and not written" % (b.cls, du["reason"]), box=s, **ev, **export_shown(ctx, s))
        refusals = [r.split(":", 1)[1] for r in ctx.sym.red.get(place, []) if "rest_box_refused" in r]
        if refusals:
            return fate(REFUSED, "rest_is_not_a_rest (named by the exporter's red-bar reason)", refusals[0].split(":", 1)[-1],
                        how="rest box %s refused; the bar's red reason names it" % b.cls, box=s, **ev)
        rn = ctx.rec.standing(s, "rest_is_not_a_rest") if ctx.rec.lean else None
        if rn and rn["outcome"] == "decided" and rn["value"] in (True, "True"):
            return fate(REFUSED, rn["decider"], rn["reason"], rn["margin"], how="rest box %s refused: %s" % (b.cls, rn["reason"]), box=s, **ev)
        if rn and rn["outcome"] != "decided":
            return fate(OPEN, rn["decider"], rn["reason"], rn["margin"], how="rest box %s, 'is it a rest' left open: %s" % (b.cls, rn["reason"]),
                        box=s, **ev)
        if rn:
            return fate(BOXED_LATER, rn["decider"], "kept as a rest, no length verdict", how="rest box %s kept as a rest (%s); no duration "
                        "verdict" % (b.cls, rn["reason"]), box=s, **ev)
        return fate(CANNOT, None, "rest box with no verdict saved", how="rest box %s, no duration verdict; its refusal is not saved" % b.cls,
                    missing=need(ctx, "rest_refusal"), box=s, **ev)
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
        if v["outcome"] == "decided" and ctx.rec.lean:
            at = unboxed_rest_at(ctx, place, x, sp)
            if at is not None:
                return fate(NOT_WRITTEN, v["decider"], "unboxed ink read as a rest at its place, not written",
                            how="unboxed ink decided %s (%s) %s; not written" % (v["value"], v["reason"], at), match_by="its ink's place", **ev)
        if v["outcome"] == "decided":
            return fate(CANNOT, v["decider"], "unboxed ink read as a rest in this bar, not written",
                        how="unboxed ink decided %s (%s) in this bar; no position saved to tie it to this beat" % (v["value"], v["reason"]),
                        missing=need(ctx, "ink_reads"), match_by="bar only", **ev)
        return fate(OPEN, v["decider"], v["reason"], v["margin"], how="unboxed ink in this bar left open: %s (bar only; no position saved)" % v["reason"],
                    match_by="bar only", **ev)
    if ctx.rec.lean:
        srch = ctx.rec.LO.get(("cell/%d/%d/%d/%d" % place, "empty_bar_rest_search"))
        if srch and srch[0].get("value") in (True, "True"):
            return fate(BOXED_LATER, srch[0].get("reader"), "the empty-bar search found rest ink, then lost",
                        how="no rest box; the empty-bar search found rest ink (%s); not written" % lean_det(srch[0]).get("witness"), **ev)
        if srch:
            return fate(NEVER, srch[0].get("reader"), "no rest box; the empty-bar search found none", how="no rest box in its bar; "
                        "the empty-bar search ran and found no rest ink", **ev)
    return fate(NEVER, "detector", "no rest box at its place", how="no rest box in its bar near its beat; no unboxed ink judged",
                missing=need(ctx, "ink_reads"), **ev)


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
        seen = page_arc_at(ctx, hs) if ctx.rec.lean else None
        if seen:
            return fate(ARC_OPEN, seen[0], seen[1], how="detector arc box %s and %s; no binding run from this note" % (b.cls, seen[2]),
                        box=b.subject, **ev)
        return fate(CANNOT, ak["decider"] if ak else None, "arc box with no page run" + ("; no page arc read at this note" if ctx.rec.lean else ""),
                    how="detector arc box %s (%s), no page-arc run from this note" % (b.cls, (ak or {}).get("value")),
                    missing=need(ctx, "arc_trace"), box=b.subject, **ev)
    seen = page_arc_at(ctx, hs) if ctx.rec.lean else None
    if seen:
        return fate(ARC_OPEN, seen[0], seen[1], how="%s; no binding run from this note" % seen[2], **ev)
    return fate(NEVER, "page arc reader", "no arc run or box from this note", how="no page-arc run and no detector arc box from this note",
                missing=need(ctx, "arc_trace"), **ev)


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
    if ctx.rec.lean and not (extra and near):
        f = mark_reads(ctx, k, it, place, near, x, sp, ev)
        if f is not None:
            return f
        miss = None
    if extra:
        if fam is None:
            return fate(CANNOT, None, "written where he has none; no detector class for a %s" % k, how="written %r" % it.get("got"), missing=[miss] if miss else [], **ev)
        if near:
            b = near[0]
            return fate(KEPT, b.reader, "boxed %s" % b.cls, how="a %s box (%s) written as %r where he has none" % (b.cls, b.reader, it.get("got")),
                        missing=[miss] if miss else [], box=b.subject, **ev)
        return fate(CANNOT, None, "written from no box of its kind", how="written %r; no detector box of its kind there" % it.get("got"),
                    missing=[miss] if miss else [], **ev)
    if it["verdict"] == "wrong":
        reason = "cannot tell why"
        if k == "dynamic" and letters is not None:
            got = re.sub(r"[^a-z]", "", (it.get("got") or "").lower())
            reason = "letters boxed as written" if letters == "".join(sorted(got)) else "letters boxed differ from written" if letters else "no letter box"
        return fate(WRONG, "%s reading" % k, reason, how="his %r written %r" % (it.get("truth"), it.get("got")), missing=[miss] if miss else [], **ev)
    if fam is None:
        return fate(CANNOT, None, "no detector class for a %s" % k, how="unread; its reader's reads are not saved", missing=[miss] if miss else [], **ev)
    if near:
        b = near[0]
        return fate(BOXED_LATER, b.reader, "boxed %s" % b.cls, how="a %s box at its place (%s staff); not written" %
                    (b.cls, "its" if b.staff == it["staff"] else "the neighbouring"), missing=[miss] if miss else [], box=b.subject, **ev)
    if k not in DETECTOR_READ:
        return fate(CANNOT, None, "no detector box of its kind; its own reader's reads are not saved",
                    how="no detector box of its kind in its bar; the %s reader that is not the detector filed nothing saved" % k, missing=[miss] if miss else [], **ev)
    return fate(NEVER, "detector", "no box of its kind", how="no detector box of its kind in its bar", missing=[miss] if miss else [], **ev)


# ───────────────────────────── the lean reads (ROADMAP 2.601 r2) ─────────────────────────────

def accidental_fate(ctx: Ctx, it: dict, h: dict, b: Optional[Box], place: Tuple[int, int, int, int], ev: dict) -> dict:
    """His accidental lost on a note written at his step, through the sign's reads: bound here (and still lost), read and bound
    elsewhere / left open / refused, its place boxed as a head, or no sign read before the note (2.599's groups, from the read)."""
    rg = h["rg"]
    how = "written %s for his %s (the accidental only)" % (it.get("got"), it.get("truth"))
    owners = [v for v in ctx.rec.lean_in(place, "accidental_owner", staff_any=True) if v.get("row") == "verdict"]
    here = [v for v in owners if v.get("outcome") == "decided" and v.get("value") == rg]
    if here:
        v = here[0]
        acc = ctx.rec.standing(rg, "accidental")
        return fate(WRONG, (acc or {}).get("decider") or v.get("decider"), "a sign bound here, read as %s" % lean_det(v).get("alteration"),
                    v.get("margin"), how=how + "; the sign %s is bound to it (%s) and read as %s" % (v["subject"], v.get("reason"),
                    lean_det(v).get("alteration")), sign=v["subject"], **ev)
    st = ctx.geo.step(it["page"]) or 8.0
    sp = 2 * st
    bx = h.get("box") or (b.box if b else None)
    # a boxed sign is placed by its page box (the head's and the sign's staff positions are filed in different frames, so they are never
    # compared); box centres cannot tell this note's sign from a stacked neighbour's a step away (2.599 r2), which the reason says
    if bx:
        cy = (bx[1] + bx[3]) / 2
        boxed = [a for a in ctx.rec.boxes.get(it["page"], []) if a.cat == "accidental" and not a.cls.startswith("key")
                 and bx[0] - 3.0 * sp <= a.cx <= bx[0] + 0.3 * sp and abs(a.cy - cy) <= 1.0 * st and (a.system, a.staff) == place[1:3]]
        boxed.sort(key=lambda a: (abs(a.cy - cy), bx[0] - a.cx, a.subject))
        if boxed:
            a = boxed[0]
            sg = a.subject
            ev = dict(ev, sign=sg, sign_cls=a.cls)
            nn, ao = ctx.rec.standing(sg, "accidental_is_not_an_accidental"), ctx.rec.standing(sg, "accidental_owner")
            if nn and nn["outcome"] == "decided" and nn["value"] in (True, "True"):
                return fate(REFUSED, nn["decider"], "sign box refused: %s" % nn["reason"], nn["margin"], how=how + "; its sign box %s refused" % a.cls, **ev)
            if ao and ao["outcome"] == "decided":
                return fate(WRONG, ao["decider"], "a sign box within a step, bound to another note", ao["margin"], how=how + "; the sign box %s "
                            "beside it is bound to %s (%s): another note's sign a step away, or this one's taken" % (a.cls, ao.get("raw"), ao["reason"]),
                            bound_to=ao.get("raw"), **ev)
            if ao and ao["reason"] == "owned_by_another_staff":
                return fate(OTHER_STAFF, ao["decider"], "sign box given to another staff", ao["margin"], how=how + "; its sign box given to %s"
                            % ao.get("owner"), **ev)
            if ao:
                return fate(OPEN, ao["decider"], "sign box, owner left open: %s" % ao["reason"], ao["margin"], how=how + "; its sign's note left open", **ev)
            if not ctx.rec.LO.get((sg, "accidental_staff_position")):
                return fate(BOXED_LATER, a.reader, "sign box, its height never read", how=how + "; a %s box beside it, no staff position filed for it"
                            % a.cls, **ev)
            return fate(BOXED_LATER, a.reader, "sign box read, no owner verdict", how=how + "; its sign box read, nothing bound it", **ev)
        heads = [a for a in ctx.rec.boxes.get(it["page"], []) if is_head(a) and a.subject != rg and bx[0] - 2.5 * sp <= a.cx < bx[0]
                 and abs(a.cy - cy) <= 1.0 * st and (a.system, a.staff, a.cell) == place[1:]]
        if heads:
            a = heads[0]
            return fate(OTHER_KIND, a.reader, "no sign read; its place boxed as a head (%s)" % a.cls, how=how + "; a head box %s stands where its "
                        "sign is" % a.cls, sign_place_box=a.subject, **ev)
    # a sign read from its own ink has no page box saved: matched to its bar and staff only
    ink = [o for o in ctx.rec.lean_in(place, "accidental_staff_position") if o.get("row") == "observation" and o["subject"] not in ctx.rec.by_subject]
    loose = [(o, ctx.rec.standing(o["subject"], "accidental_owner")) for o in ink]
    loose = [(o, ao) for o, ao in loose if not (ao and ao["outcome"] == "decided")]
    if loose:
        o, ao = loose[0]
        return fate(OPEN, (ao or {}).get("decider") or o.get("reader"), "an ink-read sign in its bar, not given to a note: %s"
                    % ((ao or {}).get("reason") or "no owner verdict"), (ao or {}).get("margin"), how=how + "; bar only (its place is not saved)",
                    sign=o["subject"], match_by="bar only", **ev)
    return fate(NEVER, "detector + page_accidental_ink", "no sign read before the note", how=how + "; no sign box at its height, no unbound sign read in its bar", **ev)


def unboxed_rest_at(ctx: Ctx, place: Tuple[int, int, int, int], x: Optional[float], sp: float) -> Optional[str]:
    """Where an unboxed rest ink read of the bar stands, if at `x` (or anywhere in the bar for a bar rest); None if elsewhere."""
    for o in ctx.rec.lean_in(place, "unboxed_rest_shape"):
        bb = lean_det(o).get("bbox_page_px")
        if not (isinstance(bb, list) and len(bb) == 4):
            continue
        cx = (bb[0] + bb[2]) / 2
        if x is None or abs(cx - x) <= 2.0 * sp:
            return "at x %.0f (%s)" % (cx, o["subject"])
    return None


def page_arc_at(ctx: Ctx, hs: Sequence[dict]) -> Optional[Tuple[str, str, str]]:
    """(reader, reason, how) of a page-arc read that starts or ends at one of these written notes, or None."""
    rgs = {h["rg"] for h in hs}
    h0 = hs[0]
    pg = h0["place"][0]
    sp = 2 * (ctx.geo.step(pg) or 8.0)
    for o in ctx.rec.lean_rows.get((pg, "page_arc"), ()):
        d = lean_det(o)
        hit = rgs & set(d.get("witnesses") or ())
        if not hit and h0.get("cx") is not None and h0.get("cy") is not None:
            hit = any(isinstance(e, list) and len(e) >= 2 and abs(e[0] - float(h0["cx"])) <= 1.5 * sp and abs(e[1] - float(h0["cy"])) <= 3 * sp
                      for e in d.get("ends") or ())
        if hit:
            return o.get("reader") or "cv_page_arcs", "page arc read at this note, not bound", "a page arc read (%s) at this note" % o.get("subject")
    for o in ctx.rec.lean_rows.get((pg, "page_span"), ()):
        d = lean_det(o)
        names = set(d.get("views") or ()) | set(d.get("members") or ()) | set(d.get("pieces") or ())
        names |= {c[1] for c in d.get("end_candidates") or () if isinstance(c, list) and len(c) > 1}
        if rgs & names:
            if o.get("row") == "abstention":
                return o.get("reader") or "cv_page_spans", "page span seen at this note: %s" % o.get("reason"), "a page span seen at this note, %s" % o.get("reason")
            return o.get("reader") or "cv_page_spans", "page span read at this note, not bound", "a page span read (%s) at this note" % o.get("subject")
    return None


def bar_range(ctx: Ctx, place: Tuple[int, int, int, int]) -> Optional[Tuple[float, float]]:
    """The x-range of HIS bar (page, system, cell): where the bar's glyph boxes stand. A box says where to look; the wedge it holds is read."""
    return ctx.geo.cellx.get((place[0], place[1], place[3]))


def wedge_kind_ok(his: str, value: Any) -> bool:
    """A crescendo is his `hairpin-cresc`, a diminuendo `hairpin-dim`; a wedge of the other kind is not his."""
    v = str(value or "").lower()
    h = str(his or "").lower()
    if "cresc" in h:
        return v.startswith("cresc")
    if "dim" in h:
        return v.startswith("dim") or v.startswith("decresc")
    return True


def hairpin_reads(ctx: Ctx, it: dict, place: Tuple[int, int, int, int], how: str, ev: dict) -> Optional[dict]:
    """ROADMAP 2.601 r4 (Probe I). A hairpin of his is READ only where a wedge of his kind (`wedge_box`, the page-wide ink reader) lies in HIS bar's
    x-range on his staff -- never because some wedge is read somewhere on that staff. Then the stage and reason come from the wedge's own
    anchoring verdict (`adjudicate_wedge_anchor`); a saved read that lacks it says `cannot tell`, `missing: wedge_anchor`. Never a guessed stage."""
    if it["verdict"] == "wrong" and it.get("truth") in ("none", None, ""):
        return None         # our extra wedge: the detector-box path names it
    rng = bar_range(ctx, place)
    if rng is None:
        return fate(CANNOT, None, "his bar's x-range is not known", how=how, **ev)

    def on_staff(o: dict) -> bool:
        sj = o.get("subject") or ""
        pl = place_of(sj)
        return sj == "staff/%d/%d/%d" % place[:3] or (pl is not None and pl[:3] == place[:3])

    def in_bar(o: dict) -> bool:
        bb = lean_det(o).get("bbox_page_px")
        if not (isinstance(bb, list) and len(bb) == 4):
            return False
        cx = (float(bb[0]) + float(bb[2])) / 2
        return rng[0] <= cx <= rng[1]

    rows = [o for o in ctx.rec.lean_rows.get((place[0], "wedge_box"), ()) if on_staff(o) and in_bar(o)]
    seen = sorted((o for o in rows if o.get("row") == "observation" and wedge_kind_ok(it.get("truth") or it.get("sub"), o.get("value"))),
                  key=lambda o: lean_det(o)["bbox_page_px"][0])
    if not seen:
        refused = [o for o in rows if o.get("row") == "abstention"]
        if refused:
            return fate(NEVER, refused[0].get("reader") or "cv_hairpins", "no wedge read in his bar: a candidate refused (%s)" % refused[0].get("reason"),
                        how=how, **dict(ev, why=lean_det(refused[0]).get("why")))
        if rows:
            return fate(NEVER, rows[0].get("reader") or "cv_hairpins", "no wedge of his kind in his bar (a %s is read there)" % rows[0].get("value"), how=how, **ev)
        return fate(NEVER, "cv_hairpins", "no wedge read in his bar", how=how + "; the wedge reader filed no wedge, kept or refused, in his bar on his staff", **ev)
    # His bar may hold several wedges of one kind: the scorer counts them by kind, so a lost one is a wedge of his the file does not hold. Where the reader
    # read no more wedges of his kind in his bar than the file holds of his kind right, the lost one was never read (the read ones are the written ones).
    cresc = "cresc" in str(it.get("truth") or it.get("sub"))
    mine = [j for j in ctx.items_by_cell.get(place, []) if j["kind"] == "mark:hairpin" and not j["sub"].startswith("extra")
            and ("cresc" in str(j.get("truth") or j["sub"])) == cresc]
    right_here = sum(1 for j in mine if j["verdict"] == "right")
    if len(seen) <= right_here:
        return fate(NEVER, "cv_hairpins", "fewer wedges of his kind read in his bar (%d) than of his that are written right (%d): the lost one was never read" % (len(seen), right_here),
                    how=how, **ev)
    cands = []
    for o in seen:
        sj = o["subject"]
        cands.append((o, ctx.rec.standing(sj, "wedge_anchor"), [r for r in ctx.rec.LO.get((sj, "wedge_anchor"), ()) if r.get("row") == "abstention"]))
    have = [c for c in cands if c[1] is not None or c[2]]
    if not have:
        return fate(CANNOT, "cv_hairpins", "a wedge is read in his bar; the saved read has no anchoring verdict for it", how=how,
                    missing=["wedge_anchor"], wedge=seen[0]["subject"], **ev)
    # several read wedges of his kind in his bar and fewer written: the lost ones are, in his order, those whose anchoring did not decide first, then the rest
    # (the saved read cannot say which decided one is the written one; the rank is ours)
    lost_here = sorted(j["sub"] for j in mine if j["verdict"] != "right")
    rank = lost_here.index(it["sub"]) if it["sub"] in lost_here else 0
    have.sort(key=lambda c: 0 if (c[1] is None or c[1]["outcome"] != "decided") else 1)
    o, v, ab = have[min(rank, len(have) - 1)]
    if ab and not (v is not None and v["outcome"] == "decided"):
        r = ab[0]
        return fate(REFUSED, r.get("decider") or "adjudicate_wedge_anchor", "the wedge read in his bar was not anchored: %s" % r.get("reason"),
                    how=how + "; its anchoring abstained: %s" % r.get("reason"), wedge=o["subject"], **ev)
    if v is not None and v["outcome"] == "decided":
        if it["verdict"] == "wrong":
            return fate(WRONG, v["decider"], "the wedge read in his bar was anchored %s" % short(v.get("raw"), 60), how=how, wedge=o["subject"], **ev)
        return fate(NOT_WRITTEN, "export", "the wedge read in his bar was anchored (%s), not written" % v["reason"], how=how + "; anchored %s" % short(v.get("raw"), 60),
                    wedge=o["subject"], **ev)
    return fate(OPEN, (v or {}).get("decider") or "adjudicate_wedge_anchor", "the wedge anchoring left open: %s" % (v or {}).get("reason"), how=how,
                wedge=o["subject"], **ev)


def slash_loss(ctx: Ctx, it: dict) -> dict:
    """ROADMAP 2.601 r4 (Probe I). A slash is read where the binder (`adjudicate_tremolo_binding`, one page verdict whose `stems` each name the head they
    touch or why they bind nothing) says so; `cv_stem_slash` is not the reader the binder uses and is no proof of a read. A saved read without that
    verdict says `cannot tell`, `missing: tremolo_binding`."""
    place = (it["page"], it["system"], it["staff"], it["cell"])
    if not ctx.rec.lean:
        return fate(CANNOT, None, "no tremolo read saved", missing=["slash"])
    tb = [o for o in ctx.rec.lean_rows.get((place[0], "tremolo_binding"), ()) if o.get("row") == "verdict"]
    how = "his %r" % it.get("truth") + (" written %r" % it.get("got") if it["verdict"] == "wrong" else "")
    if not tb:
        return fate(CANNOT, None, "the saved read has no tremolo binding verdict for its page", how=how, missing=["tremolo_binding"])
    stems = [e for o in tb for e in (lean_det(o).get("stems") or ())]
    if not stems:
        if any("stems" in (lean_det(o).get("_dropped") or ()) for o in tb):
            return fate(CANNOT, "adjudicate_tremolo_binding", "the binder's per-stem detail was too long to keep", how=how, missing=["tremolo_binding"])
        return fate(NEVER, "cv_page_tremolo", "no slash was claimed on its page (the binder saw none)", how=how)
    mine, other = [], []
    for e in stems:
        keys = [e.get("head")] + list(e.get("heads") or ()) + list(e.get("head_at_slash") or ())
        pls = [place_of(k) for k in keys if k]
        (mine if any(pl and pl[:3] == place[:3] and pl[3] == place[3] for pl in pls) else other).append(e)
    if mine:
        e = mine[0]
        if e.get("status") == "bound":
            if it["verdict"] == "wrong":
                return fate(WRONG, "adjudicate_tremolo_binding", "a slash bound to a head in his bar: %s stroke(s) read" % e.get("strokes"), how=how)
            return fate(NOT_WRITTEN, "export", "a slash bound to a head in his bar, not written", how=how + "; %s stroke(s)" % e.get("strokes"))
        return fate(REFUSED, "adjudicate_tremolo_binding", "a slash in his bar bound nothing: %s" % e.get("status"), how=how)
    # no stem the binder names stands at a head in his bar: a stem with no head named (no_head_on_its_stem, heads_refused, count_not_told) has no place
    unplaced = [e for e in other if not (e.get("head") or e.get("heads") or e.get("head_at_slash"))]
    if unplaced:
        return fate(CANNOT, "adjudicate_tremolo_binding", "the page has %d slash stem(s) bound to no head (%s); the saved read does not place them in a bar"
                    % (len(unplaced), ", ".join(sorted({str(e.get("status")) for e in unplaced}))), how=how, missing=["tremolo_claim"])
    return fate(NEVER, "cv_page_tremolo", "no slash claimed on a stem of his bar", how=how + "; the binder names no stem at a head in his bar")


def mark_reads(ctx: Ctx, k: str, it: dict, place: Tuple[int, int, int, int], near: Sequence[Box], x: Optional[float], sp: float,
               ev: dict) -> Optional[dict]:
    """A lost mark named from its own reader's lean reads (None = they say nothing more than the boxes did)."""
    cell = "cell/%d/%d/%d/%d" % place
    unread = it["verdict"] == "unread"
    how = "his %r" % it.get("truth") + ("" if unread else " written %r" % it.get("got"))
    if k == "dynamic":
        b = next((a for a in near if a.staff == it["staff"]), None)
        dn = ctx.rec.standing(b.subject, "dynamic_is_not_a_dynamic") if b else None
        if dn and dn["outcome"] == "decided" and dn["value"] in (True, "True"):
            return fate(REFUSED, dn["decider"], "letter box refused: %s" % dn["reason"], dn["margin"], how=how + "; its %s box refused" % b.cls, box=b.subject, **ev)
        dv = ctx.rec.standing(cell, "dynamic")
        if dv is None:
            return None
        if unread and b is not None:
            if dv["outcome"] == "decided" and dv.get("raw"):
                return fate(NOT_WRITTEN, "export", "the bar's dynamic read %s, not written" % short(dv.get("raw"), 30), how=how, box=b.subject, **ev)
            return fate(REFUSED if dv["outcome"] == "decided" else OPEN, dv["decider"], "boxed, the bar's dynamic read none: %s" % dv["reason"], dv["margin"],
                        how=how + "; its %s box, the bar's dynamic %s" % (b.cls, dv["reason"]), box=b.subject, **ev)
        if not unread:
            return fate(WRONG, dv["decider"], "the bar's dynamic read %s (%s)" % (short(dv.get("raw"), 30), dv["reason"]), dv["margin"], how=how, **ev)
        if near:        # its letters boxed only beside the neighbouring staff: read for that staff's bar?
            nb = near[0]
            dvn = ctx.rec.standing("cell/%d/%d/%d/%d" % (place[0], place[1], nb.staff, place[3]), "dynamic")
            if dvn and dvn["outcome"] == "decided" and dvn.get("raw"):
                return fate(OTHER_STAFF, dvn["decider"], "its letters read for the neighbouring staff's bar", dvn["margin"],
                            how=how + "; the %s box by the neighbouring staff, read there as %s; its own bar read %s" % (
                                nb.cls, short(dvn.get("raw"), 30), short(dv.get("raw"), 30)), box=nb.subject, **ev)
        return None
    if k in ("word", "rehearsal"):
        allr = ctx.rec.lean_in(place, "direction_word", staff_any=True)
        # its own staff first, then the staff above or below (a word between two staves is filed on one of them)
        reads = [o for o in allr if place_of(o["subject"])[2] == place[2]] or [o for o in allr if abs(place_of(o["subject"])[2] - place[2]) == 1]
        got = [o for o in reads if o.get("row") == "observation"]
        miss = [o for o in reads if o.get("row") == "abstention"]
        dv = ctx.rec.standing(cell, "direction")
        if not unread:
            # the word written: read on its staff, the next one, or anywhere in its bar (a tempo word is printed once for the system)
            o = (got or [x for x in allr if x.get("row") == "observation"] or [None])[0]
            if o is None:
                return None
            return fate(KEPT if it.get("truth") in ("none", None, "") else WRONG, o.get("reader") or "text reader",
                        "read %r (%s)" % (short(o.get("value"), 30), lean_det(o).get("category")), how=how, read_on=o["subject"], **ev)
        if got:
            o = got[0]
            held = (dv or {}).get("detail", {}).get("held_back") if dv else None
            if dv and dv["outcome"] == "decided" and o.get("value") not in (dv.get("raw") or []):
                return fate(REFUSED, dv["decider"], "a word read, not taken for its bar (%s)" % dv["reason"], how=how + "; read %r, held back %s"
                            % (o.get("value"), short(held, 40)), **ev)
            return fate(NOT_WRITTEN, "export", "a word read, not written", how=how + "; read %r" % o.get("value"), **ev)
        if miss:
            o = miss[0]
            # ROADMAP 2.601 r4 (Probe G): the abstention is the text reader's own word for the place; a `no_reading` kept no string of what was seen
            return fate(NEVER, o.get("reader") or "text reader", "the text reader read nothing there: %s" % o.get("reason"), how=how,
                        missing=["refused_reading"] if o.get("reason") == "no_reading" else [], **ev)
        return fate(NEVER, "text reader", "no word read in its bar", how=how + "; the text readers filed nothing in its bar", missing=["direction_word"], **ev)
    if k == "hairpin":
        return hairpin_reads(ctx, it, place, how, ev)
    if k == "clef":
        cv = ctx.rec.standing("staff/%d/%d/%d" % place[:3], "clef")
        if cv is None:
            return None
        if cv["outcome"] != "decided":
            return fate(OPEN, cv["decider"], "the staff's clef left open: %s" % cv["reason"], cv["margin"], how=how, **ev)
        if unread:
            return fate(NEVER, "page clef reader", "no clef change read in its bar", how=how + "; the staff's clef read %s (%s)" % (cv["value"], cv["reason"]),
                        **ev)
        return fate(WRONG, cv["decider"], "the staff's clef read %s (%s)" % (cv["value"], cv["reason"]), cv["margin"], how=how, **ev)
    if k in ("fermata", "staccato") and near:
        b = near[0]
        q = "fermata_owner" if k == "fermata" else "dot_role"
        v = ctx.rec.standing(b.subject, q)
        if v is None:
            return None
        if v["outcome"] != "decided":
            return fate(OPEN, v["decider"], "%s left open: %s" % (q, v["reason"]), v["margin"], how=how + "; its %s box" % b.cls, box=b.subject, **ev)
        if unread and k == "staccato":
            return staccato_fate(ctx, it, place, b, v, how, ev)
        if unread:
            return fate(NOT_WRITTEN, v["decider"], "%s decided (%s), not written" % (q, v["reason"]), v["margin"], how=how + "; its %s box" % b.cls,
                        box=b.subject, **ev)
    return None


def staccato_places(ctx: Ctx, place: Tuple[int, int, int, int]) -> Dict[str, Optional[float]]:
    """ROADMAP 2.601 r3 (Probe H). The beat each of his LOST staccato dots of a bar stands at. The scorer matches a bar's staccatos by
    COUNT and gives the i-th lost one the i-th onset of his bar's list (`bar_truth._mark_onsets`), so its `t` may be a beat whose note
    already carries a staccato in our file while another of his beats has none. His beats with no written staccato are the lost ones;
    they go, in order, to the lost rows whose own beat is not among them. {row sub: beat, or None where no beat can be named}."""
    cache = ctx.stacc_cache
    if place in cache:
        return cache[place]
    mine = [j for j in ctx.items_by_cell.get(place, []) if j["kind"] == "mark:staccato" and j.get("t") is not None and not j["sub"].startswith("extra")]
    written = {round(h["on"], 3) for h in ctx.sym.by_cell.get(place, []) if h.get("kind") == "note" and h["on"] is not None
               and "staccato" in ((h.get("sub") or {}).get("articulation") or [])}
    missing = sorted({round(j["t"], 3) for j in mine} - written)
    lost = sorted((j for j in mine if j["verdict"] == "unread"), key=lambda j: int(j["sub"].rsplit("#", 1)[-1]))
    out: Dict[str, Optional[float]] = {}
    free = [t for t in missing if t not in {round(j["t"], 3) for j in lost}]
    for j in lost:
        if round(j["t"], 3) in missing:
            out[j["sub"]] = j["t"]
        else:
            out[j["sub"]] = free.pop(0) if free else None
    cache[place] = out
    return out


def staccato_fate(ctx: Ctx, it: dict, place: Tuple[int, int, int, int], b: Box, v: dict, how: str, ev: dict) -> dict:
    """His staccato dot lost, the nearest dot box carrying a DECIDED `dot_role`. That verdict is HIS dot's only if its owner is the note at
    his dot's place (ROADMAP 2.601 r3; Probe H: all 20 first rows of group 10 named another note's dot, already written). Otherwise the row
    is derived again at his dot's own beat: no dot box at that head / a dot box abstained / decided onto another head / no note there."""
    t_eff = staccato_places(ctx, place).get(it["sub"])
    if t_eff is None:
        return fate(CANNOT, "adjudicate_dot_role", "every beat of his staccatos in this bar is written with one; the bar's count is short",
                    how=how + "; the notes at all his dot beats carry a staccato in the file, so which of his dots is the lost one cannot be told",
                    box=b.subject, **ev)
    st = ctx.geo.step(it["page"]) or 8.0
    sp = 2 * st
    x, xhow = ctx.geo.x(it["page"], it["system"], it["cell"], t_eff)
    heads = hosts_at(ctx, place, t_eff, "note")
    ev = dict(ev, dot_beat=t_eff, own_beat=it.get("t"), match=xhow)
    if not heads:
        return fate(CANNOT, None, "no note written at its beat", how=how + "; no note is written at beat %g of its bar, so no head to carry the dot" % t_eff, **ev)
    mine = {h["rg"] for h in heads}
    boxes = [a for a in ctx.rec.boxes.get(it["page"], []) if MARK_FAMILY["staccato"](a) and a.system == it["system"] and a.cell == it["cell"]
             and abs(a.staff - it["staff"]) <= 1 and x is not None and abs(a.cx - x) <= 1.0 * sp
             and any(h.get("cy") is not None and abs(a.cy - float(h["cy"])) <= 3.0 * sp for h in heads)]
    boxes.sort(key=lambda a: (a.staff != it["staff"], abs(a.cx - x)))
    seen = [(a, ctx.rec.standing(a.subject, "dot_role")) for a in boxes]
    seen = [(a, d) for a, d in seen if d is not None]
    for a, d in seen:
        if d["outcome"] == "decided" and d.get("owner") in mine:
            h = ctx.sym.by_rg[d["owner"]]
            if d["value"] not in ("staccato", "staccatissimo"):
                return fate(WRONG, d["decider"], "dot_role decided %s, not a staccato" % d["value"], d["margin"],
                            how=how + "; the dot box %s at its head was decided %s" % (a.cls, d["value"]), box=a.subject, **ev)
            return fate(NOT_WRITTEN, "export", "the head %s carries the decided staccato in the record, not in the file" % h.get("spelled"),
                        how=how + "; the dot box %s is decided staccato for its head, which is written without one (the export's reason is not saved)"
                        % a.cls, box=a.subject, **ev)
    # a dot box filed on the NEIGHBOURING staff names no staff-mate's head unless its owner is his head (checked above): it is that staff's dot
    seen = [(a, d) for a, d in seen if a.staff == it["staff"]]
    for a, d in seen:
        if d["outcome"] != "decided":
            return fate(OPEN, d["decider"], d["reason"], d["margin"], how=how + "; the dot box %s at its head, dot_role left open: %s" % (a.cls, d["reason"]),
                        box=a.subject, **ev)
    for a, d in seen:
        o = ctx.sym.by_rg.get(d.get("owner") or "")
        return fate(WRONG, d["decider"], "the dot at its head decided onto another head" + ("" if o else " (not written)"), d["margin"],
                    how=how + "; the dot box %s at its head is decided %s for %s" % (a.cls, d["value"], (("the %s at beat %g" % (o.get("spelled"), o["on"])) if o
                                                                                                      else "a head not written")), box=a.subject,
                    owner=d.get("owner"), **ev)
    return fate(NEVER, "detector", "no dot box at its head", how=how + "; no detector dot box stands at its head (beat %g)" % t_eff, **ev)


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
        return slash_loss(ctx, it)
    if k.startswith("mark:"):
        return mark_loss(ctx, it)
    return fate(CANNOT, None, "kind %s not traced" % k)


# ───────────────────────────── the ledger ─────────────────────────────

def who_of(it: dict) -> str:
    """ROADMAP 2.601 r3 (Probe T): whose mark the row is. `his` = a mark of his truth we lost or wrote wrong; `ours-extra` = a mark we wrote
    that is not in his truth (an extra note or rest, an `extra ...` mark, a mark written where his truth has none)."""
    if it["kind"] == "extra" or str(it.get("sub") or "").startswith("extra") or (it["verdict"] == "wrong" and it.get("truth") in ("none", None, "")):
        return "ours-extra"
    return "his"


def kind_of(it: dict) -> str:
    k = it["kind"]
    if k in ("pitch", "value", "extra"):
        return "note"
    return k[5:] if k.startswith("mark:") else k


def ikey(it: dict) -> list:
    return list(BT._ikey(it))


def ledger_for_read(r: Read, truth=None, pages_taken: Optional[set] = None, log=print) -> Tuple[List[dict], List[dict], dict]:
    """(rows: every item not right, right items, info). Items of pages in `pages_taken` are skipped (another read holds them)."""
    global _HIS_CELL
    xml = r.xml.read_text()
    res = BT.score_file(xml, r.plate, r.pages, truth=truth, record=r.record)
    _HIS_CELL = his_cell_map(res.get("our_to_his"))
    try:
        return _ledger_for_read(r, res, pages_taken, log)
    finally:
        _HIS_CELL = {}


def cut_fate(i: dict) -> dict:
    """ROADMAP 2.618: the first loss of a bar our read cut otherwise than the print."""
    g = ", ".join(str(c) for c in (i.get("our_cells") or []))
    if i["cut"] == "merged":
        return fate(BAR_MISSED, "page-wide barlines", "his bars %s are one bar of ours (cell %s): no barline read between them" % (
            " and ".join(str(c) for c in i.get("cut_bars") or []), g), how="found by place: our notes stand in both of his bar boxes",
            his_cells=i.get("cut_group"), our_cells=i.get("our_cells"))
    if i["cut"] == "split":
        return fate(BAR_INVENTED, "page-wide barlines", "his bar %s is %d bars of ours (cells %s): a barline read inside it" % (
            "".join(str(c) for c in i.get("cut_bars") or []), len(i.get("our_cells") or []), g), how="found by place: our notes of each stand in his one bar box", our_cells=i.get("our_cells"))
    return fate(BAR_UNPLACED, None, "no written note of ours stands in his bar box, and its neighbours cannot say which bar of ours it is")


def _ledger_for_read(r: Read, res: Dict[str, Any], pages_taken: Optional[set], log) -> Tuple[List[dict], List[dict], dict]:
    pages = [p for p in res["covered"] if not pages_taken or p not in pages_taken]
    info = dict(plate=r.plate, source=r.source, xml=str(r.xml), record=str(r.record) if r.record else None,
                symbols=str(r.symbols) if r.symbols else None, extra=str(r.extra) if r.extra else None, pages=pages,
                not_covered=res["not_covered"],
                # ROADMAP 2.668: his ties and slurs whose other end is outside this read are no item, so no row: they are counted here, never hidden
                other_end_not_loaded=BT._aside_counts(res, pages))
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
    by_key = {BT._ikey(i): i for i in items}
    rows, right = [], []
    for i in items:
        base = dict(plate=r.plate, publisher=PUBLISHER.get(r.plate, r.plate), page=i["page"], system=i["system"], staff=i["staff"],
                    cell=i["cell"], where=i["where"], kind=kind_of(i), bt_kind=i["kind"], sub=i["sub"], t=i.get("t"),
                    his=i.get("truth"), ours=i.get("got"), verdict=i["verdict"], seen=i.get("seen"), flag=i.get("flag"),
                    loss=i.get("loss"), key=ikey(i), source=r.source, who=who_of(i))
        if i["verdict"] == "right":
            right.append(base)
            continue
        first = not i.get("root") or tuple(i["root"]) == BT._ikey(i)
        base.update(first_loss=first, root=i.get("root"), hangs_on=i.get("hangs_on"))
        if not first:
            base.update(fate(HANGS, None, "hangs on %s %s" % (i["root"][0], i["root"][-1])))
            if i["kind"] in ("tie", "slur"):
                base["how"] = hung_how(by_key.get(tuple(i["root"])))
        elif i.get("cut_root"):
            base.update(cut_fate(i))
            base["hanging"] = roots_hang.get(BT._ikey(i), 0)
        elif not traceable:
            base.update(fate(NO_RECORD, None, "no record beside the written file", how="the read has a written file and no %s"
                             % ("record" if r.record is None else "symbols file")))
        else:
            base.update(classify(ctx, i))
            base["hanging"] = roots_hang.get(BT._ikey(i), 0)
        rows.append(base)
    if traceable:
        rehang_slid(ctx, rows, items)
        carry_pass(ctx, rows, items)
    log("  %s p%s: %d items, %d not right, %d first losses (%s)" % (r.plate, ",".join(map(str, pages)), len(items), len(rows),
                                                                   sum(1 for x in rows if x["first_loss"]), r.source))
    info["items"] = len(items)
    info["slid"] = dict(hung_bars=len(ctx.slid_hung), hung_after_extra_bars=sum(1 for v in ctx.slid_hung.values() if v),
                        hung_rows=sum(1 for x in rows if x.get("evidence", {}).get("first_wrong")),
                        hung_after_extra_rows=sum(1 for x in rows if x.get("evidence", {}).get("slid_after_extra")),
                        unslid_bars=len(ctx.unslid - set(ctx.slid_hung)))
    info["carry"] = {"%s_%s" % k: v for k, v in getattr(ctx, "carry", {}).items()}
    return rows, right, info


def rehang_slid(ctx: Ctx, rows: List[dict], items: Sequence[dict]) -> None:
    """ROADMAP 2.601 r3 (Probe D). A staff-bar whose written time slid (`bar_slid`) has ONE first wrong thing, in time order: his first
    note or rest not written right, our first written note or rest he does not have, or the first value that differs (a wrong pitch of the
    right length moves nothing after it). The rows of that bar whose only fault is their beat ("written at another beat") hang on it
    instead of each being a first loss; where it is an EXTRA of ours the reason says so. Row stage, reader and reason of the first
    wrong thing stay as they were. Totals do not change: only `first_loss`, `root`, `hangs_on`, stage and reason of the later rows."""
    by_item = {BT._ikey(i): i for i in items}
    by_row = {tuple(x["key"]): x for x in rows}
    by_place: Dict[Tuple[int, int, int, int], List[dict]] = collections.defaultdict(list)
    for x in rows:
        if x["first_loss"] and x["stage"] == ELSEWHERE:
            by_place[(x["page"], x["system"], x["staff"], x["cell"])].append(x)
    moved: Dict[tuple, tuple] = {}
    for place, els in by_place.items():
        its = ctx.items_by_cell.get(place, [])
        values = {(j["sub"]): j for j in its if j["kind"] == "value"}
        pitches = {(j["sub"]): j for j in its if j["kind"] == "pitch"}
        cands = []
        for j in its:
            if j["verdict"] == "right" or j.get("t") is None or j["kind"] not in ("pitch", "rest", "extra", "value"):
                continue
            if j["kind"] == "pitch" and j["verdict"] == "wrong" and values.get(j["sub"], {}).get("verdict") == "right":
                continue            # the wrong note has the right length: it moves nothing after it
            if j["kind"] == "value" and pitches.get(j["sub"], {}).get("verdict") != "right":
                continue            # a value of a note not written right is that note's
            cands.append(j)
        if not cands:
            continue
        elsewhere = {tuple(x["key"]) for x in els}
        f = min(cands, key=lambda j: (j["t"], BT._ikey(j) in elsewhere, 2 if j["kind"] == "extra" else 1 if j["kind"] == "value" else 0, j["sub"]))
        rk = tuple(f["root"]) if f.get("root") else BT._ikey(f)
        root = by_item.get(rk, f)
        for x in els:
            k = tuple(x["key"])
            if k == rk or x["t"] is None or x["t"] <= f["t"] + 1e-6:
                continue
            moved[k] = rk
            extra = root["kind"] == "extra"
            what = "our extra %s at beat %g" % ("rest" if root.get("got") == "rest" else "note", root["t"]) if extra else \
                "%s %s" % (root["kind"], root["sub"])
            x.update(first_loss=False, root=list(rk), hangs_on=list(rk),
                     **fate(HANGS, None, ("the bar's time slid after %s" % what) if extra else "hangs on %s" % what,
                            how="the written bar's first mismatch is %s; its beat is that slide, not a loss of its own" % (bar_slid(ctx, place) or "-"),
                            slid_after=what, slid_after_extra=extra, first_wrong=list(rk)))
            x.pop("hanging", None)
            ctx.slid_hung[place] = extra
    settle_hangs(rows, moved)


def settle_hangs(rows: List[dict], moved: Dict[tuple, tuple]) -> None:
    """After rows were re-hung (`moved`: old first-loss key -> its new root key): the rows that hung on a moved row hang on its new root,
    and every first loss's `hanging` count is made again from the rows."""
    if not moved:
        return
    for x in rows:
        if not x["first_loss"] and x.get("root") and tuple(x["root"]) in moved:
            x["root"] = list(moved[tuple(x["root"])])
    cnt = collections.Counter(tuple(x["root"]) for x in rows if not x["first_loss"] and x.get("root"))
    for x in rows:
        if x["first_loss"] and "hanging" in x:
            x["hanging"] = cnt.get(tuple(x["key"]), 0)


#: ROADMAP 2.601 r3 (Probe A): a note whose accidental is not printed at it but comes from an earlier note.
CARRY_TIE = "EXPORT: accidental not carried across a tie"
CARRY_BAR = CANNOT          # whether EVALUATE's `apply_printed_accidental` fired for the later note is not saved
STAGE_OF[CARRY_TIE] = "EXPORT"
STAGES = STAGES + (CARRY_TIE,)


def carry_pass(ctx: Ctx, rows: List[dict], items: Sequence[dict]) -> None:
    """ROADMAP 2.601 r3 (Probe A). Among the "no sign read before the note" rows, a note whose accidental is not printed at it but comes
    THROUGH A TIE from the note before (across the barline, and into the next system of the page; never past the page edge), or from an
    earlier note of the same letter and octave in its own bar, is not a sign we failed to read. Its sign is at the origin: where the origin
    is itself lost the row hangs on the origin's own first loss; where the origin is written right the row keeps its own, named for the carry.
    His tie is followed back with the scorer's own rule for where a tie ends (`bar_truth.name_first_losses.stop_of`)."""
    idx: Dict[Tuple[int, int, int, int], List[dict]] = collections.defaultdict(list)
    byk: Dict[tuple, dict] = {}
    for i in items:
        idx[(i["page"], i["system"], i["staff"], i["cell"])].append(i)
        byk[BT._ikey(i)] = i
    last: Dict[Tuple[int, int, int], int] = {}
    for (pg, sy, sf, ce) in idx:
        last[(pg, sy, sf)] = max(last.get((pg, sy, sf), -1), ce)

    def stop_key(it: dict) -> Optional[tuple]:
        q, t = it.get("q"), it.get("t")
        if q is None or t is None:
            return None
        p = it["sub"].split()[-1]
        cell = (it["page"], it["system"], it["staff"], it["cell"])
        end = round(t + q, 4)
        bar_end = max([(j["t"] or 0) + (j.get("q") or 0) for j in idx[cell] if j["kind"] in ("pitch", "rest") and j.get("q")] or [0])
        if end < round(bar_end, 4) - 1e-6:
            return ("pitch",) + cell + ("beat %g %s" % (end, p),)
        nxt = None
        if it["cell"] < last.get(cell[:3], -1):
            nxt = (it["page"], it["system"], it["staff"], it["cell"] + 1)
        elif (it["page"], it["system"] + 1, it["staff"], 0) in idx:
            nxt = (it["page"], it["system"] + 1, it["staff"], 0)
        return ("pitch",) + nxt + ("beat 0 %s" % p,) if nxt else None

    into: Dict[tuple, dict] = {}
    for i in items:
        if i["kind"] == "tie" and i.get("truth") == "tied":
            k = stop_key(i)
            if k in byk:
                into[k] = i
    by_row = {tuple(x["key"]): x for x in rows}

    def root_of(k: tuple) -> tuple:
        x = by_row.get(k)
        return tuple(x["root"]) if x is not None and not x["first_loss"] and x.get("root") else k

    moved: Dict[tuple, tuple] = {}
    for x in rows:
        if not (x["first_loss"] and x["stage"] == NEVER and x["reason"] == "no sign read before the note" and x["bt_kind"] == "pitch"):
            continue
        k = tuple(x["key"])
        it = byk.get(k)
        if it is None:
            continue
        chain, cur = [], k            # [(tie item, the note it comes from)], nearest first
        while cur in into:
            j = into[cur]
            cur = ("pitch", j["page"], j["system"], j["staff"], j["cell"], j["sub"])
            if cur not in byk or any(cur == c[1] for c in chain):
                break
            chain.append((j, cur))
        via = None
        if chain:
            origins = [byk[c[1]] for c in reversed(chain)]            # the earliest first
            bad = [o for o in origins if o["verdict"] != "right"]
            if bad:
                o = bad[0]
                via = ("hang", root_of(BT._ikey(o)), "hangs on the tied-from note %s %s (its accidental is carried through a tie)" % (o["where"], o["sub"]),
                       "his note is tied from the %s of %s; the sign is printed there, not at this note" % (o["sub"].split()[-1], o["where"]), "tie")
            else:
                j, c = chain[0]
                o = byk[c]
                tie_row = by_row.get(BT._ikey(j))
                via = ("own", CARRY_TIE, "accidental carried by a tie, not carried in our file",
                       "his note is tied from the %s of %s, which is written right; %s" % (
                           o["sub"].split()[-1], o["where"],
                           "his tie is written (the export carries an accidental through a written tie link, `export._record_tie_spans`), the stop was not given it"
                           if j["verdict"] == "right" else "his tie is %s in our file (%s): the export carries an accidental only through a written tie link"
                           % (j["verdict"], (tie_row or {}).get("stage", "-"))), "tie")
        else:
            nm = it["truth"]
            earlier = sorted((j for j in idx[(it["page"], it["system"], it["staff"], it["cell"])] if j["kind"] == "pitch" and j is not it
                              and j.get("t") is not None and it.get("t") is not None and j["t"] < it["t"] - 1e-6 and j["truth"] == nm),
                             key=lambda j: j["t"])
            if earlier:
                bad = [j for j in earlier if j["verdict"] != "right"]
                if bad:
                    o = bad[0]
                    via = ("hang", root_of(BT._ikey(o)), "hangs on the same note of beat %g of its bar (its accidental is carried from there)" % o["t"],
                           "his %s of beat %g stands before it in the bar; the sign is printed there" % (nm, o["t"]), "bar")
                else:
                    o = earlier[0]
                    via = ("own", CARRY_BAR, "accidental carried from beat %g of the bar, not carried in our file" % o["t"],
                           "his %s of beat %g is written right; the later note of the bar should carry its sign (EVALUATE, `apply_printed_accidental`; "
                           "whether the rule fired is not saved)" % (nm, o["t"]), "bar")
        if via is None:
            continue
        kind, a, b_, how, source = via
        if kind == "hang":
            if a == k:
                continue
            moved[k] = a
            x.update(first_loss=False, root=list(a), hangs_on=list(a), **fate(HANGS, None, b_, how=how, carried_through=source))
            x.pop("hanging", None)
        else:
            ev = dict(x.get("evidence") or {})
            x.update(**fate(a, "export" if source == "tie" else None, b_, how=how, missing=x.get("missing") or [], carried_through=source, **{
                kk: vv for kk, vv in ev.items() if kk in ("box", "cls", "box_reader", "blue")}))
    settle_hangs(rows, moved)
    ctx.carry = collections.Counter()
    for x in rows:
        e = x.get("evidence") or {}
        if e.get("carried_through"):
            ctx.carry[(e["carried_through"], "hang" if not x["first_loss"] else "own")] += 1


def hung_how(it: Optional[dict]) -> str:
    """The words of a curve row that hangs on a note: `hangs on <his note> written <ours>` (`it`: the root item or row)."""
    if not it:
        return ""
    ours = it.get("got") or it.get("ours")
    return "hangs on %s %s" % (it.get("sub") or "-", ("written %s" % ours) if ours else "not written")


def _letter_octave(name: str) -> Optional[Tuple[str, str]]:
    m = _TPITCH.search(name or "")
    return (m.group(1), m.group(3)) if m else None


def hang_ties_on_stop_notes(rows: List[dict], right: Sequence[dict]) -> None:
    """ROADMAP 2.601 (Sean, 2026-12-27: *"you say it is an arc issue, we track those down and then it ends up being a lost note issue"*).
    A tie joins two notes of one pitch, so a tie of his whose STOP note is lost is that note's loss. The scorer hangs it where the stop is
    in its own read (`bar_truth.name_first_losses.stop_of`, by his note's name); it cannot see a stop in the next bar of another read
    (the next page) or one named with another accidental. Found here by PLACE: no later note of that letter and octave in the tie's own
    bar, then the next bar's beat 0 of the same staff name. Never where two staves share that name (which one cannot be told), never by
    pitch alone, never a slur. Totals do not change: only `first_loss`, `root`, `hangs_on`, stage and reason."""
    notes: Dict[Tuple[str, str], List[dict]] = collections.defaultdict(list)
    for x in list(rows) + list(right):
        if x["bt_kind"] == "pitch":
            notes[(x["plate"], x["where"])].append(x)

    def one_staff(ns: Sequence[dict]) -> bool:
        return len({(n["page"], n["system"], n["staff"]) for n in ns}) == 1

    moved: Dict[tuple, tuple] = {}
    for x in rows:
        if not (x["first_loss"] and x["bt_kind"] == "tie" and x.get("his") == "tied"):
            continue
        name, _, bar = x["where"].rpartition(" bar ")
        lo = _letter_octave(x["sub"].split()[-1])
        here = notes.get((x["plate"], x["where"]), [])
        if not (name and bar.isdigit() and lo and here and one_staff(here)) or any(
                _letter_octave(n["sub"].split()[-1]) == lo and n["t"] > x["t"] + 1e-6 for n in here):
            continue
        nxt = notes.get((x["plate"], "%s bar %d" % (name, int(bar) + 1)), [])
        if not nxt or not one_staff(nxt):
            continue
        stops = [n for n in nxt if n["t"] == 0 and _letter_octave(n["sub"].split()[-1]) == lo]
        if not stops or any(n["verdict"] == "right" for n in stops):
            continue
        n = stops[0]
        root = list(n["root"]) if not n.get("first_loss") and n.get("root") else list(n["key"])
        moved[tuple(x["key"])] = tuple(root)
        x.update(first_loss=False, root=root, hangs_on=list(n["key"]),
                 **fate(HANGS, None, "hangs on pitch %s (%s)" % (n["sub"], n["where"]), how=hung_how(n), stop_note=list(n["key"])))
        x.pop("hanging", None)
    settle_hangs(rows, moved)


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
    hang_ties_on_stop_notes(rows, right)
    return dict(rows=rows, right=right, reads=infos)


def score_counts(reads_info: Sequence[dict], truth=None) -> Dict[Tuple[str, int, str], Dict[str, int]]:
    """The scorer's own counts per (plate, page, kind), re-scored from each written file: right and not right."""
    out: Dict[Tuple[str, int, str], Dict[str, int]] = collections.defaultdict(lambda: collections.Counter())
    for info in reads_info:
        if not info["pages"]:
            continue
        res = BT.score_file(pathlib.Path(info["xml"]).read_text(), info["plate"], info["pages"], truth=truth,
                            record=pathlib.Path(info["record"]) if info.get("record") else None)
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
        e = g.setdefault(k, dict(kind=k[0], stage=k[1], reader=k[2], reason=k[3], lost=collections.Counter(), extra=collections.Counter(),
                                 hidden=0, hangs=0, missing=set()))
        e["extra" if x.get("who") == "ours-extra" else "lost"][x["publisher"]] += 1
        e["hidden"] += x.get("seen") == "hidden"
        e["hangs"] += x.get("hanging", 0)
        e["missing"].update(x.get("missing") or [])
    out = sorted(g.values(), key=lambda e: (-sum(e["lost"].values()) - sum(e["extra"].values()), -e["hangs"], e["kind"]))
    for e in out:
        e["lost"] = dict(e["lost"])
        e["extra"] = dict(e["extra"])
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
    aside = collections.Counter()
    for info in led["reads"]:
        aside.update(info.get("other_end_not_loaded") or {})
    L.append("OTHER END NOT LOADED (ROADMAP 2.668; his ties and slurs that leave the last system of a read, or enter the first, whose neighbouring system "
             "the read does not hold: set aside, counted neither right nor lost, no row above): %d (ties %d, slurs %d)" % (
                 aside["n"], aside["ties"], aside["slurs"]))
    L.append("")
    hf = [x for x in firsts if x.get("who") != "ours-extra"]
    ef = [x for x in firsts if x.get("who") == "ours-extra"]
    L.append("FIRST LOSSES %d (hidden %d), and %d more items hanging on them; right %d" % (
        len(firsts), sum(1 for x in firsts if x.get("seen") == "hidden"), len(rows) - len(firsts), len(led["right"])))
    L.append("  HIS marks lost or written wrong: %d first losses (hidden %d), %d hanging | OUR extra marks (written, not in his truth): %d "
             "(hidden %d), %d hanging" % (len(hf), sum(1 for x in hf if x.get("seen") == "hidden"),
                                          sum(1 for x in rows if not x.get("first_loss") and x.get("who") != "ours-extra"), len(ef),
                                          sum(1 for x in ef if x.get("seen") == "hidden"),
                                          sum(1 for x in rows if not x.get("first_loss") and x.get("who") == "ours-extra")))
    L.append("")
    L.append("BY STAGE (first losses; hidden in brackets; each cell: HIS marks lost or wrong + OUR extra marks)")
    st = collections.defaultdict(collections.Counter)
    for x in firsts:
        w = "e" if x.get("who") == "ours-extra" else "l"
        st[x["stage"]][x["publisher"] + w] += 1
        st[x["stage"]][x["publisher"] + w + "_h"] += x.get("seen") == "hidden"
        st[x["stage"]]["hangs"] += x.get("hanging", 0)
    tot = lambda s_: sum(st[s_][p + w] for p in pubs for w in "le")
    L.append("  %-52s %s  hangs" % ("stage", "  ".join("%-22s" % p for p in pubs)))
    for s_ in sorted(st, key=lambda s_: -tot(s_)):
        L.append("  %-52s %s  %d" % (s_, "  ".join("%-22s" % ("%d (%d) + %d" % (st[s_][p + "l"], st[s_][p + "l_h"], st[s_][p + "e"])) for p in pubs),
                                      st[s_]["hangs"]))
    by_pipe = collections.Counter()
    for x in firsts:
        by_pipe[STAGE_OF.get(x["stage"], x["stage"])] += 1
    L.append("  pipeline stage: " + ", ".join("%s %d" % kv for kv in by_pipe.most_common()))
    sl = collections.Counter()
    for info in led["reads"]:
        sl.update(info.get("slid") or {})
    L.append("  written-at-another-beat rows (2.601 r3): %d staff-bars whose time slid hang %d later rows on the bar's first wrong thing; in %d of "
             "those bars (%d rows) it is our own EXTRA mark; %d more staff-bars did not slide (written beats and lengths are his), their rows are "
             "read by the other rules" % (sl["hung_bars"], sl["hung_rows"], sl["hung_after_extra_bars"], sl["hung_after_extra_rows"], sl["unslid_bars"]))
    ca = collections.Counter()
    for info in led["reads"]:
        ca.update(info.get("carry") or {})
    L.append("  accidental not printed at the note (2.601 r3): hanging on the origin's loss: %d through a tie, %d inside the bar; own row, origin written "
             "right: %d through a tie, %d inside the bar" % (ca["tie_hang"], ca["bar_hang"], ca["tie_own"], ca["bar_own"]))
    L.append("")
    L.append("GROUPS by (kind, stage, reader, reason), largest first -- lost per publisher, hidden, items hanging on them")
    for i, e in enumerate(groups(rows)[:top], 1):
        L.append("  %2d. %-8s %-44s %-40s %s" % (i, e["kind"], e["stage"], short(e["reader"], 40), short(e["reason"], 70)))
        L.append("      lost %s | extra %s | hidden %d | hangs %d%s" % (" / ".join("%s %d" % (p, e["lost"].get(p, 0)) for p in pubs),
                                                                     " / ".join("%d" % e["extra"].get(p, 0) for p in pubs), e["hidden"], e["hangs"],
                                                         " | missing: " + ", ".join(e["missing"]) if e["missing"] else ""))
    L.append("")
    L.append("BY KIND, both publishers: right of HIS marks (his first losses / hanging) + OUR extra marks (first / hanging)")
    kinds = collections.defaultdict(collections.Counter)
    for x in led["right"]:
        kinds[x["kind"]][x["publisher"] + "_r"] += 1
    for x in rows:
        kinds[x["kind"]][x["publisher"] + ("_e" if x.get("who") == "ours-extra" else "") + ("_f" if x.get("first_loss") else "_h")] += 1
    L.append("  %-10s %s" % ("kind", "  ".join("%-38s" % p for p in pubs)))
    for k in sorted(kinds, key=lambda k: -sum(v for kk, v in kinds[k].items() if not kk.endswith("_r"))):
        c = kinds[k]
        L.append("  %-10s %s" % (k, "  ".join("%-38s" % ("%d of %d (%d / %d) + %d / %d" % (
            c[p + "_r"], c[p + "_r"] + c[p + "_f"] + c[p + "_h"], c[p + "_f"], c[p + "_h"], c[p + "_e_f"], c[p + "_e_h"])) for p in pubs)))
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


CSV_COLS = ("plate", "page", "where", "kind", "bt_kind", "sub", "his", "ours", "verdict", "seen", "first_loss", "who", "hanging", "stage", "reader",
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
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "companion":
        cp = argparse.ArgumentParser(prog="loss_ledger companion", description=make_companion.__doc__.split("\n")[0])
        cp.add_argument("--pages", required=True, help="PLATE:PAGE[,PLATE:PAGE...] (lane_report plates; litolff = the full-size scan), e.g. litolff:2,brahms:1")
        cp.add_argument("--root", default=None, help="a scratch root instead of the shared baselines (a proof; lifts the main-commit rule)")
        cp.add_argument("--like", default=None, help="with --root: the saved baseline commit whose tag and cell map to copy")
        c = cp.parse_args(argv[1:])
        make_companion(c.pages, pathlib.Path(c.root) if c.root else None, c.like)
        return 0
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
