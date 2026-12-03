"""Stage 4f: what `header_ink.key_stem` says on the stage-4c real-pixel fixture cases. python3 benchmarks/claim-order-2026-12/stage4f_fixture_look.py"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "omr" / "tests"))
from tools.omr.staged import header_ink as HI  # noqa: E402
import test_header_ink_2_378_s4c as T  # noqa: E402

for case in sys.argv[1:] or ["l2_clef_line", "p7_clef_rest", "p3_key"]:
    pm, meta, idx = T._page_map(case)
    inv = {v: k for k, v in idx.items()}
    for row in meta["rows"]:
        if row.get("owner") != "clef":
            continue
        got = HI.own_strokes(pm, row["rect"], "clef", {})
        print(case, "rect", row["rect"], "named", sorted(inv[i] for i in got["named"]), "key_stem", [[inv[i], x] for i, x in got["key_stem"]])
