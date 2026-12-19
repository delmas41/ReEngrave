"""2.599 round 2, item 5 (a list for another lane): every BARLINE or WORD claim rectangle (night record `claimed_area`) that holds ink of a sign
standing before a lost or kept note (the sign zone of classify.py: the strokes left of the head at its height), and how much wider the rectangle is
than its own mark's ink. Barline: the mark's ink = the columns of the rectangle dark in at least 90% of its rows on the page raster (a barline runs the
staff's height). Word: the mark's ink = the dark pixels of the rectangle that belong to no sign-zone stroke; reported is how far the sign piece stands
from that ink. usage: wide_claims.py SLICE CLASSES[,..] TRACE[,..] RP_TPL RASTER_TPL OUT"""
import json, sys
import numpy as np, cv2
rec = json.load(open(sys.argv[1]))["record"]
CL = [r for p in sys.argv[2].split(",") for r in json.load(open(p))]
TR = [r for p in sys.argv[3].split(",") for r in json.load(open(p))]
rp_tpl, ras_tpl, OUT = sys.argv[4:7]
claims = {}
for o in rec["observations"]:
    if o["quantity"] == "claimed_area" and (o.get("detail") or {}).get("owner") in ("barline", "word"):
        claims.setdefault(int(o["subject"].split("/")[1]), []).append(o)
RP, RAS = {}, {}
out = []
for c, t in zip(CL, TR):
    p = c["page"]
    if p not in RP:
        d = json.load(open(rp_tpl % p)); RP[p] = {s["i"]: s for s in d["strokes"]}
        RAS[p] = cv2.imread(ras_tpl % p, 0) < 128
    ras = RAS[p]
    for i in c.get("zone_ids") or ():
        s = RP[p].get(i)
        if s is None:
            continue
        x, y, w, h = s["box"]; sb = (x, y, x + w, y + h)
        for o in claims.get(p, ()):
            r = o["value"]
            if not (sb[0] < r[2] and r[0] < sb[2] and sb[1] < r[3] and r[1] < sb[3]):
                continue
            own = o["detail"]["owner"]
            x0, y0, x1, y1 = [int(round(v)) for v in r]
            sub = ras[y0:y1, x0:x1]
            row = dict(side=c["side"], where=c["where"], page=p, his=c["his"], stage=c["stage"], owner=own, rect=[round(v, 1) for v in r],
                       rect_w_px=x1 - x0, piece=i, piece_box=[round(v) for v in sb])
            if own == "barline" and sub.size:
                cols = np.flatnonzero(sub.mean(axis=0) >= 0.9)
                ink_w = int(cols.size)
                row.update(ink_w_px=ink_w, wider_px=(x1 - x0) - ink_w,
                           ink_x=[x0 + int(cols.min()), x0 + int(cols.max()) + 1] if cols.size else None)
                if cols.size:
                    ix0, ix1 = x0 + int(cols.min()), x0 + int(cols.max()) + 1
                    row["piece_outside_ink_px"] = int(max(0, ix0 - sb[0]) + max(0, sb[2] - ix1)) if (sb[0] < ix0 or sb[2] > ix1) else 0
            out.append(row)
json.dump(out, open(OUT, "w"), indent=0)
seen = set()
for r in out:
    k = (r["side"], r["where"], r["page"], r["owner"], tuple(r["rect"]))
    if k in seen:
        continue
    seen.add(k)
    print(r["side"], "p%d" % r["page"], r["where"], r["his"], r["owner"], "rect w", r["rect_w_px"], "ink w", r.get("ink_w_px"), "wider", r.get("wider_px"),
          "piece", r["piece_box"], "outside ink", r.get("piece_outside_ink_px"))
