"""ROADMAP 2.369 r5b -- every `claimed_area` row (owner, box) of two gather records that overlaps a page box, OFF vs ON.

    python3 benchmarks/hairpin-claim-2026-12/claims_near.py OFF_rec.json ON_rec.json x0,y0,x1,y1
"""
import json
import sys

sys.path.insert(0, ".")
from tools.omr.staged import record_io  # noqa: E402


def near(path, box):
    rec = record_io.load_record(path)["record"]
    out = []
    for o in rec["observations"]:
        if o.get("quantity") in ("claimed_area", "word", "word_box", "ocr_word") or (o.get("detail") or {}).get("owner"):
            d = o.get("detail") or {}
            b = d.get("bbox_page_px")
            if b and min(b[2], box[2]) > max(b[0], box[0]) and min(b[3], box[3]) > max(b[1], box[1]):
                out.append((o["id"], o.get("quantity"), d.get("owner"), d.get("unit"), [round(x) for x in b], str(o.get("value"))[:60], d.get("text")))
    return out


if __name__ == "__main__":
    box = list(map(float, sys.argv[3].split(",")))
    for tag, p in (("OFF", sys.argv[1]), ("ON", sys.argv[2])):
        print("==", tag)
        for r in near(p, box):
            print("  ", r)
