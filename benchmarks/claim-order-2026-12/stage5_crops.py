"""ROADMAP 2.378 stage 5 -- the crops for the manager (test tooling; run by hand): `python3 benchmarks/claim-order-2026-12/stage5_crops.py` from the repo root.

Each picture is ONE staff's neighbourhood from the real page, two panels side by side: LEFT = what the word claims today (the strokes wholly inside the OCR rectangle, +1 px,
`stroke_owner._areas`), RIGHT = what it claims with `OMR_WORD_OWN_INK` (`word_ink.name_letters`). Red ink = ink the word holds. A thin orange box = the OCR rectangle (the word
reader's own box). A thin green box = a half note Sean judged on 2026-12-01 (gate_removes_r2_9). The legato picture draws the page arc reader's own run boxes (thin blue) instead.
"""
from __future__ import annotations

import base64
import gzip
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "omr" / "tests"))
import test_word_ink_2_378_s5 as T                                            # noqa: E402
from tools.omr.staged import word_ink as WI                                   # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent / "stage5_crops"
SC = 3


def _panel(case, pm, strokes, box, runs=(), heads=(), rect=None):
    x0, y0, x1, y1 = box
    w, h = int((x1 - x0) * SC), int((y1 - y0) * SC)
    img = np.full((h, w, 3), 255, np.uint8)
    for i in range(len(pm.strokes)):
        bx, by, bw, bh = pm.strokes[i].box
        if bx + bw < x0 or bx > x1 or by + bh < y0 or by > y1:
            continue
        m, mx, my = pm.masks[i]
        if not m.size:
            continue
        ys, xs = np.nonzero(m)
        s = float(pm.scale)
        for yy, xx in zip(ys, xs):
            px, py = (mx + xx) / s, (my + yy) / s
            X, Y = int((px - x0) * SC), int((py - y0) * SC)
            if 0 <= X < w and 0 <= Y < h:
                img[Y:Y + int(SC / s) + 1, X:X + int(SC / s) + 1] = (200, 30, 30) if i in strokes else (20, 20, 20)
    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im)
    if rect:
        dr.rectangle([(rect[0] - x0) * SC, (rect[1] - y0) * SC, (rect[2] - x0) * SC, (rect[3] - y0) * SC], outline=(255, 140, 0), width=1)
    for b in heads:
        dr.rectangle([(b[0] - x0) * SC, (b[1] - y0) * SC, (b[2] - x0) * SC, (b[3] - y0) * SC], outline=(0, 150, 0), width=1)
    for b in runs:
        dr.rectangle([(b[0] - x0) * SC, (b[1] - y0) * SC, (b[2] - x0) * SC, (b[3] - y0) * SC], outline=(0, 90, 255), width=1)
    return im


def _side(a, b, name):
    im = Image.new("RGB", (a.width + b.width + 12, a.height), (120, 120, 120))
    im.paste(a, (0, 0))
    im.paste(b, (a.width + 12, 0))
    OUT.mkdir(exist_ok=True)
    im.save(OUT / name)
    print(OUT / name, im.size)


def main() -> None:
    for name, box, clip in (("fag_p4", (240, 800, 760, 975), True), ("sempre_p8", (1585, 1235, 1885, 1340), False), ("arco", (1840, 3340, 2010, 3420), False)):
        case = T._case(name)
        pm = T._pm(case)
        sp = 15.75 if case["plate"] == "litolff" else 27.75
        old = T._old_rule(pm, case["rect"])
        new = set(WI.name_letters(pm, case["rect"], sp, notes=T._notes(case), held_rects=T._held(case),
                                  clip_right=(case["staff_start"] - 0.3 * sp) if clip else None)["named"])
        heads = list(case["named"].values())
        _side(_panel(case, pm, old, box, heads=heads, rect=case["rect"]), _panel(case, pm, new, box, heads=heads, rect=case["rect"]), name + ".png")
    # tile 20: the page arc reader's own run boxes, rectangle rule vs letters
    case = T._case("legato")
    pm = T._pm(case)
    rect = case["rect"]
    old = T._old_rule(pm, rect)
    new = set(WI.name_letters(pm, rect, 27.75, notes=T._notes(case), held_rects=T._held(case))["named"])
    t = T.LegatoIsOneSlur()
    T.LegatoIsOneSlur.setUpClass()
    t.case, t.rect = case, rect
    box = (3400, 5040, 4120, 5185)
    inb = lambda b: b[2] >= 3440 and b[0] <= 4100 and b[3] >= 5060 and b[1] <= 5180
    off = [b for b in t._runs(None) if inb(b)]
    on = [b for b in t._runs(sorted(new)) if inb(b)]
    _side(_panel(case, pm, old, box, runs=off, rect=rect), _panel(case, pm, new, box, runs=on, rect=rect), "legato_tile20.png")


if __name__ == "__main__":
    main()
