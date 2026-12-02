"""2.372 r2: what each rule says about the 17 judged holds (real pixels, fixture symbol_size_2372_r2_holds.json). Run from the repo root."""
import json
import sys

sys.path.insert(0, ".")
from tools.omr.staged import symbol_size as SS  # noqa: E402

cases = json.load(open("tools/omr/tests/fixtures/symbol_size_2372_r2_holds.json"))
for c in cases:
    strokes = {int(k): v for k, v in c["strokes"].items()}
    if c["kind"] == "rest":
        bx, by, bw, bh = c["box"]
        said = SS.rest_box_is_not_one_rest(c["cls"], bh / c["space"], strokes, c["covered"], "imslp317803", box_y=by, box_h=bh)
        print("tile %2d REST %-34s %s" % (c["tile"], c["sean"][:34], said))
    else:
        m = SS.head_box_taller_than_one_head(c["cls"], c["box"][3] / c["space"])
        hold = SS.tall_box_hold(strokes, c["covered"], [tuple(b) for b in c["others"]], on_a_stem=c["on_a_stem"], space=c["space"])
        print("tile %2d HEAD %-34s h=%.2f sp margin %s hold=%s %s others=%d" % (
            c["tile"], c["sean"][:34], c["box"][3] / c["space"], m, hold["hold"], hold.get("why", ""), len(c["others"])))
