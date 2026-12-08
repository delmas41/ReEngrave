"""ROADMAP 2.378 stage 6l -- cut the REAL case for the barline-first control from the saved Brahms p8 page.

    python3 benchmarks/claim-order-2026-12/stage6l_fixture.py [SLICE_DIR] [OUT.json]

The case is Sean's ruling on the page stroke 4151 (Brahms page 8, system 1, staff 5, bar 9): the detector drew a `timeSig4` box (`glyph/8/1/5/9/1`) on the ink of the barline that
closes bar 9, and a quarter rest (`glyph/8/1/5/9/3`) was written beside it. Sean: "Part of a barline - not a rest". With the time-signature box ranked above the barline's own claim
the stroke is CONTESTED; with the barline first it is the barline's.

What is kept (the rest of the page's 37,000 rows are not read by the settle of this stroke): every row of cell 8/1/5/9 (the strokes, the boxes, the ink) and the filed claim areas
(`claimed_area`) of system 8/1 and staff 8/1/5 -- the barline's own claims among them. A row that names a row not kept is dropped (the replay refuses a dangling id), repeated until
none does. Nothing is edited; the pixels' consequences (every stroke row, every box) are the saved page's own.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SLICE = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.378-slices-20261203/brahms/p8"
CELL = "8/1/5/9"


def keep(r: dict) -> bool:
    sj = r["subject"]
    kind = sj.split("/")[0]
    if kind in ("glyph", "cell"):
        return "/".join(sj.split("/")[1:5]) == CELL
    if kind in ("system", "staff"):
        return r["quantity"] == "claimed_area" and (sj.startswith("system/8/1") or sj.startswith("staff/8/1/5"))
    return False


def main() -> int:
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged.review import rerun as RR
    rec = LR.load_slices(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else SLICE))
    rec["verdicts"] = []
    rec["observations"] = [r for r in rec["observations"] if keep(r)]
    rec["abstentions"] = [r for r in rec["abstentions"] if keep(r)]
    dropped = 0
    while True:
        try:
            RR.rebuild_gather(rec)
            break
        except RR.DanglingRowId as ex:
            rid = re.match(r"row ((?:obs|abs):\d+)", str(ex)).group(1)
            dropped += 1
            rec["observations"] = [r for r in rec["observations"] if r["id"] != rid]
            rec["abstentions"] = [r for r in rec["abstentions"] if r["id"] != rid]
    out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else ROOT / "tools/omr/tests/fixtures/barline_first_brahms_p8.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"about": __doc__.strip().splitlines()[0], "page": 8, "page_stroke": 4151, "cell": CELL,
                               "observations": rec["observations"], "abstentions": rec["abstentions"]}, separators=(",", ":")))
    print("rows %d obs + %d abs, dropped %d dangling, %d bytes -> %s" % (len(rec["observations"]), len(rec["abstentions"]), dropped, out.stat().st_size, out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
