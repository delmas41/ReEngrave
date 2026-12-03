"""ROADMAP 2.378 stage 5b -- cut the REAL-PIXEL controls of `test_word_yields_touch_2_378_s5b.py` from the saved pages (test tooling; run by hand, never by the suite).

    python3 benchmarks/claim-order-2026-12/stage5b_fixtures.py cut      # builds each page's stroke map once (heavy: take the replay lock) -> tools/omr/tests/data_word_yields_touch_2_378_s5b.npz

A case is a window of a saved page: the page strokes (with their ink masks) of the window, the detector's note-part boxes, the word's rectangle. NO drawing of what we think the case
is (CLAUDE rule 7): the pixels of marks Sean looked at on `out/print/word-touches-note/touching-1.png` and `touching-2.png` (the tile numbers below are those sheets' own; the key
beside them names plate, page, text and rectangle), plus the `cr` of `cresc.` (Litolff p2, claim tile 2.288 r1 #10) and words that stand clear.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

W = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(W))
sys.path.insert(0, str(W / "benchmarks" / "claim-order-2026-12"))
import word_touch as WT  # noqa: E402

OUT = W / "tools" / "omr" / "tests" / "data_word_yields_touch_2_378_s5b.npz"
KEY = W / "out" / "print" / "word-touches-note" / "key.json"
PROBE = W / "benchmarks" / "claim-order-2026-12" / "stage5b" / "probe"

#: name -> the claim rectangle [x0, y0, x1, y1] (page px) of a mark in the saved slice of (plate, page), and what is expected there; filled from `stage5b/probe` and the tile key
CASES: dict = {}
try:
    CASES = json.loads((pathlib.Path(__file__).parent / "stage5b" / "cases.json").read_text())
except FileNotFoundError:
    pass


def cut() -> None:
    from tools.omr.staged import cell_map as CM, gather as G, lane_report as LR, page_strokes as PST, barline_columns as BCOL, record as R, word_ink as WI
    from tools.omr.staged.claim_order_replay import detections_from_rows
    by_page: dict = {}
    for name, c in CASES.items():
        by_page.setdefault((c["plate"], c["page"]), []).append((name, c))
    arrays: dict = {}
    meta: dict = {}
    for (plate, page), cs in sorted(by_page.items()):
        obs = [json.loads(l) for l in open(WT.SLICES / plate / ("p%d" % page) / "observations.jsonl")]
        [(pws, cells)] = CM.load_prepared(LR.LIB / LR.PLATES[plate]["pdf"], [page])
        local = G._system_local(pws.staves)
        det = detections_from_rows({"observations": obs}, cells, local)
        pm = PST.map_page(pws, cells, local, det, BCOL.fit_columns(pws) or None)
        boxes = WT.page_boxes(cells, local, det, R)
        b = WI._boxes(pm)
        held = [[float(v) for v in o["value"]] for o in obs if o.get("quantity") == "claimed_area" and (o.get("detail") or {}).get("owner") in WI.HELD_OWNERS
                and (o.get("detail") or {}).get("unit") == "area" and (o.get("detail") or {}).get("standing", "READ") == "READ"
                and isinstance(o.get("value"), (list, tuple)) and len(o["value"]) == 4]
        sp = float(pm.sp)
        for name, c in cs:
            x0, y0, x1, y1 = c["rect"]
            pad = 4.0 * sp
            win = (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
            ids = set(int(i) for i in np.nonzero((b[:, 2] >= win[0]) & (b[:, 0] <= win[2]) & (b[:, 3] >= win[1]) & (b[:, 1] <= win[3]))[0])
            for _hop in (1, 2):                                                  # the strokes these touch, and the ones those touch (a stem's far end is a head or a beam), so each is a real stroke
                for i in list(ids):
                    for j, _c in pm.strokes[i].touches or ():
                        ids.add(int(j))
                    for j in WI._touching(pm, i):
                        ids.add(int(j))
            strokes = []
            for i in sorted(ids):
                st = pm.strokes[i]
                m, mx, my = pm.masks[i]
                arrays["%s__m%d" % (name, i)] = np.packbits(np.asarray(m, bool))
                strokes.append(dict(i=i, kind=st.kind, box=[float(v) for v in st.box], length_sp=st.length_sp, thickness_sp=st.thickness_sp, sagitta_sp=(None if st.sagitta_sp is None else float(st.sagitta_sp)), end_steps=list(st.end_steps or (0.0, 0.0)),
                                    touches=[[int(j), float(cc)] for j, cc in (st.touches or ())], shape=list(m.shape), mx=int(mx), my=int(my)))
            def _near(bx):
                return any(bx[2] >= b[i, 0] and bx[0] <= b[i, 2] and bx[3] >= b[i, 1] and bx[1] <= b[i, 3] for i in ids)
            nb = [[n, [float(v) for v in bx]] for n, bx, _s in boxes if n.startswith(WI.NOTE_PART_CLASSES) and _near(bx)]
            nb_all = [[n, [float(v) for v in bx]] for n, bx, _s in boxes if n.startswith(WI.SPARES) and bx[2] >= win[0] and bx[0] <= win[2] and bx[3] >= win[1] and bx[1] <= win[3]]
            meta[name] = dict(c, n_strokes=len(pm.strokes), scale=float(pm.scale), sp=sp, strokes=strokes, parts=nb, notes=nb_all,
                              held=[h for h in held if h[2] >= win[0] and h[0] <= win[2] and h[3] >= win[1] and h[1] <= win[3]])
            print(name, plate, page, len(strokes), "strokes", flush=True)
    arrays["meta"] = np.frombuffer(json.dumps(meta).encode(), np.uint8)
    np.savez_compressed(OUT, **arrays)
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    if sys.argv[1] == "cut":
        cut()
