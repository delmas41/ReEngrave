"""ROADMAP 2.535 -- does a reading that changes when the crop moves tell wrong from right? (STAGED; measurement only.)

    python3 benchmarks/crop-shift-fragility-2026-12/analyze.py noise WORK litolff base1 base2
    python3 benchmarks/crop-shift-fragility-2026-12/analyze.py table WORK [--arms xp1,xm1,xp2] [--base base1] > out.json

Reads each arm's exported MusicXML (lane_report's traced `<plate>.<arm>.musicxml`), its symbols (written hosts) and its gathered
record. Two populations:
  * TRUTH ITEMS: `bar_truth.score_file` items (a kind at a place in one of Sean's answered bars, never a box id). In BASE an item is
    WRITTEN (verdict right / wrong) or UNWRITTEN (unread). A written item is STABLE when every arm gives the same (verdict, what was
    written, colour), else FRAGILE. An item unwritten (or an extra absent) in BASE and written in some arm APPEARS.
  * ALL WRITTEN HOSTS on the counted pages (every written note / rest and what hangs on it), paired BASE -> arm by place with
    lane_report's own `pair_hosts`: a host is fragile when it has no partner or its partner differs in pitch / value / colour / any
    attached kind. This is the census (how many blue marks a second look would add), it has no truth.
"""
from __future__ import annotations

import collections
import json
import pathlib
import random
import re
import sys
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.omr.staged import bar_truth as BT  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402

TRUTH_PAGES = {"litolff": [2, 3], "brahms": [1]}
UNIT = {"litolff": 15.75, "brahms": 32.0}
ARMS_DEFAULT = ["xp1", "xm1", "xp2"]


def load_record(path):
    from tools.omr.staged.record_io import load_record as LRD
    r = LRD(str(path))
    return r.get("record", r)


def obs_keys(rec):
    return collections.Counter((o["subject"], o["quantity"], o.get("reader"), json.dumps(o.get("value"), sort_keys=True, default=str))
                               for o in rec["observations"])


def verdict_keys(rec):
    return collections.Counter((v["subject"], v["quantity"], v.get("outcome"), json.dumps(v.get("value"), sort_keys=True, default=str),
                                v.get("decider"), v.get("reason")) for v in rec["verdicts"])


def items_of(work, plate, arm):
    xml = (work / ("%s.%s.musicxml" % (plate, arm))).read_text()
    r = BT.score_file(xml, plate, TRUTH_PAGES[plate])
    return {BT._key(i): i for i in r["items"]}, r


def sig(i):
    return None if i is None else (i["verdict"], i.get("got"), i.get("flag"))


def sigc(i):
    """What is written, colour left out."""
    return None if i is None else (i["verdict"], i.get("got"))


def written(i):
    return i is not None and i["verdict"] in ("right", "wrong")


# ───────────────────────── noise floor ─────────────────────────

def noise(work, plate, a, b):
    out = {}
    ra, rb = load_record(work / ("%s.%s.gathered.record.json" % (plate, a))), load_record(work / ("%s.%s.gathered.record.json" % (plate, b)))
    ka, kb = obs_keys(ra), obs_keys(rb)
    out["observations"] = [sum(ka.values()), sum(kb.values())]
    out["obs_keys_differ"] = sum(((ka - kb) + (kb - ka)).values())
    va, vb = verdict_keys(ra), verdict_keys(rb)
    out["verdicts"] = [sum(va.values()), sum(vb.values())]
    out["verdict_keys_differ"] = sum(((va - vb) + (vb - va)).values())
    xa = (work / ("%s.%s.musicxml" % (plate, a))).read_text()
    xb = (work / ("%s.%s.musicxml" % (plate, b))).read_text()
    out["musicxml_identical"] = xa == xb
    ia, _ = items_of(work, plate, a)
    ib, _ = items_of(work, plate, b)
    out["truth_items_differ"] = sum(1 for k in set(ia) | set(ib) if sig(ia.get(k)) != sig(ib.get(k)))
    sa = json.loads((work / ("%s.%s.symbols.json" % (plate, a))).read_text())
    sb = json.loads((work / ("%s.%s.symbols.json" % (plate, b))).read_text())
    d = LR.diff_arms(sa, sb, tol=0.5 * UNIT[plate])
    out["export_changes"] = len(d["changes"])
    return out


# ───────────────────────── the census of all written hosts ─────────────────────────

def host_changes(base, arm, tol):
    """{base host index: [what differs]} and [arm hosts with no BASE partner]."""
    oh, nh = base["hosts"], arm["hosts"]
    pairs, lost, gain = LR.pair_hosts(oh, nh, tol)
    diff = {i: ["lost"] for i in lost}
    for i, j in pairs:
        a, b = oh[i], nh[j]
        w = []
        if a["kind"] != b["kind"]:
            w.append("kind")
        else:
            if a["kind"] == "note" and a.get("pitch") != b.get("pitch"):
                w.append("pitch")
            if a.get("type") != b.get("type"):
                w.append("value")
            if bool(a.get("blue")) != bool(b.get("blue")):
                w.append("blue")
            for k in sorted(set(a.get("sub") or {}) | set(b.get("sub") or {})):
                if collections.Counter((a.get("sub") or {}).get(k, ())) != collections.Counter((b.get("sub") or {}).get(k, ())):
                    w.append(k)
        if w:
            diff[i] = w
    return diff, [nh[j] for j in gain]


def census(work, plate, base_arm, arms):
    base = json.loads((work / ("%s.%s.symbols.json" % (plate, base_arm))).read_text())
    tol = 0.5 * UNIT[plate]
    per_arm = {}
    frag = collections.defaultdict(set)
    gained = {}
    for a in arms:
        s = json.loads((work / ("%s.%s.symbols.json" % (plate, a))).read_text())
        d, g = host_changes(base, s, tol)
        per_arm[a] = dict(fragile_hosts=len(d), gained_hosts=len(g), by_what=dict(collections.Counter(w for v in d.values() for w in v)))
        for i, v in d.items():
            frag[i].update(v)
        gained[a] = g
    hosts = base["hosts"]
    by_page = collections.Counter(h["page"] for h in hosts)
    fr_page = collections.Counter(hosts[i]["page"] for i in frag)
    frag_c = {i for i, v in frag.items() if v - {"blue"}}
    frc_page = collections.Counter(hosts[i]["page"] for i in frag_c)
    # per kind of written thing: the host itself (note / rest) and each attached kind it carries in BASE
    kinds = collections.defaultdict(lambda: [0, 0])     # kind -> [stable, fragile]
    for i, h in enumerate(hosts):
        what = frag.get(i, set())
        kinds[h["kind"]][1 if what else 0] += 1
        for k, vals in (h.get("sub") or {}).items():
            for _v in vals:
                kinds[k][1 if (k in what or "lost" in what or "kind" in what) else 0] += 1
    return dict(hosts=len(hosts), fragile=len(frag), hosts_by_page=dict(by_page), fragile_by_page=dict(fr_page), per_arm=per_arm,
                fragile_content=len(frag_c), fragile_content_by_page=dict(frc_page),
                fragile_content_plain_in_base=sum(1 for i in frag_c if not hosts[i].get("blue")),
                by_kind={k: dict(stable=v[0], fragile=v[1]) for k, v in sorted(kinds.items())},
                blue_in_base=sum(1 for h in hosts if h.get("blue")),
                fragile_already_blue=sum(1 for i in frag if hosts[i].get("blue")))


# ───────────────────────── the truth table ─────────────────────────

def two_by_two(rows):
    t = dict(stable_right=0, stable_wrong=0, fragile_right=0, fragile_wrong=0)
    for r in rows:
        t["%s_%s" % ("fragile" if r["fragile"] else "stable", "wrong" if r["wrong"] else "right")] += 1
    nf = t["fragile_right"] + t["fragile_wrong"]
    ns = t["stable_right"] + t["stable_wrong"]
    t["p_wrong_fragile"] = round(t["fragile_wrong"] / nf, 4) if nf else None
    t["p_wrong_stable"] = round(t["stable_wrong"] / ns, 4) if ns else None
    t["ratio"] = round(t["p_wrong_fragile"] / t["p_wrong_stable"], 2) if nf and ns and t["p_wrong_stable"] else None
    return t


def truth_rows(work, plate, base_arm, arms):
    base, _ = items_of(work, plate, base_arm)
    arm_items = {a: items_of(work, plate, a)[0] for a in arms}
    rows, appears = [], []
    keys = set(base)
    for a in arms:
        keys |= set(arm_items[a])
    for k in sorted(keys, key=lambda k: tuple(str(x) for x in k)):
        b = base.get(k)
        others = {a: arm_items[a].get(k) for a in arms}
        if written(b):
            diff_arms = [a for a in arms if sig(others[a]) != sig(b)]
            diff_c = [a for a in arms if sigc(others[a]) != sigc(b)]
            rows.append(dict(plate=plate, key=list(map(str, k)), kind=k[0], page=k[1], system=k[2], staff=k[3], cell=k[4], sub=k[5],
                             t=b.get("t"), where=b.get("where"), truth=b.get("truth"), got=b.get("got"), flag=b.get("flag"),
                             wrong=b["verdict"] == "wrong", hidden=b["verdict"] == "wrong" and b.get("seen") == "hidden",
                             fragile=bool(diff_arms), fragile_xp1="xp1" in diff_arms, diff_arms=diff_arms,
                             fragile_c=bool(diff_c), fragile_c_xp1="xp1" in diff_c,
                             arm_got={a: sig(others[a]) for a in diff_arms}))
        else:
            wa = [a for a in arms if written(others[a])]
            if wa:
                appears.append(dict(plate=plate, key=list(map(str, k)), kind=k[0], where=(others[wa[0]] or {}).get("where"),
                                    base=sig(b), arms={a: sig(others[a]) for a in wa},
                                    right_in=[a for a in wa if others[a]["verdict"] == "right"],
                                    xp1=("xp1" in wa), xp1_right=("xp1" in wa and others["xp1"]["verdict"] == "right"),
                                    printed=k[0] != "extra"))
    unwritten = sum(1 for k, b in base.items() if b["verdict"] == "unread")
    return rows, appears, unwritten


def shuffle_control(rows, n=1000, seed=2535):
    rng = random.Random(seed)
    labels = [r["fragile"] for r in rows]
    wrong = [r["wrong"] for r in rows]
    nf = sum(labels)
    real = sum(1 for f, w in zip(labels, wrong) if f and w) / nf if nf else None
    dist = []
    for _ in range(n):
        rng.shuffle(labels)
        dist.append(sum(1 for f, w in zip(labels, wrong) if f and w) / nf)
    dist.sort()
    ge = sum(1 for x in dist if x >= real)
    return dict(real=round(real, 4), n=n, mean=round(sum(dist) / n, 4), p5=round(dist[int(0.05 * n)], 4), p50=round(dist[n // 2], 4),
                p95=round(dist[int(0.95 * n) - 1], 4), max=round(dist[-1], 4), share_ge_real=ge / n)


# ───────────────────────── where it enters ─────────────────────────

def cell_prefix(page, system, staff, cell):
    return "glyph/%d/%d/%d/%d/" % (page, system, staff, cell)


def boxes_in_cell(rec, pre):
    out = []
    for o in rec["observations"]:
        if o["quantity"] == "glyph_box" and o["subject"].startswith(pre):
            bb = (o.get("detail") or {}).get("bbox_page_px")
            if bb:
                out.append(dict(subject=o["subject"], cls=o["value"][0], conf=round(o.get("score") or 0, 3), box=[round(x, 1) for x in bb]))
    return out


def cell_box(rec, page, system, staff, cell):
    s = "cell/%d/%d/%d/%d" % (page, system, staff, cell)
    for o in rec["observations"]:
        if o["quantity"] == "cell_box" and o["subject"] == s:
            return o["value"]
    return None


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    if x1 <= x0 or y1 <= y0:
        return 0.0
    i = (x1 - x0) * (y1 - y0)
    return i / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i)


def match_boxes(A, B):
    cand = sorted(((iou(a["box"], b["box"]), i, j) for i, a in enumerate(A) for j, b in enumerate(B)), reverse=True)
    ui, uj, pairs = set(), set(), []
    for v, i, j in cand:
        if v < 0.5:
            break
        if i in ui or j in uj:
            continue
        ui.add(i)
        uj.add(j)
        pairs.append((i, j, v))
    return pairs, [i for i in range(len(A)) if i not in ui], [j for j in range(len(B)) if j not in uj]


def hosts_at(sym, pre, t):
    out = []
    for h in sym["hosts"]:
        if (h.get("rg") or "").startswith(pre) and h.get("onset") is not None and t is not None:
            try:
                if Fraction(h["onset"]) == Fraction(t).limit_denominator(64):
                    out.append(h)
            except (ValueError, ZeroDivisionError):
                pass
    return out


def verdicts_by_subject(rec, subjects):
    d = collections.defaultdict(list)
    for v in rec["verdicts"]:
        if v["subject"] in subjects:
            d[v["subject"]].append(v)
    return d


_IDS = re.compile(r"(obs|vrd):\d+|glyph/\d+/\d+/\d+/\d+/\d+")


def vsig(v):
    """A verdict's content; record ids (obs:N, glyph/../n) renumber between arms and are not content."""
    return (v["quantity"], v.get("outcome"), _IDS.sub("ID", json.dumps(v.get("value"), sort_keys=True, default=str)), v.get("reason"))


def where_enters(work, plate, base_arm, pick):
    recs = {}

    def rec(a):
        if a not in recs:
            recs[a] = load_record(work / ("%s.%s.gathered.record.json" % (plate, a)))
        return recs[a]
    syms = {}

    def sym(a):
        if a not in syms:
            syms[a] = json.loads((work / ("%s.%s.symbols.json" % (plate, a))).read_text())
        return syms[a]
    out = []
    unit = UNIT[plate]
    for r in pick:
        a = r["diff_arms"][0]
        pre = cell_prefix(r["page"], r["system"], r["staff"], r["cell"])
        hb, ha = hosts_at(sym(base_arm), pre, r["t"]), hosts_at(sym(a), pre, r["t"])
        hx = [h["box"] for h in hb + ha if h.get("box")]
        cb0, cb1 = cell_box(rec(base_arm), r["page"], r["system"], r["staff"], r["cell"]), cell_box(rec(a), r["page"], r["system"], r["staff"], r["cell"])
        if hx:
            wx0, wx1 = min(b[0] for b in hx) - 1.5 * unit, max(b[2] for b in hx) + 1.5 * unit
            window = "notes at the beat +-1.5 sp"
        else:
            wx0, wx1 = (cb0[0], cb0[2]) if cb0 else (-1e9, 1e9)
            window = "whole cell (no written note at the beat in either arm)"
        B = [x for x in boxes_in_cell(rec(base_arm), pre) if x["box"][2] >= wx0 and x["box"][0] <= wx1]
        A = [x for x in boxes_in_cell(rec(a), pre) if x["box"][2] >= wx0 and x["box"][0] <= wx1]
        pairs, onlyB, onlyA = match_boxes(B, A)
        cls_change = [(B[i]["cls"], A[j]["cls"]) for i, j, _ in pairs if B[i]["cls"] != A[j]["cls"]]
        dconf = max([abs(B[i]["conf"] - A[j]["conf"]) for i, j, _ in pairs] or [0])
        at_detector = bool(onlyB or onlyA or cls_change)
        # the item's OWN box: the written note / rest box (either arm), or for an arc / mark the boxes of its family in the window
        fam = {"tie": ("tie", "slur"), "slur": ("tie", "slur"), "mark:dynamic": ("dynamic",), "mark:staccato": ("artic", "augmentationDot"),
               "mark:fermata": ("fermata",), "mark:hairpin": ("gradual",), "slash": ("tremolo",)}.get(r["kind"])
        hostboxes = [h["box"] for h in hb + ha if h.get("box")]

        def own(x):
            if fam:
                return any(x["cls"].startswith(f) for f in fam)
            return any(iou(x["box"], hbx) >= 0.3 for hbx in hostboxes)
        own_change = ([B[i] for i in onlyB if own(B[i])] + [A[j] for j in onlyA if own(A[j])]
                      + [(B[i]["cls"], A[j]["cls"]) for i, j, _ in pairs if B[i]["cls"] != A[j]["cls"] and (own(B[i]) or own(A[j]))])
        if not fam and not hostboxes:
            stage = "detector, no written box to tie it to" if at_detector else "after"
        elif own_change:
            stage = "detector: own box"
        elif at_detector:
            stage = "detector: a neighbouring box only"
        else:
            stage = "after"
        # distance from the nearest crop edge (BASE cell), of the written note(s) at the beat, else of the changed boxes
        ref = [h["box"] for h in hb] or [h["box"] for h in ha] or [B[i]["box"] for i in onlyB] + [A[j]["box"] for j in onlyA]
        edge = None
        if ref and cb0:
            cx = [(b[0] + b[2]) / 2 for b in ref]
            edge = round(min(min(x - cb0[0], cb0[2] - x) for x in cx) / unit, 2)
        changed_v = []
        if stage in ("after", "detector: a neighbouring box only"):
            vb = verdicts_by_subject(rec(base_arm), {B[i]["subject"] for i, _, _ in pairs})
            va = verdicts_by_subject(rec(a), {A[j]["subject"] for _, j, _ in pairs})
            for i, j, _ in pairs:
                sb = collections.Counter(vsig(v) for v in vb.get(B[i]["subject"], []))
                sa = collections.Counter(vsig(v) for v in va.get(A[j]["subject"], []))
                for v in vb.get(B[i]["subject"], []):
                    if sb[vsig(v)] > sa[vsig(v)]:
                        twin = [w for w in va.get(A[j]["subject"], []) if w["quantity"] == v["quantity"]]
                        changed_v.append(dict(glyph=B[i]["subject"], cls=B[i]["cls"], quantity=v["quantity"], decider=v.get("decider"),
                                              base=[v.get("outcome"), v.get("value"), v.get("reason")],
                                              arm=[[w.get("outcome"), w.get("value"), w.get("reason")] for w in twin][:2]))
        out.append(dict(item=r["where"], kind=r["kind"], sub=r["sub"], truth=r["truth"], base_got=r["got"], wrong=r["wrong"], arm=a,
                        arm_got=r["arm_got"][a], window=window, cell_base=cb0, cell_arm=cb1, edge_sp=edge,
                        boxes_base=len(B), boxes_arm=len(A), only_base=[B[i] for i in onlyB], only_arm=[A[j] for j in onlyA],
                        class_change=cls_change, max_dconf_matched=round(dconf, 3),
                        enters=stage, own_change=own_change, changed_verdicts=changed_v[:6]))
    return out


def edge_distances(work, plate, base_arm, rows):
    """Distance (staff spaces) of each written truth item's note(s) from the nearest edge of its BASE cell."""
    recb = load_record(work / ("%s.%s.gathered.record.json" % (plate, base_arm)))
    cells = {o["subject"]: o["value"] for o in recb["observations"] if o["quantity"] == "cell_box"}
    sym = json.loads((work / ("%s.%s.symbols.json" % (plate, base_arm))).read_text())
    for r in rows:
        pre = cell_prefix(r["page"], r["system"], r["staff"], r["cell"])
        cb = cells.get("cell/%d/%d/%d/%d" % (r["page"], r["system"], r["staff"], r["cell"]))
        hs = hosts_at(sym, pre, r["t"])
        if cb and hs:
            cx = [(h["box"][0] + h["box"][2]) / 2 for h in hs if h.get("box")]
            r["edge_sp"] = round(min(min(x - cb[0], cb[2] - x) for x in cx) / UNIT[plate], 2) if cx else None
        else:
            r["edge_sp"] = None


def main():
    cmd = sys.argv[1]
    work = pathlib.Path(sys.argv[2])
    if cmd == "noise":
        print(json.dumps(noise(work, sys.argv[3], sys.argv[4], sys.argv[5]), indent=1))
        return
    args = sys.argv[3:]
    arms = ARMS_DEFAULT
    base = "base1"
    plates = ["litolff", "brahms"]
    if "--arms" in args:
        arms = args[args.index("--arms") + 1].split(",")
    if "--base" in args:
        base = args[args.index("--base") + 1]
    if "--plates" in args:
        plates = args[args.index("--plates") + 1].split(",")
    res = dict(arms=arms, base=base, plates={})
    all_rows, all_app = [], []
    for p in plates:
        rows, app, unw = truth_rows(work, p, base, arms)
        edge_distances(work, p, base, rows)
        res["plates"][p] = dict(census=census(work, p, base, arms), unwritten_base=unw, n_written=len(rows))
        all_rows += rows
        all_app += app
    frag = [r for r in all_rows if r["fragile_c"]]      # content changes: a colour-only flip is the bar arithmetic, not the reading
    pick = random.Random(2535).sample(frag, min(30, len(frag)))      # the seeded 30, over both plates
    res["where"] = [w for p in plates for w in where_enters(work, p, base, [r for r in pick if r["plate"] == p])]
    res["rows"] = all_rows
    res["appears"] = all_app
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
