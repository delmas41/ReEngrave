"""ROADMAP 2.575 TRACE -> OUT/far_table.json (one row per note of Sean's beyond its staff, his three pages). Read-only; see table docstring in README of the report."""
import sys
from common import *
from match import hosts_of, pitch_norm
from render import page_gray
from rungs import *
from table import record_index, boxed_rungs, far_info, BT_FILE

NOTE_CLASSES = ("notehead", "rest")


def local_y_expect(mask, lines, sp, cx, pos):
    """the row his pitch names at column cx, against the staff's OWN lines there (top edge for a head above, bottom edge for one below)."""
    if pos < 0:
        ey = edge_line_y(mask, lines, cx, sp, -1)
        return ey + pos * sp / 2.0, ey, -1
    ey = edge_line_y(mask, lines, cx, sp, +1)
    return ey + (pos - 8) * sp / 2.0, ey, +1


def interp_x(anchors, t):
    if not anchors:
        return None
    ts = sorted(anchors)
    if t in anchors:
        return anchors[t]
    lo = [a for a in ts if a < t]
    hi = [a for a in ts if a > t]
    if lo and hi:
        a, b = lo[-1], hi[0]
        return anchors[a] + (anchors[b] - anchors[a]) * (t - a) / (b - a)
    return None


def main():
    out = []
    for plate in PLATES:
        rec = load_record(plate)
        idx = record_index(rec)
        cl = clefs(rec)
        H = hosts_of(plate)
        bt = json.load(open(OUT / BT_FILE[plate]))
        items = {(i["page"], i["system"], i["staff"], i["cell"], i["sub"]): i for i in bt["items"] if i["kind"] == "pitch"}
        tn = truth_notes(plate)
        cells = collections.defaultdict(list)
        for n in tn:
            n["clef"] = cl["staff/%d/%d/%d" % (n["page"], n["system"], n["staff"])]
            n["pos"] = pos_of(pitch_norm(n["pitch"]), n["clef"])
            n["ledgers"] = ledgers_for(n["pos"])
            cells[(n["page"], n["system"], n["staff"], n["cell"])].append(n)
        masks = {}
        for k, ns in cells.items():
            page, system, staff, cell = k
            skey = "staff/%d/%d/%d" % (page, system, staff)
            lines, sp = idx["lines"][skey], idx["sp"][skey]
            if page not in masks:
                masks[page] = ink_mask(page_gray(plate, page))
            mask = masks[page]
            hosts = H.get(k, [])
            used = set()
            # 1. heads for the written (right or wrong) items: the written pitch, standing where HIS pitch puts it on the page
            for n in sorted(ns, key=lambda n: (n["ledgers"] == 0, n["t"])):
                n["bt"] = None
                it = items.get((page, system, staff, cell, "beat %g %s" % (n["t"], n["pitch"])))
                if it:
                    n["bt"] = dict(verdict=it["verdict"], flag=it["flag"], got=it.get("got"), loss=it.get("loss"), bar_marked=it.get("bar_marked"),
                                   bar_marks=it.get("bar_marks"), seen=it.get("seen"))
                n["host"] = None
                if not it or it["verdict"] not in ("right", "wrong") or not it.get("got") or it["got"] == "a rest":
                    continue
                best = None
                for h in hosts:
                    if h["rg"] in used or pitch_norm(h["pitch"]) != pitch_norm(it["got"]):
                        continue
                    cx = (h["box"][0] + h["box"][2]) / 2
                    cy = (h["box"][1] + h["box"][3]) / 2
                    ye, _, _ = local_y_expect(mask, lines, sp, cx, n["pos"])
                    d = abs(cy - ye) / sp
                    if best is None or d < best[0]:
                        best = (d, h)
                if best is not None and best[0] < 0.8:
                    n["host"] = best[1]
                    n["host_dy_sp"] = round(best[0], 2)
                    used.add(best[1]["rg"])
                elif best is not None:
                    # the head is not where the staff's clef puts his pitch: a clef change inside the staff? Try the other three clefs.
                    h = best[1]
                    cx = (h["box"][0] + h["box"][2]) / 2
                    cy = (h["box"][1] + h["box"][3]) / 2
                    alt = []
                    for c2 in TOP_LINE:
                        if c2 == n["clef"]:
                            continue
                        p2 = pos_of(pitch_norm(n["pitch"]), c2)
                        ye2, _, _ = local_y_expect(mask, lines, sp, cx, p2)
                        alt.append((abs(cy - ye2) / sp, c2, p2))
                    alt.sort()
                    if alt and alt[0][0] < 0.5:
                        n["host"] = h
                        n["host_dy_sp"] = round(alt[0][0], 2)
                        n["clef_override"] = alt[0][1]
                        n["clef_was"] = n["clef"]
                        n["clef"], n["pos"] = alt[0][1], alt[0][2]
                        n["ledgers"] = ledgers_for(n["pos"])
                        used.add(h["rg"])
                    else:
                        n["host_rejected"] = dict(rg=h["rg"], dy_sp=round(best[0], 2), best_other_clef=(alt[0][1], round(alt[0][0], 2)) if alt else None)
            anchors = collections.defaultdict(dict)
            for n in ns:
                if n["host"] is not None:
                    anchors[n["voice"]][round(n["t"], 3)] = (n["host"]["box"][0] + n["host"]["box"][2]) / 2
            allanch = {}
            for n in ns:
                if n["host"] is not None:
                    allanch[round(n["t"], 3)] = (n["host"]["box"][0] + n["host"]["box"][2]) / 2
            for n in ns:
                if n["ledgers"] <= 0:
                    continue
                row = dict(plate=plate, page=page, system=system, staff=staff, cell=cell, bar=n["bar"], staff_name=n["staff_name"], t=n["t"], pitch=n["pitch"],
                           clef=n["clef"], pos=n["pos"], ledgers=n["ledgers"], bt=n["bt"], host_rejected=n.get("host_rejected"), clef_override=n.get("clef_override"))
                h = n["host"]
                if h is not None:
                    x0, y0, x1, y1 = h["box"]
                    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                    row.update(written=dict(rg=h["rg"], pitch=h["pitch"], pitch_n=pitch_norm(h["pitch"]), blue=h["blue"], type=h["type"]), box=[round(v, 1) for v in h["box"]],
                               where="host")
                    subj = h["rg"]
                else:
                    t = round(n["t"], 3)
                    x = allanch.get(t) or interp_x(allanch, t)
                    row["where"] = "none"
                    row["written"] = None
                    if x is None:
                        row.update(x=None)
                        out.append(row)
                        continue
                    ye, _, _ = local_y_expect(mask, lines, sp, x, n["pos"])
                    cx, cy = x, ye
                    row.update(x_est=round(x, 1), y_est=round(ye, 1), where="estimated")
                    # record boxes of a head or a rest near the place
                    near = []
                    for s, bb in idx["box"].items():
                        p = s.split("/")
                        if p[0] != "glyph" or (int(p[1]), int(p[2]), int(p[3]), int(p[4])) != k:
                            continue
                        c = idx["cls"][s]
                        if not c.startswith(NOTE_CLASSES):
                            continue
                        bcx, bcy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
                        if abs(bcx - x) < 1.3 * sp and abs(bcy - ye) < 1.1 * sp:
                            near.append(dict(subj=s, cls=c, box=[round(v, 1) for v in bb], dx_sp=round((bcx - x) / sp, 2), dy_sp=round((bcy - ye) / sp, 2),
                                             notnote=idx["notnote"].get(s) and idx["notnote"][s].get("reason")))
                    row["boxes_near"] = near
                    subj = near[0]["subj"] if near else None
                    h = None
                side = -1 if n["pos"] < 0 else 1
                hw = (h['box'][2] - h['box'][0]) if h is not None else 1.3 * sp
                res = count_rungs(mask, lines, sp, cx, cy, side, hw)
                row["printed"] = res["count"]
                row["printed_rows"] = res["rows"]
                row["edge_y"] = res["edge_y"]
                row["cx"], row["cy"] = round(cx, 1), round(cy, 1)
                row["sp"] = sp
                bx = boxed_rungs(idx, page, system, staff, cx, res["edge_y"], cy, sp, side, hw)
                row["boxed"] = len(bx)
                row["boxed_list"] = bx
                row["subj"] = subj
                if subj:
                    row["rec"] = far_info(idx, subj)
                out.append(row)
    json.dump(out, open(OUT / "far_table.json", "w"), indent=0)
    print(len(out), "far notes")


if __name__ == "__main__":
    main()
