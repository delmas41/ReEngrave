"""ROADMAP 2.426 (read-only): for the notes written blue by onset_from_partial_bar_* / bar_sum_wrong_after_claimed_gap, which refused head boxes
stand in the same bar (key = page/system/staff/cell of the glyph id) and are not named non-gaps (export._NOT_A_GAP_REASONS)?
python3 bar_gap_cause.py PLATE EXTRACT.json"""
import json, sys, collections
sys.path.insert(0, ".")
from tools.omr.staged.export import _NOT_A_GAP_REASONS
plate, ext = sys.argv[1:3]
e = json.load(open(ext)); J = json.load(open("benchmarks/blue-census-2026-12/joined_%s.json" % plate))
def bk(k): return tuple(k.split("/")[1:5])
gaps = collections.defaultdict(list)
for k, h in e["heads"].items():
    f = h["fate"]
    if f != "written" and f not in _NOT_A_GAP_REASONS: gaps[bk(k)].append(f)
RULES = ("onset_from_partial_bar_prefix", "onset_from_partial_bar_suffix", "bar_sum_wrong_after_claimed_gap")
for kind in ("note", "rest"):
    bars = {}
    for h in J:
        if h["kind"] == kind and h["rule"] in RULES: bars.setdefault((bk(h["rg"]), h["rule"].split("_after")[0][:30]), []).append(h)
    n = sum(len(v) for v in bars.values())
    c = collections.Counter(); withgap = 0; first = collections.Counter()
    for (b, r), hs in bars.items():
        g = gaps.get(b)
        if g:
            withgap += len(hs); first[tuple(sorted(set(g)))] += len(hs)
            for f in set(g): c[f] += len(hs)
    print(plate, kind, "blue by partial-bar rules:", n, "| in a bar with a refused head box that may be a note:", withgap, "| no refused head in the bar:", n - withgap)
    for f, v in c.most_common(10): print("    fate", f, v)
