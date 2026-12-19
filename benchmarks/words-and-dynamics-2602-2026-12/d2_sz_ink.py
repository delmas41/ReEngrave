"""2.602 r2 D(ii) PROBE (no build): the `s` / `z` of `sf` / `fz` not counted. Is the letter's ink there beside the boxed `f`, unboxed?
From the f outward along the dynamic's own line of type, sized by the f itself (its box height h: where to look): the ink in a window
one h wide just left of the f (an `s` of `sf`) and just right (a `z` of `fz`), at the f's lower two thirds (the x-height of the s / z),
as a share of the f's own ink. Counted both ways on the nine truth pages: where his truth has the s/z and we lost it, and where he has a
plain f (no letter there). argv[1] = joined.json"""
import sys, json, collections
import numpy as np
J = json.load(open(sys.argv[1]))
_B = {}
def binimg(plate, page):
    if (plate, page) not in _B:
        b = np.asarray(np.load(f'/private/tmp/claude-501/s/939606582134/scratchpad/probe-F2/bin_{plate}_{page}.npy', mmap_mode='r'))
        _B[(plate, page)] = (b > 0) if b.max() == 1 else (b < 128)
    return _B[(plate, page)]
T = collections.Counter(); out = []
for it in J:
    if it["kind"] != "mark:dynamic" or not isinstance(it.get("truth"), str) or not isinstance(it.get("got"), str):
        continue
    t, g = it["truth"], it["got"]
    case = None
    if t in ("sf", "sfz") and "s" not in g and "f" in g: case = ("s-lost", "left")
    elif t == "fz" and "z" not in g and "f" in g: case = ("z-lost", "right")
    elif t == "f" and g == "f": case = ("plain-f", "both")
    elif t in ("sf", "sfz") and g == t: case = ("s-read", "left")
    elif t == "fz" and g == t: case = ("z-read", "right")
    if case is None:
        continue
    ws = [w for d in (it["lean"].get("dynamic") or []) for w in ((d.get("detail") or {}).get("words") or []) if w.get("text") == g]
    fs = [d["bbox"] for d in it.get("det_dynamic") or [] if d["cls"] == "dynamicF"]
    if not ws or not fs:
        continue
    x0w = ws[0]["x_page"]
    f = min(fs, key=lambda b: abs(b[0] - x0w) if g.startswith("f") else 0)
    if g.startswith("s"):
        f = min(fs, key=lambda b: b[0])
    B = binimg(it["plate"], it["page"])
    x0, y0, x1, y1 = (int(v) for v in f)
    h = y1 - y0
    fink = B[y0:y1, x0:x1].sum() or 1
    ya = y0 + h // 3
    left = B[ya:y1, max(0, x0 - h):x0].sum() / fink
    right = B[ya:y1, x1:x1 + h].sum() / fink
    sides = {"left": [left], "right": [right], "both": [left, right]}[case[1]]
    for s in sides:
        T[(it["plate"], case[0], "ink beside >= 0.3" if s >= 0.3 else "ink beside < 0.3")] += 1
    out.append((it["plate"], it["page"], case[0], round(left, 2), round(right, 2)))
for k, v in sorted(T.items()):
    print(k, v)
