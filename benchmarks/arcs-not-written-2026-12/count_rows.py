"""ROADMAP 2.421 (read-only): the ranking's own arc counts, BASE and TAG side by side, from the saved `<plate>.<arm>.rank.json` (2.229 ranking tool's output).
usage: count_rows.py PLATE   -> old-box refusals by reason, page-run counters, for 20261208-night (base) and 20261210-night (tag)"""
import json, sys

D = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261210-night/compare/rank/"
plate = sys.argv[1]
a = {arm: json.load(open(D + "%s.%s.rank.json" % (plate, arm)))["totals_over_loaded_pages"]["arcs_count"] for arm in ("base", "tag")}
print("%-45s %6s %6s" % ("old-box refusals (arcs_count)", "base", "tag"))
keys = sorted(set(a["base"]["old_box_refusals_by_reason"]) | set(a["tag"]["old_box_refusals_by_reason"]))
for k in keys:
    print("  %-43s %6s %6s" % (k, a["base"]["old_box_refusals_by_reason"].get(k, 0), a["tag"]["old_box_refusals_by_reason"].get(k, 0)))
print("  %-43s %6s %6s" % ("TOTAL old-box", a["base"]["old_box_refusals"], a["tag"]["old_box_refusals"]))
print("page runs:")
for k in sorted(a["tag"]["page_runs"]):
    print("  %-43s %6s %6s" % (k, a["base"]["page_runs"][k], a["tag"]["page_runs"][k]))
for k in ("page_runs_not_written", "arc_halves_counted_once", "not_written_total"):
    print("  %-43s %6s %6s" % (k, a["base"][k], a["tag"][k]))
print("adjusted_for_double_count", a["base"]["adjusted_for_double_count"], a["tag"]["adjusted_for_double_count"])
