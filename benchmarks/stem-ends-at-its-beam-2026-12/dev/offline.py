"""2.442 offline: the one beam count (+ the page join) of every captured head, re-run on its own saved stroke views, flag OFF and ON.
The OFF run must reproduce the replay's own count (the control); the heads whose count moves ON are listed.
usage: PYTHONPATH=. python3 offline.py CAP.json [CAP.json ...]"""
import json
import os
import sys

from tools.omr.staged import beam_strokes as BS
from tools.omr.staged import beam_ink as BI


def V(dct):
    dct = dict(dct)
    for k in ("box", "touches", "profile", "ends", "end_steps", "tip_columns"):
        if k in dct and dct[k] is not None:
            dct[k] = tuple(tuple(t) if isinstance(t, list) else t for t in dct[k])
    return BS.StrokeView(**dct)


def count(c, on):
    os.environ[BS.STEM_ENDS_AT_ITS_OWN_BEAM_ENV] = "1" if on else "0"
    views = [V(v) for v in c["views"]]
    roles = {int(k): v for k, v in c["roles"].items()}
    got = BS.beam_count(views, roles, c["head_box"], c["side"] if c["side"] in ("up", "down") else None, finder_stem=c["finder_stem"],
                        other_heads=[tuple(h) for h in c.get("other_heads") or ()])
    got = BI.join_count(got, {v.ordinal: v for v in views})
    return got


def short(g):
    return "%s %s-%s" % (g.get("state"), g.get("certain"), g.get("possible"))


rows = []
for path in sys.argv[1:]:
    cap = json.load(open(path))
    ctl_ok = ctl_bad = 0
    for c in cap["caught"]:
        off, on = count(c, False), count(c, True)
        a = c.get("after") or c.get("before") or {}
        if (a.get("certain"), a.get("possible")) == (off.get("certain"), off.get("possible")):
            ctl_ok += 1
        else:
            ctl_bad += 1
        if (off.get("certain"), off.get("possible"), off.get("state")) != (on.get("certain"), on.get("possible"), on.get("state")):
            why = []
            for s0, s1 in zip(off.get("stems") or (), on.get("stems") or ()):
                why.append("stem %s->%s box %s->%s pb %s->%s" % (s0.get("stem"), s1.get("stem"), [round(x) for x in s0.get("stem_box", [])],
                                                                [round(x) for x in s1.get("stem_box", [])],
                                                                (s0.get("page_beam") or {}).get("certain", "-"), (s1.get("page_beam") or {}).get("certain", "-")))
            rows.append((cap["plate"], c["head"], short(off), short(on), "; ".join(why)))
    print(cap["plate"], "control (OFF offline == replay):", ctl_ok, "same,", ctl_bad, "differ;", "heads", len(cap["caught"]))
for r in rows:
    print("  %s %s  OFF %s  ON %s   %s" % r)
print("changed:", len(rows))
