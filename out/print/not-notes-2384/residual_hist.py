"""2.384: how far from a whole half-step (a line or a space) the LOCAL staff position of a head box's centre sits -- every notehead box on the cut
pages, against the three whole rests Sean named. Look only (saved 20261127-night slices, nothing re-run).
    python3 out/print/not-notes-2384/residual_hist.py"""
import collections
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE.parent / "note-length-2381"))
import probe as P  # noqa: E402

RESTS = {"glyph/8/0/8/7/0", "glyph/6/1/1/9/7", "glyph/6/0/0/9/1"}
PAGES = [("litolff", p) for p in (3, 6, 8, 9, 12, 13, 14, 15, 16)] + [("brahms", p) for p in (2, 3, 4, 5, 10, 12, 15, 16, 18, 19, 21, 22, 23, 24)]
bins = collections.Counter()
rows = []
for plate, pg in PAGES:
    try:
        d = P.cut(plate, pg)
    except SystemExit:
        continue
    stem = {}
    pos = {}
    cls = {}
    with open(d / "observations.jsonl") as f:
        for line in f:
            if '"notehead_staff_position"' in line or '"notehead_class"' in line:
                o = json.loads(line)
                s = o.get("subject")
                if not isinstance(s, str) or not s.startswith("glyph/%d/" % pg):
                    continue
                if o["quantity"] == "notehead_staff_position":
                    pos[s] = float(o["value"])
                else:
                    cls[s] = o["value"]
    for s, v in pos.items():
        r = abs(v - round(v))
        rows.append((plate, s, v, r))
        bins[(plate, int(r * 10) / 10)] += 1
for plate in ("litolff", "brahms"):
    tot = sum(n for (p, b), n in bins.items() if p == plate)
    print(plate, tot, "boxes; |position - nearest half-step| in 0.1 bins:", [(b, bins[(plate, b)]) for b in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5)])
for plate, s, v, r in rows:
    if s in RESTS:
        print("SEAN'S WHOLE REST", s, "position from top line (half-steps)", v, "residual", round(r, 2))
print("boxes with residual >= 0.4, by plate:", collections.Counter(p for p, s, v, r in rows if r >= 0.4))
