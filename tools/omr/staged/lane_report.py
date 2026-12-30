"""ROADMAP 2.188 -- THE ONE SHARED LANE REPORT (docs/measuring.md §0, Sean 2026-10-21).

    python3 -m tools.omr.staged.lane_report --flag OMR_X [--flag OMR_Y=2] [--plates litolff,brahms]
                                            [--from auto|adjudicate|gather] --out DIR
    python3 -m tools.omr.staged.lane_report sample [--force]     # (re)draw the frozen sample; the committed
                                                                  # benchmarks/lane-report/sample.json is the truth

What it does, on the FROZEN PAGE SAMPLE (about 8 pages per plate, drawn once at random, seed in the file):

  1. runs the tree OFF and ON through EXPORT on those pages -- the same tree, same inputs, one fresh process per
     (plate, arm) so an import-time flag read cannot hide a difference;
  2. prints per plate what changed in the EXPORTED MusicXML, by kind (gained / lost / changed), red bars, and an
     OFF-reproduces-the-record control;
  3. scores Sean's judged answers (tools.omr.staged.judged) OFF and ON and lists every right -> wrong;
  4. writes a 12-tile blind sheet (about 9 drawn at random from the changed symbols, stratified by kind, about 3
     unchanged controls), a NEUTRAL ORANGE box, one sheet PNG + single tiles, the key in a separate JSON.

WHICH STAGE IS RE-RUN. `--from adjudicate` (the default for a flag read in ADJUDICATE..EXPORT) replays the saved
GATHER rows of the 20261020-night record (sliced per page, streamed) through ADJUDICATE, GROUPS, EVALUATE, INFER, the
second EVALUATE and EXPORT. A flag that acts in GATHER cannot show there (the saved rows ARE the gather): `--from
auto` finds the flag's name in the GATHER modules and re-gathers those pages for both arms (the detector, minutes
per page) -- and REFUSES `--from adjudicate` for such a flag rather than report a clean zero (CLAUDE rule 7).

WHAT "THE EXPORTED FILE" MEANS HERE. The MusicXML `export.to_musicxml` writes, parsed: every written note / rest
(with the glyph key it was written from, so it has a place on the page), and on each note its accidental, dots,
flag (a value shorter than a quarter with no beam), beam, tie, slur, articulation, fermata, ornament, tuplet, blue
GUESSED mark; plus the directions (dynamics, words, wedges) and the clef/key/time in force. Two arms' notes are
paired by page position (a chord member has its own box), never by list order.

THE SHARED OFF READING (ROADMAP 2.328). `--make-baseline --from gather --cell-map master` reads the OFF arm alone on a clean main commit
and saves it (library/_shared-records/sample-baselines/<commit>/<plate>/); `--baseline shared --check-page [PLATE:]N` reads only the ON arm
and compares against it -- but only if the commit is an ancestor of this branch, no later main commit touching tools/omr is merged in, the
page list / plate / tag / cell map / OMR_* env match exactly, every file is there, and this tree's own flag-off reading of the check page equals
the shared one. Otherwise REFUSED, loudly in the report, and the OFF arm is read as without it. docs/measuring.md §0 "shared OFF reading".

THE CONTROLS THAT CAN FAIL. `--allow-unknown-flag` is needed for a flag the tree does not mention (so a typo cannot
report a clean zero). The OFF arm's duration / rest verdicts are compared with the saved record's own; a mismatch is
printed LOUDLY. The tracing of glyph keys into the XML raises when the note count disagrees (`TraceMismatch`).
"""
from __future__ import annotations

import argparse
import collections
import contextlib
import json
import os
import pathlib
import random
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from fractions import Fraction
from typing import Any, Dict, Iterable, Iterator, List, Optional, Sequence, Tuple

from tools.omr.staged import counter_kinds as _CK     # ROADMAP 2.440
from tools.omr.staged import red_bar_reasons as _RBR     # ROADMAP 2.464
from tools.omr.staged import bar_truth as _BT     # ROADMAP 2.475: Sean's answered bars, by place, pitch included

DERIVED_CHECK = False
ROOT = pathlib.Path(__file__).resolve().parents[3]
SAMPLE_PATH = pathlib.Path(os.environ.get("LANE_REPORT_SAMPLE") or ROOT / "benchmarks" / "lane-report" / "sample.json")  # env: a one-page control (2.189)
LIB = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library")
RECORDS = LIB / "_shared-records"
DETECTOR_CACHE: Optional[pathlib.Path] = RECORDS / "detector-cache"      # ROADMAP 2.189: OFF and ON share it; None = no cache
CELL_MAP: Optional[pathlib.Path] = None     # ROADMAP 2.231: --cell-map DIR = both gather arms LOAD the master's cells; None = cut fresh
CELL_MAP_ROOT = RECORDS / "cell-maps"
LOCK = RECORDS / ".record-load.lock"
ORANGE = (255, 140, 0)
#: The night record the frozen sample replays by default (ROADMAP 2.244: it was 20261020-night, and every lane had to
#: remember `--tag 20261029-night`). Move it when Sean's overnight lands a newer one; `benchmarks/lane-report/sample.json`
#: `record_tag` must say the same (a test holds them together).
DEFAULT_TAG = "20261029-night"

#: The acceptance scan plates (docs/measuring.md §1). `unit` = one staff space in px at 600 dpi (tile window and the
#: pairing tolerance). `edition` = the scan the plate IS (a slice, record or saved baseline of another scan is refused);
#: `truth_plate` / `judged_doc` = the plate's name in `bar_truth` and `judged` (his answered bars and tiles ON THIS SCAN);
#: `slices` = the folder name of its per-page slices (never the name an older scan's slices sit under); `default_tag` = the
#: night this plate replays when the run uses `DEFAULT_TAG` (no `--tag` given).
#: ROADMAP 2.689 (Sean 2026-12-26: "Drop it entirely"): the `litolff` plate is the FULL-SIZE Litolff scan imslp575951 -- the
#: same engraving as the pocket scan imslp984073 it replaced, page for page (full-size pdf page N = pocket page N+1). Its
#: unit is MEASURED on that scan: the median staff space of the 331 staves of the 20261226-night record is 30.75 px (the
#: pocket scan's was 15.75). The pocket scan is not read, gathered or used as a control anywhere.
PLATES: Dict[str, Dict[str, Any]] = {
    "litolff": dict(id="beethoven5-litolff-fullsize", record="beethoven5-litolff-fullsize-mvt1-whole-{tag}.record.json", unit=30.75,
                    pdf="editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf",
                    edition="imslp575951", truth_plate="litolff-fullsize", judged_doc="litolff-fullsize", slices="litolff-fullsize",
                    default_tag="20261226-night"),
    "brahms": dict(id="brahms1-breitkopf", record="brahms1-breitkopf-mvt1-whole-{tag}.record.json", unit=32.0,
                   pdf="editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf",
                   edition="imslp317803", truth_plate="brahms", judged_doc="brahms"),
}
#: ROADMAP 2.689: the scan a saved baseline manifest WITHOUT an `edition` was read on (every manifest before 2.689). A
#: pocket-Litolff baseline is refused by name, never compared with a full-size reading.
LEGACY_EDITION = {"litolff": "imslp984073", "brahms": "imslp317803"}
POCKET_LITOLFF = "imslp984073"
POCKET_REFUSAL = ("read on the POCKET Litolff scan (imslp984073), which is dropped (Sean 2026-12-26: \"Drop it entirely\"; ROADMAP 2.689): "
                  "the litolff plate is now the full-size scan imslp575951, and a reading of one scan is never compared with the other")


def night_of(plate: str, tag: str) -> str:
    """The night record `plate` replays for the run's `tag`: the plate's own `default_tag` when the run uses `DEFAULT_TAG`
    (ROADMAP 2.689: the full-size Litolff has no 20261029 night), else `tag` as given."""
    if tag == DEFAULT_TAG and PLATES.get(plate, {}).get("default_tag"):
        return PLATES[plate]["default_tag"]
    return tag


def truth_plate(plate: str) -> str:
    """The plate's name in `bar_truth` (his answered bars on THIS scan)."""
    return PLATES.get(plate, {}).get("truth_plate", plate)


def judged_doc(plate: str) -> str:
    """The plate's document name in `judged` (his judged tiles on THIS scan; ROADMAP 2.689: carried by place for Litolff)."""
    return PLATES.get(plate, {}).get("judged_doc", plate)


def slices_name(plate: str) -> str:
    return PLATES.get(plate, {}).get("slices", plate)


def edition_of_rows(observations: Iterable[dict]) -> Optional[str]:
    """The IMSLP edition (`imslpNNN`) a record's `document_identity` row names, or None."""
    for o in observations:
        if o.get("quantity") == "document_identity":
            m = re.search(r"imslp\d+", str((o.get("detail") or {}).get("edition_path") or ""))
            if m:
                return m.group(0)
    return None


def check_edition(plate: str, observations: Iterable[dict], where: str) -> None:
    """ROADMAP 2.689: a slice or record of another scan than the plate's own RAISES, in plain words (never a silent cross-scan compare)."""
    want = PLATES.get(plate, {}).get("edition")
    got = edition_of_rows(observations)
    if want and got and got != want:
        if got == POCKET_LITOLFF:
            raise SystemExit("%s was %s." % (where, POCKET_REFUSAL))
        raise SystemExit("%s is a reading of %s, not of the %s plate's scan %s" % (where, got, plate, want))
#: Stored verdicts kept in a slice: the control (OFF vs the record) and Sean's judged answers read these.
STORED_QUANTITIES = ("duration", "rest_is_not_a_rest", "notehead_is_not_a_notehead", "unboxed_ink_is_a_rest",
                     "notehead_is_an_eighth_rest", "arc_kind")
#: Verdict quantities an arm saves in full next to its MusicXML (`<plate>.<arm>.extra.json`) -- not scored, read by a lane's own per-item readout.
EXTRA_QUANTITIES = ("page_arc_binding",)
#: ROADMAP 2.601 round 2: the reads the loss ledger needs to name where a mark was first lost, kept LEAN in the arm's
#: mini-record under `lean_reads` (after every older key, so a reader of `observations` / `verdicts` sees the same bytes):
#: every verdict, observation and abstention of these quantities on the counted pages, without its evidence lists.
LEAN_GROUPS: Dict[str, Tuple[str, ...]] = {
    "accidental": ("accidental", "accidental_owner", "accidental_is_not_an_accidental", "accidental_staff_position"),
    "pitch": ("notehead_staff_position", "notehead_position", "pitch"),
    "mark_reading": ("dynamic", "direction", "dynamic_is_not_a_dynamic", "dynamic_letter", "wedge_box",
                     "wedge_anchor"),   # 2.601 r4: where a read wedge was bound / why it was not (Probe I)
    "words": ("direction_word",),
    "ink_reads": ("ink", "head_ink", "cell_ink_pieces", "unboxed_rest_shape", "empty_bar_rest_search"),
    "arc_trace": ("page_arc", "page_span", "system_arc"),
    "articulation": ("dot_role", "fermata_owner", "note_mark", "note_mark_binding"),   # the last two: ROADMAP 2.719 (none filed with its switch off)
    "slash": ("stem_slash", "tremolo_binding"),   # 2.601 r4: the binder's page verdict (Probe I)
    "clef": ("clef",),
    "rest_refusal": ("rest_is_not_a_rest",),
}
LEAN_QUANTITIES = frozenset(q for qs in LEAN_GROUPS.values() for q in qs)
#: The evidence lists a lean read drops (they name other rows; the ledger never follows them).
LEAN_DROP = ("considered", "used", "correlated", "basis", "excluded", "basis_from")
#: A detail value longer than this (as JSON) is dropped and its name listed under `detail["_dropped"]`.
LEAN_DETAIL_CHARS = 400
#: Detail keys kept whole whatever their length (ROADMAP 2.601 r4): the binder's per-stem list is the only record of which stem a slash bound to, or why not.
LEAN_DETAIL_WHOLE = {"tremolo_binding": ("stems",), "note_mark_binding": ("marks",)}      # the second: ROADMAP 2.719
#: Modules whose code runs in GATHER: a flag named in one of them cannot show in an ADJUDICATE-only replay.
GATHER_MODULES = ("gather.py", "positions.py", "arcs_system.py", "detector_views.py", "second_hollow.py",
                  "stem_end_heads.py", "legacy.py", "page_marks.py", "page_owner.py", "barline_columns.py", "page_strokes.py", "page_heads.py",
                  "page_accidental_ink.py", "head_ink.py")
SHORT = ("eighth", "16th", "32nd", "64th", "128th")
#: kinds, in print order. Hosts are the written notes/rests; the rest hang off a note or a bar.
KIND_ORDER = ("note", "rest", "accidental", "dot", "flag", "beam", "tie", "slur", "articulation", "fermata",
              "ornament", "tuplet", "value", "pitch", "blue", "dynamic", "wedge", "words", "clef", "key", "time")
LOCATED_KINDS = frozenset(KIND_ORDER) - {"clef", "key", "time"}


class TraceMismatch(RuntimeError):
    """The XML holds a different number of notes than the events it was written from."""


# ───────────────────────────── 1. the frozen sample ─────────────────────────────

def page_of(subject: Optional[str]) -> Optional[int]:
    """The page a row belongs to, from its subject key; None for a document-level row (kept in every slice)."""
    p = (subject or "").split("/")
    if len(p) >= 2 and p[0] in ("glyph", "cell", "staff", "system", "mark", "page", "mg", "measure") \
            and p[1].lstrip("-").isdigit():
        return int(p[1])
    return None


@contextlib.contextmanager
def record_lock(path: pathlib.Path = LOCK) -> Iterator[None]:
    """One big-record reader at a time on the box (the same lock the probes use)."""
    while True:
        try:
            os.mkdir(path)
            break
        except FileExistsError:
            time.sleep(10)
    try:
        yield
    finally:
        os.rmdir(path)


def record_path(plate: str, tag: str) -> pathlib.Path:
    return RECORDS / PLATES[plate]["record"].format(tag=night_of(plate, tag))


def draw_sample(candidates: Dict[str, List[int]], seed: int, n: int) -> Dict[str, List[int]]:
    """`n` pages per plate, at random, from the sorted candidates; one `Random(seed)` walked plate by plate in
    PLATES order. Nothing is excluded by hand."""
    rng = random.Random(seed)
    out: Dict[str, List[int]] = {}
    for plate in PLATES:
        cands = sorted(candidates[plate])
        out[plate] = sorted(rng.sample(cands, min(n, len(cands))))
    return out


def candidate_pages(plate: str, tag: str) -> List[int]:
    """Every page the record holds staves for (one streamed pass over the observations; ~seconds)."""
    from .judged import iter_array
    pages = set()
    for o in iter_array(record_path(plate, tag), "observations"):
        if o.get("quantity") == "staff_lines":
            pg = page_of(o.get("subject"))
            if pg is not None:
                pages.add(pg)
    return sorted(pages)


def make_sample(seed: int = 2188, n: int = 8, tag: str = DEFAULT_TAG) -> Dict[str, Any]:
    cands = {p: candidate_pages(p, tag) for p in PLATES}
    pages = draw_sample(cands, seed, n)
    return {
        "what": "ROADMAP 2.188 frozen page sample (docs/measuring.md §0): pages drawn ONCE at random from every page of "
                "the record that holds staves; nothing excluded by hand. Re-draw only by Sean's word (`sample --force`).",
        "seed": seed, "n_per_plate": n, "record_tag": tag,
        "method": "random.Random(seed); for plate in (litolff, brahms): sorted(rng.sample(sorted(candidates), n))",
        "context": "each plate also loads its OPENING page (the first candidate): the meter / key / clef printed there are "
                   "inherited by every later bar (a change HOLDS until the printed return), and a slice without it cannot "
                   "size a whole rest. Context pages are loaded but never counted.",
        "plates": {p: {"candidates": cands[p], "pages": pages[p], "context_pages": [cands[p][0]]} for p in PLATES},
    }


def loaded_pages(sample: Dict[str, Any], plate: str) -> List[int]:
    """The sample pages plus the plate's context page(s): what a slice holds."""
    pl = sample["plates"][plate]
    return sorted(set(pl["pages"]) | set(pl.get("context_pages") or ()))


def load_sample(path: pathlib.Path = SAMPLE_PATH) -> Dict[str, Any]:
    return json.loads(path.read_text())


def check_tag(tag: str, plates: Sequence[str], sample: Dict[str, Any]) -> None:
    """ROADMAP 2.244: a stale tag RAISES. `tag` must name, for every plate, the night record (or an already cut slice dir that
    holds every page the sample loads); a lane that forgot `--tag` once replayed a month-old night against today's tree."""
    if os.path.isdir(tag):
        return
    for p in plates:
        if record_path(p, tag).exists():
            continue
        try:
            if _complete(keyed_slice_dir(p, loaded_pages(sample, p), tag)):
                continue
        except OSError:
            pass
        stamp = slice_dir(p, tag) / "stamp.json"
        if stamp.exists() and set(loaded_pages(sample, p)) <= set(json.loads(stamp.read_text()).get("pages", ())):
            continue
        raise SystemExit("tag %r: no night record %s and no slice dir %s holding the sample's pages for %s -- a stale or mistyped "
                         "--tag (default %s)" % (tag, record_path(p, tag).name, slice_dir(p, tag).name, p, DEFAULT_TAG))


# ───────────────────────────── 2. per-page slices ─────────────────────────────

def slice_dir(plate: str, tag: str) -> pathlib.Path:
    """The per-page slices of the night record `tag`; or, when `tag` is an existing DIRECTORY (2.190), that directory's `<plate>/` slices as built."""
    if os.path.isdir(tag):
        return pathlib.Path(tag) / slices_name(plate)
    return RECORDS / ("lane-report-slices-%s" % night_of(plate, tag)) / slices_name(plate)


KEEP_KEYED_SLICES = 6           # keyed slices kept per (tag, plate); older ones go only when idle for SLICE_IDLE_S
SLICE_IDLE_S = 12 * 3600


def _slice_stamp(plate: str, pages: Sequence[int], tag: str) -> Dict[str, Any]:
    st = record_path(plate, tag).stat()
    return {"pages": sorted(pages), "size": st.st_size, "mtime": int(st.st_mtime)}


def keyed_slice_dir(plate: str, pages: Sequence[int], tag: str) -> pathlib.Path:
    """A slice named by the facts its stamp holds (plate, page list, record size and mtime): two runs with different page
    lists get two folders and never read each other's half. Sits beside the old-layout `slice_dir`, never inside it."""
    import hashlib
    stamp = _slice_stamp(plate, pages, tag)
    h = hashlib.sha1(json.dumps([plate, stamp], sort_keys=True).encode()).hexdigest()[:12]
    return slice_dir(plate, tag).parent / ("%s-keyed" % slices_name(plate)) / h


def _complete(d: pathlib.Path) -> bool:
    return (d / "stamp.json").exists()


def sample_slice_dir(plate: str, tag: str) -> pathlib.Path:
    """Where a lane-report process reads the plate's slices: the keyed slice of THIS run's sample pages when it exists, else
    the old-layout `slice_dir` (an arm process computes the same page list its parent cut)."""
    if os.path.isdir(tag):
        return slice_dir(plate, tag)
    try:
        k = keyed_slice_dir(plate, loaded_pages(load_sample(), plate), tag)
        if _complete(k):
            return k
    except (OSError, KeyError, ValueError):
        pass
    return slice_dir(plate, tag)


def _prune_keyed(parent: pathlib.Path, keep: pathlib.Path, now: Optional[float] = None) -> None:
    """More than KEEP_KEYED_SLICES keyed slices: remove the least recently used ones idle for SLICE_IDLE_S (a running run touches
    its slice's stamp on every use); abandoned `.tmp-*` builds older than that go too. Never `keep`."""
    import shutil
    now = time.time() if now is None else now
    for t in parent.glob(".tmp-*"):
        if now - t.stat().st_mtime > SLICE_IDLE_S:
            shutil.rmtree(t, ignore_errors=True)
    done = sorted((d for d in parent.iterdir() if d.is_dir() and not d.name.startswith(".") and _complete(d)),
                  key=lambda d: (d / "stamp.json").stat().st_mtime)
    for d in done[:max(0, len(done) - KEEP_KEYED_SLICES)]:
        if d != keep and now - (d / "stamp.json").stat().st_mtime > SLICE_IDLE_S:
            shutil.rmtree(d, ignore_errors=True)


def ensure_slices(plate: str, pages: Sequence[int], tag: str, log=print) -> pathlib.Path:
    """The saved night record cut to `pages` (+ every document-level row), in ONE streamed pass per array; reused
    while the page list and the record file are unchanged. Never loads a record whole.
    The slice is keyed by its page list, built in a temp folder beside it and renamed whole: a complete slice is never rewritten
    and a half-built one is never read. An old-layout slice is used only when its stamp matches exactly (and is never touched)."""
    from .judged import iter_array
    if os.path.isdir(tag):      # slices built by hand (2.190 build_slices): used as they stand
        return slice_dir(plate, tag)
    stamp = _slice_stamp(plate, pages, tag)
    k = keyed_slice_dir(plate, pages, tag)
    if _complete(k):
        os.utime(k / "stamp.json")
        return k
    old = slice_dir(plate, tag)
    if _complete(old):
        try:
            if json.loads((old / "stamp.json").read_text()) == stamp:
                return old
        except (OSError, ValueError):
            pass
    rp = record_path(plate, tag)
    k.parent.mkdir(parents=True, exist_ok=True)
    import tempfile
    tmp = pathlib.Path(tempfile.mkdtemp(prefix=".tmp-%s-" % k.name, dir=str(k.parent)))
    keep = set(pages)
    t0 = time.time()
    with record_lock():
        if _complete(k):            # another run built the same slice while we waited for the lock
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)
            return k
        for kind in ("observations", "abstentions", "verdicts"):
            n = 0
            with open(tmp / ("%s.jsonl" % kind), "w") as fh:
                for it in iter_array(rp, kind):
                    if kind == "verdicts" and it.get("quantity") not in STORED_QUANTITIES:
                        continue
                    pg = page_of(it.get("subject"))
                    if pg is None or pg in keep:
                        fh.write(json.dumps(it, default=str) + "\n")
                        n += 1
            log("  slice %s %s: %d rows kept (%.0fs)" % (plate, kind, n, time.time() - t0))
    (tmp / "stamp.json").write_text(json.dumps(stamp))
    try:
        os.rename(tmp, k)           # atomic: the folder is whole or absent
    except OSError:                 # lost a race to an identical build
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
        if not _complete(k):
            raise
    _prune_keyed(k.parent, k)
    return k


def load_slices(d: pathlib.Path) -> Dict[str, List[dict]]:
    out = {}
    for kind in ("observations", "abstentions", "verdicts"):
        with open(d / ("%s.jsonl" % kind)) as fh:
            out[kind] = [json.loads(line) for line in fh]
    return out


# ───────────────────────────── 3. the flag and the stage ─────────────────────────────

def parse_flags(specs: Sequence[str]) -> List[Tuple[str, str, str]]:
    """`NAME` -> (NAME, off "0", on "1"); `NAME=V` -> on V; `NAME=OFFV:ONV` -> both."""
    out = []
    for s in specs:
        name, _, v = s.partition("=")
        off, on = "0", "1"
        if v:
            off, on = (v.split(":", 1) if ":" in v else ("0", v))
        out.append((name.strip(), off, on))
    return out


def flag_homes(flag: str, root: pathlib.Path = ROOT / "tools" / "omr") -> List[str]:
    """Source files (relative to tools/omr) whose text names the flag, tests excluded."""
    hits = []
    for p in sorted(root.rglob("*.py")):
        if "tests" in p.parts or p.name == "lane_report.py":
            continue
        try:
            if flag in p.read_text(errors="ignore"):
                hits.append(str(p.relative_to(root)))
        except OSError:
            pass
    return hits


_ANNOTATE_REACHED: Optional[frozenset] = None


def _annotate_imports(path: pathlib.Path) -> List[str]:
    """The `tools/omr/annotate/` module names a source file imports (`from ..annotate import X`, `from tools.omr.annotate import X`,
    `from tools.omr.annotate.X import ...`, `from .X import ...` inside annotate itself, `import tools.omr.annotate.X`)."""
    import ast
    try:
        tree = ast.parse(path.read_text(errors="ignore"))
    except (OSError, SyntaxError):
        return []
    in_annotate = path.parent.name == "annotate"
    out: List[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            parts = mod.split(".") if mod else []
            if in_annotate and node.level == 1:
                out.extend([parts[0]] if parts else [a.name for a in node.names])
            elif "annotate" in parts:
                rest = parts[parts.index("annotate") + 1:]
                out.extend(rest[:1] if rest else [a.name for a in node.names])
        elif isinstance(node, ast.Import):
            for a in node.names:
                parts = a.name.split(".")
                if "annotate" in parts and parts.index("annotate") + 1 < len(parts):
                    out.append(parts[parts.index("annotate") + 1])
    return out


def annotate_reached_from_gather(root: pathlib.Path = ROOT / "tools" / "omr") -> frozenset:
    """ROADMAP 2.674: the `annotate/*.py` files (relative to tools/omr) that the `staged/` GATHER modules reach by import, followed through
    annotate's own imports. A switch read only in one of them acts in GATHER (a reader GATHER calls), so a replay from ADJUDICATE would
    report a clean zero by construction. Built once per process."""
    global _ANNOTATE_REACHED
    if _ANNOTATE_REACHED is None:
        ann = root / "annotate"
        todo = [n for g in GATHER_MODULES for n in _annotate_imports(root / "staged" / g)]
        seen: set = set()
        while todo:
            n = todo.pop()
            if n in seen or not (ann / (n + ".py")).is_file():
                continue
            seen.add(n)
            todo.extend(_annotate_imports(ann / (n + ".py")))
        _ANNOTATE_REACHED = frozenset("annotate/%s.py" % n for n in seen)
    return _ANNOTATE_REACHED


def acts_in_gather(homes: Iterable[str]) -> bool:
    """A switch acts in GATHER when a home of it is a `staged/` GATHER module, or (ROADMAP 2.674) an `annotate/` reader those modules reach by
    import. The cost, chosen: a switch defined in such a shared module is refused a replay from ADJUDICATE too and needs a gather -- never a
    false clean zero."""
    homes = list(homes)
    if any(pathlib.PurePath(h).name in GATHER_MODULES and "staged" in pathlib.PurePath(h).parts for h in homes):
        return True
    reached = annotate_reached_from_gather()
    return any(pathlib.PurePath(h).as_posix() in reached for h in homes)


def decide_from(requested: str, flags: Sequence[Tuple[str, str, str]], allow_unknown: bool,
                replay_gathered: bool = False) -> Tuple[str, List[str]]:
    """`(from, notes)`. Refuses what would report a clean zero by construction. `replay_gathered` (2.190): the replayed record (`--tag`) was
    GATHERED with the GATHER-side flags already on and those flags are only MEASURING (the OFF arm ignores what they filed), so a flag homed in
    GATHER may be replayed from ADJUDICATE; the claim is the caller's and is printed in the notes."""
    notes: List[str] = []
    gather = False
    for name, _off, _on in flags:
        homes = flag_homes(name)
        if not homes:
            if not allow_unknown:
                raise SystemExit("flag %s is named nowhere in tools/omr: refusing (a typo would report a clean zero). "
                                 "--allow-unknown-flag for the can-it-fail control." % name)
            notes.append("%s: named nowhere in the tree (--allow-unknown-flag)" % name)
            continue
        g = acts_in_gather(homes)
        gather = gather or g
        notes.append("%s: read in %s -> %s" % (name, ", ".join(homes[:4]) + (" ..." if len(homes) > 4 else ""),
                                              "GATHER" if g else "ADJUDICATE..EXPORT"))
    if replay_gathered:
        if requested == "gather":
            raise SystemExit("--replay-gathered replays a record gathered with the flags on: use --from adjudicate (or auto)")
        notes.append("REPLAY OF A RECORD GATHERED WITH THE GATHER-SIDE FLAGS ON (--replay-gathered): the arms differ only in ADJUDICATE..EXPORT")
        return "adjudicate", notes
    if requested == "auto":
        return ("gather" if gather else "adjudicate"), notes
    if requested == "adjudicate" and gather:
        raise SystemExit("a flag that acts in GATHER cannot show in an ADJUDICATE replay of saved GATHER rows (it would "
                         "report a clean zero). Use --from gather (or auto). " + "; ".join(notes))
    return requested, notes


# ───────────────────────────── 4. the traced export ─────────────────────────────

_NOTE_OPEN = re.compile(r"\s*<note[ >]")


@contextlib.contextmanager
def traced_export() -> Iterator[None]:
    """Make `export._measure_events_xml` stamp every `<note>` with `rg="<glyph key>"` -- the written note's own
    notehead / rest key -- so a symbol in the FILE has a place on the PAGE. Raises `TraceMismatch` when the counts
    disagree (the control: a wrapper that mis-aligned would stamp the wrong keys)."""
    from . import export as E
    orig = E._measure_events_xml

    def traced(events, divisions, counters, voice=1, doubled=False):
        out, units = orig(events, divisions, counters, voice=voice, doubled=doubled)
        glyphs: List[Optional[str]] = []
        for ev in events:
            take = None
            if ev.get("kind") == E.UNISON_COPY_KIND:      # ROADMAP 2.323: a not-printed copy is stamped with its printed mark's own key(s)
                take = ev.get("take")
                ev = ev["of"]
            if ev.get("kind") == "rest":
                glyphs.append(ev.get("glyph") or (ev.get("rest") or {}).get("glyph"))
            elif take:      # r2: the copy of ONE head of a two-note chord, in the order `_unison_copy_lines` writes it
                heads = E._chord_head_order(ev)
                glyphs.extend(h.get("glyph") for h in (heads[:1] if take == "lower" else heads[-1:]))
            else:
                glyphs.extend(h.get("glyph") for h in (ev.get("noteheads") or []))
        idx = [i for i, s in enumerate(out) if _NOTE_OPEN.match(s)]
        if len(idx) != len(glyphs):
            raise TraceMismatch("%d <note> elements vs %d events' heads/rests" % (len(idx), len(glyphs)))
        for i, g in zip(idx, glyphs):
            if g:
                out[i] = out[i].replace("<note", '<note rg="%s"' % g, 1)
        return out, units

    E._measure_events_xml = traced
    try:
        yield
    finally:
        E._measure_events_xml = orig


def glyph_boxes(observations: Iterable[dict]) -> Dict[str, dict]:
    """`{glyph key: {page, box, cls}}`: the page box of every glyph key -- the `glyph_box` row (the detector's box) first;
    a key with none (the unboxed ink a rest was read off, key index >= 350000) takes the first row of any quantity
    that carries a `bbox_page_px` (the ink cluster GATHER measured)."""
    out: Dict[str, dict] = {}
    spare: Dict[str, dict] = {}
    for o in observations:
        sub = o.get("subject") or ""
        if not sub.startswith("glyph/"):
            continue
        b = (o.get("detail") or {}).get("bbox_page_px")
        if not (isinstance(b, list) and len(b) == 4):
            continue
        v = o.get("value")
        rec = dict(page=page_of(sub), box=[float(x) for x in b], cls=(v[0] if isinstance(v, list) and v else None))
        if o.get("quantity") == "glyph_box":
            out.setdefault(sub, rec)
        else:
            spare.setdefault(sub, rec)
    for k, v in spare.items():
        out.setdefault(k, v)
    return out


def own_direction_box(d: dict, boxes: Dict[str, dict]) -> Optional[list]:
    """ROADMAP 2.215: the box of a direction's OWN ink, not its host note's (2.213 tiles 1, 2, 3, 9, 11 boxed a note and
    never showed the change). A dynamic is the union of the `dynamic*` glyphs of the host's cell whose letters spell its
    value; our own bar-check words ("does not add up...") have no ink on the page, so no box (no tile); other words
    have no glyph of their own in the record, so the host box stands and the item is marked `box_is_host`."""
    if d.get("kind") == "words" and str(d.get("value", "")).startswith("does not add up"):
        d["no_ink"] = True
        return None
    rg = d.get("rg") or ""
    if d.get("kind") == "dynamic":
        pre = "/".join(rg.split("/")[:5]) + "/"
        want = str(d.get("value", "")).lower()
        got = [b for k, b in boxes.items() if k.startswith(pre) and (b.get("cls") or "").startswith("dynamic")
               and (b["cls"][7:].lower() in want) and b["page"] == d.get("page")]
        if got and "".join(sorted(b["cls"][7:].lower() for b in got)) == "".join(sorted(want)):
            return [min(b["box"][0] for b in got), min(b["box"][1] for b in got),
                    max(b["box"][2] for b in got), max(b["box"][3] for b in got)]
    if d.get("kind") in ("words", "dynamic"):
        d["box_is_host"] = True
    return d.get("box")


_LONG_TYPES = ("whole", "half")


def printed_type(el: "ET.Element") -> str:
    """ROADMAP 2.455: the value a written note's OWN head shows, from its `<type>` and `<notehead filled>`.

    A note of a string chord reprinted as printed (2.449, `_string_chord_reprint`) is written on the chord's `<type>` with
    `<notehead filled="yes">` where its printed head is black: a black head on a whole or a half is the quarter head it is printed with,
    not the half the `<type>` says. Read from `<type>` alone, the counters showed such a note as "value changed half (was quarter)".
    Every other note is its `<type>`. The file holds no more than that: a black head says "a quarter or shorter", and the head's own shape
    on a half or a whole is the quarter's (a shorter note shows its flag or beam, which the note keeps); a hollow head shorter than the chord
    (a half under a whole) carries no mark, so it reads as the chord's type. Reads the file, changes no byte of it."""
    typ = el.findtext("type") or "?"
    nh = el.find("notehead")
    if nh is not None and nh.get("filled") == "yes" and typ in _LONG_TYPES and el.find("rest") is None:
        return "quarter"
    return typ


def parse_symbols(xml: str, boxes: Dict[str, dict]) -> Dict[str, Any]:
    """The written file as symbols: `hosts` (notes / rests with their sub-marks), `loose` (directions anchored to the
    next note, and attributes) -- each with page and centre where the glyph key gives one."""
    root = ET.fromstring(xml)
    hosts: List[dict] = []
    loose: List[dict] = []
    unprinted: List[dict] = []      # ROADMAP 2.323: notes / rests written print-object="no"
    forwards = [0]                  # ROADMAP 2.323: `<forward>` elements written
    divisions = 1

    def place(rg: Optional[str]) -> Tuple[Optional[int], Optional[float], Optional[float], Optional[list]]:
        b = boxes.get(rg or "")
        if not b:
            return None, None, None, None
        bx = b["box"]
        return b["page"], (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2, bx

    for part in root.iter("part"):
        pid = part.get("id")
        for m in part.findall("measure"):
            mnum = m.get("number")
            pending: List[dict] = []
            pos, last_onset = 0, 0      # ROADMAP 2.211: the written onset, in divisions, of each note
            for el in m:
                tag = el.tag
                if tag == "backup":
                    pos -= int(el.findtext("duration") or 0)
                elif tag == "forward":
                    pos += int(el.findtext("duration") or 0)
                    forwards[0] += 1
                if tag == "attributes":
                    if el.findtext("divisions"):
                        divisions = int(el.findtext("divisions"))
                    for c in el.findall("clef"):
                        loose.append(dict(kind="clef", part=pid, measure=mnum, value="%s%s" % (c.findtext("sign"), c.findtext("line"))))
                    for c in el.findall("key"):
                        loose.append(dict(kind="key", part=pid, measure=mnum, value=c.findtext("fifths")))
                    for c in el.findall("time"):
                        loose.append(dict(kind="time", part=pid, measure=mnum, value="%s/%s" % (c.findtext("beats"), c.findtext("beat-type"))))
                elif tag == "direction":
                    for dt in el.findall("direction-type"):
                        for d in dt.findall("dynamics"):
                            for c in d:
                                pending.append(dict(kind="dynamic", part=pid, measure=mnum, value=c.tag))
                        for w in dt.findall("words"):
                            if (w.text or "").strip():
                                pending.append(dict(kind="words", part=pid, measure=mnum, value=w.text.strip()))
                        for w in dt.findall("wedge"):
                            if w.get("type") != "stop":
                                pending.append(dict(kind="wedge", part=pid, measure=mnum, value=w.get("type")))
                        for w in dt.findall("other-direction"):
                            txt = (w.text or "").strip()
                            if txt and not txt.startswith("reengrave:guessed"):
                                pending.append(dict(kind="words", part=pid, measure=mnum, value=txt))
                elif tag == "note":
                    rg = el.get("rg")
                    if el.find("chord") is not None:
                        onset_div = last_onset
                    else:
                        onset_div = last_onset = pos
                        if el.find("grace") is None:
                            pos += int(el.findtext("duration") or 0)
                    if el.get("print-object") == "no":
                        # ROADMAP 2.323: a unison's second copy is the SAME mark as the printed one -- not a note or rest of the page, so it is
                        # never gained or lost; counted apart (`unprinted`), its time already advanced above
                        unprinted.append(dict(kind=("rest" if el.find("rest") is not None else "note"), page=place(rg)[0], part=pid, measure=mnum,
                                              rg=rg, voice=el.findtext("voice"), box=place(rg)[3]))
                        continue
                    onset = str(Fraction(onset_div, divisions))
                    pg, cx, cy, bx = place(rg)
                    is_rest = el.find("rest") is not None
                    notations = el.find("notations")
                    sub: Dict[str, List[str]] = collections.defaultdict(list)
                    acc = el.findtext("accidental")
                    if acc:
                        sub["accidental"].append(acc)
                    sub["dot"].extend(["."] * len(el.findall("dot")))
                    xml_type = el.findtext("type") or "?"
                    typ = printed_type(el)
                    beams = [b.text for b in el.findall("beam")]
                    if beams:
                        sub["beam"].append("/".join(beams))
                    elif xml_type in SHORT and not is_rest:
                        sub["flag"].append(xml_type)
                    for t in el.findall("tie"):
                        sub["tie"].append(t.get("type"))
                    tm = el.find("time-modification")
                    if tm is not None:
                        sub["tuplet"].append("%s:%s" % (tm.findtext("actual-notes"), tm.findtext("normal-notes")))
                    guessed = el.get("color") is not None
                    if notations is not None:
                        for s in notations.findall("slur"):
                            sub["slur"].append(s.get("type"))
                        for a in notations.findall("articulations"):
                            for c in a:
                                sub["articulation"].append(c.tag)
                        for _f in notations.findall("fermata"):
                            sub["fermata"].append("fermata")
                        for o in notations.findall("ornaments"):
                            for c in o:
                                sub["ornament"].append(c.tag)
                    pitch = None
                    p = el.find("pitch")
                    if p is not None:
                        pitch = "%s%s%s" % (p.findtext("step"), p.findtext("alter") or "", p.findtext("octave"))
                    kind = "rest" if is_rest else "note"
                    if pg is None:
                        # written, but not from a glyph with a box on the page (padding rests, unread-bar gaps): it has
                        # no place, so it is counted per bar like a direction, never paired by position
                        loose.append(dict(kind=kind, part=pid, measure=mnum, value="%s %s" % (typ, pitch or "")))
                        for d in pending:
                            loose.append(d)
                        pending = []
                        continue
                    hosts.append(dict(kind=kind, part=pid, measure=mnum, rg=rg, page=pg, cx=cx, cy=cy,
                                      box=bx, type=typ, pitch=pitch, blue=guessed, sub=dict(sub),
                                      chord=el.find("chord") is not None, onset=onset, voice=el.findtext("voice")))
                    for d in pending:
                        d.update(page=pg, cx=cx, cy=cy, box=bx, rg=rg)
                        ob = own_direction_box(d, boxes)
                        if ob is not bx:
                            d["box"] = ob
                            if ob:
                                d["cx"], d["cy"] = (ob[0] + ob[2]) / 2, (ob[1] + ob[3]) / 2
                        loose.append(d)
                    pending = []
            for d in pending:      # a direction with no note after it in its bar: counted, no place on the page
                loose.append(d)
    names = {sp.get("id"): sp.findtext("part-name") for sp in root.iter("score-part")}
    return dict(hosts=hosts, loose=loose, unprinted=unprinted, forwards=forwards[0], part_names=names)


# ───────────────────────────── 5. the arm worker ─────────────────────────────

def _live(verdicts: Iterable[dict], quantities: Sequence[str]) -> Dict[Tuple[str, str], dict]:
    chains: Dict[Tuple[str, str], List[dict]] = collections.defaultdict(list)
    for v in verdicts:
        if v["quantity"] in quantities and str(v["subject"]).startswith("glyph/"):
            chains[(v["subject"], v["quantity"])].append(v)
    out = {}
    for k, ch in chains.items():
        sup = {x.get("supersedes") for x in ch if x.get("supersedes")}
        out[k] = ([x for x in ch if x["id"] not in sup] or ch)[-1]
    return out


def _count(x: Any) -> Any:
    """A report figure that is an int, or a dict carrying its count as `n`."""
    return x.get("n") if isinstance(x, dict) else x


_ROW_ID = re.compile(r"\b(?:obs|abs|ver):\d+")


def _brief(v: dict) -> list:
    """What a verdict SAYS, with row ids blanked (a slice renumbers its rows densely, so `shared_stem: obs:064845` and
    `obs:048953` name the same stem)."""
    return [v.get("outcome"), _ROW_ID.sub("ID", json.dumps(v.get("value"), sort_keys=True, default=str)), v.get("reason")]


def reparse_arm(plate: str, arm: str, tag: str, work: pathlib.Path, count_pages: Sequence[int]) -> Dict[str, Any]:
    """Development convenience (`--reuse`): re-read an arm's saved MusicXML with the CURRENT parser; the verdict-side
    numbers (control, red bars) are kept from the arm's own run."""
    old = json.loads((work / ("%s.%s.symbols.json" % (plate, arm))).read_text())
    rec = load_slices(sample_slice_dir(plate, tag))
    sym = parse_symbols((work / ("%s.%s.musicxml" % (plate, arm))).read_text(), glyph_boxes(rec["observations"]))
    cp = set(count_pages)
    old["hosts"] = [h for h in sym["hosts"] if h["page"] is None or h["page"] in cp]
    old["loose"] = [d for d in sym["loose"] if d.get("page") is None or d["page"] in cp]
    return old


def lean_reads(record: Dict[str, Any], pages: Iterable[int]) -> List[Dict[str, Any]]:
    """ROADMAP 2.601 round 2: every row of a `LEAN_QUANTITIES` quantity on `pages` (verdicts, observations, abstentions),
    each tagged `row` = which list it came from, without the `LEAN_DROP` evidence lists, and with any detail value longer
    than `LEAN_DETAIL_CHARS` dropped (its name kept in `detail["_dropped"]`). Reads the record; changes nothing in it."""
    cp = set(pages)
    out: List[Dict[str, Any]] = []
    for row, key in (("observation", "observations"), ("abstention", "abstentions"), ("verdict", "verdicts")):
        for r in record.get(key) or ():
            if r.get("quantity") not in LEAN_QUANTITIES or page_of(r.get("subject")) not in cp:
                continue
            lean = {k: v for k, v in r.items() if k not in LEAN_DROP and k != "detail"}
            lean["row"] = row
            det = r.get("detail")
            if isinstance(det, dict):
                keep: Dict[str, Any] = {}
                dropped: List[str] = []
                for k, v in det.items():
                    if len(json.dumps(v, default=str)) > LEAN_DETAIL_CHARS and k not in LEAN_DETAIL_WHOLE.get(r.get("quantity"), ()):
                        dropped.append(k)
                    else:
                        keep[k] = v
                if dropped:
                    keep["_dropped"] = dropped
                lean["detail"] = keep
            elif det is not None:
                lean["detail"] = det
            out.append(lean)
    return out


def run_arm(plate: str, arm: str, flags: Sequence[Tuple[str, str, str]], mode: str, tag: str,
            work: pathlib.Path, count_pages: Sequence[int], gather_record: Optional[pathlib.Path] = None) -> Dict[str, Any]:
    """One (plate, arm) in THIS process: set the flags, replay or load, export traced, write the arm's files."""
    from . import export as E
    from . import ink_at_export as _ink_end
    from .judged import _QUANTITIES as JQ
    for name, off, on in flags:
        os.environ[name] = on if arm == "on" else off
    t0 = time.time()
    stored: Dict[Tuple[str, str], dict] = {}
    gather_prov: Dict[str, Any] = {}
    if mode == "adjudicate":
        from .review import rerun as RR
        sd = sample_slice_dir(plate, tag)
        rec = load_slices(sd)
        check_edition(plate, rec["observations"], "the slice %s" % sd)      # ROADMAP 2.689: never a pocket slice under the full-size plate
        stored = _live(rec["verdicts"], ("duration", "rest_is_not_a_rest"))
        boxes = glyph_boxes(rec["observations"])
        glyph_obs = [o for o in rec["observations"] if o.get("quantity") == "glyph_box"]
        rec["verdicts"] = []
        log, _ = RR.rebuild_gather(rec)
        RR.run_stages(log)
        result = {"record": log.to_json(), "summary": log.summary()}
        del log
    else:
        from .record_io import load_record
        result = load_record(str(gather_record))
        gather_prov = result.get("provenance") or (result.get("record") or {}).get("provenance") or {}
        if "record" not in result:
            result = {"record": result, "summary": {}}
        obs = result["record"]["observations"]
        check_edition(plate, obs, "the gathered record %s" % gather_record)      # ROADMAP 2.689
        boxes = glyph_boxes(obs)
        glyph_obs = [o for o in obs if o.get("quantity") == "glyph_box"]
    vs = result["record"]["verdicts"]
    t1 = time.time()
    with traced_export():
        xml, report = E.to_musicxml(result)
    sym = parse_symbols(xml, boxes)
    cp = set(count_pages)       # context pages are loaded, never counted
    sym["hosts"] = [h for h in sym["hosts"] if h["page"] is None or h["page"] in cp]
    sym["loose"] = [d for d in sym["loose"] if d.get("page") is None or d["page"] in cp]
    red = report.get("bars_written_red") or {}
    live = {k: v for k, v in _live(vs, ("duration", "rest_is_not_a_rest")).items() if page_of(k[0]) in cp}
    stored = {k: v for k, v in stored.items() if page_of(k[0]) in cp}
    control = None
    if stored:
        same = [k for k, v in stored.items() if k in live and _brief(live[k]) == _brief(v)]
        diff = [k for k in stored if k not in set(same)]
        control = dict(stored=len(stored), same=len(same), differ=len(diff), first_differ=sorted(k[0] for k in diff)[:10])
    mini = {"observations": glyph_obs, "abstentions": [], "verdicts": [v for v in vs if v["quantity"] in JQ]}
    mini["lean_reads"] = lean_reads(result["record"], cp)       # ROADMAP 2.601 r2: last key, so older readers see the same arrays
    work.mkdir(parents=True, exist_ok=True)
    stem = "%s.%s" % (plate, arm)
    (work / (stem + ".musicxml")).write_text(xml)
    from . import layers as _layers       # ROADMAP 2.656 r2: the account of every layer beside the arm's file (`layers moved` compares two of them)
    _layers.write_at_end_of_read(result, report, work / (stem + ".musicxml"))
    extra = [v for v in vs if v["quantity"] in EXTRA_QUANTITIES]
    # ROADMAP 2.274 step 2: the page-arc binding verdicts (per-run status / ends) next to the arm's file, for the per-arc readout.
    # ROADMAP 2.601 r2: written even when empty, so "no arc binding on these pages" is told from "not saved".
    (work / (stem + ".extra.json")).write_text(json.dumps(extra, default=str))
    (work / (stem + ".mini-record.json")).write_text(json.dumps(mini, default=str))
    out = dict(plate=plate, arm=arm, mode=mode, flags=[list(f) for f in flags], hosts=sym["hosts"], loose=sym["loose"],
               red_bars=_count(red.get("bars") if isinstance(red, dict) else red), bars_held_out=_count(report.get("bars_held_out_sum")),
               notes_not_written=report.get("notes_not_written_total"), control=control,
               red_bar_reasons=_RBR.restrict(report["red_bar_reasons"], cp),      # ROADMAP 2.464: unread / red / partial by first-loss reason
               # ROADMAP 2.738 (d): EXPORT's own word for each head or rest box it did not write, and the bar its red word stands in (`loss_ledger.export_reason`)
               export_fates=_ink_end.export_fates(E.filing_of(report), {o["subject"] for o in glyph_obs if page_of(o["subject"]) in cp}),
               # ROADMAP 2.323: not-printed copies (print-object="no", counted on the sample pages) and `<forward>` elements (the whole file)
               unprinted=sym["unprinted"], part_names=sym.get("part_names"),
               unprinted_copies=sum(1 for u in sym["unprinted"] if u["page"] is None or u["page"] in cp), forwards=sym["forwards"],
               unison_counters={k: v for k, v in (report.get("written") or {}).items() if "unison" in k},   # ROADMAP 2.323 r2: whole file, by instrument group
               guess_guard_hits=report.get("guess_guard_hits"),      # ROADMAP 2.412: where a later step met a note already carrying a guess
               blue_marks=xml.count('color="%s"' % E.GUESS_COLOR), seconds=round(time.time() - t0, 1),
               seconds_export=round(time.time() - t1, 1))
    from .one_test import arm_fingerprint     # ROADMAP 2.244: what this arm was built from (a combined run refuses a mix)
    out["fingerprint"] = arm_fingerprint(plate, mode, tag, count_pages, gather_prov, [f[0] for f in flags])
    out["edition"] = PLATES.get(plate, {}).get("edition")       # ROADMAP 2.689: the scan this arm read
    (work / (stem + ".symbols.json")).write_text(json.dumps(out, default=str))
    return out


# ───────────────────────────── 6. the diff (pure counting) ─────────────────────────────

def place_of(h: dict) -> Optional[tuple]:
    """ROADMAP 2.211: where a written note / rest SITS, read from what EXPORT wrote, never from the detector box it was
    written from: `(page, system, staff, cell, part, measure, onset)`. The glyph key `glyph/page/system/staff/cell/n`
    gives the first four (the cell is the bar's cell on that system and staff); the XML gives the bar and the onset in
    it. None when the host has no onset or its key does not parse (then position pairing is the only way)."""
    m = re.match(r"glyph/(\d+)/(\d+)/(\d+)/(\d+)/\d+$", h.get("rg") or "")
    if not m or h.get("onset") is None:
        return None
    return tuple(int(x) for x in m.groups()) + (h.get("part"), h.get("measure"), h.get("onset"))


def pair_by_place(off: Sequence[dict], on: Sequence[dict], same_pitch: bool,
                  skip_i: Iterable[int] = (), skip_j: Iterable[int] = ()) -> Tuple[List[Tuple[int, int]], List[int], List[int]]:
    """Pair two arms' written notes/rests by PLACE, not by box: same place and, if `same_pitch`, the same pitch (a rest is
    its own pitch), one to one, in x order within a tie. `skip_*` are hosts already paired. Returns (pairs, left_off, left_on)."""
    def pk(h):
        return h.get("pitch") or h.get("kind")
    used_i, used_j = set(skip_i), set(skip_j)
    pairs: List[Tuple[int, int]] = []
    groups_off: Dict[tuple, List[int]] = collections.defaultdict(list)
    groups_on: Dict[tuple, List[int]] = collections.defaultdict(list)
    for i, h in enumerate(off):
        pl = place_of(h)
        if pl is not None and i not in used_i:
            groups_off[pl + ((pk(h),) if same_pitch else ())].append(i)
    for j, h in enumerate(on):
        pl = place_of(h)
        if pl is not None and j not in used_j:
            groups_on[pl + ((pk(h),) if same_pitch else ())].append(j)
    for k, a in groups_off.items():
        b = groups_on.get(k)
        if not b:
            continue
        a = sorted(a, key=lambda i: (off[i].get("cx") or 0, off[i].get("cy") or 0))
        b = sorted(b, key=lambda j: (on[j].get("cx") or 0, on[j].get("cy") or 0))
        for i, j in zip(a, b):
            pairs.append((i, j))
            used_i.add(i)
            used_j.add(j)
    return pairs, [i for i in range(len(off)) if i not in used_i], [j for j in range(len(on)) if j not in used_j]


def pair_hosts(off: Sequence[dict], on: Sequence[dict], tol: float) -> Tuple[List[Tuple[int, int]], List[int], List[int]]:
    """Pair two arms' written notes/rests, three rounds (ROADMAP 2.211; a detector box is no identity -- a twin box that
    changes keeper over the same written music must pair and report nothing):
      1. same PLACE (page, system, staff, cell, bar, onset) and same pitch;
      2. what is left, by page position: same page, centres within `tol` px, nearest first (the old rule; it carries a
         note whose onset moved because an earlier note in its bar changed value, a change that is reported on that note);
      3. what is left, same place and a different pitch or kind (a changed pitch at its place reports as one).
    A host with no place and no page position is never paired. Returns (pairs, unmatched_off, unmatched_on)."""
    pairs, lost, gain = pair_by_place(off, on, True)
    cands = []
    by_page: Dict[Any, List[int]] = collections.defaultdict(list)
    for j in gain:
        h = on[j]
        if h.get("page") is not None and h.get("cx") is not None:
            by_page[h["page"]].append(j)
    for i in lost:
        h = off[i]
        if h.get("page") is None or h.get("cx") is None:
            continue
        for j in by_page.get(h["page"], ()):
            g = on[j]
            d = ((h["cx"] - g["cx"]) ** 2 + (h["cy"] - g["cy"]) ** 2) ** 0.5
            if d <= tol:
                cands.append((d, i, j))
    cands.sort()
    used_i, used_j = {i for i, _ in pairs}, {j for _, j in pairs}
    for _d, i, j in cands:
        if i in used_i or j in used_j:
            continue
        used_i.add(i)
        used_j.add(j)
        pairs.append((i, j))
    more, _l, _g = pair_by_place(off, on, False, used_i, used_j)
    pairs += more
    used_i |= {i for i, _ in more}
    used_j |= {j for _, j in more}
    return (pairs, [i for i in range(len(off)) if i not in used_i], [j for j in range(len(on)) if j not in used_j])


def _change(kind: str, side: str, h: dict, **kw) -> dict:
    d = dict(kind=kind, side=side, page=h.get("page"), cx=h.get("cx"), cy=h.get("cy"), box=h.get("box"), rg=h.get("rg"))
    d.update(kw)
    return d


def _same(kind: str, h: dict, value: Any) -> dict:
    return dict(kind=kind, page=h.get("page"), cx=h.get("cx"), cy=h.get("cy"), box=h.get("box"), rg=h.get("rg"), value=value)


def diff_arms(off: Dict[str, Any], on: Dict[str, Any], tol: float) -> Dict[str, Any]:
    """What the exported file gained / lost / changed going OFF -> ON. Pure; the unit tests drive it."""
    changes: List[dict] = []
    same: List[dict] = []                       # unchanged symbols (the controls' pool)
    oh, nh = off["hosts"], on["hosts"]
    pairs, lost_i, gain_j = pair_hosts(oh, nh, tol)

    def whole(h: dict, side: str) -> None:
        changes.append(_change(h["kind"], side, h, value=h.get("type")))
        for k, vals in (h.get("sub") or {}).items():
            for v in vals:
                changes.append(_change(k, side, h, value=v))
        if h.get("blue"):
            changes.append(_change("blue", side, h, value="guessed"))

    for i in lost_i:
        whole(oh[i], "lost")
    for j in gain_j:
        whole(nh[j], "gained")
    for i, j in pairs:
        a, b = oh[i], nh[j]
        if a["kind"] != b["kind"]:
            whole(a, "lost")
            whole(b, "gained")
            continue
        quiet = True
        if a["kind"] == "note" and a["pitch"] != b["pitch"]:
            changes.append(_change("pitch", "changed", b, was=a["pitch"], value=b["pitch"]))
            quiet = False
        if a["type"] != b["type"]:
            changes.append(_change("value", "changed", b, was=a["type"], value=b["type"]))
            quiet = False
        if bool(a["blue"]) != bool(b["blue"]):
            changes.append(_change("blue", "gained" if b["blue"] else "lost", b, value="guessed"))
            quiet = False
        for k in sorted(set(a["sub"]) | set(b["sub"])):
            ca, cb = collections.Counter(a["sub"].get(k, ())), collections.Counter(b["sub"].get(k, ()))
            rem, add = list((ca - cb).elements()), list((cb - ca).elements())
            for r, ad in zip(rem, add):
                changes.append(_change(k, "changed", b, was=r, value=ad))
            for r in rem[len(add):]:
                changes.append(_change(k, "lost", a, value=r))
            for ad in add[len(rem):]:
                changes.append(_change(k, "gained", b, value=ad))
            if rem or add:
                quiet = False
            for v in (cb & ca).elements():
                same.append(_same(k, b, v))
        if quiet:
            same.append(_same(b["kind"], b, b.get("type")))
    # loose symbols (directions, clef/key/time): a multiset per (kind, value, part, measure); a place only if anchored
    def key(d: dict) -> tuple:
        return (d["kind"], d["value"], d["part"], d["measure"])
    lo, ln = collections.defaultdict(list), collections.defaultdict(list)
    for d in off["loose"]:
        lo[key(d)].append(d)
    for d in on["loose"]:
        ln[key(d)].append(d)
    for k in sorted(set(lo) | set(ln), key=str):
        a, b = lo.get(k, []), ln.get(k, [])
        for d in b[len(a):]:
            changes.append(_change(d["kind"], "gained", d, value=d["value"]))
        for d in a[len(b):]:
            changes.append(_change(d["kind"], "lost", d, value=d["value"]))
        for d in b[:len(a)]:
            if d["kind"] in LOCATED_KINDS and d.get("page") is not None:
                same.append(_same(d["kind"], d, d["value"]))
    counts: Dict[str, Dict[str, int]] = {}
    for c in changes:
        counts.setdefault(c["kind"], {"gained": 0, "lost": 0, "changed": 0})[c["side"]] += 1
    return dict(counts=counts, changes=changes, same=same, hosts=(len(oh), len(nh)), paired=len(pairs))


_NAMES = {"note": "notes", "rest": "rests", "accidental": "accidentals", "dot": "dots", "flag": "flags",
          "beam": "beams", "tie": "ties", "slur": "slurs", "articulation": "articulations", "fermata": "fermatas",
          "ornament": "ornaments", "tuplet": "tuplet notes", "value": "note values", "pitch": "pitches",
          "blue": "blue marks", "dynamic": "dynamics", "wedge": "wedges", "words": "words", "clef": "clefs",
          "key": "keys", "time": "meters"}


def control_of(off: Optional[dict], on: Optional[dict]) -> Optional[dict]:
    """The saved record was made at the tree's defaults, so the arm in the DEFAULT state of the flag must reproduce it and
    the other arm is allowed to differ (a landed default-ON flag turned OFF moves the OFF arm). Verdict: `off` / `on`
    reproduces, `both` (identity control), or `neither` (the tree moved: every number below is suspect)."""
    if off is None or on is None:
        return None
    r = "both" if off["differ"] == 0 and on["differ"] == 0 else "off" if off["differ"] == 0 else "on" if on["differ"] == 0 else "neither"
    return dict(reproduces=r, off=off, on=on)


def format_counts(counts: Dict[str, Dict[str, int]]) -> str:
    """`notes +3 -1 ~2 | rests -5 ...` in KIND_ORDER (+ gained, - lost, ~ changed); a plain sentence when empty."""
    parts = []
    for k in KIND_ORDER:
        c = counts.get(k)
        if not c:
            continue
        bits = []
        if c["gained"]:
            bits.append("+%d" % c["gained"])
        if c["lost"]:
            bits.append("-%d" % c["lost"])
        if c["changed"]:
            bits.append("~%d" % c["changed"])
        parts.append("%s %s" % (_NAMES[k], " ".join(bits)))
    return " | ".join(parts) if parts else "NOTHING CHANGED in the exported file"


# ───────────────────────────── 7. judged answers ─────────────────────────────

def judged_moves(off_rec: pathlib.Path, on_rec: pathlib.Path, doc: str,
                 off_hosts: Optional[Sequence[dict]] = None, on_hosts: Optional[Sequence[dict]] = None,
                 index_path: Optional[pathlib.Path] = None) -> Dict[str, Any]:
    """Sean's judged tiles scored against the OFF and the ON mini-records (tools.omr.staged.judged, one scorer). With the
    arms' written hosts, each right->wrong / right->lost is then attached to its PLACE (`by_place`, ROADMAP 2.211)."""
    from . import judged as J
    idx = J.load_index(index_path)
    a = J.score(idx, off_rec, doc)
    b = J.score(idx, on_rec, doc)
    out = compare_judged(a["tiles"], b["tiles"])
    out["matched"] = dict(off=a.get("matched"), on=b.get("matched"))
    if off_hosts is not None and on_hosts is not None:
        subs = {s for k in ("worse", "lost", "unwritten_wrong", "unwritten_right") for r in out.get(k, ()) for s in _subject_list(r["subject"])}
        boxes: Dict[str, Sequence[float]] = {}
        if subs:
            boxes = dict(J.page_boxes(on_rec, subs))
            for s_, b_ in J.page_boxes(off_rec, subs).items():
                boxes.setdefault(s_, b_)
        out = by_place(out, boxes, off_hosts, on_hosts)
        out = invented_moves(out, idx, doc, boxes, off_hosts, on_hosts)
        out = written_moves(out, idx, doc, J.page_boxes, (off_rec, on_rec), off_hosts, on_hosts)
    return out


_TYPE_BEATS = {"whole": 4.0, "half": 2.0, "quarter": 1.0, "eighth": 0.5, "16th": 0.25, "32nd": 0.125, "64th": 0.0625}


def written_beats(h: dict) -> Optional[float]:
    """The value EXPORT wrote for a note, in quarter notes (type, plus its dots), plain or blue alike."""
    b = _TYPE_BEATS.get(h.get("type"))
    if b is None:
        return None
    n = len((h.get("sub") or {}).get("dot", ()))
    return b * (2 - 0.5 ** n)


def _right_value(h: dict, want: float) -> bool:
    """Right if the written value is Sean's, or the head's undotted value is (the dot is its own mark, as in judged._duration)."""
    b = written_beats(h)
    base = _TYPE_BEATS.get(h.get("type"))
    return b is not None and (abs(b - want) < 1e-6 or abs(base - want) < 1e-6)


def _J():
    from . import judged as J
    return J


def written_moves(rep: Dict[str, Any], idx: Dict[str, Any], doc: str, page_boxes, recs: Tuple[pathlib.Path, pathlib.Path],
                  off_hosts: Sequence[dict], on_hosts: Sequence[dict]) -> Dict[str, Any]:
    """Judged note VALUES scored from what EXPORT WROTE at the place, plain or blue alike (the lane-scorer-blue fix). The verdict
    scorer reads a DECIDED duration, so a note written by INFER collapse (a blue GUESSED half that becomes a blue quarter, its
    verdict `narrowed` on both arms) moved from right to wrong and scored 0. Here, for every judged one-value glyph tile of this
    document: the OFF note is the one written from the box (else the one inside it); the ON note is the one at the same place
    (never a chord-mate); right / wrong is the written value against Sean's. OFF right and ON wrong -> `worse`; OFF wrong and
    ON right -> `better`; each row says whether the ON note is blue (`blue`) and how it was found (`source: written`).
    A row the verdict scorer already put in `worse` / `better` is kept as it is, with `blue` added."""
    rows = [r for r in idx["tiles"] if not r.get("followup") and r.get("doc") == doc and r.get("subject_kind") == "glyph"
            and r.get("answer_kind") == "duration" and r.get("value") is not None
            and (r.get("subject") or (_J().row_place(r) is not None and not r.get("subjects")))]     # ROADMAP 2.689: a carried row has a place, no key
    out = dict(rep)
    if not rows:
        return out
    subs = {r["subject"] for r in rows if r.get("subject")}
    boxes: Dict[str, Sequence[float]] = dict(page_boxes(recs[1], subs))
    for s_, b_ in page_boxes(recs[0], subs).items():
        boxes.setdefault(s_, b_)
    worse, better = list(rep.get("worse", ())), list(rep.get("better", ()))
    have = {"worse": {(w["item"], w["tile"]): w for w in worse}, "better": {(w["item"], w["tile"]): w for w in better}}
    for r in rows:
        sub = r.get("subject")
        off_h = host_for_row(off_hosts, r, sub, boxes.get(sub))
        if off_h is None or off_h["kind"] != "note" or place_of(off_h) is None:
            continue
        on_h = event_at(on_hosts, place_of(off_h), off_h.get("pitch"), "note")
        if on_h is None or on_h["kind"] != "note" or on_h.get("pitch") != off_h.get("pitch"):
            continue   # the note is gone or moved pitch: a lost / changed note, not a changed value
        was, now = _right_value(off_h, r["value"]), _right_value(on_h, r["value"])
        key = (r["item"], r["tile"])
        blue = bool(on_h.get("blue"))
        if was and not now:
            kind, bucket = "worse", worse
        elif now and not was:
            kind, bucket = "better", better
        else:
            continue
        if key in have[kind]:
            have[kind][key]["blue"] = blue
            continue
        bucket.append(dict(item=r["item"], tile=r["tile"], subject=sub, answer=r["answer"], source="written", blue=blue,
                           off_blue=bool(off_h.get("blue")),
                           now="written %s%s%s (OFF %s%s)" % (on_h["type"], "." * len((on_h.get("sub") or {}).get("dot", ())),
                                                           " blue" if blue else "", off_h["type"], " blue" if off_h.get("blue") else "")))
    out["worse"], out["better"] = worse, better
    return out


def blue_count(rows: Iterable[dict]) -> str:
    """"1 (1 blue)" style: the count, with how many of those are blue (GUESSED) notes."""
    rows = list(rows)
    nb = sum(1 for r in rows if r.get("blue"))
    return "%d (%d blue)" % (len(rows), nb) if nb else "%d" % len(rows)


def _subject_list(sub: Any) -> List[str]:
    return [sub] if isinstance(sub, str) else list(sub or [])


def written_at(hosts: Sequence[dict], subject: str, box: Optional[Sequence[float]]) -> Optional[dict]:
    """The note / rest an arm WROTE for a judged box: the host written from that very key, else (the box was a twin that
    was never written) the host on the same page whose centre lies inside the box, nearest the box's centre."""
    for h in hosts:
        if h.get("rg") == subject:
            return h
    if not box:
        return None
    pg = page_of(subject)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    inside = [h for h in hosts if h.get("page") == pg and h.get("cx") is not None
              and box[0] <= h["cx"] <= box[2] and box[1] <= h["cy"] <= box[3]]
    return min(inside, key=lambda h: (h["cx"] - cx) ** 2 + (h["cy"] - cy) ** 2) if inside else None


def written_at_place(hosts: Sequence[dict], row: dict) -> Optional[dict]:
    """ROADMAP 2.244: the note / rest an arm wrote where a POSITIONED judged tile is: a host whose glyph key sits in the tile's
    (page, system, staff, cell) and whose box overlaps the tile's page box, nearest the tile's centre. Never the key alone: a
    glyph id is one gather's detector order."""
    from . import judged as J
    pl, tb = J.row_place(row), J.row_box(row)
    if pl is None or tb is None:
        return None
    cx, cy = (tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2
    here = [h for h in hosts if J.key_place(h.get("rg")) == pl and h.get("box") and J.boxes_overlap(h["box"], tb)[0]]
    return min(here, key=lambda h: ((h["box"][0] + h["box"][2]) / 2 - cx) ** 2 + ((h["box"][1] + h["box"][3]) / 2 - cy) ** 2,
               default=None)


def host_for_row(hosts: Sequence[dict], row: dict, subject: str, box: Optional[Sequence[float]]) -> Optional[dict]:
    """The written host for a judged row: by PLACE when the row has a `position`, else by the old key / box (`written_at`)."""
    from . import judged as J
    if J.row_place(row) is not None:
        return written_at_place(hosts, row)
    return written_at(hosts, subject, box)


def event_at(hosts: Sequence[dict], place: tuple, pitch: Optional[str], kind: str) -> Optional[dict]:
    """The event an arm wrote at a place: same pitch (or kind, for a rest) first, else any event at that slot."""
    here = [h for h in hosts if place_of(h) == place]
    for h in here:
        if (h.get("pitch") or h.get("kind")) == (pitch or kind):
            return h
    return here[0] if here else None


_NOT_A_NOTE_TEXT = re.compile(r"^(part of\b|nothing\b|beams?\b|\d+ beams?\b|beams \(|bracket\b|fermata\b|f dyn\b|ledger line|.*\bclef\b)", re.I)


def says_not_a_note(row: dict) -> bool:
    """ROADMAP 2.218: Sean's answer says the marked ink is NOT a note: the answer kind says so, or a free-text answer to an
    identity / unknown question names another mark ('part of ff', 'part of a 4 rest', 'beams', 'nothing', a clef)."""
    if row.get("answer_kind") == "not_a_note":
        return True
    return row.get("answer_kind") == "other" and row.get("question_kind") in ("unknown", "identity") \
        and bool(_NOT_A_NOTE_TEXT.match((row.get("answer") or "").strip()))


def invented_moves(rep: Dict[str, Any], idx: Dict[str, Any], doc: str, boxes: Dict[str, Sequence[float]],
                   off_hosts: Sequence[dict], on_hosts: Sequence[dict]) -> Dict[str, Any]:
    """ROADMAP 2.218. Judged 'not a note' answers, by the place the arms WROTE. `invented`: the ON file writes a note
    from that box and the OFF file writes none there -- counted under unwritten->wrong (the worst wrong: a note made of
    other ink; CLAUDE section 1). `invented_removed`: OFF wrote a note there and ON writes none (good, its own line).
    Rows whose manifest names no document are not scored here."""
    out = dict(rep)
    wrong = list(rep.get("unwritten_wrong", ()))
    seen = {(w["item"], w["tile"]): w for w in wrong}
    removed = []
    for r in idx["tiles"]:
        if r.get("followup") or r.get("doc") != doc or r.get("subject_kind") != "glyph" or not says_not_a_note(r):
            continue
        for sub in (r.get("subjects") or ([r["subject"]] if r.get("subject") else [None] if _J().row_place(r) is not None else [])):
            box = boxes.get(sub)
            on_h, off_h = host_for_row(on_hosts, r, sub, box), host_for_row(off_hosts, r, sub, box)
            key = (r["item"], r["tile"])
            if on_h and on_h["kind"] == "note" and place_of(on_h) and not _same_note_at(off_hosts, on_h):
                if key in seen:
                    seen[key]["invented"] = True
                else:
                    w = dict(item=r["item"], tile=r["tile"], subject=sub, answer=r["answer"], off="unwritten", invented=True,
                             now="INVENTED: ON writes a %s %s from non-note ink" % (on_h["type"], on_h.get("pitch")))
                    wrong.append(w)
                    seen[key] = w
            elif off_h and off_h["kind"] == "note" and place_of(off_h) and not _same_note_at(on_hosts, off_h):
                removed.append(dict(item=r["item"], tile=r["tile"], subject=sub, answer=r["answer"]))
    out["unwritten_wrong"], out["invented_removed"] = wrong, removed
    return out


def _same_note_at(hosts: Sequence[dict], h: dict) -> bool:
    """Does `hosts` hold an event at h's place with h's pitch (or kind, for a rest)? Unlike `event_at` there is no
    fallback to another event at the slot: a chord-mate or a neighbouring part's note is not this note."""
    return any(place_of(g) == place_of(h) and (g.get("pitch") or g["kind"]) == (h.get("pitch") or h["kind"]) for g in hosts)


def by_place(rep: Dict[str, Any], boxes: Dict[str, Sequence[float]], off_hosts: Sequence[dict],
             on_hosts: Sequence[dict]) -> Dict[str, Any]:
    """ROADMAP 2.211. The scorer answers per detector box; the file is the music. A right->wrong / right->lost row is
    attached to the place its box was written at in the OFF file, and kept only if the ON file WRITES something else
    there (a different pitch or value, or nothing). Moves out of `worse` / `lost`:
      `same_music`  the ON file writes the same pitch and value at that place (a twin box changed keeper);
      `not_found`   no event is written at that place in the OFF file, so nothing can be said -- never right or wrong."""
    out = dict(rep)
    same_music, not_found = [], []
    for key in ("worse", "lost"):
        keep = []
        for r in rep[key]:
            subs = _subject_list(r["subject"])
            offs = [written_at(off_hosts, s, boxes.get(s)) for s in subs]
            if not subs or any(h is None or place_of(h) is None for h in offs):
                not_found.append(dict(r, was=key, why="no written event at that place in the OFF file"))
                continue
            same = True
            for h in offs:
                g = event_at(on_hosts, place_of(h), h.get("pitch"), h["kind"])
                if g is None or g["kind"] != h["kind"] or g.get("pitch") != h.get("pitch") or g["type"] != h["type"] \
                        or collections.Counter(g["sub"].get("dot", ())) != collections.Counter(h["sub"].get("dot", ())):
                    same = False
            (same_music if same else keep).append(r if not same else dict(r, was=key))
        out[key] = keep
    # ROADMAP 2.218: unwritten -> wrong / right. The scorer's OFF status was narrowed / abstained / not found; it counts
    # only if the OFF file WRITES NOTHING at the place the ON file wrote this box (else it is an ordinary change).
    for key in ("unwritten_wrong", "unwritten_right"):
        keep = []
        for r in rep.get(key, ()):
            subs = _subject_list(r["subject"])
            ons = [written_at(on_hosts, s, boxes.get(s)) for s in subs]
            if not subs or any(h is None or place_of(h) is None for h in ons):
                not_found.append(dict(r, was=key, why="ON file writes no event at that box"))
                continue
            if any(_same_note_at(off_hosts, h) for h in ons):
                continue   # OFF wrote this very note there: not an unwritten note (a changed one, scored elsewhere)
            keep.append(r)
        out[key] = keep
    out["same_music"], out["not_found"] = same_music, not_found
    return out


def compare_judged(off_tiles: Sequence[dict], on_tiles: Sequence[dict]) -> Dict[str, Any]:
    """Per judged tile, OFF status -> ON status. `worse` = right -> wrong (must be 0); `lost` = right -> narrowed /
    abstained / not_found; `better` = wrong -> right; `unwritten_wrong` / `unwritten_right` (ROADMAP 2.218) = OFF narrowed /
    abstained / not found -> ON decided wrong / right (wrong must be 0; the place check is `by_place`)."""
    def k(t):
        return (t["item"], t["tile"])
    on_by = {k(t): t for t in on_tiles}
    worse, lost, better, n_scored = [], [], [], 0
    up_wrong, up_right, still_wrong = [], [], []
    for t in off_tiles:
        u = on_by.get(k(t))
        if u is None:
            continue
        if t["status"] != "not_found" or u["status"] != "not_found":
            n_scored += 1
        if t["status"] == "right" and u["status"] == "wrong":
            worse.append(dict(item=t["item"], tile=t["tile"], subject=t["subject"], answer=t["answer"], now=u["note"]))
        elif t["status"] == "right" and u["status"] in ("narrowed", "abstained", "not_found"):
            lost.append(dict(item=t["item"], tile=t["tile"], subject=t["subject"], now=u["status"]))
        elif t["status"] == "wrong" and u["status"] == "right":
            better.append(dict(item=t["item"], tile=t["tile"], subject=t["subject"]))
        elif t["status"] in ("narrowed", "abstained", "not_found") or (t["status"] == "wrong" and t["note"].startswith("narrowed")):
            # ROADMAP 2.218: OFF left it unwritten (narrowed -- even to a set that misses Sean's answer -- abstained, or
            # not found); `by_place` keeps it only if the OFF file writes that very note nowhere at the place
            if u["status"] == "wrong" and t["status"] == "wrong" and u["note"].startswith("narrowed"):
                # Sean 2026-11-24 (Brahms 2.78-phase2-review tile 5): narrowed WITHOUT his answer on BOTH nights is the same
                # tile, still unwritten and still wrong -- not a move. (OFF narrowed WITH the answer, now narrowed without
                # it, is still reported below: that one did change.)
                still_wrong.append(dict(item=t["item"], tile=t["tile"], subject=t["subject"], answer=t["answer"],
                                        off=t["note"], now=u["note"]))
            elif u["status"] == "wrong":
                up_wrong.append(dict(item=t["item"], tile=t["tile"], subject=t["subject"], answer=t["answer"],
                                     off=t["status"], now=u["note"]))
            elif u["status"] == "right":
                up_right.append(dict(item=t["item"], tile=t["tile"], subject=t["subject"], answer=t["answer"], off=t["status"]))
    return dict(worse=worse, lost=lost, better=better, unwritten_wrong=up_wrong, unwritten_right=up_right,
                still_wrong=still_wrong, scored=n_scored)


# ───────────────────────────── 7b. changed places nobody has judged (ROADMAP 2.244) ─────────────────────────────

_VALUE_KINDS = frozenset({"note", "rest", "value", "flag", "beam", "dot", "blue", "tuplet"})
#: the change kinds a judged tile speaks to, by what Sean was asked. A tile about a note's value says nothing about the
#: accidental in front of it, so that accidental is still unjudged.
_SPEAKS = {"duration": _VALUE_KINDS, "identity": frozenset({"note", "rest"}), "arc": frozenset({"tie", "slur"}),
           "dynamic": frozenset({"dynamic"})}


def row_speaks_to(row: dict) -> frozenset:
    if row.get("question_kind") in _SPEAKS:
        return _SPEAKS[row["question_kind"]]
    if row.get("answer_kind") in ("duration", "duration_multi", "rest"):
        return _VALUE_KINDS
    if row.get("answer_kind") == "arc":
        return _SPEAKS["arc"]
    return frozenset()


def judged_cover(idx: Dict[str, Any], doc: str, boxes: Dict[str, Sequence[float]]) -> List[Dict[str, Any]]:
    """What Sean's answers cover on this plate: `[{page, box|None, subject, kinds}]`. A row's box is its position's page box,
    else its own `page_box`, else the box of its glyph key in this record (`boxes`); a row with no box is covered by key only."""
    from . import judged as J
    out = []
    for r in idx["tiles"]:
        if r.get("followup") or r.get("doc") != doc or r.get("subject_kind") != "glyph":
            continue
        kinds = row_speaks_to(r)
        if not kinds:
            continue
        for sub in (r.get("subjects") or ([r["subject"]] if r.get("subject") else [None] if J.row_place(r) is not None else [])):
            pl = J.row_place(r) or J.key_place(sub)
            box = J.row_box(r) or (r.get("page_box") if len(r.get("page_box") or ()) == 4 else None) or boxes.get(sub)
            out.append(dict(page=pl[0] if pl else page_of(sub), cell=pl, box=list(box) if box else None, subject=sub, kinds=kinds,
                            positioned=J.row_place(r) is not None))
    return out


def unjudged_changes(changes: Sequence[dict], cover: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """The changed places no judged tile covers: `{unjudged: [change + place], judged: n, no_place: n}`. A change is covered
    when a judged tile of a kind that speaks to it sits on its page with an overlapping box (same cell, for a positioned tile),
    or was cut from the very glyph key the change was written from. A change with no page box is counted as `no_place`."""
    from . import judged as J
    out, covered, no_place = [], 0, 0
    for c in changes:
        pl = J.key_place(c.get("rg"))
        if c.get("page") is None or not c.get("box"):
            no_place += 1
            continue
        hit = False
        for v in cover:
            if c["kind"] not in v["kinds"] or v["page"] != c["page"]:
                continue
            if v["positioned"] and v["cell"] != pl:
                continue
            if (c.get("rg") and c["rg"] == v["subject"]) or (v["box"] and J.boxes_overlap(c["box"], v["box"])[0]):
                hit = True
                break
        if hit:
            covered += 1
        else:
            out.append(dict(c, place=list(pl) if pl else None))
    return dict(unjudged=out, judged=covered, no_place=no_place)


def unjudged_for_plate(plate: str, changes: Sequence[dict], mini_rec: pathlib.Path,
                       index_path: Optional[pathlib.Path] = None) -> Dict[str, Any]:
    """`unjudged_changes` for one plate against the committed judged index (glyph keys boxed from the arm's mini-record)."""
    from . import judged as J
    idx = J.load_index(index_path)
    subs = {s for r in idx["tiles"] if r.get("doc") == plate and not r.get("followup")
            for s in (r.get("subjects") or ([r["subject"]] if r.get("subject") else []))}
    return unjudged_changes(changes, judged_cover(idx, plate, J.page_boxes(mini_rec, subs)))


def unjudged_lines(plate: str, un: Sequence[dict]) -> List[str]:
    """One line per unjudged changed place: plate, page/system/staff/cell, kind, side, value."""
    rows = sorted(un, key=lambda c: (c.get("page") or 0, c.get("place") or [], c["kind"], str(c.get("value"))))
    return ["%s p%s %s  %s %s %s%s" % (plate, c.get("page"), "/".join(map(str, c["place"])) if c.get("place") else "-", c["kind"],
                                       c["side"], c.get("value"), " (was %s)" % c["was"] if c.get("was") is not None else "")
            for c in rows]


# ───────────────────────────── 8. the blind sheet ─────────────────────────────

def tile_quota(sizes: Dict[str, int], n: int, floor_share: float = 0.10) -> Dict[str, int]:
    """Tiles per kind in proportion to how many changes the kind has (largest remainder); every kind holding at least
    `floor_share` of all changes gets at least one. Never more than the kind has."""
    total = sum(sizes.values())
    if total <= 0 or n <= 0:
        return {k: 0 for k in sizes}
    q = {k: n * v / total for k, v in sizes.items()}
    out = {k: min(sizes[k], int(q[k])) for k in sizes}
    for k, v in sizes.items():
        if v / total >= floor_share and out[k] < 1:
            out[k] = 1
    # largest remainder fills what is left; the floor may overshoot n by a tile or two, never more
    for k in sorted(sizes, key=lambda k: (q[k] - int(q[k]), sizes[k]), reverse=True):
        if sum(out.values()) >= n:
            break
        if out[k] < sizes[k] and q[k] - out[k] > 0:
            out[k] += 1
    return out


def _same_ink(a: dict, b: dict) -> bool:
    """Two tile items on ONE page whose boxes overlap (a centre of one inside the other, or IoU > 0.3) show the same ink: 2.187b, after two tiles
    of one note under two box ids were drawn (Sean 2026-10-22: 'Dot 2 (same note as 9)')."""
    if (a["plate"], a["page"]) != (b["plate"], b["page"]):
        return False
    ax0, ay0, ax1, ay1 = a["box"]
    bx0, by0, bx1, by1 = b["box"]
    iw, ih = min(ax1, bx1) - max(ax0, bx0), min(ay1, by1) - max(ay0, by0)
    if iw > 0 and ih > 0 and iw * ih / float((ax1 - ax0) * (ay1 - ay0) + (bx1 - bx0) * (by1 - by0) - iw * ih) > 0.3:
        return True
    inside = lambda p, q: q[0] <= (p[0] + p[2]) / 2.0 <= q[2] and q[1] <= (p[1] + p[3]) / 2.0 <= q[3]
    return inside(a["box"], b["box"]) or inside(b["box"], a["box"])


def pick_tiles(all_changes: Dict[str, List[dict]], all_same: Dict[str, List[dict]], seed: int, n_cases: int = 9,
               n_controls: int = 3) -> List[dict]:
    """About 9 changed symbols drawn at random, drawn in PROPORTION to how many changes each kind has (every kind with >= 10% gets one; a random draw inside each), + about 3 controls = unchanged symbols of the kinds drawn. Only symbols with a place on the page."""
    rng = random.Random(seed)
    pool: Dict[str, List[dict]] = collections.defaultdict(list)
    for plate, ch in sorted(all_changes.items()):
        for c in ch:
            if c.get("box") and c.get("page") is not None and c["kind"] in LOCATED_KINDS:
                pool[c["kind"]].append(dict(c, plate=plate))
    for k in sorted(pool):
        rng.shuffle(pool[k])
    kinds = sorted(pool)
    rng.shuffle(kinds)
    quota = tile_quota({k: len(pool[k]) for k in kinds}, n_cases)
    cases: List[dict] = []
    seen = set()
    for k in kinds:
        got = 0
        while pool[k] and got < quota[k]:
            c = pool[k].pop()
            sig = (c["plate"], c["rg"], c["kind"], c["side"])
            if sig in seen or any(_same_ink(c, x) for x in cases):
                continue
            seen.add(sig)
            cases.append(dict(c, role="case"))
            got += 1
    ctrl_pool: Dict[str, List[dict]] = collections.defaultdict(list)
    for plate, sm in sorted(all_same.items()):
        for s in sm:
            if s.get("box") and s.get("page") is not None:
                ctrl_pool[s["kind"]].append(dict(s, plate=plate))
    taken = {(c["plate"], c["rg"]) for c in cases}
    controls: List[dict] = []
    want = [c["kind"] for c in cases] or ["note"]
    rng.shuffle(want)
    for k in want:
        if len(controls) >= n_controls:
            break
        cand = [s for s in ctrl_pool.get(k, []) if (s["plate"], s["rg"]) not in taken
                and not any(_same_ink(s, x) for x in cases + controls)]
        if cand:
            s = rng.choice(cand)
            controls.append(dict(s, role="control", side="unchanged"))
            taken.add((s["plate"], s["rg"]))
    items = cases + controls
    rng.shuffle(items)
    return items


def tile_position(it: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.231: where a tile's mark is, by PAGE POSITION -- (page, system, staff-in-system, cell) from its
    glyph/cell key, plus the page box. A glyph index is one gather's detector order; the position and box are not."""
    from .record import Subject
    for raw in (it.get("rg"), it.get("subject")):
        if isinstance(raw, str) and raw.split("/")[0] in ("glyph", "cell"):
            try:
                s = Subject.from_key(raw)
            except (ValueError, TypeError):
                continue
            return dict(page=s.page, system=s.system, staff=s.staff, cell=s.cell, page_box=it.get("box"))
    return None


_CELL_MAP_VERSION: Dict[str, Optional[str]] = {}


def cell_map_version(plate: str) -> Optional[str]:
    """The master cell map a tile's cells came from (its version tag names the cells), or None = cut fresh."""
    if CELL_MAP is None:
        return None
    if plate not in _CELL_MAP_VERSION:
        from . import cell_map as CM
        _CELL_MAP_VERSION[plate] = CM.info(LIB / PLATES[plate]["pdf"], root=CELL_MAP)["version"]
    return _CELL_MAP_VERSION[plate]


def cut_tiles(items: List[dict], out_dir: pathlib.Path, tile_dir_name: str = "tiles", readme_extra: str = "") -> Dict[str, Any]:
    """Cut each item from its page at 600 dpi with ONE neutral orange box; write single tiles + a sheet PNG +
    README (tile folder) and the key (OUTSIDE the tile folder)."""
    from PIL import Image, ImageDraw
    from ..preprocessing import render_page
    tdir = out_dir / tile_dir_name
    tdir.mkdir(parents=True, exist_ok=True)
    for f in tdir.glob("*"):
        f.unlink()
    cache: Dict[Tuple[str, int], Any] = {}
    W = 520
    tiles, key = [], []
    for n, it in enumerate(items, 1):
        plate, pg = it["plate"], it["page"]
        if (plate, pg) not in cache:
            cache.clear()
            cache[(plate, pg)] = Image.fromarray(render_page(str(LIB / PLATES[plate]["pdf"]), pg, dpi=600).rgb).convert("RGB")
        im = cache[(plate, pg)]
        bb = [it["box"][0] - 4, it["box"][1] - 4, it["box"][2] + 4, it["box"][3] + 4]
        cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        u = PLATES[plate]["unit"]
        x0, y0, x1, y1 = max(0, int(cx - 6 * u)), max(0, int(cy - 5 * u)), int(cx + 6 * u), int(cy + 5 * u)
        crop = im.crop((x0, y0, x1, y1)).copy()
        ImageDraw.Draw(crop).rectangle([round(bb[0] - x0), round(bb[1] - y0), round(bb[2] - x0), round(bb[3] - y0)],
                                       outline=ORANGE, width=max(2, int(u / 8)))
        crop = crop.resize((W, int(W * crop.height / crop.width)))
        crop.save(tdir / ("tile_%02d.png" % n))
        tiles.append(crop)
        key.append({k: v for k, v in it.items() if k not in ("cx", "cy")} | dict(tile=n, crop_origin=[x0, y0])
                   | dict(position=tile_position(it), cell_map=cell_map_version(plate)))
    cols = 4
    rows = (len(tiles) + cols - 1) // cols
    h = max((t.height for t in tiles), default=0)
    sheet = Image.new("RGB", (cols * (W + 8) + 8, rows * (h + 30) + 8), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for n, t in enumerate(tiles):
        x, y = 8 + (n % cols) * (W + 8), 8 + (n // cols) * (h + 30)
        d.text((x, y + 2), "%d" % (n + 1), fill=(0, 0, 0))
        sheet.paste(t, (x, y + 18))
    sheet.save(tdir / "sheet.png")
    (tdir / "README.md").write_text(
        "# Lane report tiles\n\nEach picture is a piece of a scanned score page with ONE orange box on it and nothing "
        "else drawn. The orange box only says where to look; it means nothing about what we read.\n\n"
        "**Question, for every tile:** what does the print show at the orange box (a note and its value, a rest and its "
        "value, an accidental, a dot, a flag or beam, a tie or slur, a mark, or nothing there)? Is anything about it "
        "that we might have written wrongly?\n\nAnswer by tile number.\n" + readme_extra)
    (out_dir / "key.json").write_text(json.dumps(key, indent=1, default=str))
    return dict(n=len(key), cases=sum(k["role"] == "case" for k in key), controls=sum(k["role"] == "control" for k in key))


# ───────────────────────────── 9. the command ─────────────────────────────

def _spawn(args: List[str], env: Dict[str, str], logpath: pathlib.Path) -> subprocess.Popen:
    return subprocess.Popen([sys.executable, "-u", "-m", "tools.omr.staged.lane_report"] + args, cwd=str(ROOT), env=env,
                            stdout=open(logpath, "w"), stderr=subprocess.STDOUT)


def gather_one(plate: str, arm: str, flag_env: Dict[str, str], pages: Sequence[int], work: pathlib.Path,
               env0: Dict[str, str]) -> pathlib.Path:
    """One page-gather of `plate` with `flag_env` set, written to `work/<plate>.<arm>.gathered.record.json`: the shared detector
    cache and (if set) the master cell map, OCR server off after (the same call `run_report` and `one_test` make)."""
    rp = work / ("%s.%s.gathered.record.json" % (plate, arm))
    env = dict(env0)
    env.update(flag_env)
    env["OMR_SURYA_KEEP_ALIVE"] = "0"
    if DETECTOR_CACHE is not None:      # ROADMAP 2.189: the raw detector output, read once, for both arms and every later run
        env["OMR_DETECTOR_CACHE"] = str(DETECTOR_CACHE)
    else:
        env.pop("OMR_DETECTOR_CACHE", None)
    cmd = [sys.executable, "-u", "-m", "tools.omr.staged", str(LIB / PLATES[plate]["pdf"]), "--pages",
           ",".join(map(str, pages)), "--dpi", "600", "--weights", "auto", "--route-weights", "--out", str(rp)]
    if CELL_MAP is not None:            # ROADMAP 2.231: both arms read the master's cells, never a fresh cut
        cmd += ["--cell-map", str(CELL_MAP)]
    print("  gather %s %s pages %s ..." % (plate, arm, list(pages)), flush=True)
    logp = work / ("%s.%s.gather.log" % (plate, arm))
    r = subprocess.run(cmd, cwd=str(ROOT), env=env, stdout=open(logp, "w"), stderr=subprocess.STDOUT)
    if r.returncode != 0 or not rp.exists():
        raise SystemExit("gather failed for %s %s (see %s)" % (plate, arm, logp))
    return rp


# ───────────────────── the shared OFF reading (ROADMAP 2.328) ─────────────────────
#
# A GATHER lane reads the frozen sample twice (its change off, then on). The OFF reading is the same for every lane whose
# tree is main plus its own flagged-off change, so it is read ONCE per main commit and saved here, machine-local:
#     <BASELINE_ROOT>/<main commit>/<plate>/{<plate>.off.symbols.json, .mini-record.json, .musicxml, [.extra.json], manifest.json}
# `--baseline shared` then reads only the ON arm. CLAUDE.md §6 "compare like with like": the saved reading is used ONLY
# where every condition below holds, and a one-page control reads the lane's own tree flag-off on one page and must equal
# the shared reading of that page. Anything else -> REFUSED, loudly, and the lane reads its own off arm as before.

BASELINE_ROOT = RECORDS / "sample-baselines"
BASELINE_MAIN_REF = "origin/main"
#: ROADMAP 2.328 r2: paths under `tools/omr` whose later main commits do NOT change what a reader reads, so merging one in
#: after the baseline does not stale it. Anything else under `tools/omr` still refuses.
NON_READER_PATHS = (
    "tools/omr/tests",                     # tests read the tree; they are never read by a reader
    "tools/omr/staged/lane_report.py",    # report-only: compares two readings, reads no page
    "tools/omr/staged/loss_ledger.py",    # report-only: counts what the readings lost, reads no page
    "tools/omr/staged/bar_truth.py",      # report-only: scores the written bars against Sean's truth, reads no page
)
READER_PATHSPEC = ("tools/omr",) + tuple(":(exclude)%s" % x for x in NON_READER_PATHS)
#: ROADMAP 2.328 r3: the page each plate's baseline also reads ALONE, flag-off, when it is saved (a page read among the whole sample is
#: not the same reading as that page read alone: staff names and carried meter come from neighbouring pages). Overridable by --check-page.
DEFAULT_CHECK_PAGES = {"litolff": 1, "brahms": 0}      # ROADMAP 2.689: full-size p1 = the pocket p2 it replaced, by place
BASELINE_FILES = ("symbols.json", "mini-record.json", "musicxml")
BASELINE_OPTIONAL = ("extra.json",)
#: Env vars `gather_one` sets itself; not part of the comparison.
_GATHER_OWN_ENV = ("OMR_SURYA_KEEP_ALIVE", "OMR_DETECTOR_CACHE")


def _git(args: Sequence[str], repo: pathlib.Path = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo)] + list(args), capture_output=True, text=True)


def git_out(args: Sequence[str], repo: pathlib.Path = ROOT) -> Optional[str]:
    r = _git(args, repo)
    return r.stdout.strip() if r.returncode == 0 else None


def omr_env(environ: Dict[str, str], skip: Iterable[str] = ()) -> Dict[str, str]:
    """Every `OMR_*` variable set, but the names in `skip` (a lane's own flags) and the ones the gather sets itself."""
    drop = set(skip) | set(_GATHER_OWN_ENV)
    return {k: v for k, v in sorted(environ.items()) if k.startswith("OMR_") and k not in drop}


def _sha(path: pathlib.Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cell_map_label() -> Optional[str]:
    return None if CELL_MAP is None else ("master" if CELL_MAP == CELL_MAP_ROOT else str(CELL_MAP))


def baseline_dir(commit: str, plate: str, root: Optional[pathlib.Path] = None) -> pathlib.Path:
    return (root or BASELINE_ROOT) / commit / plate


def save_baseline(plate: str, work: pathlib.Path, commit: str, pages: Sequence[int], loaded: Sequence[int], tag: str,
                  cell_map: Optional[str], cell_ver: Optional[str], env: Dict[str, str], flags_off: Dict[str, str],
                  repo: pathlib.Path = ROOT, root: Optional[pathlib.Path] = None, date: Optional[str] = None) -> pathlib.Path:
    """Copy the plate's OFF arm files from `work` to the baseline directory and write its manifest (with a hash of every file)."""
    d = baseline_dir(commit, plate, root)
    d.mkdir(parents=True, exist_ok=True)
    import shutil
    files: Dict[str, str] = {}
    for ext in BASELINE_FILES + BASELINE_OPTIONAL:
        src = work / ("%s.off.%s" % (plate, ext))
        if src.exists():
            shutil.copyfile(src, d / src.name)
            files[src.name] = _sha(d / src.name)
        elif ext in BASELINE_FILES:
            raise SystemExit("cannot save the baseline: %s is missing" % src)
    man = dict(main_commit=commit, tools_omr_tree=git_out(["rev-parse", "%s:tools/omr" % commit], repo), plate=plate,
               pages=list(pages), loaded_pages=list(loaded), tag=tag, cell_map=cell_map, cell_map_version=cell_ver,
               env=env, flags_off=flags_off, files=files, date=date or time.strftime("%Y-%m-%d %H:%M:%S"),
               edition=PLATES.get(plate, {}).get("edition"))       # ROADMAP 2.689: the scan it was read on
    (d / "manifest.json").write_text(json.dumps(man, indent=1) + "\n")
    return d


def baseline_edition(man: Dict[str, Any]) -> Optional[str]:
    """The scan a saved reading was read on: its manifest's `edition`, else (a manifest from before ROADMAP 2.689) the scan its plate was then."""
    return man.get("edition") or LEGACY_EDITION.get(man.get("plate") or "")


def edition_refusal(man: Dict[str, Any], plate: str) -> Optional[str]:
    """ROADMAP 2.689: why a saved reading of ANOTHER scan cannot stand for this plate (None = same scan). A pocket-Litolff baseline is named."""
    want, got = PLATES.get(plate, {}).get("edition"), baseline_edition(man)
    if not want or got == want:
        return None
    if got == POCKET_LITOLFF:
        return "this baseline was %s; make a new one (`lane_report --make-baseline`)" % POCKET_REFUSAL
    return "this baseline was read on %s, not on the %s plate's scan %s" % (got, plate, want)


def save_alone_check(d: pathlib.Path, plate: str, page: int, symbols: Dict[str, Any], seconds: float) -> pathlib.Path:
    """ROADMAP 2.328 r3: store the plate's check page read ALONE (flag-off, this tree) beside the baseline files, and record page, file hash and
    seconds in the manifest (`alone[str(page)]`)."""
    sub = d / "check"
    sub.mkdir(exist_ok=True)
    f = sub / ("%s.p%d.symbols.json" % (plate, page))
    f.write_text(json.dumps(symbols))
    man = json.loads((d / "manifest.json").read_text())
    man.setdefault("alone", {})[str(page)] = dict(file="check/%s" % f.name, sha=_sha(f), seconds=round(seconds), date=time.strftime("%Y-%m-%d %H:%M:%S"))
    (d / "manifest.json").write_text(json.dumps(man, indent=1) + "\n")
    return f


def baseline_refusals(man: Dict[str, Any], d: pathlib.Path, plate: str, pages: Sequence[int], loaded: Sequence[int], tag: str,
                      cell_map: Optional[str], cell_ver: Optional[str], env: Dict[str, str], flags: Sequence[Tuple[str, str, str]],
                      repo: pathlib.Path = ROOT, main_ref: str = BASELINE_MAIN_REF) -> List[str]:
    """Why the saved reading may NOT stand in for this lane's own OFF arm ([] = it may). Every condition is a separate line."""
    why: List[str] = []
    c = man.get("main_commit") or ""
    if man.get("plate") != plate:
        why.append("the manifest is for plate %s, not %s" % (man.get("plate"), plate))
    ed = edition_refusal(man, plate)
    if ed:
        why.append(ed)
    if _git(["merge-base", "--is-ancestor", c, "HEAD"], repo).returncode != 0:
        why.append("baseline commit %s is not an ancestor of this lane's HEAD" % c[:9])
    else:
        later = git_out(["rev-list", "%s..%s" % (c, main_ref), "--"] + list(READER_PATHSPEC), repo)
        mine = git_out(["rev-list", "%s..HEAD" % c, "--"] + list(READER_PATHSPEC), repo)
        if later is None or mine is None:
            why.append("cannot tell whether main moved the readers after %s (%s or HEAD unreadable)" % (c[:9], main_ref))
        else:
            merged = sorted(set(later.split()) & set(mine.split()))
            if merged:
                why.append("this branch has merged %d main commit(s) after the baseline that touch a reader under tools/omr (%s)"
                           % (len(merged), ", ".join(m[:9] for m in merged[:4])))
    if list(man.get("pages") or ()) != list(pages):
        why.append("page list differs: baseline %s, this run %s" % (man.get("pages"), list(pages)))
    if list(man.get("loaded_pages") or ()) != list(loaded):
        why.append("loaded (context) pages differ: baseline %s, this run %s" % (man.get("loaded_pages"), list(loaded)))
    if man.get("tag") != tag:
        why.append("night-record tag differs: baseline %s, this run %s" % (man.get("tag"), tag))
    if man.get("cell_map") != cell_map or man.get("cell_map_version") != cell_ver:
        why.append("cell map differs: baseline %s/%s, this run %s/%s" % (man.get("cell_map"), man.get("cell_map_version"), cell_map, cell_ver))
    names = [f[0] for f in flags]
    fo = man.get("flags_off") or {}
    base_env = {k: v for k, v in (man.get("env") or {}).items() if k not in names}
    if base_env != env:
        diff = sorted(k for k in set(base_env) | set(env) if base_env.get(k) != env.get(k))
        why.append("OMR_* environment differs (%s)" % ", ".join(diff))
    for name, off, _on in flags:
        if name in fo:
            if fo[name] != off:
                why.append("flag %s was read at %s in the baseline, this lane's OFF is %s" % (name, fo[name], off))
        else:
            named = git_out(["grep", "-l", "-F", name, c, "--", "tools/omr", ":(exclude)tools/omr/tests"], repo)
            if named:
                why.append("flag %s already exists on the baseline tree and was not set at its OFF value there "
                           "(make the baseline with --flag %s)" % (name, name))
    for fn, sha in sorted((man.get("files") or {}).items()):
        if not (d / fn).exists():
            why.append("saved file missing: %s" % fn)
        elif _sha(d / fn) != sha:
            why.append("saved file changed since it was made: %s" % fn)
    for ext in BASELINE_FILES:
        if "%s.off.%s" % (plate, ext) not in (man.get("files") or {}):
            why.append("manifest does not list %s.off.%s" % (plate, ext))
    return why


def find_baseline(plate: str, pages: Sequence[int], loaded: Sequence[int], tag: str, cell_map: Optional[str],
                  cell_ver: Optional[str], env: Dict[str, str], flags: Sequence[Tuple[str, str, str]],
                  repo: pathlib.Path = ROOT, root: Optional[pathlib.Path] = None, commit: Optional[str] = None,
                  main_ref: str = BASELINE_MAIN_REF) -> Tuple[Optional[pathlib.Path], Optional[Dict[str, Any]], List[str]]:
    """The newest saved reading of `plate` that may be used, else `(None, newest manifest or None, reasons)`."""
    r = root or BASELINE_ROOT
    cands: List[Tuple[str, pathlib.Path, Dict[str, Any]]] = []
    for md in sorted(r.glob("*/%s/manifest.json" % plate)) if r.exists() else []:
        try:
            man = json.loads(md.read_text())
        except (OSError, ValueError):
            continue
        if commit is None or man.get("main_commit", "").startswith(commit):
            cands.append((man.get("date") or "", md.parent, man))
    if not cands:
        return None, None, ["no saved reading for %s%s under %s" % (plate, " at commit %s" % commit if commit else "", r)]
    cands.sort(key=lambda t: t[0], reverse=True)
    first: List[str] = []
    for i, (_dt, d, man) in enumerate(cands):
        why = baseline_refusals(man, d, plate, pages, loaded, tag, cell_map, cell_ver, env, flags, repo, main_ref)
        if not why:
            return d, man, []
        if i == 0:
            first = why
    return None, cands[0][2], first


def _measure_no(m: Any) -> Optional[int]:
    try:
        return int(str(m))
    except (TypeError, ValueError):
        return None


def page_rows(a: Dict[str, Any], page: int) -> Tuple[Dict[str, Any], int]:
    """ROADMAP 2.328 r2: the rows of ONE page of a reading, with `(rows, rows left out)`. A row with a page of its own is that page's.
    A row with none (clef / key / meter, a padding rest, a direction with no note after it) is keyed by bar only; its page is the page
    the SAME FILE's notes put that bar number on. A bar no note of the file sits on cannot be attributed: it is left out (never
    compared, and counted by the caller). Bar numbers are then made relative to the page's first bar, because a two-page gather and a
    sixteen-page gather number the same bar differently."""
    mp: Dict[int, Any] = {}
    amb = set()
    first: Optional[int] = None
    for h in a["hosts"]:
        n = _measure_no(h.get("measure"))
        if n is None:
            continue
        if n in mp and mp[n] != h.get("page"):
            amb.add(n)
        mp.setdefault(n, h.get("page"))
        if h.get("page") == page:
            first = n if first is None else min(first, n)

    def rel(d: dict, n: Optional[int]) -> dict:
        d = dict(d)
        if n is not None and first is not None:
            d["measure"] = str(n - first)
        return d
    hosts = [rel(h, _measure_no(h.get("measure"))) for h in a["hosts"] if h.get("page") == page]
    loose: List[dict] = []
    left = 0
    for d in a["loose"]:
        n = _measure_no(d.get("measure"))
        p = d.get("page")
        if p is None:
            p = None if n is None or n in amb else mp.get(n)
        if p is None or n is None or (p == page and first is None):
            left += 1
        elif p == page:
            loose.append(rel(d, n))
    return dict(hosts=hosts, loose=loose), left


def compare_check(base_off: Dict[str, Any], check: Dict[str, Any], page: int, tol: float, words: str = "lenient") -> Dict[str, Any]:
    """The control that can fail: the shared OFF reading of ONE page against this lane's own flag-off reading of that page.
    `equal` only when the exported marks are identical (nothing gained, lost or changed, by kind); a page with no written
    mark proves nothing and is refused too. Rows are those of THIS page in each file (`page_rows`): a row with no page of its own is
    attributed through its bar, or left out on both sides (`left_out`), never compared against another page's. `words`: the text
    reader is not repeatable run to run, so by default a difference ONLY in `words` does not refuse (`words_only` carries it, to be
    printed); `words="strict"` refuses it too."""
    b, lb = page_rows(base_off, page)
    c, lc = page_rows(check, page)
    bn, cn = base_off.get("part_names") or {}, check.get("part_names") or {}
    on_page = {h["part"] for h in b["hosts"] + c["hosts"]}
    names = {p: [bn.get(p), cn.get(p)] for p in sorted(on_page) if bn and cn and bn.get(p) != cn.get(p)}
    if names:       # the page's staves are named from pages the check did not load: say so, count no marks
        return dict(page=page, equal=False, differs={}, words_only=None, names=names, marks=len(b["hosts"]) + len(b["loose"]),
                    hosts=[len(b["hosts"]), len(c["hosts"])], left_out=[lb, lc], empty=False)
    d = diff_arms(b, c, tol)
    moved = {k: v for k, v in d["counts"].items() if any(v.values())}
    wmoved = moved.pop("words", None)
    n = len(b["hosts"]) + len(b["loose"])
    wd: Optional[Dict[str, Any]] = None
    if wmoved:
        wd = dict(gained=wmoved["gained"], lost=wmoved["lost"], changed=wmoved["changed"],
                  gained_words=sorted(str(x["value"]) for x in d["changes"] if x["kind"] == "words" and x["side"] == "gained"),
                  lost_words=sorted(str(x["value"]) for x in d["changes"] if x["kind"] == "words" and x["side"] == "lost"))
        if words == "strict":
            moved["words"] = wmoved
    return dict(page=page, equal=not moved and len(b["hosts"]) == len(c["hosts"]) and n > 0, differs=moved, words_only=wd,
                marks=n, hosts=[len(b["hosts"]), len(c["hosts"])], left_out=[lb, lc],
                empty=(n == 0 and not c["hosts"] and not c["loose"]))


def read_check_page(plate: str, page: int, flags: Sequence[Tuple[str, str, str]], sample: Dict[str, Any], tag: str,
                    work: pathlib.Path) -> Dict[str, Any]:
    """Read ONE page with every flag OFF on THIS tree (a page gather of that page plus the plate's context page(s), then the
    same arm worker): the `<plate>.check.symbols.json` it writes. The only function here that touches the detector."""
    env0 = dict(os.environ)
    ctx = sorted({page} | set(sample["plates"][plate].get("context_pages") or ()))
    rp = gather_one(plate, "check", {n: off for n, off, _on in flags}, ctx, work, env0)
    args = ["arm", "--tag", tag, "--work", str(work), "--from", "gather", "--plate", plate, "--arm", "check",
            "--pages", str(page), "--gathered", str(rp)]
    for name, off, on in flags:
        args += ["--flag", "%s=%s:%s" % (name, off, on)]
    proc = _spawn(args, dict(env0), work / ("%s.check.log" % plate))
    if proc.wait() != 0:
        raise SystemExit("check-page arm failed: see %s" % (work / ("%s.check.log" % plate)))
    return json.loads((work / ("%s.check.symbols.json" % plate)).read_text())


def resolve_check_page(spec: str, plates: Sequence[str], sample: Dict[str, Any]) -> Tuple[str, int]:
    """`litolff:12` or a bare `12` that only one plate's counted pages hold."""
    if ":" in spec:
        p, n = spec.split(":", 1)
        plate, page = p.strip(), int(n)
    else:
        page = int(spec)
        hit = [p for p in plates if page in sample["plates"][p]["pages"]]
        if len(hit) != 1:
            raise SystemExit("--check-page %s: say which plate (litolff:%s) -- %d plates hold it" % (spec, spec, len(hit)))
        plate = hit[0]
    if plate not in plates or page not in sample["plates"][plate]["pages"]:
        raise SystemExit("--check-page %s: not one of %s's counted sample pages %s" % (spec, plate, sample["plates"].get(plate, {}).get("pages")))
    pages = sample["plates"][plate]["pages"]
    near = sorted(n for n in (page - 1, page + 1) if n in pages)
    if near:
        free = [n for n in pages if n - 1 not in pages and n + 1 not in pages]
        raise SystemExit("--check-page %s: page %s of %s sits next to sample page(s) %s, so the shared reading carries marks that reach across "
                         "the page edge (ties, arcs) that a page-sized check gather cannot -- not a fair single-page proof. Name one of "
                         "%s's pages with no sample neighbour: %s" % (spec, page, plate, near, plate, free))
    return plate, page


def resolve_shared_off(plate: str, flags: Sequence[Tuple[str, str, str]], sample: Dict[str, Any], tag: str, work: pathlib.Path,
                       baseline: Dict[str, Any], environ: Dict[str, str]) -> Tuple[Dict[str, Any], Optional[Dict[str, Any]]]:
    """`(info, off symbols or None)`. Finds a usable saved reading, proves it on the lane's check page, and (only then) copies its
    files into `work` as the `<plate>.off.*` the compare step reads. `info["refused"]` is non-empty exactly when we read our own."""
    pages, loaded = sample["plates"][plate]["pages"], loaded_pages(sample, plate)
    names = [f[0] for f in flags]
    info: Dict[str, Any] = dict(used=False, refused=[], commit=None, date=None, check=None)
    d, man, why = find_baseline(plate, pages, loaded, tag, cell_map_label(), cell_map_version(plate), omr_env(environ, names), flags,
                                repo=baseline.get("repo") or ROOT, root=baseline.get("root"), commit=baseline.get("commit"),
                                main_ref=baseline.get("main_ref") or BASELINE_MAIN_REF)
    if man:
        info.update(commit=man.get("main_commit"), date=man.get("date"))
    page = baseline.get("check_pages", {}).get(plate)
    if d is None:
        info["refused"] = why
        return info, None
    if page is None:
        info["refused"] = ["no --check-page for %s: the control that can fail was not run" % plate]
        return info, None
    base = json.loads((d / ("%s.off.symbols.json" % plate)).read_text())
    against = "sample"
    alone = (man.get("alone") or {}).get(str(page))
    if alone:       # ROADMAP 2.328 r3: like with like -- the page read alone then, against the page read alone now
        af = d / alone["file"]
        if not af.exists() or _sha(af) != alone["sha"]:
            info["refused"] = ["the baseline's saved alone read of page %d is missing or changed since it was made" % page]
            return info, None
        base_chk, against = json.loads(af.read_text()), "alone"
    else:
        base_chk = base
    chk = (baseline.get("read_check") or read_check_page)(plate, page, flags, sample, tag, work)
    res = compare_check(base_chk, chk, page, 0.5 * PLATES[plate]["unit"], words=baseline.get("words") or "lenient")
    info["check"] = dict(page=page, equal=res["equal"], differs=res["differs"], marks=res["marks"], words_only=res["words_only"],
                         left_out=res["left_out"], names=res.get("names"), against=against)
    if res.get("names"):
        info["refused"] = ["page %d takes staff names from pages this check did not load (%s): choose a page whose staves are named on it "
                           "or on the plate's context page" % (page, "; ".join("%s: %s vs %s" % (p, a, b) for p, (a, b) in res["names"].items()))]
        return info, None
    if not res["equal"]:
        info["refused"] = ["check page %d read flag-off on this tree DIFFERS from the shared reading: %s" % (
            page, ", ".join("%s %s" % (k, "/".join("%s %d" % (s, n) for s, n in v.items() if n)) for k, v in res["differs"].items())
            or ("it holds no written mark, so it proves nothing -- name another page" if res["marks"] == 0 else "host counts differ"))]
        return info, None
    import shutil
    for fn in man["files"]:
        shutil.copyfile(d / fn, work / fn)
    info["used"] = True
    return info, base


def make_baseline(flags: Sequence[Tuple[str, str, str]], plates: Sequence[str], out: pathlib.Path, tag: str, workers: int,
                  sample: Dict[str, Any], repo: pathlib.Path = ROOT, root: Optional[pathlib.Path] = None,
                  main_ref: str = BASELINE_MAIN_REF, check_pages: Optional[Dict[str, int]] = None,
                  read_check: Optional[Any] = None) -> List[pathlib.Path]:
    """`--make-baseline`: read the OFF arm only, on a CLEAN checkout of a main commit, and save it. Refuses a dirty `tools/omr`
    or a HEAD that is not on main (a baseline from a lane's tree would be the very thing the compare must never trust)."""
    head = git_out(["rev-parse", "HEAD"], repo)
    if _git(["status", "--porcelain", "--", "tools/omr"], repo).stdout.strip():
        raise SystemExit("--make-baseline: tools/omr has uncommitted changes; the baseline must be a clean main commit")
    if not head or _git(["merge-base", "--is-ancestor", head, main_ref], repo).returncode != 0:
        raise SystemExit("--make-baseline: HEAD %s is not on %s; check out a main commit" % ((head or "?")[:9], main_ref))
    work = out / "work"
    read_arms(flags, plates, "gather", work, tag, workers, sample, arms=("off",))
    saved = []
    for p in plates:
        saved.append(save_baseline(p, work, head, sample["plates"][p]["pages"], loaded_pages(sample, p), tag, cell_map_label(),
                                   cell_map_version(p), omr_env(dict(os.environ), [f[0] for f in flags]),
                                   {n: off for n, off, _on in flags}, repo=repo, root=root))
        print("baseline saved: %s" % saved[-1])
        pg = (check_pages or {}).get(p, DEFAULT_CHECK_PAGES.get(p))
        if pg is not None:      # ROADMAP 2.328 r3: and the plate's check page read ALONE on this same tree, kept beside it
            t0 = time.time()
            sym = (read_check or read_check_page)(p, pg, flags, sample, tag, work)
            save_alone_check(saved[-1], p, pg, sym, time.time() - t0)
            print("baseline alone read of %s page %d saved (%d s)" % (p, pg, time.time() - t0))
    return saved


def baseline_lines(plate: str, info: Dict[str, Any]) -> List[str]:
    """The control line(s) the report prints for a plate that asked for the shared baseline."""
    if info["used"]:
        c = info["check"]
        w = c.get("words_only")
        same = "IDENTICAL (%d marks)" % c["marks"]
        if w:
            same = ("IDENTICAL (%d marks) except words: gained %d, lost %d: lost %s, gained %s; the text reader is not repeatable run to run"
                    % (c["marks"], w["gained"], w["lost"], w["lost_words"], w["gained_words"]))
        lo = c.get("left_out") or [0, 0]
        vs = ("against the baseline's own alone read of page %d" if c.get("against") == "alone"
              else "against the page's rows in the sample read (page %d)") % c["page"]
        return ["  baseline: SHARED OFF reading from main %s (read %s); check page %d read flag-off on THIS tree, %s: %s; "
                "page-less rows with no page to be attributed to, left out on both sides: %d in the shared file, %d in the check file"
                % ((info["commit"] or "?")[:9], info["date"], c["page"], vs, same, lo[0], lo[1])]
    out = ["  baseline: SHARED READING REFUSED -- this plate's OFF arm was read on THIS tree (as without --baseline)%s"
           % (" [baseline main %s, %s]" % ((info["commit"] or "?")[:9], info["date"]) if info["commit"] else "")]
    out += ["      refused: " + r for r in info["refused"]]
    if info.get("check"):
        out.append("      check page %d: marks differ from the shared reading" % info["check"]["page"])
    return out


def read_arms(flags:Sequence[Tuple[str, str, str]], plates: Sequence[str], mode: str, work: pathlib.Path, tag: str,
              workers: int, sample: Dict[str, Any], reuse: bool = False, arms: Sequence[str] = ("off", "on"),
              preloaded: Optional[Dict[Tuple[str, str], Any]] = None) -> Dict[Tuple[str, str], Any]:
    """Read every (plate, arm) in `arms` (one fresh process each, one page gather at a time) -> `{(plate, arm): symbols}`.
    `preloaded` = arms already read (ROADMAP 2.328: the shared OFF reading); returned as they are, NOT read again."""
    work.mkdir(parents=True, exist_ok=True)
    pages = {p: sample["plates"][p]["pages"] for p in plates}
    env0 = dict(os.environ)
    pre = dict(preloaded or {})
    if mode == "adjudicate":
        for p in plates:
            ensure_slices(p, loaded_pages(sample, p), tag)
    jobs = [(p, a) for p in plates for a in arms if (p, a) not in pre]
    if reuse:       # development only: the arms' saved files, re-parsed; `mode == adjudicate` slices are on disk
        done0 = {(p, a): reparse_arm(p, a, tag, work, pages[p]) for p, a in jobs}
        jobs = []
    else:
        done0 = {}
    done0.update(pre)
    base =["arm", "--tag", tag, "--work", str(work), "--from", mode]
    for name, off, on in flags:
        base += ["--flag", "%s=%s:%s" % (name, off, on)]
    gather_recs: Dict[Tuple[str, str], pathlib.Path] = {}
    if mode == "gather":
        for p, a in jobs:       # one page gather at a time (CLAUDE.md "lean lanes")
            # ROADMAP 2.313: the plate's OPENING page rides along (loaded, never counted). Litolff prints its staff names, meter and
            # key on page 1 only; a gather of the sample pages alone read no names (every staff `staff_not_identified`, 0 red bars)
            # and no carried meter (more values refused): the 2.311 small test's "162 vs 191 refused notes".
            gather_recs[(p, a)] = gather_one(p, a, {n: (on if a == "on" else off) for n, off, on in flags}, loaded_pages(sample, p), work, env0)
    running: List[Tuple[Tuple[str, str], subprocess.Popen]] = []
    queue = list(jobs)
    done: Dict[Tuple[str, str], Any] = dict(done0)
    while queue or running:
        while queue and len(running) < max(1, workers):
            p, a = queue.pop(0)
            extra = ["--plate", p, "--arm", a, "--pages", ",".join(map(str, pages[p]))]
            if mode == "gather":
                extra += ["--gathered", str(gather_recs[(p, a)])]
            running.append(((p, a), _spawn(base + extra, dict(env0), work / ("%s.%s.log" % (p, a)))))
        for item in list(running):
            (p, a), proc = item
            if proc.poll() is not None:
                running.remove(item)
                if proc.returncode != 0:
                    raise SystemExit("arm %s %s failed: see %s" % (p, a, work / ("%s.%s.log" % (p, a))))
                done[(p, a)] = json.loads((work / ("%s.%s.symbols.json" % (p, a))).read_text())
        time.sleep(1)
    return done


def run_report(flags: Sequence[Tuple[str, str, str]], plates: Sequence[str], mode: str, out: pathlib.Path,
               tag: str, seed: int, workers: int, sample: Dict[str, Any], note_lines: Sequence[str],
               reuse: bool = False, unjudged_tiles: int = 0, baseline: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    t0 = time.time()
    work = out / "work"
    work.mkdir(parents=True, exist_ok=True)
    pages = {p: sample["plates"][p]["pages"] for p in plates}
    notes = list(note_lines)
    bl: Dict[str, Any] = {}
    pre: Dict[Tuple[str, str], Any] = {}
    if baseline:        # ROADMAP 2.328: the OFF arm from the shared reading where every condition holds; else our own, loudly
        for p in plates:
            info, off_sym = resolve_shared_off(p, flags, sample, tag, work, baseline, dict(os.environ))
            bl[p] = info
            if off_sym is not None:
                pre[(p, "off")] = off_sym
            else:
                notes.append("SHARED BASELINE REFUSED for %s -- reading this lane's OWN off arm: %s" % (p, "; ".join(info["refused"])))
            for ln in baseline_lines(p, info):      # at once, not only in the final report (ROADMAP 2.328 r2)
                print(ln, flush=True)
            if off_sym is None and baseline.get("required"):
                raise SystemExit("--baseline-required: the shared OFF reading was refused for %s (above); not reading this lane's own OFF arm" % p)
    done = read_arms(flags, plates, mode, work, tag, workers, sample, reuse=reuse, preloaded=pre)
    rep: Dict[str, Any] = dict(flags=[list(f) for f in flags], mode=mode, plates={}, notes=notes)
    if bl:
        rep["baseline"] = bl
    all_changes, all_same, all_unjudged = {}, {}, {}
    for p in plates:
        off, on = done[(p, "off")], done[(p, "on")]
        d = diff_arms(off, on, tol=0.5 * PLATES[p]["unit"])
        jm = judged_moves(work / ("%s.off.mini-record.json" % p), work / ("%s.on.mini-record.json" % p), judged_doc(p),
                          off["hosts"], on["hosts"])      # ROADMAP 2.689: his answers on THIS plate's scan
        btm = _BT.moves_for_arms(truth_plate(p), work / ("%s.off.musicxml" % p), work / ("%s.on.musicxml" % p), off["hosts"], on["hosts"])      # ROADMAP 2.475
        all_changes[p], all_same[p] = d["changes"], d["same"]
        un = unjudged_for_plate(judged_doc(p), d["changes"], work / ("%s.on.mini-record.json" % p))
        all_unjudged[p] = un["unjudged"]
        rep["plates"][p] = dict(pages=pages[p], counts=d["counts"], hosts=d["hosts"], paired=d["paired"],
                                red_bars=[off["red_bars"], on["red_bars"]],
                                notes_not_written=[off["notes_not_written"], on["notes_not_written"]],
                                red_bar_reasons=[off.get("red_bar_reasons"), on.get("red_bar_reasons")],
                                control=control_of(off["control"], on["control"]), judged=jm, bar_truth=btm, seconds=[off["seconds"], on["seconds"]],
                                unjudged=dict(n=len(un["unjudged"]), judged=un["judged"], no_place=un["no_place"],
                                              by_kind=dict(collections.Counter(c["kind"] for c in un["unjudged"])),
                                              places=unjudged_lines(p, un["unjudged"])))
    items = pick_tiles(all_changes, all_same, seed)
    rep["tiles"] = cut_tiles(items, out) if items else dict(n=0, cases=0, controls=0)
    (out / "unjudged.txt").write_text("\n".join(l for p in plates for l in rep["plates"][p]["unjudged"]["places"]) + "\n")
    if unjudged_tiles:
        uitems = pick_tiles(all_unjudged, {}, seed, n_cases=unjudged_tiles, n_controls=0)[:unjudged_tiles]
        rep["unjudged_tiles"] = cut_tiles(uitems, out / "unjudged", readme_extra=(
            "\nThese tiles are places where our written mark CHANGED between the two runs and none of your earlier answers "
            "covers them.\n")) if uitems else dict(n=0, cases=0, controls=0)
    rep["tile_seed"] = seed
    rep["wall_seconds"] = round(time.time() - t0, 1)
    (out / "report.json").write_text(json.dumps(rep, indent=1, default=str))
    (out / "report.txt").write_text(render_text(rep) + "\n")
    return rep


def landing_line(rep: Dict[str, Any]) -> str:
    """ROADMAP 2.218: the landing summary. Both judged controls must be 0 for a lane to land (docs/measuring.md section 0)."""
    rwl = [w for r in rep["plates"].values() for w in r["judged"]["worse"]]
    rw = len(rwl)
    rwt = blue_count(rwl)
    bt = blue_count([w for r in rep["plates"].values() for w in r["judged"].get("better", ())])
    uw = sum(len(r["judged"].get("unwritten_wrong", ())) for r in rep["plates"].values())
    ur = sum(len(r["judged"].get("unwritten_right", ())) for r in rep["plates"].values())
    if rw == 0 and uw == 0:
        return "LANDING CHECK: judged right->wrong 0, unwritten->wrong 0 (unwritten->right %d; wrong->right %s)" % (ur, bt)
    return "LANDING CHECK FAILS: judged right->wrong " + rwt + ", UNWRITTEN->WRONG %d (a note OFF left unwritten that ON writes against Sean's answer) -- must be 0 to land (wrong->right %s)" % (uw, bt)


_RED_KIND_SAYS = (("unread", "UNREAD  (nothing read in the bar; written empty, marked)"),
                  ("red", "RED     (written, every note red: does not add up)"),
                  ("partial", "PARTIAL (read part kept, red gap)"))


def red_reason_lines(pair: Optional[Sequence[Optional[Dict[str, Any]]]], top: int = 6) -> List[str]:
    """ROADMAP 2.464: every bar the file marks red, by kind and the reason it was FIRST lost (`red_bar_reasons.py`), counted on the
    sample's pages, OFF -> ON. The `red bars` line above counts only the RED kind (and says so); this is the whole table."""
    if not pair or not pair[0] or not pair[1]:
        return ["  every red bar by first-loss reason: not in this report (an arm written before 2.464)"]
    off, on = pair
    tot = [sum(a[k]["bars"] for k in a) for a in (off, on)]
    L = ["  EVERY RED BAR, by kind and the reason it was first lost (sample pages; OFF -> ON): %d -> %d" % tuple(tot)]
    for kind, says in _RED_KIND_SAYS:
        L.append("    %s %d -> %d" % (says, off[kind]["bars"], on[kind]["bars"]))
        names = sorted(set(off[kind]["by_reason"]) | set(on[kind]["by_reason"]),
                       key=lambda n: -max(off[kind]["by_reason"].get(n, 0), on[kind]["by_reason"].get(n, 0)))
        for n in names[:top]:
            L.append("        %-46s %3d -> %3d" % (n, off[kind]["by_reason"].get(n, 0), on[kind]["by_reason"].get(n, 0)))
        if len(names) > top:
            L.append("        (%d more reasons: %d -> %d bars)" % (len(names) - top, sum(off[kind]["by_reason"].get(n, 0) for n in names[top:]),
                                                               sum(on[kind]["by_reason"].get(n, 0) for n in names[top:])))
    return L


def render_text(rep: Dict[str, Any]) -> str:
    L = []
    flags = ", ".join("%s (OFF=%s ON=%s)" % tuple(f) for f in rep["flags"]) or "(no flag)"
    L.append("LANE REPORT  %s  --from %s" % (flags, rep["mode"]))
    for n in rep["notes"]:
        L.append("  " + n)
    for p, r in rep["plates"].items():
        L.append("")
        L.append("%s  pages %s  (%d notes+rests OFF, %d ON, %d paired)" % (p, r["pages"], r["hosts"][0], r["hosts"][1], r["paired"]))
        L.append("  file:   " + format_counts(r["counts"]))
        # ROADMAP 2.440: say what each counter counts (counter_kinds.py) -- red bars are a LOSS shown on the print; `notes not written` is a
        # SUM of reasons (duplicates, another staff's copy, refusals and real misses together), never a count of lost notes
        L.append("  red bars (the RED kind only, whole file: bars written with every note red; NOT unread bars, NOT partial bars -- see below) %s -> %s %s | notes not written (a sum of reasons, %s: NOT lost notes) %s -> %s"
                 % (r["red_bars"][0], r["red_bars"][1], _CK.tag("bars_written_red", "bars"), _CK.kind_of("notes_not_written_total"),
                    r["notes_not_written"][0], r["notes_not_written"][1]))
        L.extend(red_reason_lines(r.get("red_bar_reasons")))
        c = r["control"]
        if c is None:
            L.append("  control: no saved verdicts to compare (re-gather mode) -- OFF==record NOT CHECKED")
        else:
            o, n = c["off"], c["on"]
            say = {"both": "OFF and ON both reproduce the record",
                   "off": "OFF reproduces the record (ON is the arm that moves)",
                   "on": "ON reproduces the record (the flag is default-ON; OFF is the arm that moves)",
                   "neither": "NEITHER ARM REPRODUCES THE RECORD -- the tree moved, not only the flag; distrust every number"}[c["reproduces"]]
            L.append("  control: %s: duration/rest verdicts differing from the record OFF %d / ON %d of %d%s"
                     % (say, o["differ"], n["differ"], o["stored"],
                        "" if c["reproduces"] in ("both",) else " (e.g. %s)" % ", ".join((o if o["differ"] else n)["first_differ"][:3])))
        if p in (rep.get("baseline") or {}):
            L.extend(baseline_lines(p, rep["baseline"][p]))
        j = r["judged"]
        L.append("  Sean's judged answers (%d tiles on these pages): right->wrong %s | right->narrowed/abstained/gone %d | wrong->right %s"
                 % (j["scored"], blue_count(j["worse"]), len(j["lost"]), blue_count(j["better"])))
        for w in j["worse"]:
            L.append("      RIGHT->WRONG%s  %s tile %s %s  Sean: %s  now: %s" % (" (blue)" if w.get("blue") else "", w["item"], w["tile"], w["subject"], w["answer"], w["now"]))
        L.append("  Sean's judged answers, OFF wrote nothing there: unwritten->wrong %d (of which invented from non-note ink %d; must be 0) | unwritten->right %d | invented->removed %d (good)"
                 % (len(j.get("unwritten_wrong", ())), sum(1 for w in j.get("unwritten_wrong", ()) if w.get("invented")),
                    len(j.get("unwritten_right", ())), len(j.get("invented_removed", ()))))
        for w in j.get("unwritten_wrong", ()):
            L.append("      UNWRITTEN->WRONG  %s tile %s %s  Sean: %s  OFF: %s  now: %s" % (w["item"], w["tile"], w["subject"], w["answer"], w["off"], w["now"]))
        m = (j.get("matched") or {}).get("on") or {}
        if m:
            L.append("  judged tiles found by place %d (at another id than asked %d) | by id key, no position %d | position but no mark here %d"
                     % (m.get("place", 0), m.get("place_moved_id", 0), m.get("key", 0), m.get("place_no_mark", 0) + m.get("place_no_box", 0)))
        L.extend(_BT.lines_for_report(r.get("bar_truth")))      # ROADMAP 2.475: Sean's answered BARS, pitch included, by place
        u = r.get("unjudged")
        if u:
            L.append("  NOT JUDGED: %d changed places no tile of Sean's covers (%d are covered; %d have no page place): %s -> unjudged.txt"
                     % (u["n"], u["judged"], u["no_place"], ", ".join("%s %d" % kv for kv in sorted(u["by_kind"].items())) or "none"))
        for w in j["lost"][:10]:
            L.append("      right->%s  %s tile %s %s" % (w["now"], w["item"], w["tile"], w["subject"]))
        for w in j.get("same_music", ()):
            L.append("      same music at its place (box swap, not a change)  %s tile %s %s  scorer said %s" % (w["item"], w["tile"], w["subject"], w["was"]))
        for w in j.get("not_found", ()):
            L.append("      NOT FOUND (no written event at its place; neither right nor wrong)  %s tile %s %s  was %s" % (w["item"], w["tile"], w["subject"], w["was"]))
    L.append("")
    L.append(landing_line(rep))
    L.append(_BT.landing_line({p: r.get("bar_truth") for p, r in rep["plates"].items()}))
    t = rep["tiles"]
    L.append("")
    L.append("tiles: %d (%d from the changes, %d controls), seed %d -> tiles/ (sheet.png), key.json outside the folder"
             % (t["n"], t["cases"], t["controls"], rep["tile_seed"]))
    if "unjudged_tiles" in rep:
        ut = rep["unjudged_tiles"]
        L.append("unjudged tiles: %d, from the changed places Sean has not judged -> unjudged/ (tiles/, key.json outside)" % ut["n"])
    L.append("wall time %.0f s" % rep["wall_seconds"])
    return "\n".join(L)


def load_arms(work: pathlib.Path, plate: str, box_keyed: bool = False, drop: int = 0) -> Dict[str, Any]:
    """The saved arms of a finished lane report, re-read with the CURRENT parser (onsets included). `box_keyed=True`
    strips the onsets (pairing falls back to the old box-centre rule); `drop=N` deletes N written notes from the ON file."""
    arms = {}
    for arm in ("off", "on"):
        old = json.loads((work / ("%s.%s.symbols.json" % (plate, arm))).read_text())
        boxes = {h["rg"]: dict(page=h["page"], box=h["box"], cls=None) for h in old["hosts"] if h.get("rg") and h.get("box")}
        new = parse_symbols((work / ("%s.%s.musicxml" % (plate, arm))).read_text(), boxes)
        keep = {h["rg"] for h in old["hosts"]}
        old["hosts"] = [h for h in new["hosts"] if h["rg"] in keep]
        if box_keyed:
            for h in old["hosts"]:
                h["onset"] = None
        arms[arm] = old
    if drop:
        notes = [i for i, h in enumerate(arms["on"]["hosts"]) if h["kind"] == "note" and not h.get("chord")]
        gone = {notes[(k * len(notes)) // drop] for k in range(drop)}
        arms["on"]["hosts"] = [h for i, h in enumerate(arms["on"]["hosts"]) if i not in gone]
    return arms


def rescore(work: pathlib.Path, plate: str, box_keyed: bool = False, drop: int = 0,
            index_path: Optional[pathlib.Path] = None) -> Dict[str, Any]:
    """ROADMAP 2.211 control: re-score a finished lane report's saved arms with the CURRENT parser and place pairing.
    `box_keyed=True` is the BEFORE number (it must equal the saved report); `drop=N` plants N real losses in the ON file
    (they must show as N lost notes)."""
    arms = load_arms(work, plate, box_keyed, drop)
    if index_path is None:      # ROADMAP 2.689: arms saved before the litolff plate became the full-size scan are refused, never re-scored
        want = PLATES.get(plate, {}).get("edition")
        got = arms["off"].get("edition") or LEGACY_EDITION.get(plate)
        if want and got != want:
            raise SystemExit("the saved arms in %s were %s" % (work, POCKET_REFUSAL if got == POCKET_LITOLFF else "read on %s, not %s" % (got, want)))
    d = diff_arms(arms["off"], arms["on"], tol=0.5 * PLATES[plate]["unit"])
    rec = (work / ("%s.off.mini-record.json" % plate), work / ("%s.on.mini-record.json" % plate))
    doc = judged_doc(plate) if index_path is None else plate      # ROADMAP 2.689: the committed answers of THIS plate's scan; a given index as it stands
    jm = judged_moves(rec[0], rec[1], doc, index_path=index_path) if box_keyed else \
        judged_moves(rec[0], rec[1], doc, arms["off"]["hosts"], arms["on"]["hosts"], index_path=index_path)
    return dict(counts=d["counts"], hosts=d["hosts"], paired=d["paired"], judged=jm)


def lost_notes(work: pathlib.Path, plate: str, box_keyed: bool = False, drop: int = 0) -> Dict[str, Any]:
    """The written notes present OFF with no note at their place ON (and the reverse), each with the OFF and ON verdicts
    the mini-record keeps for its box, grouped by what differs (ROADMAP 2.211: this replaces the by-box-id list of
    benchmarks/staff-eraser-2026-10/lost_notes.py -- a twin box that took over a note is not a lost note)."""
    from . import judged as J
    arms = load_arms(work, plate, box_keyed, drop)
    off, on = arms["off"]["hosts"], arms["on"]["hosts"]
    _pairs, lo, ga = pair_hosts(off, on, 0.5 * PLATES[plate]["unit"])
    lost = [off[i] for i in lo if off[i]["kind"] == "note"]
    gained = [on[j] for j in ga if on[j]["kind"] == "note"]
    want = {h["rg"] for h in lost} | {h["rg"] for h in gained}
    said: Dict[str, Dict[str, Dict[str, str]]] = {"off": collections.defaultdict(dict), "on": collections.defaultdict(dict)}
    for arm in ("off", "on"):
        for v in J.iter_array(work / ("%s.%s.mini-record.json" % (plate, arm)), "verdicts"):
            if v.get("subject") in want:
                said[arm][v["subject"]][v["quantity"]] = "%s:%s" % (v.get("outcome"), v.get("reason"))
    groups: Dict[str, List[str]] = collections.defaultdict(list)
    rows = []
    for h in lost:
        so, sn = said["off"].get(h["rg"], {}), said["on"].get(h["rg"], {})
        diff = {q: (so.get(q), sn.get(q)) for q in set(so) | set(sn) if so.get(q) != sn.get(q)}
        why = "; ".join("%s: %s -> %s" % (q, a, b) for q, (a, b) in sorted(diff.items())) or "verdicts identical (dropped later)"
        groups[why].append(h["rg"])
        rows.append(dict(rg=h["rg"], part=h["part"], measure=h["measure"], onset=h["onset"], pitch=h["pitch"], type=h["type"], reason=why))
    return dict(plate=plate, notes=(len(off), len(on)), lost=rows, gained=[g["rg"] for g in gained], groups=dict(groups))


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = "run"
    if argv and argv[0] in ("sample", "arm", "rescore", "lost-notes"):
        cmd = argv.pop(0)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--flag", action="append", default=[], help="OMR_X (OFF=0, ON=1), OMR_X=V (ON=V) or OMR_X=OFFV:ONV")
    ap.add_argument("--plates", default="litolff,brahms")
    ap.add_argument("--from", dest="mode", default="auto", choices=("auto", "adjudicate", "gather"))
    ap.add_argument("--out")
    ap.add_argument("--tag", default=None, help="the night record to replay (default DEFAULT_TAG = %s; a tag with no record raises)" % DEFAULT_TAG)
    ap.add_argument("--seed", type=int, default=2188, help="tile draw seed (the page sample's seed is in sample.json)")
    ap.add_argument("--workers", type=int, default=2, help="arm processes at once (<= 4)")
    ap.add_argument("--allow-unknown-flag", action="store_true")
    ap.add_argument("--detector-cache", default=None,
                    help="--from gather: the detector's raw-output cache dir (default library/_shared-records/detector-cache; 'off' = none)")
    ap.add_argument("--cell-map", default=None, metavar="DIR|master",
                    help="ROADMAP 2.231: with --from gather, both arms LOAD the pages' cells from the master cell map "
                         "(DIR, or 'master' = library/_shared-records/cell-maps) instead of re-cutting them")
    ap.add_argument("--replay-gathered", action="store_true",
                    help="--tag names a record GATHERED with the GATHER-side flags on (2.190); replay ADJUDICATE..EXPORT for both arms")
    ap.add_argument("--unjudged-tiles", type=int, default=0, metavar="N",
                    help="ROADMAP 2.244: also cut up to N (<= 12) blind tiles from the changed places no judged tile covers, into DIR/unjudged/")
    ap.add_argument("--make-baseline", action="store_true",
                    help="ROADMAP 2.328: read the OFF arm only, on a clean main commit, and save it under library/_shared-records/sample-baselines/<commit>/ "
                         "(needs --from gather --cell-map master; --flag NAME sets that flag at its OFF value for the reading)")
    ap.add_argument("--baseline", default=None, choices=("shared",),
                    help="ROADMAP 2.328: --from gather: take the OFF arm from the saved shared reading and read only ON, if every condition holds "
                         "(else REFUSED, loudly, at once, and the OFF arm is read as usual unless --baseline-required); needs --check-page, "
                         "a page with no sample page next to it")
    ap.add_argument("--baseline-required", action="store_true",
                    help="--baseline shared: exit when the shared reading is refused instead of reading this lane's own OFF arm (the refusal is printed at once either way)")
    ap.add_argument("--check-words", default="lenient", choices=("lenient", "strict"),
                    help="--baseline shared: `lenient` (default) lets the check page differ from the shared reading in `words` ONLY (printed, not refused: the text "
                         "reader is not repeatable run to run); `strict` refuses on words too -- a lane that changes the words reader must pass it")
    ap.add_argument("--baseline-commit", default=None, metavar="SHA", help="--baseline shared: use only the reading made at this main commit")
    ap.add_argument("--check-page", action="append", default=[], metavar="[PLATE:]N",
                    help="--baseline shared: the sample page (per plate) that this lane's own flag-off tree re-reads and must equal the shared reading on; "
                         "--make-baseline: the page each plate's baseline ALSO reads alone (default litolff:2, brahms:0)")
    ap.add_argument("--reuse", action="store_true", help="development: re-parse the arms already in DIR/work")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--work")
    ap.add_argument("--plate")
    ap.add_argument("--pages", default="")
    ap.add_argument("--arm")
    ap.add_argument("--gathered")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--box-keyed", action="store_true", help="rescore: the old box-centre pairing (the BEFORE number)")
    ap.add_argument("--index", default=None, help="rescore: a judged-tiles.json other than benchmarks/acceptance's (a lane branch's)")
    ap.add_argument("--drop", type=int, default=0, help="rescore: plant N lost notes in the ON file (the control that can fail)")
    a = ap.parse_args(argv)
    if cmd == "sample":
        if SAMPLE_PATH.exists() and not a.force:
            raise SystemExit("%s exists: the sample is frozen. Re-draw only by Sean's word (--force)." % SAMPLE_PATH)
        s = make_sample(seed=2188, n=a.n, tag=a.tag or DEFAULT_TAG)
        SAMPLE_PATH.parent.mkdir(parents=True, exist_ok=True)
        SAMPLE_PATH.write_text(json.dumps(s, indent=1) + "\n")
        print({p: v["pages"] for p, v in s["plates"].items()})
        return 0
    if cmd == "lost-notes":
        for p in [x for x in a.plates.split(",") if x]:
            r = lost_notes(pathlib.Path(a.work), p, a.box_keyed, a.drop)
            print("%s: %d notes written OFF with no note at their place ON (%d notes OFF, %d ON); %d notes only ON"
                  % (p, len(r["lost"]), r["notes"][0], r["notes"][1], len(r["gained"])))
            for k, v in sorted(r["groups"].items(), key=lambda kv: -len(kv[1])):
                print("  %3d  %s\n        %s" % (len(v), k, ", ".join(v)))
        return 0
    if cmd == "rescore":
        for p in [x for x in a.plates.split(",") if x]:
            r = rescore(pathlib.Path(a.work), p, a.box_keyed, a.drop, pathlib.Path(a.index) if a.index else None)
            j = r["judged"]
            print("%s  %s\n  judged: right->wrong %s | wrong->right %s | right->lost %d | same music at its place %d | not found %d"
                  % (p, format_counts(r["counts"]), blue_count(j["worse"]), blue_count(j["better"]), len(j["lost"]), len(j.get("same_music", ())), len(j.get("not_found", ()))))
            print("  judged, OFF wrote nothing there: unwritten->wrong %d (of which invented from non-note ink %d; must be 0) | unwritten->right %d | invented->removed %d (good)"
                  % (len(j.get("unwritten_wrong", ())), sum(1 for w in j.get("unwritten_wrong", ()) if w.get("invented")),
                     len(j.get("unwritten_right", ())), len(j.get("invented_removed", ()))))
            for w in j["worse"]:
                print("    RIGHT->WRONG", "(blue)" if w.get("blue") else "", w["item"], w["tile"], w["subject"], w["now"])
            for w in j["better"]:
                print("    wrong->right", "(blue)" if w.get("blue") else "", w["item"], w["tile"], w["subject"])
            for w in j.get("unwritten_wrong", ()):
                print("    UNWRITTEN->WRONG", w["item"], w["tile"], w["subject"], "Sean:", w["answer"], "OFF:", w["off"], "now:", w["now"])
            for w in j.get("not_found", ()):
                print("    NOT FOUND", w["item"], w["tile"], w["subject"])
        return 0
    sample = load_sample()
    tag = a.tag or DEFAULT_TAG
    if cmd in ("run", "arm"):
        check_tag(tag, [p for p in (a.plates or "litolff,brahms").split(",") if p] if cmd == "run" else [a.plate], sample)
    if cmd == "arm":       # internal worker: --flag NAME=OFFV:ONV exactly as the parent wrote it
        flags = [(n, v.split(":")[0], v.split(":")[1]) for n, v in (f.split("=", 1) for f in a.flag)]
        run_arm(a.plate, a.arm, flags, a.mode, tag, pathlib.Path(a.work), [int(x) for x in a.pages.split(",") if x],
                gather_record=pathlib.Path(a.gathered) if a.gathered else None)
        return 0
    flags = parse_flags(a.flag)
    if not a.out:
        raise SystemExit("--out DIR is required")
    plates = [p for p in a.plates.split(",") if p]
    mode, notes = decide_from(a.mode, flags, a.allow_unknown_flag, a.replay_gathered)
    if os.environ.get("LANE_REPORT_SAMPLE"):
        notes.append("NOT THE FROZEN SAMPLE: %s (a development control)" % SAMPLE_PATH)
    if not flags:
        notes.append("no --flag: OFF and ON are the same tree (the identity control)")
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    global DETECTOR_CACHE
    if a.detector_cache:
        DETECTOR_CACHE = None if a.detector_cache == "off" else pathlib.Path(a.detector_cache)
    global CELL_MAP
    if a.cell_map:
        CELL_MAP = CELL_MAP_ROOT if a.cell_map == "master" else pathlib.Path(a.cell_map)
        if mode != "gather":
            notes.append("--cell-map applies to a re-gather only: --from %s replays the saved record's own cells" % mode)
            CELL_MAP = None
        else:
            for p in plates:
                notes.append("cells LOADED from master %s (%s) for both arms" % (cell_map_version(p), p))
    if a.make_baseline or a.baseline:
        if mode != "gather" or CELL_MAP is None:
            raise SystemExit("--make-baseline / --baseline shared need --from gather and --cell-map (the shared reading is a re-gather from the master cells)")
    if a.make_baseline:
        make_baseline(flags, plates, out, tag, min(4, max(1, a.workers)), sample,
                      check_pages=dict(resolve_check_page(c, plates, sample) for c in a.check_page))
        return 0
    baseline = None
    if a.baseline:
        checks = dict(resolve_check_page(c, plates, sample) for c in a.check_page)
        if not checks:
            raise SystemExit("--baseline shared needs --check-page [PLATE:]N: the one page this tree re-reads flag-off to prove the shared reading (rule 7)")
        baseline = dict(check_pages=checks, commit=a.baseline_commit, required=a.baseline_required, words=a.check_words)
    elif a.check_page or a.baseline_required:
        raise SystemExit("--check-page and --baseline-required only go with --baseline shared")
    rep = run_report(flags, plates, mode, out, tag, a.seed, min(4, max(1, a.workers)), sample, notes, reuse=a.reuse,
                     unjudged_tiles=min(12, max(0, a.unjudged_tiles)), baseline=baseline)
    print(render_text(rep))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
