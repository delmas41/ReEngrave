"""Carry Sean's bar truth from one scan of an engraving to another scan of the SAME engraving (ROADMAP 2.448 / 2.606).

Sean, 2026-12-20, asked "may the truth session carry your seven answered pages across to the large scan once the map
is proven, with you approving the result?": "Yes, carry them".

The truth is keyed by PLACE. The place map (`tools.omr.staged.plate_map`, lane 2.606) carries a place, never an id:
each answered bar's cell box is mapped onto the other scan, then matched to that scan's OWN cell -- the one on the same
staff (its five lines inside the mapped box) that overlaps the mapped box most -- never to the cell with the same index.
Events, marks and Sean's answer references are copied unchanged; each place gets the new (system, staff, cell, box)
and a `carried_from` naming the old place.

A page is written only when every check holds; otherwise nothing is written for it and the misses are listed:
  - every carried bar finds exactly one cell, and no cell is taken twice;
  - systems, staves per system and bars per system are the same on both scans;
  - a match overlaps at least half of both boxes.
  - neither edge of a match lies more than a staff space from the mapped box's.
Edges further than a quarter staff space from the new cell's edges are listed (the old boxes themselves often sit off
their own barline), never refused on that alone.

A bar keeps its place in the PRINT's order: its cell index is the one Sean's truth gave it (on a page that passes,
that is also the new read's own cell index). Where the new read cut the bars differently from the print -- a barline
missed or one invented -- the page is refused unless it is named in --read-disagrees, which says a person has looked
at the print there and found Sean's bars right and the read wrong. On such a page a bar that finds no single cell of
its own sits at its place-map box (`box_from: "place map"`), and every disagreement is written into the file
(`read_disagrees`) for Sean to see. The truth is the print; the new read is only a check on the carry.

  python3 benchmarks/bar-truth-2026-12/carry.py --pages 2,3,4,6,8,9,10 --map-only
  python3 benchmarks/bar-truth-2026-12/carry.py --pages 2,3,4,6,8,9,10 --dst-slices <full-size slice dir> \
      --dst-plate <plate key> [--write]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from collections import Counter, defaultdict

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from tools.omr.staged import plate_map as PM  # noqa: E402

TRUTH = REPO / "data" / "hand-truth" / "bars"


EDGE_REFUSE = 1.0   # staff spaces; the largest edge seen on the five pages that carry cleanly is 0.63


def overlap(a, b) -> float:
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0]))


def staff_space(lines) -> float:
    ys = sorted(lines)
    return (ys[-1] - ys[0]) / max(1, len(ys) - 1)


def structure(places) -> dict:
    """{system: (staves, bars per staff)} from a list of (system, staff, cell)."""
    by = defaultdict(lambda: defaultdict(set))
    for s, st, c in places:
        by[s][st].add(c)
    out = {}
    for s, staves in by.items():
        counts = Counter(len(c) for c in staves.values())
        out[s] = (len(staves), sorted(counts.items()))
    return out


def carry_page(src_ed: str, dst_ed: str, page: int, dst_slices, dst_plate, map_only: bool,
               read_disagrees: bool = False):
    src = json.loads((TRUTH / src_ed / ("%d.json" % page)).read_text())
    pm = PM.PlateMap.load(page)
    dst_page = pm.dst_page
    report = {"src_page": page, "dst_page": dst_page, "bars": len(src["bars"]), "misses": [], "edges_off": []}
    mapped = []
    for b in src["bars"]:
        pl = b["place"]
        try:
            pg, box = pm.map_box(pl["cell_box_page_px"])
        except PM.MapRefused as e:
            report["misses"].append({"place": pl, "why": "map refused: %s" % e})
            continue
        if pg != dst_page:
            report["misses"].append({"place": pl, "why": "mapped to page %d, not %d" % (pg, dst_page)})
            continue
        mapped.append((b, box))
    report["mapped"] = len(mapped)
    if map_only:
        return report, None

    import tiles  # the sheet tool's own reader of a gather's cells and staves
    cells, staves = tiles.cell_geometry(pathlib.Path(dst_slices), dst_page)
    taken = {}
    out_bars = []
    disagree = []
    for b, box in mapped:
        best, best_ov = None, 0.0
        for key, cb in cells.items():
            st = staves.get(key[:2]) or {}
            lines = st.get("lines")
            if not lines or not all(box[1] <= y <= box[3] for y in lines):
                continue
            ov = overlap(box, cb)
            if ov > best_ov:
                best, best_ov = key, ov
        pl = b["place"]
        why = None
        if best is None:
            why = "no cell on a staff inside the mapped box"
        else:
            cb = cells[best]
            if best_ov < 0.5 * (box[2] - box[0]) or best_ov < 0.5 * (cb[2] - cb[0]):
                why = "best cell %s overlaps under half" % (best,)
            elif best in taken:
                why = "cell %s already taken by bar %s" % (best, taken[best])
            elif (best[0], best[1]) != (pl["system"], pl["staff"]):
                why = "best cell %s is on another system or staff" % (best,)
            elif max(abs(cb[0] - box[0]), abs(cb[2] - box[2])) > EDGE_REFUSE * staff_space(staves[best[:2]]["lines"]):
                # a read barline more than a staff space off the print's (full-size p8 bar 268: the read cut the
                # Adagio bar after its first chord, and that cell still held most of the bar)
                why = "cell %s has an edge over %g staff space off the mapped bar" % (best, EDGE_REFUSE)
        if why is not None:
            report["misses"].append({"place": pl, "why": why})
            if not read_disagrees:
                continue
            disagree.append({"bar": pl.get("bar"), "staff_name": pl.get("staff_name"), "why": why})
            cb, box_from = [round(v, 1) for v in box], "place map"
        else:
            taken[best] = pl.get("bar")
            sp = staff_space(staves[best[:2]]["lines"])
            off = max(abs(cb[0] - box[0]), abs(cb[2] - box[2])) / sp
            if off > 0.25:
                report["edges_off"].append({"bar": pl.get("bar"), "staff": pl.get("staff_name"), "spaces": round(off, 2)})
            box_from = "full-size read"
        nb = dict(b)
        # the print's order: Sean's own cell index (the new read's index agrees wherever the page passes)
        nb["place"] = dict(system=pl["system"], staff=pl["staff"], cell=pl["cell"], bar=pl.get("bar"),
                           staff_name=pl.get("staff_name"), cell_box_page_px=cb, box_from=box_from,
                           carried_from=dict(edition=src_ed, pdf_page_index=page, system=pl["system"],
                                             staff=pl["staff"], cell=pl["cell"], cell_box_page_px=pl["cell_box_page_px"]))
        if box_from == "full-size read" and best[2] != pl["cell"]:
            disagree.append({"bar": pl.get("bar"), "staff_name": pl.get("staff_name"),
                             "why": "the full-size read numbers this bar cell %d, the print's order is %d" % (best[2], pl["cell"])})
            report["misses"].append({"place": pl, "why": disagree[-1]["why"]})
        out_bars.append(nb)

    s_src = structure([(b["place"]["system"], b["place"]["staff"], b["place"]["cell"]) for b in src["bars"]])
    s_dst = structure(list(cells.keys()))
    if s_src != s_dst:
        report["misses"].append({"why": "structure differs", "src": s_src, "dst": s_dst})
        disagree.append({"why": "bars per system differ (system: [staves, [[bars, staves]]])",
                         "print_per_sean": {str(k): v for k, v in s_src.items()},
                         "full_size_read": {str(k): v for k, v in s_dst.items()}})
    if report["misses"] and not read_disagrees:
        return report, None
    out = dict(src)
    out["_what"] = ("Sean's bar truth CARRIED by place from %s page %d (ROADMAP 2.448/2.606; Sean 2026-12-20 \"Yes, "
                    "carry them\"); events, marks and answers unchanged; to be shown to Sean before it stands. %s"
                    % (src_ed, page, src.get("_what", "")))
    out.update(edition=dst_ed, plate=dst_plate, pdf_page_index=dst_page, bars=out_bars)
    if disagree:
        out["read_disagrees"] = dict(
            _what="where the full-size read cut the bars differently from Sean's truth; checked against the print, "
                  "which agrees with Sean's bars; the boxes of these bars come from the place map",
            items=disagree)
    return report, out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src-edition", default="imslp984073")
    ap.add_argument("--dst-edition", default="imslp575951")
    ap.add_argument("--pages", required=True)
    ap.add_argument("--dst-slices")
    ap.add_argument("--dst-plate")
    ap.add_argument("--map-only", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--read-disagrees", default="",
                    help="source pages whose disagreements with the new read were checked on the print (Sean's bars right)")
    a = ap.parse_args()
    if not a.map_only and not (a.dst_slices and a.dst_plate):
        ap.error("--dst-slices and --dst-plate are needed unless --map-only")
    bad = 0
    checked = {int(x) for x in a.read_disagrees.split(",") if x}
    for p in [int(x) for x in a.pages.split(",")]:
        rep, out = carry_page(a.src_edition, a.dst_edition, p, a.dst_slices, a.dst_plate, a.map_only, p in checked)
        print("page %d -> %d: bars %d, mapped %d, misses %d, edges off %d"
              % (rep["src_page"], rep["dst_page"], rep["bars"], rep["mapped"], len(rep["misses"]),
                 len(rep["edges_off"])))
        for m in rep["misses"][:20]:
            print("   MISS", json.dumps(m)[:300])
        bad += bool(rep["misses"]) and p not in checked
        if out is not None and a.write:
            dst = TRUTH / a.dst_edition / ("%d.json" % rep["dst_page"])
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
            print("   wrote", dst.relative_to(REPO))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
