"""ROADMAP 2.554 round 2 item 3: the F clef's two dots BY INK COMPONENT. For each header F read (ink-read F, box-read F) and the wrong cases, in the
dot window right of the clef body (lines cleared, long vertical strokes cleared as `_dot_mask` does): the connected pieces of ink, their size in
staff spaces, and whether two stand one in each of the two top spaces, each alone (no other ink touching it). TEST TOOLING.
   python3 fcomp.py OUT.json"""
import sys, os, json
import numpy as np, cv2
sys.path.insert(0, "."); sys.path.insert(0, "benchmarks/c-clef-by-its-ink-2554-2026-12")
import probe as P
import replay_2488 as RP
from tools.omr.staged import clef_pagewide as CP
os.environ[CP.ENV_F_NEVER_ON_C_UPRIGHTS] = "0"
CENSUS = json.load(open(P.SC + "/census.json"))
EXTRA = {"tch": ["staff/142/0/0"], "brh": ["staff/22/1/9"]}
items = []
for k, rows in CENSUS.items():
    for sub, kind, fam, wit in rows:
        if fam == "F":
            items.append((k, sub, "F by " + ("ink" if "clef_column" in wit else "box")))
for k, l in EXTRA.items():
    for sub in l: items.append((k, sub, "wrong"))
items.sort(key=lambda t: (t[0], int(t[1].split("/")[1])))
out, cache = {}, {}
for k, sub, lab in items:
    _, pg, si, li = sub.split("/"); pg, si, li = int(pg), int(si), int(li)
    if (k, pg) not in cache:
        cache.clear(); cache[(k, pg)] = RP.page_binary(P.pdf_of(k), pg)
    try:
        h = P.header(k, pg, si, li, b=cache[(k, pg)])
    except Exception as e:
        continue
    if h is None: continue
    ink, ll, sp, xa, xb = h["ink"], h["lines"], h["sp"], h["xa"], h["xb"]
    place = [xa, ll[0] - 2.5 * sp, xb, ll[4] + 2.5 * sp]
    bl = CP.barline_left_of(ink, ll, sp, place[0] - 0.5 * sp, place[0] + 0.8 * sp)
    if bl is not None and bl + 1 < place[2]: place = [float(bl + 1), place[1], place[2], place[3]]
    pc = CP.glyph_piece(ink, place, ll, sp)
    if pc is None: continue
    box = pc["box"]
    fd = CP.f_dot_places(ink, box, ll, sp)
    if fd.get("x") is None: continue
    H, W = ink.shape
    ya, yb = int(ll[0] - sp), int(ll[2] + sp)
    xa2, xb2 = int(fd["x"] - 1.0 * sp), int(fd["x"] + 1.0 * sp)
    m = CP._dot_mask(ink, ya, yb, xa2, xb2, ll, sp)
    n, lab_im, st, cen = cv2.connectedComponentsWithStats(m, connectivity=8)
    # the piece ink in each of the two top spaces AT the dot column (the squares `f_dot_places` measured): its size, whole, not cut at the window
    def piece_at(lo, hi):
        cx = int(fd["x"] - xa2)
        best = None
        for i in range(1, n):
            x, y, w, hh, a = st[i]
            cy = ya + y + hh / 2.0
            if x - 2 <= cx <= x + w + 2 and lo <= cy <= hi and a >= 0.02 * sp * sp:
                if best is None or a > best[4]: best = (x, y, w, hh, a)
        if best is None: return None
        x, y, w, hh, a = best
        return {"w_sp": round(float(w) / sp, 2), "h_sp": round(float(hh) / sp, 2), "area_sp2": round(float(a) / sp / sp, 3), "touches_window_edge": bool(x == 0 or x + w >= m.shape[1])}
    up, lo_ = piece_at(ll[0], ll[1]), piece_at(ll[1], ll[2])
    small = lambda c: c is not None and c["w_sp"] <= 0.75 and c["h_sp"] <= 0.75 and not c["touches_window_edge"]
    out[f"{k}:{sub}"] = {"label": lab, "fill": [fd["upper"], fd["lower"]], "upper": up, "lower": lo_, "two_small_separate": bool(small(up) and small(lo_))}
json.dump(out, open(sys.argv[1], "w"), indent=0)
for k, v in out.items(): print(k, v["label"], v["fill"], v["two_small_separate"], (v["upper"] or {}).get("w_sp"), (v["upper"] or {}).get("h_sp"), (v["lower"] or {}).get("w_sp"), (v["lower"] or {}).get("h_sp"))
