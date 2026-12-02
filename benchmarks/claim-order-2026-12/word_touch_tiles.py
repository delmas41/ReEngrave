"""ROADMAP 2.378 -- the tiles for `word_touch.py` (Sean's question 2026-12-02). One staff per tile, cut from the page image, ONE thin red box drawn exactly on the word's
own rectangle as the word reader filed it (`claimed_area` of owner `word`), no padding, no arrows, nothing else of ours. Numbers sit in a strip ABOVE the crop.

    python3 benchmarks/claim-order-2026-12/word_touch_tiles.py WORKDIR OUTDIR [--drop ID,ID] [--seed 2378]

Pools are drawn with a fixed seed: the touching cases (24, half from each plate where both have them) and the rectangle-only cases (12). `--drop` takes pool ids (the
`id` in the key file) of tiles looked at and found not to be a word; the next pool member takes the place.
"""
from __future__ import annotations

import json
import pathlib
import random
import sys
from typing import Any, Dict, List

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import word_touch as WT

TILE_W = 640
STRIP = 34
BOX = (0, 0, 255)          # BGR red
PER_SHEET = 12
COLS = 3


def pool(work: pathlib.Path, kind: str, seed: int) -> List[Dict[str, Any]]:
    cases = [c for p in WT.load_all(work) for c in p["cases"] if c["kind"] == kind and (kind == "touch" or c.get("half"))]
    seen, uniq = set(), []
    for c in cases:                                   # one tile per (page, touched note part, word rectangle)
        k = (c["plate"], c["page"], c["note_stroke"], tuple(round(v) for v in c["rect"]))
        if k not in seen:
            seen.add(k)
            uniq.append(c)
    rng = random.Random(seed)
    by: Dict[str, List[Dict[str, Any]]] = {}
    for c in uniq:
        by.setdefault(c["plate"], []).append(c)
    for v in by.values():
        v.sort(key=lambda c: (c["page"], c["rect"]))
        rng.shuffle(v)
    out, i = [], 0
    plates = sorted(by)
    while any(by.values()):                           # alternate plates so the head of the pool is spread over both
        for pl in plates:
            if by[pl]:
                out.append(by[pl].pop(0))
    for n, c in enumerate(out):
        c["id"] = "%s-%d" % (kind, n)
    return out


def tile(work: pathlib.Path, c: Dict[str, Any], number: int) -> np.ndarray:
    img = cv2.imread(str(work / "crops" / c["png"]))
    h, w = img.shape[:2]
    s = TILE_W / float(w)
    img = cv2.resize(img, (TILE_W, max(1, int(round(h * s)))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    x0, y0 = c["crop"][0], c["crop"][1]
    r = c["rect"]
    p0 = (int(round((r[0] - x0) * s)), int(round((r[1] - y0) * s)))
    p1 = (int(round((r[2] - x0) * s)), int(round((r[3] - y0) * s)))
    cv2.rectangle(img, p0, p1, BOX, 1, cv2.LINE_8)
    cv2.rectangle(img, (p0[0] - 1, p0[1] - 1), (p1[0] + 1, p1[1] + 1), BOX, 1, cv2.LINE_8)   # 2 px: thin, visible, centred on the edge
    strip = np.full((STRIP, TILE_W, 3), 255, np.uint8)
    cv2.putText(strip, str(number), (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2, cv2.LINE_AA)
    return np.vstack([strip, img])


def sheet(tiles: List[np.ndarray]) -> np.ndarray:
    rows = []
    for i in range(0, len(tiles), COLS):
        row = tiles[i:i + COLS]
        hmax = max(t.shape[0] for t in row)
        cells = [np.vstack([t, np.full((hmax - t.shape[0], TILE_W, 3), 255, np.uint8)]) if t.shape[0] < hmax else t for t in row]
        while len(cells) < COLS:
            cells.append(np.full((hmax, TILE_W, 3), 255, np.uint8))
        rows.append(np.hstack([np.pad(c, ((0, 0), (0, 12), (0, 0)), constant_values=255) for c in cells]))
        rows.append(np.full((14, rows[-1].shape[1], 3), 255, np.uint8))
    return np.vstack(rows)


def make(work: pathlib.Path, out: pathlib.Path, drop: List[str], seed: int) -> None:
    out.mkdir(parents=True, exist_ok=True)
    key: Dict[str, Any] = {}
    for kind, n, stem in (("touch", 24, "touching"), ("rect_only", 12, "rectangle-only")):
        pl = [c for c in pool(work, kind, seed) if c["id"] not in drop]
        pick = pl[:n]
        key[stem] = [dict(number=i + 1, id=c["id"], plate=c["plate"], page=c["page"], text=c["text"], group=c["group"], source=c["source"], parts=c.get("parts"),
                          rect=c["rect"], png=c["png"]) for i, c in enumerate(pick)]
        tiles = [tile(work, c, i + 1) for i, c in enumerate(pick)]
        for s in range(0, len(tiles), PER_SHEET):
            name = "%s-%d.png" % (stem, s // PER_SHEET + 1)
            cv2.imwrite(str(out / name), sheet(tiles[s:s + PER_SHEET]))
            print(name, len(tiles[s:s + PER_SHEET]), "tiles")
        print(stem, "pool size", len(pl) + len([d for d in drop if d.startswith(kind)]), "shown", len(pick))
    (out / "key.json").write_text(json.dumps(key, indent=1))


if __name__ == "__main__":
    a = sys.argv[1:]
    drop = a[a.index("--drop") + 1].split(",") if "--drop" in a else []
    seed = int(a[a.index("--seed") + 1]) if "--seed" in a else 2378
    make(pathlib.Path(a[0]), pathlib.Path(a[1]), drop, seed)
