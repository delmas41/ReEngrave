import json, os, statistics, collections
from tools.omr.staged.record import Q
PAGES = [int(x) for x in os.environ["PAGES"].split(",")]
rows_by_id = {o["id"]: o for o in rec.observations if o["quantity"] == "page_arc"}
heads = collections.defaultdict(list)   # page -> [(key, box)]
for o in rec.observations:
    if o["quantity"] == "glyph_box" and (o.get("detail") or {}).get("category") == "notehead":
        bb = (o.get("detail") or {}).get("bbox_page_px")
        if bb: heads[int(o["subject"].split("/")[1])].append((o["subject"], [float(v) for v in bb]))
def refused(k):
    v = rec.verdict("notehead_is_not_a_notehead", k)
    return (v["reason"] if v and v["outcome"] == "decided" and v["value"] is True else None)
def owner(k):
    v = rec.verdict("glyph_owner", k)
    return v["value"] if v and v["outcome"] == "decided" else None
out = []
for v in rec.verdicts_of(Q.PAGE_ARC_BINDING):
    if rec.verdict(Q.PAGE_ARC_BINDING, v["subject"]) is not v: continue
    pg = int(v["subject"].split("/")[1])
    if pg not in PAGES: continue
    hw = statistics.median(b[2]-b[0] for _, b in heads[pg])
    for r in (v.get("detail") or {}).get("runs") or ():
        if r.get("status") != "abstained" or r.get("kind_unread"): continue
        row = rows_by_id.get(r.get("row")) or {}
        pts = (row.get("detail") or {}).get("points") or []
        xr = r.get("x_range")
        if xr: pts = [p for p in pts if xr[0] - 1 <= p[0] <= xr[1] + 1] or pts
        if not pts: continue
        pts = sorted(pts)
        for s, p in (("left", pts[0]), ("right", pts[-1])):
            e = r.get(s) or {}
            why = e.get("unbound")
            if not why: continue
            cands = [c for c in json.dumps(e.get("candidates")).replace('"', '').replace('[', '').replace(']', '').split(", ") if c.startswith("glyph/")]
            near = sorted(((abs((b[0]+b[2])/2 - p[0]) / hw, abs((b[1]+b[3])/2 - p[1]) / hw, k) for k, b in heads[pg]))[:3]
            cand_d = None
            for k, b in heads[pg]:
                if k in cands:
                    cand_d = (round(abs((b[0]+b[2])/2 - p[0]) / hw, 2), round(abs((b[1]+b[3])/2 - p[1]) / hw, 2))
            best = min(((dx**2 + dy**2) ** .5, dx, dy, k) for dx, dy, k in [(abs((b[0]+b[2])/2 - p[0]) / hw, abs((b[1]+b[3])/2 - p[1]) / hw, k) for k, b in heads[pg]])
            out.append(dict(page=pg, run=r.get("row"), why_run=r.get("why"), wit=bool(r.get("witnesses")), side=s, why=why, home=r.get("home"),
                            end=[round(p[0]), round(p[1])], hw=round(hw, 1), cands=cands, cand_d=cand_d,
                            nearest=[best[3], round(best[1], 2), round(best[2], 2), refused(best[3]), owner(best[3]), best[3] in cands]))
json.dump(out, open(os.environ["OUTJ"], "w"), default=str)
c = collections.Counter((o["why"], o["nearest"][5], bool(o["nearest"][3])) for o in out)
for k, n in sorted(c.items(), key=str): print(n, "end", k[0], "| nearest head is a candidate:", k[1], "| nearest refused:", k[2])
