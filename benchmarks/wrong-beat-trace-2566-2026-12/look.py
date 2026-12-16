"""ROADMAP 2.566 -- one bar, looked at: a print crop of the staff (600 dpi page raster, nothing drawn but a faint x ruler under it for
the lane's own reading; never sent to Sean) and every glyph box of the cell in x order with its life (refused? owner? value verdict?)
and where the written file put it (voice, onset, flag).

    python3 look.py litolff 2 0 1 1 [more keys as plate,page,system,staff,cell ...]"""
import os
import pickle
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "lost-note-ledger-2563-2026-12"))
import bars as BR  # noqa: E402
from ledger import PLATES, Page, life  # noqa: E402

SCR = "/private/tmp/claude-501/s/939606582134/scratchpad/"
OUT = SCR + "2566/look/"
_P = {}
_W = {}


def page(plate, pg):
    if (plate, pg) not in _P:
        _P[(plate, pg)] = Page(pickle.load(open(PLATES[plate]["x"], "rb")), pg)
    return _P[(plate, pg)]


def written_index(plate):
    if plate not in _W:
        W = BR.read_file(BR.SRC[plate]["xml"])
        idx = {}
        for cell, b in W.items():
            for vi, v in enumerate(b["voices"]):
                for e in v:
                    for k, rg in enumerate(e.get("rg") or []):
                        if rg:
                            idx.setdefault(rg, []).append((cell, vi, e["t"], BR.fmt_ev(e)))
        _W[plate] = idx
    return _W[plate]


def crop(plate, pg, s, st, c, tag):
    P = page(plate, pg)
    u = P.sp.get((s, st), 16.0)
    L = P.lines[(s, st)]
    cb = P.cells[(s, st, c)]
    x0, x1 = cb[0] - 3 * u, cb[2] + 2 * u
    y0, y1 = L[0] - 4 * u, L[-1] + 4 * u
    a = np.load(SCR + "rgb_%s_%d.npy" % (plate, pg))
    im = Image.fromarray(a).convert("RGB").crop((int(x0), int(y0), int(x1), int(y1)))
    d = ImageDraw.Draw(im)
    for x in range(int(x0 // 50 * 50 + 50), int(x1), 50):
        d.line([(x - x0, im.height - 12), (x - x0, im.height)], fill=(0, 120, 255), width=2)
        if x % 200 == 0:
            d.text((x - x0 + 2, im.height - 26), str(x), fill=(0, 120, 255))
    os.makedirs(OUT, exist_ok=True)
    im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
    im.save(OUT + tag + ".png")
    return OUT + tag + ".png"


def show(plate, pg, s, st, c):
    P = page(plate, pg)
    W = written_index(plate)
    tag = "%s_p%d_%d_%d_%d" % (plate, pg, s, st, c)
    print("==", tag, crop(plate, pg, s, st, c, tag), "cell", [round(v) for v in P.cells[(s, st, c)]], "space", P.sp.get((s, st)))
    gs = [g for g in P.G.values() if g["key"] == (s, st, c) and g["cat"] in ("notehead", "rest", "flag", "beam", "clef", "accidental",
                                                                                 "time", "dot", "augmentationDot") or (
        g["key"] == (s, st, c) and g["cls"].startswith(("rest", "notehead", "flag", "augmentation", "tie", "slur", "clef", "time")))]
    for g in sorted(gs, key=lambda g: g["box"][0]):
        subj = g["subj"]
        ref = P.refused(subj)
        own = P.live(subj, "glyph_owner")
        dur = P.live(subj, "duration")
        pos = P.pos.get(subj)
        wr = W.get(subj)
        print("  x%5.0f-%5.0f y%5.0f-%5.0f %-24s c%.2f pos=%s %s%s%s -> %s" % (
            g["box"][0], g["box"][2], g["box"][1], g["box"][3], g["cls"], g["conf"] or 0, None if pos is None else round(pos, 1),
            ("REFUSED[%s:%s] " % (ref["decider"], ref["reason"])) if ref else "",
            ("owner=%s " % own["value"]) if own and own["value"] != "'staff/%d/%d/%d'" % (pg, s, st) and own["value"] != "staff/%d/%d/%d" % (pg, s, st) else "",
            ("dur=%s/%s(%s) " % (dur["outcome"], dur["value"][:20], (dur["reason"] or "")[:40])) if dur else "",
            wr if wr else "NOT WRITTEN"))


if __name__ == "__main__":
    a = sys.argv[1:]
    for i in range(0, len(a), 5):
        show(a[i], int(a[i + 1]), int(a[i + 2]), int(a[i + 3]), int(a[i + 4]))
