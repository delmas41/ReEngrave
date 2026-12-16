"""ROADMAP 2.575 TRACE. One row per note of Sean's that stands beyond its staff, on his three pages (Litolff pp 2-3, Brahms p1):
his pitch and the ledger lines it needs; what the written file holds (bar_truth's verdict, plain/blue); the written head (rg, box) where one is
found; the ledger lines PRINTED at the head's own x (counted on the page raster); the detector's `ledgerLine` boxes there; and what the record says
(geometry position, far-head reader reading or abstention reason, notehead_position verdict).
    python3 table.py  -> OUT/far_table.json
"""
import sys
from common import *
from match import hosts_of, pitch_norm
from render import page_gray
from rungs import *

BT_FILE = {"litolff": "bt_litolff_on.json", "brahms": "bt_brahms_on.json"}


def record_index(rec):
    r = rec["record"]
    idx = dict(lines={}, sp={}, box={}, cls={}, geo={}, far_obs={}, far_abs={}, npos={}, notnote={}, ledger_boxes=collections.defaultdict(list),
               ledger_ink={}, owner_led=collections.defaultdict(list), rung_ink=collections.defaultdict(list), cellbox={})
    for o in r["observations"]:
        q, s = o["quantity"], o["subject"]
        if q == "staff_lines":
            idx["lines"][s] = o["value"]
        elif q == "staff_spacing":
            idx["sp"][s] = o["value"]
        elif q == "glyph_box":
            bb = (o.get("detail") or {}).get("bbox_page_px")
            idx["cls"][s] = o["value"][0]
            idx["box"][s] = bb
            if o["value"][0] == "ledgerLine":
                p = s.split("/")
                idx["ledger_boxes"][(int(p[1]), int(p[2]), int(p[3]))].append((s, bb))
        elif q == "notehead_staff_position":
            idx["geo"][s] = (o["value"], (o.get("detail") or {}).get("rounded"))
        elif q == "far_head_ledger_position":
            idx["far_obs"][s] = o
        elif q == "ledger_ink_under":
            idx["ledger_ink"][s] = o
        elif q == "far_head_owner_ledger":
            idx["owner_led"][s].append(o)
        elif q == "ledger_rung_ink":
            idx["rung_ink"][s].append(o)
        elif q == "cell_box":
            idx["cellbox"][s] = o["value"]
    for a in r["abstentions"]:
        if a["quantity"] == "far_head_ledger_position":
            idx["far_abs"][a["subject"]] = a
    for v in r["verdicts"]:
        if v["quantity"] == "notehead_position":
            idx["npos"][v["subject"]] = v
        elif v["quantity"] == "notehead_is_not_a_notehead":
            idx["notnote"][v["subject"]] = v
    return idx


def boxed_rungs(idx, page, system, staff, cx, ey, cy, sp, side, hw):
    """detector ledgerLine boxes that lie across the head's column (box x-range holds cx, within 1.2 sp slack) between the staff edge and the head."""
    found = []
    for s, bb in idx["ledger_boxes"].get((page, system, staff), []):
        x0, y0, x1, y1 = bb
        if not (x0 - 0.3 * sp <= cx <= x1 + 0.3 * sp):
            continue
        yc = (y0 + y1) / 2
        lo, hi = (cy - 0.25 * sp, ey) if side < 0 else (ey, cy + 0.25 * sp)
        if lo - 0.35 * sp <= yc <= hi + 0.35 * sp:
            found.append((s, [round(v, 1) for v in bb]))
    return found


def far_info(idx, subj):
    o = idx["far_obs"].get(subj)
    a = idx["far_abs"].get(subj)
    v = idx["npos"].get(subj)
    d = {}
    if o is not None:
        d["reader"] = "read"
        d["reader_pos"] = o["value"]
        d["reader_why"] = (o.get("detail") or {}).get("ledger_reason")
    elif a is not None:
        d["reader"] = "abstained"
        d["reader_why"] = (a.get("detail") or {}).get("ledger_reason")
    else:
        d["reader"] = "no_row"
    d["verdict"] = None if v is None else (v["outcome"], v.get("value"), v.get("reason"))
    d["geo"] = idx["geo"].get(subj)
    nn = idx["notnote"].get(subj)
    d["not_a_note"] = None if nn is None else (nn.get("outcome"), nn.get("value"), nn.get("reason"))
    return d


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
            # anchors: t -> x from right-pitch items' hosts
            used = set()
            anchors = {}
            rows = []
            for n in ns:
                sub = "beat %g %s" % (n["t"], n["pitch"])
                it = items.get((page, system, staff, cell, sub))
                rows.append((n, it))
            for n, it in rows:
                if it and it["verdict"] in ("right", "wrong") and it.get("got"):
                    cand = [h for h in hosts if pitch_norm(h["pitch"]) == pitch_norm(it["got"]) and h["rg"] not in used]
                    # the head must stand where his pitch puts it (within 1.2 sp of the row his pitch names, measured against the staff's lines)
                    ey_loc = lines[0]
                    ycand = []
                    for h in cand:
                        cy = (h["box"][1] + h["box"][3]) / 2
                        ycand.append((abs(cy - (lines[0] + n["pos"] * sp / 2.0 + 0.45 * sp)), h))
                    if ycand:
                        ycand.sort(key=lambda z: z[0])
                        n["_cand"] = [(round(d / sp, 2), h["rg"]) for d, h in ycand[:3]]
            for n, it in rows:
                n["bt"] = None if it is None else dict(verdict=it["verdict"], flag=it["flag"], got=it.get("got"), loss=it.get("loss"),
                                                       bar_marked=it.get("bar_marked"), bar_marks=it.get("bar_marks"))
            out.append(dict(plate=plate, cell=k, notes=[n for n in ns], lines=lines, sp=sp))
    json.dump(out, open(OUT / "far_cells_stage1.json", "w"))
    print("cells", len(out))


if __name__ == "__main__":
    main()
