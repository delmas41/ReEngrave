"""2.598 A: the six judged bars on a re-adjudication of their pages (readj_pages.py + extract.py), today's main defaults: per head, every duration verdict in order, the dot_role verdicts of the
dot boxes beside it, the dot box rows (aug_dot, dot_staff_position, dot_stroke_ink), the page strokes under them and every claim row naming those strokes.   a_trace.py EXTRACT.json HEAD [HEAD...]"""
import json, sys
d = json.load(open(sys.argv[1])); o = d["obs"]
boxes = {r["subject"]: r for r in o["glyph_box"]}
byid = {r["id"]: dict(r, quantity=q) for q in o for r in o[q]}
def bb(s): return [round(v) for v in boxes[s]["detail"]["bbox_page_px"]] if s in boxes else None
for head in sys.argv[2:]:
    print("=== HEAD", head, boxes.get(head, {}).get("value", [None])[0], bb(head))
    for v in d["verdicts"]:
        if v["subject"] == head and v["quantity"] == "duration":
            dt = v.get("detail") or {}
            print("  duration", v["outcome"], v.get("value") and {k: v["value"].get(k) for k in ("beats", "dots")}, v["reason"], "dots_attached", dt.get("dots_attached"),
                  "kind", dt.get("kind"), "dot", dt.get("dot"), "role", dt.get("dot_role"), dt.get("dot_role_outcome"), "missed", dt.get("missed_dot"),
                  "used_dots", [(u, byid[u]["subject"], byid[u]["quantity"]) for u in v.get("used") or [] if u in byid and byid[u]["subject"] != head and byid[u]["quantity"] in ("aug_dot", "glyph_box")], v.get("candidates") and [c.get("value") for c in v["candidates"]])
    hb = boxes[head]["detail"]["bbox_page_px"]
    # the dot-ish boxes right of the head within 4 head widths
    w = hb[2] - hb[0]
    for s, r in boxes.items():
        if s.split("/")[:5] != head.split("/")[:5] or s == head: continue
        b = r["detail"]["bbox_page_px"]; cls = r["value"][0]
        if b[0] >= hb[0] and b[0] - hb[2] <= 4 * w and abs((b[1] + b[3]) / 2 - (hb[1] + hb[3]) / 2) <= 2.5 * w and cls not in ("staff", "beam", "ledgerLine"):
            print("  box", s.split("/")[-1], cls, [round(v) for v in b], "gap_to_box %d px" % (b[0] - hb[2]))
            for v in d["verdicts"]:
                if v["subject"] == s and v["quantity"] in ("dot_role", "notehead_is_not_a_notehead", "rest_is_not_a_rest", "notehead_is_an_eighth_rest", "arc_kind", "arc_is_not_an_arc"):
                    print("       ", v["quantity"], v["outcome"], v["value"], v["reason"], {k: x for k, x in (v.get("detail") or {}).items() if k in ("head", "position_admitted", "detector_role")})
            for q in ("dot_staff_position", "dot_stroke_ink"):
                for rr in o.get(q, []):
                    if rr["subject"] == s: print("       ", q, rr["value"], {k: x for k, x in (rr["detail"] or {}).items() if k in ("step", "on", "ink_px", "line_px", "basis")})
    # strokes under the head's right side and claims
    pgn = head.split("/")[1]
    for s in o["page_stroke"]:
        b = s["detail"]["bbox_page_px"]
        if s["value"] == "blob" and s["subject"] == "page/" + pgn and hb[2] - 3 <= b[0] <= hb[2] + 4 * w and abs((b[1] + b[3]) / 2 - (hb[1] + hb[3]) / 2) <= 2.5 * w:
            ow = []
            for c in o["claimed_area"]:
                if c["subject"].split("/")[1] == pgn and s["detail"]["ordinal"] in {int(x[0] if isinstance(x, (list, tuple)) else x) for x in c["detail"].get("page_strokes") or ()}:
                    ow.append((c["detail"].get("owner"), c["detail"].get("source")))
            print("  stroke", s["detail"]["ordinal"], [round(v) for v in b], "comp", s["detail"].get("component"), "touches", s["detail"].get("touches"), "len_sp", s["detail"].get("length_spaces"), "claims", ow)
