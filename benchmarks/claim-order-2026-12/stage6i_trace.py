"""ROADMAP 2.378 stage 6i, part 1 -- WHY a re-read of one saved page differs from the saved rows for the clef and page-arc groups (Litolff p4).

    python3 benchmarks/claim-order-2026-12/stage6i_trace.py PLATE PAGE OUTJSON

One process, one page, TEST TOOLING (decides nothing, files nothing, reads a saved slice and the master cell map). It runs the replay's own header pass twice on the SAME page:
  A  as the replay does it (`claim_order_replay.reread`'s way: the stroke maps built from the master cells as they stand);
  B  as `gather()` does it: the page map built first, the slur trace RUN and its erase applied to the cells' staff-erased raster, THEN the stroke maps, then the same pass.
Each is compared with the saved rows by the replay's own `_compare`; the rows that differ are printed with the fields that differ, per group. If B is equal where A is not, the
fault is the one the replay's docstring names (the arc erase the replay does not reproduce), and nothing else.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def main() -> int:
    plate, page, outp = sys.argv[1], int(sys.argv[2]), pathlib.Path(sys.argv[3])
    os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
    from tools.omr.staged import claim_order_replay as RP
    from tools.omr.staged import cell_map as CM
    from tools.omr.staged import gather as G
    from tools.omr.staged import header_ink as HI
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged import barline_columns as BCOL
    from tools.omr.staged import page_strokes as PST
    from tools.omr.staged import arcs_system as AS
    from tools.omr.staged.record import Log
    from tools.omr.staged.review import rerun as RR
    root = RP.pick_slices(plate, page)
    rec = LR.load_slices(root / plate / ("p%d" % page))
    rec["verdicts"] = []
    pdf = LR.LIB / LR.PLATES[plate]["pdf"]
    [(pws, cells)] = CM.load_prepared(pdf, [page])
    local = G._system_local(pws.staves)
    detections = RP.detections_from_rows(rec, cells, local)
    shape = getattr(getattr(getattr(pws, "page", None), "binary", None), "shape", None)
    page_map = PST.map_page(pws, cells, local, detections, BCOL.fit_columns(pws) or None)
    HI.attach(pws, page_map)
    has_seed = any(o.get("quantity") == "clef_seed" for o in rec["observations"] + rec["abstentions"])
    result = {}

    def variant(name: str) -> None:
        scratch = Log()
        stroke_cells = G.gather_stroke_map(scratch, cells, local, detections=detections, page_shape=shape, page_map=None)
        log_a, _ = RR.rebuild_gather(rec)
        before = RP._row_set(log_a)
        RP.run_pass(log_a, pws, cells, local, detections, stroke_cells, with_seed=has_seed, page_map=page_map)
        pairs = sorted({RP._key(r) for r in RP._rows(log_a) if r["id"] not in before})
        drop = set(pairs)
        keep = {k: [r for r in rec[k] if RP._key(r) not in drop] for k in ("observations", "abstentions")}
        old = {k: [r for r in rec[k] if RP._key(r) in drop] for k in ("observations", "abstentions")}
        log_b, _ = RR.rebuild_gather({"observations": keep["observations"], "abstentions": keep["abstentions"], "verdicts": []})
        RP.run_pass(log_b, pws, cells, local, detections, stroke_cells, with_seed=has_seed, page_map=page_map)
        fresh = RP._as_saved(log_b.to_json())
        new = list(fresh["observations"]) + list(fresh["abstentions"])
        rep = RP._compare(pairs, old, new)
        # the rows that differ, field by field, with a few of the stroke ids named
        details = {}
        for pair in pairs:
            key = "%s:%s:%s" % pair
            if rep["pairs"][key]["equal"]:
                continue
            orows = {RP._norm(r): r for r in old["observations"] + old["abstentions"] if RP._key(r) == pair}
            nrows = {RP._norm(r): r for r in new if RP._key(r) == pair}
            only_old = [orows[k] for k in orows if k not in nrows]
            only_new = [nrows[k] for k in nrows if k not in orows]
            items = []
            for r in only_old[:6]:
                cands = [c for c in only_new if c["subject"] == r["subject"]]
                item = dict(subject=r["subject"], saved_value=str(r.get("value"))[:200], saved_detail_keys=sorted((r.get("detail") or {}))[:20])
                if cands:
                    item["diff"] = [[a, str(b)[:300], str(c)[:300]] for a, b, c in RP._diff({k: r.get(k) for k in ("value", "detail", "score")}, {k: cands[0].get(k) for k in ("value", "detail", "score")})]
                else:
                    item["no_fresh_row_for_subject"] = True
                items.append(item)
            details[key] = dict(old=len(orows), new=len(nrows), n_only_old=len(only_old), n_only_new=len(only_new), examples=items)
        result[name] = dict(all_equal=rep["all_equal"], pairs={k: dict(old=v["old"], new=v["new"], equal=v["equal"]) for k, v in rep["pairs"].items()}, details=details)

    t0 = time.time()
    variant("A_replay_as_is")
    # B: what gather() does before the stroke maps: the slur trace, its erase on the cells' staff-erased raster
    erase_scratch = Log()
    summary = AS.gather_system_arcs(erase_scratch, pws, cells, local, detections, progress=False, page_map=page_map)
    result["erase_summary"] = {k: (v if isinstance(v, (int, float, str)) else str(v)[:200]) for k, v in (summary or {}).items()}
    variant("B_after_the_arc_erase")
    result["seconds"] = round(time.time() - t0, 1)
    outp.write_text(json.dumps(result, indent=1, default=str))
    for name in ("A_replay_as_is", "B_after_the_arc_erase"):
        r = result[name]
        print(name, "ALL EQUAL" if r["all_equal"] else "NOT equal: " + ", ".join(k for k, v in r["pairs"].items() if not v["equal"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
