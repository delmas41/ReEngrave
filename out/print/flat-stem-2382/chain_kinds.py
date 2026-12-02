"""2.382 step 0: for each flat hit, the kinds / lengths of the strokes the rule would release (from the saved gather's own stroke rows)."""
import collections
import glob
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE))
import count as C  # noqa: E402

hits = json.load(open(HERE / "count.json"))["hits"]
want = collections.defaultdict(list)
for h in hits:
    want[(h["plate"], h["page"])].append(h)
done = set()
for plate in ("brahms", "litolff"):
    for d in sorted(glob.glob("%s/%s-keyed/*" % (C.SL, plate))):
        pages = set(json.load(open(d + "/stamp.json"))["pages"])
        todo = {p for (pl, p) in want if pl == plate and p in pages and (pl, p) not in done}
        if not todo:
            continue
        for ck, (srows, boxes, gs) in C.cells_of(d + "/observations.jsonl").items():
            pg = int(ck.split("/")[0])
            if pg not in todo:
                continue
            for h in want[(plate, pg)]:
                if h["cell"] != ck:
                    continue
                inks, claims = C.build(srows, boxes, gs)
                by = {s.ordinal: s for s in inks}
                print(plate, pg, h["glyph"], h["cls"], "flat" if h["flat"] else "other",
                      [(o, by[o].kind, round(by[o].length, 2), round(by[o].thickness, 2)) for o in h["released"] if o in by])
        done |= {(plate, p) for p in todo}
