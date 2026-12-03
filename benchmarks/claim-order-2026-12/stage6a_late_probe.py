"""ROADMAP 2.378 stage 6a -- PROBE: which of the LATE page-wide steps (words and brackets, claim names, page rests, tremolo, missed accidentals, page head claims, stems, beams, page arcs)
re-read from a saved slice EQUAL to the rows the saved gather filed? One page, one process, test tooling; changes no default, files no row of the product.

    python3 benchmarks/claim-order-2026-12/stage6a_late_probe.py brahms 8

It is `claim_order_replay.reread` with the replay's step list widened to the late block and the page head read (`page_heads.gather_one_heads`, memory only in a gather) handed to the
steps that need it. A pair (reader, quantity, owner) that comes back EQUAL can be re-run by the replay; one that does not says what differs. Nothing here is added to
`page_pass.REPLAYABLE` unless it is equal on every page tried (FINDINGS "Stage 6a").
"""
import json
import os
import sys

os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")
os.environ["OMR_GATHER_LEDGER"] = "1"                       # the replay builds the page map when the ledger is on
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from tools.omr.staged import claim_order_bench as B  # noqa: E402
from tools.omr.staged import claim_order_replay as RP  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged import page_pass as PP  # noqa: E402

LATE = ("gather_page_claims", "gather_page_claim_names", "gather_page_claim_boxes", "gather_page_tremolo", "gather_page_accidental_ink", "file_one_claims", "gather_page_stems",
        "gather_page_beams", "gather_page_arcs")
plate, page = sys.argv[1], int(sys.argv[2])
only = sys.argv[3].split(",") if len(sys.argv) > 3 else list(LATE)
RP.REREAD = tuple(only)
_ctx = PP.Ctx
_heads = {}


def _with_heads(**kw):
    if "one_heads" not in _heads:
        from tools.omr.staged import page_heads as PH
        _heads["one_heads"] = PH.gather_one_heads(kw["pws"], kw["cells"], kw["local"], kw["detections"], kw["page_map"])
    return _ctx(one_heads=_heads["one_heads"], **kw)


PP.Ctx = _with_heads
rec = LR.load_slices(B.SLICES / plate / ("p%d" % page))
rec["verdicts"] = []
_out, rep = RP.reread(rec, plate, page)
print("steps tried:", only)
print("all_equal:", rep["all_equal"], "| rows saved", rep["rows_old"], "re-read", rep["rows_new"])
for k, v in rep["pairs"].items():
    print(" %-62s old %4d new %4d %s" % (k, v["old"], v["new"], "EQUAL" if v["equal"] else "NOT EQUAL %s" % json.dumps(v.get("first_differences", [])[:1], default=str)[:300]))
print("step seconds:", rep["step_seconds"])
print("seconds:", rep["seconds"])
