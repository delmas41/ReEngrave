"""ROADMAP 2.378 stage 4b -- THE ONE-MINUTE PAGE REPLAY: re-read ONLY the page-wide header pass of ONE saved page, then hand the result to the bench.

    python3 -m tools.omr.staged.claim_order replay PLATE PAGE [--env NAME=VALUE ...] [--out DIR] [--cap N]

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
    # ROADMAP 2.378 stage 6c (flag OMR_BRACKET_OWN_INK, default OFF): the bracket step stands right after the barline in the plan under the flag (`page_pass.step_reader`) and is not in the plan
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


# ── the command ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

def run_replay(plate: str, page: int, env: Dict[str, str], out: pathlib.Path, cap: int, moves: Sequence[Tuple[str, str, str]] = ()) -> int:
    from . import claim_order_bench as B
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
    lines = ["THE REPLAY (stage 4b): header pass re-read on %s p%d; control and arms" % (plate, page)] + ctl + note + [""] + lines
    (out / "summary.txt").write_text("\n".join(lines) + "\n")
    (out / "summary.json").write_text(json.dumps(dict(plate=plate, page=page, runs=runs, comparisons=cmps), indent=1, default=str))
    print("\n".join(lines))
    print("\noutputs: %s" % out)
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="claim_order replay", description="re-read the page-wide header pass of ONE saved page and replay it through the bench")
    ap.add_argument("plate", choices=sorted(("brahms", "litolff")))
    ap.add_argument("page", type=int)
    ap.add_argument("--env", action="append", default=[], metavar="NAME=VALUE", help="set for the changed arm's process (repeat)")
    ap.add_argument("--out", default=None)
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
    return run_replay(a.plate, a.page, env, out, a.cap, moves)


if __name__ == "__main__":
    sys.exit(main())
