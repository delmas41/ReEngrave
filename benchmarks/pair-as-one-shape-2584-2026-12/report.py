"""2.584: tables from shape.py's output -- heights by kind, the two-ends score, by head kind and place."""
import json, sys, collections, numpy as np
J = json.load(open(sys.argv[1])); res = J["items"]; print("half a head at a free edge:", J["half_free"])
ok = [r for r in res if r["m"]["ok"]]
print("measured %d of %d; not measured:" % (len(ok), len(res)), collections.Counter(r["m"].get("why") for r in res if not r["m"]["ok"]))
print("\nHEIGHT (local spaces): kind n | p5 p25 p50 p75 p95 | min max")
for k in ("lone", "third", "fourth", "fifth"):
    h = [r["m"]["height"] for r in ok if r["kind"] == k]
    if h: print("  %-6s %3d | %s | %.2f %.2f" % (k, len(h), " ".join("%.2f" % v for v in np.percentile(h, [5, 25, 50, 75, 95])), min(h), max(h)))
print("  histogram (0.1 sp bins):")
bins = np.arange(0.5, 3.6, 0.1)
for k in ("lone", "third", "fourth", "fifth"):
    h = [r["m"]["height"] for r in ok if r["kind"] == k]
    c, _ = np.histogram(h, bins=bins)
    print("  %-6s " % k + " ".join("%2d" % v if v else " ." for v in c))
print("         " + " ".join("%2d" % int(round(b * 10)) for b in bins[:-1]))

def sc(rs, lab):
    n = len(rs); both = sum(1 for r in rs if r.get("shape_both_right")); up = sum(1 for r in rs if r.get("shape_upper_right"))
    lo = sum(1 for r in rs if r.get("shape_lower_right")); two = sum(1 for r in rs if r["m"].get("n_heads") == 2)
    print("  %-34s n %3d | read as two %3d | upper right %3d | lower right %3d | BOTH right %3d" % (lab, n, two, up, lo, both))
print("\nTWO ENDS vs his bar truth (pairs; unmeasured count as not right)")
pairs = [r for r in res if r["kind"] != "lone"]
for k in ("third", "fourth", "fifth"):
    for w in ("right", "wrong_or_incomplete"):
        rs = [r for r in pairs if r["kind"] == k and r["written"] == w]
        if rs: sc(rs, "%s, file %s" % (k, w))
print("  by head kind / place (all pairs):")
for w in ("right", "wrong_or_incomplete"):
    for hol in (True, False):
        for fr in (False, True):
            rs = [r for r in pairs if r["written"] == w and r["hollow"] == hol and r["far"] == fr]
            if rs: sc(rs, "file %s, %s, %s" % (w[:5], "hollow" if hol else "black", "ledger" if fr else "in staff"))
lone = [r for r in res if r["kind"] == "lone"]
lk = [r for r in lone if r["m"]["ok"]]
print("\nLONE heads %d (measured %d): read as TWO %d; centre on his step %d" % (len(lone), len(lk), sum(1 for r in lk if r["m"]["n_heads"] == 2), sum(1 for r in lk if r.get("shape_pos_right"))))
for hol in (True, False):
    for fr in (False, True):
        rs = [r for r in lk if r["hollow"] == hol and r["far"] == fr]
        if rs: print("  %s %s n %d: two %d, centre right %d, height p50 %.2f max %.2f" % ("hollow" if hol else "black", "ledger" if fr else "in staff", len(rs), sum(1 for r in rs if r["m"]["n_heads"] == 2), sum(1 for r in rs if r.get("shape_pos_right")), np.median([r["m"]["height"] for r in rs]), max(r["m"]["height"] for r in rs)))
print("\nMARGINS (signed distance of each end to its step, pairs read with both right / with an end wrong):")
for lab, sel in (("both right", lambda r: r.get("shape_both_right")), ("an end wrong", lambda r: r["m"]["ok"] and not r.get("shape_both_right"))):
    mm = [abs(r["m"][e]) for r in pairs if sel(r) for e in ("mu", "ml")]
    if mm: print("  %-12s |margin| p50 %.2f p90 %.2f max %.2f; ends within 0.15 of a boundary (|m|>0.35): %d of %d" % (lab, np.median(mm), np.percentile(mm, 90), max(mm), sum(1 for v in mm if v > 0.35), len(mm)))
print("  edge kinds (top/bottom): ", collections.Counter((r["m"]["top_how"], r["m"]["bot_how"]) for r in pairs if r["m"]["ok"]))
print("\nFILE-WRONG PAIRS, by name: shape reading")
for r in sorted(pairs, key=lambda r: (r["page"], r["where"], r["t"])):
    if r["written"] != "right":
        m = r["m"]
        s = ("h %.2f up %s(%+.2f) lo %s(%+.2f)" % (m["height"], m["su"] - r["pu_true"], m["mu"], m["sl"] - r["pl_true"], m["ml"])) if m["ok"] else m["why"]
        print("  p%d %-18s t%.1f %-6s %s+%s file %s/%s -> %s %s" % (r["page"], r["where"], r["t"], r["kind"], r["upper"], r["lower"], r["got"][0] or "-", r["got"][1] or "-", "FIXED" if r.get("shape_both_right") else "no   ", s))
print("\nFILE-RIGHT PAIRS the shape reading gets wrong:")
for r in sorted(pairs, key=lambda r: (r["page"], r["where"], r["t"])):
    if r["written"] == "right" and not r.get("shape_both_right"):
        m = r["m"]
        s = ("h %.2f up %+d(%+.2f) lo %+d(%+.2f) %s/%s" % (m["height"], m["su"] - r["pu_true"], m["mu"], m["sl"] - r["pl_true"], m["ml"], m["top_how"], m["bot_how"])) if m["ok"] else m["why"]
        print("  p%d %-18s t%.1f %-6s %s+%s %s %s -> %s" % (r["page"], r["where"], r["t"], r["kind"], r["upper"], r["lower"], "hollow" if r["hollow"] else "black", "ledger" if r["far"] else "staff", s))
print("\nLONE heads read as two / off their step:")
for r in lk:
    if r["m"]["n_heads"] == 2 or not r.get("shape_pos_right"):
        m = r["m"]; print("  p%d %-18s t%.1f %s %s %s h %.2f centre %+.2f %s/%s" % (r["page"], r["where"], r["t"], r["upper"], "hollow" if r["hollow"] else "black", "ledger" if r["far"] else "staff", m["height"], (r["pc"] - r["pu_true"]), m["top_how"], m["bot_how"]))
