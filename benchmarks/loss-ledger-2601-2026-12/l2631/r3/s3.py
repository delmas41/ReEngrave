"""L2631 r3 driver (read-only): the finder on every far head of round 2's cases, from the cached rasters. Also his number of heads
in the mass at that stem: his notes at the same staff and onset that chain to his note by thirds (each a third from the next),
counted only in the rows the finder reads (from the staff's second line outward).
usage: STEP=n s3.py fs|bra|nov TAG"""
import json, sys, os, re, collections, importlib
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r2")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r3")
import numpy as np
import finder3 as F
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
R = os.path.expanduser("~/Desktop/ReEngrave-measure-raw-1223/report")
PL = sys.argv[1]; TAG = sys.argv[2]
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"},
      "nov": {4: "nov", 5: "nov"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
rows = json.load(open(f"{L}/cases.{PL}.json"))["rows"]
ST = "CDEFGAB"
def dia(s):
    m = re.fullmatch(r"([A-G])([#bnx]*)(-?\d)", s or "")
    return int(m.group(3)) * 7 + ST.index(m.group(1)) if m else None
ev = collections.defaultdict(set)
if PL != "nov":
    for p in sorted(set(r["page"] for r in rows)):
        sc = R + (f"/truth/score.new.p{p}.json" if PL == "fs" else f"/brahms/truth/score.new.p{p}.json")
        for it in json.load(open(sc))["items"]:
            if it["kind"] == "pitch" and dia(it["truth"]) is not None:
                ev[(p, it["system"], it["staff"], it["cell"], it["t"])].add(dia(it["truth"]))
def his_mass(r):
    s = ev.get((r["page"], r["sys"], r["staff"], r["cell"], r["t"]))
    if not s: return None
    top = r["clef_used"]
    qf = (lambda d: d - top) if r["side"] == "above" else (lambda d: (top - d) - 8)
    d0 = dia(r["his"]); ch = {d0}
    for step in (2, -2):
        d = d0 + step
        while d in s: ch.add(d); d += step
    return sum(1 for d in ch if qf(d) >= -2), sum(1 for d in ch if qf(d) >= -1), len(s)
def sizes(p):
    d = pf[PF[p]]; pg = d["pages"][str(p)]["sizes"]; doc = d["pages"].get("document", {})
    def get(kind):
        return pg.get(kind) if (pg.get(kind) or {}).get("n", 0) >= 6 else doc.get(kind)
    b, h, l = get("black"), get("half"), pg.get("staff_line")
    return dict(Hb=b["height_sp"]["median"], Wb=b["width_sp"]["median"], Hh=(h or b)["height_sp"]["median"], Wh=(h or b)["width_sp"]["median"],
                lt=l["thickness_px"]["median"])
def q_of(pos, side): return -pos if side == "above" else pos - 8
import pickle
CP = f"{L}/r3/cache.{PL}.pkl"
if os.path.exists(CP): F.CACHE.update(pickle.load(open(CP, "rb")))
out = []
ONLY = [int(x) for x in os.environ.get("PAGES", "").split(",") if x]
SEL = os.environ.get("SEL")
for p in sorted(set(r["page"] for r in rows)):
    if ONLY and p not in ONLY: continue
    z = np.load(f"{L}/r3/ras/{PL}.p{p}.npz"); shp = tuple(z["shape"]); B = np.unpackbits(z["bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
    d = pf[PF[p]]; sz0 = sizes(p)
    for r in rows:
        if r["page"] != p or not r.get("box"): continue
        if SEL and r["lab"] != SEL: continue
        st = d["pages"][str(p)]["staves"].get(f"staff/{p}/{r['sys']}/{r['staff']}")
        if not st: continue
        sz = dict(sz0, key=(p, tuple(r["box"]), r["side"]), kind=("hollow" if r["type"] in ("half", "whole", "breve") else "black"))
        try:
            f = F.find(B, r["box"], st["staff_lines"], r["side"], sz, debug=bool(os.environ.get("DBG")))
        except Exception as e:
            import traceback; f = dict(ok=False, why="error:" + repr(e)[:120]); traceback.print_exc() if os.environ.get("TB") else None
        hm = his_mass(r) if PL != "nov" else None
        out.append(dict(r, f=f, kind=sz["kind"], lt=sz["lt"], his_mass=hm,
                        q_ours=q_of(r["ours_pos"], r["side"]) if "ours_pos" in r else None,
                        q_his=q_of(r["his_pos"], r["side"]) if "his_pos" in r else None))
    print(p, len(out), flush=True, file=sys.stderr); del B
pickle.dump(F.CACHE, open(CP, "wb"))
json.dump(out, open(f"{L}/r3/run.{PL}.{TAG}.json", "w"), default=float)
