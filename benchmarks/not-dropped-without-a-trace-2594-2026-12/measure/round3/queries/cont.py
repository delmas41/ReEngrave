import json, math, sys
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594/r3"
PAGES = {"litolff": (2, 3), "brahms": (1,)}
def tang(tr, side, k=6):
    pts = tr[:k] if side == "left" else tr[-k:]
    if len(pts) < 3: return None
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    return math.degrees(math.atan2(y1 - y0, x1 - x0))   # left->right direction
for pl in ("litolff", "brahms"):
    P = json.load(open("%s/probe_%s.json" % (S, pl)))
    last = {}
    for c in P["calls"]:
        if not c["heads"]: continue
        pg = int(c["heads"][0]["key"].split("/")[1])
        if pg in PAGES[pl]: last[(pg, c["ord"])] = c
    calls = list(last.values())
    for c in calls:
        pg = int(c["heads"][0]["key"].split("/")[1]); sp = c["sp"]
        e = c["b"].get("right") or {}
        if e.get("unbound") != "continues_in_another_curve": continue
        ex, ey = c["ends"]["right"]
        # the facing piece: a call on the same page whose LEFT end is nearest this right end
        best = min((o for o in calls if o is not c and int(o["heads"][0]["key"].split("/")[1]) == pg),
                   key=lambda o: math.hypot(o["ends"]["left"][0] - ex, o["ends"]["left"][1] - ey))
        lx, ly = best["ends"]["left"]
        a1, a2 = tang(c["trace_r"], "right"), tang(best["trace_l"], "left")
        # chord-of-the-join: direction from piece-1 end to piece-2 start
        aj = math.degrees(math.atan2(ly - ey, lx - ex)) if (lx, ly) != (ex, ey) else None
        lstate = (best["b"].get("left") or {}).get("unbound") or ("head" if (best["b"].get("left") or {}).get("head") else "?")
        print("%-7s p%d ord%-4s -> ord%-4s gap %.2f sp (dx %.2f dy %.2f)  end-tangent %6.1f  start-tangent %6.1f  turn %6.1f  join-dir %s  other-left=%s" % (
            pl, pg, c["ord"], best["ord"], math.hypot(lx - ex, ly - ey) / sp, (lx - ex) / sp, (ly - ey) / sp, a1 or 0, a2 or 0, (a2 - a1) if a1 is not None and a2 is not None else float("nan"),
            ("%.0f" % aj) if aj is not None else "-", lstate))
