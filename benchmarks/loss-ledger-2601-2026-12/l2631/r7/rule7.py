"""L2631 r7 rules for SILENT heads, tried one at a time outside the pipeline, on a finder run (run.PL.TAG.json -> run.PL.TAG+RULE.json).
Never reads his truth. usage: rule7.py fs|bra IN_TAG OUT_TAG RULES   (RULES comma list: N = neighbours at one height)

RULE N (ours; a musician's words): notes printed side by side at the same height on the page, on one staff, in one bar, stand on
the same line or space -- a run of notes shares its ledger lines' height. A head the finder cannot read takes the place the finder
READ for a neighbour beside it whose head stands at the same height, each measured against its own staff's outer line at its own
x (the line's ink found at the head's x, never the staff's straight value). NEVER across a barline; never from a neighbour that was
itself given a place by this rule; never where the read neighbours at that height disagree; never when a head of a different
height stands between them on that side; never where the two heights differ by more than SAME of this page's head height (a step moves a head by about
half its own height: the boundary is shown both sides on read pairs in the report).
"""
import json, sys, os, collections
import numpy as np
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TIN, TOUT, RULES = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(",")
SAME = float(os.environ.get("SAME", "0.20"))   # of a head height (this page's own head)
MAXGAP = float(os.environ.get("MAXGAP", "4.0"))   # heads apart at most this many head widths per hop (beside, not across the bar)
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
rows = json.load(open(f"{L}/r7/run.{PL}.{TIN}.json"))


def local_line(B, x, y_rec, sp, lt):
    """the staff's outer line's ink row at column x: the dark run nearest the recorded line, within half a space; None if none"""
    x = int(round(x)); best = None
    for dx in (0, -2, 2, -4, 4):
        xx = x + dx
        if not (0 <= xx < B.shape[1]): continue
        col = B[max(0, int(y_rec - sp / 2)):int(y_rec + sp / 2), xx]
        ys = np.flatnonzero(col)
        if not len(ys): continue
        # runs
        runs = []; s = ys[0]; pr = ys[0]
        for y in ys[1:]:
            if y != pr + 1: runs.append((s, pr)); s = y
            pr = y
        runs.append((s, pr))
        runs = [(a, b) for a, b in runs if b - a + 1 <= 2 * lt + 1]
        if not runs: continue
        a, b = min(runs, key=lambda t: abs((t[0] + t[1]) / 2 + int(y_rec - sp / 2) - y_rec))
        c = (a + b) / 2 + int(y_rec - sp / 2)
        if best is None or abs(c - y_rec) < abs(best - y_rec): best = c
    return best


def head_y(r):
    m = r["m"]
    if not m or "cores" not in m or m.get("i0") is None: return None
    c = m["cores"][m["i0"]]
    return (c[0] + c[1]) / 2.0


out = [dict(r, f=dict(r["f"])) for r in rows]
heights = {}
for p in sorted(set(r["page"] for r in out)):
    z = np.load(f"{L}/r3/ras/{PL}.p{p}.npz"); shp = tuple(z["shape"])
    B = np.unpackbits(z["bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
    for i, r in enumerate(out):
        if r["page"] != p or not r.get("box") or not r.get("m") or "sp" not in r["m"]: continue
        st = pf[PF[p]]["pages"][str(p)]["staves"].get(f"staff/{p}/{r['sys']}/{r['staff']}")
        if not st: continue
        m = r["m"]; hy = head_y(r)
        if hy is None: continue
        yrec = st["staff_lines"][0] if r["side"] == "above" else st["staff_lines"][-1]
        xl = m["hl"] - 0.75 * m["W"]          # just left of the head, where the staff line runs clear of it
        ly = local_line(B, xl, yrec, m["sp"], m["lt"])
        if ly is None: ly = local_line(B, m["hr"] + 0.75 * m["W"], yrec, m["sp"], m["lt"])
        if ly is None: continue
        heights[i] = ((ly - hy) if r["side"] == "above" else (hy - ly)) / m["H"]     # in this page's own head heights
    del B, z

# the boundary for SAME: neighbouring heads both READ and both right against his bar (where the finder speaks on a right head it
# agrees with his place every time, so these are his places): height difference at one place, and one step apart
_g = collections.defaultdict(list)
for i, r in enumerate(out):
    if i in heights and r["lab"] == "right" and r["f"].get("ok"): _g[(r["page"], r["sys"], r["staff"], r["cell"], r["side"])].append(i)
same_, step_ = [], []
for idx in _g.values():
    idx = sorted(idx, key=lambda i: out[i]["box"][0])
    for a_, b_ in zip(idx, idx[1:]):
        if abs(out[a_]["box"][0] - out[b_]["box"][0]) < 0.5 * out[a_]["m"]["W"]: continue
        dq = abs(out[a_]["f"]["q"] - out[b_]["f"]["q"]); dh = abs(heights[a_] - heights[b_])
        (same_ if dq == 0 else step_ if dq == 1 else []).append(dh)
def _q(v):
    v = sorted(v)
    return "n=%d max %.2f p90 %.2f med %.2f" % (len(v), v[-1], v[int(.9 * (len(v) - 1))], v[len(v) // 2]) if v else "none"
def _q2(v):
    v = sorted(v)
    return "n=%d min %.2f p10 %.2f med %.2f" % (len(v), v[0], v[int(.1 * (len(v) - 1))], v[len(v) // 2]) if v else "none"
print(PL, "height difference (head heights) of neighbouring read right heads: same place", _q(same_), "| one step apart", _q2(step_), file=sys.stderr)
if "N" in RULES:
    groups = collections.defaultdict(list)
    for i, r in enumerate(out):
        if i in heights: groups[(r["page"], r["sys"], r["staff"], r["cell"], r["side"])].append(i)
    given = {}
    for g, idx in groups.items():
        idx = sorted(set(idx), key=lambda i: out[i]["box"][0])
        # one head per printed position (twins: two rows on one box)
        for k, i in enumerate(idx):
            r = out[i]
            if r["f"].get("ok"): continue
            W = r["m"]["W"]; cands = []
            for step in (-1, 1):
                j = k + step; last_x = r["box"][0]
                while 0 <= j < len(idx):
                    o = out[idx[j]]
                    if abs(o["box"][0] - r["box"][0]) < 0.5 * W: j += step; continue        # the same head (a twin row)
                    if abs(o["box"][0] - last_x) > MAXGAP * W: break
                    if abs(heights[idx[j]] - heights[i]) > SAME: break                         # a head of another height between
                    if o["f"].get("ok"): cands.append(o["f"]["q"]); break
                    last_x = o["box"][0]; j += step
            if cands and len(set(cands)) == 1:
                given[i] = cands[0]
    for i, q in given.items():
        out[i]["f"] = dict(out[i]["f"], ok=True, q=q, how="N:neighbour_at_one_height", was=out[i]["f"].get("why"))
    print(PL, "rule N gave", len(given), file=sys.stderr)
json.dump(out, open(f"{L}/r7/run.{PL}.{TOUT}.json", "w"), default=float)
json.dump({str(k): v for k, v in heights.items()}, open(f"{L}/r7/heights.{PL}.{TIN}.json", "w"))
