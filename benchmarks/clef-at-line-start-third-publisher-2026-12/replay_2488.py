"""ROADMAP 2.488 step 0 -- replay the page-wide clef reader at every LINE START of a saved page, on the pipeline's own page binary
(`render_page`), with the record's staff lines, its clef-class detector boxes and the key / meter / column / bracket claims it must not take.

It calls the product's own `gather.gather_clef_pagewide` (and through it `_gather_clef_header_by_ink`) on a one-cell-per-staff page:
cell 0 only, cut where the grid puts it -- the record's own cell 0 (`--grid record`), or the opening-rule grid of 2.479
(`--grid on`: `measure_extractor._measure_x_boundaries` with `OMR_FIRST_BAR_AT_OPENING_RULE=1` on the inputs 2.479's step 0 saved).
The cell's own traced lines are the measure extractor's (`_cell_line_offset`). TEST TOOLING: files nothing in the product.

NOT REPLAYED (said with every result): the barline's own ink mask (`OMR_BARLINE_INK_FIRST`: no trim of a box by barline ink); the
stroke maps (no ink claims); detector confidence (every box 1.0). The CONTROL is that, on a page whose record was gathered with the same
grid, the replay's line-start rows equal the record's.

    python3 replay_2488.py SLICE.json PDF PAGE [--grid record|on --step0 STEP0.json] [--out OUT.json]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from types import SimpleNamespace as NS

import numpy as np

sys.path.insert(0, ".")
from tools.omr import measure_extractor as ME
from tools.omr.preprocessing import render_page
from tools.omr.staged import gather as G
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Q, READERS

CACHE = os.environ.get("REPLAY_2488_CACHE", "/private/tmp/claude-501/s/939606582134/scratchpad/2488/raster")


def page_binary(pdf: str, page: int) -> np.ndarray:
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, f"{os.path.basename(pdf)[:40]}-p{page}.npy")
    if os.path.exists(f):
        return np.load(f)
    b = render_page(pdf, page).binary
    np.save(f, b)
    return b


def parse(sub: str):
    return [int(v) for v in sub.split("/")[1:]]


def on_cell0(step0: dict, page: int):
    """{system: (x0, x1)} cell 0 under the opening-rule grid (2.479's own inputs)."""
    out = {}
    for s in step0["systems"]:
        if s["page"] != page:
            continue
        staves = [NS(x_start=t["x_start"], x_end=t["x_end"], line_spacing_px=t["sp"]) for t in s["staves"]]
        bls = [NS(x=b["x"]) for b in s["barlines"]]
        os.environ[ME.FIRST_BAR_AT_OPENING_RULE_ENV] = "1"
        b = ME._measure_x_boundaries(bls, staves, counts={})
        out[s["system"]] = (float(b[0][0]), float(b[0][1]))
    return out


def replay(sl: dict, pdf: str, page: int, grid: str = "record", step0: dict | None = None) -> dict:
    binary = page_binary(pdf, page)
    staff_subs = sorted((s for s in sl["staff_lines"] if parse(s)[0] == page), key=lambda s: parse(s)[1:])
    on = on_cell0(step0, page) if grid == "on" else {}
    staves, local, cells, dets = [], {}, [], {}
    for i, s in enumerate(staff_subs):
        _p, si, li = parse(s)
        lines = [float(v) for v in sl["staff_lines"][s]]
        sp = sum(b - a for a, b in zip(lines, lines[1:])) / 4.0
        st = NS(staff_index=i, line_ys=lines, line_spacing_px=sp, top_y=int(lines[0]), bottom_y=int(lines[-1]))
        staves.append(st)
        local[i] = (si, li)
        cb = sl["cell_box"].get(f"cell/{page}/{si}/{li}/0")
        if cb is None:
            continue
        x0, x1 = (on[si] if si in on else (cb[0], cb[2]))
        y0, y1 = cb[1], cb[3]
        pws1 = NS(page=NS(binary=binary))
        off = ME._cell_line_offset(pws1, NS(line_ys=[int(v) for v in lines], line_spacing_px=sp), int(x0), int(x1)) \
            if ME._cell_line_trace_enabled() else None
        shift = off[0] if off else 0
        cell = NS(staff_index=i, measure_index=0, bbox_page_px=(x0, y0, x1, y1), upscale_factor=1.0,
                  staff_line_ys_canonical=[int(round(v + shift)) - y0 for v in lines], page_index=page)
        cells.append(cell)
        seen, mine = set(), []
        for b in sl["clef_boxes"]:
            gp = parse(b["subject"])
            if gp[:3] != [page, si, li] or not b["box"]:
                continue
            bx = [float(v) for v in b["box"]]
            if bx[0] >= x1 or bx[2] <= x0:
                continue
            k = tuple(round(v) for v in bx) + (b["cls"],)
            if k in seen:
                continue
            seen.add(k)
            mine.append(NS(smufl_name=b["cls"], x_canonical=bx[0] - x0, y_canonical=bx[1] - y0, width_canonical=bx[2] - bx[0],
                           height_canonical=bx[3] - bx[1], confidence=1.0))
        dets[R.cell(page, si, li, 0).to_key()] = mine
    log = Log()
    for h in sl["held"]:
        hp = parse(h["subject"])
        if len(hp) < 3 or not h["subject"].startswith("staff/") or hp[0] != page:
            continue
        p, si, li = hp[:3]
        if p != page:
            continue
        log.observe(R.staff(p, si, li), Q.CLAIMED_AREA, h["value"], reader=READERS.CV_CLAIMED_REGISTER, frame=G.frame_cell(0),
                    owner=h["owner"], unit="area", standing="READ", source="replay_2488")
    pws = NS(page=NS(binary=binary, page_index=page), staves=staves, barline_ink_mask=None)
    G.gather_clef_pagewide(log, pws, cells, local, dets, stroke_cells=None)
    out = {}
    for st in staves:
        si, li = local[st.staff_index]
        sub = R.staff(page, si, li)
        reads, refusals = [], []
        for r in log.rows(Q.CLAIMED_AREA, sub):
            d = r.detail or {}
            if d.get("owner") != "clef" or d.get("source") == "replay_2488":
                continue
            if hasattr(r, "value"):
                if d.get("standing") == "READ" and d.get("cell") == 0 and not d.get("change"):
                    reads.append({"kind": d.get("kind"), "family": d.get("family"), "line": d.get("line"), "residual": d.get("residual"),
                                  "witnesses": d.get("witnesses"), "area": [round(float(v)) for v in r.value], "shape": d.get("shape")})
                elif d.get("standing") == "NARROWED":
                    refusals.append({"narrowed": [round(float(v)) for v in r.value], "cls": d.get("cls")})
        for a in log.abstentions() if hasattr(log, "abstentions") else []:
            pass
        out[sub.to_key()] = {"reads": reads, "refusals": refusals}
    for a in log._abs.values():
        d = a.detail or {}
        if d.get("owner") == "clef" and d.get("header"):
            out.setdefault(a.subject.to_key(), {"reads": [], "refusals": []})["refusals"].append(
                {k: d.get(k) for k in ("why", "family", "x_page", "cls", "g_fill")})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slice")
    ap.add_argument("pdf")
    ap.add_argument("page", type=int)
    ap.add_argument("--grid", default="record")
    ap.add_argument("--step0")
    ap.add_argument("--out")
    a = ap.parse_args()
    got = replay(json.load(open(a.slice)), a.pdf, a.page, a.grid, json.load(open(a.step0)) if a.step0 else None)
    if a.out:
        json.dump(got, open(a.out, "w"), indent=1)
    for k, v in got.items():
        rd = "; ".join(f"{r['kind'] or r['family']} {r['witnesses']}" for r in v["reads"]) or "-"
        rf = "; ".join(f"{r.get('why') or 'NARROWED'}:{r.get('cls') or r.get('family')}" for r in v["refusals"])
        print(f"{k}: READ {rd} | {rf}")


if __name__ == "__main__":
    main()
