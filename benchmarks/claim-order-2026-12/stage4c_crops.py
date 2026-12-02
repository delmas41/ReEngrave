"""ROADMAP 2.378 stage 4c -- crops of the counted header-mark cases, for the MANAGER's look (nothing goes to Sean). STAGED, reading only.

    python3 benchmarks/claim-order-2026-12/stage4c_crops.py

One staff per crop, drawn from the 600 dpi page every reader saw. LEFT strip: the staff's own header (clef and key signature in force at the start of that
system), from just left of its first clef to a little past its key signature. RIGHT strip (when the mark is not in the header): a window of about 16 staff
spaces centred on the case's x, with a thin grey divider between the strips. ONE thin red box, drawn EXACTLY on the box named in crops.json
("box_whose"): the detector's own box, or a header reader's own claim area, never a box of ours. Nothing else is drawn on the image.
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
ZOOM = 2
OUT = HERE / "stage4c"

# (id, plate, page, sys, staff, how to find the box, case x or None for header-only, why)
CASES = [
    ("brahms", 3, 1, 3, dict(glyph="glyph/3/1/3/1/17"), 1933.7, "clef_judged_bass_before_barline",
     "Sean 12-01: yes, a bass clef (printed just before the first barline). Detector box NARROWED, no clef claim holds the ink; written clef in force after it stays C4 (tenor)."),
    ("brahms", 3, 1, 12, dict(claim_owner="clef", claim_cell=2), 2550.4, "clef_judged_bass_read_written_from_bar_start",
     "Sean 12-01: yes, a bass clef. The clef reader's own claim (clef_pagewide, READ, change) IS read and written, but from the START of its bar: the three heads left of it in this bar are printed tenor and written bass."),
    ("brahms", 3, 0, 12, dict(glyph="glyph/3/0/12/9/21"), None, "clef_judged_tenor_unread",
     "Sean 11-30 (tile 9): part of a tenor clef. The box is the detector's box Sean judged; no clef claim, no clef box, no unread mark; staff written in F4 throughout."),
    ("brahms", 11, 1, 3, dict(glyph="glyph/11/1/3/5/14"), None, "clef_judged_bass_unread",
     "Sean 11-30 (tile 20): part of a bass clef. Held by nothing; not written; the staff stays in the header tenor clef."),
    ("brahms", 3, 0, 3, dict(claim_owner="clef", claim_cell=0, claim_x=1128.5), 1128.5, "clef_read_mid_bar_written_at_bar_start",
     "bass at the system start, the clef reader reads a tenor change at this x inside bar 1; the file writes C4 at the start of bar 1 (the exporter never writes a clef after a note); then 'clef?' on bars 10-11."),
    ("brahms", 5, 1, 3, dict(claim_owner="clef", claim_cell=0), None, "clef_read_mid_bar_in_bar_1_written_at_bar_start",
     "the header tenor clef is read from ink (no detector box); a bass clef is read later in the same first bar; the file writes only F4 for bar 1 (a clef change is written per bar)."),
    ("litolff", 6, 0, 3, dict(claim_owner="clef", claim_cell=0), None, "clef_before_barline_written_next_bar_ok",
     "clef reader READs a tenor clef just before the first barline of the system; the file writes F4 for bar 1 and C4 from bar 2: correct for a clef at a barline."),
    ("litolff", 10, 0, 3, dict(glyph="glyph/10/0/3/7/3"), 1659.4, "clef_before_barline_written_next_bar",
     "clef reader READs a bass clef just before a barline; the file writes the new clef from the next bar (the 2.376 'clef at a barline' case)."),
    ("litolff", 13, 0, 10, dict(glyph="glyph/13/0/10/13/2"), 2306.1, "clef_detector_narrowed_not_written",
     "detector clefCTenor box, NARROWED claim only, 0.19 of its ink the barline's; the file keeps F4."),
    ("brahms", 2, 1, 12, dict(glyph="glyph/2/1/12/4/12"), 3157.2, "clef_detector_narrowed_unread_marked",
     "detector clefF box, NARROWED claim only; the file keeps C4 and writes 'clef?' on five bars."),
    ("brahms", 11, 1, 3, dict(glyph="glyph/11/1/3/10/%s"), 5325.7, "key_change_printed_end_of_line_unread",
     "a key change printed on 10-11 of 14 staves at the end of system 2 (cluster of detector keySharp/keyFlat/keyNatural boxes); only NARROWED detector_key_run claims, none holds the ink; the written key stays the header's."),
    ("brahms", 11, 0, 2, dict(header_key_union=True), None, "key_header_written_vs_detector",
     "header key: the file writes 4 sharps; the detector found one flat box, the key object read 1 slot of 2."),
    ("litolff", 2, 0, 9, dict(header_key_union=True), None, "key_header_written_vs_own_read",
     "header key: the file writes 2 flats; the key object read 3 slots on this staff."),
    ("brahms", 2, 0, 7, dict(header_key_union=True), None, "key_header_nothing_written",
     "header key: nothing written for this staff (no part key); none_read."),
    ("brahms", 15, 0, 0, dict(glyph_cls_header="meter"), None, "meter_header_box_not_written",
     "a detector time-signature box in the header, ink held by the meter; the file writes 'meter?' and no <time>."),
    ("litolff", 2, 1, 0, dict(glyph_cls_header="meter"), None, "meter_header_box_not_written",
     "a detector time-signature box in the header, ink held by the meter; the file writes 'meter?' and no <time>."),
]


def main() -> None:
    from PIL import Image, ImageDraw
    from tools.omr.staged import cell_map as CM
    from tools.omr.staged import lane_report as LR
    import stage4_count as SC
    count = json.loads((OUT / "count.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    made, loaded = [], {}
    for n, (plate, page, s, st, how, cx, tag, why) in enumerate(CASES, 1):
        d = next(x[2] for x in SC.PAGES if x[0] == plate and x[1] == page)
        boxes = json.loads((d / ("%s.p%d.boxes.json" % (plate, page))).read_text())
        row = next(r for r in count["staves"] if (r["plate"], r["page"], r["sys"], r["staff"]) == (plate, page, s, st))
        # the cell 0 box gives the staff's rows and its left edge
        cell0 = None
        for line in open(SC.SLICES / plate / ("p%d" % page) / "observations.jsonl"):
            if '"cell_box"' in line and ('"cell/%d/%d/%d/0"' % (page, s, st)) in line:
                cell0 = json.loads(line)["value"]
                break
        # which box to draw, and whose
        box, whose = None, None
        if "glyph" in how:
            g = how["glyph"]
            if "%s" in g:
                cand = [b for b in count["past_header_boxes"] if b["plate"] == plate and b["page"] == page and b["sys"] == s and b["staff"] == st and b["kind"] == "key"
                        and abs(b["x"] - cx) < 1.0]
                g = cand[0]["glyph"]
            box, whose = boxes[g]["box"], "the detector's own box %s (%s)" % (g, boxes[g]["cls"])
        elif "claim_owner" in how:
            for line in open(SC.SLICES / plate / ("p%d" % page) / "observations.jsonl"):
                if '"claimed_area"' in line and ('"staff/%d/%d/%d"' % (page, s, st)) in line:
                    o = json.loads(line)
                    dt = o["detail"]
                    if dt.get("owner") == how["claim_owner"] and dt.get("unit") == "area" and dt.get("cell") == how["claim_cell"] and \
                            ("claim_x" not in how or abs((o["value"][0] + o["value"][2]) / 2 - how["claim_x"]) < 3) and (cx is None or abs((o["value"][0] + o["value"][2]) / 2 - cx) < 40 or how["claim_cell"] == 0):
                        if "claim_x" in how or True:
                            box, whose = o["value"], "the clef reader's own claim area (source %s, %s)" % (dt.get("source"), dt.get("standing"))
                            if "claim_x" in how or cx is None or abs((o["value"][0] + o["value"][2]) / 2 - cx) < 40:
                                break
        elif how.get("header_key_union"):
            hb = [b for b in row["boxes"] if b["kind"] == "key" and b["zone"] == "header"]
            if hb:
                box = [min(b["box"][0] for b in hb), min(b["box"][1] for b in hb), max(b["box"][2] for b in hb), max(b["box"][3] for b in hb)]
                whose = "the union of the %d detector key-accidental boxes in the header (%s)" % (len(hb), ", ".join(sorted({b["cls"] for b in hb})))
        elif how.get("glyph_cls_header"):
            hb = [b for b in row["boxes"] if b["kind"] == how["glyph_cls_header"] and b["zone"] == "header"]
            if hb:
                box, whose = hb[0]["box"], "the detector's own box %s (%s)" % (hb[0]["glyph"], hb[0]["cls"])
        if (plate, page) not in loaded:
            pdf = LR.LIB / LR.PLATES[plate]["pdf"]
            (pws, _cells), = CM.load_prepared(pdf, [page], root=CM.ROOT_DEFAULT)
            loaded = {(plate, page): pws}
        pws = loaded[(plate, page)]
        img = Image.fromarray(pws.page.rgb).convert("RGB")
        sp = (row["boxes"][0]["box"][3] - row["boxes"][0]["box"][1]) / 3.0 if row["boxes"] else 27.5
        sp = 27.5
        y0, y1 = int(cell0[1]), int(cell0[3])
        kr = [k["right"] for k in row["key_claims"] if k["cell"] == 0]
        cl = [c["x"] for c in row["clef_claims"] if c["cell"] == 0]
        hdr_r = int(max(kr + [max(cl) + 4 * sp if cl else cell0[0] + 6 * sp]) + 1.0 * sp)
        if box and box[2] > hdr_r and cx is None:
            cx = (box[0] + box[2]) / 2
        hx0 = int(cell0[0] - 20)
        strips = [(hx0, hdr_r)]
        if cx is not None and cx > hdr_r + 40:
            strips.append((int(cx - 8 * sp), int(cx + 8 * sp)))
        parts = []
        for (a, b) in strips:
            parts.append((a, b, img.crop((a, y0, b, y1)).resize(((b - a) * ZOOM, (y1 - y0) * ZOOM), Image.NEAREST)))
        W = sum(p[2].width for p in parts) + 14 * (len(parts) - 1)
        canvas = Image.new("RGB", (W, parts[0][2].height), (255, 255, 255))
        dr = ImageDraw.Draw(canvas)
        x = 0
        for (a, b, im) in parts:
            canvas.paste(im, (x, 0))
            if box and box[0] < b and box[2] > a:
                dr.rectangle([x + (box[0] - a) * ZOOM, (box[1] - y0) * ZOOM, x + (box[2] - a) * ZOOM, (box[3] - y0) * ZOOM], outline=(220, 40, 40), width=2)
            x += im.width
            if (a, b, im) != parts[-1]:
                dr.line([(x + 7, 0), (x + 7, canvas.height)], fill=(150, 150, 150), width=2)
                x += 14
        name = "%02d_%s_p%d_s%d_st%d_%s.png" % (n, plate, page, s, st, tag)
        canvas.save(OUT / name)
        made.append(dict(n=n, file=name, plate=plate, page=page, sys=s, staff=st, tag=tag, why=why, box=[round(v, 1) for v in box] if box else None, box_whose=whose,
                         strips_page_x=[[a, b] for a, b, _ in parts], y_range=[y0, y1], zoom=ZOOM, left_strip="the staff's header (clef and key signature in force at the start of this system)"))
        print(name, "|", whose)
    (OUT / "crops.json").write_text(json.dumps(made, indent=1))


if __name__ == "__main__":
    main()
