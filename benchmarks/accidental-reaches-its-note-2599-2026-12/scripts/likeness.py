"""2.599 count: the likenesses, both sides. For every lost and every kept note: the sign's KIND (Sean's pitch against ours / the sign we read),
whether the note is the first in its bar, whether a tie runs into it, and what the stroke map made of the ink just left of the head:
  FILLED BLOCK: strokes the stroke map cut from ONE fused piece (`joined_to`), none a staff-line scrap, a curve or a stem-long upright, about one
  sign tall (>= 3 spaces) and narrow (<= 1.1 spaces) -- a sign whose inside the scan has filled in.
usage: likeness.py CLASSES TRACE RP_TPL OUT"""
import json, sys, collections

C = json.load(open(sys.argv[1]))
T = {(r["side"], r["where"], r["page"], r.get("rg")): r for r in json.load(open(sys.argv[2]))}
tpl, OUT = sys.argv[3], sys.argv[4]
RP = {}


def rp(p):
    if p not in RP:
        d = json.load(open(tpl % p))
        d["by_i"] = {s["i"]: s for s in d["strokes"]}
        RP[p] = d
    return RP[p]


def b4(s):
    x, y, w, h = s["box"]
    return [x, y, x + w, y + h]


def joined_group(d, i):
    seen, todo = set(), [i]
    while todo:
        j = todo.pop()
        if j in seen or j not in d["by_i"]:
            continue
        seen.add(j)
        todo.extend(int(k) for k, _w in d["by_i"][j]["joined"])
    return sorted(seen)


def kind_of(c, r):
    if c["side"] == "kept":
        s = (r.get("host_sub") or {}).get("accidental") or []
        return s[0] if s else "?"
    his, ours = c["his"], c["ours"] or ""
    if "#" in his:
        return "sharp"
    if len(his) >= 3 and his[1] == "b":
        return "flat"
    return "natural"


out = []
for c in C:
    r = T[(c["side"], c["where"], c["page"], c.get("rg"))]
    d = rp(c["page"])
    sp, hb = c["sp"], r["head_box"]
    hcy = (hb[1] + hb[3]) / 2
    best = None
    for i in c.get("zone_ids") or []:
        g = joined_group(d, i)
        if len(g) < 2:
            continue
        ms = [d["by_i"][m] for m in g]
        bx = [min(b4(s)[0] for s in ms), min(b4(s)[1] for s in ms), max(b4(s)[2] for s in ms), max(b4(s)[3] for s in ms)]
        h, w = (bx[3] - bx[1]) / sp, (bx[2] - bx[0]) / sp
        bad = any(s["kind"] in ("horizontal", "curve") or (s["kind"] == "vertical" and s["len"] >= 1.5) for s in ms)
        f = dict(n=len(g), h=round(h, 2), w=round(w, 2), clean=not bad, gap=round((hb[0] - bx[2]) / sp, 2))
        if best is None or (f["clean"], f["h"]) > (best["clean"], best["h"]):
            best = f
    filled = bool(best and best["clean"] and best["h"] >= 3.0 and best["w"] <= 1.1)
    out.append(dict(side=c["side"], where=c["where"], page=c["page"], his=c["his"], ours=c["ours"], seen=c["seen"], stage=c["stage"],
                    kind=kind_of(c, r), first=(c["beat"] == 0.0), tied_in=c.get("tied_in"), zone_h=c.get("zone_h_sp"), block=best, filled_block=filled,
                    staff_kind=("string" if any(k in c["where"] for k in ("Violin", "Viola", "Cello", "Contrabass", "Bass")) else "wind")))
json.dump(out, open(OUT, "w"), indent=0)
L = [o for o in out if o["side"] == "lost"]
K = [o for o in out if o["side"] == "kept"]
for name, f in (("filled block (any kind)", lambda o: o["filled_block"]),
                ("filled block, natural", lambda o: o["filled_block"] and o["kind"] == "natural"),
                ("first note of its bar", lambda o: o["first"]),
                ("string staff", lambda o: o["staff_kind"] == "string"),
                ("natural", lambda o: o["kind"] == "natural"),
                ("sharp", lambda o: o["kind"] == "sharp"),
                ("flat", lambda o: o["kind"] == "flat"),
                ("no sign-high ink left of the head", lambda o: (o["zone_h"] or 0) < 1.8),
                ("tie runs in", lambda o: o["tied_in"])):
    print("%-36s lost %3d of %d   kept %3d of %d" % (name, sum(1 for o in L if f(o)), len(L), sum(1 for o in K if f(o)), len(K)))
print("filled-block natural, kept side, by first stage:", collections.Counter(o["stage"] for o in K if o["filled_block"] and o["kind"] == "natural"))
print("filled-block, lost side, by stage:", collections.Counter(o["stage"] for o in L if o["filled_block"]))
print("filled-block, lost side, by kind:", collections.Counter(o["kind"] for o in L if o["filled_block"]))
