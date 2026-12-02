"""ROADMAP 2.378 stage 5 -- cut the REAL-PIXEL controls of `test_word_ink_2_378_s5.py` from the saved pages (test tooling; run by hand, never by the suite).

    python3 -m benchmarks.claim-order-2026-12.stage5_fixtures --cache      # build the page map of each page once (needs the master cell map; take the replay lock)
    python3 -m benchmarks.claim-order-2026-12.stage5_fixtures              # cut tools/omr/tests/data_word_ink_2_378_s5.json.gz from the caches

(the directory name has a hyphen: run it as `python3 benchmarks/claim-order-2026-12/stage5_fixtures.py ...` from the repo root.)

A case is a window of a saved page: the page strokes (with their ink masks) of the window, the detector boxes, the claim rows, and -- for the arc case -- the page
raster as the arc reader reads it. NO drawing of what we think the case is (CLAUDE rule 7): the pixels of marks Sean has named.
  legato   Brahms p21, Sean's arc tile 20 (one slur read as two where it touches the letters of `legato`)
  fag_p4   Litolff p4, the `Fag.` instrument name whose OCR box runs over bars 1-2; Sean 2026-12-01 gate_removes_r2_9 tiles 1, 2, 6 ("a half note")
  sempre_p8 Litolff p8, `sempre A` (the note read as a letter); the same sheet's tiles 3, 7 ("a half note")
  arco     Brahms p3, `arco`: a real word elsewhere
"""
from __future__ import annotations

import base64
import gzip
import json
import pathlib
import pickle
import sys
from typing import Any, Dict, List

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
CACHE = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.378-s5")
SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")
OUT = ROOT / "tools" / "omr" / "tests" / "data_word_ink_2_378_s5.json.gz"

PAGES = (("brahms", 21), ("litolff", 4), ("litolff", 8), ("brahms", 3))
#: name -> (plate, page, window x0 y0 x1 y1, the word's rectangle, the judged / named boxes). The `legato` window is a whole number of 55-px steps on every side: the page is read
#: in a frame reduced by 32/55 (Brahms p21), and a crop that is not a whole number of those steps resamples to a different raster than the page's own.
CASES = {
    "legato": ("brahms", 21, (3355, 4840, 4235, 5390), (3483.0, 5056.0, 3642.0, 5108.0), {}),
    "fag_p4": ("litolff", 4, (240, 780, 800, 1000), (265.0, 808.0, 721.0, 962.0),
               {"tile1": [619.59, 842.465, 646.56, 868.66], "tile2": [505.325, 842.62, 531.21, 859.98], "tile6": [625.0, 895.0, 649.0, 918.0]}),
    "sempre_p8": ("litolff", 8, (1580, 1200, 1900, 1345), (1613.0, 1247.0, 1871.0, 1330.0),
                  {"tile3": [1817.0, 1254.0, 1842.0, 1271.0], "tile7": [1620.0, 1256.0, 1643.0, 1276.0]}),
    "arco": ("brahms", 3, (1776, 3330, 2109, 3441), (1857.0, 3366.0, 1994.0, 3401.0), {}),
}


def build_cache() -> None:
    """The page map of each page from the master cells and the slice's boxes (stage 4b), once, plus what the arc reader needs. Heavy: take the replay lock."""
    from tools.omr.staged import barline_columns as BC, cell_map as CM, claim_order_replay as RP, gather as G, lane_report as LR, page_strokes as PS
    CACHE.mkdir(parents=True, exist_ok=True)
    for plate, page in PAGES:
        rec = LR.load_slices(SLICES / plate / ("p%d" % page))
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
        rows = [o for o in rec["observations"] if o.get("quantity") in ("claimed_area", "staff_extent")]
        strokes = []
        for i, st in enumerate(pm.strokes):
            m, mx, my = pm.masks[i]
            strokes.append(dict(i=i, kind=st.kind, box=[float(v) for v in st.box], length_sp=st.length_sp, thickness_sp=st.thickness_sp, end_steps=list(st.end_steps),
                                touches=[[int(j), c] for j, c in st.touches], component=st.component, hole_share=st.hole_share,
                                mask=np.packbits(m.astype(bool)), mshape=m.shape, mx=int(mx), my=int(my)))
        pkl = dict(plate=plate, page=page, scale=float(pm.scale), sp=float(pm.sp), strokes=strokes,
                   canvas=np.packbits(pm.assembly.canvas == 0), canvas_shape=pm.assembly.canvas.shape,
                   binary=np.packbits(pws.page.binary == 0), binary_shape=pws.page.binary.shape,
                   line_ys=[[float(y) for y in s.line_ys] for s in pws.staves], boxes=boxes, rows=rows)
        with open(CACHE / ("%s_p%d.pkl" % (plate, page)), "wb") as fh:
            pickle.dump(pkl, fh, protocol=4)
        print(plate, page, len(strokes), "strokes", flush=True)


def _unpack(bits, shape):
    return np.unpackbits(bits)[:shape[0] * shape[1]].reshape(shape).astype(bool)


def _pack(a: np.ndarray) -> str:
    return base64.b64encode(np.packbits(a.astype(bool)).tobytes()).decode()


def cut() -> None:
    out: Dict[str, Any] = {}
    for name, (plate, page, win, rect, named) in CASES.items():
        d = pickle.load(open(CACHE / ("%s_p%d.pkl" % (plate, page)), "rb"))
        x0, y0, x1, y1 = win
        strokes = []
        for s in d["strokes"]:
            bx, by, bw, bh = s["box"]
            if bx + bw >= x0 and bx <= x1 and by + bh >= y0 and by <= y1:
                m = _unpack(s["mask"], s["mshape"])
                strokes.append(dict(i=s["i"], kind=s["kind"], box=s["box"], length_sp=s["length_sp"], thickness_sp=s["thickness_sp"], end_steps=s["end_steps"],
                                    touches=s["touches"], mx=s["mx"], my=s["my"], shape=list(s["mshape"]), mask=_pack(m)))
        boxes = [[c, pb] for c, pb, _ck, _gi in d["boxes"] if pb[2] >= x0 and pb[0] <= x1 and pb[3] >= y0 and pb[1] <= y1]
        rows = []
        for r in d["rows"]:
            if r["quantity"] != "claimed_area" or "value" not in r:
                continue
            v = r["value"]
            if isinstance(v, list) and len(v) == 4 and all(isinstance(t, (int, float)) for t in v) and v[2] >= x0 and v[0] <= x1 and v[3] >= y0 and v[1] <= y1:
                dd = r.get("detail") or {}
                rows.append(dict(value=v, detail={k: dd.get(k) for k in ("owner", "unit", "standing", "source", "text", "space_page_px", "scope", "cell") if k in dd}))
        starts = []
        with open(SLICES / plate / ("p%d" % page) / "observations.jsonl") as fh:           # the staves' left ends (an instrument name stands left of them)
            for line in fh:
                if '"staff_extent"' in line:
                    r = json.loads(line)
                    if r.get("quantity") == "staff_extent" and r["subject"].startswith("staff/%d/0/" % page):
                        starts.append(float(r["value"][0]))
        case = dict(plate=plate, page=page, window=list(win), rect=list(rect), named=named, n_strokes=len(d["strokes"]), scale=d["scale"], sp=d["sp"], strokes=strokes,
                    boxes=boxes, rows=rows, staff_start=min(starts) if starts else None)
        if name == "legato":
            ya, yb = int(y0), int(y1)
            xa, xb = int(x0), int(x1)
            case["canvas"] = _pack(_unpack(d["canvas"], d["canvas_shape"])[ya:yb, xa:xb])
            case["binary"] = _pack(_unpack(d["binary"], d["binary_shape"])[ya:yb, xa:xb])
            case["shape"] = [yb - ya, xb - xa]
            case["line_ys"] = [ly for ly in d["line_ys"] if ly[0] >= ya and ly[-1] <= yb]        # only WHOLE staves: a staff cut by the crop edge reads differently (measured: one run instead of two)
        out[name] = case
    with gzip.open(OUT, "wt") as fh:
        json.dump(out, fh, separators=(",", ":"))
    print(OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    if "--cache" in sys.argv:
        build_cache()
    else:
        cut()
