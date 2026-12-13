"""ROADMAP 2.454 -- tile sheets of the notes the detector NEVER BOXED on Litolff p2/p3 (Sean 2026-12-12: "It seems like there
are a good amount of notes not being boxed. Can you show me tiles of those?"). A LOOK for Sean, not a question.

Each tile: ONE staff, the clef and key at the start of its line, then the bar, cut from the print (600 dpi gray render of the
plate). EVERY notehead box the detector drew in that stretch (reader `detector` in the 20261210-night record; any staff) is a
thin orange rectangle whose inner edge lies exactly on the detector's box; on the accidental tiles the detector's accidental
boxes are drawn too. Nothing is drawn on the missed note. The cases are 2.454's census (chord members with no box at all; three
accidental signs with no box), named in a musician's words; `2444` marks the ones the 2.444 chord-ring reader now finds.

    PYTHONPATH=. python3 benchmarks/litolff-pitch-by-cause-2026-12/never_boxed.py --records DIR --out DIR
"""
import argparse
import json
import pathlib

import fitz
from PIL import Image, ImageDraw, ImageFont

from tools.omr.staged import lane_report as LR

S = 2.5            # final scale over the 600 dpi print
LINE = 6           # box line width at final size, drawn OUTSIDE the box
ORANGE = (255, 140, 0)

# (sheet, page, system, staff, cells, bar label, instrument, the missed note in words, kind, 2.444 status, extra note)
# kind: "head" = no detector box anywhere on the note (any staff's cell, checked by the box's own extent at the note's
# place); "lost" = the detector DID box it (the box is drawn), and a later step lost it -- shown for contrast;
# "accidental" = the sign before the note has no detector box (heads and accidentals drawn).
CASES = [
    (1, 2, 0, 2, [2], "19", "Clarinets", "upper A of the F-A third, black quarter", "head", "", ""),
    (1, 2, 0, 4, [15], "32", "Horns", "upper E of each E-E octave (three eighths), black heads", "head", "", ""),
    (1, 2, 1, 3, [6], "40", "Bassoons", "lower C of the C-A-flat sixth, black quarter", "head", "", ""),
    (1, 2, 1, 0, [11], "45", "Flutes", "lower C of the C-E-flat third, hollow half, on ledger lines", "head", "2444 written", ""),
    (1, 2, 1, 0, [14], "48", "Flutes", "lower D of the D-F third, hollow half, on ledger lines", "head", "", ""),
    (1, 3, 0, 5, [3], "52", "Trumpets", "upper C of the C-C octave, hollow half", "head", "", ""),
    (2, 2, 1, 1, [2], "36", "Oboes", "lower E-flat of the E-flat/G third, hollow half", "head", "2444 written", ""),
    (2, 2, 1, 1, [11], "45", "Oboes", "lower E-flat of the E-flat/G third, hollow half", "head", "", ""),
    (2, 2, 1, 2, [13], "47", "Clarinets", "upper A of the F-A third, hollow half", "head", "", ""),
    (2, 3, 1, 2, [3], "68", "Bassoons", "lower F of the F-A-flat third, hollow half", "head", "2444 written", ""),
    (2, 3, 0, 2, [1], "50", "Clarinets", "lower E of the E-G third, hollow half", "head", "",
     "the G above is boxed (and read one step high, as A)"),
    (2, 3, 0, 2, [6], "55", "Clarinets", "lower A-flat of the A-flat/F sixth, hollow half", "head", "", ""),
    (3, 2, 1, 9, [12, 13], "46-47", "Viola", "upper E-flat of the C/E-flat third, hollow half with tremolo slash (both bars)",
     "head", "", ""),
    (3, 3, 0, 9, [0], "49", "Viola", "upper F of the D-F third, hollow half with tremolo slash", "head", "2444 found, then refused", ""),
    (3, 3, 0, 9, [6], "55", "Viola", "upper G-flat of the E-flat/G-flat third, hollow half with tremolo slash", "head", "", ""),
    (3, 3, 0, 4, [1], "50", "Horns", "lower D of the D-E second (left of the stem), hollow half", "head", "", ""),
    (3, 2, 0, 8, [4], "21", "Violin II", "the natural before the top B of the G/D/B chord", "accidental", "", ""),
    (3, 2, 0, 10, [1], "18", "Cello & Bass", "the natural for the low B (lower voice, eighths)", "accidental", "",
     "no accidental box beside the low B; the tall box is the upper B's natural"),
    (4, 2, 0, 7, [3], "20", "Violin I", "top C of the A-flat / F-sharp / C chord, black quarter", "lost", "",
     "one tall box over the C, read as G and refused as a duplicate"),
    (4, 2, 1, 1, [7], "41", "Oboes", "lower G of the G-B-flat third, black quarter", "lost", "",
     "boxed in the flute staff's bar, then refused as the nearer staff's"),
    (4, 2, 1, 1, [14], "48", "Oboes", "lower F of the F-G second, hollow half", "lost", "2444 found, then refused",
     "boxed, read one step high (as G)"),
    (4, 2, 1, 4, [14], "48", "Horns", "lower D of the D-E second, hollow half", "lost", "",
     "boxed as a BLACK head at D, then not written"),
    (4, 3, 0, 9, [3], "52", "Viola", "upper G-flat of the E-flat/G-flat third on the second eighth", "lost", "",
     "boxed at G, then not written; the flat before it has no box"),
    (4, 3, 0, 8, [0], "49", "Violin II", "the natural before the first B", "accidental", "", ""),
]


def load(records: pathlib.Path, page: int):
    rec = json.loads((records / ("litolff-p%d.record.json" % page)).read_text())
    lines, extent, cells, boxes, rescue = {}, {}, {}, [], []
    for o in rec["observations"]:
        q, s = o["quantity"], o["subject"]
        if q == "staff_lines":
            lines[s] = o["value"]
        elif q == "staff_extent":
            extent[s] = o["value"]
        elif q == "cell_box":
            cells[s] = o["value"]
        elif q == "glyph_box" and o.get("reader") == "detector" and s.startswith("glyph/%d/" % page):
            b = (o.get("detail") or {}).get("bbox_page_px")
            if b:
                boxes.append((s, o["value"][0], b))
        elif q == "glyph_box" and s.startswith("glyph/%d/" % page) and str(o["value"][0]).startswith("notehead"):
            b = (o.get("detail") or {}).get("bbox_page_px")
            if b:
                rescue.append((s, o.get("reader"), b))
    return lines, extent, cells, boxes, rescue


def crop(img, x0, y0, x1, y1, boxes, kinds):
    part = img.crop((int(x0), int(y0), int(x1), int(y1))).convert("RGB")
    part = part.resize((int(part.width * S), int(part.height * S)), Image.LANCZOS)
    d = ImageDraw.Draw(part)
    drawn = []
    for g, cls, b in boxes:
        if not cls.startswith(kinds):
            continue
        if b[2] < x0 or b[0] > x1 or b[3] < y0 or b[1] > y1:
            continue
        bx0, by0 = round((b[0] - x0) * S), round((b[1] - y0) * S)
        bx1, by1 = round((b[2] - x0) * S), round((b[3] - y0) * S)
        # PIL draws `width` inward from the bounds, so the inner edge lands exactly on the box
        d.rectangle((bx0 - LINE, by0 - LINE, bx1 + LINE, by1 + LINE), outline=ORANGE, width=LINE)
        drawn.append(g)
    return part, drawn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True, help="dir holding litolff-p2/p3.record.json (the 20261210-night records)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    records, out = pathlib.Path(a.records), pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    pdf = fitz.open(str(LR.LIB / LR.PLATES["litolff"]["pdf"]))
    imgs, data = {}, {}
    for p in (2, 3):
        pix = pdf[p].get_pixmap(dpi=600, colorspace=fitz.csGRAY)
        imgs[p] = Image.frombytes("L", (pix.width, pix.height), pix.samples)
        data[p] = load(records, p)
    f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26)
    fb = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26, index=1)
    tiles, key = {}, []
    for i, (sh, p, si, st, cl, bar, inst, words, kind, r2444, extra) in enumerate(CASES):
        lines, extent, cells, boxes, rescue = data[p]
        sk = "staff/%d/%d/%d" % (p, si, st)
        ln = lines[sk]
        sp = (ln[-1] - ln[0]) / 4.0
        above = 5.5 if inst == "Flutes" else 3.2
        half = (ln[-1] - ln[0]) / 2.0

        def ys(cell_key):
            cb = cells[cell_key]
            mid = (cb[1] + cb[3]) / 2.0          # the staff's middle line AT THIS BAR (a scanned staff tilts)
            top, bot = mid - half - above * sp, mid + half + 3.2 * sp
            # reach every head box of this staff's bar (far heads, slashes) with half a space to spare, at most 6 spaces out
            own = [b for g, c, b in boxes if c.startswith("notehead") and any(
                g.startswith("glyph/%d/%d/%d/%d/" % (p, si, st, c2)) for c2 in cl)]
            if own:
                top = max(min(top, min(b[1] for b in own) - 0.5 * sp), mid - half - 6 * sp)
                bot = min(max(bot, max(b[3] for b in own) + 0.5 * sp), mid + half + 6 * sp)
            return top, bot
        c_first = cells["cell/%d/%d/%d/%d" % (p, si, st, cl[0])]
        c_last = cells["cell/%d/%d/%d/%d" % (p, si, st, cl[-1])]
        bx0, bx1 = c_first[0] - 0.6 * sp, c_last[2] + 0.6 * sp
        sx0 = extent[sk][0]
        c0 = cells["cell/%d/%d/%d/0" % (p, si, st)]
        if not (c0[0] - 2 * sp <= sx0 < c0[0] + 0.5 * (c0[2] - c0[0])):
            sx0 = c0[0]          # the staff's extent starts past its first bar (seen on p2/p3): the line starts at cell 0
        kinds = ("notehead", "accidental") if kind in ("accidental",) or "flat before" in extra else ("notehead",)
        # clef boxes between the line's start and the note: a mid-line clef change would be shown, never assumed
        clefs = [(g, c) for g, c, b in boxes if g.startswith("glyph/%d/%d/%d/" % (p, si, st)) and "clef" in c.lower()
                 and b[0] > sx0 + 4 * sp and b[0] < bx1
                 and not any(c2.startswith("dynamic") and abs(b2[0] - b[0]) < 10 and abs(b2[1] - b[1]) < 10 for _, c2, b2 in boxes)]
        k0 = "cell/%d/%d/%d/0" % (p, si, st)
        kb = "cell/%d/%d/%d/%d" % (p, si, st, cl[0])
        if cl[0] == 0:
            spans = [(sx0 - 0.5 * sp, bx1) + ys(k0)]
        else:
            head_x1 = min(sx0 + 10.5 * sp, cells[k0][2])
            spans = [(sx0 - 0.5 * sp, head_x1) + ys(k0), (bx0, bx1) + ys(kb)]
        pieces = [crop(imgs[p], a0, a1, a2, a3, boxes, kinds) for a0, a2, a1, a3 in spans]
        bxa0, bxa2, bya1, bya3 = spans[-1]
        resc = sorted({rd for g, rd, b in rescue if rd != "detector" and b[0] < bxa2 and b[2] > bxa0
                       and b[1] < bya3 and b[3] > bya1 and g.startswith("glyph/%d/%d/%d/" % (p, si, st))})
        gap = 30
        w = sum(pc[0].width for pc in pieces) + gap * (len(pieces) - 1)
        extra = "; ".join(x for x in (extra, ("a head here was found by %s, not the detector (not drawn)" % " and ".join(
            {"yolo_rescue_stem_head": "the stem-end rescue reader", "yolo_rescue_lowconf": "the low-confidence rescue"}.get(r, r) for r in resc)) if resc else "") if x)
        texts = [(fb, "Litolff p%d  -  %s  -  bar %s%s" % (p, inst, bar, "   [2.444 ring reader now finds it%s]" % (
                      ", then refuses it" if "refused" in r2444 else "") if r2444 else "")),
                 (f, ("missed: " if kind != "lost" else "lost (the detector boxed it; box drawn): ") + words),
                 (f, "boxes = detector" + (" (heads and accidentals)" if kinds != ("notehead",) else " (heads)") +
                  ("   clef box mid-line: %s" % ", ".join(c for _, c in clefs) if clefs else "")),
                 ] + [(f, x) for x in extra.split("; ") if x]
        probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        w = max([w] + [int(probe.textlength(tx, font=ft)) + 20 for ft, tx in texts])
        cap = 16 + 32 * len(texts)
        t = Image.new("RGB", (w, max(pc.height for pc, _ in pieces) + cap), "white")
        x = 0
        for k, (pc, _) in enumerate(pieces):
            t.paste(pc, (x, 0))
            x += pc.width
            if k < len(pieces) - 1:
                ImageDraw.Draw(t).line((x + gap // 2, 20, x + gap // 2, pc.height - 20), fill=(170, 170, 170), width=2)
                x += gap
        d = ImageDraw.Draw(t)
        h = max(pc.height for pc, _ in pieces)
        for k2, (ft, tx) in enumerate(texts):
            if tx:
                d.text((8, h + 8 + 32 * k2), tx, fill=(90, 90, 90) if k2 == 2 else (0, 0, 0), font=ft)
        tiles.setdefault(sh, []).append(t)
        key.append(dict(n=i, sheet=sh, note=extra, page=p, system=si, staff=st, cells=cl, bar=bar, instrument=inst, missed=words,
                        kind=kind, found_by_2444=r2444 or None, boxes_drawn=sorted(set(g for _, dr in pieces for g in dr)),
                        mid_line_clef_boxes=clefs))
    paths = []
    for sh, grp in sorted(tiles.items()):
        cw = max(t.width for t in grp)
        rh = max(t.height for t in grp)
        sheet = Image.new("RGB", (2 * cw + 40, 3 * rh + 80), "white")
        for j, t in enumerate(grp):
            sheet.paste(t, ((j % 2) * (cw + 40), (j // 2) * (rh + 40)))
        pth = out / ("never-boxed-sheet-%d.png" % sh)
        sheet.save(pth)
        paths.append(str(pth))
        print(pth, sheet.size)
    (out / "key.json").write_text(json.dumps(dict(
        source="2.454 census on main d8021ab07, records = 20261210-night GATHER replayed --from adjudicate; print = 600 dpi gray render",
        boxes="every detector notehead box in the stretch (accidental boxes too on accidental tiles), orange, %d px outside the box at %.1fx" % (LINE, S),
        sheets=paths, tiles=key), indent=1))


if __name__ == "__main__":
    main()
