"""2.579 checks E and F, DETECTOR LEVEL ONLY (no pipeline): the bar picture cut as the pipeline cuts it (2.571 `cells.build`, copied
unchanged with `c2571.py` from origin/lane-2.571), proved by re-running production at 0.25 against the record's own boxes (`cells.verify`),
then each named weights file run on the same picture at 0.25 (CPU).

E -- Sean's Litolff pp 2-3 hollow notes (2.571 pop.json: every note of his bar truth with a written value of a half or longer, lost and
     read): is the head boxed (a notehead box the size of one mark covering at least half its ink, 2.571's rule), and is the box labelled
     hollow (noteheadHalf*/noteheadWhole*) or black.
F -- the 22 heads 2.576 found written one step off (list27.json groups B, C, D): where the box on that head sits against the head's TRUE
     step (his bar-truth pitch, the record's clef, the staff's own five lines), in steps (half a staff space); + = box above the step.
     The head's box in each weights file is the notehead box nearest production's (IoU first, else the nearest centre within 1 sp).

    PYTHONPATH=. python3 ef_probe.py OUT PROD=<pt> name=<pt> ...
"""
import collections
import json
import os
import re
import statistics as st
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c2571 as C  # noqa: E402
import cells as K  # noqa: E402

SCR = "/private/tmp/claude-501/s/939606582134/scratchpad"
GROUPS = {"B far heads": [6, 10, 11, 12, 18, 19, 20], "C stacked heads": [16, 14, 13, 17, 21, 22, 23, 25, 26],
          "D box off the head": [7, 15, 27, 8, 9, 24]}   # 2.576 sheet.py, 1-based rows of list27.json
LET = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
BASE = {"treble": ("E", 4), "bass": ("G", 2), "alto": ("F", 3), "tenor": ("D", 3)}


def dia(p):
    m = re.match(r"([A-G])([#bnx]*)(-?\d+)$", p)
    return int(m.group(3)) * 7 + LET[m.group(1)]


def hollow(n):
    return n.startswith("noteheadHalf") or n.startswith("noteheadWhole")


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1])); i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0


class SlimPlate:
    """the 20261216-night record 2.576 read (slim_lit.json): cell boxes, staff lines, production's detector boxes (for cells.verify)"""
    def __init__(self):
        r = json.load(open(SCR + "/2576/slim_lit.json"))
        o = collections.defaultdict(list)
        for x in r["observations"]:
            o[x["quantity"]].append(x)
        self.cellbox = {x["subject"]: [float(v) for v in x["value"]] for x in o["cell_box"]}
        self.lines = {x["subject"]: [float(v) for v in x["value"]] for x in o["staff_lines"]}
        self.sp = {x["subject"]: float(x["value"]) for x in o["staff_spacing"]}
        self.boxes = []
        for x in o["glyph_box"]:
            d = x.get("detail") or {}
            self.boxes.append(dict(subj=x["subject"], reader=x["reader"], cls=x["value"][0], conf=float(x.get("score") or 0),
                                   canon=list(x["value"][1:5]), source=d.get("source"), detail=d))


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    WT = dict(a.split("=", 1) for a in sys.argv[2:])
    assert list(WT)[0] == "PROD"
    from tools.omr.yolo_detector import YoloDetector
    dets = {k: YoloDetector(w, device="cpu") for k, w in WT.items()}

    def heads(c, k, floor=0.25):
        return [(K.to_page(c, (d.x_canonical, d.y_canonical, d.width_canonical, d.height_canonical)), d.smufl_name, float(d.confidence))
                for d in dets[k].detect(c, conf_threshold=floor) if d.smufl_name.startswith("notehead")]

    res = {"E": {}, "F": {}}
    # ---------------- E
    P = C.Plate("litolff")
    pop = [r for r in json.load(open(C.OUT / "pop.json")) if r["plate"] == "litolff" and r["kind"] == "note" and r["page"] in (2, 3)
           and (r.get("value_q") or 0) >= 2]
    by = collections.defaultdict(list)
    moved = 0
    for r in pop:
        # the cell whose box holds the mark's ink centre on its own staff (pop.json's cell index is the bar truth's and can differ
        # from the record's cell index by one: found on R-lit-p2-0-0-7-0-F5, whose ink sits in record cell 6)
        cx, cy = (r["ink_box"][0] + r["ink_box"][2]) / 2, (r["ink_box"][1] + r["ink_box"][3]) / 2
        pre = "cell/%d/%d/%d/" % (r["page"], r["system"], r["staff"])
        hit = [k for k, b in P.cellbox.items() if k.startswith(pre) and b[0] <= cx <= b[2] and b[1] <= cy <= b[3]]
        ck = hit[0] if hit else C.cell_key(r)
        moved += int(ck != C.cell_key(r))
        by[ck].append(r)
    ver = collections.Counter(); per = []
    for ck, rs in sorted(by.items()):
        if ck not in P.cellbox:
            for r in rs: per.append(dict(id=r["id"], where=r["where"], pitch=r["pitch"], group=r["group"], note="no cell"))
            continue
        c = K.build("litolff", P, ck)
        H = {k: heads(c, k) for k in WT}
        v = K.verify(P, c, ck, [d for d in dets["PROD"].detect(c, conf_threshold=0.25)])
        ver["cells"] += 1; ver["cells_all_matched"] += int(v["matched"] == v["n_record"])
        u = P.sp["staff/%d/%d/%d" % tuple(int(x) for x in ck.split("/")[1:4])]
        for r in rs:
            row = dict(id=r["id"], where=r["where"], pitch=r["pitch"], value_q=r["value_q"], group=r["group"], chord=r.get("chord"))
            for k in WT:
                on = []
                for pb, nm, cf in H[k]:
                    if (pb[2] - pb[0]) / u > 2.0 or (pb[3] - pb[1]) / u > 3.5:
                        continue
                    if pb[2] < r["ink_box"][0] or pb[0] > r["ink_box"][2] or pb[3] < r["ink_box"][1] or pb[1] > r["ink_box"][3]:
                        continue
                    if C.cover(pb, r["ink_box"], "litolff", r["page"]) >= 0.5:
                        on.append((cf, nm))
                if on:
                    cf, nm = max(on)
                    row[k] = "hollow" if hollow(nm) else "black"
                    row[k + "_cls"] = nm; row[k + "_conf"] = round(cf, 3)
                else:
                    row[k] = "none"
            per.append(row)
    E = {}
    for k in WT:
        cnt = collections.Counter(r.get(k, "no cell") for r in per)
        E[k] = dict(cnt)
        if k != "PROD":
            E[k + " vs PROD"] = dict(collections.Counter("%s->%s" % (r.get("PROD"), r.get(k)) for r in per if r.get("PROD") != r.get(k)))
    ver["marks_whose_cell_index_differs"] = moved
    res["E"] = dict(n=len(per), cells=dict(ver), counts=E, rows=per)
    # ---------------- F
    rows = json.load(open(HERE + "/list27.json"))
    SP = SlimPlate()
    F = []
    for g, idx in GROUPS.items():
        for i in idx:
            o = rows[i - 1]
            p, s, sf, cl = (int(v) for v in o["glyph"].split("/")[1:5])
            ck = "cell/%d/%d/%d/%d" % (p, s, sf, cl)
            c = K.build("litolff", SP, ck)
            L = SP.lines["staff/%d/%d/%d" % (p, s, sf)]
            spc = (L[4] - L[0]) / 4.0
            b = BASE[o["clef"]]
            pos = dia(o["truth"]) - (b[1] * 7 + LET[b[0]])
            y_true = L[4] - pos * spc / 2
            pb0 = [float(v) for v in o["page_box"]]
            row = dict(n=i, group=g, page=p, where=o["where"], truth=o["truth"], written=o["got"], cls_record=o["cls"],
                       record_box_steps=round((y_true - (pb0[1] + pb0[3]) / 2) / (spc / 2), 2),
                       verify=K.verify(SP, c, ck, [d for d in dets["PROD"].detect(c, conf_threshold=0.25)]))
            for k in WT:
                # floor 0.10: 5 of the 22 heads were boxed in the record by a rescue reader below 0.25 (0.115-0.209); the box nearest the
                # record's is taken whatever its score, and its score is reported
                H = heads(c, k, 0.10)
                best = max(((iou(pb, pb0), pb, nm, cf) for pb, nm, cf in H), default=None, key=lambda t: t[0])
                how = "iou"
                if best is None or best[0] < 0.3:
                    cx0, cy0 = (pb0[0] + pb0[2]) / 2, (pb0[1] + pb0[3]) / 2
                    near = [(abs((pb[0] + pb[2]) / 2 - cx0) + abs((pb[1] + pb[3]) / 2 - cy0), pb, nm, cf) for pb, nm, cf in H
                            if abs((pb[0] + pb[2]) / 2 - cx0) <= spc and abs((pb[1] + pb[3]) / 2 - cy0) <= spc]
                    best = min(near, key=lambda t: t[0]) if near else None; how = "near"
                if best is None:
                    row[k] = None; continue
                _, pb, nm, cf = best
                yc = (pb[1] + pb[3]) / 2
                row[k] = dict(steps=round((y_true - yc) / (spc / 2), 2), cls=nm, conf=round(cf, 3), how=how,
                              iou_record=round(iou(pb, pb0), 2), top_steps=round((y_true - spc / 2 - pb[1]) / (spc / 2), 2),
                              bot_steps=round((y_true + spc / 2 - pb[3]) / (spc / 2), 2))
            F.append(row)
    res["F"] = F
    json.dump(res, open(out + "/ef.json", "w"), indent=1)
    # ---------------- summary
    Lr = ["E: Sean's Litolff pp 2-3 hollow notes (half or longer), n=%d; cells cut %d, production's record boxes all reproduced on %d; marks placed by ink in another cell than pop.json's index: %d" % (
        len(per), ver["cells"], ver["cells_all_matched"], ver["marks_whose_cell_index_differs"])]
    for k in WT:
        Lr.append("  %-14s %s" % (k, json.dumps(E[k], sort_keys=True)))
        if k != "PROD":
            Lr.append("  %-14s changes vs PROD: %s" % (k, json.dumps(E[k + " vs PROD"], sort_keys=True)))
    Lr.append("   (F boxes taken at a 0.10 floor; the score is printed after the class)")
    Lr.append("F: the 22 one-step-off heads (2.576 groups B, C, D): box centre against the TRUE step, in steps (+ = above); record box = the night's")
    Lr.append("  %-3s %-20s %-22s %-5s %-5s %7s " % ("n", "group", "where", "truth", "wrote", "record") + " ".join("%22s" % k for k in WT))
    for r in F:
        Lr.append("  %-3d %-20s %-22s %-5s %-5s %+7.2f " % (r["n"], r["group"], r["where"], r["truth"], r["written"], r["record_box_steps"])
                  + " ".join("%22s" % ("none" if r[k] is None else "%+.2f %s %.2f" % (r[k]["steps"], r[k]["cls"].replace("notehead", "")[:10], r[k]["conf"]))
                             for k in WT))
    for k in WT:
        for g in list(GROUPS) + ["all"]:
            v = [r[k]["steps"] for r in F if r[k] is not None and (g == "all" or r["group"] == g)]
            on = sum(1 for x in v if abs(x) < 0.5)
            Lr.append("  %-14s %-20s boxed %2d | median %+.2f steps | |offset| < 0.5 step (box centre on its true step): %d | mean |offset| %.2f" % (
                k, g, len(v), st.median(v) if v else float("nan"), on, (sum(abs(x) for x in v) / len(v)) if v else float("nan")))
    open(out + "/ef.txt", "w").write("\n".join(Lr) + "\n")
    print("\n".join(Lr))


main()
