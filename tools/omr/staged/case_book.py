"""ROADMAP 2.676 -- THE CASE BOOK, VERSION 1: a new rule is tried on Sean's answered bars, wrong and right, before any page is read.

    python3 -m tools.omr.staged.case_book build  [--name NAME] [--read DIR/NAME ...]      # make the book from saved reads + his bar truth
    python3 -m tools.omr.staged.case_book admit  [--name NAME] [--controls N]             # keep only the cases whose slice says what the page says
    python3 -m tools.omr.staged.case_book run    [--name NAME] (--cause C02c | --drawer accidentals | --case ID ...) [--env OMR_X=1 ...]
    python3 -m tools.omr.staged.case_book run    [--name NAME] --drawer accidentals --arm a:OMR_A=1 --arm all:OMR_A=1,OMR_B=1 [--jobs 4]
    python3 -m tools.omr.staged.case_book run    [--name NAME] --controls-whole [--env OMR_X=1 ...]   # every control, from the saved reads whole
    python3 -m tools.omr.staged.case_book stale  [--name NAME]                            # the GATHER readers landed since each gather
    python3 -m tools.omr.staged.case_book check-reference --read f078                     # the page-in-context reference vs the whole read (where it fits)
    python3 -m tools.omr.staged.case_book fixture --case ID --out FILE.json.gz           # cut a test fixture of real rows from the book
    python3 -m tools.omr.staged.case_book list   [--name NAME] [--refused]

PATH: STAGED, a CHECKING TOOL ONLY. It decides nothing, changes no reader, verdict or byte of any exported file (`reach.NOT_A_STAGE`,
`rule_kinds.INFRA`, `DERIVED_CHECK = True`). It runs the REAL deciding stages (`review.rerun.rebuild_gather` + `run_stages` +
`export.to_musicxml` under `lane_report.traced_export`) over saved GATHER rows, in child processes with every `OMR_*` switch unset
except the ones `--env` names.

WHY (Sean, 2026-12-26): *"Could we find a way to use the information that we have about the mistakes to test what we build without reading
pages?"* -- *"Yes plan it. If we are focusing on accidentals or ledger line notes I would like to focus just on those and do quick iterations
before sending to a page read."* -- and to the plan: *"Yes build it"*. The plan: loss-ledger FINDINGS "THE CASE BOOK, THE PLAN".

A CASE is one answered bar: his place (edition, page, system, staff, cell) and his bar number, and
  * its SLICE: the saved GATHER rows the planner proved a bar needs -- its whole staff line, every staff at that bar, every `page/<its page>`
    row, and the HEADER of every system of EVERY page of the read (all `staff/...` and `system/...` rows, the first bar's glyph and cell
    rows), with every row those rows name (`closure`; without it the rebuild raises `DanglingRowId`). THE CARRY: a meter printed on an
    earlier page is carried by the case's own rows (that page's staff rows and first bars are in the slice); nothing is injected. A case
    whose slice does not reach the header the reference reached is NOT admitted, and is counted under that reason.
  * the EXPECTED header (clef, key, meter in force at the bar in the reference's written file) -- an expectation the slice must reach again
    itself, never a value handed to it;
  * what the page DECIDED and WROTE for the bar (every written note and rest of it, the watched verdicts of its subjects), on the tree the
    book was built on -- a SAME-TREE re-decide of the case's whole page IN CONTEXT (the page, and the headers of every other page of the
    read), never the saved file (today's tree differs from it). The whole read itself is not the reference: re-decided whole, a three-page
    Brahms read peaked at 7.1 GB (over the machine's 6 GB per job); where the whole read fits (Litolff f013, f078) `check_reference`
    compares the page-in-context reference with it, bar by bar;
  * for a wrong mark, the loss-ledger row and its CAUSE (`loss_ledger` on the same-tree re-decide; the cause by `cause_of`, the two drawers);
  * a picture cut from the PDF, a bar and most of a staff of margin, for looking only; the gather's commit and the truth's commit.
  Right or wrong is NEVER stored: it is scored from his truth on every run (`bar_truth.score_file`).

TWO DRAWERS ONLY: `accidentals` (C02a a sign never read, C02b a sign read as another sign, C02c a sign bound to another note or left open,
C02d an accidental not carried through a tie) and `noteheads` (C01 a head placed a line or space off). A bar of another cause is built only
as a CONTROL, and only where it holds a right note of those two marks (a note with a printed sign bound to it; a far head the ledger readers
looked at).

ADMISSION (`admit`): a case is admitted only if its slice, re-decided, reproduces what the page (in context) decided and wrote for that bar -- every
written note and rest (kind, pitch, value, blue, onset) and every watched verdict -- and reaches the expected header. Cases that do not are
listed with the reason and never used. An empty comparison on both sides FAILS (`EmptyComparison`), never "agrees".

THE THREE NUMBERS (`run`, unset against ON): reads X = his wrong marks of the cases' causes now right; changes right = his right marks now not
right (must be 0, listed by bar); invents = a wrong writing ON has that unset had not (anything written that he did not answer as printed).
One line per publisher, and a picture of every bar that changed with a thin box at each changed mark's own size. A plant or a switch that
changes no written mark is reported as NO EFFECT, never as a pass.

SIDE BY SIDE AND SEVERAL ARMS (2.676 extension; Sean: *"Or a casebook that can handle multiple inputs"* -- *"Yes add it"*). The time of a
run goes to DECIDING each bar's slice (20-50 s a bar on one core: the slice carries every system's header of every page), not to loading
the saved read (about 1 s); a child grows to 1.5 GB (Litolff) - 3.5 GB (Brahms) over a batch. `--jobs N` runs N children at once, each a
chunk of one read's cases under one arm, after a memory guard (`fit_jobs`: the book's largest measured child peak for those reads against
available memory); results are joined by case and arm, so the summary does not depend on N or on which child finished first. `--arm
NAME:OMR_A=1,OMR_B=1` (repeatable): the unset arm decided once, one block per named arm in the order given. A plant goes into every arm but
the unset one (as it went into the one ON arm). Run folders carry the pid; `build` / `admit` / `check-reference` write the manifest under
the book's lock (`book_lock`), and every manifest write is atomic.

WHAT IT CANNOT SHOW: a new or changed GATHER reader (a GATHER reader is not run; version 2), anything the detector never boxed, bars outside
the slice, pages with no truth, whole-movement carries beyond the read's pages, other publishers. One page read per lane stays the proof.

THE BOOK lives machine-local (`library/_shared-records/case-book/<name>/`, never in git): `manifest.json`, `ref/<read>.json.gz` (the
same-tree outcome per answered bar, the ledger rows), `ref/<read>.musicxml.gz`, `slices/<case>.ids.json.gz`, `pictures/<case>.png`,
`runs/<stamp>/`.
"""
from __future__ import annotations

import argparse
import collections
import gc
import gzip
import json
import os
import pathlib
import re
import resource
import subprocess
import sys
import tempfile
import threading
import time
import xml.etree.ElementTree as ET
from fractions import Fraction
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from .run_meter import fewer_collections

#: An instrument, not a consumer: it names quantities of the saved read to REPORT and COMPARE them, never to decide.
DERIVED_CHECK = True

ROOT = pathlib.Path(__file__).resolve().parents[3]
LIB = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library")
BOOK_ROOT = LIB / "_shared-records" / "case-book"
DEFAULT_NAME = "v1"
#: The four truth reads the book was first built from (ROADMAP 2.676; gathered 2026-12-25 on 9cf6723b0).
FRESH_1225 = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/fresh-1225")
DEFAULT_READS = ("f013", "f0259", "f078", "br014")
PUBLISHER = {"litolff": "Litolff", "litolff-fullsize": "Litolff", "brahms": "Breitkopf"}

#: The verdict quantities a case's admission compares for every subject of its bar (the two drawers' deciders and what hangs on them).
WATCH = ("accidental", "accidental_owner", "accidental_is_not_an_accidental", "notehead_position", "pitch", "clef", "duration",
         "notehead_is_not_a_notehead")
#: The quantities whose rows say a ledger reader looked at a far head (the planner's `cases.py`).
FAR_QUANTITIES = ("far_head_ledger_position", "far_head_owner_ledger", "ledger_rung_ink", "off_staff_by_own_ink")
#: The rows a plant of "the field the decider reads" moves for a hollow head (ROADMAP 2.676 plan: the half-note reader's own row).
HALF_NOTE_READER_ROW = "half_note_heads_along_stem"
HEAD_PLACE_ROWS = ("notehead_staff_position", "notehead_staff_position_ink")

#: THE TWO DRAWERS: cause code -> (drawer, the cause in a musician's words). Ported from the ledger recount's `cause.py`
#: (scratch `ledger-1224/cause.py`, 2026-12-24) for these causes only; every other first loss is `None` here.
CAUSES = {
    "C01": ("noteheads", "head placed a line or space (or more) off"),
    "C02a": ("accidentals", "sign never read"),
    "C02b": ("accidentals", "sign read as another sign"),
    "C02c": ("accidentals", "sign bound to another note, or left open"),
    "C02d": ("accidentals", "accidental not carried through a tie"),
}
DRAWERS = ("accidentals", "noteheads")

_IDRE = re.compile(r"\b(?:obs|abs):\d+")


class EmptyComparison(RuntimeError):
    """Both sides of a comparison hold nothing: it proves nothing, so it FAILS (the planner's own control that passed while empty)."""


# ───────────────────────────── 1. places ─────────────────────────────

def place(subject: Optional[str]) -> Tuple[str, Tuple[int, ...]]:
    """`glyph/1/0/2/1/10` -> ('glyph', (1, 0, 2, 1, 10)); a subject with no numbers -> (kind, ())."""
    p = (subject or "").split("/")
    nums: List[int] = []
    for x in p[1:]:
        if not x.lstrip("-").isdigit():
            break
        nums.append(int(x))
    return p[0], tuple(nums)


def in_bar(subject: Optional[str], key: Tuple[int, int, int, int]) -> bool:
    k, n = place(subject)
    return k in ("glyph", "cell") and n[:4] == tuple(key)


def case_id(read: str, key: Tuple[int, int, int, int]) -> str:
    return "%s.p%d.s%d.st%d.c%d" % ((read,) + tuple(key))


def parse_case_id(cid: str) -> Tuple[str, Tuple[int, int, int, int]]:
    m = re.fullmatch(r"(.+)\.p(-?\d+)\.s(\d+)\.st(\d+)\.c(\d+)", cid)
    if not m:
        raise ValueError("not a case id: %r" % cid)
    return m.group(1), tuple(int(m.group(i)) for i in range(2, 6))


# ───────────────────────────── 2. the slice ─────────────────────────────

#: The slice levels. `book` is the one a case holds; `bar` and `cross` exist to show the admission control FAILING (a bar alone, and its
#: staff line and bar column without the page's other headers, tell a false story: the plan's 3 of 9 / 0 of 5, and Brahms bar 8's D-flat).
#: `page` is the REFERENCE: the case's whole page with the same headers of every other page (`book`'s carry) -- the whole read re-decided
#: does not fit the machine for Brahms (a 3-page read peaked at 7.1 GB, 2026-12-26), so the reference is the page in context, and the
#: build checks it against the whole read where the whole read fits (`check_reference`).
#: `light` (ROADMAP 2.700): `book` with the headers of only the pages the case needs -- its own page, the page where the meter was last read
#: (`light_header_pages`), and the first one -- instead of the headers of EVERY page of the movement (a whole-movement read made `book`
#: slices of 98k (Litolff) and 280k (Brahms) rows, 4-6x the three-page reads the book was first built from). A case whose light slice does
#: not reach the header its reference reached is refused as "header not reached", never helped by an injected value.
LEVELS = ("bar", "cross", "book", "light", "page")


def keeps(key: Tuple[int, int, int, int], level: str, header_pages: Optional[Iterable[int]] = None):
    """The predicate on a row's subject for one case's slice at `level` (before closure). `light` keeps the headers of `header_pages` and
    of the case's own page only."""
    P, S, ST, C = key
    if level not in LEVELS:
        raise ValueError("slice level %r (one of %s)" % (level, ", ".join(LEVELS)))
    hp = set(header_pages or ()) | {P}

    def keep(sub: str) -> bool:
        k, n = place(sub)
        if k == "document":
            return True
        if not n:
            return False
        if level in ("book", "page") or (level == "light" and n[0] in hp):   # every system's header on every (light: each needed) page: its staff and system rows and its first bar
            if k in ("staff", "system"):
                return True
            if k in ("glyph", "cell") and len(n) >= 4 and n[3] == 0:
                return True
        if n[0] != P:
            return False
        if k == "page" or level == "page":
            return True
        if len(n) < 2 or n[1] != S:
            return False
        if k == "system":
            return True
        if k == "staff":
            return level != "bar" or (len(n) >= 3 and n[2] == ST)
        if len(n) < 4:
            return False
        if level == "bar":
            return n[2] == ST and n[3] == C
        return n[2] == ST or n[3] == C
    return keep


def closure(seed: Iterable[dict], by_id: Dict[str, dict]) -> Tuple[List[dict], int]:
    """`seed` with every row its rows name (value, detail, basis), to a fixed point: (rows sorted by id, rows added)."""
    rows = {r["id"]: r for r in seed}
    frontier = list(rows.values())
    added = 0
    while frontier:
        want: Set[str] = set()
        for r in frontier:
            want.update(_IDRE.findall(json.dumps([r.get("value"), r.get("detail"), r.get("basis")], default=str)))
        new = [by_id[i] for i in want if i not in rows and i in by_id]
        for r in new:
            rows[r["id"]] = r
        added += len(new)
        frontier = new
    return sorted(rows.values(), key=lambda r: _row_no(r["id"])), added


def _row_no(row_id: str) -> int:
    try:
        return int(str(row_id).split(":")[-1])
    except ValueError:
        return 0


#: The staff rows that say a meter was read at the opening of a page (the template the meter is carried from).
METER_QUANTITIES = ("meter_template", "meter_template_at_bar")


def meter_pages(rec: dict) -> List[int]:
    """The pages of a saved read where a staff row reads the meter template (ink-read rows of the page's opening systems)."""
    return sorted({place(r["subject"])[1][0] for r in rec.get("observations", ()) if r["quantity"] in METER_QUANTITIES and r["subject"].startswith("staff/")
                   and place(r["subject"])[1]})


def light_header_pages(meter_at: Sequence[int], page: int) -> List[int]:
    """The pages whose openings a `light` slice of a bar on `page` carries besides its own: the last page before it that reads a meter
    template, and the first page that does (where the movement's meter was first printed)."""
    before = [q for q in sorted(meter_at) if q < page]
    return sorted(({before[-1], sorted(meter_at)[0]} if before else set()) - {page})


def slice_hash(rows: Iterable[dict]) -> str:
    """A hash of a slice's rows that does not depend on row ids (they are renumbered by every gather): each id named inside a row is
    replaced by its row's (subject, quantity, reader, rank among the slice's rows of that triple)."""
    import hashlib
    rows = sorted(rows, key=lambda r: _row_no(r["id"]))
    seen: collections.Counter = collections.Counter()
    name: Dict[str, str] = {}
    for r in rows:
        t = (r.get("subject"), r.get("quantity"), r.get("reader"))
        name[r["id"]] = "%s|%s|%s#%d" % (t + (seen[t],))
        seen[t] += 1
    h = hashlib.sha256()
    for r in rows:
        body = json.dumps({k: v for k, v in r.items() if k != "id"}, sort_keys=True, default=str)
        h.update(_IDRE.sub(lambda m: "<%s>" % name.get(m.group(0), "outside"), body).encode())
        h.update(b"\n")
    return h.hexdigest()[:20]


def case_hash(slice_rec: dict, truth_bar: dict) -> str:
    """What decides whether a case can be carried to a newer gather: its slice's rows and his answers for the bar."""
    import hashlib
    rows = list(slice_rec.get("observations", ())) + list(slice_rec.get("abstentions", ()))
    tb = {k: v for k, v in (truth_bar or {}).items() if k != "cell_box_page_px"}
    return hashlib.sha256((slice_hash(rows) + json.dumps(tb, sort_keys=True, default=str)).encode()).hexdigest()[:20]


def slice_rows(rec: dict, key: Tuple[int, int, int, int], level: str = "book", by_id: Optional[Dict[str, dict]] = None,
               header_pages: Optional[Sequence[int]] = None) -> Tuple[dict, dict]:
    """(the slice as a record, {seed, closure, rows}) for one case at `level`, cut from a saved GATHER record. `light`: the headers of
    `header_pages` (default `light_header_pages` of this record) and of the case's page."""
    if by_id is None:
        by_id = rows_by_id(rec)
    if level == "light" and header_pages is None:
        header_pages = light_header_pages(meter_pages(rec), key[0])
    keep = keeps(key, level, header_pages)
    seed = [r for r in rec.get("observations", ()) if keep(r["subject"])] + [r for r in rec.get("abstentions", ()) if keep(r["subject"])]
    rows, added = closure(seed, by_id)
    return as_record(rows, rec.get("format")), dict(level=level, seed=len(seed), closure=added, rows=len(rows),
                                                    **(dict(header_pages=sorted(set(header_pages or ()) | {key[0]})) if level == "light" else {}))


def rows_by_id(rec: dict) -> Dict[str, dict]:
    out = {r["id"]: r for r in rec.get("observations", ())}
    out.update({r["id"]: r for r in rec.get("abstentions", ())})
    return out


def as_record(rows: Iterable[dict], fmt: Any = None) -> dict:
    rows = list(rows)
    return {"format": fmt, "verdicts": [], "observations": [r for r in rows if str(r["id"]).startswith("obs")],
            "abstentions": [r for r in rows if str(r["id"]).startswith("abs")]}


def select(rec: dict, ids: Iterable[str]) -> dict:
    by = rows_by_id(rec)
    return as_record((by[i] for i in sorted(set(ids), key=_row_no) if i in by), rec.get("format"))


# ───────────────────────────── 3. the plant (a control that must be able to fail) ─────────────────────────────

def plant(rec: dict, subject: str, quantity: str, delta: int = 1) -> Tuple[dict, int]:
    """A copy of `rec` with `subject`'s `quantity` rows moved `delta` steps (a line or space each), as a changed reader would file them:
    the value, and the detail fields that say the same place (`rounded`, `head_place_from_ink`; for the half-note reader's own row its
    `heads[head].step`). Returns (record, rows moved); 0 rows moved is reported, never a pass."""
    moved = 0
    out_obs = []
    for r in rec.get("observations", ()):
        if r["subject"] == subject and r["quantity"] == quantity and isinstance(r.get("value"), (int, float)) and not isinstance(r.get("value"), bool):
            d = dict(r.get("detail") or {})
            for k in ("rounded", "head_place_from_ink"):
                if isinstance(d.get(k), (int, float)):
                    d[k] = d[k] + delta
            if quantity == HALF_NOTE_READER_ROW and isinstance(d.get("heads"), list) and isinstance(d.get("head"), int) and d["head"] < len(d["heads"]):
                hs = [dict(h) for h in d["heads"]]
                hs[d["head"]]["step"] = hs[d["head"]]["step"] + delta
                d["heads"] = hs
            r = dict(r, value=r["value"] + delta, detail=d)
            moved += 1
        out_obs.append(r)
    return dict(rec, observations=out_obs), moved


# ───────────────────────────── 4. deciding and reading back ─────────────────────────────

@fewer_collections()          # ROADMAP 2.770: the rebuild and the export too, not the deciding stages alone
def decide(rec: dict) -> Tuple[dict, str, dict]:
    """The real deciding stages over `rec`'s GATHER rows: (record json with verdicts, the traced MusicXML, the export report)."""
    from .review import rerun as RR
    from . import export as E, lane_report as L
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    j, summ = log.to_json(), log.summary()
    del log
    with L.traced_export():
        xml, report = E.to_musicxml({"record": j, "summary": summ})
    release_spelled()
    return j, xml, report


def release_spelled() -> None:
    """Let go of every finished Log. `record._SPELLED` (ROADMAP 2.249, speed only) keeps recently spelled bases up to 20M ids,
    each entry holding its `LazyBasis` and through it the WHOLE `Log` it came from: one page-sized decide leaves its Log alive
    (about 220 MB on a Litolff book slice), and a child deciding many cases grows by that per case until the 20M budget. Found
    2026-12-26 by walking the referrers of a dead case's Log. Emptying the cache between decides changes no output (it is
    re-spelled on the next read)."""
    from . import record as R
    R._SPELLED.clear()
    R._SPELLED_IDS[0] = 0


def written(xml: str, observations: Sequence[dict]) -> Dict[str, list]:
    """{written glyph key: [kind, pitch, value type, blue, onset]} -- every note and rest the file writes, by the glyph it was written from."""
    from . import lane_report as L
    sym = L.parse_symbols(xml, L.glyph_boxes(observations))
    return {h["rg"]: [h["kind"], h.get("pitch"), h.get("type"), h.get("blue"), str(h.get("onset"))] for h in sym["hosts"] if h.get("rg")}


def headers_in_force(xml: str) -> Dict[str, dict]:
    """{written glyph key: {clef, key, meter}} -- the header in force where each note or rest of the file stands (its part's last
    `<attributes>` before it). What the written file says, not a verdict."""
    out: Dict[str, dict] = {}
    root = ET.fromstring(xml)
    for part in root.iter("part"):
        clef: Dict[str, str] = {}
        key = meter = None
        for m in part.findall("measure"):
            for el in m:
                if el.tag == "attributes":
                    for c in el.findall("clef"):
                        clef[c.get("number") or "1"] = "%s%s" % (c.findtext("sign") or "?", c.findtext("line") or "")
                    k = el.find("key")
                    if k is not None:
                        key = k.findtext("fifths")
                    t = el.find("time")
                    if t is not None:
                        meter = "%s/%s" % (t.findtext("beats"), t.findtext("beat-type"))
                elif el.tag == "note" and el.get("rg"):
                    st = el.findtext("staff") or "1"
                    out.setdefault(el.get("rg"), dict(clef=clef.get(st) or clef.get("1"), key=key, meter=meter))
    return out


def bar_outcome(j: dict, xml: str, key: Tuple[int, int, int, int], wr: Optional[Dict[str, list]] = None,
                hdr: Optional[Dict[str, dict]] = None) -> dict:
    """What a decide wrote and decided for ONE bar: written notes/rests, the watched verdicts of its subjects, the header in force."""
    wr = written(xml, j["observations"]) if wr is None else wr
    hdr = headers_in_force(xml) if hdr is None else hdr
    w = {rg: v for rg, v in wr.items() if in_bar(rg, key)}
    v = {"%s|%s" % (x["subject"], x["quantity"]): [x["outcome"], json.dumps(x.get("value"), default=str, sort_keys=True), x.get("decider"),
                                                    x.get("reason")]
         for x in j["verdicts"] if x["quantity"] in WATCH and in_bar(x["subject"], key)}
    hs = sorted({json.dumps(hdr[rg], sort_keys=True) for rg in w if rg in hdr})
    return dict(written=w, verdicts=v, header=[json.loads(h) for h in hs])


def _no_ids(v: Any) -> Any:
    """`v` with every row id named inside it (`obs:031100`) made one token: a decide numbers the rows it logs by what the slice holds, so the
    id of a row a verdict names (a shared stem) differs between a page and a slice with nothing else different (2.700, found on v2light)."""
    return _IDRE.sub("<row>", json.dumps(v, sort_keys=True, default=str)) if v is not None else None


def compare(a: dict, b: dict) -> List[str]:
    """The differences between two bar outcomes, as lines; `EmptyComparison` when both are empty (nothing written, nothing decided)."""
    if not (a.get("written") or a.get("verdicts")) and not (b.get("written") or b.get("verdicts")):
        raise EmptyComparison("both sides of the comparison are empty: nothing written and nothing decided in the bar")
    out = []
    for part in ("written", "verdicts"):
        x, y = a.get(part) or {}, b.get(part) or {}
        for k in sorted(set(x) | set(y)):
            if _no_ids(x.get(k)) != _no_ids(y.get(k)):
                out.append("%s %s: %s -> %s" % (part, k, x.get(k), y.get(k)))
    if a.get("header") != b.get("header"):
        out.append("header: %s -> %s" % (a.get("header"), b.get("header")))
    return out


# ───────────────────────────── 5. scoring against his truth (never stored) ─────────────────────────────

def score_bar(xml: str, observations: Sequence[dict], plate: str, page: int, his_bars: List[dict], key: Tuple[int, int, int, int],
              work: pathlib.Path) -> List[dict]:
    """His items of ONE bar scored against a written file (`bar_truth.score_file`, paired by place through the file's own glyph boxes).
    `his_bars` = his answered bars of the page (the whole page, so the scorer's arc edges are its own)."""
    from . import bar_truth as BT
    boxes = [o for o in observations if o.get("quantity") == "glyph_box" and place(o.get("subject"))[1][:1] == (page,)]
    work.mkdir(parents=True, exist_ok=True)
    # the pid in the name: `work/` is shared by every run on the book (two arms of one case, or two lanes, score the same key at once)
    rec = work / ("score.%d.%d.%d.%d.%d.json" % (tuple(key) + (os.getpid(),)))
    rec.write_text(json.dumps({"observations": boxes}, default=str))
    try:
        res = BT.score_file(xml, plate, [page], truth={(plate, page): his_bars}, record=rec)
    finally:
        rec.unlink()
    return [dict(kind=i["kind"], sub=i["sub"], verdict=i["verdict"], truth=i.get("truth"), got=i.get("got"), flag=i.get("flag"))
            for i in res["items"] if (i["page"], i["system"], i["staff"], i["cell"]) == tuple(key)]


def three_numbers(rows: Sequence[dict]) -> dict:
    """From per-case pairs of scored items (unset `a`, ON `b`, and the case's wrong `targets`): reads, changes right, invents, moved.
    `EmptyComparison` if no item was scored on either side."""
    n_a = sum(len(r["a"]) for r in rows)
    n_b = sum(len(r["b"]) for r in rows)
    if n_a == 0 and n_b == 0:
        raise EmptyComparison("no item of his was scored on either side: the run compared nothing")
    out = dict(cases=len(rows), items_unset=n_a, items_on=n_b, reads=0, changes_right=0, invents=0, other_moved=0, lists=collections.defaultdict(list))
    for r in rows:
        A = {(i["kind"], i["sub"]): i for i in r["a"]}
        B = {(i["kind"], i["sub"]): i for i in r["b"]}
        wrong_a = {(i["kind"], i["sub"], i.get("got")) for i in r["a"] if i["verdict"] == "wrong"}
        for k in sorted(set(A) | set(B)):
            a, b = A.get(k), B.get(k)
            va, vb = (a or {}).get("verdict"), (b or {}).get("verdict")
            if va == "right" and vb != "right":
                out["changes_right"] += 1
                out["lists"]["changes_right"].append("%s %s %s: right -> %s (%s)" % (r["case"], r["where"], k[1], vb, (b or {}).get("got")))
            elif vb == "wrong" and (k[0], k[1], (b or {}).get("got")) not in wrong_a:
                out["invents"] += 1
                out["lists"]["invents"].append("%s %s %s %s: %s -> wrote %s" % (r["case"], r["where"], k[0], k[1], va, (b or {}).get("got")))
            elif k[1] in r.get("targets", ()) and k[0] == "pitch" and va != "right" and vb == "right":
                out["reads"] += 1
                out["lists"]["reads"].append("%s %s %s: %s -> right" % (r["case"], r["where"], k[1], va))
            elif va != vb or (a or {}).get("got") != (b or {}).get("got"):
                out["other_moved"] += 1
                out["lists"]["other_moved"].append("%s %s %s %s: %s %s -> %s %s" % (r["case"], r["where"], k[0], k[1], va, (a or {}).get("got"),
                                                                                     vb, (b or {}).get("got")))
    out["lists"] = dict(out["lists"])
    return out


# ───────────────────────────── 6. the cause (the two drawers) ─────────────────────────────

def cause_of(row: dict) -> Optional[str]:
    """The cause code of ONE loss-ledger first-loss row, for the two drawers only (None for any other cause). The words and the order are
    the 12-24 ledger recount's (`cause.py`): a note one or more steps off is the head's place; an accidental-only loss is the sign's --
    at EXPORT not carried through a tie, at `apply_printed_accidental` read as another sign, at an owner or not-an-accidental decider
    bound elsewhere or left open, otherwise never read."""
    if not row.get("first_loss", True):
        return None
    if row.get("kind") == "slash" or row.get("kind") == "clef" or any(w in str(row.get("reader") or "") for w in ("clef_carried", "clef_change")):
        return None
    loss, st, rd = row.get("loss"), str(row.get("stage") or ""), str(row.get("reader") or "")
    if loss in ("note one step off", "note two or more steps off"):
        return "C01"
    if loss == "note: accidental only":
        if st.startswith("EXPORT"):
            return "C02d"
        if "apply_printed_accidental" in rd:
            return "C02b"
        if "accidental_owner" in rd or "accidental_is_not" in rd:
            return "C02c"
        return "C02a"
    return None


def drawer_of(code: Optional[str]) -> Optional[str]:
    return CAUSES[code][0] if code in CAUSES else None


# ───────────────────────────── 7. pictures ─────────────────────────────

def picture(pdf: pathlib.Path, page: int, box_px: Sequence[float], out: pathlib.Path, dpi_page: float = 600.0, dpi_out: int = 150,
            marks: Sequence[Sequence[float]] = ()) -> pathlib.Path:
    """The bar cut from the PDF (`clip`, never the page raster), with one bar and most of a staff of margin; `marks` = page-pixel boxes
    drawn as thin boxes at their own size. For looking only."""
    import fitz
    x0, y0, x1, y1 = (float(v) for v in box_px)
    w, h = x1 - x0, y1 - y0
    k = 72.0 / dpi_page
    doc = fitz.open(str(pdf))
    try:
        pg = doc[page]
        clip = fitz.Rect(max(0, (x0 - w) * k), max(0, (y0 - 0.8 * h) * k), (x1 + w) * k, (y1 + 0.8 * h) * k) & pg.rect
        pix = pg.get_pixmap(dpi=dpi_out, clip=clip, alpha=False)
        out.parent.mkdir(parents=True, exist_ok=True)
        pix.save(str(out))
    finally:
        doc.close()
    if marks:
        from PIL import Image, ImageDraw
        im = Image.open(out).convert("RGB")
        dr = ImageDraw.Draw(im)
        s = dpi_out / dpi_page
        ox, oy = clip.x0 / k, clip.y0 / k
        for b in marks:
            dr.rectangle([(b[0] - ox) * s - 1, (b[1] - oy) * s - 1, (b[2] - ox) * s + 1, (b[3] - oy) * s + 1], outline=(208, 0, 0), width=1)
        im.save(out)
    return out


# ───────────────────────────── 8. git: commits and stale readers ─────────────────────────────

def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=str(ROOT), capture_output=True, text=True, timeout=60).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def gather_files() -> List[str]:
    """The GATHER files of the staged path (`reach.STAGE_OF_FILE`)."""
    from . import reach
    return sorted("tools/omr/staged/" + f for f, st in reach.STAGE_OF_FILE.items() if st == "GATHER")


def stale_lines(commit: Optional[str]) -> List[str]:
    """Commits on the GATHER files since `commit` (the gather's tree): what a count on this gather lacks."""
    if not commit:
        return ["gather commit unknown: cannot say which GATHER readers it lacks"]
    if not _git("cat-file", "-t", commit):
        return ["gather commit %s is not in this repository" % commit[:10]]
    log = _git("log", "--format=%h %ad %s", "--date=short", "%s..HEAD" % commit, "--", *gather_files())
    return [l for l in log.splitlines() if l] or []


def truth_commit(path: pathlib.Path) -> str:
    try:
        rel = str(path.relative_to(ROOT)) if path.is_absolute() else str(path)
    except ValueError:              # a truth directory outside the repository (a test's)
        return ""
    return _git("log", "-1", "--format=%H", "--", rel)


# ───────────────────────────── 9. the book on disk ─────────────────────────────

def book_dir(name: str) -> pathlib.Path:
    return pathlib.Path(os.environ.get("CASE_BOOK_ROOT") or BOOK_ROOT) / name


def _wjson(path: pathlib.Path, obj: Any) -> None:
    """Written to a file of its own beside `path` and moved into place: a reader (another lane's `run`) never sees half a manifest."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(".%s.%d.tmp" % (path.name, os.getpid()))
    if path.suffix == ".gz":
        with gzip.open(tmp, "wt") as fh:
            json.dump(obj, fh, default=str)
    else:
        tmp.write_text(json.dumps(obj, indent=1, default=str))
    os.replace(tmp, path)


#: The lock `build`, `admit` and `check-reference` hold while they read, change and write the book's manifest (a directory: `mkdir` is
#: atomic). Its owner (pid, command, time) is written inside. A lock is released by its owner only; one whose owner is gone is REPORTED
#: with its age and owner, never removed by this tool.
LOCK_NAME = ".manifest.lock"


class BookLocked(SystemExit):
    """Another process holds (or held, and left) the book's manifest lock."""


def _pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


class book_lock:
    """`with book_lock(bd, "admit"):` -- the manifest is this process's until the block ends (released in a finally)."""

    def __init__(self, bd: pathlib.Path, what: str):
        self.path, self.what = pathlib.Path(bd) / LOCK_NAME, what

    def __enter__(self) -> "book_lock":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            self.path.mkdir()
        except FileExistsError:
            raise BookLocked(self.held_message()) from None
        (self.path / "owner.json").write_text(json.dumps(dict(pid=os.getpid(), what=self.what, since=time.time(),
                                                               since_text=time.strftime("%Y-%m-%d %H:%M:%S"), argv=sys.argv)))
        return self

    def __exit__(self, *exc: Any) -> None:
        try:
            own = json.loads((self.path / "owner.json").read_text())
        except (OSError, ValueError):
            own = {}
        if own.get("pid") == os.getpid():       # only ever our own lock
            (self.path / "owner.json").unlink()
            self.path.rmdir()

    def held_message(self) -> str:
        try:
            own = json.loads((self.path / "owner.json").read_text())
        except (OSError, ValueError):
            own = {}
        pid = own.get("pid")
        age = time.time() - (own.get("since") or self.path.stat().st_mtime)
        alive = isinstance(pid, int) and _pid_alive(pid)
        who = "pid %s (%s, %s), taken %s ago at %s" % (pid, own.get("what") or "owner unknown", "RUNNING" if alive else "NOT RUNNING",
                                                         "%dh%02dm%02ds" % (age // 3600, age % 3600 // 60, age % 60), own.get("since_text") or "?")
        if alive:
            return ("case book: %s cannot start -- the book's manifest is locked by %s. Two writers would clobber the index: wait for it to "
                    "finish and start again. (lock: %s)" % (self.what, who, self.path))
        return ("case book: %s cannot start -- a STALE lock: %s. This tool never removes a lock; check that nothing writes the book, then "
                "remove it yourself: rm %s/owner.json && rmdir %s" % (self.what, who, self.path, self.path))


def new_run_dir(parent: pathlib.Path, prefix: str = "") -> Tuple[str, pathlib.Path]:
    """A run folder of its own: the time (sortable) and this process's pid, made with `mkdir` so two runs started in the same second by
    two lanes never share one."""
    base = prefix + time.strftime("%Y%m%d-%H%M%S") + "-p%d" % os.getpid()
    parent.mkdir(parents=True, exist_ok=True)
    for n in range(100):
        stamp = base if n == 0 else "%s.%d" % (base, n)
        try:
            (parent / stamp).mkdir()
            return stamp, parent / stamp
        except FileExistsError:
            continue
    raise RuntimeError("no free run folder under %s" % parent)


def _rjson(path: pathlib.Path) -> Any:
    if path.suffix == ".gz":
        with gzip.open(path, "rt") as fh:
            return json.load(fh)
    return json.loads(path.read_text())


def load_manifest(name: str) -> dict:
    p = book_dir(name) / "manifest.json"
    if not p.exists():
        raise SystemExit("no case book %r at %s: run `python3 -m tools.omr.staged.case_book build --name %s` first" % (name, p.parent, name))
    return _rjson(p)


def du(path: pathlib.Path) -> int:
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file())


# ───────────────────────────── 10. children (one process per read and arm: a clean switch set, memory given back) ─────────────────────────────

def _clean_env(env: Dict[str, str]) -> Dict[str, str]:
    e = {k: v for k, v in os.environ.items() if not k.startswith("OMR_")}
    e.update(OMR_SURYA_KEEP_ALIVE="0", PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(ROOT))
    e.update(env)
    return e


def run_child(job: dict, env: Optional[Dict[str, str]] = None, log=print) -> dict:
    """Run one job in a fresh process (`_child`), its `OMR_*` switches exactly `env`; returns its result with `peak_rss_mb` and `seconds`."""
    with tempfile.TemporaryDirectory(prefix="case_book.") as td:
        jp, op = pathlib.Path(td) / "job.json", pathlib.Path(td) / "out.json"
        jp.write_text(json.dumps(dict(job, out=str(op)), default=str))
        t = time.time()
        proc = subprocess.Popen([sys.executable, "-u", "-m", "tools.omr.staged.case_book", "_child", str(jp)], cwd=str(ROOT), env=_clean_env(env or {}),
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        with _LIVE_LOCK:
            _LIVE[proc.pid] = proc
        try:
            tail: List[str] = []
            for line in proc.stdout:
                line = line.rstrip()
                tail = (tail + [line])[-40:]
                if line.startswith("[case_book]"):
                    log("    " + line[len("[case_book] "):])
            rc = proc.wait()
        finally:
            with _LIVE_LOCK:
                _LIVE.pop(proc.pid, None)
        if rc != 0 or not op.exists():
            raise RuntimeError("case_book child %s exited %s:\n%s" % (job.get("op"), rc, "\n".join(tail)))
        res = json.loads(op.read_text())
        res["seconds"] = round(time.time() - t, 1)
        res["peak_rss_mb"] = res.get("peak_rss_mb") or resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1048576
        return res


#: Cases per child process. Before `release_spelled` each re-decide left its whole `Log` alive (about 220 MB a case on Litolff, the
#: holder `record._SPELLED`); with it one Log stays alive and the child still grows about 50 MB a case (the allocator keeping freed
#: pages, measured 2026-12-26 over 5 cases: 876 -> 1192 MB), so a child still takes a batch and exits, giving the memory back.
BATCH = 30


def run_batched(job: dict, env: Optional[Dict[str, str]] = None, log=print, batch: int = BATCH) -> dict:
    """`run_child` over `job["cases"]` in batches of `batch` (one fresh process each): the cases' results joined, the largest peak kept."""
    cs = job["cases"]
    out = dict(read=job.get("read"), cases=[], seconds=0.0, peak_rss_mb=0, children=0)
    for i in range(0, len(cs), batch):
        r = run_child(dict(job, cases=cs[i:i + batch]), env=env, log=log)
        out["cases"] += r["cases"]
        out["seconds"] = round(out["seconds"] + r["seconds"], 1)
        out["peak_rss_mb"] = max(out["peak_rss_mb"], r["peak_rss_mb"])
        out["children"] += 1
    return out


#: The children this process started and has not yet reaped, by pid: on a failure in one worker the others are stopped BY PID (never
#: by name: other lanes run the same command).
_LIVE: Dict[int, subprocess.Popen] = {}
_LIVE_LOCK = threading.Lock()

#: A worker's memory when the book has measured none for these reads: the largest peak measured so far (Brahms, a batch of 19, 3.5 GB).
JOB_MB_DEFAULT = 3800
#: Memory kept free beside the workers (the machine's other jobs, the parent itself).
RESERVE_MB = 2048


def measured_job_mb(bd: pathlib.Path, man: dict, reads: Iterable[str]) -> Tuple[int, str]:
    """The largest peak a child of this book measured for any of `reads`: each run's `summary.json` (`peak_rss_mb`, by arm/read) and each
    read's admission peak in the manifest. (MB, where it came from); `JOB_MB_DEFAULT` when nothing was measured."""
    reads = set(reads)
    best, src = 0, ""
    for rd in reads:
        v = (man.get("reads", {}).get(rd) or {}).get("admit_peak_rss_mb")
        if isinstance(v, (int, float)) and v > best:
            best, src = int(v), "the admission of %s" % rd
    for p in sorted((bd / "runs").glob("*/summary.json")) if (bd / "runs").exists() else ():
        try:
            pk = json.loads(p.read_text()).get("peak_rss_mb") or {}
        except (OSError, ValueError):
            continue
        for k, v in pk.items():
            if k.split("/")[-1] in reads and isinstance(v, (int, float)) and v > best:
                best, src = int(v), "run %s (%s)" % (p.parent.name, k)
    if not best:
        return JOB_MB_DEFAULT, "nothing measured for these reads: the default %d MB" % JOB_MB_DEFAULT
    return best, src


def available_mb() -> int:
    """Memory the system can give without swapping (`psutil.virtual_memory().available`: free + inactive pages on macOS); -1 unknown."""
    try:
        import psutil
        return int(psutil.virtual_memory().available // 1048576)
    except Exception:       # noqa: BLE001 -- a measurement
        return -1


def fit_jobs(jobs: int, job_mb: int, why: str, log=print, avail: Optional[int] = None) -> int:
    """The memory guard: no more workers than (available memory - `RESERVE_MB`) / a worker's measured peak; at least one. Says what it
    measured, and says it plainly when it lowers the number asked for."""
    avail = available_mb() if avail is None else avail
    if avail < 0:
        log("memory guard: available memory unknown (no psutil); --jobs %d kept as asked" % jobs)
        return jobs
    fit = max(1, (avail - RESERVE_MB) // max(1, job_mb))
    log("memory guard: available %d MB (psutil virtual_memory().available), %d MB kept free; a worker peaks at about %d MB (%s): room for %d"
        % (avail, RESERVE_MB, job_mb, why, fit))
    if jobs > fit:
        log("memory guard: --jobs %d LOWERED to %d -- %d workers at %d MB would not fit in %d MB" % (jobs, fit, jobs, job_mb, avail - RESERVE_MB))
        return int(fit)
    return jobs


def run_units(units: Sequence[dict], jobs: Optional[int], log=print) -> Dict[Any, dict]:
    """Run each unit (`job`, `env`, `key`, `label`) in a child of its own: one after another when `jobs` is None or 1, else on `jobs`
    worker threads each driving one child at a time, the longest units first (`cost`). Results by `key`: nothing depends on which
    finished first. One failure stops the other children (by pid) and is raised."""
    out: Dict[Any, dict] = {}
    if not jobs or jobs <= 1:
        for u in units:
            out[u["key"]] = run_child(u["job"], env=u["env"], log=log)
        return out
    from concurrent.futures import ThreadPoolExecutor, as_completed
    order = sorted(units, key=lambda u: -float(u.get("cost") or 0))
    lock = threading.Lock()

    def one(u: dict) -> dict:
        lab = u.get("label") or str(u["key"])

        def say(s: str) -> None:
            with lock:
                log("  [%s]%s" % (lab, s))
        return run_child(u["job"], env=u["env"], log=say)

    with ThreadPoolExecutor(max_workers=jobs) as ex:
        futs = {ex.submit(one, u): u for u in order}
        try:
            for f in as_completed(futs):
                out[futs[f]["key"]] = f.result()
        except BaseException:
            for f in futs:
                f.cancel()
            with _LIVE_LOCK:
                live = list(_LIVE.items())
            for pid, p in live:
                log("stopping worker child pid %d" % pid)
                p.terminate()
            raise
    return out


def plan_units(op: str, man: dict, bd: pathlib.Path, arms: Sequence[Tuple[str, Dict[str, str]]], cases: Sequence[dict], jobs: Optional[int],
               case_job) -> List[dict]:
    """The units of a run or an admission: per arm, per read (sorted), the read's cases in chunks. Serial (`jobs` None): chunks of `BATCH`,
    arm after arm -- today's order exactly. With `jobs`: each read's cases cut so the arms together fill the workers, never more than
    `BATCH` a chunk (a child grows about 50-95 MB a case). `case_job(arm, c)` makes one case's entry."""
    units = []
    per_arm = max(1, (jobs or 1) // max(1, len(arms)))
    for arm, env in arms:
        for rd in sorted({c["read"] for c in cases}):
            cs = [c for c in cases if c["read"] == rd]
            size = BATCH if not jobs else min(BATCH, max(1, -(-len(cs) // per_arm)))
            info = man["reads"][rd]
            for i in range(0, len(cs), size):
                part = cs[i:i + size]
                units.append(dict(key=(arm, rd, i), arm=arm, read=rd, env=env, label="%s/%s#%d" % (arm, rd, i // size),
                                  cost=sum(float((c.get("slice") or {}).get("rows") or 1) for c in part),
                                  job=dict(op=op, read=rd, gathered=info["gathered"], plate=info["plate"], work=str(bd / "work"),
                                           cases=[case_job(arm, c) for c in part])))
    return units


def gather_units(units: Sequence[dict], results: Dict[Any, dict]) -> Dict[str, dict]:
    """{arm: {cases: {id: result}, peak_rss_mb: {read: MB}, seconds: {read: s}, children: n}} -- joined by key, in the units' own order."""
    out: Dict[str, dict] = {}
    for u in units:
        r = results[u["key"]]
        a = out.setdefault(u["arm"], dict(cases={}, peak_rss_mb={}, seconds={}, children=0))
        for x in r["cases"]:
            a["cases"][x["id"]] = x
        a["peak_rss_mb"][u["read"]] = max(a["peak_rss_mb"].get(u["read"], 0), r["peak_rss_mb"])
        a["seconds"][u["read"]] = round(a["seconds"].get(u["read"], 0.0) + r["seconds"], 1)
        a["children"] += 1
    return out


def _say(*a: Any) -> None:
    print("[case_book]", *a, flush=True)


def _rss_mb() -> int:
    try:
        import psutil
        return int(psutil.Process().memory_info().rss // 1048576)
    except Exception:       # noqa: BLE001 -- a measurement, never a decision
        return -1


def _peak_mb() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1048576


def _load_gathered(path: str) -> dict:
    from .record_io import load_record
    r = load_record(path)
    rec = r.get("record", r)
    rec["verdicts"] = []
    return rec


def _child(job_path: str) -> int:
    job = json.loads(pathlib.Path(job_path).read_text())
    op = job["op"]
    res: Dict[str, Any]
    if op == "ref":
        res = _child_ref(job)
    elif op in ("admit", "arm"):
        res = _child_cases(job)
    elif op == "whole":
        res = _child_whole(job)
    else:
        raise SystemExit("unknown child op %r" % op)
    res["peak_rss_mb"] = _peak_mb()
    pathlib.Path(job["out"]).write_text(json.dumps(res, default=str))
    return 0


def _child_ref(job: dict) -> dict:
    """THE SAME-TREE REFERENCE: the whole saved read re-decided on this tree; per answered bar what it wrote and decided and the header in
    force; the loss ledger on it; the far / signed notes. Written once per read into the book."""
    from . import lane_report as L, loss_ledger as LL, bar_truth as BT, red_bar_reasons as RBR
    from .judged import _QUANTITIES as JQ
    t = time.time()
    full = _load_gathered(job["gathered"])
    pages = job["pages"]
    far = sorted({r["subject"] for r in full["observations"] if r["quantity"] in FAR_QUANTITIES and r["subject"].startswith("glyph/")
                  and place(r["subject"])[1][0] in set(pages)})
    rec, rinfo = slice_rows(full, (pages[0], 0, 0, 0), "page")
    del full
    _say("loaded %s p%s in context: %d rows (%.1fs, rss %d MB)" % (job["read"], pages[0], rinfo["rows"], time.time() - t, _rss_mb()))
    from .review import rerun as RR
    from . import export as E
    log, _ = RR.rebuild_gather(rec)
    del rec
    gc.collect()
    RR.run_stages(log)
    j, summ = log.to_json(), log.summary()
    del log
    gc.collect()
    t_dec = time.time() - t
    with L.traced_export():
        xml, report = E.to_musicxml({"record": j, "summary": summ})
    _say("decided + exported %s (%.0fs, rss %d MB)" % (job["read"], time.time() - t, _rss_mb()))
    obs = j["observations"]
    wr = written(xml, obs)
    hdr = headers_in_force(xml)
    keys = [tuple(k) for k in job["keys"]]
    outcomes = {"%d/%d/%d/%d" % k: bar_outcome(j, xml, k, wr, hdr) for k in keys}
    signed = sorted({str(v.get("value")) for v in j["verdicts"] if v["quantity"] == "accidental_owner" and v["outcome"] == "decided" and v.get("value")})
    boxes = {o["subject"]: (o.get("detail") or {}).get("bbox_page_px") for o in obs if o.get("quantity") == "glyph_box" and place(o["subject"])[1][:1] and
             place(o["subject"])[1][0] in set(pages)}
    # the ledger reads the arm files lane_report writes; written to a scratch folder, read, and removed
    work = pathlib.Path(job["work"])
    work.mkdir(parents=True, exist_ok=True)
    stem = work / job["read"]
    sym = L.parse_symbols(xml, L.glyph_boxes(obs))
    cp = set(pages)
    sym_out = dict(hosts=[h for h in sym["hosts"] if h["page"] is None or h["page"] in cp], loose=[d for d in sym["loose"] if d.get("page") is None or d["page"] in cp],
                   unprinted=sym["unprinted"], red_bar_reasons=RBR.restrict(report["red_bar_reasons"], cp))
    (work / (job["read"] + ".musicxml")).write_text(xml)
    mini = {"observations": [o for o in obs if o.get("quantity") == "glyph_box"], "abstentions": [],
            "verdicts": [v for v in j["verdicts"] if v["quantity"] in JQ], "lean_reads": L.lean_reads(j, cp)}
    (work / (job["read"] + ".mini-record.json")).write_text(json.dumps(mini, default=str))
    (work / (job["read"] + ".symbols.json")).write_text(json.dumps(sym_out, default=str))
    (work / (job["read"] + ".extra.json")).write_text(json.dumps([v for v in j["verdicts"] if v["quantity"] in L.EXTRA_QUANTITIES], default=str))
    del j, mini, sym
    gc.collect()
    truth = {k: v for k, v in BT.load_truth(job["plate"]).items() if k[1] in cp}
    r = LL.complete(LL.Read(plate=job["plate"], pages=pages, xml=pathlib.Path(str(stem) + ".musicxml"), source="case book reference " + job["read"]))
    rows, right, info = LL.ledger_for_read(r, truth=truth, log=lambda *a: None)
    sc = BT.score_file(xml, job["plate"], pages, truth=truth, record=pathlib.Path(str(stem) + ".mini-record.json"))
    keep_row = ("page", "system", "staff", "cell", "where", "kind", "bt_kind", "sub", "his", "ours", "verdict", "loss", "stage", "reader", "reason",
                "first_loss", "hanging", "who")
    ledger = [{k: x.get(k) for k in keep_row} for x in rows]
    items = [dict(page=i["page"], system=i["system"], staff=i["staff"], cell=i["cell"], kind=i["kind"], sub=i["sub"], verdict=i["verdict"],
                  got=i.get("got"), t=i.get("t")) for i in sc["items"]]
    for f in work.glob(job["read"] + ".*"):
        f.unlink()
    return dict(read=job["read"], page=pages[0], context_rows=rinfo["rows"], seconds_decide=round(t_dec, 1), seconds=round(time.time() - t, 1), outcomes=outcomes, written=wr, far=far, signed=signed,
                boxes=boxes, ledger=ledger, items=items, our_to_his=sc.get("our_to_his"), cuts=sc.get("cuts"), xml=xml,
                ledger_info={k: info.get(k) for k in ("pages", "items", "not_covered")})


def _child_cases(job: dict) -> dict:
    """ADMISSION / ONE ARM: every listed case of one read, its slice re-decided (optionally planted), its bar's outcome, and (arm) his items."""
    t0 = time.time()
    rec = _load_gathered(job["gathered"])
    by_id = rows_by_id(rec)
    _say("loaded %s for %d cases (%.1fs, rss %d MB)" % (job["read"], len(job["cases"]), time.time() - t0, _rss_mb()))
    from . import bar_truth as BT
    truth = BT.load_truth(job["plate"]) if job["op"] == "arm" else {}
    work = pathlib.Path(job["work"])
    out = []
    for c in job["cases"]:
        key = tuple(c["key"])
        t = time.time()
        if c.get("ids_file"):
            ids = _rjson(pathlib.Path(c["ids_file"]))
            sl = as_record((by_id[i] for i in ids if i in by_id), rec.get("format"))
            info = dict(level="book", rows=len(ids), missing=sum(1 for i in ids if i not in by_id))
        else:
            sl, info = slice_rows(rec, key, c.get("level") or "book", by_id)
        moved = None
        if c.get("plant"):
            p = c["plant"]
            sl, moved = plant(sl, p["subject"], p["quantity"], int(p.get("delta", 1)))
        try:
            j, xml, _rep = decide(sl)
        except Exception as e:      # noqa: BLE001 -- reported, never hidden: the case is refused with the error
            out.append(dict(id=c["id"], error="%s: %s" % (type(e).__name__, str(e)[:400]), seconds=round(time.time() - t, 1), slice=info))
            continue
        res = dict(id=c["id"], slice=info, outcome=bar_outcome(j, xml, key), seconds=round(time.time() - t, 1), plant_rows_moved=moved)
        if job["op"] == "arm":
            his = truth.get((job["plate"], key[0])) or []
            res["items"] = score_bar(xml, j["observations"], job["plate"], key[0], his, key, work)
            res["boxes"] = {o["subject"]: (o.get("detail") or {}).get("bbox_page_px") for o in j["observations"]
                            if o.get("quantity") == "glyph_box" and in_bar(o["subject"], key)}
        del j, xml, sl
        gc.collect()
        res["rss_mb"] = _rss_mb()
        _say("%s %.1fs rows %d rss %d MB" % (c["id"], res["seconds"], info["rows"], res["rss_mb"]))
        out.append(res)
    return dict(read=job["read"], cases=out, seconds=round(time.time() - t0, 1))


def _child_whole(job: dict) -> dict:
    """THE CONTROL PASS, one arm: the whole saved read re-decided; his items of the truth pages scored, with each written note's marks."""
    from . import bar_truth as BT
    t = time.time()
    full = _load_gathered(job["gathered"])
    if job.get("whole"):
        rec = full
    else:
        rec, _ = slice_rows(full, (job["pages"][0], 0, 0, 0), "page")
    del full
    j, xml, _rep = decide(rec)
    del rec
    gc.collect()
    work = pathlib.Path(job["work"])
    work.mkdir(parents=True, exist_ok=True)
    mini = work / ("%s.whole.%s.json" % (job["read"], os.getpid()))
    mini.write_text(json.dumps({"observations": [o for o in j["observations"] if o.get("quantity") == "glyph_box"]}, default=str))
    truth = {k: v for k, v in BT.load_truth(job["plate"]).items() if k[1] in set(job["pages"])}
    try:
        sc = BT.score_file(xml, job["plate"], job["pages"], truth=truth, record=mini)
    finally:
        mini.unlink()
    items = [dict(page=i["page"], system=i["system"], staff=i["staff"], cell=i["cell"], kind=i["kind"], sub=i["sub"], verdict=i["verdict"],
                  got=i.get("got"), t=i.get("t"), where=i.get("where")) for i in sc["items"]]
    return dict(read=job["read"], items=items, written=written(xml, j["observations"]), seconds=round(time.time() - t, 1))


# ───────────────────────────── 11. build ─────────────────────────────

def _host_of(item: dict, wr: Dict[str, list], key: Tuple[int, int, int, int]) -> Optional[str]:
    """The written glyph of one of his pitch items: our note in his bar at his beat whose pitch the scorer paired (`got`), by place."""
    def name(p: Optional[str]) -> Optional[str]:
        m = re.fullmatch(r"([A-G])((?:-?[12])?)(-?\d)", p or "")
        if not m:
            return p
        a = int(m.group(2)) if m.group(2) else 0
        return m.group(1) + {-2: "bb", -1: "b", 0: "", 1: "#", 2: "x"}[a] + m.group(3)
    want = (item.get("got") or "").replace("n", "")
    t = item.get("t")
    cand = [rg for rg, v in wr.items() if in_bar(rg, key) and v[0] == "note" and v[4] not in (None, "None") and t is not None
            and abs(float(Fraction(v[4])) - float(t)) < 1e-6 and (name(v[1]) or "").replace("n", "") == want]
    return cand[0] if len(cand) == 1 else None


def build(name: str, reads: Sequence[pathlib.Path], log=print, slice_level: str = "book", carry: Optional[dict] = None) -> dict:
    """Make the book: per read, the same-tree reference (child), then one case per answered bar of the drawers' wrong marks and of the
    controls, its slice ids, picture and expectations. Nothing is admitted here. Holds the book's lock throughout."""
    bd = book_dir(name)
    bd.mkdir(parents=True, exist_ok=True)
    with book_lock(bd, "build"):
        return _build(name, reads, log, slice_level, carry)


def _ref_of_page(old_ref: dict, p: int) -> dict:
    """One page's share of an older book's reference file (everything keyed by place, filtered to page `p`)."""
    def on(k: Any) -> bool:
        n = place(k)[1] if isinstance(k, str) and "/" in k and not k[0].isdigit() else tuple(int(x) for x in str(k).split("/") if x.lstrip("-").isdigit())
        return bool(n) and n[0] == p
    out: Dict[str, Any] = {}
    for k in ("outcomes", "written", "boxes", "our_to_his"):
        out[k] = {a: b for a, b in (old_ref.get(k) or {}).items() if on(a)}
    out["far"] = [x for x in old_ref.get("far") or [] if on(x)]
    out["signed"] = [x for x in old_ref.get("signed") or [] if on(x)]
    for k in ("ledger", "items", "cuts"):
        out[k] = [x for x in old_ref.get(k) or [] if not isinstance(x, dict) or x.get("page") == p]
    return out


def _build(name: str, reads: Sequence[pathlib.Path], log=print, slice_level: str = "book", carry: Optional[dict] = None) -> dict:
    """`carry` (ROADMAP 2.700, `update`): {"from": old book name, "old": its manifest, "report": {...}} -- a case whose slice rows and answers are
    unchanged keeps its reference and admission as they are; only the pages holding a changed, added or re-answered bar are decided again."""
    from . import bar_truth as BT
    bd = book_dir(name)
    bd.mkdir(parents=True, exist_ok=True)
    tree = _git("rev-parse", "HEAD")
    man = dict(name=name, version=1, tree=tree, built=time.strftime("%Y-%m-%d %H:%M"), reads={}, cases=[], refused_at_build=[],
               slice_rule=("a case's slice: its staff line, every staff at its bar (bar column), every page/<its page> row, every staff/ and "
                           "system/ row of EVERY page of the read and the first bar (cell 0) of every system of every page, closed over every "
                           "row id those rows name"),
               carry=("a meter or key printed on an earlier page is carried by the case's own rows: that page's staff/system rows and first bars "
                      "are in the slice. Nothing is injected; a case whose slice does not reach the header the reference reached is not "
                      "admitted (reason 'header not reached') and is counted."),
               reference=("a same-tree re-decide of each truth page IN CONTEXT (every row of the page, and the staff/system rows and first bars "
                          "of every other page of the read: the carry the cases hold), made at build on the tree named here; the whole read does "
                          "not fit the machine for Brahms (7.1 GB). `check_reference` compares it with the whole read where that fits."),
               right_wrong="never stored: scored from his truth (bar_truth.score_file) on every run", slice_level=slice_level, bars={})
    if carry:
        man["update"] = carry["report"]            # filled as the reads are gone through
    for rd in reads:
        nm = rd.name
        gathered = rd.parent / (nm + ".gathered.json")
        if not gathered.exists():
            raise SystemExit("no saved gather %s" % gathered)
        log("read %s: %s" % (nm, gathered))
        from .record_io import load_record
        full = load_record(str(gathered))
        prov = full.get("provenance") or {}
        rec = full.get("record", full)
        del full
        args = (prov.get("settings") or {}).get("args") or {}
        pdf = pathlib.Path(args.get("pdf") or "")
        read_pages = sorted({place(r["subject"])[1][0] for r in rec["observations"] if place(r["subject"])[1] and place(r["subject"])[0] != "document"})
        edition = (re.search(r"(imslp\d+)", pdf.name) or [None, None])[1] if pdf.name else None
        tdir = BT.TRUTH_DIR / (edition or "?")
        tpages = sorted(int(f.stem) for f in tdir.glob("*.json")) if tdir.exists() else []
        pages = [p for p in read_pages if p in tpages]
        if not pages:
            log("  no truth page in this read: skipped")
            continue
        plate = json.loads((tdir / ("%d.json" % pages[0])).read_text()).get("plate") or BT.PLATE_OF_EDITION.get(edition)
        truth = {k: v for k, v in BT.load_truth(plate).items() if k[1] in set(pages)}
        keys = [(p, b["place"]["system"], b["place"]["staff"], b["place"]["cell"]) for (pl_, p), bars in sorted(truth.items()) for b in bars]
        info = dict(dir=str(rd.parent), gathered=str(gathered), plate=plate, edition=edition, publisher=PUBLISHER.get(plate, plate), pdf=str(pdf),
                    dpi=float(args.get("dpi") or 600), read_pages=read_pages, pages=pages, gather_commit=prov.get("commit"),
                    truth_commits={str(p): truth_commit(tdir / ("%d.json" % p)) for p in pages}, rows=len(rec["observations"]) + len(rec["abstentions"]))
        by_id = rows_by_id(rec)
        mp = meter_pages(rec)
        tbar = {"%d/%d/%d/%d" % (p, b["place"]["system"], b["place"]["staff"], b["place"]["cell"]): b for (pl_, p), bars in truth.items() for b in bars}
        man["bars"][nm] = {k: case_hash({}, b) for k, b in tbar.items()}          # his answer per bar: a changed answer is seen by the next update
        # ---- THE CARRY (update): which old cases of this read are unchanged, which pages must be decided again
        carried: Dict[str, dict] = {}
        need_pages = set(pages)
        if carry:
            old = carry["old"]
            old_cases = [c for c in old["cases"] if c["read"] == nm]
            old_bars = (old.get("bars") or {}).get(nm) or {}
            rpt = carry["report"].setdefault(nm, dict(carried=0, redone=0, added=0, dropped=0, pages_decided=[], pages_carried=[]))
            changed_pages: Set[int] = set()
            for c in old_cases:
                k = "%d/%d/%d/%d" % tuple(c["key"])
                if k not in tbar:
                    rpt["dropped"] += 1
                    continue
                sl, sinfo = slice_rows(rec, tuple(c["key"]), slice_level, by_id, light_header_pages(mp, c["key"][0]) if slice_level == "light" else None)
                h = case_hash(sl, tbar[k])
                if (c.get("slice") or {}).get("case_hash") == h:
                    ids = [r["id"] for r in sl["observations"]] + [r["id"] for r in sl["abstentions"]]
                    _wjson(bd / "slices" / (c["id"] + ".ids.json.gz"), sorted(ids, key=_row_no))
                    nc = json.loads(json.dumps(c))
                    nc["slice"] = dict(sinfo, file="slices/%s.ids.json.gz" % c["id"], case_hash=h)
                    nc["carried_from"] = carry["from"]
                    nc["gather_commit"] = info["gather_commit"]               # the same rows, now from the newer gather
                    nc["truth_commit"] = info["truth_commits"][str(c["key"][0])]
                    carried[c["id"]] = nc
                    rpt["carried"] += 1
                else:
                    changed_pages.add(c["key"][0])
                    rpt["redone"] += 1
            for k, h in man["bars"][nm].items():
                if k not in old_bars or old_bars[k] != h:
                    if k not in old_bars:
                        rpt["added"] += 1
                    changed_pages.add(int(k.split("/")[0]))
            need_pages = set(pages) & changed_pages
            rpt["dropped"] += sum(1 for k in old_bars if k not in tbar)
            rpt["pages_decided"] = sorted(need_pages)
            rpt["pages_carried"] = sorted(set(pages) - need_pages)
        log("  pages %s (truth %s), %d answered bars; reference: pages %s re-decided in context on %s%s ..." % (
            read_pages, pages, len(keys), sorted(need_pages), tree[:10], (", %d cases carried" % len(carried)) if carry else ""))
        (bd / "ref").mkdir(parents=True, exist_ok=True)
        ref: Dict[str, Any] = dict(outcomes={}, written={}, far=[], signed=[], boxes={}, ledger=[], items=[], our_to_his={}, cuts=[], pages={})
        for p in pages:
            if p not in need_pages:                  # every case of this page is carried: its reference is the older book's, as it was
                old_ref = _rjson(book_dir(carry["from"]) / "ref" / (nm + ".json.gz"))
                r = _ref_of_page(old_ref, p)
                for k in ("outcomes", "written", "boxes", "our_to_his"):
                    ref[k].update(r[k])
                for k in ("far", "signed", "ledger", "items", "cuts"):
                    ref[k] += r[k]
                ref["pages"][str(p)] = (old_ref.get("pages") or {}).get(str(p))
                src = book_dir(carry["from"]) / "ref" / ("%s.p%d.musicxml.gz" % (nm, p))
                if src.exists():
                    import shutil
                    shutil.copy2(src, bd / "ref" / src.name)
                log("  reference p%d: carried from %s" % (p, carry["from"]))
                continue
            r = run_child(dict(op="ref", read=nm, gathered=str(gathered), plate=plate, pages=[p], keys=[k for k in keys if k[0] == p],
                               work=str(bd / "work")), log=log)
            with gzip.open(bd / "ref" / ("%s.p%d.musicxml.gz" % (nm, p)), "wt") as fh:
                fh.write(r.pop("xml"))
            for k in ("outcomes", "written", "boxes", "our_to_his"):
                ref[k].update(r.get(k) or {})
            for k in ("far", "signed", "ledger", "items", "cuts"):
                ref[k] += r.get(k) or []
            ref["pages"][str(p)] = dict(seconds=r["seconds"], seconds_decide=r["seconds_decide"], peak_rss_mb=r["peak_rss_mb"],
                                        context_rows=r["context_rows"], ledger_info=r.get("ledger_info"))
            log("  reference p%d (the page in context, %d rows): %.0fs (decide %.0fs), peak %d MB; ledger %d rows not right" % (
                p, r["context_rows"], r["seconds"], r["seconds_decide"], r["peak_rss_mb"], len(r["ledger"])))
        info["reference"] = ref["pages"]
        _wjson(bd / "ref" / (nm + ".json.gz"), ref)
        man["reads"][nm] = info
        # the cases
        signed, far = set(ref["signed"]), set(ref["far"])
        items_by_bar: Dict[tuple, List[dict]] = collections.defaultdict(list)
        for i in ref["items"]:
            items_by_bar[(i["page"], i["system"], i["staff"], i["cell"])].append(i)
        led_by_bar: Dict[tuple, List[dict]] = collections.defaultdict(list)
        for x in ref["ledger"]:
            led_by_bar[(x["page"], x["system"], x["staff"], x["cell"])].append(x)
        cut = {(int(k.split("/")[0]), int(k.split("/")[1])) for k in (ref.get("our_to_his") or {})}
        for (pl_, p), bars in sorted(truth.items()):
            for b in bars:
                pl = b["place"]
                key = (p, pl["system"], pl["staff"], pl["cell"])
                cid = case_id(nm, key)
                if cid in carried:
                    man["cases"].append(carried[cid])
                    continue
                if carry and p not in need_pages:
                    continue                             # a carried page's bar that is no case stays no case
                causes = []
                for x in led_by_bar.get(key, []):
                    code = cause_of(x)
                    if code and x.get("bt_kind") == "pitch":
                        causes.append(dict(code=code, drawer=drawer_of(code), cause=CAUSES[code][1], sub=x["sub"], his=x.get("his"), ours=x.get("ours"),
                                           loss=x.get("loss"), stage=x.get("stage"), reader=x.get("reader"), reason=str(x.get("reason"))[:200]))
                marks = collections.defaultdict(list)
                for i in items_by_bar.get(key, []):
                    if i["kind"] != "pitch" or i["verdict"] != "right":
                        continue
                    rg = _host_of(i, ref["written"], key)
                    if rg and rg in signed:
                        marks["sign"].append(i["sub"])
                    if rg and rg in far:
                        marks["far"].append(i["sub"])
                if not causes and not marks:
                    continue
                role = "wrong" if causes else "control"
                c = dict(id=cid, read=nm, key=list(key), edition=edition, plate=plate, publisher=info["publisher"], bar=pl.get("bar"),
                         staff_name=pl.get("staff_name"), where="%s bar %s" % (pl.get("staff_name"), pl.get("bar")), role=role,
                         drawers=sorted({x["drawer"] for x in causes}) or sorted({"accidentals" if m == "sign" else "noteheads" for m in marks}),
                         causes=causes, controls=dict(marks), targets=sorted({x["sub"] for x in causes}),
                         gather_commit=info["gather_commit"], truth_commit=info["truth_commits"][str(p)], built_on=tree)
                if (key[0], key[1]) in cut:
                    man["refused_at_build"].append(dict(c, reason="our read cut this system otherwise than the print (his bar is not one bar of ours)"))
                    continue
                oc = ref["outcomes"]["%d/%d/%d/%d" % key]
                c["page_decided"] = oc
                c["expected_header"] = oc["header"]
                sl, sinfo = slice_rows(rec, key, slice_level, by_id, light_header_pages(mp, p) if slice_level == "light" else None)
                ids = [r["id"] for r in sl["observations"]] + [r["id"] for r in sl["abstentions"]]
                _wjson(bd / "slices" / (cid + ".ids.json.gz"), sorted(ids, key=_row_no))
                c["slice"] = dict(sinfo, file="slices/%s.ids.json.gz" % cid, case_hash=case_hash(sl, tbar["%d/%d/%d/%d" % key]))
                box = pl.get("cell_box_page_px")
                if box and pdf.exists():
                    try:
                        picture(pdf, p, box, bd / "pictures" / (cid + ".png"), info["dpi"])
                        c["picture"] = "pictures/%s.png" % cid
                    except Exception as e:      # noqa: BLE001 -- a picture is for looking only; its failure is said
                        c["picture_error"] = "%s: %s" % (type(e).__name__, e)
                c["admission"] = dict(status="not tried")
                man["cases"].append(c)
        del rec, by_id
        gc.collect()
        _wjson(bd / "manifest.json", man)
    man["size_bytes"] = du(bd)
    _wjson(bd / "manifest.json", man)
    return man


# ───────────────────────────── 12. admit ─────────────────────────────

def admit(name: str, controls_per_page: int = 4, level: Optional[str] = None, only: Optional[Sequence[str]] = None, log=print,
          jobs: Optional[int] = None) -> dict:
    """Run every wrong case's slice (and up to `controls_per_page` control bars per page and mark) and keep the ones that reproduce the
    page's bar. Writes each case's `admission` into the manifest, holding the book's lock from the first read of the manifest to the
    last write (two admissions at once would each write back the manifest it read, and the second would undo the first)."""
    bd = book_dir(name)
    load_manifest(name)         # a missing book says so before any lock is taken
    with book_lock(bd, "admit"):
        return _admit(name, bd, controls_per_page, level, only, log, jobs)


def _admit(name: str, bd: pathlib.Path, controls_per_page: int, level: Optional[str], only: Optional[Sequence[str]], log, jobs: Optional[int]) -> dict:
    man = load_manifest(name)
    level = level or man.get("slice_level") or "book"
    pick: Dict[str, List[dict]] = collections.defaultdict(list)
    taken = collections.Counter()
    for c in man["cases"]:
        if only and c["id"] not in only:
            continue
        if not only and c["role"] == "control":
            k = (c["read"], c["key"][0], tuple(sorted(c["controls"])))
            if taken[k] >= controls_per_page:
                continue
            taken[k] += 1
        pick[c["read"]].append(c)
    by = {c["id"]: c for c in man["cases"]}
    if jobs and jobs > 1:
        # the same workers as `run`: every read's cases in chunks, all reads at once; the manifest is written read by read, in pick order
        allc = [c for cs in pick.values() for c in cs]
        jobs = fit_jobs(jobs, *measured_job_mb(bd, man, pick), log=log)
        units = plan_units("admit", man, bd, [("admit", {})], allc, jobs,
                           lambda arm, c: dict(id=c["id"], key=c["key"], ids_file=None if level not in ("book", "light") else str(bd / c["slice"]["file"]), level=level))
        for rd, cs in pick.items():
            log("admit %s: %d cases" % (rd, len(cs)))
        g = gather_units(units, run_units(units, jobs, log=log)).get("admit") or dict(cases={}, peak_rss_mb={}, seconds={})
        done = {rd: dict(cases=[g["cases"][c["id"]] for c in cs], peak_rss_mb=g["peak_rss_mb"].get(rd), seconds=g["seconds"].get(rd))
                for rd, cs in pick.items()}
    else:
        done = None
    for rd, cs in pick.items():
        info = man["reads"][rd]
        if done is not None:
            res = done[rd]
        else:
            log("admit %s: %d cases" % (rd, len(cs)))
            job = dict(op="admit", read=rd, gathered=info["gathered"], plate=info["plate"], work=str(bd / "work"),
                       cases=[dict(id=c["id"], key=c["key"], ids_file=None if level not in ("book", "light") else str(bd / c["slice"]["file"]), level=level) for c in cs])
            res = run_batched(job, log=log)
        for r in res["cases"]:
            c = by[r["id"]]
            adm = dict(level=level, seconds=r.get("seconds"), rss_mb=r.get("rss_mb"), tree=_git("rev-parse", "HEAD"))
            if r.get("error"):
                adm.update(status="refused", reason="the deciding stages raised: " + r["error"])
            else:
                try:
                    d = compare(c["page_decided"], r["outcome"])
                except EmptyComparison as e:
                    d = None
                    adm.update(status="refused", reason="empty comparison: " + str(e))
                if d is not None:
                    hdr_ok = r["outcome"]["header"] == c["expected_header"]
                    if not d:
                        adm.update(status="admitted")
                    elif not hdr_ok:
                        adm.update(status="refused", reason="header not reached", differences=d[:12], n_differences=len(d))
                    else:
                        adm.update(status="refused", reason="the slice does not reproduce the bar", differences=d[:12], n_differences=len(d))
            c["admission"] = adm
        info["admit_peak_rss_mb"] = res["peak_rss_mb"]
        info["admit_seconds"] = res["seconds"]
        _wjson(bd / "manifest.json", man)
    return man


# ───────────────────────────── 13. run ─────────────────────────────

def parse_env(pairs: Sequence[str]) -> Dict[str, str]:
    out = {}
    for p in pairs or ():
        if "=" not in p:
            raise SystemExit("--env wants NAME=VALUE, got %r" % p)
        k, v = p.split("=", 1)
        out[k] = v
    return out


def parse_arms(specs: Sequence[str]) -> List[Tuple[str, Dict[str, str]]]:
    """`["a:OMR_A=1", "all:OMR_A=1,OMR_B=1", "none:"]` -> [(name, env)] in the order given. An arm with no switch (`none:`) is the
    unset arm again: a control that must print NO EFFECT."""
    out = []
    for sp in specs:
        if ":" not in sp:
            raise SystemExit("--arm wants NAME:OMR_A=1,OMR_B=1 (or NAME: for no switch), got %r" % sp)
        nm, rest = sp.split(":", 1)
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", nm):
            raise SystemExit("--arm name %r: letters, digits, _ . - only (it names a folder of pictures)" % nm)
        env = parse_env([x for x in rest.split(",") if x.strip()])
        bad = [k for k in env if not k.startswith("OMR_")]
        if bad:
            raise SystemExit("--arm %s: only OMR_ switches are set in an arm, got %s" % (nm, ", ".join(bad)))
        out.append((nm, env))
    return out


def choose(man: dict, cause: Optional[str] = None, drawer: Optional[str] = None, ids: Sequence[str] = (), with_controls: bool = True) -> List[dict]:
    """The admitted cases a run tries: those of the cause / drawer / ids, and the admitted controls of the same drawer."""
    adm = [c for c in man["cases"] if (c.get("admission") or {}).get("status") == "admitted"]
    if ids:
        return [c for c in adm if c["id"] in set(ids)]
    want_drawer = drawer or (CAUSES[cause][0] if cause in CAUSES else None)
    if cause and cause not in CAUSES:
        raise SystemExit("cause %r is not in the book's drawers (%s)" % (cause, ", ".join(sorted(CAUSES))))
    out = [c for c in adm if c["role"] == "wrong" and any((x["code"] == cause) if cause else (x["drawer"] == want_drawer) for x in c["causes"])]
    if with_controls:
        out += [c for c in adm if c["role"] == "control" and want_drawer in c["drawers"]]
    return out


def run(name: str, cases: Sequence[dict], env: Dict[str, str], plant_spec: Optional[dict] = None, unset_env: Optional[Dict[str, str]] = None,
        log=print, arms: Optional[Sequence[Tuple[str, Dict[str, str]]]] = None, jobs: Optional[int] = None) -> dict:
    """Unset against ON on the chosen cases: the three numbers per publisher, the lists, a picture of every changed bar.

    `arms` (from `--arm NAME:OMR_A=1,OMR_B=1`, in the order given): SEVERAL arms in one run -- the unset arm is decided ONCE per bar and
    every named arm is compared with it; `summary["arms"]` holds one block per arm, in order. Without `arms` the run is today's: one arm
    "on" with `env`, the summary's numbers at its top level.
    `jobs`: that many worker children at once (each takes a chunk of one read's cases and one arm), after the memory guard; the summary is
    assembled by case and arm, in the cases' own order, so it is the same whatever `jobs` is (only stamps and timings differ).
    The plant (`plant_spec`) goes into every arm but the unset one, as it went into the one ON arm."""
    bd = book_dir(name)
    man = load_manifest(name)
    multi = arms is not None
    named = list(arms) if multi else [("on", env)]
    if multi and (not named or any(n == "unset" for n, _ in named) or len({n for n, _ in named}) != len(named)):
        raise SystemExit("--arm: give each arm a name of its own, never 'unset' (the unset arm is always run, once)")
    every = [("unset", unset_env or {})] + named
    stamp, out_dir = new_run_dir(bd / "runs")
    for rd in sorted({c["read"] for c in cases}):
        st = stale_lines(man["reads"][rd]["gather_commit"])
        log("STALE %s (gathered on %s): %s" % (rd, (man["reads"][rd]["gather_commit"] or "?")[:10],
                                                "no GATHER reader landed since" if not st else "%d GATHER commits since:" % len(st)))
        for l in st[:12]:
            log("    " + l)
    if not cases:
        raise EmptyComparison("no admitted case was chosen: the run would compare nothing")
    if jobs is not None and jobs > 1:
        jobs = fit_jobs(jobs, *measured_job_mb(bd, man, {c["read"] for c in cases}), log=log)

    def case_job(arm: str, c: dict) -> dict:
        jc = dict(id=c["id"], key=c["key"], ids_file=str(bd / c["slice"]["file"]))
        if plant_spec and arm != "unset" and (plant_spec.get("case") in (None, c["id"])):
            jc["plant"] = plant_spec
        return jc

    def say_arm(arm: str, e: Dict[str, str], rd: str, n: int) -> None:
        log("arm %s %s: %d cases%s" % (arm, rd, n, (" with " + " ".join("%s=%s" % kv for kv in e.items())) if e else " (every OMR_ switch unset)"))

    t_wall = time.time()
    res: Dict[str, Dict[str, dict]] = {}
    peak: Dict[str, int] = {}
    secs: Dict[str, float] = {}
    if not jobs or jobs <= 1:
        for arm, e in every:                     # today's order: arm after arm, read after read, batches of BATCH
            res[arm] = {}
            for rd in sorted({c["read"] for c in cases}):
                info = man["reads"][rd]
                cs = [c for c in cases if c["read"] == rd]
                say_arm(arm, e, rd, len(cs))
                r = run_batched(dict(op="arm", read=rd, gathered=info["gathered"], plate=info["plate"], cases=[case_job(arm, c) for c in cs],
                                     work=str(bd / "work")), env=e, log=log)
                for x in r["cases"]:
                    res[arm][x["id"]] = x
                peak["%s/%s" % (arm, rd)] = r["peak_rss_mb"]
                secs["%s/%s" % (arm, rd)] = r["seconds"]
    else:
        for arm, e in every:
            for rd in sorted({c["read"] for c in cases}):
                say_arm(arm, e, rd, sum(1 for c in cases if c["read"] == rd))
        units = plan_units("arm", man, bd, every, cases, jobs, case_job)
        log("%d workers over %d children (%s)" % (jobs, len(units), ", ".join("%s %d" % (u["label"], len(u["job"]["cases"])) for u in units)))
        g = gather_units(units, run_units(units, jobs, log=log))
        for arm, _e in every:                    # the keys in today's order, whatever finished first
            res[arm] = (g.get(arm) or {}).get("cases") or {}
            for rd in sorted({c["read"] for c in cases}):
                peak["%s/%s" % (arm, rd)] = g[arm]["peak_rss_mb"][rd]
                secs["%s/%s" % (arm, rd)] = g[arm]["seconds"][rd]
    blocks = [_arm_block(man, cases, res["unset"], res[arm], arm, out_dir / arm if multi else out_dir, log) for arm, _e in named]
    for blk, (arm, e) in zip(blocks, named):
        blk.update(arm=arm, env=e)
    if multi:
        summary = dict(name=name, stamp=stamp, plant=plant_spec, cases=len(cases),
                       arms=[dict(arm=b_["arm"], env=b_["env"], by_publisher=b_["by_publisher"], all=b_["all"], changed_bars=b_["changed_bars"],
                                  no_effect=b_["no_effect"], changed=b_["changed"]) for b_ in blocks],
                       peak_rss_mb=peak, seconds=secs)
    else:
        b_ = blocks[0]
        summary = dict(name=name, stamp=stamp, env=env, plant=plant_spec, cases=len(cases), by_publisher=b_["by_publisher"], changed_bars=b_["changed_bars"],
                       peak_rss_mb=peak, seconds=secs, all=b_["all"], no_effect=b_["no_effect"], changed=b_["changed"])
    if jobs is not None:
        summary.update(jobs=jobs, wall_seconds=round(time.time() - t_wall, 1))
    _wjson(out_dir / "summary.json", summary)
    return summary


def _arm_block(man: dict, cases: Sequence[dict], unset: Dict[str, dict], on: Dict[str, dict], arm: str, pic_dir: pathlib.Path, log=print) -> dict:
    """One arm against the unset arm: the three numbers per publisher and over all, the changed bars (by case order) and their pictures."""
    pairs, changed = collections.defaultdict(list), []
    for c in cases:
        a, b = unset.get(c["id"]) or {}, on.get(c["id"]) or {}
        if a.get("error") or b.get("error"):
            log("  %s: ERROR unset %s / %s %s" % (c["id"], a.get("error"), arm, b.get("error")))
            continue
        pairs[c["publisher"]].append(dict(case=c["id"], where=c["where"], a=a["items"], b=b["items"], targets=c["targets"]))
        wa, wb = a["outcome"]["written"], b["outcome"]["written"]
        moved = sorted(k for k in set(wa) | set(wb) if wa.get(k) != wb.get(k))
        if moved:
            changed.append((c, moved, b.get("boxes") or a.get("boxes") or {}))
    blk: Dict[str, Any] = dict(by_publisher={}, changed_bars=len(changed))
    blk["all"] = three_numbers([r for v in pairs.values() for r in v])
    for pub, rows in sorted(pairs.items()):
        blk["by_publisher"][pub] = three_numbers(rows)
    for c, moved, boxes in changed:
        info = man["reads"][c["read"]]
        his = _his_box(c)
        if his and pathlib.Path(info["pdf"]).exists():
            picture(pathlib.Path(info["pdf"]), c["key"][0], his, pic_dir / (c["id"] + ".png"), info["dpi"], marks=[boxes[k] for k in moved if boxes.get(k)])
    blk["no_effect"] = not changed
    blk["changed"] = [dict(case=c["id"], where=c["where"], moved=moved) for c, moved, _ in changed]
    return blk


def _his_box(c: dict) -> Optional[list]:
    from . import bar_truth as BT
    for (pl, p), bars in BT.load_truth(c["plate"]).items():
        if p != c["key"][0]:
            continue
        for b in bars:
            pl_ = b["place"]
            if [p, pl_["system"], pl_["staff"], pl_["cell"]] == list(c["key"]):
                return pl_.get("cell_box_page_px")
    return None


def run_controls_whole(name: str, env: Dict[str, str], log=print) -> dict:
    """THE QUARTER-HOUR PASS: every truth page of every saved read re-decided whole (in context, as the reference), unset and ON; every item of his truth pages scored; the three numbers, and the
    right notes of the two marks (printed sign bound; far head) counted apart."""
    bd = book_dir(name)
    man = load_manifest(name)
    res = collections.defaultdict(dict)
    for rd, info in man["reads"].items():
        st = stale_lines(info["gather_commit"])
        log("STALE %s: %s" % (rd, "no GATHER reader landed since" if not st else "%d GATHER commits since the gather" % len(st)))
        ref = _rjson(bd / "ref" / (rd + ".json.gz"))
        for arm, e in (("unset", {}), ("on", env)):
            acc = dict(items=[], written={})
            for p in info["pages"]:
                r = run_child(dict(op="whole", read=rd, gathered=info["gathered"], plate=info["plate"], pages=[p], work=str(bd / "work")), env=e, log=log)
                acc["items"] += r["items"]
                acc["written"].update(r["written"])
                log("  %s %s p%d in context: %.0fs peak %d MB" % (arm, rd, p, r["seconds"], r["peak_rss_mb"]))
            res[rd][arm] = acc
        res[rd]["ref"] = ref
    rows = collections.defaultdict(list)
    marks = collections.Counter()
    for rd, x in res.items():
        pub = man["reads"][rd]["publisher"]
        ga = collections.defaultdict(list)
        gb = collections.defaultdict(list)
        for i in x["unset"]["items"]:
            ga[(i["page"], i["system"], i["staff"], i["cell"])].append(i)
        for i in x["on"]["items"]:
            gb[(i["page"], i["system"], i["staff"], i["cell"])].append(i)
        signed, far = set(x["ref"]["signed"]), set(x["ref"]["far"])
        for k in sorted(set(ga) | set(gb)):
            rows[pub].append(dict(case=case_id(rd, k), where=(ga.get(k) or gb.get(k))[0].get("where"), a=ga.get(k, []), b=gb.get(k, []), targets=()))
            for i in ga.get(k, []):
                if i["kind"] == "pitch" and i["verdict"] == "right":
                    rg = _host_of(i, x["unset"]["written"], k)
                    marks[(pub, "right pitch")] += 1
                    marks[(pub, "right, printed sign bound")] += bool(rg and rg in signed)
                    marks[(pub, "right, far head")] += bool(rg and rg in far)
    out = dict(name=name, env=env, by_publisher={pub: three_numbers(r) for pub, r in sorted(rows.items())},
               controls={"%s: %s" % k: v for k, v in sorted(marks.items())})
    _stamp, cdir = new_run_dir(bd / "runs", "controls-")
    _wjson(cdir / "summary.json", out)
    return out


def check_reference(name: str, read: str, log=print) -> dict:
    """Is the page-in-context reference what the WHOLE read writes? The whole saved read re-decided in one child (only where it fits: a
    three-page Brahms read peaked at 7.1 GB), every written note and rest of the truth pages compared by glyph key, and his items scored on
    both. A difference is printed, never folded into the reference."""
    bd = book_dir(name)
    man = load_manifest(name)
    info = man["reads"][read]
    ref = _rjson(bd / "ref" / (read + ".json.gz"))
    r = run_child(dict(op="whole", whole=True, read=read, gathered=info["gathered"], plate=info["plate"], pages=info["pages"], work=str(bd / "work")), log=log)
    pg = set(info["pages"])
    a = {k: v for k, v in ref["written"].items() if place(k)[1][:1] and place(k)[1][0] in pg}
    b = {k: v for k, v in r["written"].items() if place(k)[1][:1] and place(k)[1][0] in pg}
    if not a and not b:
        raise EmptyComparison("no written note on the truth pages on either side")
    d = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    ia = {(i["page"], i["system"], i["staff"], i["cell"], i["kind"], i["sub"]): (i["verdict"], i.get("got")) for i in ref["items"]}
    ib = {(i["page"], i["system"], i["staff"], i["cell"], i["kind"], i["sub"]): (i["verdict"], i.get("got")) for i in r["items"]}
    di = sorted(k for k in set(ia) | set(ib) if ia.get(k) != ib.get(k))
    bars = sorted({tuple(place(k)[1][:4]) for k in d} | {k[:4] for k in di})
    out = dict(read=read, written_reference=len(a), written_whole=len(b), written_differ=len(d), items_differ=len(di), bars_differ=len(bars),
               examples=[(k, a.get(k), b.get(k)) for k in d[:10]], item_examples=[(list(k), ia.get(k), ib.get(k)) for k in di[:10]],
               bars=[list(x) for x in bars], seconds=r["seconds"], peak_rss_mb=r["peak_rss_mb"])
    # the manifest is read again under the book's lock and only this read's line changed (the whole-read decide ran unlocked)
    with book_lock(bd, "check-reference"):
        man = load_manifest(name)
        man["reads"][read]["check_reference"] = {k: v for k, v in out.items() if k not in ("examples", "item_examples")}
        _wjson(bd / "manifest.json", man)
    return out


def cut_fixture(name: str, ids: Sequence[str], out: pathlib.Path) -> dict:
    """A test fixture: the union of the named cases' slices (real saved rows) with each case's whole-read expectation and where it came from.
    Re-cut it with `case_book fixture` when the tree the expectation was made on has moved (the test says so when it fails)."""
    bd = book_dir(name)
    man = load_manifest(name)
    by = {c["id"]: c for c in man["cases"]}
    cs = [by[i] for i in ids]
    reads = {c["read"] for c in cs}
    if len(reads) != 1:
        raise SystemExit("a fixture holds cases of one read, got %s" % sorted(reads))
    rd = reads.pop()
    info = man["reads"][rd]
    want: Set[str] = set()
    for c in cs:
        want.update(_rjson(bd / c["slice"]["file"]))
    rec = _load_gathered(info["gathered"])
    sl = select(rec, want)
    fx = dict(what="ROADMAP 2.676 case-book fixture: real saved GATHER rows (the union of these cases' slices), cut from %s" % info["gathered"],
              read=rd, plate=info["plate"], gather_commit=info["gather_commit"], expectation_tree=man["tree"], book=name,
              cases={c["id"]: dict(key=c["key"], where=c["where"], page_decided=c["page_decided"], expected_header=c["expected_header"],
                                   slice=c["slice"]) for c in cs},
              record=sl)
    _wjson(out, fx)
    return dict(rows=len(want), bytes=out.stat().st_size)


# ───────────────────────────── 14. printing ─────────────────────────────

def print_numbers(s: dict, log=print, lists: int = 20) -> None:
    for pub, n in sorted((s.get("by_publisher") or {}).items()):
        log("  %-10s reads %d | changes right %d | invents %d | other items moved %d   (%d bars, %d items unset / %d on)" % (
            pub, n["reads"], n["changes_right"], n["invents"], n["other_moved"], n["cases"], n["items_unset"], n["items_on"]))
    for pub, n in sorted((s.get("by_publisher") or {}).items()):
        for what in ("changes_right", "invents", "reads", "other_moved"):
            for l in (n["lists"].get(what) or [])[:lists]:
                log("    %s %s: %s" % (pub, what, l))
    if "no_effect" in s:
        log("  %s" % ("NO EFFECT: no written note or rest of any bar changed" if s["no_effect"] else
                      "%d bars changed (pictures in runs/%s/)" % (s["changed_bars"], s.get("stamp"))))


def counts(man: dict) -> Dict[str, Any]:
    out = collections.Counter()
    for c in man["cases"]:
        st = (c.get("admission") or {}).get("status")
        for d in c["drawers"]:
            out[(c["publisher"], d, c["role"], st)] += 1
    for c in man["refused_at_build"]:
        for d in c["drawers"]:
            out[(c["publisher"], d, c["role"], "refused at build")] += 1
    return {" / ".join(map(str, k)): v for k, v in sorted(out.items())}


# ───────────────────────────── 15. a book from one night's records (ROADMAP 2.700) ─────────────────────────────

#: The night's two whole-movement records: (document, truth publisher's edition). A record is `<doc>-mvt1-whole-<tag>.record.json`.
NIGHT_DOCS = ("beethoven5-litolff-fullsize", "brahms1-breitkopf")
#: One answered bar per publisher to try with NO switch set: a book that cannot say NO EFFECT is not trusted.
PROOF_CASES_PER_READ = 2


def record_provenance(path: pathlib.Path) -> dict:
    """The `provenance` object at the END of a saved record (commit, settings.args.pdf, dpi), read without loading the record."""
    size = path.stat().st_size
    with open(path, "rb") as fh:
        fh.seek(max(0, size - 200000))
        tail = fh.read().decode("utf8", "ignore")
    i = tail.rfind('"provenance"')
    if i < 0:
        raise ValueError("%s: no provenance at the end of the record" % path)
    return json.JSONDecoder().raw_decode(tail[i:].split(":", 1)[1].lstrip())[0]


def cut_night_read(record: pathlib.Path, pages: Sequence[int], out: pathlib.Path, log=print) -> dict:
    """Cut a saved whole-movement record into ONE saved GATHER read for the book: every row of each of `pages` and the header of every
    system of every page (`keeps(.., "page")`), closed over the ids those rows name, GATHER rows only (verdicts dropped), streamed so the
    whole record (1-3 GB) is never loaded. Written as `{"record", "provenance"}` to `out` (the shape `build` reads)."""
    from .judged import iter_array
    prov = record_provenance(record)
    keep = [keeps((p, 0, 0, 0), "page") for p in pages]
    pool: Dict[str, dict] = {}
    fmt = None
    m = re.search(rb'"format"\s*:\s*(\d+)', open(record, "rb").read(4096))
    if m:
        fmt = int(m.group(1))

    def scan(want: Optional[Set[str]]) -> int:
        n = 0
        for kind in ("observations", "abstentions"):
            for r in iter_array(record, kind):
                if (want is None and any(k(r["subject"]) for k in keep)) or (want is not None and r["id"] in want):
                    pool[r["id"]] = r
                    n += 1
        return n

    seeds = scan(None)
    for _ in range(8):
        want: Set[str] = set()
        for r in pool.values():
            want.update(_IDRE.findall(json.dumps([r.get("value"), r.get("detail"), r.get("basis")], default=str)))
        want -= set(pool)
        if not want or scan(want) == 0:
            break
    rows = sorted(pool.values(), key=lambda r: _row_no(r["id"]))
    rec = as_record(rows, fmt)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".part")
    tmp.write_text(json.dumps({"record": rec, "provenance": prov}, default=str))
    os.replace(tmp, out)
    log("  cut %s: pages %s, %d seed rows, %d rows with closure -> %s" % (record.name, list(pages), seeds, len(rows), out))
    return dict(rows=len(rows), seed=seeds, commit=prov.get("commit"))


def prove_book(name: str, jobs: int = 2, log=print) -> dict:
    """The two proofs a new book must pass before anyone trusts it. (1) NOT STALE: no GATHER commit since any read's gather. (2) NO EFFECT:
    with no switch set, the unset arm against itself changes nothing written, on admitted cases of every read. Returns
    {ok, stale, no_effect, cases, problems}; never raises for a failed proof (the caller logs and exits non-zero)."""
    man = load_manifest(name)
    problems: List[str] = []
    stale: Dict[str, List[str]] = {rd: stale_lines(info["gather_commit"]) for rd, info in man["reads"].items()}
    for rd, st in stale.items():
        if st:
            problems.append("STALE: read %s lacks %d GATHER commits (%s)" % (rd, len(st), st[0][:80]))
    admitted = [c for c in man["cases"] if (c.get("admission") or {}).get("status") == "admitted"]
    picked: List[dict] = []
    for rd in sorted(man["reads"]):
        wrong = [c for c in admitted if c["read"] == rd and c["role"] == "wrong"]
        picked += (wrong or [c for c in admitted if c["read"] == rd])[:PROOF_CASES_PER_READ]
    effect: Optional[dict] = None
    if not picked:
        problems.append("no admitted case to prove NO EFFECT on")
    else:
        try:
            s = run(name, picked, {}, arms=[("none", {})], jobs=jobs, log=log)
            blk = s["arms"][0]
            effect = dict(no_effect=bool(blk["no_effect"]), changed_bars=blk["changed_bars"], stamp=s["stamp"], cases=len(picked))
            if not blk["no_effect"] or blk["changed_bars"]:
                problems.append("no switch set but %s bars changed (arm 'none' is not NO EFFECT)" % blk["changed_bars"])
        except Exception as e:      # noqa: BLE001 -- a proof that cannot run is a failed proof, said with its reason
            problems.append("the NO EFFECT run failed: %s: %s" % (type(e).__name__, e))
    return dict(ok=not problems, stale={k: len(v) for k, v in stale.items()}, no_effect=effect, cases=len(picked), problems=problems)


def latest_light_book(exclude: str = "") -> Optional[str]:
    """The newest earlier book an update can start from: a `light` book whose cases carry their `case_hash` and whose night summary says ok."""
    root = pathlib.Path(os.environ.get("CASE_BOOK_ROOT") or BOOK_ROOT)
    best: Tuple[str, str] = ("", "")
    for d in root.glob("*/manifest.json"):
        n = d.parent.name
        if n == exclude or ".failed-" in n:
            continue
        try:
            man = json.loads(d.read_text())
            ns = json.loads((d.parent / "night-summary.json").read_text())
        except (OSError, ValueError):
            continue
        if man.get("slice_level") == "light" and ns.get("ok") and man.get("cases") and all((c.get("slice") or {}).get("case_hash") for c in man["cases"]):
            best = max(best, (man.get("built") or "", n))
    return best[1] or None


def relight(src: str, dst: str, limit_per_read: Optional[int] = None, log=print) -> dict:
    """A `light` copy of book `src` under the name `dst`, without deciding any page again: each case's slice is cut again from the book's own
    saved read at the light rule, its reference (`page_decided`, `expected_header`) kept as it was, its admission set to "not tried" (the
    old one kept as `previous_admission`, for timings); `ref/`, pictures and the saved reads are copied. `limit_per_read` keeps that many
    cases per read (the wrong ones first), for a measurement. Admit it, then `run` it, as any book."""
    import shutil
    from . import bar_truth as BT
    sb, db = book_dir(src), book_dir(dst)
    if db.exists():
        raise SystemExit("case book %s exists already" % dst)
    man = load_manifest(src)
    db.mkdir(parents=True)
    with book_lock(db, "relight"):
        out = json.loads(json.dumps(man))
        out.update(name=dst, slice_level="light", relight_of=src, built=time.strftime("%Y-%m-%d %H:%M"), cases=[], refused_at_build=man.get("refused_at_build") or [],
                   bars={})
        shutil.copytree(sb / "ref", db / "ref")
        (db / "pictures").mkdir()
        for rd, info in out["reads"].items():
            g = pathlib.Path(info["gathered"])
            (db / "gathered").mkdir(exist_ok=True)
            shutil.copy2(g, db / "gathered" / g.name)
            info["gathered"] = str(db / "gathered" / g.name)
            rec = _load_gathered(info["gathered"])
            by_id = rows_by_id(rec)
            mp = meter_pages(rec)
            truth = {k: v for k, v in BT.load_truth(info["plate"]).items() if k[1] in set(info["pages"])}
            tbar = {"%d/%d/%d/%d" % (p, b["place"]["system"], b["place"]["staff"], b["place"]["cell"]): b for (_pl, p), bars in truth.items() for b in bars}
            out["bars"][rd] = {k: case_hash({}, b) for k, b in tbar.items()}
            mine = [c for c in man["cases"] if c["read"] == rd and "%d/%d/%d/%d" % tuple(c["key"]) in tbar]
            mine.sort(key=lambda c: (c["role"] != "wrong", c["id"]))
            for c in (mine[:limit_per_read] if limit_per_read else mine):
                key = tuple(c["key"])
                sl, sinfo = slice_rows(rec, key, "light", by_id, light_header_pages(mp, key[0]))
                ids = [r["id"] for r in sl["observations"]] + [r["id"] for r in sl["abstentions"]]
                _wjson(db / "slices" / (c["id"] + ".ids.json.gz"), sorted(ids, key=_row_no))
                nc = json.loads(json.dumps(c))
                nc["slice"] = dict(sinfo, file="slices/%s.ids.json.gz" % c["id"], case_hash=case_hash(sl, tbar["%d/%d/%d/%d" % key]),
                                   rows_before=(c.get("slice") or {}).get("rows"))
                nc["previous_admission"] = c.get("admission")
                nc["admission"] = dict(status="not tried")
                if c.get("picture") and (sb / c["picture"]).exists():
                    shutil.copy2(sb / c["picture"], db / c["picture"])
                out["cases"].append(nc)
            del rec, by_id
            gc.collect()
            log("relight %s %s: %d cases" % (src, rd, sum(1 for c in out["cases"] if c["read"] == rd)))
        out["size_bytes"] = du(db)
        _wjson(db / "manifest.json", out)
    return out


def _night_make(tag: str, name: str, rdir: pathlib.Path, jobs: int, controls: int, from_name: Optional[str], log=print) -> dict:
    """One attempt at a night's book: by `update` from `from_name`, or a full build. The book is `name`; a failure leaves it parked as
    `<name>.failed-<time>` and the summary says why."""
    from . import bar_truth as BT
    bd = book_dir(name)
    t0 = time.time()
    recs = [(d, rdir / ("%s-mvt1-whole-%s.record.json" % (d, tag))) for d in NIGHT_DOCS]
    summary: Dict[str, Any] = dict(tag=tag, name=name, started=time.strftime("%Y-%m-%d %H:%M"), tree=_git("rev-parse", "HEAD"), ok=False, reads={},
                                   mode="update from %s" % from_name if from_name else "full build")
    try:
        old = load_manifest(from_name) if from_name else None
        by_edition = {i["edition"]: rd for rd, i in (old or {}).get("reads", {}).items()}
        reads: List[pathlib.Path] = []
        for d, rec in recs:
            prov = record_provenance(rec)
            pdf = pathlib.Path(((prov.get("settings") or {}).get("args") or {}).get("pdf") or "")
            edition = (re.search(r"(imslp\d+)", pdf.name) or [None, None])[1]
            tdir = BT.TRUTH_DIR / (edition or "?")
            pages = sorted(int(f.stem) for f in tdir.glob("*.json")) if tdir.exists() else []
            if not pages:
                raise RuntimeError("no truth page for %s (%s)" % (d, edition))
            nm = by_edition.get(edition) or (("lit" if "litolff" in d else "bra") + re.sub(r"\D", "", tag)[-4:])
            info = cut_night_read(rec, pages, bd / "gathered" / (nm + ".gathered.json"), log=log)
            summary["reads"][nm] = dict(record=str(rec), edition=edition, pages=pages, **info)
            reads.append(bd / "gathered" / nm)
        carry = dict(**{"from": from_name}, old=old, report={}) if old else None
        man = build(name, reads, log=log, slice_level="light", carry=carry)
        fresh = None
        if carry:
            fresh = [c["id"] for c in man["cases"] if not c.get("carried_from")]
            summary["update"] = carry["report"]
        # admit what was not carried: every wrong case, and controls up to `controls` per page and mark counting the carried ones
        taken = collections.Counter((c["read"], c["key"][0], tuple(sorted(c["controls"]))) for c in man["cases"] if c.get("carried_from") and c["role"] == "control")
        only: List[str] = []
        for c in man["cases"]:
            if fresh is not None and c["id"] not in set(fresh):
                continue
            if c["role"] == "control":
                k = (c["read"], c["key"][0], tuple(sorted(c["controls"])))
                if taken[k] >= controls:
                    continue
                taken[k] += 1
            only.append(c["id"])
        man = admit(name, controls, jobs=jobs, log=log, only=only) if only else man
        summary["admitted_now"] = len(only)
        summary["counts"] = counts(man)
        proof = prove_book(name, jobs=jobs, log=log)
        summary["proof"] = proof
        summary["ok"] = bool(proof["ok"])
    except (Exception, SystemExit) as e:      # noqa: BLE001 -- anything: the version is parked and the reason kept
        summary["error"] = "%s: %s" % (type(e).__name__, e)
        log("FAILED: %s" % summary["error"])
    summary["wall_seconds"] = round(time.time() - t0, 1)
    if bd.exists():
        _wjson(bd / "night-summary.json", summary)
        if not summary["ok"]:
            parked = bd.with_name("%s.failed-%s" % (name, time.strftime("%Y%m%d-%H%M%S")))
            os.rename(bd, parked)
            summary["parked"] = str(parked)
    return summary


def build_night_update(tag: str, name: str, records_dir: Optional[pathlib.Path], jobs: int, from_name: str) -> dict:
    """`update --from OLD --tag T --name NEW`: an update with no fallback (the CLI's own command; `build-night` falls back to a full build)."""
    rdir = pathlib.Path(records_dir) if records_dir else LIB / "_shared-records"
    return _night_make(tag, name, rdir, jobs, 4, from_name)


def build_night(tag: str, name: Optional[str] = None, records_dir: Optional[pathlib.Path] = None, jobs: int = 2, controls: int = 4,
                log=print, from_name: Optional[str] = "auto") -> dict:
    """ROADMAP 2.700: a new book version from one night's two whole-movement records, proved. The version is named after the night
    (`name` defaults to `tag`) and is NEVER an existing one. With an earlier `light` book (`from_name`, default the newest proved one) it is an
    UPDATE: unchanged cases are carried with their reference and admission, only changed, added and re-answered bars are decided and
    admitted again; with none, or when the update fails (its attempt is parked and logged), a full build. A failed build is moved to
    `<name>.failed-<time>`; the previous version is never touched. Writes `night-summary.json` in the book."""
    name = name or tag
    if book_dir(name).exists():
        raise SystemExit("case book %s exists already (%s): a version is never rebuilt in place; name a new one with --name" % (name, book_dir(name)))
    rdir = pathlib.Path(records_dir) if records_dir else LIB / "_shared-records"
    missing = [str(rdir / ("%s-mvt1-whole-%s.record.json" % (d, tag))) for d in NIGHT_DOCS if not (rdir / ("%s-mvt1-whole-%s.record.json" % (d, tag))).exists()]
    if missing:
        raise SystemExit("no record for night %s: %s" % (tag, ", ".join(missing)))
    src = latest_light_book(exclude=name) if from_name == "auto" else (from_name or None)
    s = _night_make(tag, name, rdir, jobs, controls, src, log)
    if not s["ok"] and src:
        log("the update from %s failed (%s); a full build instead" % (src, s.get("error") or "; ".join((s.get("proof") or {}).get("problems") or [])))
        failed = s
        s = _night_make(tag, name, rdir, jobs, controls, None, log)
        s["update_failed"] = dict(from_book=src, error=failed.get("error"), problems=(failed.get("proof") or {}).get("problems"), parked=failed.get("parked"))
        if book_dir(name).exists() or s.get("parked"):
            pass
    return s


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "_child":
        return _child(argv[1])
    ap = argparse.ArgumentParser(prog="case_book", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--name", default=DEFAULT_NAME)
    b.add_argument("--read", action="append", help="DIR/NAME of a saved read (NAME.gathered.json); default the four 12-25 truth reads")
    a = sub.add_parser("admit")
    a.add_argument("--name", default=DEFAULT_NAME)
    a.add_argument("--controls", type=int, default=4, help="control bars tried per page and mark (default 4)")
    a.add_argument("--level", default=None, choices=LEVELS, help="slice level (default: the book's own, from its manifest)")
    a.add_argument("--case", action="append")
    a.add_argument("--jobs", type=int, help="worker children at once (memory guard may lower it); default one after another, as before")
    r = sub.add_parser("run")
    r.add_argument("--name", default=DEFAULT_NAME)
    r.add_argument("--cause", choices=sorted(CAUSES))
    r.add_argument("--drawer", choices=DRAWERS)
    r.add_argument("--case", action="append", default=[])
    r.add_argument("--env", action="append", default=[], help="NAME=VALUE for the ON arm (repeatable)")
    r.add_argument("--plant", help="SUBJECT:QUANTITY[:DELTA] moved in the ON arm (a control: it must show a change)")
    r.add_argument("--controls-whole", action="store_true", help="every control from the saved reads whole (the quarter-hour pass)")
    r.add_argument("--arm", action="append", default=[], metavar="NAME:OMR_A=1,OMR_B=1",
                   help="a named arm (repeatable): the unset arm is decided once and every named arm compared with it, one block each")
    r.add_argument("--jobs", type=int, help="worker children at once (memory guard may lower it); default one after another, as before")
    s = sub.add_parser("stale")
    s.add_argument("--name", default=DEFAULT_NAME)
    li = sub.add_parser("list")
    li.add_argument("--name", default=DEFAULT_NAME)
    li.add_argument("--refused", action="store_true")
    cr = sub.add_parser("check-reference")
    cr.add_argument("--name", default=DEFAULT_NAME)
    cr.add_argument("--read", action="append", required=True)
    bn = sub.add_parser("build-night")
    bn.add_argument("--tag", required=True, help="the night's tag, e.g. 20261226-night (records <doc>-mvt1-whole-<tag>.record.json)")
    bn.add_argument("--name", help="the new version's name (default: the tag); an existing version is never rebuilt")
    bn.add_argument("--records-dir", help="where the records are (default library/_shared-records)")
    bn.add_argument("--jobs", type=int, default=2)
    bn.add_argument("--from", dest="from_book", default="auto", help="update from this earlier light book (default: the newest proved one; 'none' = a full build)")
    up = sub.add_parser("update")
    up.add_argument("--from", dest="from_book", required=True)
    up.add_argument("--tag", required=True)
    up.add_argument("--name", required=True)
    up.add_argument("--records-dir")
    up.add_argument("--jobs", type=int, default=2)
    rl = sub.add_parser("relight")
    rl.add_argument("--from", dest="from_book", required=True)
    rl.add_argument("--name", required=True)
    rl.add_argument("--limit-per-read", type=int)
    fx = sub.add_parser("fixture")
    fx.add_argument("--name", default=DEFAULT_NAME)
    fx.add_argument("--case", action="append", required=True)
    fx.add_argument("--out", required=True)
    o = ap.parse_args(argv)
    if o.cmd == "check-reference":
        bad = 0
        for rd in o.read:
            x = check_reference(o.name, rd)
            print("%s: the page-in-context reference vs the whole read: written %d / %d, %d differ; his items differ %d; bars %d; %.0fs, peak %d MB" % (
                rd, x["written_reference"], x["written_whole"], x["written_differ"], x["items_differ"], x["bars_differ"], x["seconds"], x["peak_rss_mb"]))
            for e in x["examples"][:6] + x["item_examples"][:6]:
                print("   ", e)
            bad += bool(x["written_differ"] or x["items_differ"])
        return 1 if bad else 0
    if o.cmd == "relight":
        man = relight(o.from_book, o.name, o.limit_per_read)
        import statistics
        for rd in man["reads"]:
            rs = [(c["slice"].get("rows_before"), c["slice"]["rows"]) for c in man["cases"] if c["read"] == rd]
            if rs:
                print("%s: %d cases, median rows %s -> %d" % (rd, len(rs), statistics.median(x for x, _ in rs if x) if any(x for x, _ in rs) else "?",
                                                           statistics.median(y for _, y in rs)))
        return 0
    if o.cmd in ("build-night", "update"):
        if o.cmd == "update":
            if book_dir(o.name).exists():
                raise SystemExit("case book %s exists already" % o.name)
            sm = build_night_update(o.tag, o.name, o.records_dir, o.jobs, o.from_book)
        else:
            sm = build_night(o.tag, o.name, o.records_dir, o.jobs, from_name=None if o.from_book == "none" else o.from_book)
        pr = sm.get("proof") or {}
        print("%s case book %s from night %s (%s): %s; %s; %.0f s" % ("OK" if sm["ok"] else "FAILED", sm["name"], sm["tag"], sm.get("mode"),
                                                                    sm.get("counts") or sm.get("error"),
                                                                    "; ".join(pr.get("problems") or []) or "not stale, no switch = NO EFFECT", sm["wall_seconds"]))
        for rd, u in ((sm.get("update") or {}).items()):
            print("  update %s: carried %d, redone %d, added %d, dropped %d; pages decided %s, carried %s" % (
                rd, u["carried"], u["redone"], u["added"], u["dropped"], u["pages_decided"], u["pages_carried"]))
        if sm.get("parked"):
            print("  parked at %s (the previous version is untouched)" % sm["parked"])
        return 0 if sm["ok"] else 1
    if o.cmd == "fixture":
        print(cut_fixture(o.name, o.case, pathlib.Path(o.out)))
        return 0
    if o.cmd == "build":
        reads = [pathlib.Path(x) for x in (o.read or [str(FRESH_1225 / n) for n in DEFAULT_READS])]
        man = build(o.name, reads)
        print("built %s: %d cases, %d refused at build, %.1f MB at %s" % (o.name, len(man["cases"]), len(man["refused_at_build"]),
                                                                        man["size_bytes"] / 1e6, book_dir(o.name)))
        for k, v in counts(man).items():
            print("  %-60s %d" % (k, v))
        return 0
    if o.cmd == "admit":
        man = admit(o.name, o.controls, o.level, o.case, jobs=o.jobs)
        for k, v in counts(man).items():
            print("  %-60s %d" % (k, v))
        rs = collections.Counter((c["admission"] or {}).get("reason") for c in man["cases"] if (c.get("admission") or {}).get("status") == "refused")
        for k, v in rs.most_common():
            print("  refused: %-50s %d" % (k, v))
        return 0
    if o.cmd == "stale":
        man = load_manifest(o.name)
        any_stale = False
        for rd, info in man["reads"].items():
            st = stale_lines(info["gather_commit"])
            any_stale = any_stale or bool(st)
            print("%s gathered on %s: %s" % (rd, (info["gather_commit"] or "?")[:10], "no GATHER reader landed since" if not st else "%d GATHER commits since" % len(st)))
            for l in st:
                print("   " + l)
        # a control that can fail: a book whose gather lacks a landed GATHER reader exits 1 (STALE), never a quiet 0
        print("STALE: this book's cases lack the GATHER readers above; rebuild from a newer gather before trusting a count" if any_stale
              else "FRESH: no GATHER commit since any read's gather")
        return 1 if any_stale else 0
    if o.cmd == "list":
        man = load_manifest(o.name)
        for c in man["cases"] + (man["refused_at_build"] if o.refused else []):
            adm = c.get("admission") or {}
            if o.refused and adm.get("status") == "admitted":
                continue
            print("%-28s %-9s %-7s %-24s %-24s %s %s" % (c["id"], c["publisher"], c["role"], ",".join(x["code"] for x in c["causes"]) or ",".join(c["controls"]),
                                                     c["where"], adm.get("status") or c.get("reason"), adm.get("reason") or ""))
        return 0
    if o.cmd == "run":
        env = parse_env(o.env)
        arms = parse_arms(o.arm) if o.arm else None
        if arms is not None and o.env:
            raise SystemExit("--env makes ONE arm (as before); with --arm name every arm with its own switches: give one or the other")
        if (arms is not None or o.jobs) and o.controls_whole:
            raise SystemExit("--arm and --jobs are not for --controls-whole (each page there is a whole read in one child)")
        if o.controls_whole:
            s = run_controls_whole(o.name, env)
            print_numbers(s)
            for k, v in s["controls"].items():
                print("  controls %-40s %d" % (k, v))
            return 0
        man = load_manifest(o.name)
        cases = choose(man, o.cause, o.drawer, o.case)
        ps = None
        if o.plant:
            parts = o.plant.split(":")
            ps = dict(subject=parts[0], quantity=parts[1], delta=int(parts[2]) if len(parts) > 2 else 1)
            cases = [c for c in (cases or [x for x in man["cases"] if (x.get("admission") or {}).get("status") == "admitted"])
                     if in_bar(ps["subject"], tuple(c["key"]))]
            # a glyph key names a place, not a score: the same (page, system, staff, cell) exists in every read, so a plant is put
            # into ONE read's bar only (found 2026-12-26: without this a plant went into every read's bar of that key)
            reads = sorted({c["read"] for c in cases})
            if len(reads) > 1:
                raise SystemExit("the plant's subject %s is a bar of %d reads (%s): name the case with --case" % (ps["subject"], len(reads), ", ".join(reads)))
        print("case book %s: %d cases (%s)" % (o.name, len(cases), o.cause or o.drawer or ("plant " + o.plant if o.plant else "listed")))
        s = run(o.name, cases, env, ps, arms=arms, jobs=o.jobs)
        if arms is None:
            print_numbers(s)
            if ps and s["no_effect"]:
                print("  THE PLANT MOVED %s and changed nothing written: a field no decider reads -- NOT a pass" % o.plant)
                return 1
            return 0
        rc = 0
        for blk in s["arms"]:
            print("ARM %s (%s) against unset:" % (blk["arm"], " ".join("%s=%s" % kv for kv in blk["env"].items()) or "no switch: every OMR_ switch unset"))
            print_numbers(dict(blk, stamp="%s/%s" % (s["stamp"], blk["arm"])))
            if ps and blk["no_effect"]:
                print("  THE PLANT MOVED %s and changed nothing written in arm %s: a field no decider reads -- NOT a pass" % (o.plant, blk["arm"]))
                rc = 1
        return rc
    return 2


if __name__ == "__main__":
    sys.exit(main())
