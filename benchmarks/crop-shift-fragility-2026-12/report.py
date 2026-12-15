"""ROADMAP 2.535 -- the tables from analyze.py's JSON.  python3 report.py TABLE.json WORK/summary.txt [noise.json ...]"""
import collections
import json
import random
import re
import statistics
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from analyze import two_by_two, shuffle_control  # noqa: E402

r = json.load(open(sys.argv[1]))
summary = open(sys.argv[2]).read() if len(sys.argv) > 2 else ""
rows, app = r["rows"], r["appears"]
L = []
P = L.append


def tbl(rs, label, key="fragile"):
    rs2 = [dict(x, fragile=x[key]) for x in rs]
    t = two_by_two(rs2)
    P("| %s | %d | %d | %d | %d | %s | %s | %s |" % (label, t["stable_right"], t["stable_wrong"], t["fragile_right"], t["fragile_wrong"],
                                                     t["p_wrong_fragile"], t["p_wrong_stable"], t["ratio"]))
    return t


for key, title in (("fragile", "ALL ARMS (x+1, x-1, x+2), any change incl. colour"), ("fragile_xp1", "x+1 ALONE, any change incl. colour"),
                   ("fragile_c", "ALL ARMS, CONTENT change only (verdict or what is written; a blue/plain flip alone counts stable)"),
                   ("fragile_c_xp1", "x+1 ALONE, CONTENT change only")):
    P("\n### 2x2, %s: written things in Sean's answered bars (Litolff p2+p3, Brahms p1)\n" % title)
    P("| kind | stable right | stable wrong | fragile right | fragile wrong | P(wrong given fragile) | P(wrong given stable) | ratio |")
    P("|---|---|---|---|---|---|---|---|")
    for k in sorted({x["kind"] for x in rows}):
        tbl([x for x in rows if x["kind"] == k], k, key)
    for pl in ("litolff", "brahms"):
        tbl([x for x in rows if x["plate"] == pl], "**all kinds, %s**" % pl, key)
    T = tbl(rows, "**ALL**", key)
    wrong = [x for x in rows if x["wrong"]]
    hid = [x for x in rows if x["hidden"]]
    P("\nOf all %d WRONG written things, %d are fragile (%.0f%%); of the %d HIDDEN wrong (plain, in a bar not marked), %d are fragile (%.0f%%)."
      % (len(wrong), sum(x[key] for x in wrong), 100.0 * sum(x[key] for x in wrong) / max(1, len(wrong)),
         len(hid), sum(x[key] for x in hid), 100.0 * sum(x[key] for x in hid) / max(1, len(hid))))
    sc = shuffle_control([dict(x, fragile=x[key]) for x in rows])
    P("Shuffle control (the fragile label shuffled among the %d written things, 1000 times, seed 2535): real P(wrong given fragile) %s; "
      "shuffled mean %s, 5%%-95%% [%s, %s], max %s; share of shuffles at or above the real value %s."
      % (len(rows), sc["real"], sc["mean"], sc["p5"], sc["p95"], sc["max"], sc["share_ge_real"]))

P("\n### The same by BAR (items in one bar are not independent: a chord's pitch and value, a bar's colour)\n")
P("A bar is fragile when any written item in it is content-fragile; wrong when any written item in it is wrong.\n")
P("| arms | stable bar right | stable bar wrong | fragile bar right | fragile bar wrong | P(wrong given fragile) | P(wrong given stable) | ratio |")
P("|---|---|---|---|---|---|---|---|")
for key, lab in (("fragile_c", "all arms"), ("fragile_c_xp1", "x+1 alone")):
    bars = collections.defaultdict(lambda: [False, False])
    for x in rows:
        b = bars[(x["plate"], x["page"], x["system"], x["staff"], x["cell"])]
        b[0] |= x[key]
        b[1] |= x["wrong"]
    br = [dict(fragile=f, wrong=w) for f, w in bars.values()]
    t = two_by_two(br)
    P("| %s | %d | %d | %d | %d | %s | %s | %s |" % (lab, t["stable_right"], t["stable_wrong"], t["fragile_right"], t["fragile_wrong"], t["p_wrong_fragile"], t["p_wrong_stable"], t["ratio"]))
    sc = shuffle_control(br)
    P("\n%s, bar-level shuffle control (1000): real %s, shuffled mean %s, 5%%-95%% [%s, %s], share at or above real %s\n" % (lab, sc["real"], sc["mean"], sc["p5"], sc["p95"], sc["share_ge_real"]))

P("\n### APPEARS (not written in BASE, written in a shifted arm)\n")
pa = [a for a in app if a["printed"]]
ex = [a for a in app if not a["printed"]]
unw = sum(v["unwritten_base"] for v in r["plates"].values())
P("Unwritten printed things in BASE (truth items unread): %d. Of them %d are written in some arm, %d of those RIGHT in at least one arm "
  "(%d written in x+1, %d right in x+1). Extras (written where Sean's bar has nothing) that appear only in a shifted arm: %d (x+1: %d)."
  % (unw, len(pa), sum(1 for a in pa if a["right_in"]), sum(1 for a in pa if a["xp1"]), sum(1 for a in pa if a["xp1_right"]),
     len(ex), sum(1 for a in ex if a["xp1"])))
P("By kind (appear / right in some arm): " + ", ".join("%s %d/%d" % (k, sum(1 for a in pa if a["kind"] == k), sum(1 for a in pa if a["kind"] == k and a["right_in"]))
                                                    for k in sorted({a["kind"] for a in pa})))

P("\n### Census of ALL written notes and rests on the counted pages (no truth; what option A would colour)\n")
P("| plate | page | written hosts | fragile hosts (any arm, any change) | content-fragile (a change other than colour) | |")
P("|---|---|---|---|---|---|")
for pl, v in r["plates"].items():
    c = v["census"]
    for pg in sorted(c["hosts_by_page"], key=int):
        P("| %s | %s | %d | %d | %d | |" % (pl, pg, c["hosts_by_page"][pg], c["fragile_by_page"].get(pg, 0), c["fragile_content_by_page"].get(pg, 0)))
    P("| %s | all | %d | %d | %d | blue in BASE %d; content-fragile and plain in BASE %d |" % (pl, c["hosts"], c["fragile"], c["fragile_content"], c["blue_in_base"], c["fragile_content_plain_in_base"]))
    P("\n%s per arm: " % pl + "; ".join("%s fragile %d, gained hosts %d, by what %s" % (a, d["fragile_hosts"], d["gained_hosts"], d["by_what"])
                                       for a, d in c["per_arm"].items()))
    P("\n%s by kind (stable / fragile): " % pl + ", ".join("%s %d/%d" % (k, d["stable"], d["fragile"]) for k, d in c["by_kind"].items()) + "\n")

P("\n### Where it enters (the seeded 30 CONTENT-fragile truth items, seed 2535)\n")
W = r["where"]
cnt = collections.Counter(w["enters"] for w in W)
P("Where the change enters, by the item's OWN box (the written note's head / rest box in either arm, IoU >= 0.3; for an arc or mark the boxes "
  "of its class in the window): " + ", ".join("%s %d" % kv for kv in cnt.most_common()) + ".")
P("(A looser test -- ANY box in the window +-1.5 sp of the beat differs -- calls %d of %d 'detector': low-confidence boxes (ledger lines, "
  "arpeggiato, ties) come and go in almost every window, so it does not localise.)" % (sum(1 for w in W if w["only_base"] or w["only_arm"] or w["class_change"]), len(W)))
oc = [b for w in W for b in w.get("own_change", []) if isinstance(b, dict)]
if oc:
    P("Confidence of the own boxes that come and go: median %.2f, %d of %d below 0.5." % (statistics.median([b["conf"] for b in oc]), sum(1 for b in oc if b["conf"] < 0.5), len(oc)))
dec = collections.Counter((v["quantity"], v["decider"]) for w in W if w["enters"] not in ("detector: own box",) for v in w["changed_verdicts"][:1])
if dec:
    P("Where the own box did not change, the first differing verdict on the matched boxes: " + ", ".join("%s by %s %d" % (q, d, n) for (q, d), n in dec.most_common()))
P("\n| # | item | kind | truth | BASE wrote | arm | arm wrote | wrong in BASE | enters | edge sp | what changed |")
P("|---|---|---|---|---|---|---|---|---|---|---|")
for i, w in enumerate(W, 1):
    what = []
    for b in w["only_base"]:
        what.append("-%s %.2f" % (b["cls"], b["conf"]))
    for b in w["only_arm"]:
        what.append("+%s %.2f" % (b["cls"], b["conf"]))
    for a, b in w["class_change"]:
        what.append("%s->%s" % (a, b))
    if w["enters"] != "detector: own box":
        what += ["%s (%s) %s -> %s" % (v["quantity"], v["decider"], v["base"][:2], v["arm"][:1]) for v in w["changed_verdicts"][:2]]
        if not w["changed_verdicts"]:
            what.append("no verdict on the matched boxes differs (max conf change %.3f)" % w["max_dconf_matched"])
    P("| %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (i, w["item"], w["kind"], w["truth"], w["base_got"], w["arm"], w["arm_got"],
                                                                 "yes" if w["wrong"] else "no", w["enters"], w["edge_sp"], "; ".join(what)[:300]))

P("\n### Is fragility near the crop edge? (distance of the written note at the item's beat from its BASE cell's nearest x edge, staff spaces)\n")
for lab, sel in (("content-fragile", [x for x in rows if x["fragile_c"]]), ("content-stable", [x for x in rows if not x["fragile_c"]])):
    d = [x["edge_sp"] for x in sel if x.get("edge_sp") is not None]
    if d:
        P("%s: n %d (with a host %d), median %.2f; under 1 sp %d (%.0f%%), 1-3 sp %d, over 3 sp %d" % (
            lab, len(sel), len(d), statistics.median(d), sum(1 for x in d if x < 1), 100.0 * sum(1 for x in d if x < 1) / len(d),
            sum(1 for x in d if 1 <= x < 3), sum(1 for x in d if x >= 3)))
bins = [(0, 1), (1, 2), (2, 3), (3, 5), (5, 1e9)]
P("Fragile share by distance band: " + ", ".join("%s-%s sp %d/%d" % (a, "" if b > 1e8 else b, sum(1 for x in rows if x.get("edge_sp") is not None and a <= x["edge_sp"] < b and x["fragile_c"]),
                                                                    sum(1 for x in rows if x.get("edge_sp") is not None and a <= x["edge_sp"] < b)) for a, b in bins))

P("\n### Content-fragile truth items, every one\n")
for x in rows:
    if x["fragile_c"]:
        P("- %s %s `%s` %s: truth %s, BASE %s%s -> %s" % (x["plate"], x["where"], x["kind"], x["sub"], x["truth"], x["got"],
                                                         " (WRONG%s)" % (", hidden" if x["hidden"] else "") if x["wrong"] else "",
                                                         "; ".join("%s %s" % (a, v) for a, v in x["arm_got"].items())))
P("\n### The cost (per arm, from the run summary)\n")
for line in summary.splitlines():
    m = re.match(r"(\S+) (\S+) dx=(\S+) gather_rc=(\d+) export_rc=(\d+) gather_s=(\d+) export_s=(\d+) \| detector \(no cache\): (\d+) calls, ([\d.]+) s", line)
    if m:
        pl, arm, dx, _, _, gs, es, calls, ds = m.groups()
        npg = 3 if pl == "litolff" else 2
        P("- %s %s (dx %s): gather %s s for %d pages (%.0f s/page), detector %s calls %.0f s (%.0f s/page, %.0f%% of the gather); export %s s"
          % (pl, arm, dx, gs, npg, int(gs) / npg, int(calls), float(ds), float(ds) / npg, 100 * float(ds) / int(gs), es))
print("\n".join(L))
