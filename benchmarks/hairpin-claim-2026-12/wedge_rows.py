"""ROADMAP 2.369 r5b -- the hairpin reader's own rows (`wedge_box`, CV hairpins) of two gather records, OFF vs ON, matched by box overlap (IoU >= 0.5);
prints the ON-only and OFF-only ones with kind, staff key and page box; writes them as json.

    python3 benchmarks/hairpin-claim-2026-12/wedge_rows.py OFF_rec.json ON_rec.json OUT.json [PAGE]
"""
import json
import sys

sys.path.insert(0, ".")
from tools.omr.staged import record_io  # noqa: E402


def rows(path):
    rec = record_io.load_record(path)["record"]
    out = []
    for o in rec["observations"]:
        if o.get("quantity") == "wedge_box":
            d = o.get("detail") or {}
            b = d.get("bbox_page_px")
            if b:
                out.append(dict(id=o["id"], subject=o.get("subject"), kind=o.get("value"), box=[float(x) for x in b], reach=d.get("reach"),
                                open_spaces=d.get("open_spaces"), rms=d.get("outline_rms_spaces"), arms=d.get("arms"), sp=d.get("staff_spacing_px"),
                                detail={k: v for k, v in d.items() if k not in ("bbox_page_px",)}))
    claims = [o for o in rec["observations"] if o.get("quantity") == "claimed_area" and (o.get("detail") or {}).get("owner") == "hairpin"]
    return out, claims


def iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u else 0.0


if __name__ == "__main__":
    off, off_c = rows(sys.argv[1])
    on, on_c = rows(sys.argv[2])
    only_on = [r for r in on if not any(iou(r["box"], q["box"]) >= 0.5 for q in off)]
    only_off = [r for r in off if not any(iou(r["box"], q["box"]) >= 0.5 for q in on)]
    print("wedge_box rows OFF %d ON %d; claimed_area(hairpin) OFF %d ON %d; ON-only %d, OFF-only %d" % (len(off), len(on), len(off_c), len(on_c), len(only_on), len(only_off)))
    for tag, rs in (("ON-only", only_on), ("OFF-only", only_off)):
        for r in sorted(rs, key=lambda r: (r["subject"] or "", r["box"][0])):
            print(" ", tag, r["id"], r["subject"], r["kind"], [round(x) for x in r["box"]], "arms=%s reach=%s" % (r["arms"], r["reach"]))
    json.dump(dict(on_only=only_on, off_only=only_off, off=off, on=on), open(sys.argv[3], "w"), indent=1, default=str)
