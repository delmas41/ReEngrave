"""Dev (ROADMAP 2.423, STAGED GATHER `beam_ink`): gather ONE page through ADJUDICATE with the page beam pass wrapped, and save what the pass saw:
the band-ink inputs (canvas, render, claimed, letters, slashes), every earlier claim's ink BY OWNER (the owners the pass sets aside and those it does
not), the page measure, and every stem end with its full reading (`read_end`, not compacted: the sides' outer_joins / reach / one_stem).

usage: python3 benchmarks/beams-on-the-page-2026-12/dev/dump_2423.py PLATE PAGE OUTDIR
"""
import json
import os
import pathlib
import sys

import numpy as np

from tools.omr.staged import beam_ink as BI
from tools.omr.staged.lane_report import PLATES, LIB, RECORDS

plate, page_i, outd = sys.argv[1], int(sys.argv[2]), pathlib.Path(sys.argv[3])
outd.mkdir(parents=True, exist_ok=True)
cap = {}
_prep = BI.prepare


def prep(ink, sp, claimed=None, raw=None, t=None, letters=None, slashes=None):
    pg = _prep(ink, sp, claimed, raw=raw, t=t, letters=letters, slashes=slashes)
    if raw is not None:
        cap.update(ink=ink, raw=raw, claimed=claimed, letters=letters, slashes=slashes, sp=sp, t=t, page=pg)
    return pg


BI.prepare = prep
_se = BI.stem_ends


def se(log, cells, local):
    got = _se(log, cells, local)
    cap["ends"] = [(str(r.subject), r.id, b) for r, b in got]
    return got


BI.stem_ends = se


def owner_masks(log, sub, page_map, shape):
    """Every page-wide claim's ink by owner (all owners, the head / stem / beam / flag ones included), page px; and the owners' claims that name no
    page strokes (their area)."""
    from tools.omr.staged.record import Q, Scope
    scale = float(getattr(page_map, "scale", 1.0) or 1.0)
    masks = getattr(page_map, "masks", None) or []
    by = {}
    areas = []
    for r in log.rows(Q.CLAIMED_AREA, sub, scope=Scope.SELF_AND_DESCENDANTS):
        d = r.detail or {}
        owner = str(d.get("owner") or "?")
        ps = d.get("page_strokes") or ()
        if not ps:
            oi = d.get("own_ink")
            if isinstance(oi, dict) and oi.get("page_strokes"):
                ps = oi.get("page_strokes")
        if not ps:
            areas.append(dict(owner=owner, subject=str(r.subject), value=r.value if isinstance(r.value, (list, tuple)) else None,
                              frame=getattr(r, "frame", "")))
            continue
        m_out = by.setdefault(owner, np.zeros(shape, dtype=bool))
        for o in ps:
            try:
                o = int(o[0]) if isinstance(o, (list, tuple)) else int(o)
            except (TypeError, ValueError, IndexError):
                continue
            if not (0 <= o < len(masks)):
                continue
            m, x0, y0 = masks[o]
            h, w = m.shape
            py0, py1 = max(0, int(np.floor(y0 / scale))), min(shape[0], int(np.ceil((y0 + h) / scale)))
            px0, px1 = max(0, int(np.floor(x0 / scale))), min(shape[1], int(np.ceil((x0 + w) / scale)))
            if py1 <= py0 or px1 <= px0:
                continue
            yy = np.clip(((np.arange(py0, py1) + 0.5) * scale - y0).astype(int), 0, h - 1)
            xx = np.clip(((np.arange(px0, px1) + 0.5) * scale - x0).astype(int), 0, w - 1)
            m_out[py0:py1, px0:px1] |= m[np.ix_(yy, xx)].astype(bool)
    return by, areas


def jsonable(v):
    if isinstance(v, dict):
        return {str(k): jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [jsonable(x) for x in v]
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return float(v)
    if isinstance(v, np.bool_):
        return bool(v)
    return v


_g = BI.gather_beam_ink


def g(log, pws, cells, local, page_map, **k):
    res = _g(log, pws, cells, local, page_map, **k)
    pg = cap["page"]
    from tools.omr.staged import record as R
    shape = cap["ink"].shape
    by, areas = owner_masks(log, R.page(page_i), page_map, shape)
    ends = []
    for subj, rid, (x0, x1, yt, yb) in cap["ends"]:
        val = {}
        for end, y in (("top", yt), ("bottom", yb)):
            val[end] = jsonable(BI.read_end(pg, x0, x1, y, end, length_px=yb - yt))
        ends.append(dict(subject=subj, row=rid, stem=[x0, x1, yt, yb], read=val))
    pk = lambda a: np.packbits(np.asarray(a, dtype=bool), axis=1)
    arrs = dict(shape=np.array(shape), ink=pk(cap["ink"]), raw=pk(cap["raw"]), claimed=pk(cap["claimed"]), letters=pk(cap["letters"]),
                slashes=pk(cap["slashes"]))
    for o, m in by.items():
        arrs["own_" + o] = pk(m)
    np.savez_compressed(outd / ("page_%s_%d.npz" % (plate, page_i)), **arrs)
    (outd / ("page_%s_%d.json" % (plate, page_i))).write_text(json.dumps(dict(sp=cap["sp"], t=pg.t, p=pg.p, t0=cap["t"], measured=jsonable(pg.measured),
                                                                             owners=sorted(by), areas=areas, ends=ends)))
    print("DUMPED", len(ends), "ends; owners", sorted(by), flush=True)
    return res


BI.gather_beam_ink = g
os.environ.setdefault("OMR_DETECTOR_CACHE", str(RECORDS / "detector-cache"))
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
from tools.omr.staged.__main__ import main  # noqa: E402

sys.exit(main([str(LIB / PLATES[plate]["pdf"]), "--pages", str(page_i), "--dpi", "600", "--weights", "auto", "--route-weights",
               "--cell-map", str(RECORDS / "cell-maps"), "--through", "adjudicate", "--out", str(outd / ("rec_%s_%d.json" % (plate, page_i)))]))
