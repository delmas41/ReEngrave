"""ROADMAP 2.378 stage 6a -- THE PLANTED CONTROL: a swap in the driver's order makes the replay's pair check red (on the real saved page).

    python3 benchmarks/claim-order-2026-12/stage6a_planted.py brahms 8

The default order through the driver re-reads the header rows EQUAL to the saved ones (the replay's own `reread` arm: "EVERY pair equal"). Here the driver's plan is
patched so the header column is read BEFORE the clef (`gather_claimed_register` moved ahead of `gather_clef_pagewide`): the register reads the clef's right edge from the clef's
rows, so with none filed yet it reads differently, and the pair check must say NOT equal. (The driver REFUSES this order in `plan`; the patch is the planted fault that gets past it.) Without that, the control would pass whatever the driver did.
Test tooling; reads the saved slice and the page, files nothing, changes no default.
"""
import json
import os
import sys

os.environ.setdefault("OMR_SURYA_KEEP_ALIVE", "0")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from tools.omr.staged import claim_order_bench as B  # noqa: E402
from tools.omr.staged import claim_order_replay as RP  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged import page_pass as PP  # noqa: E402

plate, page = sys.argv[1], int(sys.argv[2])
real = PP.plan
swapped = [s for s in real() if s != "gather_claimed_register"]
swapped.insert(swapped.index("gather_clef_pagewide"), "gather_claimed_register")
PP.plan = lambda order=None, check=True: list(swapped)
rec = LR.load_slices(B.SLICES / plate / ("p%d" % page))
rec["verdicts"] = []
_out, rep = RP.reread(rec, plate, page)
bad = [k for k, v in rep["pairs"].items() if not v.get("equal")]
print("planted order:", [s for s in swapped if s in RP.REREAD])
print("all_equal:", rep["all_equal"], "| pairs not equal:", bad)
for k in bad:
    print(" ", k, json.dumps({a: b for a, b in rep["pairs"][k].items() if a != "first_differences"}), json.dumps(rep["pairs"][k].get("first_differences", [])[:1], default=str)[:400])
print("seconds:", rep["seconds"])
sys.exit(0 if not rep["all_equal"] else 1)
