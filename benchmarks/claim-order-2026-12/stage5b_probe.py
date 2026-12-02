"""ROADMAP 2.378 stage 5b -- WHICH WORDS AND DYNAMICS GIVE UP INK THAT TOUCHES A NOTE (look-and-count over the saved one-page slices; no replay, no gather).

    python3 benchmarks/claim-order-2026-12/stage5b_probe.py PLATE PAGE OUTDIR      # one page -> OUTDIR/yield-<plate>-p<N>.json
    python3 benchmarks/claim-order-2026-12/stage5b_probe.py summary OUTDIR         # the counts, from those files

For every `claimed_area` row of owner `word` the saved slice holds (a direction word, an instrument name, a dynamic's letters) it runs the SAME pure functions
`gather.gather_page_claims` calls, `word_ink.name_letters` with the rule off and on (a word) and `word_ink.yield_touch` (a dynamic), on the page stroke map the
replay builds, and says which page strokes the mark held and which it gives up, to which kind of note part, at what contact. The marks that touch are the ones
`word_touch.py` counted (the 144 of "Words touching notes").
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

W = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(W))
sys.path.insert(0, str(W / "benchmarks" / "claim-order-2026-12"))
import word_touch as WT  # noqa: E402


def probe_page(plate: str, page: int, out: pathlib.Path) -> dict:
    from tools.omr.staged import cell_map as CM, gather as G, lane_report as LR, page_strokes as PST, barline_columns as BCOL, record as R, word_ink as WI
    from tools.omr.staged.claim_order_replay import detections_from_rows
    obs = [json.loads(l) for l in open(WT.SLICES / plate / ("p%d" % page) / "observations.jsonl")]
    [(pws, cells)] = CM.load_prepared(LR.LIB / LR.PLATES[plate]["pdf"], [page])
    local = G._system_local(pws.staves)
    det = detections_from_rows({"observations": obs}, cells, local)
    pm = PST.map_page(pws, cells, local, det, BCOL.fit_columns(pws) or None)
    sp = float(pm.sp)
    boxes = WT.page_boxes(cells, local, det, R)
    notes_all = [(n, bx) for n, bx, _s in boxes if n.startswith(WI.SPARES)]
    parts = [(n, bx) for n, bx, _s in boxes if n.startswith(WI.NOTE_PART_CLASSES)]
    held = [[float(v) for v in o["value"]] for o in obs if o.get("quantity") == "claimed_area" and (o.get("detail") or {}).get("owner") in WI.HELD_OWNERS
            and (o.get("detail") or {}).get("unit") == "area" and (o.get("detail") or {}).get("standing", "READ") == "READ"
            and isinstance(o.get("value"), (list, tuple)) and len(o["value"]) == 4]
    held_off, held_on = {}, {}
    rows = []
    for o in obs:
        d = o.get("detail") or {}
        if o.get("quantity") != "claimed_area" or d.get("owner") != "word" or d.get("unit") != "area" or d.get("standing", "READ") != "READ":
            continue
        src = d.get("source")
        rect = [float(v) for v in o["value"]]
        row = dict(plate=plate, page=page, source=src, text=d.get("text"), rect=rect, subject=o["subject"])
        if src in WI.SOURCES:
            sysi = int(o["subject"].split("/")[2])
            clip = None
            if src == "margin_label":
                starts = [float(st.x_start) - 0.3 * sp for st in pws.staves if local.get(st.staff_index, (None,))[0] == sysi and hasattr(st, "x_start")]
                clip = min(starts) if starts else None
            off = WI.name_letters(pm, rect, sp, notes=notes_all, held_rects=held, held_strokes=held_off, clip_right=clip)
            on = WI.name_letters(pm, rect, sp, notes=notes_all, held_rects=held, held_strokes=held_on, clip_right=clip, note_parts=parts)
            for i in off["named"]:
                held_off.setdefault(i, src)
            for i in on["named"]:
                held_on.setdefault(i, src)
            row.update(kind="word", named_off=off["named"], named_on=on["named"], yielded=on["yielded"], gave_up=sorted(set(off["named"]) - set(on["named"])))
        elif src == "dynamic_letters":
            yt = WI.yield_touch(pm, rect, sp, parts)
            row.update(kind="dynamic", yielded=yt["yielded"], gave_up=yt["page_strokes"])
        else:
            continue
        b = WI._boxes(pm)
        row["gave_up_boxes"] = [[round(float(v)) for v in b[i]] for i in row["gave_up"]]
        row["gave_up_to"] = [[round(float(v)) for v in b[y[2]]] for y in row["yielded"]]
        rows.append(row)
    (out / ("yield-%s-p%d.json" % (plate, page))).write_text(json.dumps(rows))
    return dict(plate=plate, page=page, rows=len(rows), gave=sum(1 for r in rows if r["gave_up"]))


def summary(out: pathlib.Path) -> None:
    tot = {}
    for f in sorted(out.glob("yield-*.json")):
        for r in json.loads(f.read_text()):
            k = (r["plate"], r["kind"])
            t = tot.setdefault(k, dict(marks=0, give_up=0, strokes=0, by_part={}))
            t["marks"] += 1
            if r["gave_up"]:
                t["give_up"] += 1
                t["strokes"] += len(r["gave_up"])
                for y in r["yielded"]:
                    t["by_part"][y[1]] = t["by_part"].get(y[1], 0) + 1
    for k, t in sorted(tot.items()):
        print(k, t)


if __name__ == "__main__":
    if sys.argv[1] == "summary":
        summary(pathlib.Path(sys.argv[2]))
    else:
        t = time.time()
        o = pathlib.Path(sys.argv[3])
        o.mkdir(parents=True, exist_ok=True)
        print(probe_page(sys.argv[1], int(sys.argv[2]), o), "%.0fs" % (time.time() - t), flush=True)
