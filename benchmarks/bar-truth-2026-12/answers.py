"""ROADMAP 2.448 -- record Sean's answers on the side-by-side bar tiles and turn them into bar-content truth.

    add   --sheet-dir DIR --n 12 --said "<his words, verbatim>" [--events "<bar after his answer>"] [--note "..."]
          appends one line to answers/<plate>-p<page>.jsonl with the question it answered. "same" (or yes/right/
          correct) confirms MY reading shown on the tile; anything else needs --events: the bar as he says it is,
          in the filled-reading notation (filled/<plate>-p<page>.txt header).
    build --sheet-dir DIR
          writes data/hand-truth/bars/<edition>/<page>.json: one row per answered bar, keyed by PLACE (system, staff,
          cell, written bar, cell box in page px). An unanswered bar is not written: it stays unjudged.

Only his answer makes truth. The tile's right side was my pre-fill; the question each answer answered is stored
with it (CLAUDE §6: answers recorded with what they answered).
"""
from __future__ import annotations

import argparse
import datetime
import importlib.util
import json
import pathlib
import re
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
_spec = importlib.util.spec_from_file_location("bt_fill", str(HERE / "fill.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

SAME = {"same", "yes", "right", "correct", "ok", "good", "same.", "yes."}
QUESTION = ("For each number: same, or say what to change -- or just tell me what's in the bar.")
FIRST_SHEETS = "465836a6a"
KINDS = ["notes", "rests", "pitch", "written_value", "dots", "ties", "accidentals_in_force", "stem_slash"]


def _paths(sheet_dir: pathlib.Path):
    key = json.loads((sheet_dir / "key.json").read_text())
    stem = "%s-p%d" % (key["plate"], key["page"])
    return key, HERE / "answers" / (stem + ".jsonl")


def add(a) -> int:
    key, af = _paths(pathlib.Path(a.sheet_dir))
    if a.key:                                 # the answer was given on an EARLIER version of the sheets: its own key
        key = json.loads(pathlib.Path(a.key).read_text())
    tile = next(t for t in key["tiles"] if t["n"] == a.n)
    said = a.said.strip()
    if a.events:
        events = a.events
    elif said.lower().strip(" .!") in {s.strip(".") for s in SAME} and tile.get("mine_events"):
        events = tile["mine_events"]
    else:
        raise SystemExit("tile %d: his answer is not 'same' -- give --events for the bar as he says it is" % a.n)
    F.parse_bar(events)                                       # must parse
    row = dict(n=a.n, sheets=a.sheets, said=said, asked=QUESTION, tile_question=tile.get("mine_ask"),
               shown=tile.get("mine_events") or tile.get("ours_text"), events=events, marks=a.marks, note=a.note,
               interpretation=a.interpretation, recorded=datetime.date.today().isoformat(),
               place=dict(system=tile["system"], staff=tile["staff"], cell=tile["cell"], bar=tile["bar"]))
    af.parent.mkdir(parents=True, exist_ok=True)
    with af.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("recorded", a.n, "->", af.relative_to(REPO))
    return 0


_KEYS: dict = {}


def _key_at(sheet_dir: pathlib.Path, commit: str):
    """key.json as it stood at `commit` -- the key the sheets drawn in that commit were drawn from -- or None"""
    if commit not in _KEYS:
        rel = (sheet_dir.resolve() / "key.json").relative_to(REPO)
        try:
            out = subprocess.run(["git", "show", "%s:%s" % (commit, rel)], cwd=str(REPO), capture_output=True,
                                 text=True, timeout=60)
            k = json.loads(out.stdout) if out.returncode == 0 else None
        except Exception:
            k = None
        _KEYS[commit] = {(t["system"], t["staff"], t["cell"]): t for t in k["tiles"]} if k else None
    return _KEYS[commit]


def _shown_marks(sheet_dir: pathlib.Path, r: dict):
    """the marks the tile he answered showed, read from the key of the sheets he answered; None if not on record"""
    pl = r["place"]
    for h in re.findall(r"\b[0-9a-f]{7,40}\b", r.get("sheets") or ""):
        tiles = _key_at(sheet_dir, h)
        t = tiles and tiles.get((pl["system"], pl["staff"], pl["cell"]))
        if t and "mine_marks" in t and t.get("mine_events") == r.get("shown"):
            return t.get("mine_marks") or ""
    return None


def build(a) -> int:
    key, af = _paths(pathlib.Path(a.sheet_dir))
    rows = [json.loads(l) for l in af.read_text().splitlines() if l.strip()] if af.exists() else []
    last = {}
    for r in rows:                                            # a later answer on the same PLACE replaces an earlier one
        pl = r["place"]
        last[(pl["system"], pl["staff"], pl["cell"])] = r
    tiles = {t["n"]: t for t in key["tiles"]}
    by_place = {(t["system"], t["staff"], t["cell"]): t for t in key["tiles"]}
    bars = []
    for pk, r in sorted(last.items()):
        t = by_place[pk]
        n = r["n"]
        # marks (dynamics, words, fermatas, slurs, staccato) are judged from the second sheets on: the first sheets
        # showed none and he was not asked about them
        kinds = KINDS + ([] if r.get("sheets") == FIRST_SHEETS else ["marks"])
        marks, marks_from = r.get("marks"), None
        if marks is None and "marks" in kinds:
            # his answer named no marks, so the marks the tile showed stand ("good" covers the whole tile; a
            # correction named its marks whenever it changed them). Only the key the sheets were drawn with (as it
            # stood in the sheets' commit) says what the tile showed: where that is not on record the bar's marks
            # are unknown, never none.
            shown = _shown_marks(pathlib.Path(a.sheet_dir), r)
            if shown is not None:
                marks, marks_from = shown, "shown on the tile he answered"
            else:
                kinds = KINDS
        row = dict(place=dict(system=t["system"], staff=t["staff"], cell=t["cell"], bar=t["bar"],
                              staff_name=t["staff_name"], cell_box_page_px=t["cell_box_page_px"]),
                   events=r["events"], marks=marks, note=r.get("note"), kinds_complete=kinds,
                   answer_ref=dict(file=str(af.relative_to(REPO)), sheets=r.get("sheets"), n=n, said=r["said"]))
        if marks_from:
            row["marks_from"] = marks_from
        bars.append(row)
    ed = tiles[next(iter(tiles))]["edition"]
    out = REPO / "data" / "hand-truth" / "bars" / ed / ("%d.json" % key["page"])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(dict(_what="Bar content Sean gave or confirmed on side-by-side tiles (ROADMAP 2.448). "
                                         "GENERATED by benchmarks/bar-truth-2026-12/answers.py build from his "
                                         "verbatim answers; never edit by hand.",
                                   edition=ed, plate=key["plate"], pdf_page_index=key["page"],
                                   notation="benchmarks/bar-truth-2026-12/filled/ header", bars=bars), indent=1))
    print("bars judged", len(bars), "of", len(tiles), "->", out.relative_to(REPO))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("--sheet-dir", required=True)
    p.add_argument("--n", type=int, required=True)
    p.add_argument("--said", required=True)
    p.add_argument("--events")
    p.add_argument("--note", help="what he said about marks between the notes (dynamics, words, ties across bars)")
    p.add_argument("--marks", help="marks he named, 'p@0.5 cresc.@0.5 fermata@1' (@ = onset in quarters, under/over that event)")
    p.add_argument("--interpretation", help="OUR reading of his words where they could mean two things -- labelled ours")
    p.add_argument("--key", help="key.json of the sheet version he answered, when not the current one")
    p.add_argument("--sheets", default="current", help="which sheet version he answered (a commit)")
    p = sub.add_parser("build")
    p.add_argument("--sheet-dir", required=True)
    a = ap.parse_args()
    return add(a) if a.cmd == "add" else build(a)


if __name__ == "__main__":
    raise SystemExit(main())
