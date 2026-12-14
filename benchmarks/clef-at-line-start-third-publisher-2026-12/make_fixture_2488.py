"""ROADMAP 2.488 -- cut the real-pixel controls of `tools/omr/tests/test_c_clef_bar_in_its_box_2_488.py` from the pipeline's own page
binary (`render_page`, the binary the gather reads): Simrock (Dvorak 9) p4 s0, the line-start clefs of staff 12 (an alto clef the reader
refused and the by-ink reader then read BASS, written plain), staff 7 (an alto clef read today) and staff 11 (a treble clef), each with
its C-clef / G-clef detector box and lines of the 2.479 confirming gather (`sim4-on`, grid ON). Packed bits.

    python3 benchmarks/clef-at-line-start-third-publisher-2026-12/make_fixture_2488.py OUT.npz
"""
import json, sys
import numpy as np
from tools.omr.preprocessing import render_page
from tools.omr.staged import clef_pagewide as CP

PDF = "/Users/seanjohnson/Desktop/ReEngrave/library/editions/dvorak/symphony-9-op95/dvorak--symphony-9-op95--simrock-1894--imslp405834.pdf"
X0, X1 = 870, 1180
# name: (lines, C-clef or G-clef box (page px, sim4-on glyph boxes), what the print shows -- our look)
PLACES = {
    "alto_refused_st12": ([5297, 5321, 5347, 5372, 5397], [960.16, 5294.41, 1025.48, 5399.31], "clefCAlto",
                          "alto clef; thin bar beside the thick one too faint to keep; read bass today"),
    "alto_read_st7": ([3640, 3665, 3691, 3716, 3741], [955.2, 3637.3, 1020.9, 3743.0], "clefCAlto", "alto clef, read alto today"),
    "treble_st11": ([4974, 4999, 5025, 5051, 5076], [957.5, 4938.2, 1026.3, 5120.4], "clefG", "treble clef, read treble today"),
}


def main(out):
    ink = CP._ink(render_page(PDF, 4).binary)
    arrays, meta = {}, {}
    for name, (lines, box, cls, what) in PLACES.items():
        sp = (lines[4] - lines[0]) / 4.0
        y0, y1 = int(lines[0] - 4 * sp), int(lines[4] + 4 * sp)
        crop = ink[y0:y1, X0:X1]
        arrays[name] = np.packbits(crop)
        meta[name] = {"shape": list(crop.shape), "sp": sp, "lines": [v - y0 for v in lines],
                      "box": [box[0] - X0, box[1] - y0, box[2] - X0, box[3] - y0], "cls": cls, "what": what}
    np.savez_compressed(out, meta=np.array(json.dumps(meta)), **arrays)


if __name__ == "__main__":
    main(sys.argv[1])
