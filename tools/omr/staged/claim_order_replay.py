"""ROADMAP 2.378 stage 4b -- THE ONE-MINUTE PAGE REPLAY: re-read ONLY the page-wide header pass of ONE saved page, then hand the result to the bench.

    python3 -m tools.omr.staged.claim_order replay PLATE PAGE [--env NAME=VALUE ...] [--slices DIR] [--out DIR] [--cap N]

    python3 -m tools.omr.staged.claim_order replay brahms 8                              # the control: nothing changed, the re-read must equal the slice
    python3 -m tools.omr.staged.claim_order replay brahms 3 --env OMR_BARLINE_INK_FIRST=1  # a lane's OFF flag, read again under it

Sean (2026-12-01): "I do want to make sure that we don't reread the page entirely every time we look for a different symbol." The stage-3 bench
(`claim_order_bench`) replays ADJUDICATE -> EXPORT from saved GATHER rows, so it cannot show what a reader would READ under a change. This does the
GATHER side for the page-wide header pass alone, in a minute, and gives the bench the rows.

PATH: STAGED GATHER (the barline claim and the header readers) then the bench's ADJUDICATE -> EXPORT. TEST TOOLING ONLY: it files no row of the product,
decides nothing, changes no default (`reach.NOT_A_STAGE`).

WHAT IT DOES. ONE fresh process per arm (`claim_order_bench._replay`, with `BENCH_REREAD=1`):
  1 loads the saved slice (`library/_shared-records/lane-2.369-r3-slices/<plate>/p<N>`) and the page raster and cells from the master cell map
    (`cell_map.load_prepared`, never a re-cut): no detector, no OCR, no page map;
  2 rebuilds the page's `detections` from the slice's `glyph_box` rows (`detections_from_rows`) and the cell stroke maps (`gather_stroke_map`, no page link);
  3 calls the SAME functions `gather.gather()` calls, in `claim_order.CLAIM_ORDER`'s order (`REREAD`: the clef seed, then each claimant whose reader is in
    that list), never a second copy of their logic, into the slice's other rows;
  4 REPLACES the rows those readers filed (the (reader, quantity) pairs the pass produced) with the fresh ones, and tells which old rows the fresh ones
    equal (`<stem>.reread.json`: per pair, old and new counts, equal or not, the first differing row);
  5 goes on exactly as the bench's `_replay` does: ADJUDICATE -> EXPORT, the written file, the settle dump, Sean's judged marks, the claim tiles.
The report is the bench's own (`claim_order_bench.render`): written-file changes by place, judged marks, claim tiles, strokes that changed owner, seconds.

ARMS. `saved` = the plain bench replay (the slice as saved); `reread` = the header pass re-read with NO change -- THE CONTROL: its rows must equal the
slice's for those readers, and its exported file must equal the `saved` file byte for byte; `env` (only with `--env`) = the same re-read under the flags
given, set for that arm's process (the whole child: GATHER re-read and ADJUDICATE), compared with `saved`.

WHICH SLICES, AND WHEN IT CANNOT TELL (2.378 stage 6h). The slice directory comes from ONE named place (`pick_slices`): `--slices DIR` (a root holding `<plate>/p<N>`), else
`NEW_SLICES` (`lane-2.378-slices-20261203`, saved from the tree of that day) where it holds the page, else `OLD_SLICES` (`lane-2.369-r3-slices`, saved in late November, before
`page_ink`). The printed header says which set, its date and its commit. A slice saved before a rule's fact existed cannot answer for that rule: the child counts every answer of
the ink-owner gate (`ink_owner.ask`) and a box with no `page_ink` is answered "missing". Any such answer in any arm, or a count that was not written, makes the verdict
"CANNOT TELL" (printed first and last, in the summary files, exit code 3), and a "nothing lost" line below it is NOT an answer (CLAUDE.md rule 8). On Litolff p4 the old slice holds
`page_ink` on 0 of 3,180 boxes, so the 2026-12-02 replay of the word switch said "nothing lost" while a real page read lost a chord head.

WHAT IT CANNOT TEST: anything the detector never boxed; a reader that reads a row the pass does not re-run (the per-cell header readers
`gather_key_signature`, `gather_meter`, `gather_meter_at_bars`, `gather_meter_ocr_at_bars` keep their saved rows); the arc trace's erase (the cell stroke
maps are built from the cells as the master holds them, before the arc erase, the order `gather()` itself does not keep); the clef SEED needs the dossier's
fact sheet (re-run only where the slice holds `clef_seed` rows); a whole movement; a page with no saved slice.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import sys
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

DERIVED_CHECK = True            # ROADMAP 2.378 stage 6j: test tooling (`reach.NOT_A_STAGE`) -- it names `<stem>.gate.json` and detail keys to count them, and consumes none: `wiring`'s DETAIL question must not read it as a reader
#: the ONE named place the replay's slices come from (stage 6h): the set re-saved from today's tree, then the late-November set. A page is read from the first that holds it.
LIB = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records")
NEW_SLICES = LIB / "lane-2.378-slices-20261203"
OLD_SLICES = LIB / "lane-2.369-r3-slices"
#: the env var that tells the bench's child which slice root to read, and the one that asks it to count the ink-owner gate's answers
ENV_SLICES = "BENCH_SLICES"
ENV_GATE_COUNT = "BENCH_GATE_COUNT"
EXIT_CANNOT_TELL = 3
#: the env var that tells the bench's child to re-read the header pass before it adjudicates
ENV_REREAD = "BENCH_REREAD"
#: the names of the flags this arm changed (JSON list): the pass that learns WHICH rows the header pass files runs WITHOUT them, so a flag that turns a reader off
#: still removes that reader's saved rows (otherwise the saved rows of a reader the changed arm no longer runs would stay in the record, and nothing would change)
ENV_FLAGS = "BENCH_REREAD_FLAGS"
#: the GATHER readers of the header pass, by function name, and how each is called (the arguments `gather.gather()` passes). Their ORDER is `CLAIM_ORDER`'s.
REREAD: Tuple[str, ...] = ("gather_barline_claim", "gather_meter_object", "gather_clef_pagewide", "gather_claimed_register",
                           "gather_key_signature_claim", "gather_key_object", "gather_clef_slot_claim",
                           # 2.378 stage 5: the word / bracket claims (one reader, `gather_page_claims`) and the page arc reader, both on the page map the replay builds
                           "gather_page_claims", "gather_page_arcs",
                           # ROADMAP 2.707 (switch OMR_TEXT_MARKS_CLAIM_THEIR_OWN_INK): rows and the page raster only
                           "gather_text_meter_claims", "gather_text_word_echo_claims")
_ID = re.compile(r"\b(?:obs|abs|ver):\d+\b")


def reader_order() -> List[str]:
    """`REREAD` in the order the page-wide pass reads them: the driver's plan (`page_pass.plan`: `CLAIM_ORDER`'s order, `HEADER_ORDER_WITH`'s under `OMR_HEADER_OWN_INK`, or
    the bench's `OMR_CLAIM_ORDER_FILE`). Stage 6a: the order is not decided here any more."""
    from . import page_pass as PP
    got = [s for s in PP.plan() if s in REREAD]
    missing = [r for r in REREAD if r not in got]
    if missing:
        raise RuntimeError("the page pass has no step for %s" % missing)
    return got


def _key(row: Dict[str, Any]) -> Tuple[str, str, str]:
    """The kind of row a reader filed: its reader, its quantity and, for a claim, the owner it claims for (one reader name files several owners' rows)."""
    return (str(row.get("reader")), str(row.get("quantity")), str((row.get("detail") or {}).get("owner", "")))


def _diff(a: Any, b: Any, path: str = "") -> List[Tuple[str, Any, Any]]:
    """The paths where two row bodies differ (ids set aside), the first few."""
    if isinstance(a, dict) and isinstance(b, dict):
        out: List[Tuple[str, Any, Any]] = []
        for k in sorted(set(a) | set(b), key=str):
            out += _diff(a.get(k), b.get(k), "%s/%s" % (path, k))
            if len(out) >= 4:
                break
        return out
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += _diff(x, y, "%s[%d]" % (path, i))
            if len(out) >= 4:
                break
        return out
    return [] if _ID.sub("#", json.dumps(a, default=str, sort_keys=True)) == _ID.sub("#", json.dumps(b, default=str, sort_keys=True)) else [(path, a, b)]


def _norm(row: Dict[str, Any]) -> str:
    """A row without its id and without the ids it names (`obs:12` -> `obs:#`): two gathers number rows differently, the content is what is compared."""
    d = {k: row.get(k) for k in ("subject", "quantity", "value", "reader", "frame", "score", "detail", "reason", "note")}
    return _ID.sub("obs:#", json.dumps(d, sort_keys=True, default=str))


def detections_from_rows(rec: Dict[str, List[dict]], cells: Sequence[Any], local: Dict[int, Tuple[int, int]]) -> Dict[str, List[Any]]:
    """`gather_detections`' result, rebuilt from the slice's `glyph_box` / `glyph_conf` rows: per cell key, the boxes in glyph-index order. A cell the saved gather
    abstained on (no detections) is absent, as there. Raises on a gap in a cell's glyph indices (a list that is not the one `gather` held)."""
    from tools.omr.template_matcher import SymbolDetection
    from . import record as R
    box: Dict[str, Dict[int, dict]] = {}
    for o in rec["observations"]:
        if o.get("quantity") != "glyph_box":
            continue
        s = R.Subject.from_key(o["subject"])
        box.setdefault(s.at(R.Kind.CELL).to_key(), {})[int(s.glyph)] = o
    by_key = {}
    for c in cells:
        k = local.get(c.staff_index)
        if k is not None:
            by_key[R.cell(c.page_index, k[0], k[1], c.measure_index).to_key()] = c
    out: Dict[str, List[Any]] = {}
    for ck, gl in box.items():
        c = by_key.get(ck)
        if c is None:
            raise RuntimeError("a glyph_box row names cell %s that the master cell map does not hold" % ck)
        if sorted(gl) != list(range(len(gl))):
            raise RuntimeError("cell %s: glyph indices are not 0..%d" % (ck, len(gl) - 1))
        dets = []
        for gi in range(len(gl)):
            o = gl[gi]
            name, x, y, w, h = o["value"]
            d = o.get("detail") or {}
            rivals = d.get("rivals") or None
            dets.append(SymbolDetection(cell=c, smufl_name=name, category=d.get("category", ""), x_canonical=int(x), y_canonical=int(y),
                                        width_canonical=int(w), height_canonical=int(h), confidence=float(o.get("score") or 0.0)))
        out[ck] = dets
    return out


#: the last pass's ledger and step seconds (`page_pass.PassResult`), for the report; empty with `OMR_GATHER_LEDGER` OFF
LAST: Dict[str, Any] = {}


def run_pass(log: Any, pws: Any, cells: Sequence[Any], local: Dict[int, Tuple[int, int]], detections: Dict[str, List[Any]],
             stroke_cells: Dict[Any, Any], *, dossier: Any = None, sources: Optional[Dict[str, str]] = None, with_seed: bool = False, page_map: Any = None) -> List[str]:
    """The header pass: the page-wide driver (`page_pass.run_page_pass`, the one `gather.gather()` calls under `OMR_GATHER_LEDGER`), restricted to the steps this replay can
    re-run (`REREAD`, and the clef seed where the slice holds its rows). Returns the names called, in order. ROADMAP 2.378 stage 6a: the calls, their arguments and their order
    live in `page_pass`, so a lane that adds a reader to the pass does not edit this function. `page_map`: the page stroke map the word claim and the page arc reader read
    (2.378 stage 5); the one attached to `pws` where not given."""
    from . import header_ink as HI
    from . import page_pass as PP
    ctx = PP.Ctx(log=log, pws=pws, cells=cells, local=local, detections=detections, stroke_cells=stroke_cells, dossier=dossier, sources=sources or {},
                 page_map=page_map if page_map is not None else getattr(pws, HI.ATTR, None))
    # ROADMAP 2.378 stage 6c (flag OMR_BRACKET_OWN_INK, default ON since 2026-12-06): the bracket step stands right after the barline in the plan under the flag (`page_pass.step_reader`) and is not in the plan
    # without it, so naming it here costs nothing OFF
    res = PP.run_page_pass(ctx, only=set(REREAD) | {"gather_bracket_claim"} | ({"gather_clef_seed"} if with_seed else set()), early=True)
    LAST.clear()
    LAST.update(ledger=res.ledger, seconds=res.seconds, note=res.note)
    return res.called


def reread(rec: Dict[str, List[dict]], plate: str, page: int) -> Tuple[Dict[str, List[dict]], Dict[str, Any]]:
    """`rec` with the header pass's rows replaced by a fresh read of the page, and the report of how the fresh rows compare with the saved ones."""
    from . import cell_map as CM
    from . import gather as G
    from . import lane_report as LR
    from .record import Log
    from .review import rerun as RR
    t0 = time.time()
    LR.check_edition(plate, rec.get("observations") or (), "the slice replayed for %s p%d" % (plate, page))      # ROADMAP 2.689: never a pocket slice on the full-size page
    pdf = LR.LIB / LR.PLATES[plate]["pdf"]
    [(pws, cells)] = CM.load_prepared(pdf, [page])
    t1 = time.time()
    local = G._system_local(pws.staves)
    detections = detections_from_rows(rec, cells, local)
    from . import header_ink as HI
    from . import page_pass as PP
    t2 = time.time()
    scratch = Log()
    stroke_cells = G.gather_stroke_map(scratch, cells, local, detections=detections,
                                       page_shape=getattr(getattr(getattr(pws, "page", None), "binary", None), "shape", None), page_map=None)
    del scratch
    # 2.378 stage 5: the page map the word claim and the page arc reader read, built once from the master cells and the slice's boxes (stage 4b: the same strokes the saved gather's map holds)
    from . import barline_columns as BCOL
    from . import page_strokes as PST
    page_map = PST.map_page(pws, cells, local, detections, BCOL.fit_columns(pws) or None)
    HI.attach(pws, page_map)          # ROADMAP 2.378 stage 4c / 6a: the same map the header readers name strokes on and the ledger is filled from (as `gather` hands it: `header_ink.attach(pws, page_map_pre)`)
    t3 = time.time()
    has_seed = any(o.get("quantity") == "clef_seed" for o in rec["observations"] + rec["abstentions"])
    # PASS A (to learn which (reader, quantity) pairs the pass files): the pass over the whole saved log; its new rows name the pairs
    log_a, _ = RR.rebuild_gather(rec)
    before = _row_set(log_a)
    changed = json.loads(os.environ.get(ENV_FLAGS) or "[]")
    held = {k: os.environ.pop(k) for k in list(changed) + [PP.ENV] if k in os.environ}         # (pass A learns the pairs only: no ledger there, 6a)
    try:
        run_pass(log_a, pws, cells, local, detections, stroke_cells, with_seed=has_seed, page_map=page_map)
    finally:
        os.environ.update(held)
    pairs = sorted({_key(r) for r in _rows(log_a) if r["id"] not in before})
    del log_a
    t4 = time.time()
    drop = set(pairs)
    keep = {k: [r for r in rec[k] if _key(r) not in drop] for k in ("observations", "abstentions")}
    old = {k: [r for r in rec[k] if _key(r) in drop] for k in ("observations", "abstentions")}
    # PASS B: the slice without those rows, then the pass again
    log_b, id_map_b = RR.rebuild_gather({"observations": keep["observations"], "abstentions": keep["abstentions"], "verdicts": []})
    run_pass(log_b, pws, cells, local, detections, stroke_cells, with_seed=has_seed, page_map=page_map)
    t5 = time.time()
    fresh_rows = _as_saved(log_b.to_json())
    out, merged = _merge(rec, keep, old, fresh_rows, id_map_b, RR)
    rep = _compare(pairs, old, merged["fresh"])
    rep["rows_kept_verbatim"] = merged["verbatim"]
    rep["rows_new_ids"] = merged["new_ids"]
    rep["seconds"] = dict(load=round(t1 - t0, 1), detections=round(t2 - t1, 1), stroke_maps=round(t3 - t2, 1), pass_a=round(t4 - t3, 1), pass_b=round(t5 - t4, 1),
                          total=round(time.time() - t0, 1))
    rep["called"] = reader_order()
    rep["clef_seed_reread"] = has_seed
    if LAST.get("ledger") is not None:                                    # ROADMAP 2.378 stage 6a: what the page-wide pass held, by claimant, and each step's seconds
        rep["ledger"] = LAST["ledger"].summary()
        rep["ledger_dump"] = LAST["ledger"].dump()
    rep["step_seconds"] = dict(LAST.get("seconds") or {})
    return out, rep


def _as_saved(j: Any) -> Any:
    """A record as a slice holds it: through JSON (an int dict key is the string a saved file has), so fresh and saved rows are spelled alike."""
    return json.loads(json.dumps(j, default=str))


def _merge(rec: Dict[str, List[dict]], keep: Dict[str, List[dict]], old: Dict[str, List[dict]], fresh: Dict[str, List[dict]], id_map_b: Dict[str, str],
           RR: Any) -> Tuple[Dict[str, List[dict]], Dict[str, Any]]:
    """The record the bench adjudicates: the slice's other rows verbatim; of the pass's rows, each one EQUAL to a saved row takes that saved row back as it was
    (its id and everything it names), so a re-read that changes nothing is the saved record row for row, and the settle's owner keys are the same; a row that
    differs or is new is the fresh one, numbered after every saved id, its references re-pointed to the ids the record holds."""
    inv = {v: k for k, v in id_map_b.items()}                       # the rebuilt log's id -> the slice's id, for the rows kept
    rows_b = sorted([(r, "obs") for r in fresh["observations"]] + [(r, "abs") for r in fresh["abstentions"]], key=lambda t: RR._row_no(t[0]["id"]))
    new_rows = [(r, k) for r, k in rows_b if r["id"] not in inv]
    bucket: Dict[str, List[Tuple[dict, str]]] = {}
    for kind, name in (("observations", "obs"), ("abstentions", "abs")):
        for r in old[kind]:
            bucket.setdefault(_norm(r), []).append((r, name))
    top = max([RR._row_no(r["id"]) for k in ("observations", "abstentions") for r in rec[k]] + [0])
    idmap = dict(inv)
    chosen: List[Tuple[dict, str, bool]] = []
    n_fresh = 0
    for r, kind in new_rows:
        hit = bucket.get(_norm(r))
        if hit:
            o, okind = hit.pop(0)
            idmap[r["id"]] = o["id"]
            chosen.append((o, okind, True))
        else:
            top += 1
            idmap[r["id"]] = "%s:%d" % (r["id"].split(":")[0], top)
            chosen.append((r, kind, False))
            n_fresh += 1
    obs, abst = list(keep["observations"]), list(keep["abstentions"])
    fresh_json: List[dict] = []
    for r, kind, verbatim in chosen:
        if not verbatim:
            r = dict(r)
            where = "row %s (%s)" % (r["id"], r["quantity"])
            r["detail"] = RR.remap_row_ids(dict(r.get("detail") or {}), idmap, where=where)
            r["value"] = RR.remap_row_ids(r.get("value"), idmap, where=where)
            r["basis"] = list(RR.remap_row_ids(tuple(r.get("basis") or ()), idmap, where=where + " basis"))
            r["id"] = idmap[r["id"]]
        (obs if kind == "obs" else abst).append(r)
        fresh_json.append(r)
    return {"observations": obs, "abstentions": abst, "verdicts": []}, {"fresh": fresh_json, "verbatim": len(chosen) - n_fresh, "new_ids": n_fresh}


def _rows(log: Any) -> List[Dict[str, Any]]:
    j = _as_saved(log.to_json())
    return list(j["observations"]) + list(j["abstentions"])


def _row_set(log: Any) -> set:
    return {r["id"] for r in _rows(log)}


def _compare(pairs: Sequence[Tuple[str, str, str]], old: Dict[str, List[dict]], new: List[dict]) -> Dict[str, Any]:
    """Per (reader, quantity): saved rows against fresh rows, by content (ids and the ids they name set aside), order set aside."""
    old_rows = old["observations"] + old["abstentions"]
    per: Dict[str, Any] = {}
    all_equal = True
    for pair in pairs:
        orows = [r for r in old_rows if _key(r) == pair]
        nrows = [r for r in new if _key(r) == pair]
        o = sorted(_norm(r) for r in orows)
        n = sorted(_norm(r) for r in nrows)
        eq = o == n
        all_equal &= eq
        item: Dict[str, Any] = {"old": len(o), "new": len(n), "equal": eq}
        if not eq:
            so, sn = set(o), set(n)
            item["n_only_old"], item["n_only_new"] = len(so - sn), len(sn - so)
            new_by_sub: Dict[str, List[dict]] = {}
            for r in nrows:
                new_by_sub.setdefault(r["subject"], []).append(r)
            item["first_differences"] = []
            for r in orows:
                if _norm(r) in sn or len(item["first_differences"]) >= 3:
                    continue
                for cand in new_by_sub.get(r["subject"], ()):
                    if _norm(cand) not in so:
                        d = _diff({k: r.get(k) for k in ("value", "detail", "score")}, {k: cand.get(k) for k in ("value", "detail", "score")})
                        item["first_differences"].append({"subject": r["subject"], "diff": [[a, str(b)[:120], str(c)[:120]] for a, b, c in d]})
                        break
        per["%s:%s:%s" % pair] = item
    return {"pairs": per, "all_equal": all_equal, "rows_old": len(old_rows), "rows_new": len(new)}


# ── stage 6h: which slices, what they carry, and when the replay cannot tell ───────────────────────────────────────────────────────────

def pick_slices(plate: str, page: int, explicit: Optional[str] = None, new: pathlib.Path = NEW_SLICES, old: pathlib.Path = OLD_SLICES) -> pathlib.Path:
    """The slice ROOT the replay reads `plate` page `page` from: `explicit` (`--slices`), which must hold the page, else `new` where it holds the page, else `old`.
    Raises SystemExit naming every place it looked."""
    looked = [pathlib.Path(explicit)] if explicit else [new, old]
    for root in looked:
        if (root / plate / ("p%d" % page) / "stamp.json").exists():
            return root
    raise SystemExit("no saved slice for %s page %d; looked in: %s" % (plate, page, ", ".join(str(r) for r in looked)))


def slice_facts(root: pathlib.Path, plate: str, page: int) -> Dict[str, Any]:
    """What a slice says about itself and what it carries: its stamp (date, commit, source), and how many `glyph_strokes` rows (one per box) hold `page_ink`
    (the fact the ink-owner gate, 2.373, reads). Reads the stamp and one jsonl, never the library's records whole."""
    d = root / plate / ("p%d" % page)
    st = json.loads((d / "stamp.json").read_text())
    n = k = 0
    with open(d / "observations.jsonl") as fh:
        for line in fh:
            if '"glyph_strokes"' not in line:
                continue
            o = json.loads(line)
            if o.get("quantity") != "glyph_strokes":
                continue
            n += 1
            k += (o.get("detail") or {}).get("page_ink") is not None
    saved = st.get("saved") or time.strftime("%Y%m%d", time.localtime((d / "stamp.json").stat().st_mtime))
    which = "NEW" if root.resolve() == NEW_SLICES.resolve() else ("OLD" if root.resolve() == OLD_SLICES.resolve() else "NAMED")
    return dict(dir=str(d), root=str(root), set=which, saved=saved, saved_from_stamp="saved" in st, commit=st.get("commit"), source=st.get("source"),
                glyph_strokes=n, with_page_ink=k)


def header_line(f: Dict[str, Any]) -> str:
    """The one line the replay prints first: which slice set, its date, its commit, and what it carries."""
    return ("SLICES: %s set %s -- saved %s%s, commit %s; page_ink on %d of %d boxes%s"
            % (f["set"], f["root"], f["saved"], "" if f["saved_from_stamp"] else " (the stamp file's date: this set records none)", f.get("commit") or "not recorded",
               f["with_page_ink"], f["glyph_strokes"], "" if f["with_page_ink"] else "  <-- NONE: the ink-owner gate cannot see this page"))


class GateCount:
    """The ink-owner gate's answers in one process (`install_gate_counter`)."""

    def __init__(self) -> None:
        self.asks = 0
        self.missing = 0
        self.not_asked = 0                  # `ask` returned None: the gate's switch is off, or no box
        self.by_family: Dict[str, int] = {}

    def counts(self) -> Dict[str, Any]:
        return dict(asks=self.asks, missing=self.missing, answered=self.asks - self.missing - self.not_asked, not_asked=self.not_asked, missing_by_family=dict(self.by_family))


def install_gate_counter() -> GateCount:
    """Wrap `ink_owner.ask` (every caller reaches it as `ink_owner.ask`, by module) so the child can count its answers; the answer itself passes through untouched.
    Test tooling: it decides nothing and changes no row."""
    from . import ink_owner as IO
    c = GateCount()
    orig = IO.ask

    def counted(*a: Any, **k: Any) -> Any:
        got = orig(*a, **k)
        c.asks += 1
        if got is None:
            c.not_asked += 1
        elif got.get("missing"):
            c.missing += 1
            fam = str(a[2] if len(a) > 2 else k.get("family", "head"))
            c.by_family[fam] = c.by_family.get(fam, 0) + 1
        return got

    IO.ask = counted
    return c


def verdict(facts: Dict[str, Any], gates: Dict[str, Optional[Dict[str, Any]]]) -> Dict[str, Any]:
    """CAN THE REPLAY TELL? `gates`: per arm, the child's gate count (None where the child wrote none). It cannot tell where any arm's gate answered "missing" for a box
    (no `page_ink`), or where an arm wrote no count (rule 8: a count that is not there is not "none missing"). Pure."""
    why: List[str] = []
    for arm, g in sorted(gates.items()):
        if g is None:
            why.append("arm %s: no gate count was written, so what the ink-owner gate could not see is unknown" % arm)
        elif g.get("missing"):
            fam = ", ".join("%s %d" % kv for kv in sorted((g.get("missing_by_family") or {}).items()))
            why.append("arm %s: the ink-owner gate answered \"missing\" (no page_ink) on %d of %d asks (%s)" % (arm, g["missing"], g["asks"], fam or "family not named"))
    if facts["glyph_strokes"] and not facts["with_page_ink"]:
        why.append("the slice holds page_ink on 0 of %d boxes: it was saved before the ink checks" % facts["glyph_strokes"])
    return dict(cannot_tell=bool(why), why=why, gates=gates)


def verdict_lines(v: Dict[str, Any]) -> List[str]:
    if not v["cannot_tell"]:
        asks = [g["asks"] for g in v["gates"].values() if g]
        return ["VERDICT: the ink-owner gate could see every box it was asked about (asks per arm: %s); the comparison below can tell." % ", ".join(str(a) for a in asks)]
    return ["VERDICT: CANNOT TELL -- this slice does not carry a fact a rule under test needs. Any 'nothing changed' / 'nothing lost' below is NOT an answer; re-save the page "
            "(benchmarks/claim-order-2026-12/stage6h_resave.py) or name a newer set with --slices."] + ["  " + w for w in v["why"]]


# ── ROADMAP 2.632: the page-wide pass re-run FROM ONE STEP TO ITS END on a lane's own saved gathered record ──────────────────────────────
#
#     python3 -m tools.omr.staged.claim_order_replay --record X.gathered.json --from gather_page_tremolo --out OUT.gathered.json [--page N]
#                                                    [--changed-switch OMR_X ...] [--force]
#     python3 -m tools.omr.staged.claim_order_replay --list-steps
#
# THE CAUSE it answers: a first-stage (GATHER) change was proven by a fresh page read, 5 to 30 minutes a page, because nothing could re-run
# the readers after the change on the inputs the read already had. Each reader on the page-wide pass reads the ink claimed before it, so the
# safe rule is "the changed step and EVERY step after it" -- this does exactly that, from a lane's own `--through gather --out` record.
#
# WHAT IT DOES, per page (all pages of the record, or `--page N`):
#   1 REFUSES (says why) unless the record's code, settings and inputs are the ones this run would use for everything BEFORE the step:
#     `code_check` (every top-level definition under tools/omr that differs between the record's commit and this tree must be unreachable
#     from the code that runs before the step -- `CodeGraph`, derived from the source; a changed module-level statement, a changed non-python
#     file or a dirty record refuses), `env_check` (every OMR_* setting equal to the record's but the ones named `--changed-switch`), the
#     page read again from the PDF / cell map at the record's dpi must give the record's staff geometry and page strokes (`rebuild_inputs`).
#   2 REBUILDS what the record does not hold, by calling the SAME functions `gather.gather()` calls, in its order (`rebuild_inputs`; the
#     call lines are pinned to `gather()`'s source by `gather_shape`): the page and its cells (cell map, else `prepare_pages`), the barline
#     ink, the barline columns, the boxes WITH the facts the detector pass kept on them in memory (`detections_from_record`: one-ink rivals,
#     the absorbed box's winner, the tall box read for its heads, the found hollow head), the page stroke map, the bracket's "filed" mark,
#     the cell stroke maps, the page head read, the header ink map, the accidental family. Each rebuilt input that files rows is filed on a
#     scratch log and its rows compared with the record's (`checks` in the report): a rebuilt input that differs is named, never used.
#   3 FINDS the page's page-wide rows in the record (`page_region`): from the row after the last row of the finds that open the pass (the
#     clef seed, the key signature, the meter readers: they read no claim) to the last row of the page's loop; the quantities each of those
#     readers files are read off their source (`filed_quantities`).
#   4 RE-RUNS, on a log holding the record's rows before that region (ids kept), every page-wide step from the first claim step to the end
#     (`page_pass.run_page_pass`, the driver `gather()` calls), then the two readers `gather()` calls after the pass (half-note heads along
#     the stem; family positions). Steps BEFORE `--from` must give back the record's rows exactly (they are kept; a step that does not
#     reproduce refuses the run); steps from `--from` on are FILED AFRESH. The two steps that read an outside source (the margin labels and
#     the direction words: OCR, the roster) are never re-run: their saved rows are filed again in their place (they read no claim).
#   5 FILES the rest of the record after it (later pages, the rows `gather()` files after its page loop), ids re-pointed, and writes a
#     gathered record in the same format (`record_io.dump_to_file`), stamped `provenance.replay` (what was re-run, what was refiled, the
#     checks, `proof: true|false`). A lane goes on with the usual adjudicate + export helper.
#
# NOT COVERED (refused, or said in the stamp): a change to a reader BEFORE the pass (the detector, the rescues, the far-head reader, the cv
# lines -- most of a page's time: needs a fresh read); a change to the boxes; the finds that open the pass (`--from` names a claim step or
# later); a pass reader that files a row off its page; cross-page channels (a later page's pre-pass reader that reads an earlier page's
# page-wide rows is not re-run; the far-head size pool and the page sizes are pre-pass and kept).

#: the readers `gather()` calls AFTER the page-wide pass, inside its page loop, in order (pinned to `gather()`'s source by `gather_shape`)
POST_PASS: Tuple[str, ...] = ("gather_dynamic_letters_ink", "gather_half_note_heads_along_stem", "gather_signs_before_notes", "gather_far_chord_stem_walk", "gather_same_print",
                             "gather_note_stems", "gather_letter_mold_page", "gather_family_positions")
#: calls among a post-pass reader's ARGUMENTS that are no reader (ROADMAP 2.710, landing run 16: the page's grey raster handed to the mold look;
#: ROADMAP 2.722, landing run 23: `append` keeps the page's sure-word look for the word fills after the last page)
POST_PASS_ARGUMENTS: Tuple[str, ...] = ("_lm_gray", "append")
#: the module each post-pass reader lives in, where it is not gather.py or positions.py (ROADMAP 2.644: the dynamic's own-ink letters;
#: ROADMAP 2.653: the sign before a note, read from the page's ink)
POST_PASS_MODULES: Dict[str, str] = {"gather_dynamic_letters_ink": "tools.omr.staged.dynamic_letters_ink",
                                     "gather_signs_before_notes": "tools.omr.staged.sign_before_note_ink",
                                     "gather_far_chord_stem_walk": "tools.omr.staged.far_chord_stem_walk",   # ROADMAP 2.685 (landing run 11)
                                     "gather_same_print": "tools.omr.staged.same_print",                     # ROADMAP 2.752 (built OFF)
                                     "gather_note_stems": "tools.omr.staged.note_stems"}                     # ROADMAP 2.687 (built OFF)
#: the rebuilt inputs' calls, in `gather()`'s order (pinned by `gather_shape`: each must stand in `gather()`'s page loop before the pass, in this order)
REBUILD_CALLS: Tuple[str, ...] = ("gather_geometry", "attach", "gather_barline_columns", "gather_page_strokes", "gather_bracket_claim", "gather_stroke_map",
                                  "gather_one_heads", "attach", "gather_accidental_family")
#: the `page_pass.Ctx` fields a replay cannot supply from a record: a step whose call reads one is an OUTSIDE-SOURCE step (its saved rows are filed again)
OUTSIDE_FIELDS: Tuple[str, ...] = ("dossier", "sources", "roster", "work_id", "pdf_path", "surya_fallback", "ocr_fallback")
#: detection fields the record does not hold (never rebuilt): a reader of step K onward that reads one refuses the run (`code_check`)
#: (`pitch` is not one: the detector leaves it None, as the rebuilt box does)
UNREBUILT_DETECTION_FIELDS: Tuple[str, ...] = ("natural_score", "detector_role")
#: detail keys that measure the MACHINE (wall-clock time, the run's peak memory, `page_arcs`' census): the one thing two equal reads may differ in
#: (set aside in `compare_records` and said; no reader after GATHER reads one)
TIMING_KEYS: Tuple[str, ...] = ("seconds", "seconds_runs", "peak_rss_gb")
EXIT_REFUSED = 2
_OMR = pathlib.Path(__file__).resolve().parents[1]                  # tools/omr
_REPO = _OMR.parents[1]


class Refused(RuntimeError):
    """The replay will not run (or its output is not a proof): the message says why."""


# ── the steps ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

def _call_fields(step: str) -> List[str]:
    """The `Ctx` fields a step's call line reads (`page_pass.CALLS[step]`, read off its source)."""
    import ast
    import inspect
    from . import page_pass as PP
    try:
        src = inspect.getsource(PP.CALLS[step]).strip()
    except (OSError, TypeError, KeyError):
        return []
    src = src[src.index("lambda"):] if "lambda" in src else src
    for cut in range(len(src), 0, -1):                     # the lambda text up to the end of its expression (a dict entry's line)
        try:
            tree = ast.parse(src[:cut].rstrip().rstrip(","), mode="eval")
            break
        except SyntaxError:
            continue
    else:
        return []
    return sorted({n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "c"})


def pass_steps() -> List[str]:
    """The page-wide steps `gather()` makes through the driver, in order (`page_pass.plan()` less the `EARLY` steps `gather()` calls on their own lines)."""
    from . import page_pass as PP
    return [s for s in PP.plan() if s not in PP.EARLY]


def opening_finds() -> List[str]:
    """The finds that open the pass (`page_pass.FIND_PLACE` "first"): they read the raster and the boxes and no claim; the replay keeps their rows."""
    from . import page_pass as PP
    return [s for s in pass_steps() if PP.FIND_PLACE.get(s) == "first"]


def outside_source_steps() -> List[str]:
    """The pass steps whose call reads an input a record cannot supply (`OUTSIDE_FIELDS`): their saved rows are filed again, never re-run."""
    return [s for s in pass_steps() if set(_call_fields(s)) & set(OUTSIDE_FIELDS)]


def from_steps() -> List[str]:
    """The steps `--from` may name: every pass step after the opening finds that is not an outside-source step, then the post-pass readers."""
    first, outside = set(opening_finds()), set(outside_source_steps())
    return [s for s in pass_steps() if s not in first and s not in outside] + list(POST_PASS)


def list_steps() -> str:
    """`--list-steps`: the page-wide steps in order, with what each reads and files, from the declared registries (`page_pass.CALLS` / `FIND_PLACE` /
    `NEEDS_FIND` / `EARLY`, `claim_order.CLAIM_ORDER`)."""
    from . import claim_order as CO
    from . import page_pass as PP
    by_step: Dict[str, List[Any]] = {}
    for c in CO.CLAIM_ORDER:
        by_step.setdefault(PP.step_reader(c), []).append(c)
    first, outside = set(opening_finds()), set(outside_source_steps())
    out = ["THE PAGE-WIDE PASS, in the order a gather runs it (page_pass.plan(); EARLY steps are called by gather() on their own lines, before the pass).",
           "  --from may name a step marked [from]. kept = the replay keeps its saved rows; refiled = an outside source, its saved rows are filed again.", ""]
    for i, s in enumerate(PP.plan()):
        tag = "EARLY (pre-pass, kept)" if s in PP.EARLY else ("opening find (kept)" if s in first else ("outside source (refiled)" if s in outside else "[from]"))
        kind = "find" if s in PP.FIND_PLACE else "claim"
        cl = by_step.get(s, [])
        owners = sorted({o for c in cl for o in c.owners})
        asks = sorted({a for c in cl for a in c.asks})
        needs = sorted(set(PP.NEEDS_FIND.get(s, ())) | {n for c in cl for n in c.needs})
        out.append("%2d %-28s %-6s %s" % (i, s, kind, tag))
        out.append("     reads: %s%s%s" % (", ".join(_call_fields(s)) or "-", ("; asks the claims of " + ", ".join(asks)) if asks else "",
                                           ("; needs " + ", ".join(needs)) if needs else ""))
        if cl or kind == "claim":
            out.append("     files: claims for %s (claimants %s)" % (", ".join(owners) or "-", ", ".join(c.name for c in cl) or "-"))
        else:
            out.append("     files: its own rows (claims nothing)")
    for s in POST_PASS:
        out.append("   %-28s after the pass [from]" % s)
        out.append("     reads: the page's ink and its letter, staff-line and word rows (dynamic letters' ink), the page stroke map and every claim "
                   "(half-note heads), the page's raw ink, its boxes and its claims (signs before notes), the page's raw ink and its staff lines "
                   "(the far-chord stem walk), the page's raw ink, its heads, strokes and claims (the stems read once from their ink, 2.687), the page's grey "
                   "raster and its claims (letter molds' look, files nothing), every row before it (family positions); "
                   "files its own rows")
    return "\n".join(out)


# ── gather()'s shape: the call lines this replay mirrors ───────────────────────────────────────────────────────────────────────────────

def _gather_ast() -> Any:
    import ast
    from . import gather as G
    tree = ast.parse(pathlib.Path(G.__file__).read_text())
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name == "gather":
            return n
    raise Refused("gather.py has no function gather()")


def _is_pass_stmt(st: Any) -> bool:
    """`if _page_pass.ledger_enabled(): ... run_page_pass(...)` -- the statement in gather()'s page loop that makes the page-wide pass."""
    import ast
    return isinstance(st, ast.If) and any(isinstance(n, ast.Attribute) and n.attr == "run_page_pass" for n in ast.walk(st))


def _calls_in(stmts: Sequence[Any]) -> List[str]:
    import ast
    out: List[Tuple[int, int, str]] = []
    for st in stmts:
        for n in ast.walk(st):
            if isinstance(n, ast.Call):
                f = n.func
                name = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else None)
                if name:
                    out.append((n.lineno, n.col_offset, name))
    return [x[2] for x in sorted(out)]


def gather_shape() -> Dict[str, Any]:
    """`gather()`'s page loop as this replay needs it, read off its source: the statements before the pass, the pass statement, the calls after it.
    REFUSES where the loop is not the shape the replay mirrors (a reader added after the pass, a rebuilt input moved or gone)."""
    import ast
    fn = _gather_ast()
    loop = next((n for n in fn.body if isinstance(n, ast.For)), None)
    if loop is None:
        raise Refused("gather() has no page loop")
    idx = [i for i, st in enumerate(loop.body) if _is_pass_stmt(st)]
    if len(idx) != 1:
        raise Refused("gather()'s page loop has %d page-wide pass statements (run_page_pass), not one" % len(idx))
    pre, post = loop.body[:idx[0]], loop.body[idx[0] + 1:]
    import builtins
    # a builtin in a call's arguments (`int(...)`, `getattr(...)`, 2.685's staff rows) is no reader
    after = [c for c in _calls_in(post) if c not in ("enabled",) + POST_PASS_ARGUMENTS and not hasattr(builtins, c)]
    if after != list(POST_PASS):
        raise Refused("gather() calls %s after the page-wide pass; this replay re-runs %s -- teach it the new reader (POST_PASS) before using it" % (after, list(POST_PASS)))
    pre_calls = _calls_in(pre)
    pos, missing = 0, []
    for want in REBUILD_CALLS:
        try:
            pos = pre_calls.index(want, pos) + 1
        except ValueError:
            missing.append(want)
    if missing:
        raise Refused("gather()'s page loop no longer calls %s before the pass in the order this replay rebuilds its inputs (%s)" % (missing, list(REBUILD_CALLS)))
    return dict(loop=loop, pre=pre, pass_stmt=loop.body[idx[0]], post=post, after_loop=fn.body[fn.body.index(loop) + 1:], fn=fn)


# ── the code check: what differs between the record's commit and this tree, and whether the code before the step reaches it ─────────────

def _git(*args: str) -> str:
    import subprocess
    return subprocess.check_output(["git", *args], cwd=str(_REPO), stderr=subprocess.DEVNULL).decode()


def _strip_doc(node: Any) -> Any:
    """A def / class with its docstring taken out (a changed docstring changes no reading)."""
    import ast
    import copy
    n = copy.deepcopy(node)
    for x in ast.walk(n):
        if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)) and x.body and isinstance(x.body[0], ast.Expr) \
                and isinstance(getattr(x.body[0], "value", None), ast.Constant) and isinstance(x.body[0].value.value, str):
            x.body = x.body[1:] or [ast.Pass()]
    return n


def _top_nodes(tree: Any) -> Dict[str, Any]:
    """A module's top-level definitions by name: defs, classes, assigned names; every other statement (an import aside) under "<module>"."""
    import ast
    out: Dict[str, Any] = {}
    rest: List[Any] = []
    for st in tree.body:
        if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out[st.name] = st
        elif isinstance(st, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            tg = st.targets if isinstance(st, ast.Assign) else [st.target]
            names = [t.id for t in tg if isinstance(t, ast.Name)]
            if names:
                for nm in names:
                    out[nm] = st
            else:
                rest.append(st)
        elif isinstance(st, (ast.Import, ast.ImportFrom)):
            continue
        elif isinstance(st, ast.Expr) and isinstance(getattr(st, "value", None), ast.Constant):
            continue                                         # the module docstring
        else:
            rest.append(st)
    if rest:
        out["<module>"] = ast.Module(body=rest, type_ignores=[])
    return out


def _dump(n: Any) -> str:
    import ast
    return ast.dump(_strip_doc(n), include_attributes=False)


def _modname(path: pathlib.Path) -> str:
    rel = path.resolve().relative_to(_REPO).with_suffix("")
    parts = list(rel.parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


class CodeGraph:
    """Every top-level definition under tools/omr (tests set aside) and the definitions it names: a def's body names a same-module
    definition (`foo`), an imported one (`from .x import foo`), a module attribute (`G.foo`, `importlib`-free), `getattr(G, "foo")`, the
    page driver's `_g("foo")` / `_m("mod", "foo")`; a method call `x.foo(...)` names EVERY class under tools/omr that defines `foo`
    (over-reaching, never under: a wider reach only refuses more). DERIVED from the source each run; nothing is listed by hand."""

    def __init__(self, root: pathlib.Path = _OMR) -> None:
        import ast
        self.mods: Dict[str, Dict[str, Any]] = {}
        self.alias: Dict[str, Dict[str, Tuple[str, Optional[str]]]] = {}
        self.methods: Dict[str, set] = {}
        files = sorted(p for p in root.rglob("*.py") if "tests" not in p.relative_to(root).parts)
        self.files = {_modname(p): p for p in files}
        for mod, p in self.files.items():
            try:
                tree = ast.parse(p.read_text())
            except (SyntaxError, UnicodeDecodeError):
                continue
            self.mods[mod] = _top_nodes(tree)
            self.alias[mod] = self._aliases(mod, tree, p)
            for name, n in self.mods[mod].items():
                if isinstance(n, ast.ClassDef):
                    for m in n.body:
                        if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            self.methods.setdefault(m.name, set()).add((mod, name))
        self._edges: Dict[Tuple[str, str], set] = {}

    def _resolve_from(self, mod: str, p: pathlib.Path, node: Any) -> Optional[str]:
        if node.level:
            pkg = mod.split(".") if p.name == "__init__.py" else mod.split(".")[:-1]
            base = pkg[: len(pkg) - (node.level - 1)] if node.level > 1 else pkg
            return ".".join(base + ([node.module] if node.module else []))
        return node.module

    def _aliases(self, mod: str, tree: Any, p: pathlib.Path) -> Dict[str, Tuple[str, Optional[str]]]:
        """name -> (module, None) for a module alias, (module, symbol) for an imported symbol: every import in the file, at any depth."""
        import ast
        out: Dict[str, Tuple[str, Optional[str]]] = {}
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    if a.asname:
                        out[a.asname] = (a.name, None)
            elif isinstance(n, ast.ImportFrom):
                base = self._resolve_from(mod, p, n)
                if not base:
                    continue
                for a in n.names:
                    full = base + "." + a.name
                    out[a.asname or a.name] = (full, None) if full in self.files else (base, a.name)
        return out

    def edges(self, mod: str, name: str) -> set:
        """The definitions `mod.name`'s body names."""
        key = (mod, name)
        if key in self._edges:
            return self._edges[key]
        node = self.mods.get(mod, {}).get(name)
        out: set = set()
        if node is not None:
            out = self.edges_of(mod, [node])
        self._edges[key] = out
        return out

    def edges_of(self, mod: str, nodes: Sequence[Any]) -> set:
        import ast
        top = self.mods.get(mod, {})
        al = self.alias.get(mod, {})
        out: set = set()

        def sym(m: str, s: str) -> None:
            if m in self.mods and s in self.mods[m]:
                out.add((m, s))

        for node in nodes:
            for n in ast.walk(node):
                if isinstance(n, ast.Name):
                    if n.id in top:
                        out.add((mod, n.id))
                    a = al.get(n.id)
                    if a and a[1]:
                        sym(a[0], a[1])
                elif isinstance(n, ast.Attribute):
                    v = n.value
                    a = al.get(v.id) if isinstance(v, ast.Name) else None
                    if a and a[1] is None:
                        sym(a[0], n.attr)
                    else:
                        for cm in self.methods.get(n.attr, ()):
                            out.add(cm)
                elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
                    args = [x.value for x in n.args if isinstance(x, ast.Constant) and isinstance(x.value, str)]
                    if n.func.id == "getattr" and len(n.args) >= 2 and isinstance(n.args[0], ast.Name) and args:
                        a = al.get(n.args[0].id)
                        if a and a[1] is None:
                            sym(a[0], args[0])
                    elif n.func.id == "_g" and args and mod.endswith("page_pass"):
                        sym("tools.omr.staged.gather", args[0])
                    elif n.func.id == "_m" and len(args) >= 2 and mod.endswith("page_pass"):
                        sym("tools.omr.staged." + args[0], args[1])
        out.discard(("tools.omr.staged.page_pass", "CALLS"))       # the step table: each step is its own root (`roots_before`)
        return out

    def reach(self, roots: Sequence[Tuple[str, str]], extra: Sequence[Tuple[str, Sequence[Any]]] = ()) -> set:
        """Every definition reachable from `roots` (and from the AST statements in `extra`: (module, [nodes]))."""
        seen: set = set()
        todo = [r for r in roots if r[0] in self.mods]
        for mod, nodes in extra:
            todo += sorted(self.edges_of(mod, nodes))
        while todo:
            k = todo.pop()
            if k in seen:
                continue
            seen.add(k)
            todo += [e for e in self.edges(*k) if e not in seen]
        return seen


def _step_target(step: str) -> List[Tuple[str, str]]:
    """The definition(s) a pass step's call line calls (`page_pass.CALLS`, read off its source like the driver's own `_g` / `_m`)."""
    import inspect
    from . import page_pass as PP
    try:
        src = inspect.getsource(PP.CALLS[step])
    except (OSError, TypeError, KeyError):
        return []
    out = []
    for m in re.finditer(r'_g\("(\w+)"\)', src):
        out.append(("tools.omr.staged.gather", m.group(1)))
    for m in re.finditer(r'_m\("(\w+)",\s*"(\w+)"\)', src):
        out.append(("tools.omr.staged." + m.group(1), m.group(2)))
    return out


#: the OMR_* settings a switch in gather()'s own lines is read under (`_live_branches`): the record's and this run's (set by `replay_record`)
SWITCH_ENVS: List[Dict[str, str]] = []


def _switch_answers(test: Any) -> Optional[set]:
    """A gather() `if` whose test is a switch -- `X.f()` or `not X.f()`, X a module gather.py imports, f a zero-argument function of it -- read
    under every setting in `SWITCH_ENVS` (the record's and this run's); None where the test is anything else (both branches then count)."""
    import ast
    import importlib
    neg = False
    t = test
    if isinstance(t, ast.UnaryOp) and isinstance(t.op, ast.Not):
        neg, t = True, t.operand
    if not (isinstance(t, ast.Call) and not t.args and not t.keywords and isinstance(t.func, ast.Attribute) and isinstance(t.func.value, ast.Name)):
        return None
    if not SWITCH_ENVS:
        return None
    al = _gather_aliases()
    a = al.get(t.func.value.id)
    if not a or a[1] is not None:
        return None
    try:
        fn = getattr(importlib.import_module(a[0]), t.func.attr)
    except Exception:                                                  # noqa: BLE001
        return None
    out = set()
    saved = {k: v for k, v in os.environ.items() if k.startswith("OMR_")}
    try:
        for env in SWITCH_ENVS:
            for k in [k for k in os.environ if k.startswith("OMR_")]:
                del os.environ[k]
            os.environ.update(env)
            v = fn()
            if not isinstance(v, bool):
                return None
            out.add((not v) if neg else v)
    except Exception:                                                  # noqa: BLE001
        return None
    finally:
        for k in [k for k in os.environ if k.startswith("OMR_")]:
            del os.environ[k]
        os.environ.update(saved)
    return out


_GATHER_ALIASES: List[Any] = []


def _gather_aliases() -> Dict[str, Tuple[str, Optional[str]]]:
    if not _GATHER_ALIASES:
        import ast
        from . import gather as G
        p = pathlib.Path(G.__file__)
        g = CodeGraph.__new__(CodeGraph)
        g.files = {_modname(x): x for x in _OMR.rglob("*.py")}
        _GATHER_ALIASES.append(g._aliases(_modname(p), ast.parse(p.read_text()), p))
    return _GATHER_ALIASES[0]


def _live_branches(stmts: Sequence[Any]) -> List[Any]:
    """gather()'s lines with the branch of each switch `if` that cannot run under the record's or this run's settings taken out (`_switch_answers`):
    e.g. `if not page_strokes.claims_on(): ...` with the switch ON in both. Anything not a plain switch keeps both branches."""
    import ast
    import copy

    class _Prune(ast.NodeTransformer):
        def visit_If(self, node: Any) -> Any:
            self.generic_visit(node)
            ans = _switch_answers(node.test)
            if ans is None:
                return node
            keep = (list(node.body) if True in ans else []) + (list(node.orelse) if False in ans else [])
            return keep or ast.Pass()
    out = []
    for st in stmts:
        n = _Prune().visit(copy.deepcopy(st))
        out += n if isinstance(n, list) else [n]
    return out


def roots_before(step: str, shape: Optional[Dict[str, Any]] = None) -> Tuple[List[Tuple[str, str]], List[Tuple[str, Sequence[Any]]]]:
    """The code that runs BEFORE `step` in a gather, plus what this replay itself uses to rebuild its inputs and to keep rows: gather()'s page
    loop before the pass and everything after its loop; the pass steps before `step`; the outside-source steps (refiled, never re-run);
    the page driver (it makes the calls); the page cut (`prepare_pages`, the cell map) and the row rebuild (`rerun.rebuild_gather`)."""
    shape = shape or gather_shape()
    G = "tools.omr.staged.gather"
    steps = pass_steps() + list(POST_PASS)
    before = steps[: steps.index(step)] if step in steps else steps
    roots: List[Tuple[str, str]] = []
    for s in list(before) + outside_source_steps():
        roots += _step_target(s)
    roots += [("tools.omr.staged.page_pass", n) for n in ("run_page_pass", "run_early", "plan", "Ctx", "_ledger_of")]
    roots += [("tools.omr.staged.pipeline", "prepare_pages"), ("tools.omr.staged.cell_map", "load_prepared"), ("tools.omr.staged.review.rerun", "rebuild_gather"),
              ("tools.omr.staged.record_io", "load_record"), ("tools.omr.staged.record_io", "dump_to_file")]
    extra: List[Tuple[str, Sequence[Any]]] = [(G, _live_branches(shape["pre"])), (G, _live_branches(shape["after_loop"])),
                                             (G, _live_branches([n for n in shape["fn"].body if n is not shape["loop"]]))]
    return roots, extra


def _switch_equal(mod: str, old_node: Any, new_fn: Any) -> bool:
    """A changed zero-argument function (a switch: `enabled()`) whose old body gives the SAME answer as the new one under this run's settings
    (a default flipped while the record's env sets the switch explicitly). Runs the old body in the new module's namespace; False on any doubt."""
    import ast
    if isinstance(old_node, str):                                      # the old definition's source (as `git show` gives it)
        old_node = ast.parse(old_node).body[0]
    if not (isinstance(old_node, ast.FunctionDef) and not old_node.args.args and not old_node.args.vararg and not old_node.args.kwonlyargs and callable(new_fn)):
        return False
    try:
        import importlib
        m = importlib.import_module(mod)
        ns = dict(vars(m))
        exec(compile(ast.Module(body=[old_node], type_ignores=[]), "<old %s>" % mod, "exec"), ns)
        a, b = ns[old_node.name](), new_fn()
        return isinstance(a, (bool, int, str, type(None))) and a == b
    except Exception:                                                  # noqa: BLE001 -- unsure: not equal
        return False


def changed_definitions(commit: str) -> Dict[str, Any]:
    """What differs under tools/omr between `commit` and this working tree (tracked and untracked; tests set aside): per python file the
    top-level definitions whose code differs (docstrings set aside), added or removed; the non-python files. A switch whose old body gives
    this run's answer is not counted (`_switch_equal`), and said."""
    import ast
    import importlib
    names = [x for x in _git("diff", "--name-only", commit, "--", "tools/omr").split("\n") if x]
    names += [x for x in _git("ls-files", "--others", "--exclude-standard", "--", "tools/omr").split("\n") if x]
    defs: List[Tuple[str, str]] = []
    other: List[str] = []
    same_switch: List[str] = []
    for f in sorted(set(names)):
        parts = pathlib.Path(f).parts
        if "tests" in parts or f.endswith((".md", ".txt")) or "__pycache__" in parts:
            continue
        p = _REPO / f
        if not f.endswith(".py"):
            other.append(f)
            continue
        mod = _modname(p)
        if mod == __name__ or mod.endswith(".claim_order_replay"):
            continue                                                   # this tool: not run by a gather; its rebuild is proven by the identity control
        try:
            old_src = _git("show", "%s:%s" % (commit, f))
            old = _top_nodes(ast.parse(old_src))
        except Exception:                                              # noqa: BLE001 -- a file the commit does not hold: all new
            old = {}
        new = _top_nodes(ast.parse(p.read_text())) if p.exists() else {}
        for nm in sorted(set(old) | set(new)):
            if nm in old and nm in new and _dump(old[nm]) == _dump(new[nm]):
                continue
            if nm in old and nm in new:
                try:
                    fn = getattr(importlib.import_module(mod), nm, None)
                except Exception:                                      # noqa: BLE001
                    fn = None
                if _switch_equal(mod, old[nm], fn):
                    same_switch.append("%s.%s" % (mod, nm))
                    continue
            defs.append((mod, nm))
    return dict(definitions=defs, other_files=other, same_switch=same_switch)


def switch_readers(name: str, graph: CodeGraph) -> List[Tuple[str, str]]:
    """The top-level definitions under tools/omr whose code spells the setting `name` (`ENV = "OMR_X"`, `os.environ.get("OMR_X")`): a
    definition that reaches one of them reads the switch."""
    import ast
    out = []
    for mod, defs in graph.mods.items():
        for nm, node in defs.items():
            if any(isinstance(n, ast.Constant) and n.value == name for n in ast.walk(node)):
                out.append((mod, nm))
    return out


def switch_check(changed: Sequence[str], step: str, graph: CodeGraph) -> List[str]:
    """REFUSES a `--changed-switch` that code BEFORE `step` reads (the rows kept from the record were read under its old value), or that no code spells."""
    roots, extra = roots_before(step)
    before = graph.reach(roots, extra)
    problems = []
    for name in changed:
        rd = switch_readers(name, graph)
        if not rd:
            problems.append("--changed-switch %s: no code under tools/omr spells it" % name)
        hit = [("%s.%s" % d) for d in rd if d in before]
        if hit:
            problems.append("--changed-switch %s is read by code that runs BEFORE %s (%s): the rows kept from the record were read under its old value" % (
                name, step, ", ".join(hit[:4])))
    return problems


def code_check(commit: Optional[str], step: str, graph: Optional[CodeGraph] = None) -> Dict[str, Any]:
    """REFUSES (problems listed) where code that runs before `step` (`roots_before`) differs from the record's commit, or where a reader of
    `step` onward reads a detection field the record does not hold. Returns what differs and where it stands."""
    import ast
    if not commit:
        return dict(problems=["the record names no commit: what code read it is unknown"], changed=[])
    try:
        _git("cat-file", "-t", commit)
    except Exception:                                                  # noqa: BLE001
        return dict(problems=["commit %s is not in this repository" % commit], changed=[])
    graph = graph or CodeGraph()
    ch = changed_definitions(commit)
    roots, extra = roots_before(step)
    before = graph.reach(roots, extra)
    problems = []
    for f in ch["other_files"]:
        problems.append("a non-python file under tools/omr differs from the record's commit (%s): which reader reads it is not known" % f)
    hit = [("%s.%s" % d) for d in ch["definitions"] if d in before or d[1] == "<module>"]
    for h in hit:
        problems.append("%s differs from the record's commit and runs BEFORE %s (or at import): the record's rows before the step are not this tree's" % (h, step))
    # a reader of the step onward that reads a detection field the record does not hold
    steps = pass_steps() + list(POST_PASS)
    after_roots: List[Tuple[str, str]] = []
    for s in steps[steps.index(step):]:
        after_roots += _step_target(s) or ([(POST_PASS_MODULES[s], s)] if s in POST_PASS_MODULES
                                           else [("tools.omr.staged.gather", s), ("tools.omr.staged.positions", s)])
    after = graph.reach(after_roots)
    reads_unrebuilt: List[str] = []                 # code the step onward MAY reach that reads a field the record does not hold: guarded at run time
    for mod, nm in sorted(after):
        node = graph.mods.get(mod, {}).get(nm)
        if node is None:
            continue
        for n in ast.walk(node):
            fld = n.attr if isinstance(n, ast.Attribute) else None
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("getattr", "hasattr") and len(n.args) >= 2 \
                    and isinstance(n.args[1], ast.Constant):
                fld = n.args[1].value
            if fld in UNREBUILT_DETECTION_FIELDS:
                reads_unrebuilt.append("%s.%s reads %s" % (mod, nm, fld))
                break
    changed_after = [("%s.%s" % d) for d in ch["definitions"] if d not in before and d[1] != "<module>"]
    return dict(problems=problems, changed=[("%s.%s" % d) for d in ch["definitions"]], changed_from_step_on=changed_after,
                same_switch=ch["same_switch"], other_files=ch["other_files"], reach_before=len(before),
                may_read_unrebuilt_fields=reads_unrebuilt)


def filed_quantities(targets: Sequence[Tuple[str, str]], graph: CodeGraph) -> set:
    """The quantities a reader can FILE: every `Q.X` named in a `.observe(` / `.abstain(` call in it or anything it reaches (read off the source)."""
    import ast
    from .record import Q
    out: set = set()
    for mod, nm in graph.reach(list(targets)):
        node = graph.mods.get(mod, {}).get(nm)
        if node is None:
            continue
        for n in ast.walk(node):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("observe", "abstain"):
                for a in list(n.args) + [k.value for k in n.keywords]:
                    for x in ast.walk(a):
                        if isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name) and x.value.id == "Q" and hasattr(Q, x.attr):
                            out.add(getattr(Q, x.attr))
    return out


# ── settings ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

def _omr_env() -> Dict[str, str]:
    from . import __main__ as M
    return {k: v for k, v in sorted(os.environ.items()) if k.startswith("OMR_") and k not in M._PERFORMANCE_ONLY_ENV}


def env_check(prov: Dict[str, Any], changed: Sequence[str]) -> Dict[str, Any]:
    """Every OMR_* setting of this run equal to the record's (`provenance.settings.env_overrides`), except the switches named `--changed-switch`
    -- and each of those must differ (a named switch that equals the record's changes nothing). Returns the problems and the switches changed."""
    rec_env = dict(((prov.get("settings") or {}).get("env_overrides")) or {})
    now = _omr_env()
    problems, moved = [], {}
    for k in sorted(set(rec_env) | set(now) | set(changed)):
        a, b = rec_env.get(k), now.get(k)
        if a == b:
            if k in changed:
                problems.append("--changed-switch %s names a setting this run holds as the record did (%r): nothing changed" % (k, a))
            continue
        if k in changed:
            moved[k] = [a, b]
        else:
            problems.append("%s is %r in this run and %r in the record; name it with --changed-switch %s if that is the change under test" % (k, b, a, k))
    for k in changed:
        if not k.startswith("OMR_"):
            problems.append("--changed-switch %s is not an OMR_* setting" % k)
    return dict(problems=problems, changed=moved, record_env=rec_env)


# ── the rows: order, pages, comparison ─────────────────────────────────────────────────────────────────────────────────────────────────

def rows_in_order(rec: Dict[str, Any]) -> List[Tuple[dict, str]]:
    """The record's GATHER rows in the order they were filed (one id counter for observations and abstentions)."""
    from .review import rerun as RR
    rows = [(r, "obs") for r in rec.get("observations") or ()] + [(r, "abs") for r in rec.get("abstentions") or ()]
    rows.sort(key=lambda t: RR._row_no(t[0]["id"]))
    return rows


def page_of(row: Dict[str, Any]) -> Optional[int]:
    """The page a row's subject is on (None for the document)."""
    s = str(row.get("subject") or "").split("/")
    if len(s) >= 2 and s[0] != "document":
        try:
            return int(s[1])
        except ValueError:
            return None
    return None


def _strip_timing(x: Any) -> Any:
    if isinstance(x, dict):
        return {k: (None if k in TIMING_KEYS else _strip_timing(v)) for k, v in x.items()}
    if isinstance(x, list):
        return [_strip_timing(v) for v in x]
    return x


def row_text(row: Dict[str, Any], timing: bool = True) -> str:
    """A row as compared: every field, ids included, through JSON; `timing=False` sets the wall-clock detail keys aside (`TIMING_KEYS`)."""
    r = json.loads(json.dumps(row, default=str))
    if not timing:
        r = _strip_timing(r)
    return json.dumps(r, sort_keys=True)


def compare_records(saved: Dict[str, Any], replayed: Dict[str, Any], limit: int = 12) -> Dict[str, Any]:
    """Row for row, in filing order: equal ids, equal fields. `exact` = byte-equal JSON per row; `equal_but_timing` = equal once the
    wall-clock keys are set aside. Lists the first rows that differ."""
    a, b = rows_in_order(saved), rows_in_order(replayed)
    n_exact = n_timing = 0
    diffs: List[Dict[str, Any]] = []
    timing_only: Dict[str, int] = {}
    for i in range(max(len(a), len(b))):
        x = a[i][0] if i < len(a) else None
        y = b[i][0] if i < len(b) else None
        if x is not None and y is not None and a[i][1] == b[i][1]:
            if row_text(x) == row_text(y):
                n_exact += 1
                continue
            if row_text(x, False) == row_text(y, False):
                n_timing += 1
                k = "%s:%s" % (x.get("reader"), x.get("quantity"))
                timing_only[k] = timing_only.get(k, 0) + 1
                continue
        if len(diffs) < limit:
            d = _diff(x, y) if (x is not None and y is not None) else [("row", x and x.get("id"), y and y.get("id"))]
            diffs.append({"at": i, "saved": x and x.get("id"), "replayed": y and y.get("id"), "quantity": (x or y or {}).get("quantity"),
                          "reader": (x or y or {}).get("reader"), "diff": [[p, str(u)[:160], str(v)[:160]] for p, u, v in d[:4]]})
    n_diff = max(len(a), len(b)) - n_exact - n_timing
    return dict(rows_saved=len(a), rows_replayed=len(b), exact=n_exact, equal_but_timing=n_timing, differ=n_diff, timing_only=timing_only,
                identical=n_diff == 0, first_differences=diffs)


class _Appender:
    """Files saved rows onto a log in order, ids re-pointed (`rerun.remap_row_ids`, the rebuild `rerun.rebuild_gather` makes, one row at a time)."""

    def __init__(self, log: Any) -> None:
        self.log = log
        self.id_map: Dict[str, str] = {}

    def add(self, r: Dict[str, Any], kind: str) -> str:
        from .record import Subject
        from .review import rerun as RR
        sub = Subject.from_key(r["subject"])
        where = "row %s (%s)" % (r["id"], r["quantity"])
        detail = RR.remap_row_ids(dict(r.get("detail") or {}), self.id_map, where=where)
        if kind == "obs":
            basis = RR.remap_row_ids(tuple(r.get("basis") or ()), self.id_map, where=where + " basis")
            new = self.log.observe(sub, r["quantity"], RR.remap_row_ids(r["value"], self.id_map, where=where), reader=r["reader"], frame=r["frame"],
                                   score=r.get("score"), derived_from=basis, **detail)
        else:
            new = self.log.abstain(sub, r["quantity"], reader=r["reader"], frame=r["frame"], reason=r["reason"], **detail)
        self.id_map[r["id"]] = new.id
        return new.id


# ── the inputs a record does not hold ──────────────────────────────────────────────────────────────────────────────────────────────────

#: reads of a box field the record does not hold, by the step that made them (`_rebuilt_box_class`); a re-run step that reads one refuses the run
UNREBUILT_READS: List[str] = []
_STEP_NOW: List[str] = ["(rebuilding the inputs)"]
_REBUILT_CLS: List[Any] = []


def _rebuilt_box_class() -> Any:
    """`SymbolDetection` for a box rebuilt from its row: the fields the record does not hold (`UNREBUILT_DETECTION_FIELDS`: the detector's sub-floor
    natural score, its role) read as None and are COUNTED (`UNREBUILT_READS`), so a step that reads one -- where the gathered box held a value -- refuses
    the run instead of reading None silently. The dataclass's own __eq__ / __repr__ are not reads."""
    if _REBUILT_CLS:
        return _REBUILT_CLS[0]
    from tools.omr.template_matcher import SymbolDetection

    def _prop(name: str) -> Any:
        store = "_unrebuilt_" + name

        def get(self: Any) -> Any:
            caller = sys._getframe(1).f_code.co_name
            if caller not in ("__eq__", "__repr__", "__hash__", "__lt__", "__le__", "__gt__", "__ge__", "replace", "_replace", "asdict", "astuple",
                              "_asdict_inner", "_astuple_inner"):
                UNREBUILT_READS.append("%s read %s (%s)" % (_STEP_NOW[0], name, caller))
            return getattr(self, store, None)

        def put(self: Any, v: Any) -> None:
            object.__setattr__(self, store, v)
        return property(get, put)

    cls = type("RebuiltDetection", (SymbolDetection,), {f: _prop(f) for f in UNREBUILT_DETECTION_FIELDS})
    _REBUILT_CLS.append(cls)
    return cls


def detections_from_record(page_rows: Sequence[Tuple[dict, str]], cells: Sequence[Any], local: Dict[int, Tuple[int, int]]) -> Dict[str, List[Any]]:
    """The page's final box set as `gather()` held it before the pass: per cell key (in the order the cells were first boxed), the boxes in
    glyph order, each with the facts the detector pass set on it IN MEMORY and filed in the box's row detail: the one-ink winner's rivals and
    margin, the absorbed box's winner (`one_ink_absorbed_by`), a tall box read for its heads (`box_kind.TALL_READ_ATTR`, detail
    `tall_split.read`), a hollow head found by its likeness to the page's own (`page_own_hollow_heads.mark_found`, detail `source`).
    RAISES on a gap or a repeat in a cell's glyph indices. ROADMAP 2.632: the slash lane's hand replay (and `detections_from_rows`) built the
    boxes without the tall mark, and the page head read merged two tall boxes with a neighbour (630 heads, not 632)."""
    from . import box_kind as BK
    from . import page_own_hollow_heads as POH
    Box = _rebuilt_box_class()
    from . import record as R
    by_key = {}
    for c in cells:
        k = local.get(c.staff_index)
        if k is not None:
            by_key[R.cell(c.page_index, k[0], k[1], c.measure_index).to_key()] = c
    box: Dict[str, Dict[int, dict]] = {}
    for o, kind in page_rows:
        if kind != "obs" or o.get("quantity") != "glyph_box":
            continue
        s = R.Subject.from_key(o["subject"])
        ck = s.at(R.Kind.CELL).to_key()
        gl = box.setdefault(ck, {})
        if int(s.glyph) in gl:
            raise Refused("cell %s: two glyph_box rows for glyph %s" % (ck, s.glyph))
        gl[int(s.glyph)] = o
    out: Dict[str, List[Any]] = {}
    for ck, gl in box.items():
        c = by_key.get(ck)
        if c is None:
            raise Refused("a glyph_box row names cell %s that the page's cells do not hold" % ck)
        if sorted(gl) != list(range(len(gl))):
            raise Refused("cell %s: glyph indices are not 0..%d" % (ck, len(gl) - 1))
        dets = []
        for gi in range(len(gl)):
            o = gl[gi]
            name, x, y, w, h = o["value"]
            d = o.get("detail") or {}
            oi = d.get("one_ink") or {}
            kw: Dict[str, Any] = {}
            if oi.get("rivals"):
                kw.update(one_ink_rivals=tuple((r["class"], r["conf"]) for r in oi["rivals"]), one_ink_margin=oi.get("margin"))
            if d.get("one_ink_absorbed_by"):
                kw["one_ink_absorbed_by"] = int(R.Subject.from_key(d["one_ink_absorbed_by"]).glyph)
            det = Box(cell=c, smufl_name=name, category=d.get("category", ""), x_canonical=int(x), y_canonical=int(y),
                                  width_canonical=int(w), height_canonical=int(h), confidence=float(o.get("score") or 0.0), **kw)
            if (d.get("tall_split") or {}).get("read"):
                setattr(det, BK.TALL_READ_ATTR, True)
            if d.get("source") == POH.SOURCE:
                POH.mark_found(det)
            dets.append(det)
        out[ck] = dets
    return out


def _rows_of(log: Any) -> List[Dict[str, Any]]:
    j = _as_saved(log.to_json())
    return sorted(list(j["observations"]) + list(j["abstentions"]), key=lambda r: int(r["id"].split(":")[1]))


def _same_rows(name: str, scratch_rows: Sequence[dict], saved_page: Sequence[Tuple[dict, str]], checks: Dict[str, Any]) -> None:
    """A rebuilt input's rows (filed on a scratch log) against the record's rows of the same (reader, quantity) on the page, content only (ids set aside, order kept)."""
    keys = {_key(r) for r in scratch_rows}
    at = next((i for i, (r, _k) in enumerate(saved_page) if _key(r) in keys), len(saved_page))
    saved = []
    for r, _k in saved_page[at:]:                  # the record's run of those kinds of row, from the first one (one reader's rows are one run)
        if _key(r) not in keys:
            break
        saved.append(r)
    a = [_ID.sub("#", row_text({k: v for k, v in r.items() if k != "id"}, False)) for r in scratch_rows]
    b = [_ID.sub("#", row_text({k: v for k, v in r.items() if k != "id"}, False)) for r in saved]
    ok = a == b
    first = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None if len(a) == len(b) else min(len(a), len(b)))
    checks[name] = dict(rows=len(a), saved=len(b), equal=ok, **({} if ok else {"first_difference": first,
                                                                                "rebuilt": (a[first][:300] if first is not None and first < len(a) else None),
                                                                                "saved_row": (b[first][:300] if first is not None and first < len(b) else None)}))


def rebuild_inputs(result: Dict[str, Any], page: int, page_rows: Sequence[Tuple[dict, str]], progress: bool = False) -> Dict[str, Any]:
    """What `gather()` held in memory when its page-wide pass began on `page`, rebuilt by the SAME calls in `gather()`'s order (`REBUILD_CALLS`,
    pinned by `gather_shape`). Each call that files rows files them on a scratch log, compared with the record's (`checks`)."""
    from . import barline_columns as BCOL
    from . import barline_ink as BI
    from . import bracket_ink as BRI
    from . import gather as G
    from . import header_ink as HI
    from . import page_heads as PH
    from . import page_strokes as PST
    from .record import Log
    prov = result.get("provenance") or {}
    args = ((prov.get("settings") or {}).get("args")) or {}
    pdf, dpi, cmap = args.get("pdf"), int(args.get("dpi") or 600), args.get("cell_map")
    if not pdf or not pathlib.Path(pdf).exists():
        raise Refused("the record's PDF %s is not on this machine" % pdf)
    t = {}
    t0 = time.time()
    checks: Dict[str, Any] = {}
    if cmap:
        from . import cell_map as CM
        n0 = len(CM.loaded())
        [(pws, cells)] = CM.load_prepared(pdf, [page], dpi=dpi, root=cmap)
        got = CM.loaded()[n0:]
        want = [m for m in (prov.get("cell_map") or []) if page in (m.get("pages") or [])]
        if not want or not got or got[-1]["version"] != want[-1]["version"]:
            raise Refused("cell map: this run loads %s, the record read %s" % (got[-1]["version"] if got else None, want[-1]["version"] if want else None))
        checks["cell_map"] = dict(version=got[-1]["version"], equal=True)
    else:
        from .pipeline import prepare_pages
        [(pws, cells)] = list(prepare_pages(pdf, [page], dpi=dpi))
        checks["cell_map"] = dict(version=None, note="the record read no cell map: the page was cut afresh (prepare_pages) at %d dpi" % dpi)
    t["page"] = round(time.time() - t0, 1)
    scratch = Log()
    local = G.gather_geometry(scratch, pws)                    # the staff geometry from THIS cut: equal to the record's or the PDF / cut differ
    _same_rows("staff_geometry", _rows_of(scratch), page_rows, checks)
    if BI.enabled():                                           # gather(): the barline's own ink, kept on the page (ROADMAP 2.376)
        from .stroke_map import split_joins_enabled as _sje
        BI.attach(pws, local, {k: G._left_edge_marks(pws, k) for k in {v[0] for v in local.values()}} if _sje() else None, cells)
    scratch = Log()
    cols = BCOL.gather_barline_columns(scratch, pws)
    _same_rows("barline_columns", _rows_of(scratch), page_rows, checks)
    t1 = time.time()
    detections = detections_from_record(page_rows, cells, local)
    t["boxes"] = round(time.time() - t1, 1)
    if not PST.claims_on():
        raise Refused("OMR_PAGE_CLAIMS is off in this run: gather() builds the page map late then, which this replay does not mirror")
    t1 = time.time()
    scratch = Log()
    pm = PST.gather_page_strokes(scratch, pws, cells, local, detections, cols or None)
    _same_rows("page_strokes", _rows_of(scratch), page_rows, checks)
    t["page_map"] = round(time.time() - t1, 1)
    scratch = Log()
    BRI.gather_bracket_claim(scratch, pws, cells, local, detections, page_map=pm)
    bracket_filed = getattr(pws, BRI.FILED_ATTR, None) is scratch           # gather(): the bracket held its ink early; the words' claim files the words alone
    _same_rows("bracket_claim", _rows_of(scratch), page_rows, checks)
    from . import arcs_system as ARCS
    if ARCS.erase_enabled():
        raise Refused("OMR_SYSTEM_ARCS_ERASE is on: the arc trace erased its strokes from the cells before the stroke maps, which this replay does not rebuild")
    t1 = time.time()
    scratch = Log()
    stroke_cells = G.gather_stroke_map(scratch, cells, local, detections=detections, page_shape=getattr(getattr(getattr(pws, "page", None), "binary", None), "shape", None),
                                       page_map=pm)
    _same_rows("cell_stroke_maps", _rows_of(scratch), page_rows, checks)
    del scratch
    t["stroke_maps"] = round(time.time() - t1, 1)
    t1 = time.time()
    one_heads = PH.gather_one_heads(pws, cells, local, detections, pm)
    t["head_read"] = round(time.time() - t1, 1)
    if HI.enabled():
        HI.attach(pws, pm)
    G.gather_accidental_family(cells, local, detections, stroke_cells)
    t["total"] = round(time.time() - t0, 1)
    return dict(pws=pws, cells=cells, local=local, detections=detections, page_map=pm, stroke_cells=stroke_cells, one_heads=one_heads,
                bracket_filed=bracket_filed, checks=checks, seconds=t,
                heads=(len(one_heads.groups) if one_heads is not None else None))


# ── the page's page-wide rows in the record ────────────────────────────────────────────────────────────────────────────────────────────

def page_region(rows: Sequence[Tuple[dict, str]], page: int, graph: CodeGraph, shape: Dict[str, Any]) -> Dict[str, Any]:
    """Where `page`'s page-wide pass stands in the record's row order: `start` = the row after the last row the opening finds filed (their
    quantities read off their source, `filed_quantities`); `end` = the first row after it off the page, or one the readers after gather()'s page loop
    file. `outside` = the rows of the outside-source steps inside it (contiguous, else refused)."""
    G = "tools.omr.staged.gather"
    q_first = filed_quantities([t for s in opening_finds() for t in _step_target(s)], graph)
    after_loop = graph.edges_of(G, list(shape["after_loop"]))
    q_after = filed_quantities(sorted(after_loop), graph)
    q_out = filed_quantities([t for s in outside_source_steps() for t in _step_target(s)], graph)
    order: List[int] = []                                          # the pages in the order the record read them (each page's loop opens on its first row)
    first_row: Dict[int, int] = {}
    for i, (r, _k) in enumerate(rows):
        p = page_of(r)
        if p is not None and p not in first_row:
            first_row[p] = i
            order.append(p)
    if page not in first_row:
        raise Refused("the record holds no row on page %d" % page)
    lo = first_row[page]
    nxt = [first_row[p] for p in order if first_row[p] > lo]
    hi = min(nxt) if nxt else len(rows)                            # the page's loop: up to the next page's first row (or the end)
    if not nxt:                                                    # the last page: its loop ends where the rows gather() files after its loop begin
        k = lo
        while k < len(rows) and not (rows[k][0]["quantity"] in q_after and page_of(rows[k][0]) != page):
            k += 1
        hi = k
    last_first = [i for i in range(lo, hi) if rows[i][0]["quantity"] in q_first and page_of(rows[i][0]) == page]
    if not last_first:
        raise Refused("page %d: no row of the opening finds (%s): where the page-wide pass begins cannot be found" % (page, ", ".join(sorted(q_first))))
    start = last_first[-1] + 1
    end = start
    while end < hi and page_of(rows[end][0]) == page:
        end += 1
    stray = [i for i in range(end, hi) if page_of(rows[i][0]) == page]
    if stray:
        x = rows[stray[0]][0]
        raise Refused("page %d: a row on the page (%s %s, %s) stands after the page-wide pass's rows inside the page's loop: the region cannot be told" % (
            page, x["reader"], x["quantity"], x["id"]))
    outside = [i for i in range(start, end) if rows[i][0]["quantity"] in q_out]
    if outside and outside != list(range(outside[0], outside[-1] + 1)):
        raise Refused("page %d: the outside-source rows (%s) are not one run in the record" % (page, ", ".join(sorted(q_out))))
    return dict(start=start, end=end, outside=(outside[0], outside[-1] + 1) if outside else None, page_rows=(lo, hi),
                q_first=sorted(q_first), q_after=sorted(q_after), q_outside=sorted(q_out))


# ── the OCR guard: a re-run step must never reach an outside source ────────────────────────────────────────────────────────────────────

class _Guard:
    """While on: a subprocess or a URL opened by a re-run step is refused and counted (tesseract, the Surya worker, its server)."""

    def __init__(self) -> None:
        self.tripped: List[str] = []

    def __enter__(self) -> "_Guard":
        import subprocess
        import urllib.request
        self._p, self._u = subprocess.Popen, urllib.request.urlopen
        g = self

        class _NoPopen(self._p):                                   # type: ignore[misc, valid-type]
            def __init__(self, cmd: Any, *a: Any, **k: Any) -> None:
                g.tripped.append("subprocess %s" % str(cmd)[:120])
                raise OSError("claim_order_replay: no outside process during a replay")

        def _no_url(url: Any, *a: Any, **k: Any) -> Any:
            g.tripped.append("url %s" % str(getattr(url, "full_url", url))[:120])
            raise OSError("claim_order_replay: no outside source during a replay")

        subprocess.Popen = _NoPopen                                 # type: ignore[misc]
        urllib.request.urlopen = _no_url                            # type: ignore[assignment]
        return self

    def __exit__(self, *exc: Any) -> None:
        import subprocess
        import urllib.request
        subprocess.Popen = self._p                                  # type: ignore[misc]
        urllib.request.urlopen = self._u                            # type: ignore[assignment]


# ── the replay ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

def _run_page(app: _Appender, rows: Sequence[Tuple[dict, str]], reg: Dict[str, Any], inp: Dict[str, Any], step: str, progress: bool) -> Dict[str, Any]:
    """The pass on one page: the steps from the first claim step on, through the driver; outside-source steps refile their saved rows; the steps
    before `step` must give back the record's rows. Returns per step: rows filed, kept or fresh, seconds."""
    from . import bracket_ink as BRI
    from . import gather as G
    from . import dynamic_letters_ink as DLI
    from . import half_note_heads_along_stem as HN
    from . import page_pass as PP
    from . import positions as POS
    from . import sign_before_note_ink as SBN
    from . import note_stems as NST
    from . import far_chord_stem_walk as FCW
    from . import same_print as SMP
    log = app.log
    pws = inp["pws"]
    if inp["bracket_filed"]:
        setattr(pws, BRI.FILED_ATTR, log)
    first, outside = set(opening_finds()), set(outside_source_steps())
    steps = [s for s in pass_steps() if s not in first]
    order = steps + list(POST_PASS)
    k = order.index(step)
    ctx = PP.Ctx(log=log, pws=pws, cells=inp["cells"], local=inp["local"], detections=inp["detections"], stroke_cells=inp["stroke_cells"],
                 page_map=inp["page_map"], one_heads=inp["one_heads"], progress=progress)
    saved = [rows[i] for i in range(reg["start"], reg["end"])]
    o_rows = [rows[i] for i in range(*reg["outside"])] if reg["outside"] else []
    per: List[Dict[str, Any]] = []
    pos = 0                                                     # where in the saved region the steps filed so far reach (valid while equal)
    refiled_done = False
    real_calls = dict(PP.CALLS)
    n_before = _row_ids(log)
    guard = _Guard()

    def mark(name: str, kept: bool, t: float, n0: int) -> None:
        nonlocal pos
        new = _rows_of_since(log, n0)
        ent: Dict[str, Any] = dict(step=name, rows=len(new), seconds=round(time.time() - t, 2), role="kept" if kept else "fresh")
        if kept:
            want = saved[pos: pos + len(new)]
            same = len(want) == len(new) and all(row_text(a, False) == row_text(b, False) and ka == ("obs" if b["id"].startswith("obs") else "abs")
                                                for (a, ka), b in zip(want, new))
            ent["equal_to_record"] = same
            if not same:
                ent["first_difference"] = next(({"saved": a.get("id"), "replayed": b.get("id"), "diff": [[p, str(u)[:120], str(v)[:120]] for p, u, v in _diff(a, b)[:3]]}
                                                for (a, _ka), b in zip(want, new) if row_text(a, False) != row_text(b, False)), {"saved_n": len(want), "replayed_n": len(new)})
        pos += len(new)
        per.append(ent)

    def refile(c: Any) -> None:                                  # an outside-source step: its saved rows, in their place
        nonlocal refiled_done
        if refiled_done:
            return None
        refiled_done = True
        for r, kind in o_rows:
            app.add(r, kind)
        return None

    try:
        for s in outside:
            PP.CALLS[s] = refile
        with guard:
            for i, s in enumerate(order):
                t, n0 = time.time(), _row_ids(log)
                _STEP_NOW[0] = s
                n_unrebuilt = len(UNREBUILT_READS)
                if s in PP.CALLS or s in outside:
                    PP.run_page_pass(ctx, only={s})
                elif s == "gather_dynamic_letters_ink":
                    DLI.gather_dynamic_letters_ink(log, pws)          # files nothing unless its switch is on (it reads the page's own ink)
                elif s == "gather_half_note_heads_along_stem":
                    if HN.enabled():
                        G.gather_half_note_heads_along_stem(log, pws, inp["local"], inp["page_map"], progress=progress)
                elif s == "gather_signs_before_notes":
                    SBN.gather_signs_before_notes(log, pws, inp["cells"], inp["page_map"], progress=progress)   # files nothing unless its switch is on
                elif s == "gather_far_chord_stem_walk":
                    if FCW.enabled():                                 # ROADMAP 2.685: the call gather() makes, with the same staff rows
                        FCW.gather_far_chord_stem_walk(
                            log, int(getattr(pws.page, "page_index", 0)), getattr(pws.page, "rgb", None),
                            {inp["local"][st.staff_index]: [float(v) for v in st.line_ys] for st in pws.staves if st.staff_index in inp["local"]},
                            progress=progress)
                elif s == "gather_same_print":
                    if SMP.enabled():                                 # ROADMAP 2.752: the call gather() makes, with the same staff rows
                        SMP.gather_same_print(
                            log, int(getattr(pws.page, "page_index", 0)), getattr(pws.page, "rgb", None),
                            {inp["local"][st.staff_index]: [float(v) for v in st.line_ys] for st in pws.staves if st.staff_index in inp["local"]},
                            progress=progress)
                elif s == "gather_note_stems":
                    NST.gather_note_stems(log, pws, inp["cells"], inp["local"], progress=progress)   # ROADMAP 2.687: files nothing unless its switch is on
                elif s == "gather_letter_mold_page":
                    pass                                              # ROADMAP 2.710: files no row (it pools copies for the fills after the page loop, kept as saved)
                elif s == "gather_family_positions":
                    POS.gather_family_positions(log, pws, inp["cells"], inp["local"], inp["detections"])
                mark(s, i < k, t, n0)
                if s in outside:
                    per[-1]["role"] = "refiled"
                if len(UNREBUILT_READS) > n_unrebuilt:
                    raise Refused("step %s read a box field the record does not hold (%s): its answer on the rebuilt boxes could differ" % (s, UNREBUILT_READS[n_unrebuilt]))
                if guard.tripped:
                    raise Refused("step %s reached an outside source (%s): it cannot be re-run from a record" % (s, guard.tripped[0]))
    finally:
        PP.CALLS.clear()
        PP.CALLS.update(real_calls)
    fresh = _rows_of_since(log, n_before)
    off = [r["subject"] for r in fresh if page_of(r) != reg_page(reg)]
    if off:
        raise Refused("a step filed a row off the page (%s): the page's region in the record cannot be told by its page" % off[0])
    return dict(steps=per, fresh=fresh, n_saved=len(saved))


def reg_page(reg: Dict[str, Any]) -> Optional[int]:
    return reg.get("page")


def _row_ids(log: Any) -> int:
    return int(getattr(log, "_n", 0))


def _rows_of_since(log: Any, n0: int) -> List[Dict[str, Any]]:
    """The rows filed on `log` after its row counter stood at `n0`, as JSON, in filing order (each table is in filing order: read from its end)."""
    rows = []
    for coll in (log._obs, log._abs):
        for rid in reversed(coll):
            if int(rid.split(":")[1]) <= n0:
                break
            rows.append(coll[rid])
    rows.sort(key=lambda r: int(r.id.split(":")[1]))
    return [_as_saved(r.to_json()) for r in rows]


def replay_record(record: str, out: str, step: str, pages: Optional[Sequence[int]] = None, changed: Sequence[str] = (), force: bool = False,
                  progress: bool = False, skip_code_check: bool = False) -> Dict[str, Any]:
    """THE REPLAY (module section above). Writes `out` (a gathered record) and `out`.replay.json (the report); returns the report.
    Raises `Refused` before any work where the record's code, settings or inputs are not this run's (with `force`, goes on and stamps the
    output `proof: false`)."""
    from . import record_io as RIO
    from .record import Log
    t0 = time.time()
    if step not in from_steps():
        raise Refused("--from %s: not a step the replay can start from; one of %s" % (step, ", ".join(from_steps())))
    shape = gather_shape()
    result = RIO.load_record(record)
    if result.get("stopped_after") != "gather":
        raise Refused("%s is not a gathered record (stopped_after=%r): replay a `--through gather --out` file" % (record, result.get("stopped_after")))
    prov = result.get("provenance") or {}
    problems: List[str] = []
    if prov.get("dirty"):
        problems.append("the record was read on a dirty tree: its code is not its commit's")
    env = env_check(prov, changed)
    problems += env["problems"]
    SWITCH_ENVS[:] = [dict(env["record_env"]), _omr_env()]        # gather()'s switch branches are read under both (`_live_branches`)
    graph = CodeGraph()
    code = {"skipped": True} if skip_code_check else code_check(prov.get("commit"), step, graph)
    problems += code.get("problems") or []
    problems += switch_check(list(env["changed"]), step, graph)
    if problems and not force:
        raise Refused("REFUSED:\n  " + "\n  ".join(problems))
    t_check = round(time.time() - t0, 1)
    rec = result["record"]
    rows = rows_in_order(rec)
    all_pages = sorted({p for p in (page_of(r) for r, _k in rows) if p is not None})
    todo = sorted(pages) if pages else all_pages
    bad = [p for p in todo if p not in all_pages]
    if bad:
        raise Refused("the record holds no page %s (it holds %s)" % (bad, all_pages))
    regions = {}
    for p in todo:
        regions[p] = page_region(rows, p, graph, shape)
        regions[p]["page"] = p
    log = Log()
    app = _Appender(log)
    report: Dict[str, Any] = dict(record=record, out=out, step=step, pages=todo, commit=prov.get("commit"), env=env, code=code, problems=problems,
                                  force=force, regions={p: {k: v for k, v in r.items() if k not in ("q_first", "q_after", "q_outside")} for p, r in regions.items()},
                                  quantities={k: regions[todo[0]][k] for k in ("q_first", "q_after", "q_outside")}, pages_detail={})
    cursor = 0
    ok_inputs = True
    for p in todo:
        reg = regions[p]
        t1 = time.time()
        for r, kind in rows[cursor: reg["start"]]:
            app.add(r, kind)
        t_rows = round(time.time() - t1, 1)
        page_rows = [rows[i] for i in range(*reg["page_rows"])]
        inp = rebuild_inputs(result, p, page_rows, progress=progress)
        bad_in = [k for k, v in inp["checks"].items() if v.get("equal") is False]
        if bad_in:
            ok_inputs = False
            if not force:
                raise Refused("page %d: the rebuilt input(s) %s differ from what the record read: %s" % (p, bad_in, json.dumps({k: inp["checks"][k] for k in bad_in}, default=str)[:1500]))
        t2 = time.time()
        got = _run_page(app, rows, reg, inp, step, progress)
        # the saved rows of the region map to the fresh ones that equal them (in order), so a later row naming one is re-pointed
        saved = [rows[i] for i in range(reg["start"], reg["end"])]
        bucket: Dict[str, List[dict]] = {}
        for f in got["fresh"]:
            bucket.setdefault(_ID.sub("#", row_text({k: v for k, v in f.items() if k != "id"}, False)), []).append(f)
        for r, _kind in saved:
            hit = bucket.get(_ID.sub("#", row_text({k: v for k, v in r.items() if k != "id"}, False)))
            if hit:
                app.id_map[r["id"]] = hit.pop(0)["id"]
        kept_bad = [s for s in got["steps"] if s["role"] == "kept" and not s.get("equal_to_record", True)]
        report["pages_detail"][p] = dict(steps=got["steps"], rows_saved=got["n_saved"], rows_replayed=len(got["fresh"]), checks=inp["checks"],
                                        head_read_heads=inp["heads"], seconds=dict(rows=t_rows, inputs=inp["seconds"], passes=round(time.time() - t2, 1)),
                                        kept_steps_not_reproduced=[s["step"] for s in kept_bad])
        if kept_bad and not force:
            raise Refused("page %d: steps before --from did not give back the record's rows: %s" % (p, json.dumps(kept_bad, default=str)[:1500]))
        del inp
        cursor = reg["end"]
    for r, kind in rows[cursor:]:
        try:
            app.add(r, kind)
        except Exception as e:                                         # noqa: BLE001 -- a kept row naming a re-filed row the change altered
            raise Refused("row %s (%s), kept from the record, names a row the replay filed differently: %s" % (r["id"], r["quantity"], e))
    log.freeze()
    proof = not problems and ok_inputs and not any(d["kept_steps_not_reproduced"] for d in report["pages_detail"].values())
    stamp = dict(tool="claim_order_replay --record (ROADMAP 2.632)", from_step=step, pages_replayed=todo, pages_kept=[p for p in all_pages if p not in todo],
                 record=str(record), record_commit=prov.get("commit"), tree_commit=_git("rev-parse", "HEAD").strip(), changed_switches=env["changed"],
                 changed_definitions_from_step_on=code.get("changed_from_step_on"), proof=bool(proof),
                 refused_but_forced=problems if force else [], outside_source_steps_refiled=outside_source_steps(),
                 note="steps before --from re-run and checked equal to the record; steps from --from on filed afresh; outside-source steps refiled from the record")
    out_result = {k: v for k, v in result.items() if k != "record"}
    out_result["record"] = log.to_json()
    out_result["summary"] = log.summary()
    out_result["provenance"] = dict(prov, replay=stamp)
    RIO.dump_to_file(out_result, out)
    report.update(stamp=stamp, seconds=dict(checks=t_check, total=round(time.time() - t0, 1)))
    pathlib.Path(str(out) + ".replay.json").write_text(json.dumps(report, indent=1, default=str))
    return report


def main_record(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(prog="claim_order_replay", description="ROADMAP 2.632: re-run the page-wide pass from one step to its end on a saved gathered record")
    ap.add_argument("--record", help="a `--through gather --out` record")
    ap.add_argument("--from", dest="step", help="the page-wide step to start from (--list-steps)")
    ap.add_argument("--out", help="the gathered record to write")
    ap.add_argument("--page", type=int, action="append", default=[], help="replay only this page (repeat); the other pages' rows are kept")
    ap.add_argument("--changed-switch", action="append", default=[], metavar="OMR_NAME", help="an OMR_* setting this run changes on purpose (repeat)")
    ap.add_argument("--force", action="store_true", help="go on past a refusal; the output is stamped proof: false")
    ap.add_argument("--list-steps", action="store_true")
    ap.add_argument("--progress", action="store_true")
    a = ap.parse_args(list(argv))
    if a.list_steps:
        print(list_steps())
        return 0
    if not (a.record and a.step and a.out):
        ap.error("--record, --from and --out are needed (or --list-steps)")
    try:
        rep = replay_record(a.record, a.out, a.step, a.page or None, a.changed_switch, a.force, a.progress)
    except Refused as e:
        print("claim_order_replay: %s" % e, file=sys.stderr)
        return EXIT_REFUSED
    for p, d in rep["pages_detail"].items():
        print("page %s: %d rows saved in the pass, %d replayed; kept steps reproduced: %s; inputs %s; %.0f s" % (
            p, d["rows_saved"], d["rows_replayed"], "all" if not d["kept_steps_not_reproduced"] else d["kept_steps_not_reproduced"],
            ", ".join("%s %s" % (k, "ok" if v.get("equal", True) else "DIFFERS") for k, v in d["checks"].items()),
            d["seconds"]["inputs"]["total"] + d["seconds"]["passes"]))
    print("proof: %s; wrote %s (+ .replay.json); %.0f s" % (rep["stamp"]["proof"], a.out, rep["seconds"]["total"]))
    return 0


# ── the command ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

def run_replay(plate: str, page: int, env: Dict[str, str], out: pathlib.Path, cap: int, moves: Sequence[Tuple[str, str, str]] = (),
               slices: Optional[str] = None) -> int:
    from . import claim_order_bench as B
    root = pick_slices(plate, page, slices)
    facts = slice_facts(root, plate, page)
    head = header_line(facts)
    print(head, flush=True)
    os.environ[ENV_SLICES] = str(root)               # the bench's child reads its slice from here (`claim_order_bench.SLICES`), the arms inherit it
    os.environ[ENV_GATE_COUNT] = "1"                 # and counts the ink-owner gate's answers
    arms: List[Tuple[str, Dict[str, str], List[str]]] = [("saved", {}, B.default_names()), ("reread", {ENV_REREAD: "1"}, B.default_names())]
    if env:
        arms.append(("env", dict(env, **{ENV_REREAD: "1", ENV_FLAGS: json.dumps(sorted(env))}), B.default_names()))
    if moves:                                       # ROADMAP 2.378 stage 6a: the page-wide pass re-read in the MOVED order, through the driver (the ledger on unless the arm says otherwise)
        from . import page_pass as PP
        menv = dict(env)
        menv.setdefault(PP.ENV, "1")
        saved_env = {k: os.environ.get(k) for k in menv}
        os.environ.update(menv)
        try:
            names = PP.written_names()               # the written list as THIS arm's flags read it (under OMR_HEADER_OWN_INK the header block stands clef, key, time signature)
            for name, how, other in moves:
                names = B.move(names, name, **{how: other})
            PP.plan(names)                           # refuses, naming both, an order that runs a step before something it needs
        except (PP.OrderRefused, B.BenchError) as e:
            print("replay refused: %s" % e, file=sys.stderr)
            return 2
        finally:
            for k, v in saved_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        arms.append(("moved", dict(menv, **{ENV_REREAD: "1", ENV_FLAGS: json.dumps(sorted(menv))}), names))
    runs = []
    for label, extra, names in arms:                # ONE process at a time, never in parallel
        runs.append(B.run_order(plate, page, label, names, out, extra_env=extra))
    cmps = [B.compare(plate, page, runs[0], r) for r in runs[1:]]
    gates: Dict[str, Optional[Dict[str, Any]]] = {}
    for r in runs:
        gj = pathlib.Path(r["stem"] + ".gate.json")
        gates[r["label"]] = json.loads(gj.read_text()) if gj.exists() else None
    ver = verdict(facts, gates)
    for r in runs:
        pathlib.Path(r["stem"] + ".record.json").unlink(missing_ok=True)
    lines = B.render(plate, page, runs, cmps, cap)
    # the control line, from the files the arms wrote
    saved_xml = pathlib.Path(runs[0]["stem"] + ".musicxml").read_bytes()
    ctl = []
    for r in runs[1:]:
        rj = pathlib.Path(r["stem"] + ".reread.json")
        rep = json.loads(rj.read_text()) if rj.exists() else {}
        same = pathlib.Path(r["stem"] + ".musicxml").read_bytes() == saved_xml
        bad = [k for k, v in (rep.get("pairs") or {}).items() if not v.get("equal")]
        ctl.append("arm %s: header rows %d saved / %d re-read; %s; exported file %s the saved one; re-read %.0f s%s"
                   % (r["label"], rep.get("rows_old", -1), rep.get("rows_new", -1),
                      "EVERY pair equal" if rep.get("all_equal") else "NOT equal: %s" % ", ".join(bad), "IS byte-identical to" if same else "DIFFERS from",
                      (rep.get("seconds") or {}).get("total", -1), ""))
    note = ["(in the INK THAT CHANGED OWNER lines, 'X (n owners) -> X (n owners)' is the same claimant with its settle keys renumbered because rows were removed or added upstream; "
            "only a line whose two sides name different claimants is a change of owner)"] if env else []
    gate_lines = ["ink-owner gate, per arm: " + "; ".join("%s %s" % (a, ("%d asks, %d answered, %d missing, %d not asked" % (g["asks"], g["answered"], g["missing"], g["not_asked"])) if g else "NO COUNT")
                                                       for a, g in gates.items())]
    vl = verdict_lines(ver)
    lines = (["THE REPLAY (stage 4b): header pass re-read on %s p%d; control and arms" % (plate, page), head] + vl + gate_lines + ctl + note + [""] + lines
             + ([""] + vl if ver["cannot_tell"] else []))
    (out / "summary.txt").write_text("\n".join(lines) + "\n")
    (out / "summary.json").write_text(json.dumps(dict(plate=plate, page=page, slices=facts, verdict=ver, runs=runs, comparisons=cmps), indent=1, default=str))
    print("\n".join(lines))
    print("\noutputs: %s" % out)
    return EXIT_CANNOT_TELL if ver["cannot_tell"] else 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if any(a in ("--record", "--list-steps") or a.startswith("--record=") for a in argv):
        return main_record(argv)                                    # ROADMAP 2.632: replay from a saved gathered record
    ap = argparse.ArgumentParser(prog="claim_order replay", description="re-read the page-wide header pass of ONE saved page and replay it through the bench")
    ap.add_argument("plate", choices=sorted(("brahms", "litolff")))
    ap.add_argument("page", type=int)
    ap.add_argument("--env", action="append", default=[], metavar="NAME=VALUE", help="set for the changed arm's process (repeat)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--slices", default=None, metavar="DIR", help="the slice ROOT (holds <plate>/p<N>); default: the 2026-12-03 set where it holds the page, else the late-November set")
    ap.add_argument("--cap", type=int, default=8)
    ap.add_argument("--move", action="append", default=[], metavar="NAME", help="ROADMAP 2.378 stage 6a: re-read the page-wide pass with this claimant moved (with --before / --after OTHER)")
    ap.add_argument("--before", action="append", default=[], metavar="OTHER")
    ap.add_argument("--after", action="append", default=[], metavar="OTHER")
    argv = list(sys.argv[1:] if argv is None else argv)
    a = ap.parse_args(argv)
    if len(a.move) != len(a.before) + len(a.after):
        raise SystemExit("each --move needs its own --before or --after")
    moves: List[Tuple[str, str, str]] = []
    bi, ai = iter(a.before), iter(a.after)
    pos = [i for i, x in enumerate(argv) if x in ("--before", "--after")]
    for name, i in zip(a.move, pos):
        moves.append((name, "before" if argv[i] == "--before" else "after", next(bi) if argv[i] == "--before" else next(ai)))
    env = {}
    for kv in a.env:
        k, _, v = kv.partition("=")
        if not k or not _:
            raise SystemExit("--env wants NAME=VALUE, got %r" % kv)
        env[k] = v
    from . import claim_order_bench as B
    out = pathlib.Path(a.out) if a.out else B.OUT_ROOT / ("%s.p%d.replay" % (a.plate, a.page)) / time.strftime("%Y%m%d-%H%M%S")
    out.mkdir(parents=True, exist_ok=True)
    return run_replay(a.plate, a.page, env, out, a.cap, moves, a.slices)


if __name__ == "__main__":
    sys.exit(main())
