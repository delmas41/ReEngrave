"""2.384: which notehead boxes on the cut pages stand where the local-hang rule's GEOMETRY says "hangs" (top edge on one of the bar's own lines, bottom edge in
the space below, 0.9-2.0 sp wide, 0.35-1.0 sp tall, position of the box centre), read from the saved 20261127-night slices only (nothing re-run).
The stem / hollow / ink vetoes are ADJUDICATE's and are not applied here: this is the list the flag could reach, to look at.
    python3 out/print/not-notes-2384/hang_population.py"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE.parent / "note-length-2381"))
import probe as P  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.staged.adjudicators import rhythm as R  # noqa: E402

PAGES = [("litolff", p) for p in (2, 3, 4, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16)] + [("brahms", p) for p in (0, 2, 3, 4, 5, 8, 10, 12, 14, 15, 16, 18, 19, 21, 22, 23, 24)]
SEAN = {"glyph/8/0/8/7/0", "glyph/6/1/1/9/7", "glyph/6/0/0/9/1"}
FALSE_CLAIM = ("brahms", 14, (2520, 6851, 2549, 6884))      # 2.288 r3 tile 4: Sean "eighth note", a head on a line in a beamed group
hits = []
for plate, pg in PAGES:
    try:
        d = P.cut(plate, pg)
    except SystemExit:
        continue
    box, pos, stemmed = {}, {}, set()
    with open(d / "observations.jsonl") as f:
        for line in f:
            if '"glyph_box"' in line or '"notehead_staff_position"' in line or '"notehead_stem_cross_ink"' in line or '"head_stem_reach"' in line:
                o = json.loads(line)
                s = o.get("subject")
                if not isinstance(s, str) or not s.startswith("glyph/%d/" % pg):
                    continue
                q = o["quantity"]
                if q == "glyph_box" and str(o["value"][0]).startswith("notehead") and (o.get("detail") or {}).get("bbox_page_px"):
                    box[s] = [float(v) for v in o["detail"]["bbox_page_px"]]
                elif q == "notehead_staff_position":
                    pos[s] = (float(o["value"]), set((o.get("detail") or {}).keys()))
    sp = LR.PLATES[plate]["unit"]
    for s, b in box.items():
        if s not in pos:
            continue
        p, keys = pos[s]
        if keys - R._PLAIN_POSITION_KEYS:
            continue
        h_px, half = b[3] - b[1], sp / 2.0
        top, bot = p - h_px / 2 / half, p + h_px / 2 / half
        dt = min(abs(top - ln) for ln in R._FIVE_LINES) / 2.0
        db = abs(bot - 2.0 * round(bot / 2.0)) / 2.0
        w, h = (b[2] - b[0]) / sp, h_px / sp
        if (R.WHOLE_REST_HANG_W_SP[0] <= w <= R.WHOLE_REST_HANG_W_SP[1] and R.WHOLE_REST_HANG_H_SP[0] <= h <= R.WHOLE_REST_HANG_H_SP[1]
                and dt <= R.WHOLE_REST_HANG_TOL_SP and db > R.WHOLE_REST_HANG_TOL_SP):
            hits.append((plate, pg, s, [round(v) for v in b], round(w, 2), round(h, 2), round(dt, 2), round(db, 2), s in SEAN))
    for s, b in box.items():
        if plate == FALSE_CLAIM[0] and pg == FALSE_CLAIM[1] and abs(b[0] - FALSE_CLAIM[2][0]) < 6 and abs(b[1] - FALSE_CLAIM[2][1]) < 6 and s in pos:
            p = pos[s][0]
            h_px = b[3] - b[1]
            print("2.288 r3 tile 4 (a real eighth head on a line) box h/w sp", round(h_px / sp, 2), round((b[2] - b[0]) / sp, 2), "position", p, "-> passes the geometry:",
                  any(h[2] == s for h in hits))
print(len(hits), "boxes pass the geometry (of the cut pages):")
for h in hits:
    print(" ", h)
