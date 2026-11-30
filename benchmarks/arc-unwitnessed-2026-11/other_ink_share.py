"""ROADMAP 2.369 (2), MEASUREMENT ONLY (nothing in the pipeline reads it): of each page-ink arc run, the share of its traced points lying on page strokes
that a page-wide claim the record holds gives to ANOTHER mark -- a page-ink claim by its `page_strokes`; an area claim by the strokes lying wholly inside it
(the stroke owner's layer rule); a cell-ink claim (hairpin) through each cell stroke's page-stroke link. Run over Sean's judged runs: the 48 unwitnessed
tiles (out/print/arc-ledger) and the judged rows of arc_ledger_all_rows.csv.

usage: python3 other_ink_share.py SLICES_DIR    (SLICES_DIR/<plate>/observations.jsonl: 20261127-night cut to the lane's pages)
"""
import csv
import json
import pathlib
import sys
from typing import Any, Dict, Iterable, Optional, Sequence, Set, Tuple

ON_STROKE_PAD_PX = 1.5
ARC_OWNERS = frozenset({"arc"})
BASE = 375000
ROOT = pathlib.Path(__file__).resolve().parents[2]


def _on_stroke(p: Sequence[float], s: Dict[str, Any], sp: float) -> bool:
    """Does the traced point lie on the page stroke's ink? Inside its ink extent (+1 px) and, for a straight stroke, within half its measured thickness
    of the line between its two measured ends (+ON_STROKE_PAD_PX)."""
    b = s.get("bbox_page_px")
    if not b or len(b) != 4:
        return False
    x, y = float(p[0]), float(p[1])
    if not (b[0] - 1 <= x <= b[2] + 1 and b[1] - 1 <= y <= b[3] + 1):
        return False
    e = s.get("ends")
    if s.get("kind") in ("horizontal", "vertical") and e and len(e) == 4 and s.get("thickness_spaces") is not None and sp > 0:
        x0, y0, x1, y1 = (float(v) for v in e)
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 <= 0 else max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / L2))
        dist = ((x - x0 - t * dx) ** 2 + (y - y0 - t * dy) ** 2) ** 0.5
        return dist <= 0.5 * float(s["thickness_spaces"]) * sp + ON_STROKE_PAD_PX
    return True


def claimed_stroke_owners(claims: Iterable[Tuple[Any, Dict[str, Any]]], strokes: Dict[int, Dict[str, Any]],
                          cell_links: Optional[Dict[Tuple[str, int, int], int]] = None) -> Dict[int, Set[str]]:
    out: Dict[int, Set[str]] = {}
    for value, d in claims:
        d = d or {}
        owner = str(d.get("owner") or "")
        if not owner or owner in ARC_OWNERS or d.get("standing", "READ") != "READ":
            continue
        unit = d.get("unit")
        if unit == "page_ink":
            for o in d.get("page_strokes") or ():
                out.setdefault(int(o), set()).add(owner)
        elif unit == "area" and isinstance(value, (list, tuple)) and len(value) == 4 and all(isinstance(v, (int, float)) for v in value):
            x0, y0, x1, y1 = (float(v) for v in value)
            for o, s in strokes.items():
                b = s.get("bbox_page_px")
                if b and x0 - 1 <= b[0] and b[2] <= x1 + 1 and y0 - 1 <= b[1] and b[3] <= y1 + 1:
                    out.setdefault(int(o), set()).add(owner)
        elif unit == "ink" and cell_links and isinstance(value, (list, tuple)) and d.get("_staff"):
            for q in value:
                if isinstance(q, (list, tuple)) and len(q) == 2:
                    po = cell_links.get((str(d["_staff"]), int(q[0]), int(q[1])))
                    if po is not None:
                        out.setdefault(int(po), set()).add(owner)
    return out


def other_marks_ink(points: Sequence[Sequence[float]], strokes: Dict[int, Dict[str, Any]], owners: Dict[int, Set[str]], sp: float) -> Dict[str, Any]:
    n = k = 0
    by: Dict[str, int] = {}
    cand = [(o, s) for o, s in strokes.items() if o in owners]
    for p in points:
        n += 1
        hit: Set[str] = set()
        for o, s in cand:
            if _on_stroke(p, s, sp):
                hit |= owners[o]
        if hit:
            k += 1
            for w in hit:
                by[w] = by.get(w, 0) + 1
    return {"points": n, "on_other": k, "share": round(k / n, 3) if n else 0.0, "owners": dict(sorted(by.items()))}


def main(slices: pathlib.Path) -> None:
    out = []
    for plate in ("litolff", "brahms"):
        judged = {}
        man = json.load(open(ROOT / ("out/print/arc-ledger/not_witnessed_%s_24.manifest.json" % plate)))
        ans = json.load(open(ROOT / ("out/print/arc-ledger/answers_not_witnessed_%s.json" % plate)))["answers"]
        for t in man["tiles"]:
            judged[t["record_row"]] = ("NW%d" % t["tile"], ans[str(t["tile"])])
        for x in csv.DictReader(open(ROOT / "out/print/arc-ledger/arc_ledger_all_rows.csv")):
            if x["plate"] == plate and x["judged_by_sean"] and x["kind_of_row"] == "run":
                judged.setdefault(x["row"], ("J", x["judged_by_sean"][:70]))
        pages: Dict[int, list] = {}
        with open(slices / plate / "observations.jsonl") as fh:
            for line in fh:
                o = json.loads(line)
                if o["quantity"] in ("page_arc", "page_stroke", "claimed_area", "stroke"):
                    p = o["subject"].split("/")[1]
                    if p.isdigit():
                        pages.setdefault(int(p), []).append(o)
        n_all = n_half = 0
        for page, rs in sorted(pages.items()):
            strokes, links, claims, runs = {}, {}, [], []
            for o in rs:
                q, d = o["quantity"], o.get("detail") or {}
                if q == "page_stroke":
                    strokes[int(d["ordinal"])] = dict(d, kind=o["value"])
                elif q == "stroke":
                    g = o["subject"].split("/")
                    if d.get("page_stroke") and len(g) == 6 and BASE <= int(g[5]) < 400000:
                        links[("staff/%s/%s/%s" % tuple(g[1:4]), int(g[4]), int(g[5]) - BASE)] = int(d["page_stroke"][0])
                elif q == "claimed_area":
                    claims.append((o["value"], dict(d, _staff=o["subject"] if o["subject"].startswith("staff/") else None)))
                elif q == "page_arc" and o["value"] == "run":
                    runs.append(o)
            owners = claimed_stroke_owners(claims, strokes, links)
            for r in runs:
                sh = other_marks_ink(r["detail"]["points"], strokes, owners, float(r["detail"]["space_page_px"]))
                n_all += 1
                n_half += sh["share"] > 0.5
                if r["id"] in judged:
                    out.append((plate, page, r["id"], judged[r["id"]][0], judged[r["id"]][1], len(r["detail"].get("witnesses") or ()), sh["share"], sh["owners"]))
        print("%s: %d runs on the pages, %d with more than half their points on another mark's claimed ink" % (plate, n_all, n_half))
    for row in sorted(out, key=lambda t: -t[6]):
        print("%-8s p%-3d %-12s %-5s witnesses %d  share %.3f  %-36s | %s" % (row[0], row[1], row[2], row[3], row[5], row[6], json.dumps(row[7]), row[4][:60]))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
