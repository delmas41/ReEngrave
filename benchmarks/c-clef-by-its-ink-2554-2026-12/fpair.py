"""ROADMAP 2.554 step 0: do the real header-by-ink F clefs show TWO SEPARATE DOTS (`clef_pagewide.f_dot_pairs`: two small ink pieces of dot size,
one either side of the F line, paper round each), and what does the same test say on the alto clefs the record read as F? TEST TOOLING.
   python3 fpair.py OUT.json"""
import sys, os, json
import numpy as np
sys.path.insert(0, "."); sys.path.insert(0, "benchmarks/c-clef-by-its-ink-2554-2026-12")
import probe as P
import replay_2488 as RP
from tools.omr.staged import clef_pagewide as CP
os.environ[CP.ENV_F_NEVER_ON_C_UPRIGHTS] = "0"
CENSUS = json.load(open(P.SC + "/census.json"))
WRONG_F = {"moz": ["staff/0/1/7", "staff/4/1/7", "staff/16/1/7", "staff/20/0/7"],
           "tch": ["staff/136/0/14", "staff/137/0/2", "staff/137/1/2", "staff/137/2/2", "staff/138/0/2", "staff/138/1/2", "staff/138/2/2", "staff/139/0/2", "staff/139/1/2", "staff/139/2/2",
                   "staff/140/0/2", "staff/140/1/2", "staff/140/2/4", "staff/145/0/14", "staff/142/0/0"]}
out = {}
items = []
for k, rows in CENSUS.items():
    for sub, kind, fam, wit in rows:
        if fam == "F" and "clef_column" in wit:
            items.append((k, sub, "ink-read F"))
for k, l in WRONG_F.items():
    for sub in l:
        if (k, sub, "ink-read F") not in items:
            items.append((k, sub, "alto read as F"))
items.sort(key=lambda t: (t[0], int(t[1].split("/")[1])))
cache = {}
for k, sub, lab in items:
    _, pg, si, li = sub.split("/"); pg, si, li = int(pg), int(si), int(li)
    if (k, pg) not in cache:
        cache.clear(); cache[(k, pg)] = RP.page_binary(P.pdf_of(k), pg)
    h = P.header(k, pg, si, li, b=cache[(k, pg)])
    if h is None: continue
    ink, ll, sp, xa, xb = h["ink"], h["lines"], h["sp"], h["xa"], h["xb"]
    place = [xa, ll[0] - 2.5 * sp, xb, ll[4] + 2.5 * sp]
    bl = CP.barline_left_of(ink, ll, sp, place[0] - 0.5 * sp, place[0] + 0.8 * sp)
    if bl is not None and bl + 1 < place[2]: place = [float(bl + 1), place[1], place[2], place[3]]
    pc = CP.glyph_piece(ink, place, ll, sp)
    if pc is None: out[f"{k}:{sub}"] = {"label": lab, "why": "no piece"}; continue
    box = pc["box"]
    pairs = CP.f_dot_pairs(ink, ll, sp, box[0], box[2] + 1.0 * sp)
    body = CP.f_body(ink, box, ll, sp, wide=True)
    out[f"{k}:{sub}"] = {"label": lab, "n_pairs": len(pairs), "pairs": [[round(p["x_left"]), round(p["x_right"]), round(p["y_mid"])] for p in pairs[:2]],
                         "body_top_sp": round((body[1] - ll[0]) / sp, 2) if body else None, "piece_right": round(box[2]), "sp": round(sp, 1)}
json.dump(out, open(sys.argv[1], "w"), indent=0)
for k, v in out.items(): print(k, v)
