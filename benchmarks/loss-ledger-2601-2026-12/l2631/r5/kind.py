"""L2631 r5 STEP 4: black or hollow from the head's own ink, against the record's type, on his right far heads. Read-only.

In a musician's words (ours, from his 2026-12-14/16 words on worn hollow heads and Probe BA): a hollow head has PAPER enclosed inside
it -- one closed white region, however thin (a line through it may cut it in two) -- or, on a worn plate, a ring open at one side; a
black head has none. Hollow heads are also wider than black ones on the same page.
Measured per head (the head = its solid core from step A, grown back by the disk's half; never the box):
  hole   -- the largest white region inside the head that touches none of the head's four sides, in pixels; and the same allowing it
            to touch ONE side (a ring open there)
  width  -- the core's width grown back, in this staff's spaces
usage: kind.py fs|bra RUN.json -> prints the table, writes r5/kind.PL.json"""
import json, sys, os, collections
import numpy as np, cv2
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, RUN = sys.argv[1], sys.argv[2]
rows = json.load(open(RUN))
out = []
for p in sorted(set(r["page"] for r in rows)):
    z = np.load(f"{L}/r3/ras/{PL}.p{p}.npz"); shp = tuple(z["shape"])
    B = np.unpackbits(z["bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
    for r in rows:
        if r["page"] != p or r["lab"] != "right": continue
        m = r.get("m") or {}
        if "cores" not in m: continue
        c = m["cores"][m["i0"]]; D = m["D"]; sp = m["sp"]; lt = m["lt"]
        # look a line's thickness past the head's own outline, so a thin slit running to the ring's tip is still seen closed; a hole
        # counts when its middle lies inside the head's own core (another head's or a gap's white is not this head's paper)
        y0, y1, x0, x1 = c[0] - D, c[1] + D, c[2] - D, c[3] + D
        sub = B[y0:y1 + 1, x0:x1 + 1]
        # a ring worn open at one side (Sean 2026-12-16): a gap in the ring no wider than half a line's thickness is closed first
        # (the page's own line thickness sizes it); the paper it encloses is then read as a hole
        CL = int(os.environ.get("CLOSE", "1"))
        if CL:
            kk = max(3, int(round(lt / 2.0)) | 1)
            sub = cv2.morphologyEx(sub.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk))).astype(bool)
        # paper ENCLOSED by the head: white with ink met straight left, right, above and below it inside the look (the stem counts:
        # a ring that stops a hair short of its stem is closed by it); counted inside the head's own core only
        Lh = np.maximum.accumulate(sub, axis=1); Rh = np.maximum.accumulate(sub[:, ::-1], axis=1)[:, ::-1]
        Uv = np.maximum.accumulate(sub, axis=0); Dv = np.maximum.accumulate(sub[::-1, :], axis=0)[::-1, :]
        enc = (~sub) & Lh & Rh & Uv & Dv
        cy0, cy1, cx0, cx1 = c[0] - y0, c[1] - y0, c[2] - x0, c[3] - x0
        enc_a = int(enc[cy0:cy1 + 1, cx0:cx1 + 1].sum())
        wht = (~sub).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(wht, connectivity=4)
        closed = 0; open1 = 0
        H_, W_ = wht.shape
        for i in range(1, n):
            x, y, w, h, a = st[i]
            sides = (x == 0) + (y == 0) + (x + w >= W_) + (y + h >= H_)
            cyy, cxx = y + h / 2.0 + y0, x + w / 2.0 + x0
            inside = c[0] <= cyy <= c[1] and c[2] <= cxx <= c[3]
            if sides == 0 and inside: closed = max(closed, int(a))
            elif sides == 1:
                # open at one side: a white region reaching in from one side deeper than half the head (not a notch at its rim)
                dep = (w if (x == 0 or x + w >= W_) else h) / float(W_ if (x == 0 or x + w >= W_) else H_)
                if dep >= 0.5: open1 = max(open1, int(a))
        out.append(dict(page=p, where=r["where"], his=r["his"], kind=r["kind"], type=r.get("type"), hole=closed, open1=open1,
                        lt=lt, sp=sp, width=(c[3] - c[2] + D) / sp, hole_lt2=closed / float(lt * lt), open_lt2=open1 / float(lt * lt), enc_lt2=enc_a / float(lt * lt)))
    del B, z
json.dump(out, open(f"{L}/r5/kind.{PL}.json", "w"))
for kind in ("black", "hollow"):
    S = [o for o in out if o["kind"] == kind]
    h = np.array([o["hole_lt2"] for o in S]); w = np.array([o["width"] for o in S]); op = np.array([o["open_lt2"] for o in S])
    print(PL, kind, len(S), "closed hole (line-thickness squares) zero:", int((h == 0).sum()), "p50/p90/max %.2f %.2f %.2f" % tuple(np.percentile(h, [50, 90, 100])),
          "| open-at-one-side>0:", int((op > 0).sum()), "| width sp p5/p50/p95 %.2f %.2f %.2f" % tuple(np.percentile(w, [5, 50, 95])))
