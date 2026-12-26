"""2.608 r4: cut real-end fixtures from the saved gathers (the page arc as GATHER filed it: tip, tip ink; the page stroke map's strokes and the page's
heads near it). usage: fix.py out.json plate:page:ordinal:side:expect:name ..."""
import json, sys
G = "/private/tmp/claude-501/s/939606582134/scratchpad/l2608r2"
out = {}
cache = {}
for spec in sys.argv[2:]:
    P, PG, orl, side, expect, name = spec.split(":")
    PG, orl = int(PG), int(orl)
    if (P, PG) not in cache:
        r = json.load(open("%s/%s.p%d.gathered.record.json" % (G, P, PG)))
        cache[(P, PG)] = r.get("record", r)
    rec = cache[(P, PG)]
    obs = rec["observations"]
    arc = next(o["detail"] for o in obs if o["quantity"] == "page_arc" and o["subject"] == "page/%d" % PG and int(o["detail"]["ordinal"]) == orl)
    sp = float(arc["space_page_px"])
    bb = arc["bbox_page_px"]
    W = [bb[0] - 6 * sp, bb[1] - 6 * sp, bb[2] + 6 * sp, bb[3] + 6 * sp]
    inside = lambda b: b[2] >= W[0] and b[0] <= W[2] and b[3] >= W[1] and b[1] <= W[3]
    strokes = {}
    for o in obs:
        dd = o.get("detail") or {}
        if o["quantity"] == "page_stroke" and o["subject"] == "page/%d" % PG and dd.get("ordinal") is not None and dd.get("bbox_page_px"):
            b = [float(v) for v in dd["bbox_page_px"]]
            if inside(b):
                strokes[int(dd["ordinal"])] = {"kind": o["value"], "box": b, "touches": [list(t) for t in (dd.get("touches") or ())],
                                               "thickness": float(dd.get("thickness_spaces") or 0.0), "component": dd.get("component")}
    for s in strokes.values():
        s["touches"] = [t for t in s["touches"] if int(t[0]) in strokes]
    heads, gbox = [], {}
    for o in obs:
        dd = o.get("detail") or {}
        if o["quantity"] == "claimed_area" and o["subject"] == "page/%d" % PG:
            if dd.get("standing", "READ") == "READ" and dd.get("owner") == "head" and dd.get("page_strokes") and dd.get("members"):
                heads.append({"strokes": [int(x) for x in dd["page_strokes"] if int(x) in strokes], "members": [str(k) for k in dd["members"]],
                              "rep": dd.get("rep"), "box": dd.get("oval")})
        elif o["quantity"] == "glyph_box" and o["subject"].startswith("glyph/%d/" % PG):
            b = dd.get("bbox_page_px")
            if dd.get("category") == "notehead" and b and len(b) == 4:
                gbox[o["subject"]] = [float(v) for v in b]
    claimed = {k for h in heads for k in h["members"]}
    for h in heads:
        bs = [b for b in [h.get("box")] + [gbox.get(k) for k in h["members"]] if b]
        h["box"] = [min(x[0] for x in bs), min(x[1] for x in bs), max(x[2] for x in bs), max(x[3] for x in bs)] if bs else None
    heads = [h for h in heads if h["box"] and inside(h["box"])]
    for k, b in sorted(gbox.items()):
        if k not in claimed and inside(b):
            heads.append({"strokes": [], "members": [k], "rep": k, "box": b})
    wcls = {}
    for o in obs:
        if o["quantity"] == "arc_box" and o["subject"] in (arc.get("witnesses") or ()):
            wcls[o["subject"]] = o["value"]
    st = arc["staff"]
    out[name] = {"plate": P, "page": PG, "ordinal": orl, "side": side, "sp": sp, "tip_ends": arc["tip_ends"], "tip_ink": arc["tip_ink"],
                 "home": "glyph/%d/%d/%d/" % (PG, st[0], st[1]), "strokes": {str(k): v for k, v in strokes.items()}, "heads": heads,
                 "expect": None if expect in ("", "None") else expect, "witness_class": wcls}
    print(name, P, PG, orl, side, len(strokes), len(heads), wcls)
json.dump(out, open(sys.argv[1], "w"), separators=(",", ":"))
