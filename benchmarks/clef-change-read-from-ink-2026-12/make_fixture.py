"""ROADMAP 2.453 -- cut the real-pixel controls of `tools/omr/tests/test_clef_change_from_ink_2_453.py` from the pipeline's own page binary
(the master cell map, `cell_map.load_prepared`; no detector run). Each place: the staff's ink from 3 spaces above its top line to 3 below its
bottom line, 5 spaces left to 7 right of the place (packed bits), its five lines and staff space in crop pixels. Each page with an F place
also stores the page's own F templates (`clef_pagewide.f_templates` over the page's clef-sized `clefF` detector boxes of the 20261210-night
record, which the night extraction `boxes.json` lists).

    python3 benchmarks/clef-change-read-from-ink-2026-12/make_fixture.py BOXES_BRAHMS.json BOXES_LITOLFF.json OUT.npz
"""
import json, sys
import numpy as np
from tools.omr.staged import cell_map as CM, clef_pagewide as CP, claims as CL
from tools.omr.staged.gather import _system_local, _spacing

PDF = {"litolff": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
# (name, plate, page, system, staff, x page px, what it is -- the print, our look; Sean has not judged these)
PLACES = [
    ("f_brahms_p3_s0_st3", "brahms", 3, 0, 3, 4365, "F", "bass clef after rests, a quarter rest's tail crossing its curve (cause 1)"),
    ("f_brahms_p6_s1_st3", "brahms", 6, 1, 3, 1142, "F", "bass clef, its dots touching a natural (cause 1)"),
    ("f_brahms_p8_s1_st3", "brahms", 8, 1, 3, 2528, "F", "bass clef, its dots touching the next chord (cause 1)"),
    ("f_brahms_p11_s1_st3", "brahms", 11, 1, 3, 3309, "F", "bass clef before a chord (cause 1)"),
    ("f_brahms_p19_s0_st12", "brahms", 19, 0, 12, 2502, "F", "cello bass clef before a flat (cause 1)"),
    ("f_brahms_p2_s1_st12", "brahms", 2, 1, 12, 3127, "F", "cello bass clef, box at 0.37, dot fill near its cut (cause 2)"),
    ("f_brahms_p4_s1_st3", "brahms", 4, 1, 3, 4033, "F", "bass clef, clefF box 0.86, dot fill near its cut (cause 2)"),
    ("not_brahms_p23_s0_st10", "brahms", 23, 0, 10, 4833, "notF", "a sharp and a dotted note (the highest Brahms non-clef fit)"),
    ("not_brahms_p8_s1_st8", "brahms", 8, 1, 8, 801, "notF", "a note and its dot by the line's start"),
    ("not_brahms_p0_s0_st8", "brahms", 0, 0, 8, 5435, "notF", "the 9/8 time signature"),
    ("not_brahms_p8_s0_st3", "brahms", 8, 0, 3, 3701, "notF", "a flat and a chord of seconds on a stem"),
    ("not_brahms_p3_s0_st10", "brahms", 3, 0, 10, 5149, "notF", "a chord pair on stems"),
    ("not_brahms_p3_s0_st3_barline", "brahms", 3, 0, 3, 4440, "notF", "the barline just after the p3 bass clef"),
    ("not_litolff_p8_s0_st0", "litolff", 8, 0, 0, 1923, "notF", "a note and its dot (the highest Litolff non-clef fit)"),
    ("not_litolff_p8_s1_st0", "litolff", 8, 1, 0, 1000, "notF", "a note and its dot"),
    ("not_litolff_p9_s1_st9", "litolff", 9, 1, 9, 766, "notF", "a quarter rest"),
    ("not_litolff_p15_s1_st6", "litolff", 15, 1, 6, 2266, "notF", "a quarter rest"),
    ("c_brahms_p3_s0_st3", "brahms", 3, 0, 3, 4764, "C", "tenor clef with 'piu f' under it and the next chord fused to its bowls (cause 3)"),
    ("c_brahms_p3_s0_st12", "brahms", 3, 0, 12, 4773, "C", "tenor clef with 'piu f' under it (cause 3)"),
    ("g_brahms_p26_s1_st5", "brahms", 26, 1, 5, 4012, "G", "a horn's small treble clef inside the line (cause 4); clefG box [4012,5165,4079,5320]"),
    ("g_brahms_p9_s0_st9", "brahms", 9, 0, 9, 1101, "G", "a viola's small treble clef inside the line (found by the probe, not in 2.451's ten)"),
]
G_BOXES = {"g_brahms_p26_s1_st5": [4012.0, 5165.0, 4079.0, 5320.0], "g_brahms_p9_s0_st9": [1100.8, 2779.6, 1160.1, 2932.6]}


def main(bra, lit, out):
    boxes = {"brahms": json.load(open(bra))["boxes"], "litolff": json.load(open(lit))["boxes"]}
    arrays, meta = {}, {}
    pages = sorted({(pl, p) for _n, pl, p, *_r in PLACES})
    for pl, p in pages:
        (pws, cells), = CM.load_prepared(PDF[pl], [p])
        ink = CP._ink(pws.page.binary)
        local = _system_local(pws.staves)
        staves = {local[s.staff_index]: s for s in pws.staves if s.staff_index in local}
        per = []
        for (s, li), st in staves.items():
            fb = [b["bbox"] for b in boxes[pl] if b["cls"] == "clefF" and b["subject"].split("/")[1:4] == [str(p), str(s), str(li)]
                  and CL.is_clef_box("clefF", b["bbox"], _spacing(st))]
            per.append(([float(v) for v in st.line_ys], _spacing(st), fb))
        T = CP.f_templates(ink, per)
        tk = "templates_%s_p%d" % (pl, p)
        ts = []
        for i, t in enumerate(T):
            if t.get("whole") is None:
                continue
            k = "%s_%d" % (tk, i)
            arrays[k] = np.packbits(t["whole"].astype(bool).ravel())
            arrays[k + "_body"] = np.packbits(t["mask"].astype(bool).ravel())
            ts.append({"key": k, "shape": list(t["whole"].shape), "body_shape": list(t["mask"].shape), "sp": t["sp"],
                       "dy_line": t["dy_line"], "dx_to_dots": t["dx_to_dots"], "whole_dot_left": t["whole_dot_left"], "body_width": t["body_width"]})
        meta[tk] = ts
        for name, pl2, p2, s, li, x, kind, what in PLACES:
            if (pl2, p2) != (pl, p):
                continue
            st = staves[(s, li)]
            sp = _spacing(st)
            L = [float(v) for v in st.line_ys]
            y0, y1 = int(L[0] - 3 * sp), int(L[4] + 3 * sp)
            x0, x1 = int(x - 5 * sp), int(x + 7 * sp)
            crop = ink[y0:y1, x0:x1]
            arrays[name] = np.packbits(crop.ravel())
            meta[name] = {"plate": pl, "page": p, "system": s, "staff": li, "x_page": x, "origin": [x0, y0], "shape": list(crop.shape),
                          "lines": [v - y0 for v in L], "sp": sp, "kind": kind, "what": what, "templates": tk, "x": x - x0}
            if name in G_BOXES:
                b = G_BOXES[name]
                meta[name]["g_box"] = [b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0]
    np.savez_compressed(out, meta=json.dumps(meta), **arrays)
    print(out, len(arrays))


if __name__ == "__main__":
    main(*sys.argv[1:4])
