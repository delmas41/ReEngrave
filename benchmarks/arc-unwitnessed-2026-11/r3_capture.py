"""ROADMAP 2.369 r3 -- capture the page binder's REAL inputs for named runs (one saved page, re-adjudicated), for the controls of
`tools/omr/tests/test_arc_own_end_2_369r3.py`. Reading only.

    OMR_...=1 python3 benchmarks/arc-unwitnessed-2026-11/r3_capture.py PLATE PAGE OUT.json X0,X1[;X0,X1...]

A run is named by its traced extent's left and right x (page px, within 3 px; `X0,X1`): run ids are renumbered on every replay. Saved per run: the curve
detail the binder reads (`d`), the staff's heads (+ stem tips) with ADJUDICATE's `usable` answer for each, `end_pitch`, `alt`, the unread ink list,
the facing ends of the staff's other runs, `ink_ends`, and the binder's own answer on this tree.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")

from tools.omr.staged import page_arc_bind as PB  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged.review import rerun as RR  # noqa: E402

SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices")


def main(plate: str, page: int, out: pathlib.Path, corners) -> None:
    got = []
    orig = PB.closest_binder

    def spy(others, cells=None, ink_ends=True):
        inner = orig(others, cells, ink_ends=ink_ends)

        def binder(heads, sp, usable, end_pitch, alt, d, unread=None):
            res = inner(heads, sp, usable, end_pitch, alt, d, unread)
            xl, xr = float(d.get("x_left_ext", d["x_left_page"])), float(d.get("x_right_ext", d["x_right_page"]))
            for cx, cy in corners:
                if abs(xl - cx) <= 3 and abs(xr - cy) <= 3:
                    got.append(dict(corner=[cx, cy], d=d, heads=heads, usable={h["key"]: bool(usable(h["key"])) for h in heads},
                                    end_pitch=end_pitch, alt=alt, unread=unread, others=others, ink_ends=ink_ends, sp=sp, answer=res))
            return res
        return binder

    PB.closest_binder = spy
    rec = LR.load_slices(SLICES / plate / ("p%d" % page))
    rec["verdicts"] = []
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    out.write_text(json.dumps(got, default=str))
    print("captured %d binder calls" % len(got))


if __name__ == "__main__":
    cs = [tuple(float(v) for v in c.split(",")) for c in sys.argv[4].split(";")]
    main(sys.argv[1], int(sys.argv[2]), pathlib.Path(sys.argv[3]), cs)
