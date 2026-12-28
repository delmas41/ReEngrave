"""ROADMAP 2.106 step 2 -- an index of Sean's answers, and a re-scorer.

    python3 -m tools.omr.staged.judged build            # rewrite the index
    python3 -m tools.omr.staged.judged build --check    # exit 1 if the committed index is stale
    python3 -m tools.omr.staged.judged score REC.json --doc litolff [--json OUT]
    python3 -m tools.omr.staged.judged stats
    python3 -m tools.omr.staged.judged score-file EXPORT.musicxml [OFF_THEN_ON.musicxml] --doc litolff   # ROADMAP 2.526: the file, not the record

Every `out/print/**/answers.json` is Sean's word on a gallery of tiles; the
tile's `manifest.json` says which subject each one was. 28 galleries carry a
glyph key and nothing joined them, so every new rule cut its tiles without
asking what was already judged (`docs/plan-2026-10-12-inference-principles.md`
§4, "Re-using Sean's answers"). This module is that join:

* `build_index()` normalises each answered tile to
  `{item, tile, doc, subject, subjects, answer, question_kind, answer_kind,
  value, date, ...}` and writes ONE committed file,
  `benchmarks/acceptance/judged-tiles.json`.
* `score(index, record_path, doc)` reports, for each judged subject, what the
  record now says versus Sean: `right / wrong / narrowed / abstained /
  not_found / unscored`, per item.

## What this is NOT

* **Sean's answer is kept verbatim** (`answer`) beside any parse of it
  (`value`). A parse that is not certain is `None`: an answer is never turned
  into a number it did not say (CLAUDE.md rule 8). Mixed or multi-part answers
  ("6/8, two voices ...") stay `value=None`, `answer_kind="other"`.
* **A subject key is a snapshot of one gather.** A glyph index is the
  detector's output order for that cell, so the same mark on a re-gather can
  carry a different key. A tile that has a `position` (ROADMAP 2.231: page,
  system, staff, cell, page box) is therefore matched BY PLACE (ROADMAP 2.244):
  the glyph box of the same kind in that cell that overlaps the tile's box; the
  id is only a tie-break. A tile without a position keeps the old key, and
  `score()["matched"]` counts the two apart. `not_found` on a key-matched tile
  means *this record has no verdict at that key*, not *the mark is gone*.
* **The scorer compares verdicts, not exported files.** Until further notice
  every test is GATHER + ADJUDICATE (CLAUDE.md §6b), so it reads the standing
  verdict of `Q.DURATION`, `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD`,
  `Q.UNBOXED_INK_IS_A_REST`, `Q.NOTEHEAD_IS_AN_EIGHTH_REST` and `Q.ARC_KIND`
  and nothing downstream. A question kind with no comparator here is
  `unscored` with its kind named; add the comparator when a lane needs it.
* **Big records are streamed.** The Brahms night record is ~6 GB; the scorer
  reads only the `verdicts` array, one object at a time, and keeps the few
  that belong to a judged subject.
"""
from __future__ import annotations

import argparse
import codecs
import json
import mmap
import pathlib
import re
import subprocess
import sys
from collections import Counter, defaultdict
from typing import Any, Dict, Iterable, Iterator, List, Optional, Sequence, Tuple

DERIVED_CHECK = True

_ROOT = pathlib.Path(__file__).resolve().parents[3]
PRINT_DIR = _ROOT / "out" / "print"
INDEX_PATH = _ROOT / "benchmarks" / "acceptance" / "judged-tiles.json"

# ─────────────────────────────────────────────────────────────────────────────
# 1. Normalising what Sean said
# ─────────────────────────────────────────────────────────────────────────────

_NUM_BEATS = {"1": 4.0, "2": 2.0, "4": 1.0, "8": 0.5, "16": 0.25, "32": 0.125,
              "64": 0.0625}
_WORD_BEATS = {"whole": 4.0, "half": 2.0, "quarter": 1.0, "eighth": 0.5,
               "8th": 0.5, "sixteenth": 0.25, "16th": 0.25,
               "thirty-second": 0.125, "32nd": 0.125}
_VALUE = (r"(?P<dot>dot(?:ted)?\s*|dot\.\s*)?"
          r"(?P<v>1|2|4|8|16|32|64|whole|half|quarter|eighth|8th|sixteenth|"
          r"16th|thirty-second|32nd)(?:th|nd|st)?"
          r"(?:\s+(?P<what>note|notes|rest))?")
_ONE = re.compile(r"^\s*" + _VALUE + r"\s*\.?\s*$", re.I)
_NOT_A_NOTE = (
    (re.compile(r"barline|bar line|double bar", re.I), "barline"),
    (re.compile(r"ledger", re.I), "ledger_line"),
    (re.compile(r"\bclef\b", re.I), "clef"),
    (re.compile(r"time sig|\bmeter\b|\bc for common|^\s*\d+/\d+\s*$", re.I),
     "meter"),
    (re.compile(r"trem|slash", re.I), "tremolo"),
    (re.compile(r"accidental|\bacc\b|^(flat|sharp|natural)\b|\bkey\b", re.I),
     "accidental"),
    (re.compile(r"\bdynamic\b|^\s*(p{1,3}|f{1,3}|sf|mf|mp)\s*$", re.I),
     "dynamic"),
    (re.compile(r"end of (a )?slur|\bslur end", re.I), "other_ink"),
    (re.compile(r"not a (note|notehead)", re.I), "not_a_note"),
)


def _beats(v: str, dotted: bool) -> float:
    v = v.lower()
    b = _NUM_BEATS.get(v) if v in _NUM_BEATS else _WORD_BEATS[v]
    return b * 1.5 if dotted else b


def parse_answer(text: Any) -> Tuple[str, Any]:
    """`(answer_kind, value)` of what Sean wrote, or `("other", None)`.

    Conservative: the WHOLE answer must be the recognised form. `value` for a
    duration or a rest is beats in quarter notes (the unit `Q.DURATION`'s
    `beats` is in); for `not_a_note` it is the named thing; for an arc the
    word.
    """
    if not isinstance(text, str):
        return "other", None
    t = re.sub(r"^\s*\d+\.\s+(?=\S)", "", text.strip())   # "6. 8 rest"
    low = t.lower()
    if not t:
        return "other", None
    # several values: "4,4"  "8, 8"  "dotted quarter, quarter"
    parts = [p.strip() for p in re.split(r"\s*,\s*|\s+and\s+", t) if p.strip()]
    if len(parts) > 1:
        ms = [_ONE.match(p) for p in parts]
        if all(ms) and not any((m.group("what") or "").lower() == "rest"
                               for m in ms):
            return "duration_multi", [
                _beats(m.group("v"), bool(m.group("dot"))) for m in ms]
    m = _ONE.match(t)
    if m:
        what = (m.group("what") or "").lower()
        beats = _beats(m.group("v"), bool(m.group("dot")))
        if what == "rest":
            return "rest", beats
        return "duration", beats
    if low in ("tie", "slur"):
        return "arc", low
    first = low.split(" -")[0].split(" (")[0]
    if first in ("tie", "slur"):
        return "arc", first
    if re.match(r"^whole (note )?rest$", low):
        return "rest", 4.0
    if low in ("y", "n"):
        return "yes_no", low == "y"
    # a short answer that is not led by a value; a long one explains, and an
    # explanation that mentions a barline is not "it is a barline"
    led_by_value = re.match(r"\s*" + _VALUE + r"\b", t, re.I) is not None
    if len(t) <= 45 and not led_by_value and not re.search(r"\bnot the\b", low):
        for pat, name in _NOT_A_NOTE:
            if pat.search(t) and not re.search(r"\brest\b", low):
                return "not_a_note", name
    return "other", None


def question_kind(tile: Dict[str, Any], manifest: Dict[str, Any]) -> str:
    q = " ".join(str(x) for x in (tile.get("question"), manifest.get("question"),
                                  tile.get("rule"), tile.get("kind"),
                                  tile.get("tile_is_for")) if x).lower()
    if "printed value" in q or "note value" in q or "value of the note" in q \
            or "what is the printed" in q:
        return "duration"
    if "tie or a slur" in q:
        return "arc"
    if "notehead, a rest, or something else" in q or "is the box" in q:
        return "identity"
    if "belong to" in q or "which staff" in q:
        return "owner"
    if "dynamic" in q:
        return "dynamic"
    if "stem" in q:
        return "stem"
    if "meter" in q or "time signature" in q:
        return "meter"
    if tile.get("kind") in ("mark", "note"):
        return "identity"
    return "unknown"


# ─────────────────────────────────────────────────────────────────────────────
# 2. Reading the two files
# ─────────────────────────────────────────────────────────────────────────────

_META = frozenset({
    "date", "judge", "via", "verbatim", "scoring", "scoring_by_manager",
    "summary", "source", "key", "question", "words", "raw", "convention",
    "score", "order", "who", "by", "agree", "wrong", "of", "scored_by",
    "answered", "branch_of_tiles", "reading", "per_tile", "meter_answer",
    "scored", "truth_file", "quote", "verdict", "answers", "tiles"})
_TILE_KEY = re.compile(r"^(?:tile_\d+|control_\d+|\d+(?:_followup)?|"
                       r"(?:brahms|litolff)_\d+)$")


def _verb(v: Any) -> Tuple[str, Dict[str, Any]]:
    """Sean's words from one answer cell, plus whatever else the cell held."""
    if isinstance(v, str):
        return v, {}
    if isinstance(v, dict):
        for k in ("sean_raw", "sean", "values", "answer", "seans_answer"):
            if isinstance(v.get(k), str):
                return v[k], {x: y for x, y in v.items() if x != k}
            if (isinstance(v.get(k), list) and v[k]
                    and all(isinstance(x, str) for x in v[k])):
                return ", ".join(v[k]), {x: y for x, y in v.items() if x != k}
        return json.dumps(v, sort_keys=True), dict(v)
    return json.dumps(v), {}


def answer_cells(d: Any) -> Tuple[Dict[str, Any], Dict[str, Tuple[str, Dict[str, Any]]]]:
    """`(meta, {tile key: (verbatim, extra)})` for any of the answer-file
    shapes in `out/print`. Meta carries `date` and the gallery-level
    `verbatim`."""
    meta: Dict[str, Any] = {}
    cells: Dict[str, Tuple[str, Dict[str, Any]]] = {}
    if not isinstance(d, dict):
        return meta, cells
    for k in ("date", "answered", "verbatim", "words", "raw", "summary",
              "judge", "who", "by", "via", "source"):
        if isinstance(d.get(k), str):
            meta[k] = d[k]

    def take(src: Any) -> None:
        if isinstance(src, dict):
            for k, v in src.items():
                cells[str(k)] = _verb(v)
        elif isinstance(src, list):
            for e in src:
                if isinstance(e, dict) and ("n" in e or "tile" in e):
                    cells[str(e["n"] if "n" in e else e["tile"])] = _verb(e)

    if isinstance(d.get("answers"), (dict, list)):
        take(d["answers"])
    elif isinstance(d.get("tiles"), (dict, list)):
        take(d["tiles"])
    elif isinstance(d.get("reading"), dict):
        take(d["reading"])
    elif isinstance(d.get("per_tile"), dict):
        for k, v in d["per_tile"].items():
            if isinstance(v, dict) and v.get("whole_bar_rest"):
                cells[str(k)] = ("whole rest", dict(v))
            else:
                cells[str(k)] = _verb(v)
    else:
        for k, v in d.items():
            if k in _META or not _TILE_KEY.match(str(k)):
                continue
            cells[str(k)] = _verb(v)
    if not cells and "quote" in d:           # 2.13b: one verdict for the set
        cells["all"] = (str(d["quote"]), {"verdict": d.get("verdict")})
    return meta, cells


def _stem(x: Any) -> Optional[str]:
    if isinstance(x, str):
        return pathlib.Path(x).stem
    return None


def manifest_tiles(d: Any) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    if isinstance(d, list):
        return {}, [t for t in d if isinstance(t, dict)]
    if not isinstance(d, dict):
        return {}, []
    for k in ("tiles", "heads", "arcs", "slips"):
        if isinstance(d.get(k), list):
            return d, [t for t in d[k] if isinstance(t, dict)]
    return d, []


def _aliases(t: Dict[str, Any]) -> List[str]:
    out: List[str] = []
    n = t.get("n")
    if isinstance(n, int):
        out += [str(n), "tile_%02d" % n]
    if isinstance(t.get("tile"), int):
        out += [str(t["tile"]), "tile_%02d" % t["tile"]]
    for k in ("id", "slip"):
        if isinstance(t.get(k), (str, int)):
            out.append(str(t[k]))
    for k in ("file", "tile"):
        s = _stem(t.get(k))
        if s:
            out.append(s)
    return list(dict.fromkeys(out))


def _doc_of(t: Dict[str, Any], manifest: Dict[str, Any]) -> Optional[str]:
    h = t.get("hidden") if isinstance(t.get("hidden"), dict) else {}
    cand = (t.get("doc"), t.get("document"), t.get("movement"),
            h.get("movement"), t.get("label"), t.get("plate"),
            manifest.get("label"), manifest.get("plate"))
    for c in cand:
        if not isinstance(c, str):
            continue
        low = c.lower()
        if low.startswith("lit") or "litolff" in low or "beethoven" in low:
            return "litolff"
        if low.startswith("brah") or "breitkopf" in low or "317803" in low:
            return "brahms"
        if low.startswith("dvor"):
            return "dvorak"
        if low.startswith("tchai"):
            return "tchaikovsky"
        return low
    return None


def _subjects_of(t: Dict[str, Any]) -> Tuple[List[str], str]:
    """`(subject keys, kind)` -- kind is glyph / cell / none. Only keys the
    manifest actually gave; a key is never constructed from a guess."""
    h = t.get("hidden") if isinstance(t.get("hidden"), dict) else {}
    for raw in (t.get("subject"), t.get("glyph"), t.get("rg"), h.get("key"),
                t.get("subject_2_23")):
        if isinstance(raw, str) and raw.startswith("glyph/"):
            return [raw], "glyph"
        if isinstance(raw, list) and raw and all(
                isinstance(x, str) and x.startswith("glyph/") for x in raw):
            return list(raw), "glyph"
    if isinstance(t.get("cell"), str) and t["cell"].startswith("cell/"):
        return [t["cell"]], "cell"
    for k in ("bar", "cell"):
        v = t.get(k)
        if isinstance(v, list) and len(v) == 4 and all(
                isinstance(x, int) for x in v):
            return ["cell/%d/%d/%d/%d" % tuple(v)], "cell"
    if all(isinstance(t.get(k), int) for k in ("page", "system", "staff", "cell")):
        return ["cell/%d/%d/%d/%d" % (t["page"], t["system"], t["staff"],
                                      t["cell"])], "cell"
    return [], "none"


def _page_box(t: Dict[str, Any]) -> Optional[List[float]]:
    for k in ("page_box_600dpi", "page_box", "window_page_px"):
        v = t.get(k)
        if isinstance(v, list) and len(v) == 4 and all(
                isinstance(x, (int, float)) for x in v):
            return [float(x) for x in v]
    return None


def _git_date(path: pathlib.Path) -> Optional[str]:
    try:
        r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(path)],
                           cwd=str(_ROOT), capture_output=True, text=True)
        return r.stdout.strip() or None
    except Exception:                                         # noqa: BLE001
        return None


def _date_in(s: Any) -> Optional[str]:
    m = re.search(r"20\d\d-\d\d-\d\d", s) if isinstance(s, str) else None
    return m.group(0) if m else None


_TYPE_WORDS = frozenset({"whole", "half", "quarter", "eighth", "16th", "32nd"})


def _lane_report_key(path: pathlib.Path) -> List[Dict[str, Any]]:
    """A blind gallery cut by lane_report / the 2.220 lanes has no manifest.json: its key.json IS the manifest (tile
    number, plate, the glyph key as `subject` or `rg`, the page box). Before this the 2.220 tiles had no subject, were
    'unscored', and the landing check could not see them (a half written blue-half OFF and blue-quarter ON scored 0).
    Only keys that name a written VALUE (`written`, or an `off` and `on`) are read, and they are value questions: a key
    from some other gallery (an owner side, a meter) must not have its answers read as durations."""
    if not path.exists():
        return []
    try:
        d = json.loads(path.read_text())
    except ValueError:
        return []
    out = []
    for t in (d if isinstance(d, list) else []):
        sub = t.get("subject") or t.get("rg")
        if isinstance(t, dict) and isinstance(t.get("tile"), int) and \
                ("written" in t or (isinstance(t.get("off"), str) and t["off"] in _TYPE_WORDS
                                   and isinstance(t.get("on"), str) and t["on"] in _TYPE_WORDS)) and \
                isinstance(sub, str) and sub.startswith("glyph/"):
            out.append(dict(t, question="what is the printed note value", page_box=t.get("page_box") or t.get("box")))
    return out


#: ROADMAP 2.353 (A): what Sean ANSWERED where the words do not parse and the gallery did not say (`scored_as`). One row, one entry,
#: his words quoted with the question they answered (CLAUDE.md s4); nothing else is re-kinded here. Litolff `glyph/10/1/9/0/5`, 2.347-leaves
#: tile 1, "Is the ink in the orange box a notehead?" -- "That is a notehead but the stem ink is broken": a note is written there. He gave
#: no pitch and no value, so none is claimed. The gallery kept no page box (the lane's raw records were deleted): the box is the head box
#: of that key in the saved 20261123-night Litolff record (the same gather the 2.347 tile was cut from), recovered 2026-11-25.
ANSWERED_AS: Dict[Tuple[str, str], Dict[str, Any]] = {
    ("2.347-leaves", "1"): {
        "answer_kind": "is_a_note", "value": True, "question_kind": "identity", "mark_kind": "note",
        "page_box": [619.39, 3468.3225, 641.5975, 3489.9],
        "position": {"page": 10, "system": 1, "staff": 9, "cell": 0, "page_box": [619.39, 3468.3225, 641.5975, 3489.9]},
    },
}


def item_rows(answers_path: pathlib.Path, root: pathlib.Path = PRINT_DIR
              ) -> List[Dict[str, Any]]:
    """The normalised tiles of one gallery."""
    item = str(answers_path.parent.relative_to(root))
    d = json.loads(answers_path.read_text())
    meta, cells = answer_cells(d)
    man_path = answers_path.parent / "manifest.json"
    mmeta, tiles = (manifest_tiles(json.loads(man_path.read_text()))
                    if man_path.exists() else ({}, []))
    if not tiles:
        tiles = _lane_report_key(answers_path.parent / "key.json")
    by_alias: Dict[str, Dict[str, Any]] = {}
    for t in tiles:
        for a in _aliases(t):
            by_alias.setdefault(a, t)
    date = (meta.get("date") or meta.get("answered") or _date_in(meta.get("source"))
            or _date_in(d.get("source") if isinstance(d, dict) else None)
            or _git_date(answers_path))
    rows: List[Dict[str, Any]] = []
    for key, (verb, extra) in sorted(cells.items(), key=lambda kv: kv[0]):
        t = by_alias.get(key) or by_alias.get(key.split("_followup")[0]) or {}
        subs, skind = _subjects_of(t)
        kind, value = parse_answer(verb)
        # Sean's words stay as recorded; what they ANSWERED is `scored_as` when the gallery's question was not the one the
        # words parse as (2026-11-24: 2.164-review's "Tie" answered "is the box a note?", so it claims "an arc, not a note").
        sa = extra.get("scored_as") if isinstance(extra, dict) else None
        if isinstance(sa, dict) and sa.get("answer_kind"):
            kind, value = sa["answer_kind"], sa.get("value")
        h = t.get("hidden") if isinstance(t.get("hidden"), dict) else {}
        fix = ANSWERED_AS.get((item, key))
        if fix:
            kind, value = fix["answer_kind"], fix["value"]
        rows.append({
            "item": item, "tile": key,
            "doc": _doc_of(t, mmeta) if t else None,
            "subject": subs[0] if len(subs) == 1 else None,
            "subjects": subs if len(subs) > 1 else None,
            "subject_kind": skind,
            "page_box": _page_box(t) if t else None,
            "answer": verb,
            "question_kind": question_kind(t, mmeta) if t else "unknown",
            "answer_kind": kind, "value": value,
            "date": date,
            "control": key.startswith("control") or bool(
                t.get("control") or h.get("control")),
            "followup": key.endswith("_followup"),
        })
        # ROADMAP 2.231: which master's cells the tile was cut from, and its page position -- carried only when the
        # gallery recorded them, so every older gallery's row (and the committed index) is unchanged.
        for k in ("cell_map", "position"):
            if t.get(k) is not None:
                rows[-1][k] = t[k]
        if isinstance(extra, dict) and extra.get("later_answers"):
            rows[-1]["later_answers"] = extra["later_answers"]      # Sean's later words on the same tile, kept beside the first
            # ROADMAP 2.713: a later answer that carries a value (`scored_as`) REPLACES the first one's for scoring, newest last;
            # `answer` stays his first words and `later_answers` keeps both visible. Later words with no value change nothing.
            for late in extra["later_answers"]:
                sa2 = late.get("scored_as") if isinstance(late, dict) else None
                if isinstance(sa2, dict) and sa2.get("answer_kind") and sa2.get("value") is not None:
                    rows[-1].update(answer_kind=sa2["answer_kind"], value=sa2["value"])
        if t.get("position") is not None and isinstance(t.get("kind"), str):
            rows[-1]["mark_kind"] = t["kind"]       # ROADMAP 2.244: "the same kind" of a place match
        if fix:
            rows[-1].update(question_kind=fix["question_kind"], page_box=list(fix["page_box"]),
                            position=dict(fix["position"]), mark_kind=fix["mark_kind"])
    return rows


def build_index(root: pathlib.Path = PRINT_DIR) -> Dict[str, Any]:
    rows: List[Dict[str, Any]] = []
    for p in sorted(root.rglob("answers.json")):
        rows.extend(item_rows(p, root))
    return {"what": "Sean's judged tiles, one row per answered tile "
                    "(tools/omr/staged/judged.py; rebuild with "
                    "`python3 -m tools.omr.staged.judged build`)",
            "n_tiles": len(rows),
            "n_items": len({r["item"] for r in rows}),
            "tiles": rows}


def write_index(path: pathlib.Path = INDEX_PATH,
                root: pathlib.Path = PRINT_DIR) -> Dict[str, Any]:
    idx = build_index(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(idx, indent=1, sort_keys=True) + "\n")
    return idx


# ─────────────────────────────────────────────────────────────────────────────
# 3. Streaming the standing verdicts of a (possibly 6 GB) record
# ─────────────────────────────────────────────────────────────────────────────

_QUANTITIES = ("duration", "notehead_is_not_a_notehead",
               "unboxed_ink_is_a_rest", "notehead_is_an_eighth_rest",
               "arc_kind")


def iter_verdicts(path: pathlib.Path, chunk: int = 1 << 26) -> Iterator[Dict[str, Any]]:
    """Every object of the record's `verdicts` array, one at a time, without
    loading the file. `record_io.load_record` is the way to read a record whole;
    this reads one array of it."""
    return iter_array(path, "verdicts", chunk)


def iter_array(path: pathlib.Path, key: str, chunk: int = 1 << 26
               ) -> Iterator[Dict[str, Any]]:
    """The objects of the first JSON array under `"key"` (compact or spaced)."""
    with open(path, "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        found = re.compile(b'"' + key.encode() + b'"\\s*:\\s*\\[').search(m)
        if found is None:
            return
        start = found.end()
        dec = json.JSONDecoder()
        utf = codecs.getincrementaldecoder("utf-8")()
        buf, pos, eof = "", 0, False
        at = start
        while True:
            while not eof and len(buf) - pos < chunk // 4:
                raw = m[at:at + chunk]
                at += len(raw)
                if not raw:
                    eof = True
                    buf = buf[pos:] + utf.decode(b"", final=True)
                    pos = 0
                    break
                buf = buf[pos:] + utf.decode(raw)
                pos = 0
            while pos < len(buf) and buf[pos] in " \n\r\t,":
                pos += 1
            if pos >= len(buf):
                if eof:
                    return
                continue
            if buf[pos] == "]":
                return
            try:
                obj, end = dec.raw_decode(buf, pos)
            except json.JSONDecodeError:
                if eof:
                    return
                # an object straddles the chunk: read more
                raw = m[at:at + chunk]
                at += len(raw)
                if not raw:
                    eof = True
                    buf = buf[pos:] + utf.decode(b"", final=True)
                    pos = 0
                else:
                    buf = buf[pos:] + utf.decode(raw)
                    pos = 0
                continue
            pos = end
            yield obj


def page_boxes(path: pathlib.Path, subjects: Iterable[str]
               ) -> Dict[str, List[float]]:
    """`{subject: bbox_page_px}` from the record's gathered boxes (a detector
    box, or the ink cluster GATHER measured for an unboxed mark). The
    `observations` array is the front of the file; the scan stops at its end."""
    want = set(subjects)
    out: Dict[str, List[float]] = {}
    for o in iter_array(path, "observations"):
        sub = o.get("subject")
        if sub in want and sub not in out:
            b = (o.get("detail") or {}).get("bbox_page_px")
            if isinstance(b, list) and len(b) == 4:
                out[sub] = [float(x) for x in b]
    return out


def split_children(path: pathlib.Path, subjects: Iterable[str]) -> Dict[str, List[str]]:
    """ROADMAP 2.252 r6: `{subject: [child keys]}` for each asked head box GATHER split into the heads inside it (2.252's tall-box split,
    `glyph_box` detail `tall_split.added`: the glyph indexes of the boxes appended in the same cell). The children are the same ink:
    a judged answer on the tall box is the answer on the head written from it (CLAUDE.md s6, matched by place, never by box id alone)."""
    want = set(subjects)
    out: Dict[str, List[str]] = {}
    for o in iter_array(path, "observations"):
        sub = o.get("subject")
        if sub in want and o.get("quantity") == "glyph_box" and sub not in out:
            ts = (o.get("detail") or {}).get("tall_split") or {}
            added = ts.get("added") if isinstance(ts, dict) else None
            if added:
                cell = str(sub).rsplit("/", 1)[0]
                out[sub] = ["%s/%d" % (cell, int(i)) for i in added]
    return out


#: ROADMAP 2.441 (counter fix, DECISIONS 2026-12-12 "a lane that finds a counter misleads fixes the counter itself"): refusals that say
#: "this box is a second box on a head another box writes" -- the head is written from `detail.duplicate_of`'s box
TWIN_REFUSALS = frozenset({"notehead_is_a_duplicate_box", "stacked_head_duplicate", "head_cut_piece"})
#: two boxes are the same ink when at least this share of the smaller lies inside the other (the 2.441 measure on the Litolff
#: 20261210-night record: boxes over one head share 0.74-1.00, a second head on the stem 0.00-0.28)
TWIN_SHARE_MIN = 0.5


def _box_share_held(a: Sequence[float], b: Sequence[float]) -> float:
    """`Q.GLYPH_BOX` values `(class, x, y, w, h)`: the share of the smaller box's area inside the other."""
    ax, ay, aw, ah = (float(v) for v in a[1:5])
    bx, by, bw, bh = (float(v) for v in b[1:5])
    ix = max(0.0, min(ax + aw, bx + bw) - max(ax, bx))
    iy = max(0.0, min(ay + ah, by + bh) - max(ay, by))
    small = min(aw * ah, bw * bh)
    return (ix * iy) / small if small > 0 else 0.0


def duplicate_twins(path: pathlib.Path, S: Dict[Tuple[str, str], Dict[str, Any]]) -> Dict[str, str]:
    """ROADMAP 2.441: `{refused box: the box the head is written from}` for each box in `S` refused as a second box on a head
    (`TWIN_REFUSALS`, `detail.duplicate_of`) whose keeper is the SAME INK -- at least `TWIN_SHARE_MIN` of the smaller box inside the
    other, in the same cell. A judged answer on such a box is the answer on the note written from its twin (CLAUDE.md s6: matched by
    place, never by box id alone: twins). Before this, Sean's answer on the twin scored "wrong" with the note written right beside
    it (10 of his 26 judged-wrong hollow heads on Litolff, 2026-12-12). NEVER a keeper on other ink (a second head on the stem a step
    away stays a loss and scores wrong)."""
    want: Dict[str, str] = {}
    for (sub, q), n in S.items():
        if q == "notehead_is_not_a_notehead" and isinstance(sub, str) and n.get("outcome") == "decided" \
                and n.get("value") is True and n.get("reason") in TWIN_REFUSALS:
            dup = (n.get("detail") or {}).get("duplicate_of")
            if isinstance(dup, str):
                want[sub] = dup
    if not want:
        return {}
    ids = set(want.values())
    cells = {sub.rsplit("/", 1)[0] for sub in want}
    id_sub: Dict[str, str] = {}
    boxes: Dict[str, Sequence[float]] = {}
    for o in iter_array(path, "observations"):
        if o.get("id") in ids:
            id_sub[o["id"]] = o.get("subject")
        sub = o.get("subject")
        if o.get("quantity") == "glyph_box" and isinstance(sub, str) and sub.rsplit("/", 1)[0] in cells and sub not in boxes:
            v = o.get("value")
            if isinstance(v, (list, tuple)) and len(v) == 5:
                boxes[sub] = v
    out: Dict[str, str] = {}
    for sub, dup in want.items():
        k = id_sub.get(dup)
        if not k or k == sub or k.rsplit("/", 1)[0] != sub.rsplit("/", 1)[0] or sub not in boxes or k not in boxes:
            continue
        if _box_share_held(boxes[sub], boxes[k]) >= TWIN_SHARE_MIN:
            out[sub] = k
    return out


def box_matches(rec_box: Sequence[float], tile_box: Sequence[float],
                slack: float = 40.0) -> bool:
    """Centre of the record's box inside the tile's bracket (+/- `slack` px at
    600 dpi). A key alone does not name a document: `glyph/3/0/2/3/13` exists
    in both movements."""
    cx, cy = (rec_box[0] + rec_box[2]) / 2, (rec_box[1] + rec_box[3]) / 2
    return (tile_box[0] - slack <= cx <= tile_box[2] + slack
            and tile_box[1] - slack <= cy <= tile_box[3] + slack)


def standing_for(path: pathlib.Path, subjects: Iterable[str],
                 quantities: Sequence[str] = _QUANTITIES
                 ) -> Dict[Tuple[str, str], Dict[str, Any]]:
    """`{(subject, quantity): standing verdict dict}` for the given subjects.
    Standing = the last verdict on that (subject, quantity) that no other
    verdict supersedes."""
    want = set(subjects)
    qs = set(quantities)
    kept: Dict[Tuple[str, str], List[Dict[str, Any]]] = defaultdict(list)
    for v in iter_verdicts(path):
        if v.get("subject") in want and v.get("quantity") in qs:
            kept[(v["subject"], v["quantity"])].append({
                k: v.get(k) for k in ("id", "subject", "quantity", "outcome",
                                      "value", "decider", "reason", "margin",
                                      "supersedes", "candidates", "detail")})
    out: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for key, vs in kept.items():
        superseded = {x["supersedes"] for x in vs if x.get("supersedes")}
        live = [x for x in vs if x["id"] not in superseded] or vs
        out[key] = live[-1]
    return out


# ─────────────────────────────────────────────────────────────────────────────
# 3b. Matching a tile by PLACE (ROADMAP 2.244; CLAUDE section 6: "matched by place, never by box id alone")
# ─────────────────────────────────────────────────────────────────────────────

#: lane_report change kinds -> the detector categories a glyph box of that kind can have. A kind not here leaves the
#: category free (a place match then rests on the cell and the box alone).
KIND_CATEGORIES = {
    "note": ("notehead",), "rest": ("rest", "unboxed_rest"), "accidental": ("accidental",), "flag": ("flag",),
    "dot": ("structural",), "beam": ("structural",), "tie": ("structural",), "slur": ("structural",),
    "articulation": ("ornament",), "fermata": ("ornament",), "ornament": ("ornament",),
    "dynamic": ("dynamic",), "clef": ("clef",),
}
_GLYPH_KEY = re.compile(r"^glyph/(\d+)/(-?\d+)/(-?\d+)/(-?\d+)/\d+$")
Place = Tuple[int, int, int, int]


def key_place(subject: Any) -> Optional[Place]:
    """`(page, system, staff, cell)` from a glyph key; a cell index restarts per system, so this is the cell's whole name."""
    m = _GLYPH_KEY.match(subject) if isinstance(subject, str) else None
    return tuple(int(x) for x in m.groups()) if m else None      # type: ignore[return-value]


def row_place(row: Dict[str, Any]) -> Optional[Place]:
    """The place a judged tile names by its `position` (page, system, staff, cell), or None: then the old key is all it has."""
    pos = row.get("position")
    if isinstance(pos, dict) and all(isinstance(pos.get(k), int) for k in ("page", "system", "staff", "cell")):
        return (pos["page"], pos["system"], pos["staff"], pos["cell"])
    return None


def row_box(row: Dict[str, Any]) -> Optional[List[float]]:
    pos = row.get("position")
    b = pos.get("page_box") if isinstance(pos, dict) else None
    if isinstance(b, list) and len(b) == 4 and all(isinstance(x, (int, float)) for x in b):
        return [float(x) for x in b]
    return None


def boxes_overlap(a: Sequence[float], b: Sequence[float], slack: float = 4.0) -> Tuple[bool, float]:
    """`(overlap, iou)`: IoU >= 0.3, or the centre of either box inside the other (grown by `slack` px at 600 dpi)."""
    iw, ih = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1])
    iou = iw * ih / (union - iw * ih) if iw > 0 and ih > 0 and union - iw * ih > 0 else 0.0

    def inside(p, q):
        return (q[0] - slack <= (p[0] + p[2]) / 2 <= q[2] + slack
                and q[1] - slack <= (p[1] + p[3]) / 2 <= q[3] + slack)
    return (iou >= 0.3 or inside(a, b) or inside(b, a)), iou


def place_boxes(path: pathlib.Path, pages: Iterable[int]
                ) -> Dict[Place, List[Tuple[str, List[float], Optional[str]]]]:
    """`{(page, system, staff, cell): [(glyph key, page box, detector category)]}` for the given pages, streamed from the
    record's observations (never loaded whole)."""
    want = set(pages)
    out: Dict[Place, List[Tuple[str, List[float], Optional[str]]]] = defaultdict(list)
    for o in iter_array(path, "observations"):
        q = o.get("quantity")
        if q not in ("glyph_box", "unboxed_rest_shape"):    # an unboxed rest is a gathered ink cluster (id >= 350000), not a box
            continue
        pl = key_place(o.get("subject"))
        if pl is None or pl[0] not in want:
            continue
        d = o.get("detail") or {}
        b = d.get("bbox_page_px")
        if isinstance(b, list) and len(b) == 4:
            out[pl].append((o["subject"], [float(x) for x in b], d.get("category") if q == "glyph_box" else "unboxed_rest"))
    return out


def resolve_place(row: Dict[str, Any], boxes: Dict[Place, List[Tuple[str, List[float], Optional[str]]]]
                  ) -> Tuple[Optional[str], str]:
    """`(glyph key in THIS record, how)` for a tile that has a `position`. A mark is in this record at the tile's place if a
    glyph box in the same (page, system, staff, cell) of the same kind overlaps the tile's page box. Several: the tile's own
    key if it is one of them (the id agrees with the place), else the best IoU, then the lower key. How: `place` (found),
    `place_no_box` (the position carries no page box: nothing to overlap), `place_no_mark` (no such mark here)."""
    pl, tb = row_place(row), row_box(row)
    if pl is None or tb is None:
        return None, "place_no_box"
    cats = KIND_CATEGORIES.get(row.get("mark_kind") or "")
    hits = []
    for sub, bb, cat in boxes.get(pl, ()):
        ok, iou = boxes_overlap(bb, tb)
        if ok and (cats is None or cat in cats):
            hits.append((sub, iou))
    if not hits and cats is not None:
        # ROADMAP 2.252 r5: a tile may ask about an ARC through the NOTE it boxes (2.250's tiles: kind `slur`, the box and the key
        # a notehead's), so no arc-kind box overlaps it -- 8 of 8 positioned Litolff tiles went `place_no_mark` that way. The kind
        # then comes from the tile's own key in this record at this place, and the box is found by overlap of that kind.
        own_cat = next((cat for sub, _bb, cat in boxes.get(pl, ()) if sub == row.get("subject")), None)
        if own_cat is not None and own_cat not in cats:
            for sub, bb, cat in boxes.get(pl, ()):
                ok, iou = boxes_overlap(bb, tb)
                if ok and cat == own_cat:
                    hits.append((sub, iou))
    if not hits:
        return None, "place_no_mark"
    own = [h for h in hits if h[0] == row.get("subject")]
    best = own[0] if own else sorted(hits, key=lambda h: (-h[1], h[0]))[0]
    return best[0], "place"


def written_arc_runs(path: pathlib.Path, pages: Iterable[int]) -> Dict[int, List[Dict[str, Any]]]:
    """ROADMAP 2.316 (c): `{page: [run]}` -- the page-arc runs the record's STANDING `page_arc_binding` verdicts WRITE (status `written`: the exporter writes each as one
    arc of that kind on its two heads, and a detector box that witnesses it writes nothing of its own). A run: `{row, kind, bbox, ends, space, start, stop, witnesses}`;
    a run cut into pieces keeps each written piece's own x range. Streamed (the observations then the verdicts), so a Brahms record is safe. `{}` for a record
    gathered without the page pass (the old box path then wrote the arcs)."""
    want = {"page/%d" % p for p in pages}
    rows: Dict[str, Dict[str, Any]] = {}
    for o in iter_array(path, "observations"):
        if o.get("quantity") == "page_arc" and o.get("subject") in want and o.get("value") == "run":
            rows[o["id"]] = o.get("detail") or {}
    kept: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for v in iter_verdicts(path):
        if v.get("quantity") == "page_arc_binding" and v.get("subject") in want:
            kept[v["subject"]].append(v)
    out: Dict[int, List[Dict[str, Any]]] = {}
    for subj, vs in kept.items():
        superseded = {x["supersedes"] for x in vs if x.get("supersedes")}
        v = ([x for x in vs if x["id"] not in superseded] or vs)[-1]
        runs = []
        for e in (v.get("detail") or {}).get("runs") or ():
            d = rows.get(e.get("row"))
            if e.get("status") != "written" or not d or not d.get("bbox_page_px"):
                continue
            bb = [float(x) for x in d["bbox_page_px"]]
            ends = [(float(p[0]), float(p[1])) for p in (d.get("ends") or ())]
            xr = e.get("x_range")
            if xr:     # a piece of the run: its own stretch, its ends at that stretch's two columns (the row's y through the box middle)
                bb = [max(bb[0], float(xr[0])), bb[1], min(bb[2], float(xr[1])), bb[3]]
                ends = [(bb[0], (bb[1] + bb[3]) / 2), (bb[2], (bb[1] + bb[3]) / 2)]
            runs.append(dict(row=e["row"], kind=e.get("kind"), bbox=bb, ends=ends, space=float(d.get("space_page_px") or 16.0),
                             start=e.get("start"), stop=e.get("stop"), witnesses=list(e.get("witnesses") or ())))
        out[int(subj.split("/")[1])] = runs
    return out


def _dist_to_box(p: Tuple[float, float], b: Sequence[float]) -> float:
    dx = max(b[0] - p[0], 0.0, p[0] - b[2])
    dy = max(b[1] - p[1], 0.0, p[1] - b[3])
    return (dx * dx + dy * dy) ** 0.5


def arc_written_at(box: Sequence[float], runs: Sequence[Dict[str, Any]]) -> Optional[Tuple[Dict[str, Any], str]]:
    """ROADMAP 2.316 (c): the written page arc at a judged mark's own place, by its EXTENT -- never any overlap. `(run, how)` or None.
    A tile that boxes the arc's own ink is the run whose extent fits it best (`boxes_overlap`, the highest IoU). A tile that boxes a NOTE (a tie asked through the
    head it ends on, 2.250's tiles) is the run that has an END at that head: the nearest end within one staff space of the box. Any run that merely passes over the box
    (a wide slur above the note) is not at its place."""
    best, how = None, ""
    for r in runs:
        iou = boxes_overlap(r["bbox"], box)[1]
        if iou >= 0.3:
            key = (0, -iou)
            if best is None or key < best[0]:
                best, how = (key, r), "extent fits (IoU %.2f)" % iou
    if best is not None:
        return best[1], how
    for r in runs:
        reach = min((_dist_to_box(e, box) for e in r["ends"]), default=None)
        if reach is not None and reach <= r["space"]:
            key = (1, reach)
            if best is None or key < best[0]:
                best, how = (key, r), "an end of it is %.0f px from the mark" % reach
    return (best[1], how) if best is not None else None


def with_derived_positions(index: Dict[str, Any], max_side: float = 120.0) -> Dict[str, Any]:
    """ANALYSIS ONLY (the control of ROADMAP 2.244): a copy of the index in which every glyph row that has a MARK-sized page
    box (both sides <= `max_side` px at 600 dpi) but no `position` is given the one its own key and box name. Older galleries
    kept the tile WINDOW (200-300 px) as `page_box`; a window overlaps neighbours and is not a mark's place, so those rows
    stay on the key. Shows what the place key does to the old answers."""
    rows = []
    for r in index["tiles"]:
        pl, box = key_place(r.get("subject")), r.get("page_box")
        if r.get("position") is None and pl and isinstance(box, list) and len(box) == 4 and r.get("subject_kind") == "glyph" \
                and max(box[2] - box[0], box[3] - box[1]) <= max_side:
            r = dict(r, position=dict(page=pl[0], system=pl[1], staff=pl[2], cell=pl[3], page_box=box))
        rows.append(r)       # no mark_kind: an old tile's kind is not known, so only cell + box decide
    return dict(index, tiles=rows)


# ─────────────────────────────────────────────────────────────────────────────
# 3c. His pocket-Litolff answers CARRIED BY PLACE to the full-size scan (ROADMAP 2.689)
# ─────────────────────────────────────────────────────────────────────────────
#
# Sean, 2026-12-26: "Drop it entirely" (the pocket Litolff, imslp984073). The full-size scan imslp575951 is the same
# engraving page for page (full-size pdf page N = pocket page N+1; DECISIONS 2026-12-20). His tiles were answered on pocket
# pages, so each is carried the way his seven truth pages were (ROADMAP 2.606 step 3): the tile's PAGE BOX goes through the
# place map (`plate_map`, fitted from the ink of both scans), and is matched to the full-size read's OWN cell on the same
# system and staff that holds the carried box -- never to a pocket id. A pocket glyph key is never used on the full-size
# scan (it names another page's detector order there). An answer whose place cannot be found with certainty is NOT carried:
# it is listed with why, and counted. The carried rows keep his words, the date and the pocket tile they came from.

POCKET_EDITION = "imslp984073"
FULLSIZE_EDITION = "imslp575951"
FULLSIZE_DOC = "litolff-fullsize"
#: the document names his answers carry in the index, by the scan they were answered on
DOC_EDITION = {"litolff": POCKET_EDITION, FULLSIZE_DOC: FULLSIZE_EDITION, "brahms": "imslp317803"}
CARRIED_PATH = _ROOT / "benchmarks" / "acceptance" / "judged-tiles-litolff-fullsize.json"
CARRY_CELLS = _ROOT / "data" / "plate-maps" / "imslp984073-to-imslp575951" / "fullsize-cells-20261226-night.json"
#: a tile whose only box is wider or taller than this (pocket px at 600 dpi, ~7.6 staff spaces) kept its WINDOW, not the
#: mark's box (the 2.244 rule, `with_derived_positions`): a window names no one mark, so it is not carried
CARRY_MAX_SIDE_PX = 120.0
#: a carried place closer than this (staff spaces of the full-size staff) to its cell's left or right edge stands on a
#: barline: which bar it belongs to is not certain, so it is not carried
CARRY_EDGE_SP = 0.25
#: a carried place further than this (staff spaces) above the top line or below the bottom line of its staff is not
#: certainly that staff's (a far ledger note is at most about six spaces out)
CARRY_FAR_SP = 8.0
#: the mark kind an UNPOSITIONED row is matched as, from what he answered (a narrower match, never a value)
_KIND_FROM_ANSWER = {"duration": "note", "duration_multi": "note", "is_a_note": "note", "rest": "rest"}


def _carry_source_place(r: Dict[str, Any]) -> Optional[Tuple[int, int, int, int]]:
    pl = row_place(r)
    if pl is not None:
        return pl
    if r.get("subject_kind") == "glyph":
        return key_place(r.get("subject"))
    m = re.match(r"^cell/(\d+)/(-?\d+)/(-?\d+)/(-?\d+)$", str(r.get("subject") or ""))
    return tuple(int(x) for x in m.groups()) if m else None      # type: ignore[return-value]


def carry_row(r: Dict[str, Any], cells: Dict[str, Any], load_map=None) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """`(carried row, None)` or `(None, why not)` for one pocket-Litolff row. `cells` = `CARRY_CELLS`' content; `load_map(page)`
    = the saved `plate_map.PlateMap` of a pocket page (default: the committed maps)."""
    from . import plate_map as PM
    load_map = load_map or PM.PlateMap.load
    if r.get("subjects"):
        return None, "names several boxes, one page box for all"
    if r.get("subject_kind") not in ("glyph", "cell"):
        return None, "names no mark (no glyph or cell key)"
    src = _carry_source_place(r)
    if src is None:
        return None, "names no cell"
    box = row_box(r) or (r.get("page_box") if isinstance(r.get("page_box"), list) and len(r["page_box"]) == 4 else None)
    if box is None:
        return None, "no page box kept"
    if row_place(r) is None and max(box[2] - box[0], box[3] - box[1]) > CARRY_MAX_SIDE_PX:
        return None, "kept only the tile's window, not the mark's box"
    try:
        pm = load_map(src[0])
        dst, nb = pm.map_box([float(x) for x in box])
    except FileNotFoundError:
        return None, "page outside the mapped first movement"
    except PM.MapRefused as e:      # pragma: no cover - every saved first-movement map is ok
        return None, "the place map refuses this page (%s)" % e
    lines = (cells.get("staff_lines") or {}).get("%d/%d/%d" % (dst, src[1], src[2]))
    if not lines:
        return None, "no staff %d/%d on full-size page %d" % (src[1], src[2], dst)
    ys = sorted(lines)
    sp = (ys[-1] - ys[0]) / max(1, len(ys) - 1)
    cx, cy = (nb[0] + nb[2]) / 2.0, (nb[1] + nb[3]) / 2.0
    if cy < ys[0] - CARRY_FAR_SP * sp or cy > ys[-1] + CARRY_FAR_SP * sp:
        return None, "the carried place is over %g spaces from its staff" % CARRY_FAR_SP
    hit, near_edge = None, False
    pre = "%d/%d/%d/" % (dst, src[1], src[2])
    for k, cb in (cells.get("cells") or {}).items():
        if not k.startswith(pre):
            continue
        if cb[0] <= cx <= cb[2]:
            if cx - cb[0] < CARRY_EDGE_SP * sp or cb[2] - cx < CARRY_EDGE_SP * sp:
                near_edge = True
            hit = int(k.split("/")[3])
            break
    if near_edge:
        return None, "the carried place stands on a barline (within %g space of a cell edge)" % CARRY_EDGE_SP
    if hit is None:
        return None, "no full-size cell holds the carried place on its staff"
    nb = [round(x, 2) for x in nb]
    out = dict(r)
    out.update(doc=FULLSIZE_DOC, page_box=nb, subjects=None,
               position=dict(page=dst, system=src[1], staff=src[2], cell=hit, page_box=nb),
               subject=("cell/%d/%d/%d/%d" % (dst, src[1], src[2], hit)) if r.get("subject_kind") == "cell" else None,
               carried_from=dict(edition=POCKET_EDITION, page=src[0], system=src[1], staff=src[2], cell=src[3], page_box=list(box),
                                 subject=r.get("subject"), item=r.get("item"), tile=r.get("tile"), date=r.get("date"),
                                 answer=r.get("answer")),
               carry=dict(map="data/plate-maps/%s-to-%s/p%d.json" % (POCKET_EDITION, FULLSIZE_EDITION, src[0]),
                          cells=CARRY_CELLS.name, cell_index_differs=hit != src[3],
                          mark_kind_from=("tile" if r.get("mark_kind") else "answer" if _KIND_FROM_ANSWER.get(r.get("answer_kind")) else None)))
    if not out.get("mark_kind") and _KIND_FROM_ANSWER.get(r.get("answer_kind")):
        out["mark_kind"] = _KIND_FROM_ANSWER[r["answer_kind"]]
    return out, None


def carry_index(index: Dict[str, Any], cells: Optional[Dict[str, Any]] = None, load_map=None) -> Dict[str, Any]:
    """Every pocket-Litolff row of the index (doc `litolff`) carried by place, or listed as not carried with why."""
    cells = cells if cells is not None else json.loads(CARRY_CELLS.read_text())
    carried, refused = [], []
    for r in index["tiles"]:
        if r.get("doc") != "litolff":
            continue
        c, why = carry_row(r, cells, load_map)
        if c is not None:
            carried.append(c)
        else:
            refused.append(dict(item=r["item"], tile=r["tile"], answer=r.get("answer"), answer_kind=r.get("answer_kind"),
                                subject=r.get("subject"), followup=r.get("followup"), why=why))
    by_kind: Dict[str, Dict[str, int]] = defaultdict(lambda: {"carried": 0, "not_carried": 0})
    for c in carried:
        by_kind[c["answer_kind"]]["carried"] += 1
    for x in refused:
        by_kind[x["answer_kind"]]["not_carried"] += 1
    unknown_doc = sum(1 for r in index["tiles"] if r.get("doc") is None and r.get("subject_kind") == "glyph" and r.get("page_box"))
    return {"what": "ROADMAP 2.689 (Sean 2026-12-26: \"Drop it entirely\"): Sean's judged tiles answered on POCKET Litolff pages "
                    "(imslp984073), carried BY PLACE to the full-size scan of the same engraving (imslp575951) through the place map "
                    "(data/plate-maps/) into the full-size read's own cells (%s). Each carried row keeps his words, date and the pocket "
                    "tile it came from (`carried_from`); an answer whose place could not be found with certainty is in `not_carried` "
                    "with why. GENERATED by `python3 -m tools.omr.staged.judged carry`; never edit by hand." % CARRY_CELLS.name,
            "n_pocket": len(carried) + len(refused), "n_carried": len(carried), "n_not_carried": len(refused),
            "by_answer_kind": {k: dict(v) for k, v in sorted(by_kind.items())},
            "not_carried_why": dict(Counter(x["why"] for x in refused).most_common()),
            "doc_unknown_not_carried": unknown_doc,
            "doc_unknown_note": "rows whose gallery names no document are not carried: the old scorer guessed their document per "
                                "record from a pocket box, which cannot be done on another scan",
            "tiles": carried, "not_carried": refused}


def write_carried(path: pathlib.Path = CARRIED_PATH, index_path: pathlib.Path = INDEX_PATH) -> Dict[str, Any]:
    c = carry_index(json.loads(index_path.read_text()))
    path.write_text(json.dumps(c, indent=1, sort_keys=True) + "\n")
    return c


def load_index(path: Optional[pathlib.Path] = None) -> Dict[str, Any]:
    """The judged index. The default (no `path`) is the committed index WITH the carried full-size Litolff rows (doc
    `litolff-fullsize`, ROADMAP 2.689) appended; a given `path` is read as it stands."""
    if path is not None:
        return json.loads(pathlib.Path(path).read_text())
    idx = json.loads(INDEX_PATH.read_text())
    if CARRIED_PATH.exists():
        idx = dict(idx, tiles=list(idx["tiles"]) + list(json.loads(CARRIED_PATH.read_text())["tiles"]))
    return idx


def record_edition(path: pathlib.Path, look: int = 5000) -> Optional[str]:
    """The IMSLP edition (`imslpNNN`) a record's `document_identity` row names (among its first observations), or None."""
    for i, o in enumerate(iter_array(path, "observations")):
        if o.get("quantity") == "document_identity":
            m = re.search(r"imslp\d+", str((o.get("detail") or {}).get("edition_path") or ""))
            return m.group(0) if m else None
        if i >= look:
            break
    return None


class ScanMismatch(ValueError):
    """His answers of one scan asked to score a record of another (ROADMAP 2.689: never compared across scans)."""


def resolve_doc(doc: str, record_path: pathlib.Path) -> str:
    """The document whose answers score THIS record. `litolff` names the work: on a full-size record it is the carried
    answers (`litolff-fullsize`); on a pocket record it is refused (the pocket scan is dropped). Any other doc is checked
    against the record's scan where both are known."""
    ed = record_edition(record_path)
    if doc == "litolff" and ed == FULLSIZE_EDITION:
        return FULLSIZE_DOC
    if doc in ("litolff", FULLSIZE_DOC) and ed == POCKET_EDITION:
        raise ScanMismatch("%s is a reading of the POCKET Litolff scan (imslp984073), which is dropped (Sean 2026-12-26: \"Drop it "
                           "entirely\"; ROADMAP 2.689): his answers are scored on the full-size scan imslp575951 only" % record_path)
    want = DOC_EDITION.get(doc)
    if want and ed and ed != want:
        raise ScanMismatch("doc %s holds answers on %s; %s is a reading of %s" % (doc, want, record_path, ed))
    return doc


# ─────────────────────────────────────────────────────────────────────────────
# 4. Scoring a record against the index
# ─────────────────────────────────────────────────────────────────────────────

STATUSES = ("right", "wrong", "narrowed", "abstained", "not_found",
            "unscored", "other_doc", "doc_unresolved")
_EPS = 1e-6


def _beats_of(v: Any) -> Optional[float]:
    if isinstance(v, dict) and isinstance(v.get("beats"), (int, float)):
        return float(v["beats"])
    return None


def _cand_beats(cands: Any) -> List[float]:
    out: List[float] = []
    for c in cands or ():
        b = _beats_of(c.get("value") if isinstance(c, dict) else None)
        if b is not None:
            out.append(b)
    return out


def _near(a: float, b: float) -> bool:
    return abs(a - b) < _EPS


def _duration(sub: str, want: float, S: Dict) -> Tuple[str, str]:
    v = S.get((sub, "duration"))
    # Review reading (2.143 parked OFF, Sean 2026-10-16): a head refused as
    # not-a-notehead is not a note even if the record still carries a stale
    # DECIDED duration -- show the refusal, never the value. Index only.
    n = S.get((sub, "notehead_is_not_a_notehead"))
    kids = S.get(("__tall_split__", sub)) or ()
    if kids and n and n["outcome"] == "decided" and n["value"] is True:
        # ROADMAP 2.252 r6: the tall box was split into the heads inside it and refused as their duplicate -- the note at this ink is
        # written from a child box: scored there (a child matching Sean's value is right; otherwise the first child's own result)
        res = [(k, _duration(k, want, S)) for k in kids]
        for k, (st, note) in res:
            if st == "right":
                return st, "tall box split; child %s: %s" % (k, note)
        k, (st, note) = res[0]
        return st, "tall box split; child %s: %s" % (k, note)
    twin = S.get(("__twin__", sub))
    if twin and n and n["outcome"] == "decided" and n["value"] is True:
        st, note = _duration(twin, want, S)
        return st, "a second box on the head written from %s: %s" % (twin, note)
    if n and n["outcome"] == "decided" and n["value"] is True:
        return "wrong", "refused as not a note (%s)" % n["reason"]
    if v is None:
        return "not_found", "no duration verdict at this key"
    b = _beats_of(v.get("value"))
    if v["outcome"] == "decided" and b is not None:
        note = "decided %.3g beats (%s)" % (b, v["reason"])
        if not _near(b, want) and _near(b * 1.5, want):
            # Sean's dotted value over a head read undotted: the dot is its
            # own mark (`dot_role`); the head's base value is what matched
            note += "; head matches the UNDOTTED value of Sean's dotted answer"
        return ("right" if _near(b, want) else "wrong", note)
    cands = _cand_beats(v.get("candidates"))
    if v["outcome"] == "narrowed":
        if any(_near(c, want) for c in cands):
            return "narrowed", "narrowed %s, answer in set (%s)" % (
                sorted(set(cands)), v["reason"])
        return "wrong", "narrowed %s, answer NOT in set (%s)" % (
            sorted(set(cands)), v["reason"])
    return "abstained", "abstained (%s)" % v["reason"]


def _rest(sub: str, want: float, S: Dict) -> Tuple[str, str]:
    u = S.get((sub, "unboxed_ink_is_a_rest"))
    if u is not None:
        if u["outcome"] != "decided":
            return "abstained", "unboxed rest abstained (%s)" % u["reason"]
        val = u["value"]
        got = {"eighth": 0.5, "quarter": 1.0}.get(val)
        if val is False:
            return "wrong", "read as not a rest (%s)" % u["reason"]
        return ("right" if got is not None and _near(got, want) else "wrong",
                "read as %s rest (%s)" % (val, u["reason"]))
    e = S.get((sub, "notehead_is_an_eighth_rest"))
    if e is not None:
        if e["outcome"] != "decided":
            return "abstained", "narrow-box rest abstained (%s)" % e["reason"]
        if e["value"] is True:
            return ("right" if _near(want, 0.5) else "wrong",
                    "reinstated as an eighth rest (%s)" % e["reason"])
        return "wrong", "narrow box read as not a rest (%s)" % e["reason"]
    n = S.get((sub, "notehead_is_not_a_notehead"))
    if n is not None and n["outcome"] == "decided":
        if n["value"] is True:
            return "right", "refused as not a note (%s)" % n["reason"]
        return "wrong", "kept as a notehead"
    return "not_found", "no rest verdict at this key"


def _not_a_note(sub: str, what: str, S: Dict) -> Tuple[str, str]:
    u = S.get((sub, "unboxed_ink_is_a_rest"))
    if u is not None and u["outcome"] == "decided":
        return ("right" if u["value"] is False else "wrong",
                "unboxed ink read as %s (%s)" % (u["value"], u["reason"]))
    n = S.get((sub, "notehead_is_not_a_notehead"))
    if n is None:
        return "not_found", "no note-or-not verdict at this key"
    if n["outcome"] != "decided":
        return "abstained", "note-or-not abstained (%s)" % n["reason"]
    return ("right" if n["value"] is True else "wrong",
            "refused as not a note (%s)" % n["reason"] if n["value"]
            else "kept as a notehead")


def _is_a_note(sub: str, S: Dict) -> Tuple[str, str]:
    """ROADMAP 2.353 (A): Sean said the ink at this place IS a notehead. Right = the record keeps a note there (not refused as a
    note) and writes it; wrong = refused as no note. His words carry no pitch and no value, so neither is judged. A head kept but with
    no decided value is written nowhere (EXPORT drops a narrowed note), so it is `narrowed` / `abstained`, never `right`."""
    n = S.get((sub, "notehead_is_not_a_notehead"))
    kids = S.get(("__tall_split__", sub)) or ()
    if kids and n and n["outcome"] == "decided" and n["value"] is True:
        res = [(k, _is_a_note(k, S)) for k in kids]
        for k, (st, note) in res:
            if st == "right":
                return st, "tall box split; child %s: %s" % (k, note)
        k, (st, note) = res[0]
        return st, "tall box split; child %s: %s" % (k, note)
    twin = S.get(("__twin__", sub))
    if twin and n and n["outcome"] == "decided" and n["value"] is True:
        st, note = _is_a_note(twin, S)
        return st, "a second box on the head written from %s: %s" % (twin, note)
    if n is None:
        return "not_found", "no note-or-not verdict at this key"
    if n["outcome"] != "decided":
        return "abstained", "note-or-not abstained (%s)" % n["reason"]
    if n["value"] is True:
        return "wrong", "refused as not a note (%s)" % n["reason"]
    d = S.get((sub, "duration"))
    if d is not None and d["outcome"] == "decided" and _beats_of(d.get("value")) is not None:
        return "right", "kept as a notehead, written (%s)" % d["reason"]
    if d is not None and d["outcome"] == "narrowed":
        return "narrowed", "kept as a notehead but its value is only narrowed (%s)" % d["reason"]
    return "abstained", "kept as a notehead, no decided value (%s)" % (d["reason"] if d else "no duration verdict")


def _arc(sub: str, want: str, S: Dict) -> Tuple[str, str]:
    a = S.get((sub, "arc_kind"))
    if a is None:
        return "not_found", "no arc_kind verdict at this key"
    if a["outcome"] != "decided":
        return "abstained", "arc kind abstained (%s)" % a["reason"]
    return ("right" if a["value"] == want else "wrong",
            "read as %s (%s)" % (a["value"], a["reason"]))


#: Question kinds whose answers are not a value of the verdicts compared here
#: (an owner side, a dynamic's letters, a stem count, a meter): a `2` or a
#: `beam` answered to one of those is not a duration or a refusal.
_NOT_SCORED_QUESTIONS = frozenset({"stem", "owner", "dynamic", "meter"})


def _refused_as_not_a_note(sub: str, S: Dict) -> bool:
    n = S.get((sub, "notehead_is_not_a_notehead"))
    return bool(n and n["outcome"] == "decided" and n["value"] is True and not S.get(("__tall_split__", sub)))


def _written_subjects(subs: Sequence[str], S: Dict) -> List[str]:
    """ROADMAP 2.316 (c): a tile that names several boxes asks about ONE note, and the file writes the boxes that are NOT refused as ink that is no note. A box the
    exporter refuses (a second box on the head, a barline's ink, the clef) writes nothing, so it cannot make the note it is not wrong (Litolff "2.78-phase2-review"
    tile 11: the eighth is still written 0.5 beat, its neighbour box is refused as the barline's ink). With every named box refused the note is not written: they
    all stay, and score as they always did."""
    keep = [s for s in subs if not _refused_as_not_a_note(s, S)] or list(subs)
    # ROADMAP 2.353 (B): the same holds for a box with no DECIDED value. EXPORT refuses to argmax a narrowing and drops that note
    # (`duration_narrowed`), so beside a box that is decided, the narrowed one writes nothing (Brahms p0 "2.78-phase2-review" tile 5: the
    # sixteenth /1 is written, the second head-sized box /15 at the stem's far end is dropped). Where NO box is decided, all stay.
    decided = [s for s in keep if _decided_value(s, S)]
    return decided or keep


def _decided_value(sub: str, S: Dict) -> bool:
    v = S.get((sub, "duration"))
    return bool(v and v["outcome"] == "decided" and _beats_of(v.get("value")) is not None)


def score_row(row: Dict[str, Any], S: Dict) -> Tuple[str, str, Optional[float]]:
    """`(status, note, margin)` for one judged tile against standing verdicts."""
    subs = row.get("subjects") or ([row["subject"]] if row.get("subject") else [])
    kind, value = row["answer_kind"], row["value"]
    if row["question_kind"] in _NOT_SCORED_QUESTIONS:
        return "unscored", "question kind %s has no comparator" % row[
            "question_kind"], None
    if row["subject_kind"] != "glyph" or not subs:
        return "unscored", "no glyph subject (%s)" % row["subject_kind"], None
    if kind in ("duration", "rest", "not_a_note", "arc", "is_a_note") and value is not None:
        if kind == "duration":
            subs = _written_subjects(subs, S)
        results = []
        for s in subs:
            if kind == "duration":
                results.append(_duration(s, value, S))
            elif kind == "rest":
                results.append(_rest(s, value, S))
            elif kind == "not_a_note":
                results.append(_not_a_note(s, value, S))
            elif kind == "is_a_note":
                results.append(_is_a_note(s, S))
            else:
                results.append(_arc(s, value, S))
        stat = results[0][0]
        disagree = False
        for r, _n in results:
            if r != stat:
                stat = "wrong" if "wrong" in (stat, r) else r
                disagree = True
        note = "; ".join(n for _s, n in results)
        if disagree and kind == "duration":
            # ROADMAP 2.353 (B): a tile that lists several boxes asks about one note; when the boxes that are written still disagree
            # the scorer says so and picks none (CLAUDE.md rule 8: it never turns "cannot tell" into an answer).
            stat, note = "unscored", "SUBJECTS DISAGREE (%s): %s" % (
                ", ".join("%s %s" % (s, r) for s, (r, _n) in zip(subs, results)), note)
        marg = None
        for s in subs:
            for q in ("duration", "unboxed_ink_is_a_rest", "notehead_is_an_eighth_rest",
                      "notehead_is_not_a_notehead", "arc_kind"):
                v = S.get((s, q))
                if v is not None and v.get("margin") is not None:
                    marg = v["margin"]
        return stat, note, marg
    return "unscored", "no comparator for %s answer (%s)" % (kind, row["question_kind"]), None


def score(index: Dict[str, Any], record_path: pathlib.Path, doc: str, by: str = "place"
          ) -> Dict[str, Any]:
    """Each judged tile against the record's standing verdicts. `by="place"` (default, ROADMAP 2.244): a tile that has a
    `position` is found in THIS record by (page, system, staff, cell) + an overlapping box of the same kind and scored at
    the glyph key found there; a tile without a position keeps the old key. `by="key"` is the old rule for every tile (the
    control). `matched` counts place / key / unmatched, so no tile drops silently."""
    want_ed, ed = DOC_EDITION.get(doc), record_edition(record_path)
    if want_ed and ed and ed != want_ed:       # ROADMAP 2.689: his answers of one scan never score a reading of another
        raise ScanMismatch("doc %s holds his answers on %s; %s is a reading of %s%s" % (
            doc, want_ed, record_path, ed, " (say --doc litolff: the carried full-size answers)" if ed == FULLSIZE_EDITION else ""))
    rows = index["tiles"]
    # tiles whose manifest names no document: kept for this record only where
    # the record's own box for the key sits inside the tile's page bracket
    # (ROADMAP 2.689: never on the full-size Litolff -- every answer of his there is CARRIED with its place; a pocket key
    # looked up on another scan names another page's detector order)
    unknown = [r for r in rows if r["doc"] is None
               and r["subject_kind"] == "glyph" and r["page_box"]
               and not r["followup"]] if doc != FULLSIZE_DOC else []
    boxes = page_boxes(record_path, {s for r in unknown
                                     for s in (r["subjects"] or [r["subject"]])})
    resolved = {id(r) for r in unknown
                if all(s in boxes and box_matches(boxes[s], r["page_box"])
                       for s in (r["subjects"] or [r["subject"]]))}
    mine = [r for r in rows if (r["doc"] == doc or id(r) in resolved)
            and r["subject_kind"] == "glyph" and not r["followup"]]
    placed = {id(r): r for r in mine
              if by == "place" and row_place(r) is not None and not r["subjects"]}
    where: Dict[int, Tuple[Optional[str], str]] = {}
    if placed:
        pb = place_boxes(record_path, {row_place(r)[0] for r in placed.values()})
        where = {i: resolve_place(r, pb) for i, r in placed.items()}
    # ROADMAP 2.316 (c): an ARC answer is scored on what the FILE writes at the mark's own place -- the page arc run written there (its kind), found by the mark's
    # extent -- not on the verdict of whichever detector box overlaps it. A record with no written run there keeps the verdict comparison below.
    arc_file: Dict[int, Tuple[str, str, str]] = {}
    arcs_ = [r for r in mine if r["answer_kind"] == "arc" and r["value"] is not None and not r["subjects"]]
    if arcs_:
        def _pg(r):
            pl = row_place(r)
            if pl is not None:
                return pl[0]
            k = key_place(r["subject"])
            return k[0] if k else None
        runs_by_page = written_arc_runs(record_path, {p for p in map(_pg, arcs_) if p is not None})
        if any(runs_by_page.values()):
            need = {r["subject"] for r in arcs_ if row_box(r) is None and r["subject"]}
            own = page_boxes(record_path, need) if need else {}
            for r in arcs_:
                bx = row_box(r) or own.get(r["subject"])
                pg = _pg(r)
                if bx is None or pg is None or not runs_by_page.get(pg):
                    continue
                hit = arc_written_at(bx, runs_by_page[pg])
                if hit is not None:
                    run, how = hit
                    arc_file[id(r)] = ("right" if run["kind"] == r["value"] else "wrong",
                                       "the file writes a page arc here: %s (run %s; %s)" % (run["kind"], run["row"], how), run["row"])
    subjects = {s for r in mine if id(r) not in placed for s in (r["subjects"] or [r["subject"]])}
    subjects |= {w[0] for w in where.values() if w[0]}
    splits = split_children(record_path, subjects)          # ROADMAP 2.252 r6: a split tall box's answer is its children's
    S = standing_for(record_path, subjects | {k for ks in splits.values() for k in ks})
    for sub_, ks in splits.items():
        S[("__tall_split__", sub_)] = ks
    twins = duplicate_twins(record_path, S)                 # ROADMAP 2.441: a refused twin's answer is its keeper's note
    if twins:
        S.update(standing_for(record_path, set(twins.values()) - subjects))
        for sub_, k in twins.items():
            S[("__twin__", sub_)] = k
    per_item: Dict[str, Counter] = defaultdict(Counter)
    detail: List[Dict[str, Any]] = []
    matched: Counter = Counter()
    for r in rows:
        if r["followup"]:
            continue
        if r["doc"] != doc and id(r) not in resolved:
            per_item[r["item"]]["other_doc" if r["doc"] else "doc_unresolved"] += 1
            continue
        how, sub = None, None
        if id(r) in arc_file:
            status, note, _run = arc_file[id(r)]
            margin, how = None, "file_page_arc"
            matched["file_page_arc"] += 1
        elif id(r) in placed:
            sub, how = where[id(r)]
            if sub is None:
                status, note, margin = (
                    "not_found", "no %s mark at page/system/staff/cell %s overlapping the tile's box (%s)"
                    % (r.get("mark_kind") or "same-kind", "/".join(map(str, row_place(r))), how), None)
                matched[how] += 1
            else:
                status, note, margin = score_row(dict(r, subject=sub, subjects=None), S)
                matched["place"] += 1
                if r["subject"] and sub != r["subject"]:     # a carried row asks no id (ROADMAP 2.689)
                    matched["place_moved_id"] += 1
        else:
            status, note, margin = score_row(r, S)
            matched["key"] += 1
        per_item[r["item"]][status] += 1
        d = {"item": r["item"], "tile": r["tile"],
             "subject": sub or r["subject"] or r["subjects"], "answer": r["answer"],
             "status": status, "note": note, "margin": margin,
             "doc_by": "manifest" if r["doc"] == doc else "page_box",
             "matched_by": how or "key"}
        if id(r) in placed:
            d["subject_asked"] = r["subject"]
        detail.append(d)
    total = Counter()
    for c in per_item.values():
        total.update(c)
    return {"record": str(record_path), "doc": doc, "totals": dict(total),
            "matched": dict(matched),
            "per_item": {k: dict(v) for k, v in sorted(per_item.items())},
            "tiles": detail}


def render(rep: Dict[str, Any]) -> str:
    cols = ("right", "wrong", "narrowed", "abstained", "not_found", "unscored")
    lines = ["scored against %s (doc=%s)" % (rep["record"], rep["doc"]),
             "%-34s" % "item" + "".join("%10s" % c for c in cols)]
    for item, c in rep["per_item"].items():
        if not any(c.get(k) for k in cols):
            continue
        lines.append("%-34s" % item[:34] + "".join("%10d" % c.get(k, 0) for k in cols))
    t = rep["totals"]
    lines.append("%-34s" % "TOTAL" + "".join("%10d" % t.get(k, 0) for k in cols))
    m = rep.get("matched") or {}
    lines.append("matched: by place %d (%d at another id than the one asked) | by id key, no position %d | position but no mark here %d | "
                 "arc answers scored on the page arc the file writes at their place %d"
                 % (m.get("place", 0), m.get("place_moved_id", 0), m.get("key", 0),
                    m.get("place_no_mark", 0) + m.get("place_no_box", 0), m.get("file_page_arc", 0)))
    return "\n".join(lines)


def compare_scores(a: Dict[str, Any], b: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Per tile, where two scorings of one record disagree: `[{item, tile, a, b, ...}]`, keyed by (item, tile)."""
    bb = {(t["item"], t["tile"]): t for t in b["tiles"]}
    out = []
    for t in a["tiles"]:
        u = bb.get((t["item"], t["tile"]))
        if u is not None and (t["status"], t["subject"]) != (u["status"], u["subject"]):
            out.append({"item": t["item"], "tile": t["tile"], "a": t["status"], "b": u["status"],
                        "a_subject": t["subject"], "b_subject": u["subject"], "b_note": u["note"]})
    return out


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--check", action="store_true")
    c = sub.add_parser("carry", help="ROADMAP 2.689: carry the pocket-Litolff answers by place to the full-size scan (writes %s)"
                       % CARRIED_PATH.name)
    c.add_argument("--check", action="store_true")
    s = sub.add_parser("score")
    s.add_argument("record")
    s.add_argument("--doc", required=True, help="litolff (the work: on a full-size record, his carried answers) | litolff-fullsize | brahms")
    s.add_argument("--json")
    s.add_argument("--by", choices=("place", "key"), default="place")
    s.add_argument("--derive-position", action="store_true",
                   help="ANALYSIS: give every old glyph row with a page box the position its key and box name, then score "
                        "by place and by key and list every tile the two disagree on (ROADMAP 2.244 control)")
    sub.add_parser("stats")
    from . import judged_file        # ROADMAP 2.526: the same answers, scored on the EXPORTED FILE (a lane that only changes how the file is written)
    judged_file.add_arguments(sub.add_parser("score-file", help="Sean's judged answers against an exported MusicXML (2.526)"))
    a = ap.parse_args(argv)
    if a.cmd == "score-file":
        return judged_file.run(a)
    if a.cmd == "build":
        if a.check:
            fresh = build_index()
            have = json.loads(INDEX_PATH.read_text()) if INDEX_PATH.exists() else {}
            if have.get("tiles") != fresh["tiles"]:
                print("judged-tiles.json is stale: run `python3 -m "
                      "tools.omr.staged.judged build`", file=sys.stderr)
                return 1
            print("judged-tiles.json current: %d tiles" % fresh["n_tiles"])
            return 0
        idx = write_index()
        print("wrote %s: %d tiles in %d items" % (INDEX_PATH, idx["n_tiles"],
                                                 idx["n_items"]))
        return 0
    if a.cmd == "carry":
        if a.check:
            fresh = carry_index(json.loads(INDEX_PATH.read_text()))
            have = json.loads(CARRIED_PATH.read_text()) if CARRIED_PATH.exists() else {}
            if have != json.loads(json.dumps(fresh, sort_keys=True)):
                print("%s is stale: run `python3 -m tools.omr.staged.judged carry`" % CARRIED_PATH.name, file=sys.stderr)
                return 1
            print("%s current: %d of %d carried" % (CARRIED_PATH.name, fresh["n_carried"], fresh["n_pocket"]))
            return 0
        c = write_carried()
        print("wrote %s: %d of %d pocket-Litolff answers carried, %d not carried" % (CARRIED_PATH, c["n_carried"], c["n_pocket"], c["n_not_carried"]))
        for k, v in c["by_answer_kind"].items():
            print("  %-16s carried %4d  not carried %4d" % (k, v["carried"], v["not_carried"]))
        for why, n in c["not_carried_why"].items():
            print("  not carried %4d: %s" % (n, why))
        return 0
    idx = load_index()
    if a.cmd == "stats":
        rows = idx["tiles"]
        print("%d tiles, %d items" % (len(rows), idx["n_items"]))
        print("by doc:", dict(Counter(r["doc"] for r in rows)))
        print("by answer_kind:", dict(Counter(r["answer_kind"] for r in rows)))
        print("by subject_kind:", dict(Counter(r["subject_kind"] for r in rows)))
        return 0
    if a.derive_position:
        try:
            a.doc = resolve_doc(a.doc, pathlib.Path(a.record))
        except ScanMismatch as e:
            print("REFUSED: %s" % e, file=sys.stderr)
            return 2
        didx = with_derived_positions(idx)
        by_key = score(idx, pathlib.Path(a.record), a.doc, by="key")
        rep = score(didx, pathlib.Path(a.record), a.doc, by="place")
        print("BY KEY (old):\n" + render(by_key) + "\nBY PLACE (positions derived from each old row's key and box):\n" + render(rep))
        diffs = compare_scores(by_key, rep)
        print("%d tiles score differently by place than by key:" % len(diffs))
        for d in diffs:
            print("  %s tile %s: %s -> %s  asked %s, found %s  (%s)" % (d["item"], d["tile"], d["a"], d["b"], d["a_subject"], d["b_subject"], d["b_note"]))
        if a.json:
            pathlib.Path(a.json).write_text(json.dumps(dict(by_key=by_key, by_place=rep, differ=diffs), indent=1) + "\n")
        return 0
    try:
        a.doc = resolve_doc(a.doc, pathlib.Path(a.record))
    except ScanMismatch as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    rep = score(idx, pathlib.Path(a.record), a.doc, by=a.by)
    print(render(rep))
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(rep, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
