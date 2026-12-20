"""2.594 r4 item 3 prototype: which pieces would the join make one arc (record rows only; no stage run)."""
import json, math, sys, collections
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af")
from tools.omr.staged import page_arc_bind as PB
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594"
TURN = float(sys.argv[1]) if len(sys.argv) > 1 else 12.0
def tang(pts, side, k=6):
    p = pts[:k] if side == "left" else pts[-k:]
    if len(p) < 3: return None
    return math.degrees(math.atan2(p[-1][1] - p[0][1], p[-1][0] - p[0][0]))
for pl, pages in (("litolff", (2, 3)), ("brahms", (1,))):
    R = json.load(open("%s/r3/stem/%s.stem.readj.record.json" % (S, pl))); R = R.get("record", R)
    for pg in pages:
        page = "page/%d" % pg
        rows = [o for o in R["observations"] if o["quantity"] == "page_arc" and o["subject"] == page and o["value"] == "run" and o["detail"].get("ends") and o["detail"].get("space_page_px")]
        strokes = [o["detail"] | {"kind": o["value"]} for o in R["observations"] if o["quantity"] == "page_stroke" and o["subject"] == page and o["value"] in ("barline", "vertical")]
        heads = []
        for o in R["observations"]:
            if o["quantity"] == "glyph_box" and o["subject"].startswith("glyph/%d/" % pg) and (o.get("detail") or {}).get("category") == "notehead":
                hb = o["detail"].get("bbox_page_px")
                if hb: heads.append(hb)
        items = []
        for o in rows:
            sp = float(o["detail"]["space_page_px"])
            for pc in PB.pieces_of(o["detail"], sp):
                for q in PB.split_at_meeting_heads(pc, heads, sp):
                    items.append((o["id"], q))
        for i, (ra, a) in enumerate(items):
            sp = float(a["space_page_px"])
            ae = (a.get("core_ends") or [e[:2] for e in a["ends"]])[1]
            for j, (rb, b) in enumerate(items):
                if i == j or ra == rb or list(a.get("staff") or ()) != list(b.get("staff") or ()): continue
                be = (b.get("core_ends") or [e[:2] for e in b["ends"]])[0]
                gap = math.hypot(be[0] - ae[0], be[1] - ae[1]) / sp
                if gap > 2.5 or be[0] < ae[0] - 0.5 * sp: continue
                t1, t2 = tang(a["points"], "right"), tang(b["points"], "left")
                if t1 is None or t2 is None: continue
                turn = t2 - t1
                ym = (ae[1] + be[1]) / 2
                cross = []
                for s in strokes:
                    x0, y0, x1, y1 = s["bbox_page_px"]
                    if x1 < min(ae[0], be[0]) - 0.3 * sp or x0 > max(ae[0], be[0]) + 0.3 * sp: continue
                    if not (y0 - 0.5 * sp <= ym <= y1 + 0.5 * sp): continue
                    if s["kind"] == "barline": cross.append("barline"); continue
                    if (y1 - y0) / sp < 2.0: continue
                    touch = any(hb[0] - 0.3 * sp <= (x0 + x1) / 2 <= hb[2] + 0.3 * sp and (abs(y0 - hb[3]) <= 0.6 * sp or abs(y1 - hb[1]) <= 0.6 * sp or (hb[1] <= y0 <= hb[3]) or (hb[1] <= y1 <= hb[3])) for hb in heads)
                    if touch: cross.append("stem")
                print(pl, pg, a.get("ordinal"), "->", b.get("ordinal"), "gap %.2f turn %6.1f" % (gap, turn), "cross", sorted(set(cross)) or "-", "JOIN" if cross and abs(turn) <= TURN and gap <= 2.0 else "")
