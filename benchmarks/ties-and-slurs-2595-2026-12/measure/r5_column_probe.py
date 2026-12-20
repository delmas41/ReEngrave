"""2.595 r5: `page_arc_bind.ink_ends_in_one_column` on every end the binder left `two_columns_at_end` (the probe's last binder call per run), against
his truth (stems.py's rule): which note it would bind, right / wrong / not judged.   python3 r5_column_probe.py PLATE PAGES FILE.musicxml PROBE.json"""
import json, sys, os, collections
sys.path.insert(0, os.getcwd())
PL, PAGES_S, XML, PROBE = sys.argv[1:5]
sys.argv = [sys.argv[0], PL, PAGES_S, XML, PROBE, "1.0"]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stems.py")).read().split("# stems per staff")[0])
from tools.omr.staged import page_arc_bind as PB
PG = {int(x) for x in PAGES_S.split(",")}
last = {}
for c in P["calls"]:
    last[(c["ord"], tuple(c["ends"]["left"]))] = c
cnt = collections.Counter()
for c in last.values():
    ks = [h["key"] for h in c["heads"] if not h["tip"]]
    if not ks or int(ks[0].split("/")[1]) not in PG:
        continue
    for s_ in ("left", "right"):
        e = (c.get("b") or {}).get(s_) or {}
        if e.get("unbound") != "two_columns_at_end":
            continue
        ex, ey = c["ends"][s_]
        heads = [dict(h, ink_cx=(h["ink"] or [None, None])[0], ink_cy=(h["ink"] or [None, None])[1]) for h in c["heads"] if not h["tip"] and h.get("usable") is not False]
        sp = float(c["sp"])
        r = PB.ink_ends_in_one_column({"x_%s_page" % s_: ex, "y_%s_page" % s_: ey}, s_, c["side"], heads, sp)
        t = right(r["key"], "start" if s_ == "left" else "stop") if r else "refused"
        cnt[t] += 1
        print(c["ord"], s_, c["side"], r and r["key"], t)
print(PL, dict(cnt))
