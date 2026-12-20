"""2.595 r4 group 3: the reach cut-off `END_BEYOND_HEAD_SPACES` (2.0) measured on both sides, on his judged pages.

    python3 r4_reach.py PLATE PAGES FILE.musicxml PROBE.json OUT.json

For every page-arc end the binder named a head for (bound, or refused `end_far_beyond_head` with its one candidate): `beyond` = how far the end
stands on the arc's own side of that head, in staff spaces of the run -- the binder's own quantity (end point: the run's ink end; head: its BOX
centre; so this is a box measure, said so). Truth (stems.py's rule): is that head the right note for that end in his bar truth."""
import json, sys, os, collections
sys.path.insert(0, os.getcwd())
PL, PAGES_S, XML, PROBE, OUT_JSON = sys.argv[1:6]
sys.argv = [sys.argv[0], PL, PAGES_S, XML, PROBE, "1.0"]
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stems.py")).read()
exec(_src.split("# stems per staff")[0])
PAGES_ = {int(x) for x in PAGES_S.split(",")}
last_call = {}
for c in P["calls"]:
    last_call[(c["ord"], tuple(c["ends"]["left"]))] = c
rows = []
for c in last_call.values():
    keys = [h["key"] for h in c["heads"] if not h["tip"]]
    if not keys or int(keys[0].split("/")[1]) not in PAGES_:
        continue
    hx = {h["key"]: h for h in c["heads"] if not h["tip"]}
    sp = float(c["sp"])
    for s_ in ("left", "right"):
        e = (c.get("b") or {}).get(s_) or {}
        k = e.get("head") or (e.get("candidates") or [None])[0] if e.get("unbound") == "end_far_beyond_head" or e.get("head") else None
        if not isinstance(k, str) or k not in hx:
            continue
        ex, ey = c["ends"][s_]
        h = hx[k]
        side = c.get("side")
        beyond = ((ey - h["cy"]) if side == "below" else (h["cy"] - ey) if side == "above" else abs(ey - h["cy"])) / sp
        want = "start" if s_ == "left" else "stop"
        rows.append(dict(ord=c["ord"], side_end=s_, arc_side=side, head=k, bound=bool(e.get("head")), word=e.get("unbound"), beyond_sp=round(beyond, 2),
                         dx_sp=round(abs(h["cx"] - ex) / sp, 2), truth=right(k, want), via_tip=bool(e.get("via_stem_tip")), by_ink=bool(e.get("by_ink"))))
json.dump(rows, open(OUT_JSON, "w"), indent=0)
def band(v):
    return "<=0" if v <= 0 else "0-1" if v <= 1 else "1-1.5" if v <= 1.5 else "1.5-2" if v <= 2 else "2-2.5" if v <= 2.5 else "2.5-3" if v <= 3 else "3-4" if v <= 4 else ">4"
t = collections.Counter((r["bound"], band(r["beyond_sp"]), r["truth"]) for r in rows if r["truth"] in ("right", "wrong") and not r["via_tip"] and not r["by_ink"])
print("  (bound ends via a stem tip or by 2.338 ink left out: the cut-off is not asked of them)")
print(PL, "ends with a named head on judged bars:", sum(t.values()))
for b in ("<=0", "0-1", "1-1.5", "1.5-2", "2-2.5", "2.5-3", "3-4", ">4"):
    print("  beyond %-6s bound right %3d wrong %3d | refused far_beyond: candidate right %3d wrong %3d" % (
        b, t[(True, b, "right")], t[(True, b, "wrong")], t[(False, b, "right")], t[(False, b, "wrong")]))
for r in rows:
    if not r["bound"]:
        print("   refused", r)
