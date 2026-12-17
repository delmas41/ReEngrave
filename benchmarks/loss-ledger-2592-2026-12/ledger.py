"""ROADMAP 2.592 -- ONE LEDGER. One row per item Sean's bar truth calls wrong or unread on Litolff p2, p3 and Brahms p1,
every kind of mark together, with the same columns; and the same place measures on every item the same score calls RIGHT
(the comparison side). A census: reads the re-adjudicated record of today's main, the written file, the score and the page
rasters; changes nothing.

Inputs (made by arm.sh on this branch's tree; nothing gathered):
    BASE/{litolff,brahms}.full.json      observations, verdicts, abstentions after ADJUDICATE..INFER
    BASE/{litolff,brahms}.musicxml       the written file (notes traced: rg="glyph/...")
    BASE/score/{litolff_p2,litolff_p3,brahms_p1}.json   `bar_truth score --json`
    SCR/rgb_<plate>_<page>.npy           the page rasters the pipeline read

    python3 ledger.py BASE OUT_DIR       -> OUT_DIR/ledger.json, ledger.csv

How a place is found. Marks in the written file carry no glyph id, so every item -- lost or right -- is placed the same way:
the beat's x from the written notes of the same system and bar (every staff of a system stands in one column), its height
from the staff's lines, and a WINDOW per kind where that kind is printed (a head at its staff position, a rest in the staff,
a dynamic or word or hairpin under the staff, a fermata or trill over it, an arc from its note on). Everything any reader
filed with a page box inside the window is the row's BOX / READ evidence; the verdicts on those boxes are DECIDED."""
import collections
import csv
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from tools.omr.staged import bar_truth as BT  # noqa: E402  (read-only: parse the truth bars)

SCR = "/private/tmp/claude-501/s/939606582134/scratchpad/"
PAGES = {"litolff": [2, 3], "brahms": [1]}
STEPS = "CDEFGAB"

# ───────────── the kind of an item, and the family of boxes / readers that would carry it ─────────────

def kind_of(it):
    k = it["kind"]
    if k in ("pitch", "value", "extra"):
        return "note"
    if k == "rest":
        return "rest"
    if k in ("tie", "slur"):
        return k
    if k == "slash":
        return "slash"
    if k.startswith("mark:"):
        return k[5:]
    return k


FAMILY = {   # glyph classes / record quantities that would carry the kind
    "note": dict(cls=r"^notehead", q=("notehead_ink", "unboxed_rest_shape")),
    "rest": dict(cls=r"^rest", q=("rest", "unboxed_rest_shape", "empty_bar_rest_search")),
    "tie": dict(cls=r"^(tie|slur)$", q=("arc_box", "page_arc", "page_span")),
    "slur": dict(cls=r"^(tie|slur)$", q=("arc_box", "page_arc", "page_span")),
    "dynamic": dict(cls=r"^dynamic(?!.*Hairpin)", q=("dynamic_letter",)),
    "word": dict(cls=r"^$", q=("direction_word",)),
    "hairpin": dict(cls=r"Hairpin", q=("wedge_box", "page_span")),
    "fermata": dict(cls=r"^fermata", q=("fermata_mark",)),
    "staccato": dict(cls=r"^(articStacc|augmentationDot)", q=("aug_dot", "articulation_mark")),
    "slash": dict(cls=r"^(tremolo|stem)", q=("stem_slash",)),
    "grace": dict(cls=r"^(grace|noteheadBlack)", q=()),
    "trill": dict(cls=r"^ornamentTrill", q=("ornament_mark",)),
    "rehearsal": dict(cls=r"^$", q=("direction_word", "printed_bar_number")),
    "clef": dict(cls=r"^clef", q=()),
}

REFUSAL_Q = {"notehead": "notehead_is_not_a_notehead", "rest": "rest_is_not_a_rest", "accidental": "accidental_is_not_an_accidental",
             "dynamic": "dynamic_is_not_a_dynamic", "flag": "flag_is_not_a_flag"}


def vnum(rid):
    try:
        return int(str(rid).split(":")[1])
    except Exception:
        return 0


def gnum(s):
    return tuple(int(v) for v in s.split("/")[1:])


def overlap(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def area(a):
    return max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])


def short(x, n=90):
    s = x if isinstance(x, str) else json.dumps(x, default=str)
    return s if len(s) <= n else s[:n] + "..."


# ───────────── the record of one plate, its pages only ─────────────

class Rec:
    def __init__(self, path, pages):
        d = json.load(open(path))
        keep = set(pages)
        pg = lambda s: (lambda p: int(p[1]) if len(p) > 1 and p[1].lstrip("-").isdigit() else None)(str(s).split("/"))
        self.G, self.boxed, self.pos = {}, [], {}
        self.lines, self.sp, self.cells = {}, {}, {}
        self.V = collections.defaultdict(list)
        self.cellV = collections.defaultdict(list)
        self.pagerows = collections.defaultdict(list)
        self.mg, self.arcrow = {}, {}
        for o in d["observations"]:
            p = pg(o["subject"])
            if p not in keep:
                continue
            q = o["quantity"]
            det = o.get("detail") if isinstance(o.get("detail"), dict) else {}
            if q == "glyph_box":
                self.G[o["subject"]] = dict(subj=o["subject"], cls=o["value"][0], cat=det.get("category"), conf=o.get("score"),
                                            box=[float(v) for v in det["bbox_page_px"]], page=p)
                continue
            if q == "staff_lines":
                self.lines[(p,) + gnum(o["subject"])[1:3]] = [float(v) for v in o["value"]]
            elif q == "staff_spacing":
                self.sp[(p,) + gnum(o["subject"])[1:3]] = float(o["value"])
            elif q == "cell_box":
                self.cells[(p,) + gnum(o["subject"])[1:4]] = [float(v) for v in o["value"]]
            elif q == "notehead_staff_position":
                self.pos[o["subject"]] = float(o["value"])
            if q == "mark_group":
                self.mg[o["subject"]] = dict(group=o["value"], rep=det.get("rep"), size=det.get("size"), how=det.get("head_how"))
            if q == "page_arc":
                self.arcrow[o["id"]] = dict(ends=det.get("ends"), box=det.get("bbox_page_px"), page=p)
            if q in ("stroke", "page_stroke", "claimed_area", "glyph_conf", "glyph_strokes", "page_mark"):
                continue
            bb = det.get("bbox_page_px") or det.get("box")
            if q == "stem_slash":
                for s in det.get("strokes") or []:
                    if isinstance(s, dict) and s.get("box"):
                        self.boxed.append(dict(page=p, q=q, reader=o.get("reader"), subj=o["subject"], box=[float(v) for v in s["box"]],
                                               value=short(s.get("reason")), kind="obs", id=o["id"]))
                continue
            if isinstance(bb, list) and len(bb) == 4 and all(isinstance(v, (int, float)) for v in bb):
                self.boxed.append(dict(page=p, q=q, reader=o.get("reader"), subj=o["subject"], box=[float(v) for v in bb],
                                       value=short(o.get("value")), kind="obs", id=o["id"], score=o.get("score")))
        for a in d["abstentions"]:
            p = pg(a["subject"])
            if p not in keep:
                continue
            det = a.get("detail") if isinstance(a.get("detail"), dict) else {}
            bb = det.get("bbox_page_px") or det.get("box")
            row = dict(page=p, q=a["quantity"], reader=a.get("reader"), subj=a["subject"], reason=a.get("reason"),
                       why=det.get("why") or det.get("note"), kind="abs", id=a["id"])
            if isinstance(bb, list) and len(bb) == 4 and all(isinstance(v, (int, float)) for v in bb):
                row["box"] = [float(v) for v in bb]
                self.boxed.append(row)
            self.V[a["subject"]].append(dict(id=a["id"], quantity=a["quantity"], outcome="abstained", value=None,
                                             decider=a.get("reader"), reason=a.get("reason"), detail=det))
        for v in d["verdicts"]:
            p = pg(v["subject"])
            if p not in keep:
                continue
            row = dict(id=v["id"], quantity=v["quantity"], outcome=v.get("outcome"), value=v.get("value"), decider=v.get("decider"),
                       reason=v.get("reason"), supersedes=v.get("supersedes"), margin=v.get("margin"),
                       detail=v.get("detail") if isinstance(v.get("detail"), dict) else {})
            self.V[v["subject"]].append(row)
            if v["subject"].startswith("cell/"):
                self.cellV[(p,) + gnum(v["subject"])[1:4]].append(row)
            if v["subject"].startswith("page/"):
                self.pagerows[p].append(row)
        del d
        self.runs = collections.defaultdict(list)
        for p, rows in self.pagerows.items():
            for v in rows:
                if v["quantity"] == "page_arc_binding":
                    for r in (v["detail"] or {}).get("runs") or []:
                        a = self.arcrow.get(r.get("row"))
                        if a and a.get("ends"):
                            r = dict(r, ends=a["ends"], box=a["box"])
                            self.runs[p].append(r)

    def live(self, subj, q):
        rows = [v for v in self.V.get(subj, []) if v["quantity"] == q]
        if not rows:
            return None
        sup = {v.get("supersedes") for v in rows}
        ch = [v for v in rows if v["id"] not in sup] or rows
        return max(ch, key=lambda v: vnum(v["id"]))

    def refusal(self, subj):
        g = self.G.get(subj)
        if not g:
            return None
        q = REFUSAL_Q.get(g["cat"])
        if g["cls"] in ("slur", "tie"):
            q = "arc_is_not_an_arc"
        if g["cls"] == "arpeggiato":
            q = "arpeggiato_is_not_an_arpeggiato"
        if not q:
            return None
        v = self.live(subj, q)
        if v and v["outcome"] == "decided" and v["value"] in (True, "True"):
            return v["reason"] or "refused"
        return None


# ───────────── the written file: rg -> onsets; voices per cell ─────────────

def written(xml):
    out = {}
    root = ET.parse(xml).getroot()
    for part in root.findall("part"):
        div = None
        for m in part.findall("measure"):
            d_ = m.find("attributes/divisions")
            if d_ is not None:
                div = int(d_.text)
            cur = last = 0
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
                    on, last = cur, cur
                    cur += dur
                rg = el.get("rg")
                if rg and rg.startswith("glyph/") and div and el.get("print-object") != "no":
                    p = el.find("pitch")
                    nm = "rest" if el.find("rest") is not None else (
                        "%s%s%s" % (p.findtext("step"), {-1: "b", 1: "#", 0: "", -2: "bb", 2: "x"}[int(float(p.findtext("alter") or 0))],
                                    p.findtext("octave")) if p is not None else "?")
                    out.setdefault(rg, []).append((on / div, nm))
    return out


def diat(p):
    m = re.fullmatch(r"([A-G])(bb|b|#|x|n)?(-?\d+)", p or "")
    return int(m.group(3)) * 7 + STEPS.index(m.group(1)) if m else None


class Geo:
    """x of a beat and y of a staff position, per (page, system, staff, cell)."""

    def __init__(self, R, W, pages):
        self.R = R
        self.col = collections.defaultdict(lambda: collections.defaultdict(list))
        acc = collections.defaultdict(collections.Counter)
        for rg, lst in W.items():
            g = gnum(rg)
            if g[0] not in pages or rg not in R.G:
                continue
            b = R.G[rg]["box"]
            for on, nm in lst:
                self.col[(g[0], g[1], g[3])][round(on, 3)].append((b[0] + b[2]) / 2)
                d = diat(nm)
                if d is not None and rg in R.pos:
                    acc[(g[0], g[1], g[2])][d + round(R.pos[rg])] += 1
        self.const = {k: c.most_common(1)[0][0] for k, c in acc.items()}

    def x(self, page, sys_, staff, cell, t, bar_q=None):
        cb = self.R.cells.get((page, sys_, staff, cell))
        u = self.R.sp.get((page, sys_, staff), 16.0)
        col = sorted((on, float(np.median(xs))) for on, xs in self.col[(page, sys_, cell)].items())
        if t is None:
            t = 0.0
        for on, x in col:
            if abs(on - t) < 1e-3:
                return x, "column"
        if not cb:
            return None, "no_cell"
        left = [(on, x) for on, x in col if on < t]
        right = [(on, x) for on, x in col if on > t]
        a = left[-1] if left else (0.0, cb[0] + 1.5 * u)
        b = right[0] if right else ((bar_q or (t + 1)), cb[2] - 0.5 * u)
        if b[0] <= a[0]:
            return (a[1] + b[1]) / 2, "guess"
        return a[1] + (t - a[0]) / (b[0] - a[0]) * (b[1] - a[1]), "interp"

    def y_of_pitch(self, page, sys_, staff, pitch):
        c = self.const.get((page, sys_, staff))
        d = diat(pitch)
        L = self.R.lines.get((page, sys_, staff))
        if c is None or d is None or not L:
            return None, None
        pos = c - d
        return L[0] + pos * (L[-1] - L[0]) / 8.0, pos


# ───────────── ink (staff lines out), for "is its ink on the page" and "does it touch other ink" ─────────────

_INK = {}


def ink_of(plate, page, R):
    k = (plate, page)
    if k in _INK:
        return _INK[k]
    a = np.load(SCR + "rgb_%s_%d.npy" % (plate, page))
    ink = a.mean(axis=2) < 140 if a.ndim == 3 else a < 140
    out = ink.copy()
    for (p, s, st), L in R.lines.items():
        if p != page:
            continue
        u = R.sp.get((p, s, st), 16.0)
        lim = max(1, int(round(0.12 * u)))
        for y in L:
            yy0, yy1 = int(y) - lim - 1, int(y) + lim + 2
            band = out[yy0:yy1]
            above = ink[max(0, yy0 - 2):yy0]
            below = ink[yy1:yy1 + 2]
            keep = (above.any(axis=0) if above.size else 0) & (below.any(axis=0) if below.size else 0)
            band[:, ~keep] = False
            out[yy0:yy1] = band
    _INK[k] = (ink, out)
    return _INK[k]


# ───────────── windows per kind ─────────────

def window(kind, it, x, L, u, ypitch):
    top, bot = L[0], L[-1]
    if kind == "note":
        if ypitch is not None:
            return [x - 1.0 * u, ypitch - 0.75 * u, x + 1.0 * u, ypitch + 0.75 * u]
        return [x - 1.0 * u, top - 3 * u, x + 1.0 * u, bot + 3 * u]
    if kind == "rest":
        return [x - 1.3 * u, top - 1.5 * u, x + 1.3 * u, bot + 1.5 * u]
    if kind in ("tie", "slur"):
        return [x - 0.5 * u, top - 3.5 * u, x + 4.0 * u, bot + 3.5 * u]
    if kind in ("dynamic", "word"):
        return [x - 2.0 * u, bot + 0.3 * u, x + 5.0 * u, bot + 5.5 * u]
    if kind == "hairpin":
        return [x - 1.0 * u, bot + 0.3 * u, x + 8.0 * u, bot + 5.5 * u]
    if kind in ("fermata", "trill", "rehearsal"):
        return [x - 2.0 * u, top - 5.0 * u, x + 2.5 * u, top - 0.2 * u]
    if kind == "staccato":
        return [x - 1.0 * u, top - 3.5 * u, x + 1.0 * u, bot + 3.5 * u]
    if kind == "slash":
        return [x - 1.0 * u, top - 4.0 * u, x + 1.0 * u, bot + 4.0 * u]
    if kind == "grace":
        return [x - 3.5 * u, top - 3.0 * u, x - 0.3 * u, bot + 3.0 * u]
    if kind == "clef":
        return [x - 3.5 * u, top - 1.0 * u, x + 1.0 * u, bot + 1.0 * u]
    return [x - 1.5 * u, top - 3 * u, x + 1.5 * u, bot + 3 * u]


def alt_window(kind, x, L, u):
    """the other side a mark may stand on (a dynamic or word over the staff in a two-voice bar; a fermata under)"""
    top, bot = L[0], L[-1]
    if kind in ("dynamic", "word", "hairpin"):
        return [x - 2.0 * u, top - 5.0 * u, x + 5.0 * u, top - 0.3 * u]
    if kind in ("fermata", "trill"):
        return [x - 2.0 * u, bot + 0.2 * u, x + 2.5 * u, bot + 5.0 * u]
    return None


# ───────────── one item ─────────────

def family_hits(R, page, kind, win):
    fam = FAMILY.get(kind, dict(cls=r"^$", q=()))
    own, other = [], []
    for g in R.G.values():
        if g["page"] != page or overlap(g["box"], win) <= 0.25 * min(area(g["box"]), area(win)) + 1e-9:
            continue
        if g["cls"] in ("staff", "beam", "ledgerLine"):      # structural boxes every place has
            continue
        own_kind = bool(re.search(fam["cls"], g["cls"])) if fam["cls"] != r"^$" else False
        (own if own_kind else other).append(g)
    readers = [b for b in R.boxed if b["page"] == page and b["q"] in fam["q"] and overlap(b["box"], win) > 0]
    return own, other, readers


EX = {}


def box_story(R, g):
    """what the record did with one glyph box: refused (reason) / owned by another staff / pitch / duration / dot role ...,
    and what EXPORT did with it (written as what, at which beat; the exporter's own refusal buckets; its mark group)"""
    s = g["subj"]
    out = dict(subj=s, cls=g["cls"], conf=round(g["conf"] or 0, 3), box=[round(v) for v in g["box"]])
    if s in EX.get("W", {}):
        out["written"] = EX["W"][s][:3]
    if s in EX.get("refused", {}):
        out["export_refused"] = sorted(set(EX["refused"][s]))[:3]
    mg = R.mg.get(s)
    if mg and mg.get("size") and mg["size"] > 1:
        out["mark_group"] = dict(rep=mg["rep"], size=mg["size"])
    r = R.refusal(s)
    if r:
        out["refused"] = r
    own = R.live(s, "glyph_owner") or R.live(s, "arc_owner")
    if own and own["outcome"] == "decided":
        out["owner"] = own["value"]
    for q in ("pitch", "duration", "arc_kind", "tie_pair", "dot_role", "fermata_owner", "dynamic_is_not_a_dynamic", "head_stem"):
        v = R.live(s, q)
        if v:
            out[q] = (v["outcome"], short(v["value"], 60), v["reason"])
    return out


def own_staff(subj):
    p = subj.split("/")
    return "staff/%s/%s/%s" % (p[1], p[2], p[3])


def trace_item(it, R, geo, W_rg, plate):
    page, sys_, staff, cell = it["page"], it["system"], it["staff"], it["cell"]
    kind = kind_of(it)
    L = R.lines.get((page, sys_, staff))
    u = R.sp.get((page, sys_, staff), 16.0)
    row = dict(kind=kind, bt_kind=it["kind"], page=page, system=sys_, staff=staff, cell=cell, where=it["where"], beat=it.get("t"),
               sub=it["sub"], truth=it.get("truth"), got=it.get("got"), verdict=it["verdict"], seen=it.get("seen"),
               flag=it.get("flag"), via=it.get("via"), shift=it.get("shift"), loss=it.get("loss"),
               root=it.get("root"), hangs_on=it.get("hangs_on"), bar_marks=it.get("bar_marks"))
    if not L:
        row.update(place="no_staff_lines")
        return row
    t = it.get("t")
    pitch = None
    if kind == "note":
        pitch = it.get("truth") if it["kind"] != "extra" else it.get("got")
        if it["kind"] == "value":
            m = re.search(r"([A-G](?:bb|b|#|x|n)?-?\d+)", it.get("sub") or "")
            pitch = m.group(1) if m else None
    x, how = geo.x(page, sys_, staff, cell, t)
    if x is None:
        row.update(place="no_x")
        return row
    yp, pos = geo.y_of_pitch(page, sys_, staff, pitch) if pitch else (None, None)
    win = window(kind, it, x, L, u, yp)
    own, other, readers = family_hits(R, page, kind, win)
    if kind in ("tie", "slur", "hairpin", "dynamic", "word"):
        here = "staff/%d/%d/%d" % (page, sys_, staff)
        mine = lambda g: (R.live(g["subj"], "arc_owner") or R.live(g["subj"], "glyph_owner") or {}).get("value") in (here, None)
        other = other + [g for g in own if not mine(g)]
        own = [g for g in own if mine(g)]
    if kind == "note" and yp is not None:
        near = [g for g in own if abs((g["box"][1] + g["box"][3]) / 2 - yp) <= 0.35 * u]
        other = other + [g for g in own if g not in near]
        own = near
    aw = alt_window(kind, x, L, u)
    if aw and not own and not readers:
        o2, ot2, r2 = family_hits(R, page, kind, aw)
        if o2 or r2:
            own, other, readers, win = o2, ot2, r2, aw
            row["other_side"] = True
    cb = R.cells.get((page, sys_, staff, cell)) or [0, 0, 0, 0]
    row.update(x=round(x, 1), x_how=how, staff_pos=pos, u=u, window=[round(v) for v in win],
               near_barline=bool(cb[2] and min(abs(x - cb[0]), abs(x - cb[2])) < 1.5 * u),
               inside_staff=(pos is not None and 0 <= pos <= 8) if kind in ("note",) else None,
               own_boxes=[box_story(R, g) for g in sorted(own, key=lambda g: -(g["conf"] or 0))][:6],
               other_boxes=sorted({g["cls"] + ("(refused)" if R.refusal(g["subj"]) else "") for g in other}),
               other_refused=sum(1 for g in other if R.refusal(g["subj"])),
               readers=[dict(q=b["q"], reader=b.get("reader"), kind=b["kind"], value=b.get("value"), reason=b.get("reason"),
                             why=b.get("why"), box=[round(v) for v in b["box"]]) for b in readers][:8])
    if kind in ("tie", "slur"):
        top, bot = L[0], L[-1]
        cand = []
        for r in R.runs.get(page, []):
            (ax, ay) = r["ends"][0][:2]
            (bx, by) = r["ends"][-1][:2]
            if r.get("home") and r["home"] != "staff/%d/%d/%d" % (page, sys_, staff):
                continue
            for ex_, ey_ in ((ax, ay), (bx, by)):
                if x - 1.5 * u <= ex_ <= x + 3.0 * u and top - 4.5 * u <= ey_ <= bot + 4.5 * u:
                    cand.append(dict(status=r.get("status"), kind=r.get("kind"), why=r.get("why") or r.get("reason"), home=r.get("home"),
                                     start=r.get("start"), stop=r.get("stop"), rule=r.get("rule"), ends=[[round(ax), round(ay)], [round(bx), round(by)]]))
                    break
        row["arc_runs"] = cand[:4]
    # what the bar's cell verdicts say for the marks (dynamic letters, words)
    cv = R.cellV.get((page, sys_, staff, cell), [])
    if kind in ("dynamic", "word", "rehearsal"):
        q = "dynamic" if kind == "dynamic" else "direction"
        v = [r for r in cv if r["quantity"] == q]
        if v:
            v = max(v, key=lambda r: vnum(r["id"]))
            row["cell_verdict"] = (v["outcome"], short(v["value"], 120), v["reason"])
    row["bar_red_reason"] = EX.get("red", {}).get((page, sys_, staff, cell))
    # ink: is there ink in the window, and does the ink there touch other ink
    ink, ink2 = ink_of(plate, page, R)
    x0, y0, x1, y1 = [int(round(v)) for v in win]
    x0, y0 = max(0, x0), max(0, y0)
    sub = ink2[y0:y1, x0:x1]
    row["ink_px"] = int(sub.sum())
    row["ink_present"] = bool(sub.sum() >= 0.15 * u * u)
    return row


# ───────────── stage and reason, in one small vocabulary ─────────────
# LAST STAGE ALIVE:  PAGE (ink only)  GATHER  ADJUDICATE  EXPORT  WRITTEN_WRONG  TRUTH
# ───────────── stage and reason, in one small vocabulary ─────────────
# LAST STAGE ALIVE:  PAGE (ink only)  GATHER  ADJUDICATE  EXPORT  WRITTEN_WRONG  DEPENDS (on another lost thing)  TRUTH
REASONS = {
    "no_box_ink_there": "ink on the page, no box and no reader filed it",
    "one_box_two_marks": "its ink lies inside the box of a neighbouring mark of its kind (one box, two marks); no box of its own",
    "read_refused_at_gather": "a reader saw it and refused or could not finish it at GATHER (lexicon, untraced, below threshold)",
    "box_refused_as_other_mark": "boxed, then refused or dropped because its ink is counted as another mark (duplicate, claimed, grouped)",
    "box_refused_shape": "boxed, then refused on its own shape or position (stem, ladder, barline ink, crop)",
    "given_to_other_staff": "boxed, then given to the neighbouring staff",
    "kept_value_open": "survived as itself, its value or kind left open, dropped at EXPORT",
    "kept_not_written": "survived as itself and decided; EXPORT did not write it (its bar red or partial)",
    "lost_with_its_note": "read and bound, lost because the note or mark it hangs on is lost or wrong",
    "written_at_other_beat": "written, but at another beat of its bar (the bar's time slid)",
    "decided_wrong": "read and decided, to the wrong value (step, accidental, letters, kind, length)",
    "letters_miscounted": "a dynamic's letters counted from boxes on merged ink (sf as f, ff as fff)",
    "extra_from_other_ink": "written where nothing of its kind is printed: another mark's ink read as this kind",
    "no_reader": "no reader for this kind exists",
    "truth_slip": "the bar truth is wrong here (Sean / page facts)",
}

TRUTH_SLIPS = [   # brief: Flute 13 p; hairpins over a barline counted in both bars; Horn 8 an extra tie
    ("brahms", "Flute bar 13", "mark:dynamic", "p", None),
    ("brahms", "Flute bar 18", "mark:hairpin", None, "unread"), ("brahms", "Flute bar 19", "mark:hairpin", None, "unread"),
    ("brahms", "Bassoon bar 18", "mark:hairpin", None, "unread"),
    ("brahms", "Horn bar 8", "tie", None, "wrong"),
    # 2.576 group A: one-step-off entries Sean overruled 2026-12-15 (the file is right)
    ("litolff", "Flutes bar 18", "pitch", None, "wrong"), ("litolff", "Oboes bar 18", "pitch", None, "wrong"),
    ("litolff", "Oboes bar 32", "pitch", None, "wrong"),
]


def is_truth_slip(plate, it):
    for p, w, k, tr, ver in TRUTH_SLIPS:
        if p == plate and it["where"] == w and it["kind"] == k and (tr is None or tr in (it.get("truth"), it.get("got"))) \
                and (ver is None or it["verdict"] == ver):
            if k == "pitch" and it.get("loss") != "note one step off":
                continue
            if k == "mark:hairpin" and w == "Flute bar 18" and "dim" in (it.get("sub") or "") + (it.get("truth") or ""):
                continue      # Flute 18's dim is a real loss (2.589 sheet 1 no. 6); its cresc is the truth's double count
            return True
    return False


# Per-item fates other lanes traced today (SEEDS; checked against this record in `seed_check`). key: plate, where, kind,
# a string the item's truth/got/sub must contain (or None) -> (stage, reason, sentence, source)
SEEDS = [
    # 2.589 hairpins (KEY.md sheets 1-3)
    *[("brahms", w, "mark:hairpin", c, "GATHER", "no_box_ink_there", "hairpin ink joined to another mark (%s), never read whole" % why, "2.589 s1")
      for w, c, why in [("Flute bar 8", None, "the beam"), ("Violin II bar 8", None, "a slur"), ("Viola bar 8", None, "arms apart, a slur beside"),
                        ("Violin I bar 12", None, "a stem at its point"), ("Viola bar 11", None, "runs into espr."),
                        ("Flute bar 18", "dim", "the f"), ("Violin I bar 16", None, "slur ends, the cresc's mouth"),
                        ("Violin I bar 18", None, "the f"), ("Viola bar 15", None, "a slur end")]],
    ("litolff", "Horns bar 62", "mark:hairpin", None, "GATHER", "no_box_ink_there", "hairpin between sf and p, crossed by a barline, never read", "2.589 s1"),
    *[("brahms", w, "mark:hairpin", None, "DEPENDS", "lost_with_its_note", why, "2.589 s2")
      for w, why in [("Flute bar 12", "bound; its end note's value undecided (two players a second apart, a false head box)"),
                     ("Bassoon bar 11", "bound; a sliver box on the barline blocks its stop"),
                     ("Bassoon bar 12", "bound; the heads at its end refused, taken by a page claim"),
                     ("Violin II bar 12", "bound; its first note's value undecided"),
                     ("Cello bar 8", "bound; ends on the grace note, not written"),
                     ("Bassoon bar 17", "bound; a sliver box on the barline blocks its start")]],
    ("brahms", "Violin I bar 15", "mark:hairpin", None, "ADJUDICATE", "box_refused_as_other_mark", "read; refused inside_a_word (arco's box)", "2.589 s3"),
    ("brahms", "Violin II bar 16", "mark:hairpin", None, "ADJUDICATE", "box_refused_as_other_mark", "read; refused inside_a_word (cresc.'s box)", "2.589 s3"),
    # 2.587 dynamics
    *[("litolff", w, "mark:dynamic", "sf", "GATHER", "letters_miscounted", "the s tucked in the hook of the f: no s box, one f box over the sf", "2.587 a")
      for w in ("Flutes bar 39", "Flutes bar 40", "Flutes bar 41", "Flutes bar 42", "Bassoons bar 39", "Bassoons bar 42")],
    ("litolff", "Trumpets bar 43", "mark:dynamic", "sf", "GATHER", "letters_miscounted", "the s boxed as f, written ff", "2.587 a"),
    ("litolff", "Viola bar 39", "mark:dynamic", "sf", "ADJUDICATE", "letters_miscounted", "the f boxed twice; abstained", "2.587 a"),
    ("litolff", "Oboes bar 22", "mark:dynamic", "ff", "ADJUDICATE", "letters_miscounted", "three boxes on two interlocked f, written fff", "2.587 a"),
    ("litolff", "Clarinets bar 22", "mark:dynamic", "ff", "ADJUDICATE", "letters_miscounted", "three boxes on two interlocked f, written fff", "2.587 a"),
    ("brahms", "Violin bar 21", "mark:dynamic", "pp", "ADJUDICATE", "letters_miscounted", "pp written ppp", "2.587 a"),
    ("litolff", "Oboes bar 32", "mark:dynamic", "p", "PAGE", "no_box_ink_there", "a p inside the staff lines, never boxed", "2.587 a"),
    ("litolff", "Clarinets bar 32", "mark:dynamic", "p", "PAGE", "no_box_ink_there", "a p inside the staff lines, never boxed", "2.587 a"),
    ("brahms", "Flute bar 9", "mark:dynamic", "p", "ADJUDICATE", "box_refused_as_other_mark", "boxed; withheld as letters of an unread line (2.303)", "2.587/2.590"),
    ("brahms", "Oboe bar 9", "mark:dynamic", "p", "ADJUDICATE", "box_refused_as_other_mark", "boxed three times; withheld as an unread line (2.303)", "2.587/2.590"),
    ("brahms", "Clarinet bar 9", "mark:dynamic", "p", "ADJUDICATE", "box_refused_as_other_mark", "boxed; withheld as an unread line (2.303)", "2.590"),
    ("litolff", "Bassoons bar 18", "mark:dynamic", "p", "ADJUDICATE", "given_to_other_staff", "the p of 'p cresc.' given to the staff above", "2.587 a"),
    ("brahms", "Bassoon bar 13", "mark:dynamic", "p", "ADJUDICATE", "given_to_other_staff", "in the gap, given to the staff above (two-voice bar)", "2.590"),
    ("brahms", "Horn bar 22", "mark:dynamic", "pp", "ADJUDICATE", "given_to_other_staff", "in the gap, given to the staff above (two-voice bar)", "2.590"),
    *[("brahms", w, "mark:dynamic", None, "WRITTEN_WRONG", "extra_from_other_ink", "a dynamic box on %s" % why, "2.587 b")
      for w, why in [("Viola bar 11", "espr."), ("Violin I bar 11", "espr."), ("Violin bar 11", "espr."), ("Flute bar 19", "dim."),
                     ("Viola bar 8", "tr"), ("Horn bar 8", "a flag's hook"), ("Flute bar 20", "rehearsal A"), ("Clarinet bar 15", "the player number")]],
    # 2.588 words
    *[("litolff", w, "mark:word", "cresc", "GATHER", "read_refused_at_gather", "boxed, read garbled (old-style r), refused by the lexicon", "2.588 g1")
      for w in ("Trumpets bar 18", "Violin I bar 18", "Viola bar 18", "Cello & Bass bar 18", "Violin I bar 34", "Violin II bar 34", "Cello & Bass bar 34",
                "Cellos & Basses bar 18", "Cellos & Basses bar 34")],
    ("litolff", "Cello & Bass bar 18", "mark:word", "basso", "GATHER", "read_refused_at_gather", "read 'Bassop cresc.', refused by the lexicon", "2.588 g1"),
    ("litolff", "Horns bar 18", "mark:word", None, "PAGE", "no_box_ink_there", "'p cresc. f' against the beam; never boxed", "2.588 g2"),
    ("brahms", "Viola bar 11", "mark:word", "espr", "PAGE", "no_box_ink_there", "espr. under slurs and a hairpin; never boxed", "2.588 g2"),
    ("brahms", "Viola bar 15", "mark:word", "arco", "PAGE", "no_box_ink_there", "arco touching other ink; never boxed", "2.588 g2"),
    ("brahms", "Viola bar 16", "mark:word", "cresc", "GATHER", "read_refused_at_gather", "boxed, unreadable", "2.588 g2"),
    ("brahms", "Violin I bar 11", "mark:word", "arco", "GATHER", "read_refused_at_gather", "espr. over arco boxed as one, read espr. only", "2.588 g3"),
    ("brahms", "Violin bar 15", "mark:word", "arco", "ADJUDICATE", "given_to_other_staff", "arco filed on the upper staff", "2.588 g3"),
    ("litolff", "Horns bar 50", "mark:word", "a2", "PAGE", "no_reader", "player marking a2: no reader", "2.588 g4"),
    ("brahms", "Violin bar 9", "mark:word", "pizz", "WRITTEN_WRONG", "decided_wrong", "written 'A PIZZ.' (the flag before read as A)", "2.588 g5"),
    ("brahms", "Flute bar 9", "mark:word", None, "WRITTEN_WRONG", "extra_from_other_ink", "blue 'A PIZZ.': one p boxed three times counted as an unread line", "2.588 g5"),
    ("brahms", "Oboe bar 9", "mark:word", None, "WRITTEN_WRONG", "extra_from_other_ink", "blue 'A PIZZ.': one p boxed three times counted as an unread line", "2.588 g5"),
]


def seed_for(plate, it):
    s = " ".join(str(it.get(k) or "") for k in ("truth", "got", "sub")).lower()
    for p, w, k, c, st, rs, why, src in SEEDS:
        if p == plate and it["where"] == w and it["kind"] == k and (c is None or c.lower() in s):
            if k == "mark:word" and c and c.lower() == "1.":
                continue
            return st, rs, why, src
    if it["kind"] == "mark:word" and re.fullmatch(r"\s*[12]\.?\s*", str(it.get("truth") or "")):
        return "PAGE", "no_reader", "player number: the lexicon refuses any digit", "2.588 g4"
    return None


def classify(row, plate, it):
    """(last stage alive, reason, one plain sentence) from what the row holds. Seeds from other lanes are applied by the caller."""
    k = row["kind"]
    if is_truth_slip(plate, it):
        return "TRUTH", "truth_slip", "Sean's bar truth is the slip here (DECISIONS / brief)"
    if row.get("hangs_on"):
        h = row["hangs_on"]
        return "DEPENDS", "lost_with_its_note", "hangs on %s %s" % (h[0], h[-1])
    own = row.get("own_boxes") or []
    rd = row.get("readers") or []
    verdict = row["verdict"]
    bt = row["bt_kind"]
    if row.get("via") == "shifted":
        return "EXPORT", "written_at_other_beat", "written at another beat of its bar (shift %s)" % row.get("shift")
    if bt == "extra" or (verdict == "wrong" and (row.get("truth") in ("none", None, ""))):
        return "WRITTEN_WRONG", "extra_from_other_ink", "written where his bar has nothing of this kind: %s" % row.get("got")
    arc_lost = k in ("tie", "slur") and (verdict == "unread" or "not tied" in str(row.get("got")) or row.get("got") in ("", None))
    if verdict == "wrong" and not arc_lost:
        if k == "dynamic":
            return "WRITTEN_WRONG", "letters_miscounted", "%s written %s" % (row["truth"], row["got"])
        if k == "note":
            return "WRITTEN_WRONG", "decided_wrong", "%s written %s (%s)" % (row["truth"], row["got"], it.get("loss"))
        return "WRITTEN_WRONG", "decided_wrong", "%s written %s" % (row["truth"], row["got"])
    # ── unread ──
    if k == "grace":
        return "PAGE", "no_reader", "grace notes: the staged exporter writes none (no reader, 2.156)"
    if k in ("tie", "slur"):
        runs = row.get("arc_runs") or []
        if runs:
            r = runs[0]
            st = r.get("status")
            if st == "written":
                if r.get("kind") and r["kind"] != k:
                    return "WRITTEN_WRONG", "decided_wrong", "the page arc from here was bound and written as a %s" % r["kind"]
                return "WRITTEN_WRONG", "decided_wrong", "a page arc from here was bound to other heads (%s -> %s)" % (r.get("start"), r.get("stop"))
            return "ADJUDICATE", "kept_value_open", "page arc traced, binding %s (%s)" % (st, r.get("why"))
        if any(b["q"] == "page_span" and b["kind"] == "abs" for b in rd):
            return "GATHER", "read_refused_at_gather", "arc ink seen (page span) but never traced"
        if own:
            return "GATHER", "read_refused_at_gather", "detector arc box only (%s); the page arc reader traced no run here" % own[0]["cls"]
        return "PAGE", "no_box_ink_there", "no arc run, no box"
    live_own = [b for b in own if not b.get("refused")]
    if own and not live_own:
        r = own[0]["refused"]
        if re.search(r"dup|claimed|whole_rest|word|absorb|copy|stacked|another|inside|group", r or ""):
            return "ADJUDICATE", "box_refused_as_other_mark", "boxed %s, refused: %s" % (own[0]["cls"], r)
        return "ADJUDICATE", "box_refused_shape", "boxed %s, refused: %s" % (own[0]["cls"], r)
    if live_own:
        b = live_own[0]
        if b.get("written"):
            w = b["written"][0]
            return "EXPORT", "written_at_other_beat", "its box is written as %s at beat %s" % (w[1], round(w[0], 3))
        exr = b.get("export_refused") or []
        if any(re.search(r"dup|group|claimed", x) for x in exr):
            return "EXPORT", "box_refused_as_other_mark", "kept, dropped at EXPORT as another mark's copy (%s)" % ",".join(exr)
        if b.get("owner") and own_staff(b["subj"]) != b["owner"] and k in ("note", "rest", "dynamic"):
            if not any(own_staff(x["subj"]) == x.get("owner") for x in live_own[1:]):
                return "ADJUDICATE", "given_to_other_staff", "boxed %s, given to %s" % (b["cls"], b["owner"])
        dur = b.get("duration")
        if k == "note" and ((dur and dur[0] != "decided") or any("undecided" in x or "narrow" in x for x in exr)):
            return "EXPORT", "kept_value_open", "kept as a note, its length left open (%s), dropped" % (",".join(exr) or (dur and dur[2]))
        why = ",".join(exr) or (row.get("bar_red_reason") or "no reason filed")
        return "EXPORT", "kept_not_written", "boxed %s and decided; not written (%s)" % (b["cls"], why)
    if k == "note" and any(re.match(r"notehead", c) for c in row.get("other_boxes") or []):
        return "GATHER", "one_box_two_marks", "no box of its own; a neighbouring head's box lies over its ink (%s)" % ",".join(row["other_boxes"][:3])
    if rd:
        r0 = rd[0]
        if r0["kind"] == "abs":
            return "GATHER", "read_refused_at_gather", "%s refused at GATHER: %s %s" % (r0["q"], r0.get("reason"), r0.get("why") or "")
        if k == "hairpin":
            return "ADJUDICATE", "kept_not_written", "hairpin read (%s), not bound or not written" % r0["q"]
        return "EXPORT", "kept_not_written", "%s read %s, not written" % (r0["q"], r0.get("value"))
    if row.get("ink_present"):
        return "PAGE", "no_box_ink_there", "ink there; no box and no reader filed it"
    return "PAGE", "no_box_ink_there", "no box; little ink in the window (the place may be off)"


def red_reasons(rep):
    out = {}
    for sect in ("unread", "red"):
        for b in ((rep.get("red_bar_reasons") or {}).get(sect) or {}).get("list") or []:
            out[(b["page"], b["system"], b["staff"], b["cell"])] = "%s:%s" % (sect, b["reason"])
    for b in (rep.get("partial_bars") or {}).get("bars") or []:
        out.setdefault((b["page"], b["system"], b["staff"], b["cell"]), "partial:%s" % b.get("why"))
    return out


def main(base, outdir):
    os.makedirs(outdir, exist_ok=True)
    rows, right = [], []
    seedcheck = []
    for plate, pages in PAGES.items():
        R = Rec(os.path.join(base, plate + ".full.json"), pages)
        W = written(os.path.join(base, plate + ".musicxml"))
        EX.clear()
        EX["W"] = W
        tr = os.path.join(base, plate + ".export_trace.json")
        if os.path.exists(tr):
            EX["refused"] = json.load(open(tr))["refused"]
        EX["red"] = red_reasons(json.load(open(os.path.join(base, plate + ".report.json"))))
        geo = Geo(R, W, set(pages))
        truth = BT.load_truth(plate)
        tv = {}
        for (pl, pg), bars in truth.items():
            for b in bars:
                p = b["place"]
                tv[(pg, p["system"], p["staff"], p["cell"])] = b
        for pg in pages:
            items = json.load(open(os.path.join(base, "score", "%s_p%d.json" % (plate, pg))))["items"]
            for it in items:
                r = trace_item(it, R, geo, W, plate)
                tb = tv.get((it["page"], it["system"], it["staff"], it["cell"]))
                r["plate"] = plate
                r["two_voices_truth"] = bool(tb and "||" in tb["events"])
                r["staff_name"] = tb["place"]["staff_name"] if tb else None
                r["truth_bar"] = tb["events"] if tb else None
                if it["verdict"] == "right":
                    right.append(r)
                    continue
                st, rs, why = classify(r, plate, it)
                r["written_wrong"] = st == "WRITTEN_WRONG"
                if st == "WRITTEN_WRONG":
                    st = "GATHER" if rs == "extra_from_other_ink" else "ADJUDICATE"
                r.update(last_stage=st, reason=rs, why=why, source="record")
                sd = seed_for(plate, it) if rs not in ("truth_slip", "lost_with_its_note") else None
                if sd:
                    seedcheck.append(dict(where=it["where"], kind=it["kind"], sub=it["sub"], seed=sd[:2], record=(st, rs), src=sd[3]))
                    r["written_wrong"] = sd[0] == "WRITTEN_WRONG" or it["verdict"] == "wrong"
                    sd = (("GATHER" if sd[1] == "extra_from_other_ink" else "ADJUDICATE") if sd[0] == "WRITTEN_WRONG" else sd[0],) + sd[1:]
                    r.update(last_stage=sd[0], reason=sd[1], why=sd[2] + " [" + sd[3] + "]", source="seed " + sd[3], record_says=[st, rs, why])
                rows.append(r)
        print(plate, "done", len(rows), len(right), flush=True)
    json.dump(dict(lost=rows, right=right, reasons=REASONS, seed_check=seedcheck), open(os.path.join(outdir, "ledger.json"), "w"), default=str)
    cols = ["plate", "page", "where", "kind", "bt_kind", "beat", "sub", "truth", "got", "verdict", "seen", "last_stage", "reason", "why", "source",
            "hangs_on", "own_boxes", "readers", "arc_runs", "other_boxes", "ink_present", "two_voices_truth", "near_barline", "bar_red_reason", "x_how"]
    with open(os.path.join(outdir, "ledger.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([short(r.get(c), 300) if isinstance(r.get(c), (list, dict)) else r.get(c) for c in cols])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
