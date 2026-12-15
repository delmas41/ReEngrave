"""ROADMAP 2.543 STEP 0 -- does a BOX-LEVEL second look reproduce 2.535's FILE-LEVEL signal? (STAGED, GATHER boxes; measurement only.)

    python3 benchmarks/second-look-2543-2026-12/step0.py WORK ITEMS.json > step0.json

WORK = 2.535's raw arm directory (read only); ITEMS = 2.535's items.json (every written thing in Sean's bars, with its BASE verdict and
its file-level fragility). Population: the written PITCH and REST items (kinds `pitch`, `rest`). For each, the BASE written host (the
note / rest at that place, `symbols.json` `rg` = its glyph subject) and three kinds of box:
  * OWN: the host glyph's own `glyph_box` (Q.GLYPH_BOX, reader detector);
  * ACC: the accidental box an `accidental_owner` verdict bound to that head (Q.ACCIDENTAL_OWNER decided, value = the head);
  * LEDGER: every detector `ledgerLine` box standing over the head's x-span between the head and its staff (the ledger-line evidence of
    a far head; the position itself is read from ledger INK, `far_head_ledger_position`, not from these boxes).
"Seen again" in the +1 arm: a production detector box in the same staff's cells (the cell edges moved) whose page box overlaps the BASE
box by IoU >= 0.5 (place, never id) -- `same` when its class is the same, `other` when not, `none` when no box overlaps.
A box that is not seen again as the same class "does not survive".
"""
from __future__ import annotations

import collections
import json
import pathlib
import sys
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

UNIT = {"litolff": 15.75, "brahms": 32.0}
IOU_MIN = 0.5


def load(path):
    from tools.omr.staged.record_io import load_record
    r = load_record(str(path))
    return r.get("record", r)


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    if x1 <= x0 or y1 <= y0:
        return 0.0
    i = (x1 - x0) * (y1 - y0)
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0


def boxes(rec):
    """{subject: dict(cls, conf, box, prod)} for every glyph box; prod = a production detector box (not a split / strip / rescue)."""
    out = {}
    for o in rec["observations"]:
        if o["quantity"] != "glyph_box":
            continue
        d = o.get("detail") or {}
        bb = d.get("bbox_page_px")
        if not bb:
            continue
        prod = (o.get("reader") == "detector" and not d.get("source") and not (d.get("box_kind") or {}).get("split_from") is not None
                and not ((d.get("tall_split") or {}).get("split_from") is not None))
        out[o["subject"]] = dict(cls=o["value"][0], conf=float(o.get("score") or 0.0), box=list(bb), prod=prod)
    return out


def staff_prefix(sub):
    p = sub.split("/")
    return "/".join(p[:4]) + "/"          # glyph/page/system/staff/


def index_by_staff(bx):
    d = collections.defaultdict(list)
    for s, b in bx.items():
        if b["prod"]:
            d[staff_prefix(s)].append(b)
    return d


def second_look(b, arm_staff):
    best, bi = None, 0.0
    for c in arm_staff:
        v = iou(b["box"], c["box"])
        if v > bi:
            best, bi = c, v
    if best is None or bi < IOU_MIN:
        return dict(seen="none", iou=round(bi, 3))
    return dict(seen="same" if best["cls"] == b["cls"] else "other", cls=best["cls"], conf=round(best["conf"], 3), iou=round(bi, 3))


def host_pitch(p):
    """symbols.json spells a pitch step + alter + octave ('E-16' = Eb6, 'F16' = F#6); bar_truth spells 'Eb6'."""
    import re
    m = re.fullmatch(r"([A-G])(-?\d)?(\d)", p or "")
    if not m:
        return p
    alt = int(m.group(2) or 0)
    return "%s%s%s" % (m.group(1), {-2: "bb", -1: "b", 0: "", 1: "#", 2: "x"}[alt], m.group(3))


def staff_extent(rec):
    """{staff key 'staff/p/s/st': (top_y, bottom_y)} from Q.STAFF_LINES if present."""
    out = {}
    for o in rec["observations"]:
        if o["quantity"] == "staff_lines":
            ys = o.get("value")
            if isinstance(ys, (list, tuple)) and ys and all(isinstance(y, (int, float)) for y in ys):
                out[o["subject"]] = (min(ys), max(ys))
    return out


def run(work, items_path):
    items = json.load(open(items_path))
    rows = [r for r in items["rows"] if r["kind"] in ("pitch", "rest")]
    res = []
    for plate in ("litolff", "brahms"):
        base, arm = load(work / ("%s.base1.gathered.record.json" % plate)), load(work / ("%s.xp1.gathered.record.json" % plate))
        sym = json.loads((work / ("%s.base1.symbols.json" % plate)).read_text())
        bb, ab = boxes(base), boxes(arm)
        arm_idx = index_by_staff(ab)
        acc_of = collections.defaultdict(list)
        for v in base["verdicts"]:
            if v["quantity"] == "accidental_owner" and v.get("outcome") == "decided" and isinstance(v.get("value"), str):
                acc_of[v["value"]].append(v["subject"])
        ext = staff_extent(base)
        ledgers = collections.defaultdict(list)
        for s, b in bb.items():
            if b["cls"].startswith("ledgerLine"):
                ledgers[staff_prefix(s)].append((s, b))
        unit = UNIT[plate]
        for r in (x for x in rows if x["plate"] == plate):
            pre = "glyph/%d/%d/%d/%d/" % (r["page"], r["system"], r["staff"], r["cell"])
            cand = []
            for h in sym["hosts"]:
                if not (h.get("rg") or "").startswith(pre) or h.get("onset") is None:
                    continue
                try:
                    if Fraction(h["onset"]) != Fraction(r["t"]).limit_denominator(64):
                        continue
                except (ValueError, ZeroDivisionError):
                    continue
                if r["kind"] == "pitch":
                    if h["kind"] == "note" and host_pitch(h.get("pitch")) == r["got"]:
                        cand.append(h)
                else:
                    if h["kind"] == "rest" or r["got"] not in ("bar", None) and h["kind"] == "note":
                        cand.append(h)
            out = dict(plate=plate, key=r["key"], kind=r["kind"], where=r["where"], truth=r["truth"], got=r["got"], wrong=r["wrong"],
                       hidden=r["hidden"], flag=r["flag"], file_xp1=r["fragile_c_xp1"], file_all=r["fragile_c"])
            if not cand:
                out["host"] = None
                res.append(out)
                continue
            h = cand[0]
            g = h["rg"]
            own = bb.get(g)
            out["host"] = g
            out["own"] = None if own is None else dict(cls=own["cls"], conf=round(own["conf"], 3), prod=own["prod"],
                                                     look=second_look(own, arm_idx[staff_prefix(g)]))
            out["acc"] = []
            for a in acc_of.get(g, ()):
                ab_ = bb.get(a)
                if ab_:
                    out["acc"].append(dict(sub=a, cls=ab_["cls"], conf=round(ab_["conf"], 3), prod=ab_["prod"], look=second_look(ab_, arm_idx[staff_prefix(a)])))
            out["ledger"] = []
            if own is not None and r["kind"] == "pitch":
                sk = "staff/" + "/".join(g.split("/")[1:4])
                top_bot = ext.get(sk)
                hx0, hy0, hx1, hy1 = own["box"]
                hy = (hy0 + hy1) / 2
                if top_bot:
                    top, bot = top_bot
                    if hy < top - 0.25 * unit or hy > bot + 0.25 * unit:
                        lo, hi = (hy - 0.6 * unit, top + 0.25 * unit) if hy < top else (bot - 0.25 * unit, hy + 0.6 * unit)
                        for s, lb in ledgers[staff_prefix(g)]:
                            cx, cy = (lb["box"][0] + lb["box"][2]) / 2, (lb["box"][1] + lb["box"][3]) / 2
                            if lb["box"][0] <= hx1 and lb["box"][2] >= hx0 and lo <= cy <= hi and lb["prod"]:
                                out["ledger"].append(dict(sub=s, conf=round(lb["conf"], 3), look=second_look(lb, arm_idx[staff_prefix(s)])))
                else:
                    out["ledger_note"] = "no staff_lines row"
            res.append(out)
    return res


def lost(x):
    """Not seen again as the same class. A box the first pass did not draw at the production floor (a rescue, a view, a split, an arc
    strip) gets no second look in the build, so it is never `lost` here either."""
    return x is not None and x.get("prod", True) and x["look"]["seen"] != "same"


def label(r, which):
    if not r.get("host") or r.get("own") is None:
        return None
    o = lost(r["own"])
    a = any(lost(x) for x in r.get("acc") or ())
    l = any(lost(x) for x in r.get("ledger") or ())
    return {"own": o, "own+acc": o or a, "own+acc+ledger": o or a or l, "acc": a, "ledger": l}[which]


def min_conf(r, which):
    cs = [r["own"]["conf"]]
    if which != "own":
        cs += [x["conf"] for x in r.get("acc") or ()]
    if which == "own+acc+ledger":
        cs += [x["conf"] for x in r.get("ledger") or ()]
    return min(cs)


def two(rows, pred):
    t = collections.Counter()
    for r in rows:
        f = pred(r)
        t[("frag" if f else "stab", "wrong" if r["wrong"] else "right")] += 1
        if f and r["hidden"]:
            t["hidden_caught"] += 1
        if f and r["wrong"] and r["flag"] == "plain":
            t["plain_wrong_caught"] += 1
        if f and not r["wrong"] and r["flag"] == "plain":
            t["plain_right_marked"] += 1
    nf = t[("frag", "wrong")] + t[("frag", "right")]
    ns = t[("stab", "wrong")] + t[("stab", "right")]
    pf = t[("frag", "wrong")] / nf if nf else None
    ps = t[("stab", "wrong")] / ns if ns else None
    return dict(n=len(rows), frag_right=t[("frag", "right")], frag_wrong=t[("frag", "wrong")], stab_right=t[("stab", "right")],
                stab_wrong=t[("stab", "wrong")], p_wrong_frag=None if pf is None else round(pf, 4),
                p_wrong_stab=None if ps is None else round(ps, 4), ratio=None if not (pf and ps) else round(pf / ps, 2),
                hidden_caught=t["hidden_caught"], plain_wrong_caught=t["plain_wrong_caught"], plain_right_marked=t["plain_right_marked"])


def tables(res):
    have = [r for r in res if r.get("host") and r.get("own")]
    out = dict(population=dict(items=len(res), with_host=len([r for r in res if r.get("host")]), with_own_box=len(have),
                               own_not_production=len([r for r in have if not r["own"]["prod"]]),
                               wrong=sum(r["wrong"] for r in res), hidden=sum(r["hidden"] for r in res),
                               wrong_in_have=sum(r["wrong"] for r in have), hidden_in_have=sum(r["hidden"] for r in have)))
    for kind in ("all", "pitch", "rest"):
        rs = [r for r in have if kind == "all" or r["kind"] == kind]
        t = {}
        t["file_xp1"] = two(rs, lambda r: r["file_xp1"])
        for w in ("own", "acc", "ledger", "own+acc", "own+acc+ledger"):
            t["box_" + w] = two(rs, lambda r, w=w: label(r, w))
        # overlap with the file-level label
        bl = [r for r in rs if label(r, "own+acc+ledger")]
        fl = [r for r in rs if r["file_xp1"]]
        t["overlap"] = dict(file=len(fl), box=len(bl), both=len([r for r in bl if r["file_xp1"]]),
                            file_wrong=len([r for r in fl if r["wrong"]]), box_wrong=len([r for r in bl if r["wrong"]]),
                            both_wrong=len([r for r in bl if r["file_xp1"] and r["wrong"]]))
        # the confidence proxy
        curve = []
        for cut in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
            curve.append(dict(cut=cut, own=two(rs, lambda r, c=cut: r["own"]["conf"] < c),
                              min_all=two(rs, lambda r, c=cut: min_conf(r, "own+acc+ledger") < c),
                              and_look=two(rs, lambda r, c=cut: min_conf(r, "own+acc+ledger") < c and label(r, "own+acc+ledger")),
                              or_look=two(rs, lambda r, c=cut: min_conf(r, "own+acc+ledger") < c or label(r, "own+acc+ledger"))))
        t["conf_curve"] = curve
        out[kind] = t
    return out


def main():
    work = pathlib.Path(sys.argv[1])
    res = run(work, sys.argv[2])
    print(json.dumps(dict(tables=tables(res), rows=res), indent=1, default=str))


if __name__ == "__main__":
    main()
