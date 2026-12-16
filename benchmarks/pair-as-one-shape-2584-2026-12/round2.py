"""2.584 round 2: the SAME cut and scoring as round 1 (shape.py, the round-1 half heads), with the ink OTHER readers already
own set aside first, taken from the saved page record (read3/on/litolff.on.gathered.record.json, pp 2-3, extracted to
l2584/rec23.pkl). What the record holds, by kind (none of them as pixels):
  arcs        page_arc: a centre polyline + thickness (205 'run', 5 'seeded'; 107 'box_without_run' are a box only);
              claimed_area owner 'arc': page-stroke ordinals + pixel COUNTS (the strokes are geometry, not pixels);
              detector slur/tie boxes.            -> set aside: ink within thickness/2 + 1 px of the polyline
  ledgers     detector ledgerLine boxes; ledger_rung_ink / ledger_ink_under window densities. No claim, no pixels.
                                                  -> the box's rows are LINE rows (passed, never head edge)
  stems       page_stroke 'vertical' (page box, thickness, ends); cv_lines 'stem' boxes (cell frame). No pixels.
                                                  -> ink inside a vertical stroke box (<= 0.4 sp thick, >= 2 sp long) whited
  neighbours  detector notehead boxes; claimed_area owner 'head' (an oval box + stroke ordinals). No pixels.
                                                  -> a notehead box centred > 0.9 sp across from the item: its ink whited,
                                                     only outside the item's own +-0.6 sp (ours, so a box never bites the head)
Stand-in (ours, labelled): 'ledger_own' -- a row near a ledger position of the local grid with a run >= 1.2 sp through the
head's column is LINE (the record's ledger is a detector box only)."""
import json, sys, pickle, collections, importlib.util, numpy as np
HERE = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a44de8b3764975a74/benchmarks/pair-as-one-shape-2584-2026-12/"
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
spec = importlib.util.spec_from_file_location("S", HERE + "shape.py"); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
D = pickle.load(open(SC + "l2584/rec23.pkl", "rb"))["obs"]
pg = lambda o: int(o["subject"].split("/")[1])
ARCS = collections.defaultdict(list); LEDG = collections.defaultdict(list); STEMS = collections.defaultdict(list); HEADS = collections.defaultdict(list)
for o in D:
    q = o["quantity"]; p = pg(o)
    if q == "page_arc" and o["detail"].get("points"):
        ARCS[p].append((o["detail"]["points"], o["detail"].get("thickness_spaces", 0.25) * o["detail"].get("space_page_px", 16.0)))
    elif q == "glyph_box":
        cls = o["value"][0]; b = o["detail"]["bbox_page_px"]
        if cls == "ledgerLine": LEDG[p].append(b)
        elif cls.startswith("notehead"): HEADS[p].append(b)
    elif q == "page_stroke" and o["value"] == "vertical":
        d = o["detail"]
        if d["thickness_spaces"] <= 0.4 and d["length_spaces"] >= 2: STEMS[p].append(d["bbox_page_px"])
# cv_lines stems: (x, y, w, h) in the cell frame; the cell's frame is mapped to the page from its own glyph boxes
# (value [cls, x_centre, y_centre, w, h] in the cell frame beside bbox_page_px)
XF = {}
for o in D:
    if o["quantity"] == "glyph_box":
        c = tuple(o["subject"].split("/")[1:5]); v = o["value"]; b = o["detail"]["bbox_page_px"]
        if c not in XF and (b[2] - b[0]) > 4:
            k = v[3] / (b[2] - b[0]); XF[c] = (k, (b[0] + b[2]) / 2 - v[1] / k, (b[1] + b[3]) / 2 - v[2] / k)
CVSTEMS = collections.defaultdict(list)
for o in D:
    if o["quantity"] == "stem":
        c = tuple(o["subject"].split("/")[1:5])
        if c in XF:
            k, ox, oy = XF[c]; x, y, w, h = o["value"]; CVSTEMS[int(c[0])].append((ox + x / k, oy + y / k, ox + (x + w) / k, oy + (y + h) / k))
print("record, pp 2-3: arc curves %d, ledger boxes %d, stem strokes %d, head boxes %d" % (
    sum(map(len, ARCS.values())), sum(map(len, LEDG.values())), sum(map(len, STEMS.values())), sum(map(len, HEADS.values()))))

def own_ledgers(page):
    B = S.ras("litolff", page); out = []
    for key, lines in S.LINES.items():
        if key[0] != "litolff" or key[1] != page: continue
        sp = (lines[-1] - lines[0]) / 4.0
        for k in list(range(-6, 0)) + list(range(5, 11)):
            L = int(round(lines[0] + k * sp))
            for r in range(L - 5, L + 6):
                if not (0 <= r < B.shape[0]): continue
                row = B[r]; d = np.diff(np.concatenate([[0], row.astype(np.int8), [0]])); st = np.where(d == 1)[0]; en = np.where(d == -1)[0]
                for a, b in zip(st, en):
                    if 1.2 * sp <= b - a <= 3.0 * sp: out.append((a, r, b, r))
    return out

def base_mask(page, kinds):
    B = S.ras("litolff", page).copy(); H, W = B.shape
    if "arcs" in kinds:
        for pts, th in ARCS[page]:
            r = th / 2.0 + 1
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
                for t in np.linspace(0, 1, n + 1):
                    x = x0 + t * (x1 - x0); y = y0 + t * (y1 - y0)
                    B[max(0, int(y - r)):int(y + r) + 1, max(0, int(x - 1)):int(x + 1) + 1] = False
    if "stems_cv" in kinds:
        for x0, y0, x1, y1 in CVSTEMS[page]:
            B[int(y0):int(np.ceil(y1)) + 1, int(x0):int(np.ceil(x1)) + 1] = False
    if "arcs_not_heads" in kinds:   # STAND-IN (ours): the record's arc curve, but never inside a notehead box
        keep = np.zeros_like(B)
        for b in HEADS[page]: keep[int(b[1]):int(np.ceil(b[3])) + 1, int(b[0]):int(np.ceil(b[2])) + 1] = True
        A = S.ras("litolff", page).copy(); B2 = B
        for pts, th in ARCS[page]:
            r = th / 2.0 + 1
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
                for t in np.linspace(0, 1, n + 1):
                    x = x0 + t * (x1 - x0); y = y0 + t * (y1 - y0)
                    ys, xs = slice(max(0, int(y - r)), int(y + r) + 1), slice(max(0, int(x - 1)), int(x + 1) + 1)
                    B2[ys, xs] = B2[ys, xs] & keep[ys, xs]
    if "stems" in kinds:
        for x0, y0, x1, y1 in STEMS[page]:
            B[int(y0):int(np.ceil(y1)) + 1, int(x0):int(np.ceil(x1)) + 1] = False
    return B

def run(kinds, tag):
    S.SET_ASIDE.clear(); S.LINE_BOXES.clear()
    for p in (2, 3):
        S.SET_ASIDE[("litolff", p)] = base_mask(p, kinds)
        if "ledger_own" in kinds:   # STAND-IN (ours): a ledger is a row with a run >= 1.2 sp, outside the staff, near a ledger step
            S.LINE_BOXES[("litolff", p)] = own_ledgers(p)
        if "ledgers" in kinds: S.LINE_BOXES[("litolff", p)] = [(b[0], b[1] - 1, b[2], b[3] + 1) for b in LEDG[p]]
    orig = S.measure
    def measure(plate, page, key, xs, ys, u):
        if "neighbours" not in kinds: return orig(plate, page, key, xs, ys, u)
        B = S.SET_ASIDE[(plate, page)]; cx = float(np.mean(xs)); saved = []
        for b in HEADS[page]:
            bc = (b[0] + b[2]) / 2.0
            if abs(bc - cx) > 0.9 * u and abs(bc - cx) < 3 * u and b[1] < max(ys) + 4 * u and b[3] > min(ys) - 4 * u:
                y0, y1 = int(b[1]), int(np.ceil(b[3])) + 1
                for xa, xb in ((int(b[0]), min(int(np.ceil(b[2])) + 1, int(cx - 0.6 * u))), (max(int(b[0]), int(cx + 0.6 * u) + 1), int(np.ceil(b[2])) + 1)):
                    if xb > xa: saved.append((y0, y1, xa, xb, B[y0:y1, xa:xb].copy())); B[y0:y1, xa:xb] = False
        try: return orig(plate, page, key, xs, ys, u)
        finally:
            for y0, y1, xa, xb, v in reversed(saved): B[y0:y1, xa:xb] = v
    S.measure = measure
    try:
        res, hf = S.run("litolff", [2, 3], half_free=json.load(open(HERE + "litolff.json"))["half_free"])
    finally:
        S.measure = orig
    json.dump(dict(half_free=hf, items=res, kinds=kinds), open(SC + "l2584/r2_%s.json" % tag, "w"), default=float)
    return res

def summary(res, tag):
    P = [r for r in res if r["kind"] != "lone"]; L = [r for r in res if r["kind"] == "lone"]
    f = lambda k, w: [r for r in P if r["kind"] == k and r["written"] == w]
    th_r, th_w = f("third", "right"), f("third", "wrong_or_incomplete")
    fo = [r for r in P if r["kind"] == "fourth"]; fi = [r for r in P if r["kind"] == "fifth"]
    ok = lambda rs: sum(1 for r in rs if r.get("shape_both_right"))
    two = sum(1 for r in L if r["m"]["ok"] and r["m"]["n_heads"] == 2); off = sum(1 for r in L if r["m"]["ok"] and not r.get("shape_pos_right"))
    print("%-22s thirds right kept %2d/%d, wrong put right %2d/%d | fourths kept %d/%d fixed %d/%d | fifths kept %d/%d | lone: two %2d, off step %2d" % (
        tag, ok(th_r), len(th_r), ok(th_w), len(th_w), ok([r for r in fo if r["written"] == "right"]), sum(1 for r in fo if r["written"] == "right"),
        ok([r for r in fo if r["written"] != "right"]), sum(1 for r in fo if r["written"] != "right"), ok([r for r in fi if r["written"] == "right"]),
        sum(1 for r in fi if r["written"] == "right"), two, off))

if __name__ == "__main__":
    for kinds, tag in (((), "none"), (("arcs",), "arcs"), (("ledgers",), "ledgers"), (("stems",), "stems"),
                       (("neighbours",), "neighbours"), (("arcs", "ledgers", "stems", "neighbours"), "all"),
                       (("stems_cv",), "stems_cv"), (("arcs_not_heads",), "STANDIN_arcs_not_heads"), (("ledger_own",), "STANDIN_ledger_own"),
                       (("arcs_not_heads", "ledger_own", "stems_cv"), "STANDIN_best3")):
        summary(run(kinds, tag), tag)
