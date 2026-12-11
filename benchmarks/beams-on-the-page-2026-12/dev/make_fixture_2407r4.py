"""Dev only (ROADMAP 2.407 r4): real-pixel controls for `tools/omr/tests/test_stem_own_end_2_407r4.py`.

Crops of the Litolff page render and page canvas (`dump_canvas.py`, out/2407/ of the r3 worktree) round stem ends, with the letter ink the r3 ON read's dynamic
claims saved (`letter_ink_runs`), each stem's geometry (its `Q.STROKE` row brought to page px), the page's beam measure, and the r3 ON record's reading at that end.

usage: python3 make_fixture_2407r4.py CANVAS_DIR SLIM_R3_ON   (slim = claimed_area / beam_ink_at_stem / stroke / page_beam_ink rows of pages 2, 13, 16)
"""
import json
import pathlib
import sys

import numpy as np

OUT = pathlib.Path("tools/omr/tests/fixtures/stem_own_end_2_407r4")
# (case, page, stem subject, end, who says, truth beams at that end or None (a stem end that must not move))
CASES = [
    ("ff_under_13_1_1_8", 13, "glyph/13/1/1/8/375026", "bottom", "r3 lost eighth 13/1/1/8/{0,7}: the middle stem of a 3-note group, one beam on the print, an ff hung under it", 1),
    ("ff_under_13_1_8_8", 13, "glyph/13/1/8/8/375031", "bottom", "r3 lost eighth 13/1/8/8/{1,15}: the middle stem of a 3-note group, one beam on the print, an ff hung under it", 1),
    ("ff_over_13_1_4_8", 13, "glyph/13/1/4/8/375026", "top", "agent's look at the print: an up stem's one beam with an ff printed on it (not judged)", 1),
    ("L13_13_1_8_8", 13, "glyph/13/1/8/8/375018", "bottom", "Sean 2.317 tile L11 glyph/13/1/8/8/2: 8th (guard)", 1),
    ("r8_ff_under_16_1_1_2", 16, "glyph/16/1/1/2/375044", "bottom", "r8-lost eighth (2.419: one beam, an ff touching its underside)", 1),
    ("plain_13_1_1_8_left", 13, "glyph/13/1/1/8/375014", "bottom", "the first stem of the r3 group: its beam, nothing past it", None),
    ("plain_13_1_1_8_right", 13, "glyph/13/1/1/8/375030", "bottom", "the last stem of the r3 group: its beam, nothing past it", None),
    ("plain_13_0_8_3", 13, "glyph/13/0/8/3/375020", "top", "an up stem a staff line's remnant fattens a row past a band (a looser walk moved it 2.6 sp)", None),
    ("plain_13_0_5_3", 13, "glyph/13/0/5/3/375011", "top", "an up stem whose middle a band meets with a fillet (a looser walk moved it 2.8 sp)", None),
]


def load(d, p):
    z = np.load(d / ("canvas_litolff_%d.npz" % p))
    h, w = z["shape"]
    ink = np.unpackbits(z["bits"], axis=1)[:, :w].astype(bool)
    raw = np.unpackbits(z["raw"], axis=1)[:, :w].astype(bool)
    geo = json.loads((d / ("geo_litolff_%d.json" % p)).read_text())
    return ink, raw, geo


def main():
    cdir = pathlib.Path(sys.argv[1])
    slim = json.load(open(sys.argv[2]))
    OUT.mkdir(parents=True, exist_ok=True)
    arrays, doc = {}, {"what": __doc__.splitlines()[0], "cases": []}
    pages = {}
    for name, p, subj, end, who, truth in CASES:
        if p not in pages:
            ink, raw, geo = load(cdir, p)
            let = np.zeros(ink.shape, bool)
            for o in slim:
                if o["quantity"] == "claimed_area" and int(o["subject"].split("/")[1]) == p:
                    for y, a, b in (o["detail"] or {}).get("letter_ink_runs") or ():
                        let[y, max(0, a):b] = True
            pages[p] = (ink, raw, geo, let & ink)
        ink, raw, geo, let = pages[p]
        sp = geo["sp"]
        rows = [o for o in slim if int(o["subject"].split("/")[1]) == p]
        byid = {o["id"]: o for o in rows}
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
        cx0, cx1 = int(x0 - 8 * sp), int(x1 + 8 * sp)
        cy0, cy1 = int(yt - 4 * sp), int(yb + 4 * sp)
        sl = (slice(cy0, cy1), slice(cx0, cx1))
        for k, a in (("_ink", ink), ("_raw", raw), ("_let", let)):
            arrays[name + k] = np.packbits(a[sl], axis=1)
        rec = bis["value"][end]
        doc["cases"].append(dict(
            name=name, page=p, stem=subj, end=end, who=who, truth=truth, origin=[cx0, cy0], shape=[cy1 - cy0, cx1 - cx0], sp=sp,
            page_measure=dict(t=cen.get("t"), p=cen.get("p")), stem_x=[x0 - cx0, x1 - cx0], end_y=end_y - cy0, length_px=yb - yt,
            r3_record={k: rec.get(k) for k in ("state", "certain", "possible", "why")} | {"tip_y": rec.get("tip_y") - cy0}))
        print(name, "crop", cx0, cy0, cx1 - cx0, cy1 - cy0, "r3", rec["state"], rec["certain"], rec["possible"], rec["tip_y"])
    np.savez_compressed(OUT / "crops.npz", **arrays)
    (OUT / "controls.json").write_text(json.dumps(doc, indent=1))


if __name__ == "__main__":
    main()
