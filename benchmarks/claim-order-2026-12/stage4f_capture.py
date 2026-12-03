"""ROADMAP 2.378 stage 4f: capture what the key object's reader is handed and what it finds, for chosen staves of one saved page, flag state from the environment. READS ONLY.

    BENCH_REREAD=1 [OMR_HEADER_OWN_INK=1] python3 benchmarks/claim-order-2026-12/stage4f_capture.py litolff 2 OUTDIR TAG sys:staff [sys:staff ...]

Wraps (never edits) `key_object.find_object`, `header_ink.attach` and `cell_map.load_prepared`, runs the header re-read exactly as `claim_order replay` does and writes, per staff:
  `<TAG>_<plate>_p<page>_s<sys>_st<staff>_look.png`   the staff's own header, page pixels, enlarged, with ONE thin box on each key slot the key object found (and nothing else);
  `<TAG>_<plate>_p<page>_s<sys>_st<staff>_reader.png` the raster the key reader was handed (the same window, no box): flag ON shows what is set aside;
  `<TAG>_<plate>_p<page>_s<sys>_st<staff>.json`       slots (page-px boxes, centres), the clef's and the key's named page strokes (box, ink px, and how much of each lies where)."""
import json
import os
import pathlib
import sys

import numpy as np

from tools.omr.staged import lane_report as LR
from tools.omr.staged import claim_order_bench as B
from tools.omr.staged import claim_order_replay as RP
from tools.omr.staged import cell_map as CM
from tools.omr.staged import gather as G
from tools.omr.staged import header_ink as HI
from tools.omr.staged import key_object as KO

ZOOM = 5
CAP = {"calls": [], "pws": None, "page_map": None}


def main(argv):
    from PIL import Image, ImageDraw
    plate, page, outd, tag = argv[0], int(argv[1]), pathlib.Path(argv[2]), argv[3]
    want = [tuple(int(v) for v in a.split(":")) for a in argv[4:]]
    outd.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")

    real_find, real_attach, real_load = KO.find_object, HI.attach, CM.load_prepared

    def find(binary, staves, **kw):
        res = real_find(binary, staves, **kw)
        CAP["calls"].append(dict(binary=binary, staves=[dict(s) for s in staves], res=res))
        return res

    def attach(pws, page_map):
        CAP["page_map"] = page_map
        return real_attach(pws, page_map)

    def load(*a, **k):
        got = real_load(*a, **k)
        CAP["pws"] = got[0][0]
        return got

    KO.find_object, HI.attach, CM.load_prepared = find, attach, load
    rec = LR.load_slices(B.SLICES / plate / ("p%d" % page))
    rec["verdicts"] = []
    os.environ["BENCH_REREAD_FLAGS"] = json.dumps([k for k in ("OMR_HEADER_OWN_INK",) if os.environ.get(k)])
    RP.reread(rec, plate, page)
    pws = CAP["pws"]
    pm = CAP["page_map"]
    local = G._system_local(pws.staves)
    by_lines = {round(float(list(st.line_ys)[0]), 1): (local.get(st.staff_index), st) for st in pws.staves}
    rgb = Image.fromarray(pws.page.rgb).convert("RGB")
    # the LAST call per system is the re-read the pass kept (pass A and pass B both call it)
    last = {}
    for c in CAP["calls"]:
        for s in c["staves"]:
            last[round(float(s["lines"][0]), 1)] = (c, s)
    for (sy, li) in want:
        hit = [(k, v) for k, v in by_lines.items() if v[0] == (sy, li)]
        if not hit or hit[0][0] not in last:
            print("no key-object call for", sy, li)
            continue
        k0, (loc, st) = hit[0]
        c, s = last[k0]
        obj = c["res"]["by_staff"][s["key"]]
        ly = [float(v) for v in s["lines"]]
        sp = float(s["spacing"])
        x0 = int(s["x_start"] - 2.5 * sp)
        x1 = int(s["x_hi"] + 1.0 * sp)
        y0 = int(ly[0] - 3.0 * sp)
        y1 = int(ly[4] + 3.0 * sp)
        crop = rgb.crop((x0, y0, x1, y1)).resize(((x1 - x0) * ZOOM, (y1 - y0) * ZOOM), Image.NEAREST)
        dr = ImageDraw.Draw(crop)
        slots = []
        for p in obj["pieces"]:
            slots.append({q: (round(float(v), 1) if isinstance(v, (int, float)) else v) for q, v in p.items() if q in ("x0", "y0", "x1", "y1", "cx", "src", "fill")})
            dr.rectangle([(p["x0"] - x0) * ZOOM, (p["y0"] - y0) * ZOOM, (p["x1"] - x0) * ZOOM, (p["y1"] - y0) * ZOOM], outline=(220, 40, 40), width=1)
        stem = "%s_%s_p%d_s%d_st%d" % (tag, plate, page, sy, li)
        crop.save(outd / (stem + "_look.png"))
        b = np.asarray(c["binary"])
        rd = Image.fromarray(np.ascontiguousarray(b[y0:y1, x0:x1]).astype(np.uint8)).convert("RGB").resize(((x1 - x0) * ZOOM, (y1 - y0) * ZOOM), Image.NEAREST)
        rd.save(outd / (stem + "_reader.png"))
        strokes = {}
        if pm is not None:
            from tools.omr.staged import record as R
            for i, stk in enumerate(pm.strokes):
                bx = [float(v) for v in stk.box]
                if bx[0] + bx[2] >= x0 and bx[0] <= x1 and bx[1] + bx[3] >= y0 and bx[1] <= y1:
                    m, mx, my = pm.masks[i]
                    ys, xs = np.nonzero(m)
                    sc = float(pm.scale)
                    px = (mx + xs + 0.5) / sc
                    strokes[i] = dict(box=[round(v, 1) for v in (bx[0], bx[1], bx[0] + bx[2], bx[1] + bx[3])], kind=getattr(stk, "kind", None), ink=int(xs.size),
                                      x_ink_range=[round(float(px.min()), 1), round(float(px.max()), 1)] if xs.size else None)
                    if xs.size and px.min() < float(s["x_start"]) + 30 and px.max() > float(s["x_start"]) - 30 and xs.size > 100:
                        # ink per page column near the clef's edge, and how much of it is off the staff-line bands (the line's own thickness is not the mark's)
                        py = (my + ys + 0.5) / sc
                        thick = 0.2 * sp
                        online = np.zeros(px.shape, bool)
                        for yl in ly:
                            online |= np.abs(py - yl) <= thick
                        prof = {}
                        for xv in range(int(float(s["x_start"]) - 30), int(float(s["x_start"]) + 30)):
                            sel = (np.floor(px) == xv)
                            prof[xv] = [int(sel.sum()), int((sel & ~online).sum())]
                        strokes[i]["profile_all_vs_off_line"] = prof
        out = dict(plate=plate, page=page, system=sy, staff=li, flag=os.environ.get("OMR_HEADER_OWN_INK"), window_page_px=[x0, y0, x1, y1], zoom=ZOOM, space_px=sp,
                   x_start=float(s["x_start"]), x_hi=float(s["x_hi"]), lines=ly, slots=slots, own_slots=obj["own_slots"], extra_pieces=obj.get("extra_pieces"),
                   system_counts=c["res"]["counts"], system_N=c["res"]["N"], strokes_in_window=strokes)
        (outd / (stem + ".json")).write_text(json.dumps(out, indent=1, default=str))
        print("wrote", stem, "slots", len(slots))


if __name__ == "__main__":
    main(sys.argv[1:])
