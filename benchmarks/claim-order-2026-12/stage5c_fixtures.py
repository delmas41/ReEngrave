"""ROADMAP 2.378 stage 5c -- cut the REAL-PIXEL controls of `test_word_ink_2_378_s5c.py` for the metronome note (test tooling; run by hand, never by the suite).

    python3 benchmarks/claim-order-2026-12/stage5c_fixtures.py --cache   # build Litolff p1's page map once from the landing run's saved record (CV only; take the replay lock)
    python3 benchmarks/claim-order-2026-12/stage5c_fixtures.py           # cut tools/omr/tests/data_word_ink_2_378_s5c.json.gz from the cache

The `Fag.` control of stage 5c reuses stage 5's fixture (`data_word_ink_2_378_s5.json.gz`, `fag_p4`): those are the real pixels of Sean's tile 2.

  metronome_p1  Litolff p1, `Allegro con brio  (half note) = 108`: the word's rectangle, the detector's head box, the page strokes of the window. `symbol` = the strokes the LETTERS rule
                REFUSED in the real landing-run row (`own_ink.refused`: a stemmed head `notehead_with_a_stem` and the stem) -- read from the record, not from the rule under test.
  beamed_p1     the first real beamed pair of eighths on the same page, handed as if it were a metronome note: the control that the symbol is never a beam.
"""
from __future__ import annotations

import base64
import gzip
import json
import pathlib
import pickle
import sys
from typing import Any, Dict

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
CACHE = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.378-s5c/litolff_p1.pkl")
OUT = ROOT / "tools" / "omr" / "tests" / "data_word_ink_2_378_s5c.json.gz"
LANDING_RECORD = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a517bbe7a278d23eb/out/lane-report/land-on/subset/work/litolff.on.gathered.record.json")
RECT = (822.0, 1066.0, 1388.0, 1111.0)
WINDOW = (1150, 1030, 1420, 1140)


def build_cache() -> None:
    import os
    from tools.omr.staged import barline_columns as BC, cell_map as CM, claim_order_replay as RP, gather as G, lane_report as LR, page_strokes as PS
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    rec = json.load(open(LANDING_RECORD))["record"]
    plate, page = "litolff", 1
    [(pws, cells)] = CM.load_prepared(LR.LIB / LR.PLATES[plate]["pdf"], [page])
    local = G._system_local(pws.staves)
    det = RP.detections_from_rows(rec, cells, local)
    pm = PS.map_page(pws, cells, local, det, BC.fit_columns(pws))
    boxes = []
    for ck, ds in det.items():
        for gi, d in enumerate(ds):
            pb = G._page_box(d.cell, d)
            if pb is not None:
                boxes.append((str(d.smufl_name), [float(v) for v in pb], ck, gi))
    rows = [o for o in rec["observations"] if o.get("quantity") in ("claimed_area", "staff_extent") and (o["subject"].startswith("system/1/") or o["subject"].startswith("staff/1/"))]
    strokes = []
    for i, st in enumerate(pm.strokes):
        m, mx, my = pm.masks[i]
        strokes.append(dict(i=i, kind=st.kind, box=[float(v) for v in st.box], length_sp=st.length_sp, thickness_sp=st.thickness_sp, end_steps=list(st.end_steps),
                            touches=[[int(j), c] for j, c in st.touches], mask=np.packbits(m.astype(bool)), mshape=m.shape, mx=int(mx), my=int(my)))
    with open(CACHE, "wb") as fh:
        pickle.dump(dict(plate=plate, page=page, scale=float(pm.scale), sp=float(pm.sp), strokes=strokes, boxes=boxes, rows=rows), fh, protocol=4)
    print("built", len(strokes), "strokes", flush=True)


def _unpack(bits, shape):
    return np.unpackbits(bits)[:shape[0] * shape[1]].reshape(shape).astype(bool)


def _pack(a: np.ndarray) -> str:
    return base64.b64encode(np.packbits(a.astype(bool)).tobytes()).decode()


def _window(d: Dict[str, Any], win, rect, named, extra) -> Dict[str, Any]:
    x0, y0, x1, y1 = win
    strokes = []
    for s in d["strokes"]:
        bx, by, bw, bh = s["box"]
        if bx + bw >= x0 and bx <= x1 and by + bh >= y0 and by <= y1:
            strokes.append(dict(i=s["i"], kind=s["kind"], box=s["box"], length_sp=s["length_sp"], thickness_sp=s["thickness_sp"], end_steps=s["end_steps"], touches=s["touches"],
                                mx=s["mx"], my=s["my"], shape=list(s["mshape"]), mask=_pack(_unpack(s["mask"], s["mshape"]))))
    boxes = [[c, pb] for c, pb, _ck, _gi in d["boxes"] if pb[2] >= x0 and pb[0] <= x1 and pb[3] >= y0 and pb[1] <= y1]
    rows = []
    for r in d["rows"]:
        if r["quantity"] != "claimed_area" or "value" not in r:
            continue
        v = r["value"]
        if isinstance(v, list) and len(v) == 4 and all(isinstance(t, (int, float)) for t in v) and v[2] >= x0 and v[0] <= x1 and v[3] >= y0 and v[1] <= y1:
            dd = r.get("detail") or {}
            rows.append(dict(value=v, detail={k: dd.get(k) for k in ("owner", "unit", "standing", "source", "text", "space_page_px", "scope", "cell") if k in dd}))
    starts = [float(r["value"][0]) for r in d["rows"] if r["quantity"] == "staff_extent"]
    return dict(plate=d["plate"], page=d["page"], window=list(win), rect=list(rect), named=named, n_strokes=len(d["strokes"]), scale=d["scale"], sp=d["sp"], strokes=strokes,
                boxes=boxes, rows=rows, staff_start=min(starts) if starts else None, **extra)


def cut() -> None:
    d = pickle.load(open(CACHE, "rb"))
    rec = json.load(open(LANDING_RECORD))["record"]
    row = next(o for o in rec["observations"] if o["quantity"] == "claimed_area" and o["reader"] == "cv_page_claims" and o["value"] == list(RECT))
    refused = row["detail"]["own_ink"]["refused"]
    symbol = sorted(set(refused.get("notehead_with_a_stem", [])) | set(refused.get("stem", [])))
    note = row["detail"]["metronome_note"]
    by_i = {s["i"]: s for s in d["strokes"]}
    for i in symbol:
        assert i in by_i, "stroke %d of the landing run is not in the rebuilt page map: the ids moved" % i
    not_symbol = sorted(s["i"] for s in d["strokes"]
                        if WINDOW[0] <= s["box"][0] <= WINDOW[2] and s["box"][1] >= 1103 and s["box"][1] <= WINDOW[3] and s["i"] not in symbol)
    out = {"metronome_p1": _window(d, WINDOW, RECT, {"head": note}, dict(symbol=symbol, not_symbol=not_symbol))}
    # the first real beamed pair on the page: a beam touching two stems, a stem touching a head blob
    sp = d["sp"]
    for s in sorted(d["strokes"], key=lambda s: s["i"]):
        if s["kind"] != "horizontal" or s["thickness_sp"] < 0.4 or s["length_sp"] < 2.5:
            continue
        stems = [by_i[j] for j, _c in s["touches"] if j in by_i and by_i[j]["kind"] == "vertical" and by_i[j]["length_sp"] >= 2.4]
        if len(stems) < 2:
            continue
        stem = stems[0]
        heads = [by_i[j] for j, _c in stem["touches"] if j in by_i and by_i[j]["kind"] in ("blob", "ellipse") and by_i[j]["i"] != s["i"]]
        if not heads:
            continue
        h = heads[0]
        hb = [h["box"][0] - 2.0, h["box"][1] - 2.0, h["box"][0] + h["box"][2] + 2.0, h["box"][1] + h["box"][3] + 2.0]
        x0, y0 = min(s["box"][0], stem["box"][0], h["box"][0]), min(s["box"][1], stem["box"][1], h["box"][1])
        x1 = max(s["box"][0] + s["box"][2], stem["box"][0] + stem["box"][2], h["box"][0] + h["box"][2])
        y1 = max(s["box"][1] + s["box"][3], stem["box"][1] + stem["box"][3], h["box"][1] + h["box"][3])
        win = (int(x0) - 40, int(y0) - 40, int(x1) + 40, int(y1) + 40)
        out["beamed_p1"] = _window(d, win, (x0 - 5, y0 - 5, x1 + 5, y1 + 5), {}, dict(head_box=hb, beam=s["i"], stem=stem["i"], head=h["i"]))
        break
    assert "beamed_p1" in out, "no beamed pair found on the page"
    with gzip.open(OUT, "wt") as fh:
        json.dump(out, fh)
    print("wrote", OUT, {k: (len(v["strokes"]), v.get("symbol")) for k, v in out.items()})


if __name__ == "__main__":
    build_cache() if "--cache" in sys.argv else cut()
