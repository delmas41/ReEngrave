"""ROADMAP 2.488 step 0 -- stream a saved record and keep only what the page-wide clef reader reads and wrote: staff lines and extents,
cell boxes, every clef-class detector box (page px), the key / meter / column / bracket READ claims it must not take, its own clef claims and
abstentions, and the clef verdicts. TEST TOOLING; files nothing in the product.

    python3 benchmarks/clef-at-line-start-third-publisher-2026-12/slice_2488.py RECORD.json OUT.json
"""
import json, sys
import ijson

HELD = ("key", "meter", "column", "bracket")


def main(src, out):
    keep = {"staff_lines": {}, "staff_extent": {}, "cell_box": {}, "clef_boxes": [], "held": [], "clef_obs": [], "clef_abs": [],
            "verdicts": []}
    with open(src, "rb") as fh:
        for o in ijson.items(fh, "record.observations.item", use_float=True):
            q, s, d = o["quantity"], o["subject"], o.get("detail") or {}
            if q in ("staff_lines", "staff_extent", "cell_box"):
                keep[q][s] = o["value"]
            elif q == "glyph_box" and d.get("category") == "clef":
                keep["clef_boxes"].append({"subject": s, "cls": o["value"][0], "box": d.get("bbox_page_px"), "conf": None})
            elif q == "glyph_conf":
                pass
            elif q == "claimed_area":
                if d.get("owner") == "clef":
                    keep["clef_obs"].append({"subject": s, "value": o["value"], "detail": d})
                elif d.get("owner") in HELD and d.get("unit") == "area" and d.get("standing") == "READ":
                    keep["held"].append({"subject": s, "value": o["value"], "owner": d.get("owner")})
    with open(src, "rb") as fh:
        for a in ijson.items(fh, "record.abstentions.item", use_float=True):
            d = a.get("detail") or {}
            if a["quantity"] == "claimed_area" and d.get("owner") == "clef":
                keep["clef_abs"].append({"subject": a["subject"], "reason": a.get("reason"), "detail": d})
    with open(src, "rb") as fh:
        for v in ijson.items(fh, "record.verdicts.item", use_float=True):
            if v["quantity"] == "clef":
                keep["verdicts"].append({"subject": v["subject"], "outcome": v["outcome"], "value": v.get("value"),
                                         "reason": v.get("reason")})
    json.dump(keep, open(out, "w"))
    print(out, {k: len(v) for k, v in keep.items()})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
