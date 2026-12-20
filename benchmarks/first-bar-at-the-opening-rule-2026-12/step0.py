"""ROADMAP 2.479 step 0 (READ ONLY, no detector, no OCR): the page-wide pass's own structure, re-run on the raster, per system start.

    python3 benchmarks/first-bar-at-the-opening-rule-2026-12/step0.py PDF RECORD OUT.json [--pages 4,5]

SHARED extraction (STAGED path: `staged_page_wide` set as `pipeline.prepare_pages` does). Per page: render (600 dpi) ->
`detect_staves` -> `detect_barlines`, then per system exactly the grouping `extract_measures` uses. Writes per system the inputs of
`measure_extractor._measure_x_boundaries` (every five-line staff's x extent and spacing, every accepted barline with its evidence),
the left-edge marks the page-wide pass read (`system_structure[s]["left_edge"]["marks"]`), the boundaries OFF, and the record's own
cell boxes for the same (page, system) -- the CONTROL: recomputed OFF must equal the record, else the tree or the inputs drifted.
"""
import argparse, json, re, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, ".")
import numpy as np


def record_cells(path):
    """(page, system) -> sorted [(x0, x1)] from every `cell_box` row; staff/p/s/st -> extent. Regex over the raw file (Brahms is 2.4 GB)."""
    txt = Path(path).read_text()
    cells = defaultdict(set)
    for m in re.finditer(r'"subject":"cell/(\d+)/(\d+)/(\d+)/(\d+)","quantity":"cell_box","value":\[([-\d.]+),[-\d.]+,([-\d.]+),', txt):
        p, s = int(m.group(1)), int(m.group(2))
        cells[(p, s)].add((int(float(m.group(5))), int(float(m.group(6)))))
    pages = sorted({k[0] for k in cells})
    del txt
    return {k: sorted(v) for k, v in cells.items()}, pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf"); ap.add_argument("record"); ap.add_argument("out")
    ap.add_argument("--pages", default=None)
    a = ap.parse_args()
    from tools.omr.preprocessing import render_page
    from tools.omr.staff_detector import detect_staves
    from tools.omr.measure_extractor import detect_barlines, _measure_x_boundaries, _admit_one_line_staves
    rec, rec_pages = record_cells(a.record)
    pages = [int(x) for x in a.pages.split(",")] if a.pages else rec_pages
    out = {"pdf": a.pdf, "record": a.record, "systems": []}
    for p in pages:
        pws = detect_staves(render_page(a.pdf, p, dpi=600))
        pws.staged_page_wide = True
        detect_barlines(pws)
        sys_staves = defaultdict(list)
        for s in pws.staves:
            if len(s.line_ys) >= 5:
                sys_staves[s.system_index].append(s)
        for sidx, staves in sorted(sys_staves.items()):
            bls = [b for b in pws.barlines if b.system_index == sidx]
            sp = float(np.median([s.line_spacing_px for s in staves]))
            x_lo = int(round(float(np.median([s.x_start for s in staves]))))
            off = _measure_x_boundaries(bls, staves)
            rc = rec.get((p, sidx))
            ss = (getattr(pws, "system_structure", None) or {}).get(sidx) or {}
            le = ss.get("left_edge") or {}
            out["systems"].append({
                "page": p, "system": sidx, "sp": sp, "x_lo": x_lo, "x_hi": max(s.x_end for s in staves),
                "staves": [{"i": s.staff_index, "x_start": int(s.x_start), "x_end": int(s.x_end), "sp": float(s.line_spacing_px),
                            "top": int(s.top_y), "bot": int(s.bottom_y)} for s in sorted(staves, key=lambda s: s.top_y)],
                "barlines": [{"x": int(b.x), "prong": b.accept_prong, "n_votes": b.n_votes, "n_staves": b.n_staves_in_system,
                              "conn": b.connectivity, "y_top": int(b.y_top), "y_bot": int(b.y_bottom)} for b in sorted(bls, key=lambda b: b.x)],
                "columns": ss.get("columns"),
                "left_marks": [{"kind": m["kind"], "box": m["box"], "staves": m["staff_indices"], "width_sp": m["width_sp"]}
                               for m in le.get("marks", [])],
                "left_levels": [{k: v for k, v in lv.items() if isinstance(v, (int, float, str, list))} for lv in le.get("levels", [])]
                               if isinstance(le.get("levels"), list) else None,
                "off": [list(b) for b in off],
                "record": [list(b) for b in rc] if rc is not None else None,
            })
        print(p, len(sys_staves), flush=True)
        del pws
    json.dump(out, open(a.out, "w"), default=lambda o: o.item() if hasattr(o, "item") else str(o))


if __name__ == "__main__":
    main()
