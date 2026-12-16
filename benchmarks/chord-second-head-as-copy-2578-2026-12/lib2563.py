# COPIED UNCHANGED from origin/lane-2.571 benchmarks/lost-note-ledger-2563-2026-12/ledger.py (ROADMAP 2.563); used here for its Page / written / onset_x helpers only.
"""ROADMAP 2.563 -- THE LEDGER. One row per note or rest Sean's bar truth names on Litolff p2, p3 and Brahms p1 that the written file
does not have (bar_truth item `pitch` / `rest` with verdict `unread`), with its life through the stages and what stands around it
measured from the INK; and the same ink measures on a seeded sample of marks READ RIGHT on the same pages.

Inputs (all read-only, made by slice.py / export_slice.py / extract.py and `bar_truth score --json`):
    SC/lit_x.pkl, SC/bra_x.pkl                 the page extracts of the two records
    SC/litolff_night.musicxml, SC/brahms_read3.musicxml   the written files (traced: rg="glyph/...")
    SC/litolff_night.report.json, SC/brahms_read3.report.json  the export reports
    SC/bt_lit.json, SC/bt_bra2.json            bar_truth items
    SCR/rgb_<plate>_<page>.npy                 the page rasters the pipeline read (page px)

    python3 ledger.py OUT_DIR

Writes OUT_DIR/ledger.json (lost rows + read rows) and ledger.csv (lost rows, flat). Nothing here changes the pipeline."""
import collections
import csv
import json
import pickle
import random
import re
import sys
import xml.etree.ElementTree as ET

import numpy as np
from scipy import ndimage as ndi

SCR = "/private/tmp/claude-501/s/939606582134/scratchpad/"
SC = SCR + "2563/"
PLATES = {
    "litolff": dict(x=SC + "lit_x.pkl", xml=SC + "litolff_night.musicxml", rep=SC + "litolff_night.report.json", bt=SC + "bt_lit.json",
                    record="library/_shared-records/beethoven5-litolff-mvt1-whole-20261216-night.record.json (main 04641790c), pages 1-3 sliced"),
    "brahms": dict(x=SC + "bra_x.pkl", xml=SC + "brahms_read3.musicxml", rep=SC + "brahms_read3.report.json", bt=SC + "bt_bra2.json",
                   record="scratchpad/read3/on/brahms.on.gathered.record.json (pages 0,1; older main, tree 9138a50c)"),
}
STEPS = "CDEFGAB"
SEED = 2563
WIND = ("flute", "oboe", "clarinet", "bassoon", "fagott", "fag", "flöt", "fl.", "ob.", "cl.", "klar", "piccolo", "contrabassoon")
BRASS = ("horn", "trumpet", "trombone", "tromb", "tromp", "cor", "hr.", "trp", "pos", "tuba")
STRINGS = ("violin", "viola", "cello", "bass", "viol", "vla", "vc", "cb", "basso")


def staff_kind(name):
    n = (name or "").lower()
    if "timp" in n or "pauk" in n:
        return "timpani"
    if any(w in n for w in BRASS):
        return "brass"
    if any(w in n for w in STRINGS):
        return "strings"
    if any(w in n for w in WIND):
        return "woodwind"
    return "other"


def diat(p):
    m = re.fullmatch(r"([A-G])(bb|b|#|x|n)?(-?\d+)", p or "")
    return int(m.group(3)) * 7 + STEPS.index(m.group(1)) if m else None


def gnum(s):
    return tuple(int(v) for v in s.split("/")[1:])


def vnum(rid):
    try:
        return int(rid.split(":")[1])
    except Exception:
        return 0


def stage_of(decider):
    d = (decider or "").lower()
    for k in ("evaluate", "infer", "export", "gather"):
        if d.startswith(k) or ("_" + k) in d[:12]:
            return k.upper()
    if d.startswith("adjudicate"):
        return "ADJUDICATE"
    return "ADJUDICATE" if d else "?"


# ───────────────────────── the page index ─────────────────────────

class Page:
    def __init__(self, X, page):
        pre = lambda s: s.split("/")[1] == str(page)
        self.page = page
        self.G = {}
        for o in X["obs"]["glyph_box"]:
            if not pre(o["subject"]):
                continue
            d = o["detail"] or {}
            self.G[o["subject"]] = dict(subj=o["subject"], cls=o["value"][0], cat=d.get("category"), conf=o.get("score"),
                                        box=[float(v) for v in d["bbox_page_px"]], key=gnum(o["subject"])[1:4])
        self.pos = {o["subject"]: float(o["value"]) for o in X["obs"].get("notehead_staff_position", []) if pre(o["subject"])}
        self.lines = {gnum(o["subject"])[1:3]: [float(v) for v in o["value"]] for o in X["obs"]["staff_lines"] if pre(o["subject"])}
        self.sp = {gnum(o["subject"])[1:3]: float(o["value"]) for o in X["obs"]["staff_spacing"] if pre(o["subject"])}
        self.extent = {gnum(o["subject"])[1:3]: [float(v) for v in o["value"]] for o in X["obs"]["staff_extent"] if pre(o["subject"])}
        self.cells = {gnum(o["subject"])[1:4]: [float(v) for v in o["value"]] for o in X["obs"]["cell_box"] if pre(o["subject"])}
        self.V = collections.defaultdict(list)
        for v in X["verdicts"]:
            if pre(v["subject"]):
                self.V[v["subject"]].append(v)
        self.A = collections.defaultdict(list)
        for a in X["abstentions"]:
            if pre(a["subject"]):
                self.A[a["subject"]].append(a)
        self.claims = []
        self.barx = collections.defaultdict(set)
        for o in X["obs"]["claimed_area"]:
            if not pre(o["subject"]):
                continue
            d = o["detail"] or {}
            v = o["value"]
            if isinstance(v, list) and len(v) == 4 and all(isinstance(x, (int, float)) for x in v):
                self.claims.append(dict(owner=d.get("owner"), box=[float(x) for x in v], subj=o["subject"], standing=d.get("standing")))
            if d.get("owner") == "barline" and d.get("barline_x") is not None and o["subject"].startswith("staff/"):
                self.barx[gnum(o["subject"])[1:3]].add(float(d["barline_x"]))
        self.boxed = [b for b in X["boxed"] if pre(b[0])]
        # any verdict / abstention that carries a page box (unboxed readers, page readers)
        self.vboxed = [r for r in list(X["verdicts"]) + list(X["abstentions"]) if pre(r["subject"]) and isinstance(r.get("box"), list)
                       and len(r["box"]) == 4]

    def live(self, subj, q):
        rows = [v for v in self.V.get(subj, []) if v["quantity"] == q]
        if not rows:
            return None
        sup = {v.get("supersedes") for v in rows}
        ch = [v for v in rows if v["id"] not in sup] or rows
        return max(ch, key=lambda v: vnum(v["id"]))

    def refused(self, subj):
        """the decided refusal of a box (its own kind says it is not one), or None"""
        g = self.G.get(subj)
        if not g:
            return None
        q = {"notehead": "notehead_is_not_a_notehead", "rest": "rest_is_not_a_rest", "accidental": "accidental_is_not_an_accidental",
             "dynamic": "dynamic_is_not_a_dynamic", "flag": "flag_is_not_a_flag"}.get(g["cat"])
        if g["cls"] in ("slur", "tie"):
            q = "arc_is_not_an_arc"
        if g["cls"] == "arpeggiato":
            q = "arpeggiato_is_not_an_arpeggiato"
        if not q:
            return None
        v = self.live(subj, q)
        if v and v["outcome"] == "decided" and v["value"] in ("True", True):
            return v
        return None


def overlap(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return max(0.0, w) * max(0.0, h)


def area(a):
    return max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])


# ───────────────────────── the ink ─────────────────────────

_INK = {}


def ink_of(plate, page, P):
    k = (plate, page)
    if k in _INK:
        return _INK[k]
    a = np.load(SCR + "rgb_%s_%d.npy" % (plate, page))
    ink = a.mean(axis=2) < 140
    # staff lines out, locally: rows within 0.3 space of each line where the vertical run is short
    vr = vrun(ink)
    out = ink.copy()
    for st, lines in P.lines.items():
        u = P.sp.get(st, 16.0)
        lim = max(2, int(round(0.25 * u)))
        ex = P.extent.get(st) or [0, ink.shape[1]]
        x0, x1 = max(0, int(ex[0]) - 5), min(ink.shape[1], int(ex[1]) + 5)
        for y in lines:
            for bx in range(x0, x1, 40):
                bx1 = min(x1, bx + 40)
                best, by = -1, int(y)
                for dy in range(-3, 4):
                    yy = int(y) + dy
                    if 0 <= yy < ink.shape[0]:
                        c = ink[yy, bx:bx1].sum()
                        if c > best:
                            best, by = c, yy
                for yy in range(by - lim, by + lim + 1):
                    if 0 <= yy < ink.shape[0]:
                        seg = out[yy, bx:bx1] & (vr[yy, bx:bx1] <= 2 * lim + 1)
                        out[yy, bx:bx1] &= ~seg
    _INK[k] = (ink, out)
    return _INK[k]


def vrun(ink):
    h, w = ink.shape
    up = np.zeros((h, w), np.int16)
    dn = np.zeros((h, w), np.int16)
    for y in range(h):
        up[y] = np.where(ink[y], (up[y - 1] + 1) if y else 1, 0)
    for y in range(h - 1, -1, -1):
        dn[y] = np.where(ink[y], (dn[y + 1] + 1) if y < h - 1 else 1, 0)
    return up + dn - 1


def tight(ink2, box, pad=0):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    sub = ink2[y0:y1 + pad + 1, x0:x1 + pad + 1]
    if sub.sum() == 0:
        return None
    ys, xs = np.nonzero(sub)
    return [float(x0 + xs.min()), float(y0 + ys.min()), float(x0 + xs.max() + 1), float(y0 + ys.max() + 1)]


def rest_window(ink2, xe, L, u, whole_bar, cb):
    """A rest's own ink where no box was drawn: the separate piece of ink nearest the expected x that has a rest's size -- a whole or
    half rest a filled block about a space wide and half a space tall (inside the staff or hung just outside it for a resting
    player), an eighth or quarter rest a figure 1 to 3.5 spaces tall and under 1.6 spaces wide. None when no piece fits."""
    x0 = int((cb[0] + 0.3 * u) if whole_bar else xe - 2.0 * u)
    x1 = int((cb[2] - 0.3 * u) if whole_bar else xe + 2.0 * u)
    y0, y1 = int(L[0] - 3 * u), int(L[-1] + 3 * u)
    reg = ink2[max(0, y0):y1, max(0, x0):x1]
    lab, n = ndi.label(reg, structure=np.ones((3, 3)))
    best = None
    for i, sl in enumerate(ndi.find_objects(lab)):
        h = (sl[0].stop - sl[0].start) / u
        w = (sl[1].stop - sl[1].start) / u
        fill = (lab[sl] == i + 1).mean()
        cx = max(0, x0) + (sl[1].start + sl[1].stop) / 2
        if whole_bar:
            ok = 0.7 <= w <= 1.8 and 0.25 <= h <= 0.8 and fill >= 0.6
        else:
            ok = 1.0 <= h <= 3.5 and 0.4 <= w <= 1.6
        if ok:
            d = abs(cx - xe)
            if best is None or d < best[0]:
                best = (d, [max(0, x0) + sl[1].start, max(0, y0) + sl[0].start, max(0, x0) + sl[1].stop - 1, max(0, y0) + sl[0].stop - 1])
    return best[1] if best else None


def head_core(ink2, win, yc, xc, u):
    """ONE head's ink: the band of rows a head at that line or space fills, the run of ink columns (at least 0.4 space tall, a
    head's width; a stem or ledger line alone is not one) nearest the expected x; two heads side by side (a second) are cut to one
    head's width on the side nearer the expected x."""
    y0, y1 = int(yc - 0.62 * u), int(yc + 0.62 * u) + 1
    x0, x1 = int(win[0] - 0.5 * u), int(win[2] + 0.5 * u) + 1
    if y0 < 0 or x0 < 0:
        return None
    band = ink2[y0:y1, x0:x1]
    colh = band.sum(axis=0) >= 0.4 * u
    segs, a = [], None
    for i, v in enumerate(list(colh) + [False]):
        if v and a is None:
            a = i
        elif not v and a is not None:
            if i - a >= 0.6 * u:
                segs.append((a, i))
            a = None
    if not segs:
        return None
    rx = xc - x0
    a, b = min(segs, key=lambda sg: 0 if sg[0] <= rx <= sg[1] else min(abs(sg[0] - rx), abs(sg[1] - rx)))
    w = 1.4 * u
    if b - a > 1.8 * u:
        if abs(a - rx) <= abs(b - rx):
            b = a + int(w)
        else:
            a = b - int(w)
    return tight(ink2, [x0 + a, y0, x0 + b - 1, y1 - 1])


def ink_measures(ink, ink2, core, u, is_note):
    """What stands around the mark, from the ink (lines removed). core = the mark's own ink box (page px)."""
    H, W = ink2.shape
    R = int(3 * u)
    x0, y0 = max(0, int(core[0]) - R), max(0, int(core[1]) - R)
    x1, y1 = min(W, int(core[2]) + R + 1), min(H, int(core[3]) + R + 1)
    reg = ink2[y0:y1, x0:x1]
    lab, n = ndi.label(reg, structure=np.ones((3, 3)))
    cx0, cy0, cx1, cy1 = int(core[0]) - x0, int(core[1]) - y0, int(core[2]) - x0, int(core[3]) - y0
    own_lab = set(np.unique(lab[cy0:cy1, cx0:cx1])) - {0}
    own = np.isin(lab, list(own_lab)) if own_lab else np.zeros_like(reg)
    corem = np.zeros_like(reg)
    corem[cy0:cy1, cx0:cx1] = True
    own_core = own & corem
    m = {}
    m["ink_px"] = int(own_core.sum())
    m["ink_present"] = bool(own_core.sum() >= 0.08 * u * u)
    # pieces of its own ink inside its box (a hairline broken by the small scan: 2 or more pieces above a speck)
    lab2, n2 = ndi.label(reg & corem, structure=np.ones((3, 3)))
    sizes = ndi.sum(np.ones_like(lab2), lab2, range(1, n2 + 1)) if n2 else []
    m["pieces_in_box"] = int(sum(1 for s in sizes if s >= max(4, 0.03 * u * u)))
    # ink of its own pieces reaching out of its box: the ring 0.5 sp round the box, long vertical runs (its stem) left out
    ring = np.zeros_like(reg)
    pr = int(round(0.5 * u))
    ring[max(0, cy0 - pr):cy1 + pr, max(0, cx0 - pr):cx1 + pr] = True
    ring &= ~corem
    vr = vrun(reg)
    stem_like = vr >= int(1.5 * u)
    touch = own & ring & ~(stem_like if is_note else np.zeros_like(reg))
    m["joined_sp2"] = round(float(touch.sum()) / u / u, 3)
    # the nearest ink that is NOT its own piece
    other = reg & ~own
    if other.any() and own_core.any():
        dt = ndi.distance_transform_edt(~other)
        m["gap_other_sp"] = round(float(dt[own_core].min()) / u, 2)
    else:
        m["gap_other_sp"] = 9.9
    # stroke thickness: the median of the shorter of each pixel's horizontal and vertical runs
    if own_core.any():
        hr = vrun(own_core.T).T
        vv = vrun(own_core)
        m["stroke_px"] = float(np.median(np.minimum(hr, vv)[own_core]))
    else:
        m["stroke_px"] = None
    m["crowded"] = bool(m["joined_sp2"] >= 0.05 or m["gap_other_sp"] <= 0.25)
    return m


# ───────────────────────── the written file ─────────────────────────

def written(xml):
    """rg -> (page, system, staff, cell, onset in quarters, pitch or 'rest') for every written note or rest."""
    out = {}
    root = ET.parse(xml).getroot()
    for part in root.findall("part"):
        div = None
        for m in part.findall("measure"):
            d_ = m.find("attributes/divisions")
            if d_ is not None:
                div = int(d_.text)
            cur = 0
            last = 0
            for el in m:
                if el.tag == "backup":
                    cur -= int(el.findtext("duration"))
                    continue
                if el.tag == "forward":
                    cur += int(el.findtext("duration"))
                    continue
                if el.tag != "note":
                    continue
                dur = int(el.findtext("duration") or 0)
                if el.find("chord") is not None:
                    on = last
                else:
                    on = cur
                    last = cur
                    cur += dur
                rg = el.get("rg")
                if rg and rg.startswith("glyph/") and div and el.get("print-object") != "no":
                    p = el.find("pitch")
                    nm = "rest" if el.find("rest") is not None else (
                        "%s%s%s" % (p.findtext("step"), {-1: "b", 1: "#", 0: "", -2: "bb", 2: "x"}[int(float(p.findtext("alter") or 0))],
                                    p.findtext("octave")) if p is not None else "?")
                    out.setdefault(rg, []).append((on / div, nm))
    return out


# ───────────────────────── one lost mark ─────────────────────────

def bar_dur(events):
    from tools.omr.staged.bar_truth import parse_bar
    vs = parse_bar(events)
    return max((sum(e["dur_q"] or 0 for e in v) for v in vs), default=0) or None, vs


def onset_x(P, W, key, t, cb, bd):
    """Where onset t stands in the bar: from the written notes of the SAME system and cell (every staff: a system's onsets stand in
    one column), interpolated; the bar's own crop edges at its start and end."""
    s, st, c = key
    pts = []
    for rg, lst in W.items():
        g = gnum(rg)
        if g[0] == P.page and g[1] == s and g[3] == c and rg in P.G:
            b = P.G[rg]["box"]
            for on, _nm in lst:
                pts.append((round(on, 3), (b[0] + b[2]) / 2, g[2] == st))
    by = collections.defaultdict(list)
    for on, x, own in pts:
        by[on].append(x)
    col = sorted((on, float(np.median(xs))) for on, xs in by.items())
    if any(abs(on - t) < 1e-3 for on, _ in col):
        return [x for on, x in col if abs(on - t) < 1e-3][0], "column"
    u = P.sp.get((s, st), 16.0)
    left = [(on, x) for on, x in col if on < t]
    right = [(on, x) for on, x in col if on > t]
    a = left[-1] if left else (0.0, cb[0] + 1.5 * u)
    b = right[0] if right else ((bd or (t + 1)), cb[2] - 0.5 * u)
    if b[0] <= a[0]:
        return (a[1] + b[1]) / 2, "guess"
    return a[1] + (t - a[0]) / (b[0] - a[0]) * (b[1] - a[1]), "interp"


def staff_const(P, W):
    """per staff: diatonic(pitch) + staff position, from its written notes (the clef, read off our own file)"""
    acc = collections.defaultdict(collections.Counter)
    for rg, lst in W.items():
        if rg in P.pos and gnum(rg)[0] == P.page:
            for _on, nm in lst:
                d = diat(nm)
                if d is not None:
                    acc[gnum(rg)[1:3]][d + round(P.pos[rg])] += 1
    return {k: c.most_common(1)[0][0] for k, c in acc.items()}


def y_of(P, st, pos):
    L = P.lines[st]
    return L[0] + pos * (L[-1] - L[0]) / 8.0


def life(P, subj):
    """every verdict and abstention on the subject, oldest first"""
    rows = sorted(P.V.get(subj, []) + P.A.get(subj, []), key=lambda r: vnum(r["id"] or "x:0"))
    return rows


def short_row(r):
    return "%s:%s:%s:%s%s" % (r["quantity"], r.get("outcome"), (r.get("value") or "")[:40], r.get("reason"),
                              (" m=%s" % r["margin"]) if r.get("margin") not in (None, "None") else "")


def first_doubt(rows):
    for r in rows:
        q = r["quantity"]
        if r.get("outcome") in ("abstained", "narrowed", None) and q not in ("notehead_recentre", "page_mark_owner"):
            return short_row(r) + " [%s]" % r.get("decider")
        if q.endswith("_is_not_a_" + q.split("_is_not_a_")[-1]) and r.get("value") in ("True", True):
            return short_row(r) + " [%s]" % r.get("decider")
        if q == "glyph_owner" and r.get("outcome") == "decided" and r.get("value") and not r["value"].startswith("staff/%s" % "/".join(r["subject"].split("/")[1:4])):
            return short_row(r) + " [%s]" % r.get("decider")
    return None


def export_reason(rep, key, page, subj):
    s, st, c = key
    out = []
    rbr = rep.get("red_bar_reasons") or {}
    for kind, blk in (rbr.items() if isinstance(rbr, dict) else []):
        for b in (blk or {}).get("list") or []:
            if b.get("page") == page and b.get("system") == s and b.get("staff") == st and b.get("cell") == c:
                out.append("bar %s: %s" % (kind, b.get("reason")))
    dh = rep.get("dropped_head_marks") or {}
    for b in (dh.get("list") or []) if isinstance(dh, dict) else []:
        for d in b.get("dropped") or []:
            if d.get("sub") == subj:
                out.append("dropped head: %s" % d.get("reason"))
    pb = rep.get("partial_bars") or {}
    for b in (pb.get("bars") or []) if isinstance(pb, dict) else []:
        if b.get("page") == page and b.get("system") == s and b.get("staff") == st and b.get("cell") == c:
            out.append("partial bar %s: %s" % (b.get("status"), b.get("why")))
    return out


def gather_side(P, plate, core, subj_own, u, W=None):
    """boxes of another kind, refused boxes, page claims and other readers' boxes over the mark's ink"""
    ca = max(1.0, area(core))
    other, refused = [], []
    for sj, g in P.G.items():
        if sj == subj_own or g["cls"] in ("staff", "brace"):
            continue
        ov = overlap(core, g["box"])
        if ov >= 0.3 * ca or (ov > 0 and ov >= 0.3 * area(g["box"])):
            wr = (W or {}).get(sj)
            other.append("%s%s%s" % (g["cls"], "(refused:%s)" % P.refused(sj)["reason"] if P.refused(sj) else "",
                                     "(written:%s)" % "+".join(sorted({nm for _o, nm in wr})) if wr else ""))
            if P.refused(sj):
                refused.append("%s:%s" % (g["cls"], P.refused(sj)["reason"]))
    claims = sorted({c["owner"] for c in P.claims if overlap(core, c["box"]) >= 0.3 * ca and c["owner"] not in ("page_boxes",)})
    readers = sorted({q for (sj, q, b, v, i) in P.boxed if q not in ("stroke",) and overlap(core, b) >= 0.3 * ca})
    vreaders = sorted({"%s:%s:%s" % (r["quantity"], r.get("outcome"), r.get("reason")) for r in P.vboxed
                       if overlap(core, r["box"]) >= 0.3 * ca})
    return other, refused, claims, readers, vreaders


def around(P, plate, page, key, core, u, ink, ink2, is_note):
    s, st, c = key
    m = ink_measures(ink, ink2, core, u, is_note)
    xs = sorted(P.barx.get((s, st), set()))
    cx = (core[0] + core[2]) / 2
    lb = [x for x in xs if x <= cx]
    rb = [x for x in xs if x > cx]
    cb = P.cells.get(key)
    lx = lb[-1] if lb else (cb[0] if cb else None)
    rx = rb[0] if rb else (cb[2] if cb else None)
    m["gap_bar_left_sp"] = round((core[0] - lx) / u, 2) if lx is not None else None
    m["gap_bar_right_sp"] = round((rx - core[2]) / u, 2) if rx is not None else None
    ex = P.extent.get((s, st))
    m["gap_system_left_sp"] = round((core[0] - ex[0]) / u, 1) if ex else None
    m["gap_system_right_sp"] = round((ex[1] - core[2]) / u, 1) if ex else None
    # a clef, key or meter sign in the same bar before it, or within 3 spaces of it
    near = []
    for sj, g in P.G.items():
        if g["key"][:2] != (s, st) or g["cat"] not in ("clef", "time_sig_digit") and g["cls"] not in ("keyFlat", "keySharp", "keyNatural"):
            continue
        gx = (g["box"][0] + g["box"][2]) / 2
        if (lx is not None and lx - 0.5 * u <= gx <= cx) or abs(gx - cx) <= 3 * u:
            near.append(g["cls"])
    m["clef_key_meter_near"] = sorted(set(near))
    # how many bars' crops of its own staff its ink falls in (a mark across a crop edge falls in two)
    m["crops"] = sum(1 for (ss, tt, cc), b in P.cells.items() if (ss, tt) == (s, st) and min(core[2], b[2]) - max(core[0], b[0]) > 0)
    m["px_per_space"] = round(u, 1)
    return m


def run(out_dir):
    random.seed(SEED)
    lost, read = [], []
    for plate, cfg in PLATES.items():
        X = pickle.load(open(cfg["x"], "rb"))
        rep = json.load(open(cfg["rep"]))
        bt = json.load(open(cfg["bt"]))
        W = written(cfg["xml"])
        wset = set(W)
        from tools.omr.staged.bar_truth import load_truth
        truth = load_truth(plate)
        tb = {}
        for (pl_, pg), bars in truth.items():
            for b in bars:
                p = b["place"]
                tb[(pg, p["system"], p["staff"], p["cell"])] = b
        extras = collections.Counter((i["page"], i["system"], i["staff"], i["cell"]) for i in bt["items"] if i["kind"] == "extra")
        pages = sorted({i["page"] for i in bt["items"]})
        PP = {pg: Page(X, pg) for pg in pages}
        K = {pg: staff_const(PP[pg], W) for pg in pages}
        used = set()
        # ── the lost
        items = [i for i in bt["items"] if i["kind"] in ("pitch", "rest") and i["verdict"] == "unread"]
        right = [i for i in bt["items"] if (i["kind"] == "pitch" and i["verdict"] == "right") or (i["kind"] == "rest" and i["verdict"] == "right")]
        for group, its in (("lost", items), ("read", right)):
            for it in its:
                pg = it["page"]
                P = PP[pg]
                key = (it["system"], it["staff"], it["cell"])
                st = key[:2]
                u = P.sp.get(st, 16.0)
                cb = P.cells.get(key)
                tbar = tb.get((pg,) + key)
                bd, tv = bar_dur(tbar["events"]) if tbar else (None, [])
                is_note = it["kind"] == "pitch"
                pitch = it["truth"] if is_note else None
                t = it.get("t") or 0.0
                q = it.get("q")
                row = dict(group=group, plate=plate, page=pg, system=key[0], staff=key[1], cell=key[2], where=it["where"],
                           bar=(tbar or {}).get("place", {}).get("bar"), staff_name=(tbar or {}).get("place", {}).get("staff_name"),
                           kind="note" if is_note else "rest", pitch=pitch, value_q=q, onset=t, bar_quarters=bd,
                           seen=it.get("seen"), via=it.get("via"), truth_bar=(tbar or {}).get("events"))
                row["id"] = "%s-%s-p%d-%d-%d-%d-%s-%s" % (group[0].upper(), plate[:3], pg, key[0], key[1], key[2], ("%g" % t), pitch or "rest")
                row["place_in_bar"] = "first" if t < 1e-6 else ("last" if bd and abs(t + (q or 0) - bd) < 1e-3 else "inside")
                # chord / second / unison from his bar
                mates = []
                for v in tv:
                    tt = 0.0
                    for e in v:
                        if abs(tt - t) < 1e-6 and not e["rest"]:
                            for p_ in e["pitches"]:
                                nm = "%s%s%d" % (p_["step"], {-1: "b", 1: "#", 0: "", -2: "bb", 2: "x"}[p_["alter"]], p_["octave"])
                                mates.append(nm)
                        tt += e["dur_q"] or 0.0
                if is_note:
                    others = [x for x in mates if x != pitch]
                    row["chord"] = len(set(mates)) > 1
                    row["second_mate"] = any(abs((diat(x) or 0) - (diat(pitch) or 0)) == 1 for x in others)
                    row["unison_mate"] = mates.count(pitch) > 1
                row["two_voices_in_bar"] = len(tv) > 1
                row["staff_kind"] = staff_kind(row["staff_name"])
                row["plural_staff"] = bool(re.search(r"(s|i)\b|\d\.|I+\b", (row["staff_name"] or "").split(" ")[0])) and row["staff_kind"] in ("woodwind", "brass")
                row["neighbour_bar_has_extra"] = bool(extras.get((pg, key[0], key[1], key[2] - 1)) or extras.get((pg, key[0], key[1], key[2] + 1)))
                row["own_bar_has_extra"] = bool(extras.get((pg,) + key))
                # ── find the mark: its written glyph (read) or the box at its place (lost)
                if cb is None:
                    row["error"] = "no cell box"
                    (lost if group == "lost" else read).append(row)
                    continue
                xe, how = onset_x(P, W, key, t, cb, bd)
                if not is_note and q is None:       # a whole-bar rest ('R') stands in the middle of its bar
                    xs_ = sorted(P.barx.get(st, set()))
                    mid = (cb[0] + cb[2]) / 2
                    lb_ = [x for x in xs_ if x <= mid]
                    rb_ = [x for x in xs_ if x > mid]
                    xe, how = ((lb_[-1] if lb_ else cb[0]) + (rb_[0] if rb_ else cb[2])) / 2, "bar_middle"
                kc = K[pg].get(st)
                pos_e = (kc - diat(pitch)) if (is_note and kc is not None and diat(pitch) is not None) else None
                row["x_est"], row["x_how"], row["pos_expected"] = round(xe, 1), how, pos_e
                cand = []
                for sj, g in P.G.items():
                    if g["key"][:2] != st or abs(g["key"][2] - key[2]) > 1:
                        continue
                    if is_note and g["cat"] != "notehead":
                        continue
                    if not is_note and g["cat"] != "rest":
                        continue
                    gx = (g["box"][0] + g["box"][2]) / 2
                    dx = abs(gx - xe) / u
                    if group == "read":
                        if sj not in wset or not any(abs(on - t) < 1e-3 and (nm == (pitch or "rest")) for on, nm in W[sj]):
                            continue
                        cand.append((0, sj))
                        continue
                    if sj in wset or sj in used:
                        continue
                    if dx > 3.0:
                        continue
                    dp = abs(P.pos.get(sj, 99) - pos_e) if (is_note and pos_e is not None and sj in P.pos) else (0 if not is_note else 3)
                    if is_note and dp > 1.6:
                        continue
                    if not is_note:     # a rest stands in its own staff (a whole rest of a resting player may hang 2 spaces out)
                        Lr = P.lines[st]
                        gyc = (g["box"][1] + g["box"][3]) / 2
                        if not (Lr[0] - 2.2 * u <= gyc <= Lr[-1] + 2.2 * u):
                            continue
                    cand.append((dx + 1.5 * dp, sj))
                cand.sort()
                subj = cand[0][1] if cand else None
                if group == "read" and not subj:
                    continue
                if subj:
                    used.add(subj)
                    g = P.G[subj]
                    row["box"] = dict(subj=subj, cls=g["cls"], conf=round(float(g["conf"] or 0), 3), page_box=[round(v, 1) for v in g["box"]],
                                      pos=P.pos.get(subj), dx_sp=round(cand[0][0], 2) if group == "lost" else 0)
                    win = g["box"]
                else:
                    if is_note and pos_e is not None:
                        y = y_of(P, st, pos_e)
                        win = [xe - 1.0 * u, y - 0.7 * u, xe + 1.0 * u, y + 0.7 * u]
                    else:
                        L = P.lines[st]
                        ink0, ink20 = ink_of(plate, pg, P)
                        win = rest_window(ink20, xe, L, u, q is None, cb) or [xe - 1.2 * u, L[0] - 0.6 * u, xe + 1.2 * u, L[-1] + 0.6 * u]
                    row["box"] = None
                    row["search_window"] = [round(v, 1) for v in win]
                ink, ink2 = ink_of(plate, pg, P)
                core = tight(ink2, win) or tight(ink, win)
                if is_note and core:
                    pr_ = row["box"]["pos"] if (row["box"] and row["box"].get("pos") is not None) else pos_e
                    if pr_ is not None:
                        core = head_core(ink2, win, y_of(P, st, pr_), (win[0] + win[2]) / 2 if subj else xe, u) or core
                row["ink_box"] = [round(v, 1) for v in core] if core else None
                if subj and core:
                    row["box"]["box_over_ink_area"] = round(area(win) / max(1.0, area(core)), 2)
                if not core:
                    row["ink"] = dict(ink_present=False)
                    (lost if group == "lost" else read).append(row)
                    continue
                row["ink"] = around(P, plate, pg, key, core, u, ink, ink2, is_note)
                pos_ref = row["box"]["pos"] if (row["box"] and row["box"].get("pos") is not None) else pos_e
                if is_note and pos_ref is not None:
                    row["ink"]["ledger_lines"] = int(max(0, (-pos_ref + 0.5) // 2, (pos_ref - 8 + 0.5) // 2))
                other, refused, claims, readers, vreaders = gather_side(P, plate, core, subj, u, W)
                row["other_boxes_over_ink"] = other
                row["refused_boxes_over_ink"] = refused
                row["claims_over_ink"] = claims
                row["readers_over_ink"] = readers
                row["verdict_boxes_over_ink"] = vreaders
                if group == "read":
                    read.append(row)
                    continue
                # ── its life
                rows = life(P, subj) if subj else []
                row["adjudicate"] = [short_row(r) + " [%s]" % r.get("decider") for r in rows]
                row["later"] = [short_row(r) + " [%s]" % r.get("decider") for r in rows if stage_of(r.get("decider")) in ("EVALUATE", "INFER")
                                or r.get("supersedes") not in (None, "None")]
                row["first_doubt"] = first_doubt(rows)
                row["export"] = export_reason(rep, key, pg, subj)
                row["written_elsewhere"] = row["via"] == "shifted"
                if row["written_elsewhere"]:
                    row["killer_note"] = "bar_truth pairs it as shifted (written at another beat)"
                ref = P.refused(subj) if subj else None
                own = P.live(subj, "glyph_owner") if subj else None
                own_other = bool(own and own["outcome"] == "decided" and own["value"] and own["value"] != "staff/%d/%d/%d" % (pg, st[0], st[1]))
                dur = P.live(subj, "duration") if subj else None
                if row["written_elsewhere"]:
                    la, killer = "EXPORT (written, at another beat)", "an earlier event of the bar moved it"
                elif not subj:
                    if row["verdict_boxes_over_ink"]:
                        la, killer = "GATHER (an unboxed reader filed it)", "; ".join(row["verdict_boxes_over_ink"])[:200]
                    elif row["ink"].get("ink_present") and any("(written:%s)" % (pitch or "rest") in o for o in other):
                        la, killer = "EXPORT (written, at another beat)", "its own box is written, at another beat of the bar: " + ",".join(
                            o for o in other if "(written:" in o)
                        row["written_elsewhere"] = True
                    elif row["ink"].get("ink_present") and any("(written:" in o for o in other if o.startswith(("notehead", "rest"))):
                        la, killer = "GATHER (its ink is inside a box written as another note or rest)", "one box for two marks: " + ",".join(
                            o for o in other if "(written:" in o)
                    elif row["ink"].get("ink_present"):
                        la, killer = "never (ink on the page, no box)", "detector drew no box" + (
                            "; ink held by " + ",".join(claims) if claims else "") + ("; under " + ",".join(other) if other else "")
                    else:
                        la, killer = "never (no ink found at its place)", "nothing printed where we looked"
                elif ref:
                    la, killer = "GATHER (boxed)", "%s refused it: %s" % (ref["decider"], ref["reason"])
                elif own_other:
                    la, killer = "GATHER (boxed)", "%s gave it to %s (%s)" % (own["decider"], own["value"], own["reason"])
                else:
                    dd = (dur or {}).get("outcome")
                    la = "INFER (kept as a %s%s)" % ("note" if is_note else "rest", "" if dd == "decided" else ", value " + str(dd))
                    killer = "EXPORT: " + ("; ".join(row["export"]) if row["export"] else "not written (no bar reason filed)")
                row["last_alive"], row["killer"] = la, killer
                row["had_box"] = bool(subj)
                lost.append(row)
    json.dump(dict(lost=lost, read=read, sources={k: v["record"] for k, v in PLATES.items()}, seed=SEED),
              open(out_dir + "/ledger.json", "w"), indent=1, default=str)
    cols = ["id", "plate", "page", "where", "bar", "kind", "pitch", "value_q", "onset", "place_in_bar", "seen", "had_box", "box", "ink_box",
            "last_alive", "killer", "first_doubt", "export", "other_boxes_over_ink", "refused_boxes_over_ink", "claims_over_ink", "ink",
            "staff_kind", "two_voices_in_bar", "chord", "second_mate", "neighbour_bar_has_extra"]
    with open(out_dir + "/ledger.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in lost:
            w.writerow([json.dumps(r.get(c), default=str) if isinstance(r.get(c), (dict, list)) else r.get(c) for c in cols])
    print("lost", len(lost), collections.Counter((r["plate"], r["page"], r["kind"]) for r in lost))
    print("read", len(read), collections.Counter((r["plate"], r["kind"]) for r in read))


if __name__ == "__main__":
    sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-abd902d63c077b0a5")
    run(sys.argv[1])
