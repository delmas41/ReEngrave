"""ROADMAP 2.535 -- a page gather with the cell grid moved, WITHOUT editing product code (STAGED, GATHER).

    CROPSHIFT_DX=1 python3 benchmarks/crop-shift-fragility-2026-12/shifted_gather.py <the usual tools.omr.staged args>

DX: wraps `measure_extractor._measure_x_boundaries` (the one place the system's barline x become the cell grid): every
interior barline edge moves by DX px; the system's left edge (median staff x_start) and right edge (max x_end) stay.
NO DY ARM: a cell's y0 / y1 are computed inline in `_build_measure_cell` from `staff.top_y` / `bottom_y`, which are
properties of `staff.line_ys`; moving them moves the stored line rows with them (the grid would lie about the pixels), so
there is no one place to wrap cleanly and the vertical arm is skipped. DX unset (or 0): nothing is wrapped (BASE).
Then runs `tools.omr.staged` as `python -m` would.
"""
import os
import pathlib
import runpy
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

DX = int(os.environ.get("CROPSHIFT_DX", "0") or 0)

from tools.omr import measure_extractor as ME  # noqa: E402

_N = {"x_calls": 0, "x_moved": 0}

if DX:
    _orig_xb = ME._measure_x_boundaries

    def _shifted_xb(barlines, staves, *, counts=None):
        b = _orig_xb(barlines, staves, counts=counts)
        _N["x_calls"] += 1
        if len(b) < 2:
            return b
        lo, hi = b[0][0], b[-1][1]
        out = []
        for x0, x1 in b:
            nx0 = x0 if x0 == lo else x0 + DX
            nx1 = x1 if x1 == hi else x1 + DX
            _N["x_moved"] += (nx0 != x0) + (nx1 != x1)
            out.append((nx0, nx1))
        return out

    ME._measure_x_boundaries = _shifted_xb

def _say():
    sys.stderr.write("cropshift: DX=%d %s\n" % (DX, _N))


import atexit  # noqa: E402
atexit.register(_say)

sys.argv[0] = "tools.omr.staged"
runpy.run_module("tools.omr.staged", run_name="__main__", alter_sys=True)
