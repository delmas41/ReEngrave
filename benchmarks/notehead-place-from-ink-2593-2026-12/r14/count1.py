"""2.593 r14 step 1: every head OMR_HEAD_PLACE_FROM_INK placed (a passed ink reading) on Sean's truth pages, split by ink situation, with the
ink answer (ON file, full read) and the box answer (shared OFF file) each scored right/wrong against his bar truth by main's scorer.

Situation (ink, measured on the pipeline's page raster; boxes only say where to look):
  a  hollow head, the reader's own step on a line (a staff line runs through it)
  b  hollow head, the reader's own step in a space
  c  filled head whose own ink (staff and ledger lines and stems taken out: horizontal / vertical runs longer than 1.5 staff spaces)
     runs into another head of its column a second away
  d  filled head whose own ink runs on past its oval by more than half a space (a tie, slur or other mark joined to it)
  e  filled head alone
"""
import sys, re, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
from tools.omr.staged import bar_truth as BT

S = "/private/tmp/claude-501/s/939606582134/scratchpad/"
W = S + "r13read/out/work/"
PAGES = {"litolff": [2, 4, 6, 8, 9, 10], "brahms": [4]}
HOLLOW = ("noteheadHalf", "noteheadWhole", "noteheadDoubleWhole")


def written(xml):
    t = open(xml).read(); out = {}
    for m in re.finditer(r'<note rg="([^"]+)"[^>]*>(.*?)</note>', t, re.S):
        b = m.group(2)
        p = re.search(r"<step>(\w)</step>\s*(?:<alter>(-?\d)</alter>)?\s*<octave>(\d)</octave>", b)
        if p:
            alt = {"-1": "b", "-2": "bb", "1": "#", "2": "x", None: ""}[p.group(2)]
            out[m.group(1)] = p.group(1) + alt + p.group(3)
    return out


def verdicts(xml, plate):
    """{(page, system, staff, cell, written pitch): verdict} for the pitch items of his answered bars."""
    res = BT.score_file(open(xml).read(), plate, PAGES[plate])
    v = {}
    for it in res["items"]:
        if it["kind"] != "pitch":
            continue
        v.setdefault((it["page"], it["system"], it["staff"], it["cell"], it["got"]), set()).add(it["verdict"])
    return v


def strip_runs(a, n):
    out = a.copy()
    for axis in (0, 1):
        lab = a if axis == 1 else a.T
        o = out if axis == 1 else out.T
        for i in range(lab.shape[0]):
            l, k = nd.label(lab[i])
            for j in range(1, k + 1):
                idx = np.where(l == j)[0]
                if len(idx) > n:
                    o[i, idx] = False
    return out


def situation(I, box, hollow, step, col_boxes, sp):
    if hollow:
        return "a" if step % 2 == 0 else "b"
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    m = int(2 * sp)
    X0, Y0 = max(0, x0 - m), max(0, y0 - m)
    win = I[Y0:y1 + m, X0:x1 + m]
    clean = strip_runs(win, int(1.5 * sp))
    lab, _ = nd.label(clean)
    cx0, cy0, cx1, cy1 = x0 - X0, y0 - Y0, x1 - X0, y1 - Y0
    inner = lab[cy0 + (cy1 - cy0) // 4: cy1 - (cy1 - cy0) // 4 + 1, cx0 + (cx1 - cx0) // 4: cx1 - (cx1 - cx0) // 4 + 1]
    ids = [i for i in np.unique(inner) if i]
    if not ids:
        return "e"
    comp = np.isin(lab, ids)
    for nb in col_boxes:            # a neighbour head of the column a second away: does this head's ink run into its middle?
        nx0, ny0, nx1, ny1 = [int(round(v)) for v in nb]
        sub = comp[max(0, ny0 - Y0 + (ny1 - ny0) // 4): max(0, ny1 - Y0 - (ny1 - ny0) // 4) + 1,
                   max(0, nx0 - X0 + (nx1 - nx0) // 4): max(0, nx1 - X0 - (nx1 - nx0) // 4) + 1]
        if sub.any():
            return "c"
    ys, xs = np.where(comp)
    h = 0.5 * sp
    if xs.min() < cx0 - h or xs.max() > cx1 + h or ys.min() < cy0 - h or ys.max() > cy1 + h:
        return "d"
    return "e"


rows = []
for plate in ("litolff", "brahms"):
    r = load_record(W + plate + ".on.gathered.record.json"); r = r.get("record", r)
    box = {}; cls = {}
    for o in r["observations"]:
        if o["quantity"] == "glyph_box" and str(o["value"][0]).startswith("notehead"):
            box[o["subject"]] = (o.get("detail") or {}).get("bbox_page_px"); cls[o["subject"]] = o["value"][0]
    main = {o["subject"]: o["value"] for o in r["observations"] if o["quantity"] == "notehead_staff_position"}
    son, soff = written(W + plate + ".on.musicxml"), written(W + plate + ".off.musicxml")
    von, voff = verdicts(W + plate + ".on.musicxml", plate), verdicts(W + plate + ".off.musicxml", plate)
    rasters = {}
    for o in r["observations"]:
        if o["quantity"] != "notehead_staff_position_ink":
            continue
        d = o.get("detail") or {}
        if "head_place_from_ink" not in d:
            continue
        s = o["subject"]; p_, sy, st, ce, _ = (int(x) for x in s.split("/")[1:])
        if p_ not in PAGES[plate] or s not in main or not box.get(s):
            continue
        k_on = (p_, sy, st, ce, son.get(s)); k_off = (p_, sy, st, ce, soff.get(s))
        if s not in son or k_on not in von:
            continue                        # not written as its own note, or not in an answered bar
        ink_ok = "right" if von[k_on] == {"right"} else ("wrong" if "right" not in von[k_on] else "mixed")
        box_ok = ("right" if voff.get(k_off) == {"right"} else ("wrong" if voff.get(k_off) and "right" not in voff[k_off] else "unscored"))
        if p_ not in rasters:
            rasters[p_] = np.load(S + "rasters/%s_%d_pipe.npy" % (plate, p_))
        b = box[s]; sp = max(8.0, (b[3] - b[1]) / 1.4)
        lines = None
        ink_step = int(d["head_place_from_ink"]); box_step = int(round(float(main[s])))
        col = [box[t] for t in box if t.startswith("glyph/%d/%d/%d/%d/" % (p_, sy, st, ce)) and t != s and box.get(t)
               and abs(((box[t][0] + box[t][2]) / 2) - ((b[0] + b[2]) / 2)) < 1.0 * (b[2] - b[0])
               and t in main and abs(int(round(float(main[t]))) - box_step) == 1]
        sit = situation(rasters[p_], b, cls[s].startswith(HOLLOW), ink_step, col, (b[3] - b[1]) / 1.3)
        rows.append(dict(plate=plate, s=s, sit=sit, ink=ink_ok, box=box_ok, agree=ink_step == box_step, ink_step=ink_step, box_step=box_step))

json.dump(rows, open(S + "r14/count1.json", "w"))
T = collections.Counter((x["plate"], x["sit"], x["ink"], x["box"]) for x in rows)
for plate in ("litolff", "brahms"):
    print(plate)
    for sit in "abcde":
        c = {k[2:]: v for k, v in T.items() if k[0] == plate and k[1] == sit}
        n = sum(c.values())
        print("  %s n=%4d  ink right %4d wrong %3d | box right %4d wrong %3d | ink wrong & box right %d | ink right & box wrong %d" % (
            sit, n, sum(v for k, v in c.items() if k[0] == "right"), sum(v for k, v in c.items() if k[0] == "wrong"),
            sum(v for k, v in c.items() if k[1] == "right"), sum(v for k, v in c.items() if k[1] == "wrong"),
            c.get(("wrong", "right"), 0), c.get(("right", "wrong"), 0)))
for x in rows:
    if x["ink"] == "wrong" and x["box"] == "right":
        print("ink wrong, box right:", x)
