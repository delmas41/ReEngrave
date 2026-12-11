"""Dev only (ROADMAP 2.407 r3): real-pixel controls for `tools/omr/tests/test_letter_split_from_beam_2_407r3.py`.

Crops of the Litolff page render and page canvas (`dump_canvas.py`, saved to out/2407/) round four beamed stems whose beam a dynamic touches, with each dynamic's
claim box, the OFF claim areas (what the record's word claims held), the note-mark detector boxes the claim spares, the stem's geometry and the page's beam measure,
read off the kept ON records of the 2.419 read (Litolff 2, 16: `scratchpad/l2419/readL`) and the 2.407 r2 read (Litolff 13: lane-report/2407r2).

usage: python3 make_fixture_2407r3.py SLIM_2_16 SLIM_13 GB_DIR   (slim records = claimed_area / beam_ink_at_stem / stroke / page_beam_ink rows; GB_DIR holds gb_<p>.json)
"""
import json
import pathlib
import sys

import numpy as np

OUT = pathlib.Path("tools/omr/tests/fixtures/letter_split_2_407r3")
CANV = pathlib.Path("out/2407")
SPARES = ("notehead", "flag", "rest", "accidental", "augmentationDot", "ledgerLine")
# (case, page, stem subject, end, the print / Sean, the claim box the dynamic pass files with: the record's word_box or area)
CASES = [
    ("ff_under_beam_16_1_1_2", 16, "glyph/16/1/1/2/375044", "bottom", "r8-lost eighth (2.419 crop: one beam, an ff touching its underside)", 1),
    ("sf_cuts_sloped_beam_2_1_9_5", 2, "glyph/2/1/9/5/375006", "bottom", "r8-lost eighth (2.419 crop: one sloped beam, the sf area holds its top rows)", 1),
    ("ff_spared_whole_16_1_7_2", 16, "glyph/16/1/7/2/375036", "bottom", "2.419 still wrong ON: an eighth written a 16th (one beam on the print, an ff fused under it)", 1),
    ("L13_13_1_8_8", 13, "glyph/13/1/8/8/375018", "bottom", "Sean 2.317 tile L11 glyph/13/1/8/8/2: 8th", 1),
]
# 16/1/7/2: OFF files no claim for this ff (every raw ink piece touches a head through the beam): the detector letter run box
RUN_BOX = {"ff_spared_whole_16_1_7_2": [884.0, 3142.0, 938.0, 3217.0]}


def load(p):
    z = np.load(CANV / ("canvas_litolff_%d.npz" % p))
    h, w = z["shape"]
    ink = np.unpackbits(z["bits"], axis=1)[:, :w].astype(bool)
    raw = np.unpackbits(z["raw"], axis=1)[:, :w].astype(bool)
    geo = json.loads((CANV / ("geo_litolff_%d.json" % p)).read_text())
    return ink, raw, geo


def main():
    slim = {2: json.load(open(sys.argv[1])), 16: None, 13: json.load(open(sys.argv[2]))}
    slim[16] = slim[2]
    gbd = pathlib.Path(sys.argv[3])
    OUT.mkdir(parents=True, exist_ok=True)
    arrays, doc = {}, {"what": __doc__.splitlines()[0], "cases": []}
    for name, p, subj, end, who, truth in CASES:
        rows = [o for o in slim[p] if o["subject"].split("/")[1] == str(p)]
        byid = {o["id"]: o for o in rows}
        ink, raw, geo = load(p)
        sp = geo["sp"]
        cen = next(o["detail"] for o in rows if o["quantity"] == "page_beam_ink" and o["value"] == "census")
        bis = next(o for o in rows if o["quantity"] == "beam_ink_at_stem" and o["subject"] == subj)
        st = byid[bis["detail"]["stroke_row"]]["detail"]
        _g, _p, sy, sf, m, _i = subj.split("/")
        by = {}
        for s in geo["staves"]:
            by.setdefault(s["sys"], []).append(s["i"])
        si = sorted(by[int(sy)])[int(sf)]
        cell = next(c for c in geo["cells"] if c["staff"] == si and c["measure"] == int(m))
        r, up = cell["rect"], cell["up"]
        b, e = st["stroke_box"], st["ends"]
        x0, x1 = r[0] + b[0] / up, r[0] + (b[0] + b[2]) / up
        yt, yb = r[1] + min(e[1], e[3]) / up, r[1] + max(e[1], e[3]) / up
        end_y = yt if end == "top" else yb
        # the dynamic whose box meets the stem's end
        claims = []
        for o in rows:
            d, v = o["detail"] or {}, o["value"]
            if o["quantity"] == "claimed_area" and d.get("owner") == "word" and d.get("unit") == "area" and o.get("frame") == "page" and d.get("source") == "dynamic_letters" \
                    and isinstance(v, list) and len(v) == 4 and all(isinstance(t, (int, float)) for t in v):
                box = d.get("word_box") or v
                if box[0] - 2 * sp < x1 and box[2] + 2 * sp > x0 and box[1] - 2 * sp < end_y and box[3] + 2 * sp > end_y:
                    claims.append(dict(area=[float(t) for t in v], word_box=d.get("word_box"), runs=d.get("letter_ink_runs")))
        run_box = RUN_BOX.get(name) or (claims[0]["word_box"] or claims[0]["area"])
        cx0, cx1 = int(min(run_box[0], x0) - 6 * sp), int(max(run_box[2], x1) + 6 * sp)
        cy0, cy1 = int(min(run_box[1], yt) - 3 * sp), int(max(run_box[3], yb) + 3 * sp)
        sl = (slice(cy0, cy1), slice(cx0, cx1))
        arrays[name + "_ink"] = np.packbits(ink[sl], axis=1)
        arrays[name + "_raw"] = np.packbits(raw[sl], axis=1)
        gb = json.load(open(gbd / ("gb_%d.json" % p)))
        spares = [([float(t) - (cx0 if k % 2 == 0 else cy0) for k, t in enumerate(bb)], str(n)) for n, bb in gb
                  if bb and str(n).startswith(SPARES) and bb[0] < cx1 and bb[2] > cx0 and bb[1] < cy1 and bb[3] > cy0]

        def rel(bx):
            return None if bx is None else [bx[0] - cx0, bx[1] - cy0, bx[2] - cx0, bx[3] - cy0]
        doc["cases"].append(dict(
            name=name, page=p, stem=subj, end=end, who=who, truth=truth, origin=[cx0, cy0], shape=[cy1 - cy0, cx1 - cx0], sp=sp,
            page_measure=dict(t=cen.get("t"), p=cen.get("p")), stem_x=[x0 - cx0, x1 - cx0], end_y=end_y - cy0, length_px=yb - yt,
            run_box=rel(run_box), off_claims=[dict(area=rel(c["area"]), word_box=rel(c["word_box"]),
                                                    r2_runs=[[y - cy0, a - cx0, b_ - cx0] for y, a, b_ in (c["runs"] or ())] if c["runs"] is not None else None)
                                               for c in claims] if name not in RUN_BOX else [],
            spares=spares))
        print(name, "crop", cx0, cy0, cx1 - cx0, cy1 - cy0, "claims", len(claims), "spares", len(spares))
    np.savez_compressed(OUT / "crops.npz", **arrays)
    (OUT / "controls.json").write_text(json.dumps(doc, indent=1))


if __name__ == "__main__":
    main()
