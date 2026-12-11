"""ROADMAP 2.421 (read-only): the Litolff rise 361 -> 368 (45.1 -> 46.0 per page), run by run, matched by place.
Reads the two arms' `trace_arcs.py` output, `extract_boxes.py` boxes and the ranking's symbols (notes the file writes).
usage: rise.py  (scratchpad paths below)"""
import collections
import json
import sys

S = sys.argv[1]
K = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261210-night/compare/rank/"
arm = {}
for a in ("base", "tag"):
    t = json.load(open(S + "t_lit_%s.json" % a))
    b = json.load(open(S + "box_lit_%s.json" % a))
    s = json.load(open(K + "litolff.%s.symbols.json" % a))
    notes = [h for h in s["hosts"] if h["kind"] == "note"]
    keys = {h["rg"] for h in notes}
    pg = collections.defaultdict(list)
    for h in notes:
        pg[h["page"]].append(h["box"])
    arm[a] = dict(t=t, b=b, keys=keys, pg=pg)


def in_file(a, key):
    A = arm[a]
    if key in A["keys"]:
        return True
    bx = A["b"].get(key)
    if not isinstance(bx, list) or len(bx) != 4:
        return False
    cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
    return any(w[0] - 2 <= cx <= w[2] + 2 and w[1] - 2 <= cy <= w[3] + 2 for w in A["pg"][int(key.split("/")[1])])


def centre(b):
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


# 1. the page runs: abstained set base vs tag, matched by place (page, centre within 1.5 sp)
def abst(a):
    return [r for r in arm[a]["t"]["rows"] if r["status"] == "abstained" and r["bbox"]]


def match(rs_a, rs_b, tol=24.0):
    used, out = set(), []
    for r in rs_a:
        ca = centre(r["bbox"])
        best = None
        for i, q in enumerate(rs_b):
            if i in used or q["page"] != r["page"]:
                continue
            cb = centre(q["bbox"])
            d = abs(ca[0] - cb[0]) + abs(ca[1] - cb[1])
            if d <= tol and (best is None or d < best[0]):
                best = (d, i)
        if best:
            used.add(best[1])
            out.append((r, rs_b[best[1]]))
        else:
            out.append((r, None))
    return out, [q for i, q in enumerate(rs_b) if i not in used]


ab, at = abst("base"), abst("tag")
m, only_tag = match(at, ab)
print("abstained runs: base %d, tag %d; tag runs with no base run at that place: %d; base runs with no tag run: %d" % (
    len(ab), len(at), sum(1 for _r, q in m if q is None), len(only_tag)))
for r, q in m:
    if q is None:
        print("   NEW in tag:", r["page"], r["why"], r["codes"], [int(v) for v in r["bbox"]])
for q in only_tag:
    print("   GONE from tag:", q["page"], q["why"], q["codes"], [int(v) for v in q["bbox"]])
chg = [(r, q) for r, q in m if q is not None and (r["why"], r["codes"]) != (q["why"], q["codes"])]
print("same place, different reason:", len(chg))
for r, q in chg:
    print("   ", r["page"], [int(v) for v in r["bbox"]], "base:", q["why"], q["codes"], "-> tag:", r["why"], r["codes"])

# 2. old-fallback slur curves: end note in the file, base vs tag
cb, ct = arm["base"]["t"]["bound_slur_curves_old_fallback"], arm["tag"]["t"]["bound_slur_curves_old_fallback"]
print("old-fallback bound slur curves: base %d tag %d" % (len(cb), len(ct)))
for k in sorted(set(cb) | set(ct)):
    sb = None if k not in cb else [x for x in ("start", "stop") if not in_file("base", cb[k][x])]
    st = None if k not in ct else [x for x in ("start", "stop") if not in_file("tag", ct[k][x])]
    if sb != st:
        c = ct.get(k) or cb.get(k)
        print("   curve", k, "pieces base/tag", (cb.get(k) or {}).get("pieces"), (ct.get(k) or {}).get("pieces"), "missing end base:", sb, "tag:", st, c["start"], c["stop"])

# 3. written page runs whose end note is not in the file, base vs tag, matched by place
def wnif(a):
    out = []
    for r in arm[a]["t"]["rows"]:
        if r["status"] == "written" and r["bbox"]:
            bad = [s for s, e in r["ends"].items() if e.get("head") and not in_file(a, e["head"])]
            if bad:
                out.append(dict(r, bad=bad))
    return out


wb, wt = wnif("base"), wnif("tag")
mm, only_t = match(wt, wb)
print("written runs with an end note not in the file: base %d, tag %d" % (len(wb), len(wt)))
for r, q in mm:
    if q is None:
        print("   NEW in tag:", r["page"], r["kind"], r["bad"], [int(v) for v in r["bbox"]], {s: e.get("head") for s, e in r["ends"].items()})
for q in only_t:
    print("   GONE from tag:", q["page"], q["kind"], q["bad"], [int(v) for v in q["bbox"]])

# 4. which written notes vanished between the arms near those runs (by place)
def host_set(a):
    s = json.load(open(K + "litolff.%s.symbols.json" % a))
    return [(h["page"], round(centre(h["box"])[0]), round(centre(h["box"])[1]), h["rg"], h.get("pitch"), h.get("type")) for h in s["hosts"] if h["kind"] == "note"]


hb, ht = host_set("base"), host_set("tag")
tb = {(p, x // 6, y // 6) for p, x, y, *_ in ht}
lost = [h for h in hb if (h[0], h[1] // 6, h[2] // 6) not in tb and not any((h[0], h[1] // 6 + dx, h[2] // 6 + dy) in tb for dx in (-1, 0, 1) for dy in (-1, 0, 1))]
print("notes written in base and not at that place in tag:", len(lost))
for h in lost[:40]:
    print("   ", h)
