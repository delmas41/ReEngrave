"""2.593 r15 step 2: five witnesses to a head's place, each measured both ways (population of two-step heads; control of right agreed heads).
Outside the pipeline; reads the gathered records (r13read), today's ON file (6c45f4d95 replay), his bar truth, and the page raster.
Boxes only say where to look; every witness reads the ink."""
import sys, re, json, collections, pickle, random
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a9032957f80b2958c")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/probe-S")
import ovals as O
from tools.omr.staged import bar_truth as BT
from tools.omr.staged.judged import iter_array
S = "/private/tmp/claude-501/s/939606582134/scratchpad/"
REC = S + "r13read/out/work/%s.on.gathered.record.json"
ON = {"litolff": S + "r14/replay/litolff-ink2/litolff.on.musicxml", "brahms": S + "r14/replay/brahms-ink/brahms.on.musicxml"}
PAGES = {"litolff": [2, 4, 6, 8, 9, 10], "brahms": [4]}
HOLLOW_CLS = ("noteheadHalf", "noteheadWhole", "noteheadDoubleWhole")
random.seed(15)

def dia(p):
    m = re.match(r"([A-G])[#bx]*(-?\d+)", p or ""); return None if not m else "CDEFGAB".index(m.group(1)) + 7 * int(m.group(2))

def notes(xml):
    t = open(xml).read(); out = {}
    for m in re.finditer(r'<note rg="([^"]+)"([^>]*)>(.*?)</note>', t, re.S):
        b = m.group(3); p = re.search(r"<step>(\w)</step>\s*(?:<alter>(-?\d)</alter>)?\s*<octave>(\d)</octave>", b)
        if not p: continue
        g = None
        for gm in re.finditer(r"reengrave:guessed (\{.*?\})</other-notation>", b):
            try: j = json.loads(gm.group(1))
            except Exception: continue
            for e in [j] + list(j.get("also") or []):
                if e.get("quantity") == "pitch": g = e
        out[m.group(1)] = dict(got=p.group(1) + p.group(3), blue="1F6FEB" in m.group(2), g=g)
    return out

def load(plate):
    keep = set(PAGES[plate]); D = dict(box={}, lines={}, ink={}, pos={})
    for o in iter_array(REC % plate, "observations"):
        s = o.get("subject") or ""; q = o["quantity"]
        try: pg = int(s.split("/")[1])
        except Exception: continue
        if pg not in keep: continue
        if q == "glyph_box" and str(o["value"][0]).startswith("notehead"):
            bb = (o.get("detail") or {}).get("bbox_page_px")
            if bb: D["box"][s] = (o["value"][0], bb)
        elif q == "staff_lines": D["lines"][s] = o["value"]
        elif q == "notehead_staff_position_ink": D["ink"][s] = o.get("detail") or {}
        elif q == "notehead_staff_position": D["pos"][s] = o["value"]
    D["notes"] = notes(ON[plate])
    res = BT.score_file(open(ON[plate]).read(), plate, PAGES[plate])
    P = {}; V = {}
    for it in res["items"]:
        if not it.get("got"): continue
        k = (it["page"], it["system"], it["staff"], it["cell"], dia(it["got"]))
        if it["kind"] == "pitch": P.setdefault(k, []).append(it)
        elif it["kind"] == "value": V.setdefault(k, []).append(it)
    D["P"], D["V"] = P, V
    return D

def cellkey(s): return tuple(int(x) for x in s.split("/")[1:5])

def staff_anchor(D, s):
    p, sy, st, _ = cellkey(s); L = D["lines"].get("staff/%d/%d/%d" % (p, sy, st))
    return None if not L else float(np.mean(L))

_ink = {}
def ink(plate, p):
    if (plate, p) not in _ink: _ink[(plate, p)] = O.ink_of(plate, p)
    return _ink[(plate, p)]

def posf(L, y):
    L = list(L); g = (L[4] - L[0]) / 4.0
    if y <= L[0]: return (y - L[0]) / (g / 2)
    if y >= L[4]: return 8 + (y - L[4]) / (g / 2)
    i = min(3, int(np.searchsorted(L, y)) - 1); return 2 * i + 2 * (y - L[i]) / (L[i + 1] - L[i])

def yof(L, p):
    L = list(L); g = (L[4] - L[0]) / 4.0
    if p <= 0: return L[0] + p * g / 2
    if p >= 8: return L[4] + (p - 8) * g / 2
    i = min(3, int(p // 2)); return L[i] + (p - 2 * i) / 2 * (L[i + 1] - L[i])

def head_ink(plate, D, s):
    """The head's own ink: the oval component nearest the box centre after the lines are bridged and the stems set aside."""
    cls, bb = D["box"][s]; p = cellkey(s)[0]; I = ink(plate, p)
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    an = staff_anchor(D, s)
    L = O.local_lines(I, cx, an if an is not None else cy, O.SP[plate])
    if L is None: return None
    m = O.measure(plate, p, bb, lines=L)
    if "comps" not in m: return None
    sp = m["sp"]; cs = [c for c in m["comps"] if c["area"] >= 0.3]
    if not cs: return None
    c = min(cs, key=lambda c: (c["cx"] - cx) ** 2 + (c["cyb"] - cy) ** 2)
    return dict(L=[float(v) for v in L], sp=sp, cx=c["cx"], cy=c["cyb"], w=c["w"], h=c["h"], fill=c["fill"], area=c["area"],
                y0=c["y0"], y1=c["y1"], stems=m["stems"], p=p)

# ---------------- witnesses: each returns a real-valued place (W0, W1, W4) or a chosen step among `cands` (W2, W3), or None
def choose(pos, cands, near=0.35, gap=0.4):
    if pos is None: return None
    d = sorted((abs(pos - c), c) for c in cands)
    if d[0][0] <= near and (len(d) < 2 or d[1][0] - d[0][0] >= gap): return d[0][1]
    return None

def W0(h): return posf(h["L"], h["cy"])

def W1(h, s, nbrs, D):
    """the neighbour ruler: the nearest plain, right, agreed head on the same staff (same chord, then same bar, then the next bar)."""
    p, sy, st, ce = cellkey(s); best = None
    for cls_, test in (("chord", lambda q, hq: q[3] == ce and abs(hq["cx"] - h["cx"]) < 0.6 * h["sp"]),
                       ("bar", lambda q, hq: q[3] == ce), ("next bar", lambda q, hq: abs(q[3] - ce) == 1)):
        c = [(abs(hq["cx"] - h["cx"]), t, hq, st_) for t, (hq, st_) in nbrs.get((p, sy, st), {}).items() if t != s and test(cellkey(t), hq)]
        if c:
            _, t, hq, st_ = min(c, key=lambda z: z[0]); best = (cls_, t, hq, st_); break
    if not best: return None, None
    cls_, t, hq, st_ = best
    g = (h["L"][4] - h["L"][0]) / 8.0
    return st_ + (h["cy"] - hq["cy"]) / g, cls_

def _extent(I, y, x0, x1, stems, th):
    r = int(round(y))
    if not (0 <= r < I.shape[0]): return 0.0
    row = I[r, int(x0):int(x1) + 1].copy()
    for sx in stems:
        a, b = int(sx - th - x0), int(sx + th - x0) + 1
        row[max(0, a):max(0, b)] = False
    idx = np.flatnonzero(row)
    return 0.0 if len(idx) == 0 else (idx[-1] - idx[0] + 1) / max(1.0, x1 - x0)

def W2(plate, h, e):
    """where line e enters the head: just above and just below the line, how wide is the head's own ink (fraction of its width)?
    'on' both wide; 'above' the head's ink is above the line only (space e-1); 'below' (space e+1); None not clear."""
    I = ink(plate, h["p"]); sp = h["sp"]; th = O.TH[plate]
    yl = yof(h["L"], e); hw = h["w"] * sp; x0 = h["cx"] - hw / 2; x1 = h["cx"] + hw / 2
    # the line must be there: its row inked just outside the head on at least one side (a ledger line or a staff line)
    def present(side):
        xs = range(int(x0 - 0.6 * sp), int(x0 - 0.1 * sp)) if side < 0 else range(int(x1 + 0.1 * sp), int(x1 + 0.6 * sp))
        return any(I[int(round(yl)) + dy, xs].mean() > 0.6 for dy in range(-th // 2 - 1, th // 2 + 2) if 0 <= int(round(yl)) + dy < I.shape[0])
    if not (present(-1) or present(1)): return None
    off = th / 2 + 0.22 * sp
    a = _extent(I, yl - off, x0, x1, h["stems"], th); b = _extent(I, yl + off, x0, x1, h["stems"], th)
    if a >= 0.45 and b >= 0.45: return "on"
    if a >= 0.45 and b <= 0.2: return "above"
    if b >= 0.45 and a <= 0.2: return "below"
    return None

def W2_choose(plate, h, cands):
    cands = sorted(cands); ev = [c for c in cands if c % 2 == 0]
    if len(cands) != 2 or len(ev) != 1: return None
    e = ev[0]; o = [c for c in cands if c != e][0]; v = W2(plate, h, e)
    if v is None: return None
    if v == "on": return e
    return o if (v == "above") == (o < e) else ("neither" if v else None)

GRID = (21, 31)
def patch(plate, h, yc):
    I = ink(plate, h["p"]); sp = h["sp"]; th = O.TH[plate]
    xs = h["cx"] + (np.arange(GRID[0]) - GRID[0] // 2) * (2.0 * sp / GRID[0])
    ys = yc + (np.arange(GRID[1]) - GRID[1] // 2) * (3.0 * sp / GRID[1])
    xi = np.clip(np.round(xs).astype(int), 0, I.shape[1] - 1); yi = np.clip(np.round(ys).astype(int), 0, I.shape[0] - 1)
    P = I[np.ix_(yi, xi)].astype(float)
    for sx in h["stems"]:
        P[:, np.abs(xs - sx) <= th] = 0.0
    return P

def corr(a, b):
    a = a - a.mean(); b = b - b.mean(); n = np.sqrt((a * a).sum() * (b * b).sum()); return 0.0 if n == 0 else float((a * b).sum() / n)

def W4(h, plate):
    """the stem's end at the head: the end of the stem's run on the head's side, as a place"""
    if not h["stems"]: return None
    I = ink(plate, h["p"]); sp = h["sp"]
    sx = min(h["stems"], key=lambda v: abs(v - h["cx"]))
    if abs(sx - h["cx"]) > 1.0 * h["w"] * sp: return None
    col = I[:, int(round(sx))]; r = int(round(h["cy"]))
    if not col[r]:
        # the stem column may not reach the centre row: walk to the nearest inked row within a space
        k = [d for d in range(int(sp)) if (r + d < len(col) and col[r + d]) or (r - d >= 0 and col[r - d])]
        if not k: return None
        r = r + k[0] if col[r + k[0]] else r - k[0]
    a = r
    while a > 0 and col[a - 1]: a -= 1
    b = r
    while b + 1 < len(col) and col[b + 1]: b += 1
    up = (r - a) > (b - r)          # the run leaves the head upward: stem up, its end is below
    end = b if up else a
    return posf(h["L"], end), up

if __name__ == "__main__":
    out = {}
    for plate in PAGES:
        D = load(plate); N = D["notes"]
        heads = {}       # every head with a passed ink reading, measured once
        ctrl = {}
        for s, d in D["ink"].items():
            if s not in D["box"] or s not in N: continue
            if "head_place_from_ink" not in d and "head_place_ink_steps" not in d: continue
            h = head_ink(plate, D, s)
            if h is None: continue
            heads[s] = h
            n = N[s]; k = cellkey(s) + (dia(n["got"]),)
            pit = D["P"].get(k); val = D["V"].get(k)
            if ("head_place_from_ink" in d and "head_place_box_disagrees" not in d and not n["blue"] and pit
                    and all(i["verdict"] == "right" for i in pit)):
                tv = [i.get("truth") for i in (val or [])]
                hol = None
                try: hol = float(eval(tv[0])) >= 2 if tv and tv[0] else None
                except Exception: pass
                ctrl[s] = dict(step=int(d["head_place_from_ink"]), hollow_print=hol, cls_hollow=D["box"][s][0].startswith(HOLLOW_CLS))
        print(plate, "measured", len(heads), "control-eligible", len(ctrl), flush=True)
        out[plate] = dict(heads=heads, ctrl=ctrl)
        pickle.dump(dict(D={k: v for k, v in D.items() if k in ("box", "lines", "ink", "pos", "notes")}, **out[plate]), open("m_%s.pkl" % plate, "wb"))
