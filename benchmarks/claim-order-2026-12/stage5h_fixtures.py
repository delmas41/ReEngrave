"""ROADMAP 2.378 stage 5h -- cut the REAL-PIXEL controls of `test_dynamic_own_ink_2_378_s5h.py` from the saved pages (test tooling; run by hand, never by the suite).

    python3 benchmarks/claim-order-2026-12/stage5h_fixtures.py --cache    # the page map of Brahms p5 (the one page of these not cached by stage 5); needs the master cell map: take the replay lock
    python3 benchmarks/claim-order-2026-12/stage5h_fixtures.py            # cut tools/omr/tests/data_dynamic_own_ink_2_378_s5h.json.gz from the caches

Same case format as `stage5_fixtures.py` (a window of a saved page: strokes with their ink masks, detector boxes, claim rows); the caches of Litolff p2 / p4 / p8 are stage 5's.
  ff_p5          Brahms p5, the `ff` whose rectangle runs over a notehead and its stem (Sean's crop 2026-12-03, `out/print/word-yields-touch/brahms_03_p5_...`)
  sf_p2          Litolff p2, an `sf` standing clear of the notes
  ff_p4          Litolff p4, an `ff` standing clear
  pp_p8          Litolff p8, a `pp` standing clear
  ff_crossbar_p8 Litolff p8, an `ff` whose crossbar touches a stem (the shelved rule gave the crossbar away)
  pp_crossbar_p8 Litolff p8, a `pp` whose two crossbars touch a stem
  line_p4        Litolff p4, a dynamic box whose only ink is a staff-line remnant (names no letter)
"""
from __future__ import annotations

import gzip
import importlib.util
import json
import pathlib
import pickle
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("stage5_fixtures", str(ROOT / "benchmarks" / "claim-order-2026-12" / "stage5_fixtures.py"))
S5 = importlib.util.module_from_spec(_spec)
sys.path.insert(0, str(ROOT))
_spec.loader.exec_module(S5)
OUT = ROOT / "tools" / "omr" / "tests" / "data_dynamic_own_ink_2_378_s5h.json.gz"

#: name -> (plate, page, the dynamic's rectangle as the page-wide pass filed it). The window is the rectangle plus 160 px on every side (about 10 staff spaces).
CASES = {
    "ff_p5": ("brahms", 5, (3733.0, 1117.0, 3845.0, 1280.0)),
    "sf_p2": ("litolff", 2, (1046.0, 3608.0, 1088.0, 3657.0)),
    "ff_p4": ("litolff", 4, (2041.0, 630.0, 2103.0, 674.0)),
    "pp_p8": ("litolff", 8, (1904.0, 930.0, 1965.0, 966.0)),
    "ff_crossbar_p8": ("litolff", 8, (1542.0, 2451.0, 1608.0, 2502.0)),
    "pp_crossbar_p8": ("litolff", 8, (1902.0, 784.0, 1962.0, 818.0)),
    "line_p4": ("litolff", 4, (1106.0, 2254.0, 1150.0, 2263.0)),
}
PAD = 160


def build_cache() -> None:
    S5.PAGES = (("brahms", 5),)
    S5.build_cache()


def cut() -> None:
    out = {}
    for name, (plate, page, rect) in CASES.items():
        win = (rect[0] - PAD, rect[1] - PAD, rect[2] + PAD, rect[3] + PAD)
        S5.CASES = {name: (plate, page, win, rect, {})}
        S5.PAGES = ((plate, page),)
        tmp = ROOT / "out" / ("_5h_" + name + ".json.gz")
        S5.OUT = tmp
        S5.cut()
        with gzip.open(tmp, "rt") as fh:
            out[name] = json.load(fh)[name]
        tmp.unlink()
    with gzip.open(OUT, "wt") as fh:
        json.dump(out, fh, separators=(",", ":"))
    print(OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    if "--cache" in sys.argv:
        build_cache()
    else:
        cut()
