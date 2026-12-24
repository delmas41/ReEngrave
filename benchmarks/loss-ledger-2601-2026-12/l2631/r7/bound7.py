"""L2631 r7 (d): both sides of each number still deciding, on heads his truth judges (right heads, re-paired, overrides on).
usage: bound7.py fs|bra ROWS.json [heights.json]"""
import json, sys, os, collections, statistics as S
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, fn = sys.argv[1], sys.argv[2]; HF = sys.argv[3] if len(sys.argv) > 3 else None
sys.argv = [sys.argv[0], PL]
sys.path.insert(0, f"{L}/r5"); sys.path.insert(0, f"{L}/r7")
import sc5, hisclef as HC, pair7 as P
sc5.OPEN = set(); sc5.EV.clear()
for p_ in HC.PAGES:
    for it in P.items(PL, p_):
        d = P.dia(it["truth"])
        if d is not None: sc5.EV[(p_, it["system"], it["staff"], it["cell"], it["t"])].add(d)
rows = [r for r in json.load(open(fn)) if r["lab"] == "right"]


def q5(v):
    v = sorted(x for x in v if x is not None)
    if not v: return "none"
    k = lambda f: v[min(len(v) - 1, int(f * (len(v) - 1)))]
    return "n=%d min %.2f p10 %.2f med %.2f p90 %.2f max %.2f" % (len(v), v[0], k(.1), k(.5), k(.9), v[-1])


print(PL)
# 1. end-line distance (0.55 / 0.70): his place says ON a line (q even -> through) or in a SPACE (q odd -> touch)
on, spc = [], []
for r in rows:
    e = r["f"].get("r5_end")
    if not e: continue
    (on if sc5.qh(r) % 2 == 0 else spc).append(e["dist"])
print(" end-line distance (spaces), his head ON the line:", q5(on))
print(" end-line distance (spaces), his head in the SPACE beyond:", q5(spc))
# 2. next line out from the staff (1.25 sp), 3. one head between (1.5 H), 4. ink further out (0.3 H)
for k in ("m_next_out_sp", "m_between_H"):
    v = [x for r in rows for x in (r["f"].get(k) or []) if x is not None]
    print(" %s on right heads: %s" % (k, q5(v)))
v = [r["f"].get("m_beyond_H") for r in rows if r["f"].get("m_beyond_H") is not None]
print(" m_beyond_H (head ink further out) on right heads: all", q5(v))
# 5. thin: head height against line thickness on this page (the cut "two line thicknesses" between them)
hl = [r["m"]["H"] / r["m"]["lt"] for r in rows if r.get("m") and "H" in r["m"]]
print(" head height / line thickness:", q5(hl))
# 6. step A lump: the part of a head-spacing a lump runs over a whole number of heads, against his number of heads at the stem
one, two = [], []
for r in rows:
    m = r.get("m") or {}; hc = r.get("hc") or {}
    if "cores" not in m or "h1" not in m: continue
    c = m["cores"][m["i0"]]; h = (c[1] - c[0] + 1 - m["h1"]) / m["sp"]
    n = hc.get("n")
    if n == 1: one.append(h)
    elif n == 2: two.append(h)
print(" step A lump length past one head (head-spacings), his ONE head:", q5(one))
print(" step A lump length past one head, his TWO heads in the lump:", q5(two))
# 7. rule N: heights of neighbouring READ heads at one place and one step apart
if HF:
    H = {int(k): v for k, v in json.load(open(HF)).items()}
    allr = json.load(open(fn.replace("rows.", "run.").replace(".P1", ".K0"))) if False else None
