"""ROADMAP 2.378 stage 6f SCOPE -- 24 random places of ONE pair of marks, drawn for a human look (STAGED, reading only; page pixels are rendered from the library PDF for the picture, no reader runs).

    PYTHONPATH=. python3 benchmarks/claim-order-2026-12/stage6f_tiles.py REACH_LITOLFF.json REACH_BRAHMS.json OUTDIR --record-litolff REC --record-brahms REC [--pair "notehead x rest"] [--n 24] [--seed 2378]

Input is the `reach` output of `stage6f_count.py` (one row per place). Output: `sheet_1.png`, `sheet_2.png` (12 tiles each, 3 x 4), `key.json` and `key.txt` (what the exported file wrote at each place:
caption OUTSIDE the picture, never drawn on it). One tile = one staff, the bar's width and a little more; the two competing boxes drawn thin, at their exact size, in two colours:
GREEN = the detector's NOTEHEAD box(es) (claimant `head_ledger`); ORANGE = the REST box (the detector's `rest_box` / `whole_rest` box, or the rest reader's own ink box where no detector box stood).
Nothing else is drawn; the tile number is the only mark in the corner.
"""
from __future__ import annotations

import json
import random
import sys
from typing import Any, Dict, List

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from tools.omr.preprocessing import render_page

PDFS = {
    "litolff": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
    "brahms": "/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf",
}
GREEN, ORANGE = (0, 150, 60), (235, 120, 0)
SCALE = 2
PAD_X = 110


def pick(rows: List[dict], pair: str, n: int, seed: int) -> List[dict]:
    op = [r for r in rows if " x ".join(r["marks"]) == pair and r["states"].get("contested", 0) + r["states"].get("refused_claims", 0) > 0]
    op.sort(key=lambda r: (r["plate"], r["page"], json.dumps([b["key"] for b in r["boxes"]])))
    return random.Random(seed).sample(op, min(n, len(op)))


def staff_extent(plate_staff_lines: Dict[str, List[float]], r: dict) -> List[float]:
    k = None
    for b in r["boxes"]:
        if b["key"].startswith("glyph/"):
            p = b["key"].split("/")
            k = "staff/%s/%s/%s" % (p[1], p[2], p[3])
            break
    return plate_staff_lines.get(k) or [min(b["box"][1] for b in r["boxes"] if b["box"]) - 40, max(b["box"][3] for b in r["boxes"] if b["box"]) + 40]


def staff_lines_of(record: str) -> Dict[str, List[float]]:
    from tools.omr.staged.record_io import load_record
    rec = load_record(record)["record"]
    out: Dict[str, List[float]] = {}
    sp: Dict[str, float] = {}
    for o in rec["observations"]:
        if o.get("quantity") == "staff_lines":
            out[o["subject"]] = list(o["value"])
        elif o.get("quantity") == "staff_spacing":
            sp[o["subject"]] = float(o["value"])
    return {k: [v[0] - 4 * sp.get(k, 15.0), v[-1] + 4 * sp.get(k, 15.0)] for k, v in out.items()}


def caption(r: dict) -> Dict[str, Any]:
    boxes = []
    for b in r["boxes"]:
        w = b.get("written")
        boxes.append(dict(colour=("green" if b["claimant"] == "head_ledger" else "orange" if b["mark"] == "rest" else "not drawn (no box of its own)"),
                          claimant=b["claimant"], cls=b["cls"], key=b["key"], box=b["box"], decider_said=b["status"], reasons=b["why"],
                          written=(dict(kind=w.get("kind"), type=w.get("type"), pitch=w.get("pitch"), part=w.get("part"), measure=w.get("measure"), onset=w.get("onset"), blue=w.get("blue"))
                                   if w else None)))
    return dict(plate=r["plate"], page=r["page"], strokes=r["n_strokes"], settle_states=r["states"], bars=r["bars"], bar_red=r["bar_red"], boxes=boxes,
                judged_claim_tiles=r["judged_claim_tiles"], judged_note_tiles=r["judged_note_tiles"])


def main(argv: List[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("reach_litolff")
    ap.add_argument("reach_brahms")
    ap.add_argument("out")
    ap.add_argument("--pair", default="notehead x rest")
    ap.add_argument("--n", type=int, default=24)
    ap.add_argument("--seed", type=int, default=2378)
    ap.add_argument("--record-litolff", required=True)
    ap.add_argument("--record-brahms", required=True)
    a = ap.parse_args(argv)
    rows: List[dict] = []
    for f in (a.reach_litolff, a.reach_brahms):
        rows += json.load(open(f))
    out, pair, n, seed = a.out, a.pair, a.n, a.seed
    lines = {}
    recs = {"litolff": a.record_litolff, "brahms": a.record_brahms}
    for pl, rp in recs.items():
        lines[pl] = staff_lines_of(rp)
    chosen = pick(rows, pair, n, seed)
    import os
    os.makedirs(out, exist_ok=True)
    pages: Dict[tuple, Any] = {}
    tiles, key = [], []
    for i, r in enumerate(chosen, 1):
        pk = (r["plate"], r["page"])
        if pk not in pages:
            pages[pk] = np.asarray(render_page(PDFS[r["plate"]], r["page"], dpi=600).rgb)
        img = pages[pk]
        glyph = [b for b in r["boxes"] if b["box"]]
        x0 = min(b["box"][0] for b in glyph) - PAD_X
        x1 = max(b["box"][2] for b in glyph) + PAD_X
        ys = staff_extent(lines[r["plate"]], r)
        y0 = min(ys[0], min(b["box"][1] for b in glyph) - 10)
        y1 = max(ys[1], max(b["box"][3] for b in glyph) + 10)
        x0, y0, x1, y1 = [int(round(v)) for v in (max(0, x0), max(0, y0), min(img.shape[1], x1), min(img.shape[0], y1))]
        crop = Image.fromarray(img[y0:y1, x0:x1]).resize(((x1 - x0) * SCALE, (y1 - y0) * SCALE), Image.NEAREST)
        d = ImageDraw.Draw(crop)
        for b in glyph:
            col = GREEN if b["claimant"] == "head_ledger" else ORANGE if b["mark"] == "rest" else None
            if col is None:
                continue
            bb = b["box"]
            o = 0 if col == GREEN else 3     # a whole rest's two boxes are nearly the same box: the orange one is drawn 3 px outside so both stay visible (the box itself is unchanged)
            d.rectangle([(bb[0] - x0) * SCALE - o, (bb[1] - y0) * SCALE - o, (bb[2] - x0) * SCALE + o, (bb[3] - y0) * SCALE + o], outline=col, width=2)
        d.text((4, 2), str(i), fill=(0, 0, 0), font=ImageFont.load_default())
        tiles.append(crop)
        key.append(dict(tile=i, **caption(r)))
    cw = max(t.width for t in tiles)
    for si in range(0, len(tiles), 12):
        grp = tiles[si:si + 12]
        ch = max(t.height for t in grp)
        cols = 2
        rows_n = (len(grp) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (cw + 12), rows_n * (ch + 12)), (255, 255, 255))
        for j, t in enumerate(grp):
            sheet.paste(t, ((j % cols) * (cw + 12), (j // cols) * (ch + 12)))
        sheet.save("%s/sheet_%d.png" % (out, si // 12 + 1))
    json.dump(dict(pair=pair, seed=seed, n=len(chosen), colours="GREEN = detector notehead box (head_ledger); ORANGE = rest box (rest_box / whole_rest / the rest reader's own ink box)", tiles=key),
              open(out + "/key.json", "w"), indent=1, default=str)
    L = []
    for k in key:
        L.append("TILE %d  %s p%d  strokes %d %s  bars %s%s" % (k["tile"], k["plate"], k["page"], k["strokes"], k["settle_states"], k["bars"], "  (RED BAR)" if k["bar_red"] else ""))
        for b in k["boxes"]:
            L.append("    %-8s %-12s %-22s decider: %s %s; file: %s" % (b["colour"][:6], b["claimant"], b["cls"], b["decider_said"], b["reasons"], b["written"]))
        if k["judged_note_tiles"] or k["judged_claim_tiles"]:
            L.append("    JUDGED: %s %s" % (k["judged_note_tiles"], k["judged_claim_tiles"]))
    open(out + "/key.txt", "w").write("\n".join(L) + "\n")
    print("wrote", out, len(chosen), "tiles")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
