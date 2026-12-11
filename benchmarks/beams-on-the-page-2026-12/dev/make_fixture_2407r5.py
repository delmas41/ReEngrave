"""Dev only (ROADMAP 2.407 r5): real-pixel controls for `tools/omr/tests/test_no_paper_past_the_beam_2_407r5.py`.

Crops of the Litolff page render and page canvas (`dump_canvas.py`, out/2407/ of the r3 worktree) round stem ends, with the letter ink the r4 ON read's dynamic
claims saved (`letter_ink_runs`), each stem's geometry (its `Q.STROKE` row brought to page px), the page's beam measure, and the r4 ON record's reading at that end.

usage: python3 make_fixture_2407r5.py CANVAS_DIR SLIM_R4_ON   (slim = claimed_area / beam_ink_at_stem / stroke / page_beam_ink rows of pages 2, 13, 16)
"""
import json
import pathlib
import sys

import numpy as np

OUT = pathlib.Path("tools/omr/tests/fixtures/no_paper_past_the_beam_2_407r5")
# (case, page, stem subject, end, who says, truth beams at that end or None (a stem end that must not move))
CASES = [
    ("group_2_0_1_5_mid", 2, "glyph/2/0/1/5/375030", "bottom", "r4 lost beamed group 2/0/1/5 (three eighths written flagged): the middle down stem, an ff's hook a hair under the beam's corner; one beam on the print", 1),
    ("group_2_0_1_5_left", 2, "glyph/2/0/1/5/375010", "bottom", "the same group's first down stem: its beam, read either way", 1),
    ("group_2_0_1_5_right", 2, "glyph/2/0/1/5/375036", "bottom", "the same group's last down stem: its beam, read either way", 1),
    ("judged_2_0_3_1_0", 2, "glyph/2/0/3/1/375024", "top", "Sean rhythm-leftovers-review glyph/2/0/3/1/0: Eighth (r4 judged right->narrowed; a p's bowl two rows over the beam)", 1),
    ("p_fused_13_1_4_5", 13, "glyph/13/1/4/5/375006", "bottom", "agent's look at the print: one beam on a staff line, a p fused into the beam's band past the stem (not judged)", 1),
    ("keep_13_0_1_3", 13, "glyph/13/0/1/3/375002", "top", "a sloped beam's edge: the tip moves along it, the two beams it reads stay (not judged)", 2),
    ("keep_narrowed_13_0_1_1", 13, "glyph/13/0/1/1/375011", "top", "a reading open between one and two beams that stays open (not judged)", None),
    ("barline_2_0_8_4", 2, "glyph/2/0/8/4/375000", "bottom", "the cell's left-edge stroke, a barline the canvas carved to a pixel: its end never moves", None),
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
            r4_record={k: rec.get(k) for k in ("state", "certain", "possible", "why")} | {"tip_y": rec.get("tip_y") - cy0}))
        print(name, "crop", cx0, cy0, cx1 - cx0, cy1 - cy0, "r4", rec["state"], rec["certain"], rec["possible"], rec["tip_y"])
    np.savez_compressed(OUT / "crops.npz", **arrays)
    (OUT / "controls.json").write_text(json.dumps(doc, indent=1))


if __name__ == "__main__":
    main()
