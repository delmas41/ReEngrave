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

DERIVED_CHECK = False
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
                           "gather_page_claims", "gather_page_arcs")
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


#: run-time stamps a reader writes into a row's detail (the page arc reader's census row): the machine's load, not a reading. Set aside when two rows are compared (stage 6i).
RUN_TIME_KEYS = frozenset(("seconds", "seconds_runs", "peak_rss_gb"))


def _strip_run_time(x: Any) -> Any:
    if isinstance(x, dict):
        return {k: _strip_run_time(v) for k, v in x.items() if k not in RUN_TIME_KEYS}
    if isinstance(x, list):
        return [_strip_run_time(v) for v in x]
    return x


def _norm(row: Dict[str, Any]) -> str:
    """A row without its id and without the ids it names (`obs:12` -> `obs:#`): two gathers number rows differently, the content is what is compared.
    Run-time stamps (`RUN_TIME_KEYS`) are not content (stage 6i: the page-arc census row differed between two reads of one page by `seconds` and `peak_rss_gb` alone)."""
    d = {k: row.get(k) for k in ("subject", "quantity", "value", "reader", "frame", "score", "detail", "reason", "note")}
    d["detail"] = _strip_run_time(d["detail"])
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
    res = PP.run_page_pass(ctx, only=set(REREAD) | ({"gather_clef_seed"} if with_seed else set()), early=True)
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
    picks: List[Tuple[dict, str, Optional[dict]]] = []          # (fresh row, its kind, the saved row it equals or None)
    for r, kind in new_rows:
        hit = bucket.get(_norm(r))
        if hit:
            o, _okind = hit.pop(0)
            picks.append((r, kind, o))
        else:
            picks.append((r, kind, None))
    # ROADMAP 2.378 stage 6i: a saved row taken back verbatim names, in its own body, other saved rows of the pass (a header_ink READ area names the clef claim it replaces). If a row it
    # names was NOT taken back (its fresh twin differs, so it got a new id), the verbatim row would point at a row the record no longer holds and the rebuild raises DanglingRowId
    # (Litolff p2, 2026-12-04). Such a row is taken as the FRESH row instead, its references re-pointed; repeated until no verbatim row names a dropped one.
    saved_ids = {o["id"] for _r, _k, o in picks if o is not None}
    gone = {x["id"] for k in ("observations", "abstentions") for x in old[k]} - saved_ids
    changed = True
    while changed:
        changed = False
        for i, (r, kind, o) in enumerate(picks):
            if o is None:
                continue
            named = set(_ID.findall(json.dumps([o.get("detail"), o.get("value"), o.get("basis")], default=str)))
            if named & gone:
                picks[i] = (r, kind, None)
                gone.add(o["id"])
                changed = True
    chosen: List[Tuple[dict, str, bool]] = []
    n_fresh = 0
    for r, kind, o in picks:
        if o is not None:
            idmap[r["id"]] = o["id"]
            chosen.append((o, "obs" if o["id"].startswith("obs:") else "abs", True))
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
