"""ROADMAP 2.472 -- cut the real-pixel control of `tools/omr/tests/test_bass_clef_at_line_start_2_472.py`: Brahms p22 s1 staff 9 (a cello's
bass clef at the start of a line, the system barline's ragged edge touching it), from the pipeline's own page binary (`render_page`, the
same binary the gather reads). Packed bits; lines and sp are the record's (`staff_lines` of 20261213-night: 6696 6721 6750 6776 6805).

    python3 benchmarks/clef-change-read-from-ink-2026-12/make_fixture_2472.py OUT.npz
"""
import json, sys
import numpy as np
from tools.omr.preprocessing import render_page
from tools.omr.staged import clef_pagewide as CP

PDF = "/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"
LINES, SP = [6696.0, 6721.0, 6750.0, 6776.0, 6805.0], 27.25
X0, X1, Y0, Y1 = 590, 2090, 6540, 6960


def main(out):
    ink = CP._ink(render_page(PDF, 22).binary)
    crop = ink[Y0:Y1, X0:X1]
    meta = {"shape": list(crop.shape), "sp": SP, "lines": [v - Y0 for v in LINES],
            "place": [675.525 - X0, LINES[0] - 2.5 * SP - Y0, 779.875 - X0, LINES[-1] + 2.5 * SP - Y0],
            "what": "Brahms p22 s1 staff 9, cello bass clef at the line's start; the barline's ragged edge touches its left side (our look; the print)"}
    np.savez_compressed(out, bass_p22_s1_st9=np.packbits(crop), meta=np.array(json.dumps(meta)))


if __name__ == "__main__":
    main(sys.argv[1])
