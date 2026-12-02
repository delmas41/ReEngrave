"""ROADMAP 2.378 stage 3: write the two order files of the bench's first real use from the default list, with the one-line move each says
(`claim_order_bench.move`). `order_barline_above_meter_box.json` is stage 2's, already here.

    python3 benchmarks/claim-order-2026-12/make_stage3_orders.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from tools.omr.staged import claim_order as CO  # noqa: E402
from tools.omr.staged import claim_order_bench as B  # noqa: E402

for fn, (name, other) in {"order_hairpin_above_arc.json": ("hairpin", "arc"), "order_word_above_arc.json": ("word", "arc")}.items():
    (HERE / fn).write_text(json.dumps(B.move(list(CO.NAMES), name, before=other)))
    print("wrote", fn, ": %s before %s" % (name, other))
