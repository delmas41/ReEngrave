"""2.599 round 4: for every unread sign of the population (C + D own-unread) and every kept sign, the sign zone's strokes that the reader BLOCKS as a head's
ink (`real_head_strokes`), and why: a detector notehead box holds the stroke (the detector read the sign as a notehead -- `sign_boxed_as_head`), or only
the solid-blob rule (area and fill, `solid_only`); and whether that stroke touches this note's own head box (within 1 px: `touches_own_head`).
usage: blocked_why.py TRACE RP_TPL REGROUP OUT"""
import json, sys, collections
T = json.load(open(sys.argv[1])); rp_tpl = sys.argv[2]; G = json.load(open(sys.argv[3])); OUT = sys.argv[4]
key = lambda r: (r["page"], r["where"], r["his"])
tr = {}
for r in T:
    tr.setdefault(key(r) + (r["side"],), r)
RP = {}


def rp(p):
    if p not in RP:
        RP[p] = json.load(open(rp_tpl % p)); RP[p]["blocked"] = set(RP[p]["blocked"])
    return RP[p]


def b4(s):
    x, y, w, h = s["box"]; return [x, y, x + w, y + h]


def share(b, h):
    ix = min(b[2], h[2]) - max(b[0], h[0]); iy = min(b[3], h[3]) - max(b[1], h[1])
    return 0.0 if ix <= 0 or iy <= 0 else ix * iy / max(1.0, (b[2] - b[0]) * (b[3] - b[1]))


out = []
for g in G:
    side = "kept" if g["pop"] == "kept" else "lost"
    r = tr.get(key(g) + (side,))
    if not r or not r.get("head_box"):
        continue
    d = rp(r["page"]); sp, hb = r["sp"], r["head_box"]; hcy = (hb[1] + hb[3]) / 2
    zone = (hb[0] - 1.8 * sp, hcy - 2.2 * sp, hb[0] + 0.15 * sp, hcy + 2.2 * sp)
    row = dict(pop=g["pop"], page=g["page"], where=g["where"], his=g["his"], kind=g["kind"], blocked=[])
    for s in d["strokes"]:
        b = b4(s); cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        if not (zone[0] <= cx <= zone[2] and zone[1] <= cy <= zone[3]) or s["i"] not in d["blocked"]:
            continue
        own_head = share(b, hb) >= 0.5
        if own_head:
            continue                                   # the note's own head
        boxed = any(h[1] >= 0.5 and share(b, h[0]) >= 0.5 for h in d["heads"])
        touch = b[2] >= hb[0] - 1 and b[0] <= hb[2] and b[1] <= hb[3] and b[3] >= hb[1]
        row["blocked"].append(dict(i=s["i"], box=b, why="sign_boxed_as_head" if boxed else "solid_only", touches_own_head=touch))
    out.append(row)
json.dump(out, open(OUT, "w"), indent=0)
for pop in ("lost", "kept"):
    rows = [x for x in out if (x["pop"] == "kept") == (pop == "kept")]
    c = collections.Counter()
    for x in rows:
        ws = {b["why"] for b in x["blocked"]}
        c["any blocked"] += bool(ws)
        c["sign boxed as a head"] += "sign_boxed_as_head" in ws
        c["solid blob only"] += ws == {"solid_only"}
        c["blocked piece touches own head"] += any(b["touches_own_head"] for b in x["blocked"])
    print(pop, len(rows), dict(c))
