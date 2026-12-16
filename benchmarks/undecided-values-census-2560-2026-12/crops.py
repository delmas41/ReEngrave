"""ROADMAP 2.560 -- a seeded 12 bars per census group, cropped from the PRINT at 600 dpi, nothing drawn.

    python3 crops.py EXTRACT.pkl CENSUS.json OUTDIR [--seed 2560] [--n 12] [--groups A,B,C,D,E] [--look SCRATCHDIR]

Each crop is the staff's own start (clef and key in view) beside the bar, side by side, the staff lines +/- 5 spaces.
Written to OUTDIR/<group letter>_<nn>_<page>-<system>-<staff>-<cell>.png with OUTDIR/seed.json (the seed, the method, the
list). With --look, a scratch copy per group is also written with a small tick ABOVE the staff over each undecided note
(ours, for our own look only; never a tile, never committed)."""
import json
import pathlib
import pickle
import random
import sys

from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.preprocessing import render_page  # noqa: E402

LIB = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library")


def main(pkl, census, outdir, seed=2560, n=12, letters="ABCDE", look=None):
    D = pickle.load(open(pkl, "rb"))
    K = D["kept"]
    C = json.load(open(census))
    ident = K["document_identity"][0]
    pdf = LIB / ident["detail"]["edition_path"]
    lines = {r["subject"]: [float(x) for x in r["value"]] for r in K["staff_lines"]}
    spacing = {r["subject"]: float(r["value"]) for r in K["staff_spacing"]}
    extent = {r["subject"]: [float(x) for x in r["value"]] for r in K["staff_extent"]}
    notes_by_cell = {}
    for x in C["notes"]:
        notes_by_cell.setdefault(x["cell"], []).append(x)
    rng = random.Random(seed)
    chosen = {}
    for L in letters:
        cand = sorted((b for b in C["bars"] if (b.get("group") or "").startswith(L + " ")),
                      key=lambda b: [int(v) for v in b["cell"].split("/")[1:]])
        pick = sorted(rng.sample(cand, min(n, len(cand))), key=lambda b: [int(v) for v in b["cell"].split("/")[1:]])
        chosen[L] = pick
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(b["page"], L, i + 1, b) for L, bs in chosen.items() for i, b in enumerate(bs)]
    jobs.sort(key=lambda j: j[0])
    cache = {}
    key = {}
    looks = {}
    for page, L, k, b in jobs:
        if page not in cache:
            cache.clear()
            cache[page] = Image.fromarray(render_page(str(pdf), page, dpi=600).rgb).convert("RGB")
        im = cache[page]
        p = b["cell"].split("/")
        staff = "staff/%s/%s/%s" % (p[1], p[2], p[3])
        ln = lines[staff]
        sp = spacing[staff]
        y0, y1 = int(ln[0] - 5 * sp), int(ln[-1] + 5 * sp)
        ex = extent[staff]
        left = im.crop((int(ex[0] - 1 * sp), y0, int(ex[0] + 9 * sp), y1))
        cb = b["cell_box"]
        bar = im.crop((int(cb[0] - 1.5 * sp), y0, int(cb[2] + 1.5 * sp), y1))
        gap = int(1.5 * sp)
        W = left.width + gap + bar.width
        sheet = Image.new("RGB", (W, left.height), (255, 255, 255))
        sheet.paste(left, (0, 0))
        sheet.paste(bar, (left.width + gap, 0))
        name = "%s_%02d_%s-%s-%s-%s.png" % (L, k, p[1], p[2], p[3], p[4])
        sheet.save(out / name)
        key["%s%02d" % (L, k)] = {"file": name, "cell": b["cell"], "group": b["group"], "staff_kind": b["kind"],
                                  "name": b["name"], "state": b["state"], "sums": b.get("sums"), "target": b.get("target"),
                                  "one_stream": b.get("one_stream"),
                                  "undecided": [{"glyph": x["glyph"], "group": x["group"], "cls": x["cls"],
                                                 "x_in_bar_px": (round(x["bbox"][0] - cb[0], 1) if x.get("bbox") else None)}
                                                for x in notes_by_cell.get(b["cell"], [])]}
        if look:
            lk = sheet.copy()
            d = ImageDraw.Draw(lk)
            ox = left.width + gap - (cb[0] - 1.5 * sp)
            for x in notes_by_cell.get(b["cell"], []):
                if x.get("bbox"):
                    cx = ox + (x["bbox"][0] + x["bbox"][2]) / 2
                    d.line((cx, 2, cx, int(1.5 * sp)), fill=(220, 0, 0), width=3)
            d.text((4, 2), "%s%02d" % (L, k), fill=(0, 0, 255))
            looks.setdefault(L, []).append(lk)
    json.dump({"seed": seed, "n": n, "method": "random.Random(seed).sample per group letter in order %s, from the bars of "
               "that group sorted by (page, system, staff, cell)" % letters, "record": D.get("src"), "crops": key},
              open(out / "seed.json", "w"), indent=1)
    if look:
        lp = pathlib.Path(look)
        lp.mkdir(parents=True, exist_ok=True)
        for L, ims in looks.items():
            # one tall sheet per group, each crop scaled to a common width
            w = 1400
            sc = [i.resize((w, max(1, int(i.height * w / i.width)))) for i in ims]
            H = sum(i.height for i in sc) + 6 * len(sc)
            sh = Image.new("RGB", (w, H), (255, 255, 255))
            y = 0
            for i in sc:
                sh.paste(i, (0, y))
                y += i.height + 6
            sh.save(lp / ("look_%s.png" % L))
    print("crops:", len(key), "->", out)


if __name__ == "__main__":
    a = sys.argv[1:]
    kw = {}
    for flag, name, cast in (("--seed", "seed", int), ("--n", "n", int), ("--groups", "letters", lambda s: s.replace(",", "")),
                             ("--look", "look", str)):
        if flag in a:
            i = a.index(flag)
            kw[name] = cast(a[i + 1])
            del a[i:i + 2]
    main(a[0], a[1], a[2], **kw)
