"""2.382 step 0 count (STAGED GATHER rows, look only, no adjudication): on the saved 20261127-night gather, per accidental box, does its
ink join a notehead's body?   Streams the keyed lane-report slices (every page once) and, per cell, rebuilds the stroke owner's inputs
(strokes, boxes with the strokes each covers) and asks the pure rule `stroke_owner.flat_on_a_head` -- plus the same question for every accidental
class (`any_class`), so the rule's 'flat only' edge is measured.

    python3 out/print/flat-stem-2382/count.py OUT.json
"""
import collections
import glob
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.omr.staged import stroke_owner as SO  # noqa: E402

BASE = 375_000
SL = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261127-night"
CELL = re.compile(r"^glyph/(\d+)/(\d+)/(\d+)/(\d+)/(\d+)$")


def cells_of(path):
    """yield (cell key, strokes rows, box rows, glyph_strokes rows) for each cell, streaming (rows of a cell are not assumed adjacent)."""
    acc = collections.defaultdict(lambda: ([], {}, {}))
    with open(path) as f:
        for line in f:
            if '"quantity": "stroke"' in line:
                kind = 0
            elif '"quantity": "glyph_box"' in line:
                kind = 1
            elif '"quantity": "glyph_strokes"' in line:
                kind = 2
            else:
                continue
            r = json.loads(line)
            m = CELL.match(r.get("subject") or "")
            if not m:
                continue
            ck = "/".join(m.groups()[:4])
            g = int(m.group(5))
            if kind == 0:
                if BASE <= g < 400_000:
                    acc[ck][0].append(r)
            elif kind == 1:
                acc[ck][1][r["subject"]] = r
            else:
                acc[ck][2][r["subject"]] = r
    return acc


def build(strokes_rows, boxes, gstrokes):
    inks = []
    for r in strokes_rows:
        d = r.get("detail") or {}
        box = d.get("stroke_box")
        if not box or len(box) < 4:
            continue
        sp = float(d.get("staff_space_local_px") or 0.0)
        w, h = float(box[2]), float(box[3])
        area = float(d.get("fill") or 0.0) * w * h / (sp * sp) if sp > 0 else 0.0
        o = int(r["subject"].split("/")[-1]) - BASE
        inks.append(SO.Ink(o, str(r["value"]), tuple(float(v) for v in box[:4]), float(d.get("length_spaces") or 0.0),
                           float(d.get("thickness_spaces") or 0.0), area, sp, tuple((int(a), float(b)) for a, b in (d.get("touches") or ())),
                           r["id"], float(d.get("angle_deg") or 0.0), str(d.get("cut") or "")))
    claims = []
    for k, b in boxes.items():
        v = b.get("value")
        if not (isinstance(v, list) and v) or str(b.get("reader") or "").startswith("yolo_rescue"):
            continue
        fam = SO.family_of(str(v[0]), (b.get("detail") or {}).get("category"))
        g = gstrokes.get(k)
        if fam is None or fam == "clef" or g is None:
            continue
        part = tuple((int(a), float(s)) for a, s in ((g.get("detail") or {}).get("partial") or ()))
        claims.append(SO.Claim(k, fam, str(v[0]), tuple(int(o) for o in g["value"]), part, g["id"]))
    return inks, claims


def main(outp):
    seen_pages = {"brahms": set(), "litolff": set()}
    hits = []
    n_acc = collections.Counter()
    for plate in ("brahms", "litolff"):
        for d in sorted(glob.glob("%s/%s-keyed/*" % (SL, plate))):
            pages = set(json.load(open(d + "/stamp.json"))["pages"])
            new = pages - seen_pages[plate]
            if not new:
                continue
            seen_pages[plate] |= new
            for ck, (srows, boxes, gs) in cells_of(d + "/observations.jsonl").items():
                pg = int(ck.split("/")[0])        # glyph/PAGE/SYSTEM/STAFF/CELL/N
                if pg not in new:
                    continue
                inks, claims = build(srows, boxes, gs)
                for c in claims:
                    if c.family == "accidental" and not c.area:
                        n_acc[(plate, c.cls == "accidentalFlat")] += 1
                flat = SO.flat_on_a_head(inks, claims)
                # same question, any accidental class (measures the 'flat only' edge): relabel and ask again
                anyc = SO.flat_on_a_head(inks, [SO.Claim(c.key, c.family, "accidentalFlat", c.covers, c.partial, c.row_id, c.area, c.members)
                                                if (c.family == "accidental" and not c.area) else c for c in claims])
                keys = collections.defaultdict(list)
                for (k, o), _w in flat.items():
                    keys[k].append(o)
                keysany = collections.defaultdict(list)
                for (k, o), _w in anyc.items():
                    keysany[k].append(o)
                cls = {c.key: c.cls for c in claims}
                for k, os_ in keysany.items():
                    hits.append(dict(plate=plate, page=pg, cell=ck, glyph=k, cls=cls[k], flat=k in keys, released=sorted(os_),
                                     box=(boxes[k].get("detail") or {}).get("bbox_page_px")))
            print(plate, d.split("/")[-1], "pages", sorted(new), "hits so far", len(hits), flush=True)
    json.dump(dict(hits=hits, n_acc={"%s/flat=%s" % k: v for k, v in n_acc.items()}, pages={k: sorted(v) for k, v in seen_pages.items()}),
              open(outp, "w"), indent=1)
    c = collections.Counter((h["plate"], h["cls"]) for h in hits)
    print("SUMMARY", dict(c), "accidental boxes", dict(n_acc))


if __name__ == "__main__":
    main(sys.argv[1])
