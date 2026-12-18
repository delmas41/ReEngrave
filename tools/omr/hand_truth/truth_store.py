"""ONE truth store: every place Sean has judged, keyed by place, with what kind of mark is complete there (ROADMAP 2.448).

    python3 -m tools.omr.hand_truth.truth_store            # writes data/hand-truth/TRUTH-STORE.json
    python3 -m tools.omr.hand_truth.truth_store --check    # exit 1 if the committed file is stale
    python3 -m tools.omr.hand_truth.truth_store --report   # plain-words summary per publisher

Sean 2026-12-12: *"start by collecting all that I have hand labeled and putting it in."* This file GATHERS; it never
rewrites one of his files. Every row is a PLACE (edition, pdf page, and either a page-pixel rect or the cut's
(system, staff, measure) index the cell was labelled through) -- never a box id -- and says:

  kinds_complete   the kinds of mark he SWEPT in that cell (every one of that kind there is boxed), from the passes
                   recorded on the cell (`completeness.families_covered`, conservative: a pass over hollow heads alone
                   completes no kind, since the black heads beside them were not swept). ``["*"]`` = every bit of ink.
                   A cell is truth for a kind ONLY where this lists it; a box of another kind there is a label, not truth.
  kinds_labelled   the kinds that carry at least one of his boxes in the cell (partial unless also complete)
  judged_by        who acted on it, read from the source's own metadata (``unrecorded`` is never guessed as Sean)

Four sources, each kept apart because each means something different:
  1. ``page``   -- data/hand-truth/pages/<edition>/<page>.json: page-pixel cells and boxes (the labelling tool)
  2. ``cell``   -- data/user-labeled/v*/: detector-training cells (often ONE kind per pass), with the passes from
                   the verdict files under benchmarks/ (``inventory._pass_union``)
  3. ``mark``   -- benchmarks/acceptance/judged-tiles.json: one mark Sean answered (a value, rest / not a note, arc);
                   a SAMPLE, never a whole cell
  4. ``bar``    -- data/hand-truth/bars/<edition>/<page>.json: bar CONTENT he gave or confirmed on side-by-side tiles
                   (2.448 step 2; ``bar_truth.py``)

A DERIVED file: no timestamp, byte-identical on two runs of one tree (``--check`` can fail).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

from tools.omr.hand_truth import completeness, inventory
from tools.omr.hand_truth.store import REPO

OUT_PATH = REPO / "data" / "hand-truth" / "TRUTH-STORE.json"
PAGES_DIR = REPO / "data" / "hand-truth" / "pages"
BARS_DIR = REPO / "data" / "hand-truth" / "bars"
JUDGED = REPO / "benchmarks" / "acceptance" / "judged-tiles.json"
SCHEMA = "reengrave-truth-store/1"

#: acceptance doc name (judged-tiles `doc`) -> edition
DOC_EDITION = {"litolff": "imslp984073", "brahms": "imslp317803"}


def publisher_of(pdf: str) -> str:
    """The publisher field of a library file name (`composer--work--publisher-...--imslpNNN.pdf`)."""
    parts = Path(pdf).name.split("--")
    if len(parts) >= 4:
        p = parts[2]
        for key, name in (("litolff", "Litolff"), ("breitkopf", "Breitkopf"), ("peters", "Peters"),
                          ("eulenburg", "Eulenburg"), ("simrock", "Simrock"), ("durand", "Durand"),
                          ("jurgenson", "Jurgenson"), ("novello", "Novello"), ("universal", "Universal"),
                          ("schott", "Schott"), ("kalmus", "Kalmus"), ("belaieff", "Belaieff"),
                          ("henle", "Henle"), ("dover", "Dover")):
            if key in p:
                return name
        return p
    return "unknown"


def _editions() -> Dict[str, str]:
    """edition -> publisher: the library's own file names first (machine-local), then every committed cell manifest's
    pdf path."""
    out: Dict[str, str] = {}
    try:
        from tools.library.score_library import library_root
        for pdf in sorted(Path(library_root()).glob("editions/**/*.pdf")):
            out.setdefault(inventory.edition_key(pdf.name), publisher_of(pdf.name))
    except Exception:       # no library on this machine: the manifests alone
        pass
    for f in sorted((REPO / "benchmarks").glob("**/*cells*.json")):
        for r in inventory._manifest_rows(inventory._json(f)):
            if r.get("pdf"):
                out.setdefault(inventory.edition_key(r["pdf"]), publisher_of(r["pdf"]))
    out.setdefault("imslp317803", "Breitkopf")
    out.setdefault("imslp984073", "Litolff")
    return out


#: passes newer than completeness.LEGACY_PASS_FAMILIES that sweep a SUBSET of a family: named as that subset, so a
#: scorer can use them for that subset only (hollow heads swept; the black heads beside them were not)
SUBSET_PASSES = {"hollow noteheads (every one)": "hollow_notehead", "hollow noteheads": "hollow_notehead"}


def _kinds(passes: Iterable[str]) -> List[str]:
    passes = list(passes)
    cov = completeness.families_covered([p for p in passes if p not in SUBSET_PASSES])
    if cov is None:
        return ["*"]
    return sorted(set(cov) | {SUBSET_PASSES[p] for p in passes if p in SUBSET_PASSES})


# ───────────────────────────── 1. page files ─────────────────────────────

def page_rows() -> List[dict]:
    rows = []
    for f in sorted(PAGES_DIR.glob("*/*.json")):
        if not re.fullmatch(r"\d+", f.stem):
            continue
        d = json.loads(f.read_text())
        by_cell: Dict[str, Counter] = defaultdict(Counter)
        who: Dict[str, set] = defaultdict(set)
        for b in d.get("boxes", []):
            by_cell[b.get("cell_id")][completeness.family_of(b["cls"])] += 1
            who[b.get("cell_id")].add(b.get("labeler") or "unrecorded")
        for c in d.get("cells", []):
            rows.append({
                "source": "page", "file": str(f.relative_to(REPO)), "edition": d["edition"],
                "pdf_page_index": d["pdf_page_index"], "cell": c["id"], "cell_kind": c.get("kind"),
                "place": {"system": c.get("system"), "staff": c.get("staff"), "measure": c.get("measure"),
                          "rect_page_px": c.get("rect"), "dpi": d.get("dpi")},
                "kinds_complete": _kinds(c.get("inspected") or []) if c.get("inspected") else [],
                "kinds_labelled": sorted(by_cell.get(c["id"], {})),
                "boxes": sum(by_cell.get(c["id"], Counter()).values()),
                "judged_by": sorted(who.get(c["id"], set())) or ["none"],
            })
    return rows


# ───────────────────────────── 2. detector-training cells ─────────────────────────────

def _manifest_places() -> Dict[str, dict]:
    out: Dict[str, dict] = {}
    for f in sorted((REPO / "benchmarks").glob("**/*cells*.json")):
        for r in inventory._manifest_rows(inventory._json(f)):
            if r["cell_id"] not in out and r.get("pdf") and r.get("page") is not None:
                out[r["cell_id"]] = {"system": r.get("system_index"), "staff": r.get("staff_index"),
                                     "measure": r.get("measure_index"), "pdf": Path(r["pdf"]).name,
                                     "manifest": str(f.relative_to(REPO))}
    return out


def cell_rows(editions: Dict[str, str]) -> List[dict]:
    from tools.omr.hand_truth.completeness import family_of
    vdirs = sorted((d for d in inventory.LABELED.glob("v*-*") if d.is_dir()), key=lambda d: inventory._vkey(d.name))
    pages_of = inventory.cell_pages()
    places = _manifest_places()
    ids = {p.stem for d in vdirs for p in (d / "labels").glob("*.txt")}
    passes = inventory._pass_union(ids)
    agg: Dict[str, dict] = {}
    for d in vdirs:
        meta = inventory._json(d / "metadata.json") or {}
        tier, _ = inventory.TIERS.get(d.name, ("undeclared", ""))
        classes = {pc["cell_id"]: pc.get("classes_written") or [] for pc in meta.get("per_cell", [])}
        for p in sorted((d / "labels").glob("*.txt")):
            cid = p.stem
            a = agg.setdefault(cid, {"versions": [], "tiers": set(), "who": set(), "kinds": set(), "boxes": 0})
            a["versions"].append(d.name)
            a["tiers"].add(tier)
            a["who"].add(meta.get("labeler") or "unrecorded")
            a["kinds"] |= {family_of(c) for c in classes.get(cid, [])}
            a["boxes"] = max(a["boxes"], len(inventory._label_lines(p)))
    rows = []
    for cid in sorted(agg):
        a = agg[cid]
        ed, pg = pages_of.get(cid, (None, None))
        pl = places.get(cid, {})
        rows.append({
            "source": "cell", "cell": cid, "edition": ed, "pdf_page_index": pg,
            "publisher": editions.get(ed) if ed else None,
            "place": {"system": pl.get("system"), "staff": pl.get("staff"), "measure": pl.get("measure"),
                      "rect_page_px": None, "basis": "the old cut's (system, staff, measure) index; no page rect was "
                                                    "recorded -- align by rect before scoring (hand_truth.align)"},
            "versions": a["versions"], "tiers": sorted(a["tiers"]),
            "passes": sorted(passes.get(cid, ())),
            "kinds_complete": _kinds(passes[cid]) if passes.get(cid) else [],
            "kinds_labelled": sorted(a["kinds"]),
            "boxes": a["boxes"],
            "judged_by": sorted(a["who"]),
        })
    return rows


# ───────────────────────────── 3. single marks ─────────────────────────────

def mark_rows() -> List[dict]:
    if not JUDGED.exists():
        return []
    rows = []
    for t in json.loads(JUDGED.read_text()).get("tiles", []):
        if t.get("control"):
            continue
        m = re.match(r"glyph/(\d+)/(\d+)/(\d+)/(\d+)/\d+$", t.get("subject") or "")
        rows.append({
            "source": "mark", "item": t.get("item"), "tile": t.get("tile"), "date": t.get("date"),
            "edition": DOC_EDITION.get(t.get("doc") or ""), "doc": t.get("doc"),
            "pdf_page_index": int(m.group(1)) if m else None,
            "place": {"system": int(m.group(2)) if m else None, "staff": int(m.group(3)) if m else None,
                      "cell": int(m.group(4)) if m else None, "box_page_px": t.get("page_box"), "dpi": 600},
            "answer": t.get("answer"), "answer_kind": t.get("answer_kind"), "value": t.get("value"),
            "judged_by": ["sean"],
        })
    return rows


# ───────────────────────────── 4. bar content ─────────────────────────────

def bar_rows() -> List[dict]:
    rows = []
    for f in sorted(BARS_DIR.glob("*/*.json")):
        d = json.loads(f.read_text())
        for b in d.get("bars", []):
            rows.append({"source": "bar", "file": str(f.relative_to(REPO)), "edition": d["edition"],
                         "pdf_page_index": d["pdf_page_index"], "place": b["place"],
                         "kinds_complete": b.get("kinds_complete", []), "judged_by": ["sean"],
                         "answer_ref": b.get("answer_ref")})
    return rows


# ───────────────────────────── the store ─────────────────────────────

def build() -> dict:
    eds = _editions()
    pages = page_rows()
    for r in pages:
        r["publisher"] = eds.get(r["edition"])
    cells = cell_rows(eds)
    marks = mark_rows()
    for r in marks:
        r["publisher"] = eds.get(r["edition"]) if r["edition"] else None
    bars = bar_rows()
    for r in bars:
        r["publisher"] = eds.get(r["edition"])
    return {"_what": "GENERATED by `python3 -m tools.omr.hand_truth.truth_store` -- never edit by hand (ROADMAP 2.448). "
                     "Every place Sean judged, keyed by place; a cell is truth for a kind only where kinds_complete names it.",
            "schema": SCHEMA, "summary": summary(pages, cells, marks, bars),
            "page": pages, "cell": cells, "mark": marks, "bar": bars}


def summary(pages, cells, marks, bars) -> dict:
    out: Dict[str, dict] = defaultdict(lambda: {"bars_every_mark": 0, "bars_some_kinds": Counter(),
                                                "bars_labelled_not_swept": 0, "marks_judged": 0,
                                                "bars_content_judged": 0, "pages": set()})
    seen = set()
    for r in pages + cells:
        pub = r.get("publisher") or "unknown"
        if r["source"] == "page" and r.get("cell_kind") != "measure":
            continue
        key = (r["edition"], r["pdf_page_index"], r["place"].get("system"), r["place"].get("staff"),
               r["place"].get("measure"), r["source"])
        if key in seen:
            continue
        seen.add(key)
        s = out[pub]
        s["pages"].add("%s:%s" % (r["edition"], r["pdf_page_index"]))
        if r["kinds_complete"] == ["*"]:
            s["bars_every_mark"] += 1
        elif r["kinds_complete"]:
            for k in r["kinds_complete"]:
                s["bars_some_kinds"][k] += 1
        elif r.get("boxes"):
            s["bars_labelled_not_swept"] += 1
    for r in marks:
        out[r.get("publisher") or "unknown (no doc named)"]["marks_judged"] += 1
    for r in bars:
        out[r.get("publisher") or "unknown"]["bars_content_judged"] += 1
    return {k: {"bars_every_mark": v["bars_every_mark"], "bars_some_kinds": dict(sorted(v["bars_some_kinds"].items())),
                "bars_labelled_not_swept": v["bars_labelled_not_swept"], "marks_judged": v["marks_judged"],
                "bars_content_judged": v["bars_content_judged"], "pages": len(v["pages"])}
            for k, v in sorted(out.items())}


def render(d: dict) -> str:
    return json.dumps(d, indent=1, sort_keys=True, default=sorted) + "\n"


def report(d: dict) -> str:
    lines = []
    for pub, s in d["summary"].items():
        lines.append("%s: %d staff-bars with every mark judged; %d with some kinds swept %s; %d labelled for training "
                     "but not swept; %d single marks answered; %d bars' content judged (%d pages)"
                     % (pub, s["bars_every_mark"], max(s["bars_some_kinds"].values() or [0]), s["bars_some_kinds"],
                        s["bars_labelled_not_swept"], s["marks_judged"], s["bars_content_judged"], s["pages"]))
    return "\n".join(lines)


def main(argv: Optional[Iterable[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args(list(argv) if argv is not None else None)
    d = build()
    text = render(d)
    if a.check:
        if not OUT_PATH.exists() or OUT_PATH.read_text() != text:
            print("TRUTH-STORE.json is stale: run python3 -m tools.omr.hand_truth.truth_store", file=sys.stderr)
            return 1
        print("TRUTH-STORE.json up to date")
        return 0
    if a.report:
        print(report(d))
        return 0
    OUT_PATH.write_text(text)
    print(report(d))
    return 0


if __name__ == "__main__":
    sys.exit(main())
