"""ROADMAP 2.571 step 3 -- WHY NO SECOND LOOK FOUND IT. For each never-boxed mark and each rescued read mark: what every second-look
reader of heads and rests filed at its place in the saved record (read only), one line per reader.

Readers (STAGED GATHER, all ON in the records): 2.52 empty-bar whole-rest search and 2.55 low-confidence rescue (only a bar with no
head/rest box at all); 2.172 detector views; 2.179 stem-end rescue (an orphan CV stem); 2.268 dyad rescue + 2.461 chord head at its step
(a sub-cut head on a stem a boxed head shares); 2.444 chord rings; 2.99 unboxed-rest reader. The re-centre (2.39b/2.115), the wide- and
tall-box splits (2.245/2.252) and the hollow second detector (2.114, OFF) need a box on the mark and cannot propose one.

    python3 rescue_trace.py      -> SCR/2571/rescue.json
"""
import collections
import json
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
import c2571 as C  # noqa: E402

NEAR_SP = 0.6


def scale_of(P, ck):
    x0, y0, x1, y1 = P.cellbox[ck]
    p = [int(v) for v in ck.split("/")[1:]]
    L = P.lines["staff/%d/%d/%d" % tuple(p[:3])]
    span = int(round(L[-1] - L[0]))
    s = 400.0 / span
    w = int(round(x1)) - int(round(x0))
    if int(w * s) > 2048:
        s = 2048.0 / w
    return s, int(round(x0)), int(round(y0))


def canon_to_page(P, ck, xywh):
    s, x0, y0 = scale_of(P, ck)
    x, y, w, h = xywh
    return [x0 + x / s, y0 + y / s, x0 + (x + w) / s, y0 + (y + h) / s]


def gap_sp(a, b, u):
    dx = max(0.0, max(a[0], b[0]) - min(a[2], b[2]))
    dy = max(0.0, max(a[1], b[1]) - min(a[3], b[3]))
    return max(dx, dy) / u


def main():
    rows = json.load(open(C.OUT / "pop.json"))
    plates = {n: C.Plate(n) for n in ("litolff", "brahms")}
    Xboxed = {n: __import__("pickle").load(open(C.X[n], "rb"))["boxed"] for n in plates}
    probe = [r for r in rows if (r["group"] == "lost" and r["cat"] != "boxed") or (r["group"] == "read" and r.get("rescued"))]
    out = {}
    for r in probe:
        P = plates[r["plate"]]
        ck = C.cell_key(r)
        u = P.sp.get(C.staff_key(r), 16.0)
        ib = r["ink_box"]
        cellsub = ck
        glyphpre = "glyph/" + ck[5:] + "/"
        prod_hr = [b for b in P.boxes if b["subj"].startswith(glyphpre) and b["reader"] == "detector" and C.fam(b["cls"]) in ("head", "rest")]
        live_hr = [b for b in prod_hr if not P.refused(b["subj"])]
        lines = {}
        # 2.52 / 2.55: only a bar with no head or rest box
        lines["empty_bar_search+lowconf"] = ("did not look: the bar holds %d production head/rest boxes" % len(prod_hr)) if prod_hr else \
            "looked (no production head/rest box in the bar)"
        lc = [a for a in P.abst if a["subject"] == cellsub and a["decider"] == "yolo_rescue_lowconf"]
        if lc:
            lines["empty_bar_search+lowconf"] += "; lowconf filed %s" % dict(collections.Counter(a["reason"] for a in lc))
        eb = [b for b in Xboxed[r["plate"]] if b[0] == cellsub and b[1] == "empty_bar_rest_search"]
        if eb:
            lines["empty_bar_search+lowconf"] += "; whole-rest search %s at %s sp" % (eb[0][3], round(gap_sp(eb[0][2], ib, u), 1))
        # the rescue readers' own abstentions in this cell, near the mark
        near = collections.defaultdict(list)
        anyfiled = collections.Counter()
        for a in P.abst:
            if a["subject"] != cellsub or a["decider"] not in ("yolo_rescue_stem_head", "yolo_detector_view", "yolo_rescue_lowconf"):
                continue
            d = C.parse(a["detail"])
            why = str(d.get("why") or a["reason"])
            rd = "dyad/at-step" if why.startswith("dyad") else ("views" if a["decider"] == "yolo_detector_view" else
                                                                ("lowconf" if a["decider"] == "yolo_rescue_lowconf" else "stem_end"))
            anyfiled[rd] += 1
            bx = None
            if d.get("ink_trimmed"):
                bx = [float(v) for v in d["ink_trimmed"]]
            elif d.get("box_canonical"):
                bx = canon_to_page(P, ck, d["box_canonical"])
            if bx is None:
                continue
            g = gap_sp(bx, ib, u)
            if g <= NEAR_SP:
                near[rd].append(dict(why=why, score=round(float(d.get("score") or 0), 3), cls=d.get("candidate_class"),
                                     margin=d.get("margin"), gap_sp=round(g, 2), cover=round(C.cover(bx, ib, r["plate"], r["page"]), 2)))
        # rescue boxes KEPT in the cell near the mark (and their fate)
        kept = []
        for b in P.boxes:
            if not b["subj"].startswith(glyphpre) or b["reader"] == "detector":
                continue
            g = gap_sp(b["box"], ib, u)
            if g <= NEAR_SP:
                kept.append(dict(subj=b["subj"], reader=b["reader"], source=b["source"], read_as=b["detail"].get("read_as"), cls=b["cls"],
                                 conf=round(b["conf"], 3), cover=round(C.cover(b["box"], ib, r["plate"], r["page"]), 2),
                                 refused=P.refused(b["subj"])))
        # CV stems in the cell whose end comes within a space of the mark (the stem-end rescue starts from an orphan stem)
        stems = []
        for s in P.stems:
            if s["subject"] != cellsub:
                continue
            pb = canon_to_page(P, ck, s["value"])
            g = gap_sp(pb, ib, u)
            if g <= 1.0:
                stems.append(dict(gap_sp=round(g, 2), len_sp=round((pb[3] - pb[1]) / u, 2)))
        # the unboxed-rest reader: clusters it filed over the mark
        ub = []
        for b in Xboxed[r["plate"]]:
            if b[1] != "unboxed_rest_shape" or not b[0].startswith(glyphpre):
                continue
            if gap_sp(b[2], ib, u) <= 0.2:
                vs = [(v["reason"], v.get("margin"), str(v.get("value"))) for v in P.verdicts.get(b[0], ()) if v["quantity"] == "unboxed_ink_is_a_rest"]
                ub.append(dict(subj=b[0], h_sp=b[3], cover=round(C.cover(b[2], ib, r["plate"], r["page"]), 2), verdict=vs))
        out[r["id"]] = dict(prod_head_rest_in_bar=len(prod_hr), live_head_rest_in_bar=len(live_hr), searched=lines,
                            near=dict(near), filed_in_cell=dict(anyfiled), kept=kept, stems_near=stems, unboxed=ub)
    json.dump(out, open(C.OUT / "rescue.json", "w"), indent=0)
    for r in probe:
        if r["group"] != "lost":
            continue
        o = out[r["id"]]
        print("\n==", r["id"], r["where"], r["pitch"] or "rest", r["cat"])
        print("  bar boxes", o["prod_head_rest_in_bar"], "|", o["searched"]["empty_bar_search+lowconf"])
        print("  filed in cell", o["filed_in_cell"], "| stems near", o["stems_near"])
        for k, v in o["near"].items():
            print("  near", k, v[:6])
        for k in o["kept"]:
            print("  kept", k)
        for k in o["unboxed"]:
            print("  unboxed", k)


if __name__ == "__main__":
    main()
