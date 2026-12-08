"""ROADMAP 2.378 stage 6k -- the page proof's one-page gather, with a READ-ONLY probe on the running ledger.

    OMR_HAIRPIN_PAGE_INK=0|1  S6K_PROBE=/path/probe.json  python3 benchmarks/claim-order-2026-12/stage6k_proof_main.py <the `python3 -m tools.omr.staged` arguments>

It runs `tools.omr.staged.__main__.main` unchanged. The only addition: the driver's `CALLS` for the clef (the first header step) and the direction words (the word step) are wrapped to
write down, before they run, what the running ledger holds and which steps have filed (`GatherLedger.summary()`), and the probe is written at the end. The wrapper calls the real step
and returns what it returned; it changes no row. (Nothing in the pipeline reads the ledger: this is the only reader, and it is this file.)
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.omr.staged import page_pass as PP  # noqa: E402

PROBE = {"early_flag": os.environ.get("OMR_HAIRPIN_PAGE_INK", ""), "ledger_early": os.environ.get(PP.ENV_EARLY, "(default)"), "at": {}}


def _wrap(step):
    real = PP.CALLS[step]

    def f(c):
        led = getattr(c.pws, PP.LEDGER_ATTR, None)
        PROBE["at"].setdefault(step, []).append(None if led is None else led.summary())
        return real(c)
    PP.CALLS[step] = f


for _s in ("gather_clef_pagewide", "gather_direction_words", "gather_page_claims"):
    _wrap(_s)

from tools.omr.staged import __main__ as M  # noqa: E402

rc = M.main(sys.argv[1:])
out = os.environ.get("S6K_PROBE")
if out:
    pathlib.Path(out).write_text(json.dumps(PROBE, indent=1, sort_keys=True, default=str))
sys.exit(rc or 0)
